"""Recolector manual: carga precios uno por uno hasta escribir 'salir'."""
import db

db.init_db()
print("Ingresá precios de a uno. Escribí 'salir' para terminar.\n")

while True:
    raw = input("Precio actual (ARS) o 'salir': $").strip()
    if raw.lower() == "salir":
        break
    try:
        precio = int(raw)
    except ValueError:
        print(f"  '{raw}' no es un número válido, intentá de nuevo.")
        continue

    db.guardar_precio(precio, fuente="real")
    print(f"  Guardado ${precio}. Total de registros: {db.contar()}\n")
