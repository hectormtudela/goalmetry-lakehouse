# Lakeflow Job `goalmetry_pipeline`

Creado desde la interfaz (**Jobs & Pipelines → Create → Job**). Esta es la configuración para recrearlo.

| Tarea | Notebook | Depende de | Reintentos |
|---|---|---|---|
| `setup` | `00_setup` | — | — |
| `descarga` | `01_descarga` | `setup` | 1 |
| `bronze` | `02_bronze` | `descarga` | — |
| `silver` | `03_silver` | `bronze` | — |
| `gold` | `04_gold` | `silver` | — |
| `tests` | `07_tests` | `gold` | — |

- Cómputo: Serverless.
- Parámetros del job: `catalogo = goalmetry`, `lote = lote_02`.
- Notificación por correo en caso de fallo.
- Sin programación ni disparadores.

## Probar el control de errores

1. **Run now with different settings** con `lote = lote_99`: falla `descarga` con `ValueError: Lote desconocido` y el resto no se ejecuta.
2. **Repair run** con `lote = lote_02`: se repiten las 5 tareas pendientes.

Evidencias: capturas `06a`–`07g` en [`../docs/capturas/`](../docs/capturas/README.md).
