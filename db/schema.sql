CREATE TABLE IF NOT EXISTS body_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    weight_lb REAL,
    body_fat_pct REAL,
    bmi REAL,
    lean_body_mass_lb REAL,
    muscle_mass_lb REAL,
    body_water_pct REAL,
    visceral_fat REAL,
    basal_metabolic_rate REAL,
    source TEXT DEFAULT 'apple_health',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(date, source)
);

CREATE TABLE IF NOT EXISTS ultrahuman_daily (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL UNIQUE,
    sleep_score REAL,
    sleep_duration_hours REAL,
    recovery_score REAL,
    hrv_ms REAL,
    resting_heart_rate REAL,
    steps INTEGER,
    total_calories REAL,
    active_calories REAL,
    activity_minutes REAL,
    stress_score REAL,
    source TEXT DEFAULT 'ultrahuman',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS strava_activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    strava_id TEXT NOT NULL UNIQUE,
    name TEXT,
    type TEXT,
    start_date TEXT,
    distance_km REAL,
    moving_time_min REAL,
    elapsed_time_min REAL,
    elevation_gain_m REAL,
    average_speed_kmh REAL,
    max_speed_kmh REAL,
    average_watts REAL,
    kilojoules REAL,
    average_heartrate REAL,
    max_heartrate REAL,
    suffer_score REAL,
    calories REAL,
    source TEXT DEFAULT 'strava',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS nutrition_daily (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL UNIQUE,
    calories_consumed REAL,
    protein_g REAL,
    carbs_g REAL,
    fat_g REAL,
    fiber_g REAL,
    sugar_g REAL,
    sodium_mg REAL,
    source TEXT DEFAULT 'fatsecret',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS gym_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    workout_type TEXT,
    muscle_group TEXT,
    exercise TEXT,
    sets INTEGER,
    reps INTEGER,
    weight_lb REAL,
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
