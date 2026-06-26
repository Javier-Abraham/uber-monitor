"""Analiza los precios guardados: que hora y dia conviene mas."""
import sys
import pandas as pd

import db

DIAS = ["Lun", "Mar", "Mie", "Jue", "Vie", "Sab", "Dom"]


def cargar_df(incluir_fake=False):
    where = "" if incluir_fake else "WHERE fuente = 'real'"
    with db.conectar() as con:
        df = pd.read_sql_query(f"SELECT * FROM precios {where}", con)
    if df.empty:
        msg = "No hay datos reales. Usá --todos para incluir fake, o cargá con registrar.py"
        raise SystemExit(msg)
    return df


def resumen(df):
    # Promedio por hora
    por_hora = df.groupby("hora")["precio"].mean().round()
    h_barata = por_hora.idxmin()
    h_cara = por_hora.idxmax()

    # Promedio por dia
    por_dia = df.groupby("dow")["precio"].mean().round()
    d_barato = por_dia.idxmin()
    d_caro = por_dia.idxmax()

    # Combinacion dia+hora mas barata
    combo = df.groupby(["dow", "hora"])["precio"].mean().round()
    mejor = combo.idxmin()
    peor = combo.idxmax()

    print("=" * 48)
    print(f"Registros analizados: {len(df)}")
    print("-" * 48)
    print(f"Hora mas barata:  {h_barata:02d}:00  (~${int(por_hora[h_barata])})")
    print(f"Hora mas cara:    {h_cara:02d}:00  (~${int(por_hora[h_cara])})")
    print(f"Dia mas barato:   {DIAS[d_barato]}    (~${int(por_dia[d_barato])})")
    print(f"Dia mas caro:     {DIAS[d_caro]}    (~${int(por_dia[d_caro])})")
    print("-" * 48)
    print(f"MEJOR momento:  {DIAS[mejor[0]]} {mejor[1]:02d}:00  (~${int(combo[mejor])})")
    print(f"PEOR momento:   {DIAS[peor[0]]} {peor[1]:02d}:00  (~${int(combo[peor])})")
    print("=" * 48)


def tabla_dia_hora(df):
    """Tabla pivote dia x hora con precio promedio."""
    piv = df.pivot_table(index="dow", columns="hora",
                         values="precio", aggfunc="mean").round()
    piv.index = [DIAS[i] for i in piv.index]
    return piv


if __name__ == "__main__":
    incluir_fake = "--todos" in sys.argv
    if incluir_fake:
        print("(Incluyendo registros fake)\n")
    df = cargar_df(incluir_fake)
    resumen(df)
    print("\nTabla promedio dia x hora (algunas horas):")
    piv = tabla_dia_hora(df)
    cols = [h for h in [3, 8, 13, 19, 23] if h in piv.columns]
    print(piv[cols].to_string())
