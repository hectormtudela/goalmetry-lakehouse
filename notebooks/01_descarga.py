# Databricks notebook source
# MAGIC %md
# MAGIC # 01 · Descarga de datos al volumen
# MAGIC Fuente: https://www.football-data.co.uk/spainm.php
# MAGIC
# MAGIC | Lote | Contenido |
# MAGIC |---|---|
# MAGIC | lote_01 | Histórico + temporada actual hasta el 31/10/2026 |
# MAGIC | lote_02 | Temporada actual completa (partidos nuevos y repetidos) |
# MAGIC | lote_pruebas | Filas **sintéticas** erróneas |
# MAGIC | lote_03 | Corrección **sintética** de un partido de prueba |

# COMMAND ----------

dbutils.widgets.text("catalogo", "goalmetry")
dbutils.widgets.text("lote", "lote_01")
catalogo = dbutils.widgets.get("catalogo")
lote = dbutils.widgets.get("lote").strip()

# COMMAND ----------

import os
import time
import urllib.request
from datetime import date, datetime

URL = "https://www.football-data.co.uk/mmz4281/{temporada}/{division}.csv"
PRIMER_ANIO = {"SP1": 1993, "SP2": 1996}
ANIO_ACTUAL = 2026
FECHA_CORTE = date(2026, 10, 31)

CABECERA = "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HS,AS,HST,AST"
SINTETICOS = {
    "lote_pruebas": [
        "PRUEBA,01/11/2026,Equipo A,Equipo B,2,1,H,10,8,5,3",   # valido
        "PRUEBA,01/11/2026,Equipo A,Equipo B,2,1,H,10,8,5,3",   # duplicado
        "PRUEBA,02/11/2026,,Equipo C,1,0,H,5,5,2,2",            # falta equipo
        "PRUEBA,03/11/2026,Equipo C,Equipo D,-1,0,A,5,5,2,2",   # goles negativos
        "PRUEBA,04/11/2026,Equipo D,Equipo A,3,0,A,5,5,3,1",    # resultado incoherente
        "PRUEBA,05/11/2026,Equipo B,Equipo B,0,0,D,5,5,2,2",    # mismo equipo
        "PRUEBA,31/02/2026,Equipo C,Equipo A,1,1,D,5,5,2,2",    # fecha imposible
        "PRUEBA,06/11/2026,Equipo D,Equipo C,1,1,D,4,6,7,2",    # valido con aviso
    ],
    "lote_03": ["PRUEBA,01/11/2026,Equipo A,Equipo B,3,1,H,11,8,6,3"],
}
LOTES = ["lote_01", "lote_02", *SINTETICOS]

if lote not in LOTES:
    raise ValueError(f"Lote desconocido: '{lote}'. Valores admitidos: {LOTES}")

destino = f"/Volumes/{catalogo}/bronze/landing/{lote}"
os.makedirs(destino, exist_ok=True)

# COMMAND ----------

def codigo_temporada(anio):
    return f"{anio % 100:02d}{(anio + 1) % 100:02d}"


def leer_fecha(texto):
    for formato in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(texto.strip(), formato).date()
        except ValueError:
            pass
    return None


def cortar_por_fecha(contenido, corte):
    lineas = contenido.splitlines(keepends=True)
    columna = lineas[0].decode("latin-1").strip().split(",").index("Date")
    salida = [lineas[0]]
    for linea in lineas[1:]:
        campos = linea.decode("latin-1").split(",")
        fecha = leer_fecha(campos[columna]) if len(campos) > columna else None
        if fecha and fecha <= corte:
            salida.append(linea)
    return b"".join(salida)


def descargar(url):
    peticion = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return respuesta.read()

# COMMAND ----------

if lote in SINTETICOS:
    with open(f"{destino}/PRUEBA_2627.csv", "w", encoding="latin-1") as f:
        f.write("\n".join([CABECERA, *SINTETICOS[lote]]) + "\n")
else:
    errores = []
    for division, primero in PRIMER_ANIO.items():
        if lote == "lote_02":
            primero = ANIO_ACTUAL
        for anio in range(primero, ANIO_ACTUAL + 1):
            temporada = codigo_temporada(anio)
            ruta = f"{destino}/{division}_{temporada}.csv"
            if os.path.exists(ruta):
                continue  # ya descargado: reejecutar no cambia el lote
            try:
                contenido = descargar(URL.format(temporada=temporada, division=division))
                if lote == "lote_01" and anio == ANIO_ACTUAL:
                    contenido = cortar_por_fecha(contenido, FECHA_CORTE)
                with open(ruta, "wb") as f:
                    f.write(contenido)
                time.sleep(0.5)
            except Exception as error:
                errores.append(f"{division}_{temporada}: {error}")
    if errores:
        raise RuntimeError(f"Fallaron {len(errores)} descargas. Primeras: {errores[:3]}")

# COMMAND ----------

ficheros = sorted(f for f in os.listdir(destino) if f.endswith(".csv"))
print(f"{lote}: {len(ficheros)} ficheros en {destino}")
print(ficheros)
