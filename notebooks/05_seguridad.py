# Databricks notebook source
# MAGIC %md
# MAGIC # 05 · Seguridad y gobierno (bloque B)
# MAGIC Antes de ejecutar, el grupo `goalmetry_analysts` debe existir.

# COMMAND ----------

dbutils.widgets.text("catalogo", "goalmetry")
dbutils.widgets.text("grupo", "goalmetry_analysts")
catalogo = dbutils.widgets.get("catalogo")
grupo = dbutils.widgets.get("grupo")
gold = f"{catalogo}.gold"

# COMMAND ----------

# MAGIC %md ## Vista restringida: Segunda división solo para `goalmetry_admins`

# COMMAND ----------

spark.sql(f"""
    CREATE OR REPLACE VIEW {gold}.v_clasificacion_analistas
    COMMENT 'Clasificacion con restriccion de filas por grupo' AS
    SELECT * FROM {gold}.dm_clasificacion
    WHERE division = 'SP1' OR is_account_group_member('goalmetry_admins')
""")

display(spark.sql(f"""
    SELECT 'tabla' AS origen, division, COUNT(*) AS filas FROM {gold}.dm_clasificacion GROUP BY division
    UNION ALL
    SELECT 'vista', division, COUNT(*) FROM {gold}.v_clasificacion_analistas GROUP BY division
    ORDER BY origen, division
"""))

# COMMAND ----------

# MAGIC %md ## Privilegios: lectura solo en Gold

# COMMAND ----------

spark.sql(f"GRANT USE CATALOG ON CATALOG {catalogo} TO `{grupo}`")
spark.sql(f"GRANT USE SCHEMA ON SCHEMA {gold} TO `{grupo}`")
for objeto in ["v_clasificacion_analistas", "dm_rendimiento_equipo", "dm_tendencias_temporada"]:
    spark.sql(f"GRANT SELECT ON TABLE {gold}.{objeto} TO `{grupo}`")

# COMMAND ----------

# MAGIC %md ## Demostración de GRANT y REVOKE sobre la tabla sin restringir

# COMMAND ----------

spark.sql(f"GRANT SELECT ON TABLE {gold}.dm_clasificacion TO `{grupo}`")
display(spark.sql(f"SHOW GRANTS ON TABLE {gold}.dm_clasificacion"))

# COMMAND ----------

spark.sql(f"REVOKE SELECT ON TABLE {gold}.dm_clasificacion FROM `{grupo}`")
display(spark.sql(f"SHOW GRANTS ON TABLE {gold}.dm_clasificacion"))

# COMMAND ----------

display(spark.sql(f"SHOW GRANTS `{grupo}` ON SCHEMA {gold}"))

# COMMAND ----------

display(spark.sql(f"SHOW GRANTS `{grupo}` ON TABLE {gold}.v_clasificacion_analistas"))

# COMMAND ----------

# MAGIC %md ## Metadatos y etiquetas

# COMMAND ----------

comentarios = {
    "puntos": "2 por victoria hasta 1994/95 y 3 desde 1995/96",
    "posicion": "Orden por puntos, diferencia de goles y goles a favor",
    "division": "SP1 Primera, SP2 Segunda",
}
for columna, comentario in comentarios.items():
    spark.sql(f"ALTER TABLE {gold}.dm_clasificacion ALTER COLUMN {columna} COMMENT '{comentario}'")

for nombre in ["dm_clasificacion", "dm_rendimiento_equipo", "dm_tendencias_temporada"]:
    spark.sql(f"ALTER TABLE {gold}.{nombre} SET TAGS ('capa' = 'gold', 'dominio' = 'futbol')")

display(spark.sql(f"DESCRIBE TABLE EXTENDED {gold}.dm_clasificacion"))
