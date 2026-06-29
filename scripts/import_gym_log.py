from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from src.database import get_connection, init_db
from src.utils import coerce_numeric, map_columns, read_csv_or_json


MAPPING = {
    "date": ["date", "day"],
    "workout_type": ["workout_type", "workout type", "type"],
    "muscle_group": ["muscle_group", "muscle group", "body part"],
    "exercise": ["exercise", "movement"],
    "sets": ["sets"],
    "reps": ["reps", "repetitions"],
    "weight_lb": ["weight_lb", "weight", "load"],
    "notes": ["notes", "note"],
}


def import_file(path: str) -> int:
    raw = read_csv_or_json(path)
    df = map_columns(raw, MAPPING)
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date.astype("string")
    df = df.dropna(subset=["date"])
    df = coerce_numeric(df, ["sets", "reps", "weight_lb"])
    init_db()
    with get_connection() as conn:
        df.to_sql("gym_sessions", conn, if_exists="append", index=False)
    return len(df)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import gym log CSV.")
    parser.add_argument("path")
    args = parser.parse_args()
    rows = import_file(args.path)
    print(f"Imported {rows} gym rows.")
