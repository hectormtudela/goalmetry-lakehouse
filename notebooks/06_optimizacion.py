# Databricks notebook source
# MAGIC %md
# MAGIC # 06 · Optimización medida (bloque G)
# MAGIC Misma consulta antes y después de *liquid clustering* y `OPTIMIZE`. Con pocos datos puede no haber
# MAGIC mejora: se documenta el resultado real. Las cachés pueden favorecer ejecuciones repetidas.
# MAGIC **Ejecutar una sola vez**: la medición "antes" solo tiene sentido la primera vez.

# COMMAND ----------

dbutils.widgets.text("catalogo", "goalmetry")
catalogo = dbutils.widgets.get("catalogo")
tabla = f"{catalogo}.silver.partidos"

consulta = f"""
    SELECT temporada, equipo_local, COUNT(*) AS partidos,
           AVG(goles_local) AS goles_medios, AVG(tiros_local) AS tiros_medios
    FROM {tabla}
    WHERE division = 'SP1' AND anio_inicio >= 2015
    GROUP BY temporada, equipo_local
"""

# COMMAND ----------

import time


def medir(fase, repeticiones=3):
    tiempos = []
    for _ in range(repeticiones):
        inicio = time.time()
        filas = len(spark.sql(consulta).collect())
        tiempos.append(round(time.time() - inicio, 3))
    detalle = spark.sql(f"DESCRIBE DETAIL {tabla}").first()
    return (fase, str(tiempos), float(sorted(tiempos)[len(tiempos) // 2]), filas,
            detalle["numFiles"], detalle["sizeInBytes"])


antes = medir("antes")
spark.sql(consulta).explain(True)

# COMMAND ----------

spark.sql(f"ALTER TABLE {tabla} CLUSTER BY (division, anio_inicio)")
display(spark.sql(f"OPTIMIZE {tabla} FULL"))

# COMMAND ----------

despues = medir("despues")
spark.sql(consulta).explain(True)

# COMMAND ----------

resultado = spark.createDataFrame(
    [antes, despues],
    "fase string, tiempos_s string, mediana_s double, filas_resultado long, ficheros long, bytes long")
resultado.write.mode("append").saveAsTable(f"{catalogo}.ops.metricas_optimizacion")
display(resultado)
