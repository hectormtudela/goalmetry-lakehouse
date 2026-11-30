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
- En `descarga`: **Reintentos** = 1.
- **Notificaciones:** correo en caso de fallo.

Pulsa **Ejecutar ahora**.

📸 **Capturas:** el grafo de tareas con los parámetros, la ejecución correcta y el resultado de `tests`.

*Grafo de tareas y parámetros*

![Grafo de tareas y parámetros](capturas/06a-job-grafo-parametros.png)

*Ejecución correcta, 6 de 6 tareas*

![Ejecución correcta, 6 de 6 tareas](capturas/06b-job-ejecucion-correcta.png)

*11 de 11 pruebas correctas*

![11 de 11 pruebas correctas](capturas/06c-job-resultado-tests.png)

## 7. Error provocado y reparación (bloque F)
**Ejecutar ahora con parámetros diferentes** y pon `lote` = `lote_99`. Falla `descarga` con *Lote desconocido* y las siguientes no se ejecutan.

📸 **Captura:** la ejecución fallida y el mensaje de error.

*Lanzamiento con lote_99*

![Lanzamiento con lote_99](capturas/07a-ejecutar-con-lote99.png)

*descarga falla y las siguientes no se ejecutan*

![descarga falla y las siguientes no se ejecutan](capturas/07b-ejecucion-fallida.png)

*Error: lote desconocido*

![Error: lote desconocido](capturas/07c-error-lote-desconocido.png)

En esa ejecución, **Reparar ejecución**, cambia `lote` a `lote_02` y confirma.

📸 **Capturas:** la reparación correcta y el historial de ejecuciones.

*Reparación con lote_02*

![Reparación con lote_02](capturas/07d-reparar-con-lote02.png)

*Reparación correcta*

![Reparación correcta](capturas/07e-reparacion-correcta.png)

*Historial de ejecuciones*

![Historial de ejecuciones](capturas/07f-historial-ejecuciones.png)

*Intentos de descarga*

![Intentos de descarga](capturas/07g-intentos-descarga.png)

## 8. Seguridad y gobierno (bloque B)
**Tu usuario → Configuración → Identidad y acceso → Grupos → Agregar grupo:** `goalmetry_analysts`. No te añadas a ningún grupo `goalmetry_admins`. Después ejecuta `05_seguridad`.

📸 **Capturas:** tabla frente a vista (la vista solo muestra `SP1`), `SHOW GRANTS` antes y después del `REVOKE`, etiquetas y comentarios, y la pestaña **Linaje** de `gold.dm_clasificacion`.

*Grupo goalmetry_analysts*

![Grupo goalmetry_analysts](capturas/08a-grupo-de-cuenta.png)

*Tabla frente a vista: la vista solo muestra SP1*

![Tabla frente a vista: la vista solo muestra SP1](capturas/08b-tabla-vs-vista.png)

*SHOW GRANTS tras el GRANT*

![SHOW GRANTS tras el GRANT](capturas/08c-show-grants-tras-grant.png)

*SHOW GRANTS tras el REVOKE*

![SHOW GRANTS tras el REVOKE](capturas/08d-show-grants-tras-revoke.png)

*Privilegios del grupo*

![Privilegios del grupo](capturas/08e-show-grants-grupo.png)

*Comentarios de columnas*

![Comentarios de columnas](capturas/08f-comentarios-columnas.png)

*Etiquetas*

![Etiquetas](capturas/08g-etiquetas-catalogo.png)

*Linaje: lista*

![Linaje: lista](capturas/08h-linaje-lista.png)

*Linaje: grafo*

![Linaje: grafo](capturas/08i-linaje-grafo.png)

Limitación que debes explicar: con una sola identidad, el efecto se comprueba con la vista y con `SHOW GRANTS`, no entrando como analista.

## 9. Optimización (bloque G)
Ejecuta `06_optimizacion` **una sola vez** (usa `OPTIMIZE ... FULL`). Abre el **perfil de consulta** de la medición de antes y de después.

📸 **Capturas:** tabla antes/después y los dos perfiles. Si no mejora, explícalo: la tabla es muy pequeña y apenas hay ficheros que saltar. **Resultado:** mediana de 0,526 a 0,471 s, sin mejora atribuible (un único fichero, `OPTIMIZE FULL` no reescribió nada).

*Línea con OPTIMIZE FULL*

![Línea con OPTIMIZE FULL](capturas/09a-linea-optimize-full.png)

*Comparativa antes y después*

![Comparativa antes y después](capturas/09b-tabla-antes-despues.png)

*OPTIMIZE FULL: 0 ficheros cambiados*

![OPTIMIZE FULL: 0 ficheros cambiados](capturas/09c-optimize-full-metricas.png)

*Consultas de antes*

![Consultas de antes](capturas/09d-consultas-antes.png)

*Perfil de antes*

![Perfil de antes](capturas/09e-perfil-antes.png)

*Consultas de después*

![Consultas de después](capturas/09f-consultas-despues.png)

*Perfil de después*

![Perfil de después](capturas/09g-perfil-despues.png)

*totalConsideredFiles: 1*

![totalConsideredFiles: 1](capturas/09h-optimize-ficheros-considerados.png)

## 10. GitHub (bloque H)
Crea el repositorio [`goalmetry-lakehouse`](https://github.com/hectormtudela/goalmetry-lakehouse) y sube la carpeta del proyecto completa.

```bash
git add .
git commit -m "Proyecto final DP-750: Goalmetry Lakehouse"
git push
```
Si es privado, da acceso al profesor. Cita la fuente de datos: https://www.football-data.co.uk/spainm.php

📸 **Captura:** el repositorio en GitHub.

*Repositorio en GitHub*

![Repositorio en GitHub](capturas/10a-github-repositorio.png)

## 11. Cierre
Comprueba que el job no tiene programación activa y que no queda ningún cómputo o almacén SQL encendido.

*Job sin programación*

![Job sin programación](capturas/07f-historial-ejecuciones.png)

*Sin SQL warehouses*

![Sin SQL warehouses](capturas/11a-sin-sql-warehouses.png)

*Solo los computes Serverless por defecto*

![Solo los computes Serverless por defecto](capturas/11b-compute-serverless.png)
