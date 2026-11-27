# Databricks notebook source
# MAGIC %md
# MAGIC # 03 · Silver: tipos, calidad y MERGE (bloques C, D y E)
# MAGIC Clave de negocio: `division, temporada, fecha, equipo_local, equipo_visitante`.

# COMMAND ----------

dbutils.widgets.text("catalogo", "goalmetry")
dbutils.widgets.text("lote", "lote_01")
catalogo = dbutils.widgets.get("catalogo")
lote = dbutils.widgets.get("lote").strip()

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

bronze = spark.table(f"{catalogo}.bronze.partidos_raw").filter(F.col("_lote") == lote)
tabla = f"{catalogo}.silver.partidos"
tabla_rechazos = f"{catalogo}.ops.partidos_rechazados"
tabla_metricas = f"{catalogo}.ops.metricas_calidad"

leidos = bronze.count()
if leidos == 0:
    raise ValueError(f"Bronze no tiene filas del lote '{lote}'")

# COMMAND ----------

# MAGIC %md ## Tipado y columnas derivadas

# COMMAND ----------

def texto(columna):
    return F.expr(f"nullif(trim(`{columna}`), '')")


def entero(columna):
    return F.expr(f"try_cast(trim(`{columna}`) as int)")


# Las fechas llegan como dd/mm/aa o dd/mm/aaaa
corta = r"^(\d{1,2}/\d{1,2}/)(\d{2})$"
fecha_txt = F.trim(F.col("Date"))
anio_corto = F.regexp_extract(fecha_txt, corta, 2)
fecha_norm = (F.when(fecha_txt.rlike(corta),
                     F.concat(F.regexp_extract(fecha_txt, corta, 1),
                              F.when(anio_corto >= F.lit("90"), "19").otherwise("20"),
                              anio_corto))
              .when(fecha_txt.rlike(r"^\d{1,2}/\d{1,2}/\d{4}$"), fecha_txt))

dos_digitos = "try_cast(substr(regexp_extract(_fichero, '_([0-9]{4})[.]csv$', 1), 1, 2) as int)"

tipado = (bronze
    .withColumn("_fecha_norm", fecha_norm)
    .withColumn("anio_inicio", F.expr(f"{dos_digitos} + case when {dos_digitos} >= 90 then 1900 else 2000 end"))
    .select(
        texto("Div").alias("division"),
        "anio_inicio",
        F.format_string("%d/%02d", F.col("anio_inicio"), (F.col("anio_inicio") + 1) % 100).alias("temporada"),
        F.expr("cast(try_to_timestamp(_fecha_norm, 'd/M/yyyy') as date)").alias("fecha"),
        texto("Time").alias("hora"),
        texto("HomeTeam").alias("equipo_local"),
        texto("AwayTeam").alias("equipo_visitante"),
        entero("FTHG").alias("goles_local"),
        entero("FTAG").alias("goles_visitante"),
        F.upper(texto("FTR")).alias("resultado"),
        entero("HTHG").alias("goles_local_descanso"),
        entero("HTAG").alias("goles_visitante_descanso"),
        entero("HS").alias("tiros_local"),
        entero("AS").alias("tiros_visitante"),
        entero("HST").alias("tiros_puerta_local"),
        entero("AST").alias("tiros_puerta_visitante"),
        entero("HC").alias("corners_local"),
        entero("AC").alias("corners_visitante"),
        entero("HF").alias("faltas_local"),
        entero("AF").alias("faltas_visitante"),
        entero("HY").alias("amarillas_local"),
        entero("AY").alias("amarillas_visitante"),
        entero("HR").alias("rojas_local"),
        entero("AR").alias("rojas_visitante"),
        "Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", "_lote", "_fichero",
    ))

# 2 puntos por victoria hasta la 1994/95; 3 desde la 1995/96
victoria = F.when(F.col("anio_inicio") >= 1995, 3).otherwise(2)


def puntos(a_favor, en_contra):
    return (F.when(F.col(a_favor) > F.col(en_contra), victoria)
             .when(F.col(a_favor) == F.col(en_contra), 1)
             .otherwise(0))


tipado = (tipado
    .withColumn("total_goles", F.col("goles_local") + F.col("goles_visitante"))
    .withColumn("puntos_local", puntos("goles_local", "goles_visitante"))
    .withColumn("puntos_visitante", puntos("goles_visitante", "goles_local"))
    .withColumn("aviso_calidad", F.when(
        (F.col("tiros_puerta_local") > F.col("tiros_local")) |
        (F.col("tiros_puerta_visitante") > F.col("tiros_visitante")),
        "tiros_puerta_mayor_que_tiros")))

# COMMAND ----------

# MAGIC %md ## Reglas de calidad

# COMMAND ----------

goles_ok = F.coalesce((F.col("goles_local") >= 0) & (F.col("goles_visitante") >= 0), F.lit(False))
esperado = (F.when(F.col("goles_local") > F.col("goles_visitante"), "H")
             .when(F.col("goles_local") < F.col("goles_visitante"), "A")
             .otherwise("D"))
