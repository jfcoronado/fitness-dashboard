# Fitness Dashboard V1

Dashboard personal para monitorear peso, composición corporal, recuperación, ciclismo, nutrición y gimnasio. La V1 prioriza funcionamiento local con CSV/JSON y permite conectar APIs después.

## Instalación

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/init_db.py
streamlit run app.py
```

También puede correrse con Docker:

```bash
docker compose up --build
```

## Configuración

Edita `.env` con tus credenciales cuando quieras activar integraciones API. No guardes secretos reales en el repositorio.

Variables principales:

```env
STRAVA_CLIENT_ID=
STRAVA_CLIENT_SECRET=
STRAVA_REFRESH_TOKEN=
ULTRAHUMAN_API_KEY=
FATSECRET_CLIENT_ID=
FATSECRET_CLIENT_SECRET=
DATABASE_URL=sqlite:///db/fitness.db
TARGET_WEIGHT_LB=176
STARTING_WEIGHT_LB=190
HEIGHT_CM=179
```

## Importar datos

Inicializar SQLite:

```bash
python scripts/init_db.py
```

Apple Health / Health Auto Export:

```bash
python scripts/import_apple_health.py data/imports/apple_health.csv
```

Ultrahuman CSV o JSON:

```bash
python scripts/import_ultrahuman_csv.py data/imports/ultrahuman.csv
```

Gimnasio:

```bash
python scripts/import_gym_log.py data/imports/gym.csv
```

Formato esperado para gimnasio:

```csv
date,workout_type,muscle_group,exercise,sets,reps,weight_lb,notes
2026-06-01,Strength,Chest,Bench Press,3,8,135,
```

Strava:

```bash
python scripts/strava_auth.py
python scripts/strava_sync.py
```

FatSecret para una fecha:

```bash
python scripts/fatsecret_sync.py 2026-06-01
```

Resumen semanal por consola:

```bash
python scripts/weekly_summary.py
```

## Páginas

- `Overview`: KPIs principales y resumen tipo coach.
- `Body Composition`: peso, body fat, lean mass, BMI, agua corporal y tendencia semanal.
- `Recovery`: sueño, HRV, resting HR, recovery score, pasos y calorías.
- `Cycling`: métricas de Strava, distancia semanal, tiempo, desnivel, watts y relaciones con peso.
- `Nutrition`: calorías, macros, cumplimiento de proteína y long ride days.
- `Gym`: importador CSV y volumen por semana, grupo muscular y ejercicio.

## Notas de V1

- El dashboard no falla si faltan fuentes de datos; muestra mensajes de “Sin datos”.
- Los importadores toleran columnas faltantes y dejan valores como `NULL`.
- MegaFit se integra por Apple Health / Health Auto Export; no se intenta Bluetooth ni reverse engineering.
- Garmin queda fuera porque ciclismo entra por Strava.
