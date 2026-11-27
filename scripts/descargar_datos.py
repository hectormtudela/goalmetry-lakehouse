"""Descarga los CSV de LaLiga (SP1 y SP2) de football-data.co.uk y prepara dos lotes.

lote_01: todo el histórico + temporada actual hasta FECHA_CORTE (carga inicial).
lote_02: fichero completo de la temporada actual (partidos nuevos + repetidos).

Ejecutar desde la raíz del repositorio:  python scripts/descargar_datos.py
"""
import time
import urllib.request
from datetime import date, datetime
from pathlib import Path

URL = "https://www.football-data.co.uk/mmz4281/{temporada}/{division}.csv"
PRIMER_ANIO = {"SP1": 1993, "SP2": 1996}
ANIO_ACTUAL = 2026  # temporada 2026/27
FECHA_CORTE = date(2026, 10, 31)
RAIZ = Path("data/raw")


def codigo_temporada(anio: int) -> str:
    """1999 -> '9900', 2026 -> '2627'."""
    return f"{anio % 100:02d}{(anio + 1) % 100:02d}"


def leer_fecha(texto: str):
    for formato in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(texto.strip(), formato).date()
        except ValueError:
            pass
    return None


def cortar_por_fecha(contenido: bytes, corte: date) -> bytes:
    """Conserva la cabecera y las filas con fecha <= corte, sin modificarlas."""
    lineas = contenido.splitlines(keepends=True)
    columna = lineas[0].decode("latin-1").strip().split(",").index("Date")
    salida = [lineas[0]]
    for linea in lineas[1:]:
        campos = linea.decode("latin-1").split(",")
        fecha = leer_fecha(campos[columna]) if len(campos) > columna else None
        if fecha and fecha <= corte:
            salida.append(linea)
    return b"".join(salida)


def descargar(url: str) -> bytes:
    peticion = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return respuesta.read()


def main() -> None:
    lote_01, lote_02 = RAIZ / "lote_01", RAIZ / "lote_02"
    lote_01.mkdir(parents=True, exist_ok=True)
    lote_02.mkdir(parents=True, exist_ok=True)
    errores = []

    for division, primero in PRIMER_ANIO.items():
        for anio in range(primero, ANIO_ACTUAL + 1):
            temporada = codigo_temporada(anio)
            nombre = f"{division}_{temporada}.csv"
            try:
                contenido = descargar(URL.format(temporada=temporada, division=division))
                if anio == ANIO_ACTUAL:
                    (lote_02 / nombre).write_bytes(contenido)
                    contenido = cortar_por_fecha(contenido, FECHA_CORTE)
                (lote_01 / nombre).write_bytes(contenido)
                print(f"OK    {nombre}")
            except Exception as error:
                errores.append(nombre)
                print(f"ERROR {nombre}: {error}")
            time.sleep(0.5)  # no saturar la web

    print(f"\nlote_01: {len(list(lote_01.glob('*.csv')))} ficheros")
    print(f"lote_02: {len(list(lote_02.glob('*.csv')))} ficheros")
    print(f"Errores: {errores or 'ninguno'}")


if __name__ == "__main__":
    main()
