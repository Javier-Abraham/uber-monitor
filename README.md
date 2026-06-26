# Monitor de precios de Uber

Registra precios de un viaje de Uber a lo largo del tiempo y calcula
qué día y hora conviene más para pedirlo.

## Estado

Esqueleto funcionando con **datos falsos**. Falta el recolector real (pieza 1).

## Piezas

| Archivo          | Qué hace                                                |
|------------------|---------------------------------------------------------|
| `db.py`          | Almacenamiento en SQLite (guardar/leer precios)         |
| `seed_fake.py`   | Genera datos falsos realistas para probar el pipeline   |
| `analisis.py`    | Calcula hora/día más barato y más caro                  |

## Uso

```bash
pip install -r requirements.txt
python seed_fake.py    # llena la DB con datos de prueba
python analisis.py     # muestra cuándo conviene
```

## Pendiente

- [ ] Pieza 1: recolector real de precios (Playwright o registro manual)
- [ ] Scheduler para correr el recolector cada X horas (cron / Task Scheduler)
- [ ] Reemplazar `seed_fake.py` por datos reales

## Nota sobre la fuente de datos

La API oficial de precios de Uber está deprecada y sus términos prohíben
usarla para comparar precios. Por eso la pieza 1 va por scraping o registro
manual.