fila_vacia = (F.col("division").isNull() & F.col("fecha").isNull()
              & F.col("equipo_local").isNull() & F.col("equipo_visitante").isNull())

reglas = {
    "division_ausente": F.col("division").isNull(),
    "temporada_desconocida": F.col("anio_inicio").isNull(),
    "fecha_invalida": F.col("fecha").isNull(),
    "equipo_ausente": F.col("equipo_local").isNull() | F.col("equipo_visitante").isNull(),
    "goles_invalidos": ~goles_ok,
    "mismo_equipo": F.coalesce(F.col("equipo_local") == F.col("equipo_visitante"), F.lit(False)),
    "resultado_incoherente": goles_ok & F.coalesce(F.col("resultado") != esperado, F.lit(True)),
}
motivos = F.array_compact(F.array(*[F.when(cond, F.lit(nombre)) for nombre, cond in reglas.items()]))
evaluado = tipado.withColumn("motivos", F.when(fila_vacia, F.array(F.lit("fila_vacia"))).otherwise(motivos))

rechazados = (evaluado.filter(F.size("motivos") > 0)
    .select(F.concat_ws(", ", "motivos").alias("motivos"), "Date", "HomeTeam", "AwayTeam",
            "FTHG", "FTAG", "FTR", "_lote", "_fichero", F.current_timestamp().alias("_rechazado_en")))

CLAVE = ["division", "temporada", "fecha", "equipo_local", "equipo_visitante"]
correctos = evaluado.filter(F.size("motivos") == 0).drop(
    "motivos", "Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR")
DATOS = [c for c in correctos.columns if c not in CLAVE and not c.startswith("_")]

correctos = correctos.withColumn("_hash", F.sha2(F.concat_ws(
    "|", *[F.coalesce(F.col(c).cast("string"), F.lit("")) for c in DATOS]), 256))
orden = Window.partitionBy(*CLAVE).orderBy("_fichero", "_hash")
validos = (correctos.withColumn("_n", F.row_number().over(orden))
           .filter("_n = 1").drop("_n")
           .withColumn("_actualizado_en", F.current_timestamp()))

# COMMAND ----------

# MAGIC %md ## Carga incremental con MERGE

# COMMAND ----------

if not spark.catalog.tableExists(tabla):
    validos.limit(0).write.saveAsTable(tabla)
    spark.sql(f"COMMENT ON TABLE {tabla} IS 'Un registro por partido, validado y deduplicado'")

destino = spark.table(tabla).select(*CLAVE, F.col("_hash").alias("_hash_destino"))
cruce = validos.join(destino, CLAVE, "left")

n_validos = validos.count()
n_rechazados = rechazados.count()
n_duplicados = correctos.count() - n_validos
n_avisos = validos.filter(F.col("aviso_calidad").isNotNull()).count()
n_nuevos = cruce.filter(F.col("_hash_destino").isNull()).count()
n_modificados = cruce.filter(F.col("_hash_destino") != F.col("_hash")).count()
n_sin_cambios = n_validos - n_nuevos - n_modificados

# Los rechazos se guardan antes del MERGE
if spark.catalog.tableExists(tabla_rechazos):
    spark.sql(f"DELETE FROM {tabla_rechazos} WHERE _lote = '{lote}'")
rechazados.write.mode("append").saveAsTable(tabla_rechazos)

validos.createOrReplaceTempView("lote_validos")
condicion = " AND ".join(f"t.{c} = s.{c}" for c in CLAVE)
spark.sql(f"""
    MERGE INTO {tabla} t
    USING lote_validos s
    ON {condicion}
    WHEN MATCHED AND t._hash <> s._hash THEN UPDATE SET *
    WHEN NOT MATCHED THEN INSERT *
""")

# COMMAND ----------

metricas = spark.createDataFrame(
    [(lote, leidos, n_rechazados, n_duplicados, n_validos, n_avisos, n_nuevos, n_modificados, n_sin_cambios)],
    "lote string, leidos long, rechazados long, duplicados long, validos long, avisos long, "
    "nuevos long, modificados long, sin_cambios long",
).withColumn("ejecutado_en", F.current_timestamp())
metricas.write.mode("append").saveAsTable(tabla_metricas)

display(spark.table(tabla_metricas).orderBy("ejecutado_en"))

# COMMAND ----------

# MAGIC %md ## Rechazos del lote

# COMMAND ----------

display(spark.table(tabla_rechazos).filter(F.col("_lote") == lote)
        .groupBy("motivos").count().orderBy(F.desc("count")))

# COMMAND ----------

display(spark.table(tabla_rechazos).filter(F.col("_lote") == lote).limit(50))

# COMMAND ----------

# MAGIC %md ## Comprobación: total, partidos de prueba e historial Delta

# COMMAND ----------

print("Filas en silver:", spark.table(tabla).count())
display(spark.table(tabla).filter("division = 'PRUEBA'")
        .select(*CLAVE, "goles_local", "goles_visitante", "aviso_calidad", "_lote"))

# COMMAND ----------

display(spark.sql(f"DESCRIBE HISTORY {tabla}"))
