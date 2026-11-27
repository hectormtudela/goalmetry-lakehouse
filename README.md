# Goalmetry Lakehouse

Proyecto final DP-750 (Práctica 17) · Héctor Miguel Tudela · Máster Big Data & IA, Tajamar

## 1. Descripción

Pipeline de datos en **Azure Databricks** sobre resultados de la Primera (`SP1`) y Segunda (`SP2`) división española. Descarga los CSV de cada temporada, valida y deduplica los partidos, los carga de forma incremental en Delta Lake y publica **tres data marts**: clasificación, rendimiento por equipo y tendencias por temporada.

**Fuente de datos:** [football-data.co.uk](https://www.football-data.co.uk/spainm.php) (`SP1` desde 1993/94 y `SP2` desde 1996/97, hasta 2026/27). La web no publica unas condiciones de uso formales, así que se cita la fuente y **no se versionan los CSV descargados**. Solo hay datos de equipos y partidos, sin datos personales.

| Bloque DP-750 | Qué se implementa | Evidencia |
|---|---|---|
| A · Entorno y Unity Catalog | Catálogo, 4 esquemas, volumen, tablas administradas y vista; cómputo Serverless | `02`, `03b` |
| B · Seguridad y gobierno | Vista restringida, `GRANT`/`REVOKE`, comentarios, etiquetas y linaje | `08a`–`08i` |
| C · Ingesta y transformación | CSV → Bronze → Silver → Gold con PySpark | `03a`–`03f` |
| D · Delta e incremental | `MERGE` por clave de negocio, historial Delta, 3 data marts | `04a`–`04e`, `05b` |
| E · Calidad | 7 reglas de rechazo, 1 aviso, tabla de rechazos y métricas | `03d`, `05a` |
| F · Orquestación | Lakeflow Job de 6 tareas, reintento, fallo provocado y reparación | `06a`–`07g` |
| G · Optimización | Medición antes y después de *liquid clustering* (sin mejora atribuible) | `09a`–`09h` |
| H · Ciclo de vida (parcial) | Git, parámetros, pruebas automáticas y pasos de reproducción. Sin Asset Bundles ni CI/CD | `06c`, `10a` |

Las evidencias son las capturas de [`docs/capturas/`](docs/capturas/README.md).

**Documentación:** [informe técnico (PDF)](docs/goalmetry_informe.pdf) · [presentación](presentation/goalmetry_presentacion.pptx) · [guía paso a paso](docs/guia.md) · [capturas](docs/capturas/README.md)

## 2. Arquitectura

![Arquitectura](docs/arquitectura.png)

| Notebook | Función |
|---|---|
| `00_setup` | Crea catálogo, esquemas y volumen |
| `01_descarga` | Descarga el lote indicado en `bronze.landing` |
| `02_bronze` | Carga los CSV como texto en `bronze.partidos_raw` |
| `03_silver` | Tipado, calidad, deduplicación y `MERGE` en `silver.partidos` |
| `04_gold` | Genera los tres data marts |
| `05_seguridad` | Vista, privilegios, comentarios y etiquetas |
| `06_optimizacion` | Medición antes y después de la optimización |
| `07_tests` | 11 pruebas; si una falla, falla el Job |

## 3. Tecnologías

- **Azure Databricks** con cómputo **Serverless**
- **Unity Catalog**: catálogo, esquemas, volumen, tablas, vista, privilegios, etiquetas y linaje
- **Delta Lake**: `MERGE`, `DESCRIBE HISTORY`, *liquid clustering* y `OPTIMIZE`
- **PySpark**, **Spark SQL** y **Python**
- **Lakeflow Jobs**
- **GitHub**

## 4. Instalación y configuración

**Repositorio:** [github.com/hectormtudela/goalmetry-lakehouse](https://github.com/hectormtudela/goalmetry-lakehouse) (privado).

### Requisitos

- Workspace de Databricks con Unity Catalog y cómputo Serverless.
- Permiso para crear catálogos y grupos.
- Salida a Internet desde el cómputo hacia `www.football-data.co.uk`.

### Pasos

1. Importa los ficheros de [`notebooks/`](notebooks/README.md) en una carpeta del workspace.
2. Ejecuta `00_setup` (crea todo bajo el catálogo `goalmetry`).
3. Ejecuta `01` → `02` → `03` → `04` con `lote = lote_01`.
4. Repite con `lote = lote_02` (carga incremental).
5. Repite `01` → `03` con `lote_pruebas` y después con `lote_03` (datos sintéticos).
6. Crea el Job según [`jobs/README.md`](jobs/README.md) y ejecútalo.
7. Crea el grupo de cuenta `goalmetry_analysts` (**Configuración → Identidad y acceso → Grupos**) y ejecuta `05_seguridad`.
8. Opcional: ejecuta `06_optimizacion` **una sola vez**.

Configuración manual (no incluida en el código): el grupo de cuenta y el Job. La guía detallada está en [`docs/guia.md`](docs/guia.md).

### Parámetros

| Parámetro | Valor por defecto | Valores |
|---|---|---|
| `catalogo` | `goalmetry` | Nombre del catálogo |
| `lote` | `lote_01` | `lote_01`, `lote_02`, `lote_pruebas`, `lote_03` |
| `grupo` (solo `05`) | `goalmetry_analysts` | Grupo que recibe los privilegios |

## 5. Datos y modelo

| Lote | Contenido | Origen |
|---|---|---|
| `lote_01` | Histórico + temporada 2026/27 hasta el 31/10/2026 (65 ficheros) | Real |
| `lote_02` | Temporada 2026/27 completa (2 ficheros) | Real |
| `lote_pruebas` | 8 filas con errores | **Sintético** |
| `lote_03` | Corrección de un partido de prueba | **Sintético** |

| Tabla o vista | Grano | Contenido |
|---|---|---|
| `bronze.partidos_raw` | Fila de CSV | 23 columnas como texto + fichero, lote y fecha de carga |
| `silver.partidos` | Partido | 32 columnas tipadas y derivadas |
| `ops.partidos_rechazados` | Fila rechazada | Motivos y valores originales |
| `ops.metricas_calidad` | Ejecución de `03` | Leídos, rechazados, duplicados, válidos, avisos, nuevos, modificados, sin cambios |
| `ops.metricas_optimizacion` | Medición | Tiempos, filas, ficheros y bytes |
| `gold.dm_clasificacion` | División, temporada y equipo | Partidos, goles, puntos y posición |
| `gold.dm_rendimiento_equipo` | + local o visitante | Puntos, goles, tiros y tarjetas |
| `gold.dm_tendencias_temporada` | División y temporada | Goles por partido, % de resultados y tarjetas |
| `gold.v_clasificacion_analistas` | Vista | Clasificación solo de `SP1` salvo para `goalmetry_admins` |

**Clave de negocio:** `division, temporada, fecha, equipo_local, equipo_visitante`. El `MERGE` actualiza solo si cambia el hash SHA-256 de los datos e inserta los partidos nuevos.

**Reglas de calidad.** Rechazan la fila: `fila_vacia`, `division_ausente`, `temporada_desconocida`, `fecha_invalida`, `equipo_ausente`, `goles_invalidos`, `mismo_equipo` y `resultado_incoherente`. Solo avisa: `tiros_puerta_mayor_que_tiros`. (`fila_vacia` sustituye al resto de motivos en las filas sin datos.)

**Puntos:** 2 por victoria hasta 1994/95 y 3 desde 1995/96. La posición ordena por puntos, diferencia de goles y goles a favor.

## 6. Ejemplos de ejecución

Ejecutado el 27/11/2026.

### Cargas

| Lote | Leídos | Rechazados | Duplicados | Válidos | Avisos | Nuevos | Modificados | Sin cambios |
|---|---|---|---|---|---|---|---|---|
| `lote_01` | 27.672 | 961 | 0 | 26.711 | 1 | 26.711 | 0 | 0 |
| `lote_02` | 291 | 0 | 0 | 291 | 0 | 62 | 0 | 229 |
| `lote_pruebas` | 8 | 5 | 1 | 2 | 1 | 2 | 0 | 0 |
| `lote_03` | 1 | 0 | 0 | 1 | 0 | 0 | 1 | 0 |

- `silver.partidos`: 26.773 filas tras `lote_02` y 26.775 con los dos partidos de prueba.
- Los 961 rechazos de `lote_01` son filas vacías.
- `lote_pruebas` produce un rechazo por cada motivo: mismo equipo, goles inválidos, equipo ausente, resultado incoherente y fecha inválida.
- `lote_03` cambia Equipo A – Equipo B de 2-1 a 3-1 sin crear otra fila.

### Consulta de la clasificación

```sql
SELECT posicion, equipo, jugados, puntos
FROM goalmetry.gold.dm_clasificacion
WHERE division = 'SP1' AND temporada = '2026/27'
ORDER BY posicion
LIMIT 3;
```

| Equipo | `lote_01` (jugados / puntos) | Tras `lote_02` (jugados / puntos) |
|---|---|---|
| Barcelona | 11 / 30 | 13 / 36 |
| Real Madrid | 10 / 24 | 13 / 33 |
| Ath Madrid | 11 / 28 | 13 / 31 |

### Job

| Ejecución | Resultado |
|---|---|
| `919659850362445` | Correcta, 6 de 6 tareas, 2 min 21 s, 11 de 11 pruebas |
| `813335922442805` con `lote_99` | `descarga` falla en el intento y en el reintento; las 4 siguientes no se ejecutan |
| La misma, reparada con `lote_02` | Correcta |

### Seguridad

| Origen | `SP1` | `SP2` |
|---|---|---|
| Tabla `dm_clasificacion` | 684 | 680 |
| Vista `v_clasificacion_analistas` | 684 | 0 |

### Optimización

| Medida | Antes | Después |
|---|---|---|
| Tiempos en el cliente (s) | 1,101 · 0,526 · 0,495 | 0,483 · 0,467 · 0,471 |
| Mediana (s) | 0,526 | 0,471 |
| Ficheros / bytes de la tabla | 1 / 780.104 | 1 / 780.104 |
| Bytes leídos / podados | 761,82 KB / 0 | 761,82 KB / 0 |

**No hay mejora atribuible a la optimización:** la tabla es un único fichero de menos de 1 MB, `OPTIMIZE FULL` no añadió ni eliminó ficheros y las dos consultas leen lo mismo, desde caché. La diferencia es compatible con la variación normal.

## 7. Conclusiones

El pipeline carga el histórico, incorpora partidos nuevos sin duplicar, corrige un registro modificado, separa las filas erróneas y se detiene cuando falla una tarea.

### Limitaciones

- Solo hay una identidad: los permisos se comprueban con la vista y `SHOW GRANTS`, sin iniciar sesión como analista. El grupo `goalmetry_admins` no se ha creado.
- La restricción de `SP2` solo se aplica a la clasificación; los otros dos marts concedidos al grupo incluyen ambas divisiones.
- La fecha forma parte de la clave: si la fuente corrigiera la fecha de un partido, se insertaría como otro.
- Los lotes son fijos y `01_descarga` no vuelve a bajar un fichero existente. Para datos más recientes habría que definir un lote nuevo.
- `04_gold` sobrescribe los marts. No se ha comprobado si conserva los comentarios y etiquetas; tras relanzar el Job conviene revisar y ejecutar `05`.
- La clasificación no aplica el desempate particular ni sanciones.
- Las cifras corresponden a la descarga del 27/11/2026; una reproducción posterior dará más partidos en `lote_02` y la fuente puede revisar datos antiguos.

### Mejoras

Lotes por fecha de descarga, filtro de filas común a todos los marts, pruebas con una segunda identidad, Databricks Asset Bundles con CI y programación del Job.

### Coste y seguridad

Sin contraseñas, tokens ni claves en el código. El Job no tiene programación ni disparadores, no hay SQL warehouses y solo aparecen los cómputos Serverless por defecto (capturas `07f`, `11a`, `11b`). En las capturas publicadas se han tapado las direcciones de correo, los identificadores de usuario y un nombre ajeno al proyecto.
