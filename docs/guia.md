# Goalmetry Lakehouse · Guía paso a paso en Databricks

Workspace: `adb-dp750`. Cómputo: **Serverless**.
Cada paso incluye sus capturas, guardadas en [`docs/capturas/`](capturas/README.md) (datos personales tapados).

## 1. Importar los notebooks
**Workspace → tu usuario → Crear → Carpeta** `goalmetry`. Dentro: **⋮ → Importar → Archivo** y elige `goalmetry_notebooks.zip`. Si no admite el zip, descomprímelo e importa los ficheros `.py`.

📸 **Captura:** la carpeta con los notebooks `00` a `07`.

*Notebooks importados*

![Notebooks importados](capturas/01-importar.png)

## 2. Unity Catalog (bloque A)
Abre `00_setup`, conecta **Serverless** y pulsa **Ejecutar todo**.
Si falla al crear el catálogo por falta de almacenamiento (*storage root*), créalo desde **Catálogo → Crear catálogo** eligiendo una ubicación y vuelve a ejecutar.

📸 **Captura:** el resultado de `SHOW SCHEMAS` con `bronze`, `silver`, `gold` y `ops`.

*Esquemas del catálogo goalmetry*

![Esquemas del catálogo goalmetry](capturas/02-schemas.png)

## 3. Carga inicial (bloques C y D)
Ejecuta en orden `01_descarga`, `02_bronze`, `03_silver` y `04_gold` con `lote = lote_01`.

- `01` debe terminar con **65 ficheros**.
- Si `01` falla por conexión, ejecuta en tu PC `python scripts/descargar_datos.py` y sube las carpetas `lote_01` y `lote_02` a **Catálogo → goalmetry → bronze → landing**. Después repite `01`.

📸 **Capturas:**
- El volumen con los ficheros.
- `02`: filas por lote.
- `03`: métricas (anota `leidos`, `rechazados`, `validos`, `nuevos`) y rechazos por motivo.
- `04`: clasificación 2026/27 y tendencias.

*01: 65 ficheros descargados*

![01: 65 ficheros descargados](capturas/03a-descarga-65-ficheros.png)

*CSV en el volumen bronze.landing*

![CSV en el volumen bronze.landing](capturas/03b-volumen-ficheros.png)

*02: 27.672 filas en bronze*

![02: 27.672 filas en bronze](capturas/03c-bronze-filas-lote01.png)

*03: métricas y 961 rechazos*

![03: métricas y 961 rechazos](capturas/03d-silver-metricas-rechazos-lote01.png)

*04: clasificación 2026/27*

![04: clasificación 2026/27](capturas/03e-gold-clasificacion-lote01.png)

*04: tendencias por temporada*

![04: tendencias por temporada](capturas/03f-gold-tendencias.png)

## 4. Segunda carga (bloque D)
Cambia el widget a `lote = lote_02` y ejecuta `01`, `02`, `03` y `04`.

📸 **Capturas:** métricas de `03` con `nuevos` y `sin_cambios` (demuestra que no duplica), total de filas en silver y `DESCRIBE HISTORY`.

*01: 2 ficheros de lote_02*

![01: 2 ficheros de lote_02](capturas/04a-descarga-lote02.png)

*02: filas por lote*

![02: filas por lote](capturas/04b-bronze-filas-lote02.png)

*03: 62 nuevos y 229 sin cambios*

![03: 62 nuevos y 229 sin cambios](capturas/04c-silver-metricas-lote02.png)

*26.773 filas en silver e historial Delta*

![26.773 filas en silver e historial Delta](capturas/04d-silver-total-historial.png)

*04: clasificación actualizada*

![04: clasificación actualizada](capturas/04e-gold-clasificacion-lote02.png)

## 5. Calidad y actualización (bloques E y D)
Con `lote = lote_pruebas`, ejecuta `01`, `02` y `03`. Resultado esperado:

| leidos | rechazados | duplicados | validos | avisos | nuevos |
|---|---|---|---|---|---|
| 8 | 5 | 1 | 2 | 1 | 2 |

📸 **Captura:** métricas y los 5 motivos de rechazo.

*lote_pruebas: métricas y motivos de rechazo*

![lote_pruebas: métricas y motivos de rechazo](capturas/05a-calidad-metricas-rechazos.png)

Repite con `lote = lote_03`: debe salir `modificados = 1`, y el partido Equipo A - Equipo B pasa de 2-1 a 3-1.

📸 **Captura:** métricas y la tabla de partidos de prueba.

*lote_03: 1 modificado*

![lote_03: 1 modificado](capturas/05b-lote03-modificados.png)

*Partido corregido de 2-1 a 3-1*

![Partido corregido de 2-1 a 3-1](capturas/05c-partidos-prueba.png)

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
- En `descarga`: **Reintentos** =
