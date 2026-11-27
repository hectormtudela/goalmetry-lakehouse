# Databricks notebook source
# MAGIC %md
# MAGIC # 00 · Unity Catalog (bloque A)
# MAGIC Crea el catálogo, los esquemas y el volumen de entrada. Todos los objetos son *managed*.

# COMMAND ----------

dbutils.widgets.text("catalogo", "goalmetry")
catalogo = dbutils.widgets.get("catalogo")

# COMMAND ----------

spark.sql(f"CREATE CATALOG IF NOT EXISTS {catalogo} COMMENT 'Proyecto final DP-750: Goalmetry'")

for esquema, comentario in [
    ("bronze", "Datos originales"),
    ("silver", "Datos limpios y validados"),
    ("gold", "Data marts"),
    ("ops", "Rechazos y metricas"),
]:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalogo}.{esquema} COMMENT '{comentario}'")

spark.sql(f"CREATE VOLUME IF NOT EXISTS {catalogo}.bronze.landing COMMENT 'CSV de entrada'")

# COMMAND ----------

display(spark.sql(f"SHOW SCHEMAS IN {catalogo}"))
