from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from src.database import upsert_dataframe
from src.utils import coerce_numeric, map_columns, read_csv_or_json


MAPPING = {
    "date": ["date", "start date", "end date", "recorded date"],
    "weight_lb": ["weight_lb", "weight", "body mass", "body weight"],
    "body_fat_pct": ["body_fat_pct", "body fat percentage", "body fat %"],
    "bmi": ["bmi", "body mass index"],
    "lean_body_mass_lb": ["lean_body_mass_lb", "lean body mass"],
    "muscle_mass_lb": ["muscle_mass_lb", "muscle mass"],
    "body_water_pct": ["body_water_pct", "body water percentage", "body water %"],
    "visceral_fat": ["visceral_fat", "visceral fat"],
    "basal_metabolic_rate": ["basal_metabolic_rate", "basal energy burned", "basal metabolic rate", "bmr"],
}


def import_file(path: str) -> int:
    raw = read_csv_or_json(path)
    raw = _pivot_long_export(raw)
    df = map_columns(raw, MAPPING)
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date.astype("string")
    df = df.dropna(subset=["date"])
    numeric = [col for col in df.columns if col != "date"]
    df = coerce_numeric(df, numeric)
    df["source"] = "apple_health"
    return upsert_dataframe(df, "body_metrics", ["date", "source"])


def _pivot_long_export(raw: pd.DataFrame) -> pd.DataFrame:
    lower_columns = {str(col).strip().lower(): col for col in raw.columns}
    type_col = lower_columns.get("type") or lower_columns.get("name") or lower_columns.get("metric")
    value_col = lower_columns.get("value") or lower_columns.get("qty") or lower_columns.get("quantity")
    date_col = lower_columns.get("date") or lower_columns.get("start date") or lower_columns.get("startdate")
    if not type_col or not value_col or not date_col:
        return raw

    long = raw[[date_col, type_col, value_col]].copy()
    long["date"] = pd.to_datetime(long[date_col], errors="coerce").dt.date
    long["metric"] = long[type_col].astype(str).str.lower()
    long["value"] = pd.to_numeric(long[value_col], errors="coerce")
    long = long.dropna(subset=["date", "metric"])
    if long.empty:
        return raw

    metric_map = {
        "weight": ["weight", "body mass", "bodymass"],
        "body_fat_pct": ["body fat percentage", "body fat %", "bodyfatpercentage"],
        "bmi": ["bmi", "body mass index"],
        "lean_body_mass_lb": ["lean body mass", "leanbodymass"],
        "body_water_pct": ["body water percentage", "body water %"],
        "basal_metabolic_rate": ["basal energy burned", "basal metabolic rate", "bmr"],
    }
    rows = pd.DataFrame({"date": sorted(long["date"].dropna().unique())})
    for output_col, names in metric_map.items():
        mask = long["metric"].apply(lambda metric: any(name in metric for name in names))
        metric_values = long[mask].groupby("date", as_index=False)["value"].mean().rename(columns={"value": output_col})
        rows = rows.merge(metric_values, on="date", how="left")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import Apple Health / Health Auto Export CSV or JSON.")
    parser.add_argument("path")
    args = parser.parse_args()
    rows = import_file(args.path)
    print(f"Imported {rows} body metric rows.")
