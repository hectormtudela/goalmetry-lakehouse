# Notebooks

Formato fuente de Databricks (`.py`). Importar desde **Workspace → Importar**. Todos usan cómputo Serverless.

| Orden | Notebook | Parámetros | En el Job | Bloque |
|---|---|---|---|---|
| 1 | `00_setup.py` | `catalogo` | Sí | A |
| 2 | `01_descarga.py` | `catalogo`, `lote` | Sí | C |
| 3 | `02_bronze.py` | `catalogo`, `lote` | Sí | C |
| 4 | `03_silver.py` | `catalogo`, `lote` | Sí | C, D, E |
| 5 | `04_gold.py` | `catalogo` | Sí | C, D |
| 6 | `07_tests.py` | `catalogo` | Sí | E, H |
| Manual | `05_seguridad.py` | `catalogo`, `grupo` | No | B |
| Manual, una vez | `06_optimizacion.py` | `catalogo` | No | G |

- `05_seguridad` necesita que exista el grupo de cuenta indicado.
- `06_optimizacion` modifica el diseño de `silver.partidos`; la medición "antes" solo tiene sentido la primera vez.
