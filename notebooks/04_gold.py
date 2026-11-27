# Databricks notebook source
# MAGIC %md
# MAGIC # 04 · Gold: tres data marts (bloques C y D)
# MAGIC La posición se calcula por puntos, diferencia de goles y goles a favor. No aplica el desempate
# MAGIC particular ni sanciones. Los datos de prueba (`PRUEBA`) no llegan a Gold.

# COMMAND ----------

dbutils.widgets.text("catalogo", "goalmetry")
catalogo = dbutils.widgets.get("catalogo")

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

partidos = spark.table(f"{catalogo}.silver.partidos").filter(F.col("division").isin("SP1", "SP2"))


def lado(equipo, condicion, favor, contra):
    return partidos.select(
        "division", "temporada", F.col(f"equipo_{equipo}").alias("equipo"),
        F.lit(condicion).alias("condicion"),
        F.col(f"goles_{favor}").alias("gf"), F.col(f"goles_{contra}").alias("gc"),
        F.col(f"puntos_{equipo}").alias("puntos"),
        F.col(f"tiros_{equipo}").alias("tiros"), F.col(f"tiros_puerta_{equipo}").alias("tiros_puerta"),
        F.col(f"amarillas_{equipo}").alias("amarillas"), F.col(f"rojas_{equipo}").alias("rojas"))


equipos = lado("local", "Local", "local", "visitante").unionByName(
    lado("visitante", "Visitante", "visitante", "local"))


def cuenta(condicion):
    return F.sum(F.when(condicion, 1).otherwise(0))


posicion = Window.partitionBy("division", "temporada").orderBy(
    F.desc("puntos"), F.desc("diferencia_goles"), F.desc("goles_favor"), "equipo")

clasificacion = (equipos.groupBy("division", "temporada", "equipo").agg(
        F.count("*").alias("jugados"),
        cuenta(F.col("gf") > F.col("gc")).alias("ganados"),
        cuenta(F.col("gf") == F.col("gc")).alias("empatados"),
        cuenta(F.col("gf") < F.col("gc")).alias("perdidos"),
        F.sum("gf").alias("goles_favor"), F.sum("gc").alias("goles_contra"),
        F.sum("puntos").alias("puntos"))
    .withColumn("diferencia_goles", F.col("goles_favor") - F.col("goles_contra"))
    .withColumn("posicion", F.row_number().over(posicion)))

rendimiento = equipos.groupBy("division", "temporada", "equipo", "condicion").agg(
        F.count("*").alias("jugados"), F.sum("puntos").alias("puntos"),
        F.sum("gf").alias("goles_favor"), F.sum("gc").alias("goles_contra"),
        F.round(F.avg("tiros"), 2).alias("tiros_por_partido"),
        F.round(F.avg("tiros_puerta"), 2).alias("tiros_puerta_por_partido"),
        F.sum("amarillas").alias("amarillas"), F.sum("rojas").alias("rojas"))


def porcentaje(codigo):
    return F.round(F.avg(F.when(F.col("resultado") == codigo, 100.0).otherwise(0.0)), 1)


tendencias = partidos.groupBy("division", "temporada").agg(
    F.count("*").alias("partidos"),
    F.round(F.avg("total_goles"), 2).alias("goles_por_partido"),
    porcentaje("H").alias("pct_victoria_local"),
    porcentaje("D").alias("pct_empate"),
    porcentaje("A").alias("pct_victoria_visitante"),
    F.round(F.avg(F.col("amarillas_local") + F.col("amarillas_visitante")), 2).alias("amarillas_por_partido"),
    F.round(F.avg(F.col("rojas_local") + F.col("rojas_visitante")), 2).alias("rojas_por_partido"))

# COMMAND ----------

marts = {
    "dm_clasificacion": (clasificacion, "Clasificacion por division y temporada"),
    "dm_rendimiento_equipo": (rendimiento, "Rendimiento de cada equipo como local y visitante"),
    "dm_tendencias_temporada": (tendencias, "Tendencias de goles, resultados y tarjetas"),
}
for nombre, (df, comentario) in marts.items():
    tabla = f"{catalogo}.gold.{nombre}"
    df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(tabla)
    spark.sql(f"COMMENT ON TABLE {tabla} IS '{comentario}'")
    print(nombre, spark.table(tabla).count(), "filas")

# COMMAND ----------

display(spark.sql(f"""SELECT * FROM {catalogo}.gold.dm_clasificacion
    WHERE division = 'SP1' AND temporada = '2026/27' ORDER BY posicion"""))

# COMMAND ----------

display(spark.sql(f"""SELECT * FROM {catalogo}.gold.dm_rendimiento_equipo
    WHERE division = 'SP1' AND temporada = '2026/27' ORDER BY equipo, condicion"""))

# COMMAND ----------

display(spark.sql(f"""SELECT * FROM {catalogo}.gold.dm_tendencias_temporada
    WHERE division = 'SP1' ORDER BY temporada"""))
