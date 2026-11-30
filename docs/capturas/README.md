# Goalmetry Lakehouse · Capturas de los pasos 1 a 11

Ejecutado el 27/11/2026 en el workspace `adb-dp750` con compute Serverless.

En las imágenes publicadas se han tapado con un bloque gris las direcciones de correo, los identificadores de usuario y un nombre ajeno al proyecto. No se ha modificado nada más.

## Paso 1 · Importar

| Captura | Qué se ve |
|---|---|
| [`01-importar.png`](01-importar.png) | Los 8 notebooks importados en la carpeta `goalmetry_notebooks` |

## Paso 2 · Unity Catalog

| Captura | Qué se ve |
|---|---|
| [`02-schemas.png`](02-schemas.png) | Esquemas del catálogo `goalmetry`: bronze, silver, gold y ops |

## Paso 3 · Primera carga (`lote_01`)

| Captura | Qué se ve |
|---|---|
| [`03a-descarga-65-ficheros.png`](03a-descarga-65-ficheros.png) | 65 ficheros descargados |
| [`03b-volumen-ficheros.png`](03b-volumen-ficheros.png) | CSV en el volumen `bronze.landing` |
| [`03c-bronze-filas-lote01.png`](03c-bronze-filas-lote01.png) | 27.672 filas en bronze |
| [`03d-silver-metricas-rechazos-lote01.png`](03d-silver-metricas-rechazos-lote01.png) | Métricas de calidad y 961 rechazos por `fila_vacia` |
| [`03e-gold-clasificacion-lote01.png`](03e-gold-clasificacion-lote01.png) | Clasificación de Primera 2026/27 |
| [`03f-gold-tendencias.png`](03f-gold-tendencias.png) | Tendencias por temporada (34 temporadas de SP1) |

## Paso 4 · Carga incremental (`lote_02`)

| Captura | Qué se ve |
|---|---|
| [`04a-descarga-lote02.png`](04a-descarga-lote02.png) | 2 ficheros descargados |
| [`04b-bronze-filas-lote02.png`](04b-bronze-filas-lote02.png) | Filas por lote en bronze (291 en `lote_02`) |
| [`04c-silver-metricas-lote02.png`](04c-silver-metricas-lote02.png) | 62 partidos nuevos y 229 sin cambios |
| [`04d-silver-total-historial.png`](04d-silver-total-historial.png) | 26.773 filas en silver e historial Delta |
| [`04e-gold-clasificacion-lote02.png`](04e-gold-clasificacion-lote02.png) | Clasificación actualizada: Barcelona, 36 puntos en 13 partidos |

## Paso 5 · Calidad y correcciones

| Captura | Qué se ve |
|---|---|
| [`05a-calidad-metricas-rechazos.png`](05a-calidad-metricas-rechazos.png) | `lote_pruebas`: motivos de rechazo |
| [`05b-lote03-modificados.png`](05b-lote03-modificados.png) | `lote_03`: 1 partido modificado |
| [`05c-partidos-prueba.png`](05c-partidos-prueba.png) | Partidos de prueba, con Equipo A – Equipo B corregido a 3-1; 26.775 filas |

### Métricas por lote

| Lote | Leídos | Rechazados | Duplicados | Válidos | Avisos | Nuevos | Modificados | Sin cambios |
|---|---|---|---|---|---|---|---|---|
| lote_01 | 27672 | 961 | 0 | 26711 | 1 | 26711 | 0 | 0 |
| lote_02 | 291 | 0 | 0 | 291 | 0 | 62 | 0 | 229 |
| lote_pruebas | 8 | 5 | 1 | 2 | 1 | 2 | 0 | 0 |
| lote_03 | 1 | 0 | 0 | 1 | 0 | 0 | 1 | 0 |

## Paso 6 · Job `goalmetry_pipeline`

Seis tareas en serie, parámetros `catalogo=goalmetry` y `lote=lote_02`, 1 reintento en `descarga`, aviso de fallo por correo y sin programación.

| Captura | Qué se ve |
|---|---|
| [`06a-job-grafo-parametros.png`](06a-job-grafo-parametros.png) | Grafo de tareas y parámetros del job |
| [`06b-job-ejecucion-correcta.png`](06b-job-ejecucion-correcta.png) | Ejecución `919659850362445` correcta, 6 de 6 tareas |
| [`06c-job-resultado-tests.png`](06c-job-resultado-tests.png) | Las 11 pruebas en OK |

## Paso 7 · Fallo y reparación

| Captura | Qué se ve |
|---|---|
| [`07a-ejecutar-con-lote99.png`](07a-ejecutar-con-lote99.png) | Lanzamiento con `lote=lote_99` |
| [`07b-ejecucion-fallida.png`](07b-ejecucion-fallida.png) | `descarga` falla y las cuatro tareas siguientes no se ejecutan |
| [`07c-error-lote-desconocido.png`](07c-error-lote-desconocido.png) | `ValueError: Lote desconocido: 'lote_99'` |
| [`07d-reparar-con-lote02.png`](07d-reparar-con-lote02.png) | Reparación de 5 tareas con `lote_02` |
| [`07e-reparacion-correcta.png`](07e-reparacion-correcta.png) | Ejecución `813335922442805` reparada correctamente |
| [`07f-historial-ejecuciones.png`](07f-historial-ejecuciones.png) | Historial de ejecuciones, sin programación |
| [`07g-intentos-descarga.png`](07g-intentos-descarga.png) | Intentos de `descarga`: original (fallo), reintento (fallo) y reparación (correcta) |

