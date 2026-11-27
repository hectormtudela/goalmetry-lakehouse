# Databricks notebook source
# MAGIC %md
# MAGIC # 07 · Pruebas automáticas
# MAGIC Cada prueba cuenta incumplimientos. Si alguna es mayor que cero, el notebook (y el Job) falla.

# COMMAND ----------

dbutils.widgets.text("catalogo", "goalmetry")
c = dbutils.widgets.get("catalogo")

silver = f"{c}.silver.partidos"
ultimas = f"""SELECT * FROM (SELECT *, row_number() OVER (PARTITION BY lote ORDER BY ejecutado_en DESC) AS n
    FROM {c}.ops.metricas_calidad) WHERE n = 1"""

pruebas = {
    "clave de negocio unica": f"""SELECT COUNT(*) FROM (SELECT 1 FROM {silver}
        GROUP BY division, temporada, fecha, equipo_local, equipo_visitante HAVING COUNT(*) > 1)""",
    "sin nulos obligatorios": f"""SELECT COUNT(*) FROM {silver} WHERE division IS NULL OR fecha IS NULL
        OR equipo_local IS NULL OR equipo_visitante IS NULL OR goles_local IS NULL OR goles_visitante IS NULL""",
    "goles no negativos": f"SELECT COUNT(*) FROM {silver} WHERE goles_local < 0 OR goles_visitante < 0",
    "resultado coherente": f"""SELECT COUNT(*) FROM {silver} WHERE resultado <> CASE
        WHEN goles_local > goles_visitante THEN 'H' WHEN goles_local < goles_visitante THEN 'A' ELSE 'D' END""",
    "cuadre leidos = rechazados + duplicados + validos": f"""SELECT COUNT(*) FROM ({ultimas})
        WHERE leidos <> rechazados + duplicados + validos""",
    "cuadre validos = nuevos + modificados + sin cambios": f"""SELECT COUNT(*) FROM ({ultimas})
        WHERE validos <> nuevos + modificados + sin_cambios""",
    "gold: goles a favor = goles en contra": f"""SELECT COUNT(*) FROM (SELECT 1 FROM {c}.gold.dm_clasificacion
        GROUP BY division, temporada HAVING SUM(goles_favor) <> SUM(goles_contra))""",
    "gold: jugados = 2 x partidos de silver": f"""SELECT CASE WHEN
        (SELECT SUM(jugados) FROM {c}.gold.dm_clasificacion) =
        2 * (SELECT COUNT(*) FROM {silver} WHERE division IN ('SP1', 'SP2')) THEN 0 ELSE 1 END""",
}
for mart in ["dm_clasificacion", "dm_rendimiento_equipo", "dm_tendencias_temporada"]:
    pruebas[f"gold: {mart} con datos"] = f"SELECT CASE WHEN COUNT(*) > 0 THEN 0 ELSE 1 END FROM {c}.gold.{mart}"

# COMMAND ----------

resultados = []
for nombre, sql in pruebas.items():
    fallos = int(spark.sql(sql).first()[0])
    resultados.append((nombre, fallos, "OK" if fallos == 0 else "FALLO"))

display(spark.createDataFrame(resultados, "prueba string, incumplimientos long, estado string"))

fallidas = [r[0] for r in resultados if r[2] == "FALLO"]
assert not fallidas, f"Pruebas fallidas: {fallidas}"
print(f"Las {len(resultados)} pruebas han pasado")
