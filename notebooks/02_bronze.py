# Databricks notebook source
# MAGIC %md
# MAGIC # 02 · Bronze (bloque C)
# MAGIC Carga los CSV como texto, sin transformar. Las columnas cambian entre temporadas: se leen fichero
# MAGIC a fichero y las que faltan quedan nulas. Reejecutar un lote no duplica filas.

# COMMAND ----------

dbutils.widgets.text("catalogo", "goalmetry")
dbutils.widgets.text("lote", "lote_01")
catalogo = dbutils.widgets.get("catalogo")
lote = dbutils.widgets.get("lote").strip()

# COMMAND ----------

import os
from functools import reduce
from pyspark.sql import functions as F

COLUMNAS = ["Div", "Date", "Time", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", "HTHG", "HTAG", "HTR",
            "HS", "AS", "HST", "AST", "HC", "AC", "HF", "AF", "HY", "AY", "HR", "AR"]

ruta = f"/Volumes/{catalogo}/bronze/landing/{lote}"
tabla = f"{catalogo}.bronze.partidos_raw"

ficheros = sorted(f for f in os.listdir(ruta) if f.endswith(".csv")) if os.path.isdir(ruta) else []
if not ficheros:
    raise FileNotFoundError(f"No hay ficheros CSV en {ruta}")

# COMMAND ----------

def leer(nombre):
    df = spark.read.option("header", True).option("encoding", "ISO-8859-1").csv(f"{ruta}/{nombre}")
    limpios = {c: c.replace("ï»¿", "").replace("﻿", "").strip() for c in df.columns}
    columnas = []
    for columna in COLUMNAS:
        origen = next((o for o, limpio in limpios.items() if limpio == columna), None)
        valor = F.col(f"`{origen}`") if origen else F.lit(None)
        columnas.append(valor.cast("string").alias(columna))
    return df.select(*columnas, F.lit(nombre).alias("_fichero"))


entrada = (reduce(lambda a, b: a.unionByName(b), [leer(f) for f in ficheros])
           .withColumn("_lote", F.lit(lote))
           .withColumn("_fecha_carga", F.current_timestamp()))

if spark.catalog.tableExists(tabla):
    spark.sql(f"DELETE FROM {tabla} WHERE _lote = '{lote}'")
entrada.write.mode("append").saveAsTable(tabla)
spark.sql(f"COMMENT ON TABLE {tabla} IS 'Partidos tal como llegan en los CSV'")

# COMMAND ----------

display(spark.table(tabla).groupBy("_lote").agg(F.countDistinct("_fichero").alias("ficheros"),
                                                F.count("*").alias("filas")).orderBy("_lote"))

# COMMAND ----------

display(spark.table(tabla).filter(F.col("_lote") == lote).limit(20))
