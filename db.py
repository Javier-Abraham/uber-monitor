"""Capa de almacenamiento. Guarda y lee precios de Uber en SQLite."""
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "precios.db"


def conectar():
    return sqlite3.connect(DB_PATH)


def init_db():
    """Crea la tabla si no existe."""
    with conectar() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS precios (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                ts        TEXT    NOT NULL,   -- timestamp ISO
                dow       INTEGER NOT NULL,   -- día de semana (0=lunes .. 6=domingo)
                hora      INTEGER NOT NULL,   -- 0..23
                producto  TEXT    NOT NULL,   -- uberx, comfort, etc.
                precio    INTEGER NOT NULL,   -- ARS
                origen    TEXT,
                destino   TEXT,
                fuente    TEXT    NOT NULL DEFAULT 'real'  -- 'real' o 'fake'
            )
        """)


def guardar_precio(precio, producto="uberx", origen="", destino="", ts=None, fuente="real"):
    """Guarda un registro. Si no se pasa ts, usa el momento actual."""
    if ts is None:
        ts = datetime.now()
    with conectar() as con:
        con.execute(
            "INSERT INTO precios (ts, dow, hora, producto, precio, origen, destino, fuente) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (ts.isoformat(timespec="seconds"), ts.weekday(), ts.hour,
             producto, int(precio), origen, destino, fuente),
        )


def contar():
    with conectar() as con:
        return con.execute("SELECT COUNT(*) FROM precios").fetchone()[0]


if __name__ == "__main__":
    init_db()
    print(f"DB lista en {DB_PATH}. Registros: {contar()}")
