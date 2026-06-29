from __future__ import annotations

import argparse
import base64
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import requests

from src.config import env
from src.database import upsert_dataframe


TOKEN_URL = "https://oauth.fatsecret.com/connect/token"
FOOD_ENTRIES_URL = "https://platform.fatsecret.com/rest/server.api"


def get_token() -> str:
    client_id = env("FATSECRET_CLIENT_ID")
    client_secret = env("FATSECRET_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise RuntimeError("Missing FatSecret credentials in .env.")
    auth = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    response = requests.post(
        TOKEN_URL,
        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "client_credentials", "scope": "basic"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def sync(date: str) -> int:
    token = get_token()
    response = requests.get(
        FOOD_ENTRIES_URL,
        headers={"Authorization": f"Bearer {token}"},
        params={"method": "food_entries.get", "format": "json", "date": date},
        timeout=30,
    )
    response.raise_for_status()
    entries = response.json().get("food_entries", {}).get("food_entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    row = _aggregate_entries(date, entries)
    return upsert_dataframe(pd.DataFrame([row]), "nutrition_daily", ["date"])


def _aggregate_entries(date: str, entries: list[dict]) -> dict:
    totals = {
        "date": date,
        "calories_consumed": 0.0,
        "protein_g": 0.0,
        "carbs_g": 0.0,
        "fat_g": 0.0,
        "fiber_g": 0.0,
        "sugar_g": 0.0,
        "sodium_mg": 0.0,
        "source": "fatsecret",
    }
    for entry in entries:
        totals["calories_consumed"] += _num(entry.get("calories"))
        totals["protein_g"] += _num(entry.get("protein"))
        totals["carbs_g"] += _num(entry.get("carbohydrate"))
        totals["fat_g"] += _num(entry.get("fat"))
        totals["fiber_g"] += _num(entry.get("fiber"))
        totals["sugar_g"] += _num(entry.get("sugar"))
        totals["sodium_mg"] += _num(entry.get("sodium"))
    return totals


def _num(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sync one day of FatSecret nutrition.")
    parser.add_argument("date", help="YYYY-MM-DD")
    args = parser.parse_args()
    rows = sync(args.date)
    print(f"Synced {rows} nutrition row.")