## Paso 8 · Seguridad y gobierno

| Captura | Qué se ve |
|---|---|
| [`08a-grupo-de-cuenta.png`](08a-grupo-de-cuenta.png) | `goalmetry_analysts`, origen Account, 0 miembros |
| [`08b-tabla-vs-vista.png`](08b-tabla-vs-vista.png) | Tabla: SP1 684 y SP2 680 filas. Vista: solo SP1, 684 |
| [`08c-show-grants-tras-grant.png`](08c-show-grants-tras-grant.png) | `SELECT` sobre `dm_clasificacion` tras el `GRANT` |
| [`08d-show-grants-tras-revoke.png`](08d-show-grants-tras-revoke.png) | Sin filas tras el `REVOKE` |
| [`08e-show-grants-grupo.png`](08e-show-grants-grupo.png) | `USE SCHEMA` en gold y `SELECT` sobre la vista |
| [`08f-comentarios-columnas.png`](08f-comentarios-columnas.png) | Comentarios en `division`, `puntos` y `posicion` |
| [`08g-etiquetas-catalogo.png`](08g-etiquetas-catalogo.png) | Etiquetas `capa:gold` y `dominio:futbol` |
| [`08h-linaje-lista.png`](08h-linaje-lista.png) | Pestaña Lineage de `gold.dm_clasificacion` |
| [`08i-linaje-grafo.png`](08i-linaje-grafo.png) | `bronze.partidos_raw` → `silver.partidos` → `gold.dm_clasificacion` → vista |

**Limitación:** solo hay una identidad, así que no se ha iniciado sesión como analista. El efecto se comprueba con la vista y con `SHOW GRANTS`.

## Paso 9 · Optimización

Cambio en `06_optimizacion`: `OPTIMIZE {tabla}` pasa a `OPTIMIZE {tabla} FULL`. Ejecutado una sola vez.

| Captura | Qué se ve |
|---|---|
| [`09a-linea-optimize-full.png`](09a-linea-optimize-full.png) | Línea modificada |
| [`09b-tabla-antes-despues.png`](09b-tabla-antes-despues.png) | Comparativa antes y después |
| [`09c-optimize-full-metricas.png`](09c-optimize-full-metricas.png) | Salida de `OPTIMIZE FULL`: 0 ficheros añadidos y 0 eliminados |
| [`09d-consultas-antes.png`](09d-consultas-antes.png) | Consultas de la medición anterior |
| [`09e-perfil-antes.png`](09e-perfil-antes.png) | Perfil de la consulta anterior |
| [`09f-consultas-despues.png`](09f-consultas-despues.png) | Consultas de la medición posterior |
| [`09g-perfil-despues.png`](09g-perfil-despues.png) | Perfil de la consulta posterior |
| [`09h-optimize-ficheros-considerados.png`](09h-optimize-ficheros-considerados.png) | `totalConsideredFiles: 1` |

| Medida | Antes | Después |
|---|---|---|
| Tiempos (s) | 1,101 · 0,526 · 0,495 | 0,483 · 0,467 · 0,471 |
| Mediana (s) | 0,526 | 0,471 |
| Filas del resultado | 240 | 240 |
| Ficheros de la tabla | 1 | 1 |
| Bytes de la tabla | 780.104 | 780.104 |
| Perfil: duración de la consulta capturada | 275 ms | 254 ms |
| Perfil: bytes leídos / podados | 761,82 KB / 0 | 761,82 KB / 0 |
| Perfil: leído de caché | 100 % | 100 % |

**Conclusión:** no hay mejora atribuible a la optimización. La tabla ocupa un único fichero de menos de 1 MB, `OPTIMIZE FULL` no reescribió nada y los dos perfiles leen lo mismo. La diferencia de 55 ms entre medianas es compatible con la variación normal y la caché.

## Paso 10 · GitHub

| Captura | Qué se ve |
|---|---|
| [`10a-github-repositorio.png`](10a-github-repositorio.png) | [Repositorio](https://github.com/hectormtudela/goalmetry-lakehouse) privado, rama `main`, estructura de carpetas y primer commit |

## Comprobaciones del paso 11

| Captura | Qué se ve |
|---|---|
| [`07f-historial-ejecuciones.png`](07f-historial-ejecuciones.png) | El job no tiene programación ni disparadores |
| [`11a-sin-sql-warehouses.png`](11a-sin-sql-warehouses.png) | No hay SQL warehouses |
| [`11b-compute-serverless.png`](11b-compute-serverless.png) | La pestaña Serverless solo muestra los dos computes por defecto |
