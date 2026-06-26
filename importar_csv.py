"""Importa precios desde un CSV a la DB evitando duplicados.

Formatos de CSV aceptados
─────────────────────────
Opción A — columna combinada:
    fecha_hora,precio
    2025-06-20 08:30,3200

Opción B — columnas separadas:
    fecha,hora,precio
    2025-06-20,08:30,3200

La columna de fecha/hora también puede llamarse: ts, timestamp, datetime.
La columna precio debe llamarse: precio.

Uso:
    python importar_csv.py precios.csv
"""
import sys
from pathlib import Path

import pandas as pd

import db

NOMBRES_TS = ("fecha_hora", "ts", "timestamp", "datetime")


def _detectar_col_ts(df):
    """Devuelve el nombre de la columna datetime, creándola si hace falta."""
    for nombre in NOMBRES_TS:
        if nombre in df.columns:
            return nombre
    if "fecha" in df.columns and "hora" in df.columns:
        df["fecha_hora"] = df["fecha"].astype(str) + " " + df["hora"].astype(str)
        return "fecha_hora"
    raise SystemExit(
        "No se encontró columna de fecha/hora.\n"
        "Usá 'fecha_hora' (o 'ts'/'timestamp'/'datetime'), o columnas 'fecha' + 'hora'."
    )


def _timestamps_existentes():
    """Devuelve el set de ts ISO ya almacenados en la DB."""
    with db.conectar() as con:
        filas = con.execute("SELECT ts FROM precios WHERE fuente = 'real'").fetchall()
    return {f[0] for f in filas}


def importar(path: Path):
    db.init_db()

    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()

    if "precio" not in df.columns:
        raise SystemExit("El CSV debe tener una columna 'precio'.")

    col_ts = _detectar_col_ts(df)
    existentes = _timestamps_existentes()

    nuevos = omitidos = errores = 0
    for _, fila in df.iterrows():
        try:
            ts = pd.to_datetime(fila[col_ts]).to_pydatetime()
            precio = int(fila["precio"])
        except Exception as exc:
            print(f"  [!] Fila ignorada ({exc}): {fila.to_dict()}")
            errores += 1
            continue

        ts_iso = ts.isoformat(timespec="seconds")
        if ts_iso in existentes:
            omitidos += 1
            continue

        db.guardar_precio(precio, ts=ts, fuente="real")
        existentes.add(ts_iso)  # evita duplicados dentro del mismo CSV
        nuevos += 1

    print(f"Importados : {nuevos}")
    print(f"Duplicados : {omitidos}")
    print(f"Errores    : {errores}")
    print(f"Total en DB: {db.contar()}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Uso: python importar_csv.py archivo.csv")
    importar(Path(sys.argv[1]))
