from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urlencode

import requests

from src.config import BASE_DIR, env


TOKEN_URL = "https://www.strava.com/oauth/token"
AUTHORIZE_URL = "https://www.strava.com/oauth/authorize"
ACTIVITIES_URL = "https://www.strava.com/api/v3/athlete/activities"
DEFAULT_REDIRECT_URI = "http://localhost"
DEFAULT_SCOPE = "read,activity:read_all"


def credentials_ready(include_refresh_token: bool = True) -> bool:
    names = ["STRAVA_CLIENT_ID", "STRAVA_CLIENT_SECRET"]
    if include_refresh_token:
        names.append("STRAVA_REFRESH_TOKEN")
    return all(env(name) for name in names)


def authorization_url(redirect_uri: str = DEFAULT_REDIRECT_URI, scope: str = DEFAULT_SCOPE) -> str:
    client_id = env("STRAVA_CLIENT_ID")
    if not client_id:
        raise RuntimeError("Missing STRAVA_CLIENT_ID in .env.")
    params = urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "approval_prompt": "force",
            "scope": scope,
        }
    )
    return f"{AUTHORIZE_URL}?{params}"


def exchange_code_for_token(code: str) -> dict:
    payload = {
        "client_id": env("STRAVA_CLIENT_ID"),
        "client_secret": env("STRAVA_CLIENT_SECRET"),
        "code": code.strip(),
        "grant_type": "authorization_code",
    }
    if not all(payload.values()):
        raise RuntimeError("Missing Strava client credentials or authorization code.")
    response = requests.post(TOKEN_URL, data=payload, timeout=30)
    response.raise_for_status()
    return response.json()


def refresh_access_token() -> str:
    payload = {
        "client_id": env("STRAVA_CLIENT_ID"),
        "client_secret": env("STRAVA_CLIENT_SECRET"),
        "refresh_token": env("STRAVA_REFRESH_TOKEN"),
        "grant_type": "refresh_token",
    }
    if not all(payload.values()):
        raise RuntimeError("Missing Strava credentials in .env.")
    response = requests.post(TOKEN_URL, data=payload, timeout=30)
    response.raise_for_status()
    return response.json()["access_token"]


def fetch_activities(per_page: int = 100, pages: int = 2) -> list[dict]:
    token = refresh_access_token()
    activities: list[dict] = []
    for page in range(1, pages + 1):
        response = requests.get(
            ACTIVITIES_URL,
            headers={"Authorization": f"Bearer {token}"},
            params={"per_page": per_page, "page": page},
            timeout=30,
        )
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        activities.extend(batch)
        if len(batch) < per_page:
            break
    return activities


def sync(per_page: int = 100, pages: int = 2, activity_types: tuple[str, ...] = ("Ride", "VirtualRide")) -> int:
    import pandas as pd

    from src.database import upsert_dataframe

    activities = [activity for activity in fetch_activities(per_page, pages) if activity.get("type") in activity_types]
    rows = [_map_activity(activity) for activity in activities]
    df = pd.DataFrame(rows)
    return upsert_dataframe(df, "strava_activities", ["strava_id"])


def save_env_value(name: str, value: str, env_path: Path | None = None) -> None:
    path = env_path or BASE_DIR / ".env"
    lines = path.read_text().splitlines() if path.exists() else []
    replacement = f"{name}={value}"
    for index, line in enumerate(lines):
        if line.startswith(f"{name}="):
            lines[index] = replacement
            break
    else:
        lines.append(replacement)
    path.write_text("\n".join(lines).rstrip() + "\n")
    os.environ[name] = value


def _map_activity(activity: dict) -> dict:
    return {
        "strava_id": str(activity.get("id")),
        "name": activity.get("name"),
        "type": activity.get("type"),
        "start_date": activity.get("start_date"),
        "distance_km": _divide(activity.get("distance"), 1000),
        "moving_time_min": _divide(activity.get("moving_time"), 60),
        "elapsed_time_min": _divide(activity.get("elapsed_time"), 60),
        "elevation_gain_m": activity.get("total_elevation_gain"),
        "average_speed_kmh": _multiply(activity.get("average_speed"), 3.6),
        "max_speed_kmh": _multiply(activity.get("max_speed"), 3.6),
        "average_watts": activity.get("average_watts"),
        "kilojoules": activity.get("kilojoules"),
        "average_heartrate": activity.get("average_heartrate"),
        "max_heartrate": activity.get("max_heartrate"),
        "suffer_score": activity.get("suffer_score"),
        "calories": activity.get("calories"),
        "source": "strava",
    }


def _divide(value, divisor: float):
    return None if value is None else float(value) / divisor


def _multiply(value, multiplier: float):
    return None if value is None else float(value) * multiplier
