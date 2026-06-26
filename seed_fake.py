"""Genera datos FALSOS pero realistas para probar el pipeline sin scrapear Uber.

Modelo de precio:
- base segun la distancia del viaje
- mas caro en hora pico (8-9h y 18-20h)
- mas caro los findes (vie noche, sab, dom)
- mas barato de madrugada (2-5h)
- ruido aleatorio para que no sea perfecto
"""
import random
from datetime import datetime, timedelta

import db

PRECIO_BASE = 2800           # ARS para el viaje tipo
ORIGEN = "Obelisco, CABA"
DESTINO = "Bella Vista, BA"


def multiplicador_hora(hora):
    if 2 <= hora <= 5:
        return 0.75            # madrugada: barato
    if hora in (8, 9) or 18 <= hora <= 20:
        return 1.45            # hora pico
    if 6 <= hora <= 7 or hora in (10, 11):
        return 1.15
    return 1.0


def multiplicador_dia(dow):
    # 4=viernes, 5=sabado, 6=domingo
    if dow == 5:
        return 1.30
    if dow in (4, 6):
        return 1.15
    return 1.0


def precio_simulado(ts):
    mult = multiplicador_hora(ts.hour) * multiplicador_dia(ts.weekday())
    ruido = random.uniform(0.92, 1.08)
    return round(PRECIO_BASE * mult * ruido)


def generar(dias=21, cada_horas=1):
    """Genera 'dias' de datos, un registro cada 'cada_horas' horas."""
    db.init_db()
    inicio = datetime.now() - timedelta(days=dias)
    ts = inicio
    n = 0
    fin = datetime.now()
    while ts < fin:
        db.guardar_precio(
            precio_simulado(ts), producto="uberx",
            origen=ORIGEN, destino=DESTINO, ts=ts, fuente="fake",
        )
        n += 1
        ts += timedelta(hours=cada_horas)
    return n


if __name__ == "__main__":
    creados = generar(dias=21, cada_horas=1)
    print(f"Generados {creados} registros falsos. Total en DB: {db.contar()}")
