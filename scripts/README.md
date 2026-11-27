# Scripts

`descargar_datos.py` es una **alternativa local** a `01_descarga` por si el cómputo no tiene salida a Internet. En la ejecución del proyecto no ha hecho falta: la descarga se hizo desde Databricks.

```bash
python scripts/descargar_datos.py
```

Ejecutar desde la raíz del repositorio. Genera `data/raw/lote_01` y `data/raw/lote_02` (ignorados por Git); después se suben al volumen `goalmetry.bronze.landing`.

Se ha probado solo con datos simulados.
