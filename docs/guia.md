# Goalmetry Lakehouse · Guía paso a paso en Databricks

Workspace: `adb-dp750`. Cómputo: **Serverless**.
Guarda las capturas en `docs/capturas/` con el número del paso (`01-importar.png`, ...).

## 1. Importar los notebooks
**Workspace → tu usuario → Crear → Carpeta** `goalmetry`. Dentro: **⋮ → Importar → Archivo** y elige `goalmetry_notebooks.zip`. Si no admite el zip, descomprímelo e importa los ficheros `.py`.

📸 **Captura:** la carpeta con los notebooks `00` a `07`.

## 2. Unity Catalog (bloque A)
Abre `00_setup`, conecta **Serverless** y pulsa **Ejecutar todo**.
Si falla al crear el catálogo por falta de almacenamiento (*storage root*), créalo desde **Catálogo → Crear catálogo** eligiendo una ubicación y vuelve a ejecutar.

📸 **Captura:** el resultado de `SHOW SCHEMAS` con `bronze`, `silver`, `gold` y `ops`.

## 3. Carga inicial (bloques C y D)
Ejecuta en orden `01_descarga`, `02_bronze`, `03_silver` y `04_gold` con `lote = lote_01`.

- `01` debe terminar con **65 ficheros**.
- Si `01` falla por conexión, ejecuta en tu PC `python scripts/descargar_datos.py` y sube las carpetas `lote_01` y `lote_02` a **Catálogo → goalmetry → bronze → landing**. Después repite `01`.

📸 **Capturas:**
- El volumen con los ficheros.
- `02`: filas por lote.
- `03`: métricas (anota `leidos`, `rechazados`, `validos`, `nuevos`) y rechazos por motivo.
- `04`: clasificación 2026/27 y tendencias.

## 4. Segunda carga (bloque D)
Cambia el widget a `lote = lote_02` y ejecuta `01`, `02`, `03` y `04`.

📸 **Capturas:** métricas de `03` con `nuevos` y `sin_cambios` (demuestra que no duplica), total de filas en silver y `DESCRIBE HISTORY`.

## 5. Calidad y actualización (bloques E y D)
Con `lote = lote_pruebas`, ejecuta `01`, `02` y `03`. Resultado esperado:

| leidos | rechazados | duplicados | validos | avisos | nuevos |
|---|---|---|---|---|---|
| 8 | 5 | 1 | 2 | 1 | 2 |

📸 **Captura:** métricas y los 5 motivos de rechazo.

Repite con `lote = lote_03`: debe salir `modificados = 1`, y el partido Equipo A - Equipo B pasa de 2-1 a 3-1.

📸 **Captura:** métricas y la tabla de partidos de prueba.

## 6. Job (bloque F)
**Jobs y canales → Crear → Job**, nombre `goalmetry_pipeline`. Tareas de tipo Notebook, cómputo Serverless, cada una dependiendo de la anterior:

| Tarea | Notebook |
|---|---|
| setup | `00_setup` |
| descarga | `01_descarga` |
| bronze | `02_bronze` |
| silver | `03_silver` |
| gold | `04_gold` |
| tests | `07_tests` |

- **Parámetros del job:** `catalogo` = `goalmetry`, `lote` = `lote_02`.
- En `descarga`: **Reintentos** = 1.
- **Notificaciones:** correo en caso de fallo.

Pulsa **Ejecutar ahora**.

📸 **Capturas:** el grafo de tareas con los parámetros, la ejecución correcta y el resultado de `tests`.

## 7. Error provocado y reparación (bloque F)
**Ejecutar ahora con parámetros diferentes** y pon `lote` = `lote_99`. Falla `descarga` con *Lote desconocido* y las siguientes no se ejecutan.

📸 **Captura:** la ejecución fallida y el mensaje de error.

En esa ejecución, **Reparar ejecución**, cambia `lote` a `lote_02` y confirma.

📸 **Capturas:** la reparación correcta y el historial de ejecuciones.

## 8. Seguridad y gobierno (bloque B)
**Tu usuario → Configuración → Identidad y acceso → Grupos → Agregar grupo:** `goalmetry_analysts`. No te añadas a ningún grupo `goalmetry_admins`. Después ejecuta `05_seguridad`.

📸 **Capturas:** tabla frente a vista (la vista solo muestra `SP1`), `SHOW GRANTS` antes y después del `REVOKE`, etiquetas y comentarios, y la pestaña **Linaje** de `gold.dm_clasificacion`.

Limitación que debes explicar: con una sola identidad, el efecto se comprueba con la vista y con `SHOW GRANTS`, no entrando como analista.

## 9. Optimización (bloque G)
Ejecuta `06_optimizacion` **una sola vez** (usa `OPTIMIZE ... FULL`). Abre el **perfil de consulta** de la medición de antes y de después.

📸 **Capturas:** tabla antes/después y los dos perfiles. Si no mejora, explícalo: la tabla es muy pequeña y apenas hay ficheros que saltar.

## 10. GitHub (bloque H)
Crea el repositorio [`goalmetry-lakehouse`](https://github.com/hectormtudela/goalmetry-lakehouse) y sube la carpeta del proyecto completa.

```bash
git add .
git commit -m "Proyecto final DP-750: Goalmetry Lakehouse"
git push
```
Si es privado, da acceso al profesor. Cita la fuente de datos: https://www.football-data.co.uk/spainm.php

📸 **Captura:** el repositorio en GitHub.

## 11. Cierre
Comprueba que el job no tiene programación activa y que no queda ningún cómputo o almacén SQL encendido.
