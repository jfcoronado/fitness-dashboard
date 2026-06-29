from __future__ import annotations

import streamlit as st

from src.coach import weekly_summary_text
from src.config import TARGET_WEIGHT_LB
from src.database import init_db, read_table
from src.metrics import (
    average_calories_7d,
    average_protein_7d,
    estimated_deficit,
    latest_value,
    progress_to_goal,
    rhr_average_7d,
    sleep_average_7d,
    hrv_average_7d,
    weight_change_7d,
)


st.set_page_config(page_title="Fitness Dashboard", layout="wide")
init_db()


def _fmt(value, suffix: str) -> str:
    if value is None:
        return "Sin datos"
    try:
        return f"{float(value):,.1f} {suffix}".strip()
    except (TypeError, ValueError):
        return str(value)


body = read_table("body_metrics")
recovery = read_table("ultrahuman_daily")
nutrition = read_table("nutrition_daily")
activities = read_table("strava_activities")

st.title("Fitness Dashboard")
st.caption(f"Meta de peso: {TARGET_WEIGHT_LB:.0f} lb")

current_weight = latest_value(body, "weight_lb")
body_fat = latest_value(body, "body_fat_pct")
lean_mass = latest_value(body, "lean_body_mass_lb")
avg_calories = average_calories_7d(nutrition)
avg_protein = average_protein_7d(nutrition)
avg_burned = latest_value(recovery, "total_calories")
weekly_km = activities["distance_km"].sum() if not activities.empty and "distance_km" in activities else None
activity_hours = activities["moving_time_min"].sum() / 60 if not activities.empty and "moving_time_min" in activities else None

metrics = [
    ("Peso actual", current_weight, "lb"),
    ("Progreso a meta", progress_to_goal(current_weight), "%"),
    ("Cambio 7 dias", weight_change_7d(body), "lb"),
    ("Body fat", body_fat, "%"),
    ("Masa magra", lean_mass, "lb"),
    ("Calorias 7d", avg_calories, "kcal"),
    ("Quemadas", avg_burned, "kcal"),
    ("Deficit est.", estimated_deficit(avg_burned, avg_calories), "kcal"),
    ("Sleep score", latest_value(recovery, "sleep_score"), ""),
    ("HRV 7d", hrv_average_7d(recovery), "ms"),
    ("Resting HR 7d", rhr_average_7d(recovery), "bpm"),
    ("Km ciclismo", weekly_km, "km"),
    ("Actividad", activity_hours, "h"),
]

for row_start in range(0, len(metrics), 4):
    cols = st.columns(4)
    for col, (label, value, suffix) in zip(cols, metrics[row_start : row_start + 4]):
        col.metric(label, _fmt(value, suffix))

st.subheader("Coach")
st.write(weekly_summary_text(body, recovery, nutrition, activities))

st.subheader("Estado de fuentes")
cols = st.columns(5)
cols[0].metric("Body", len(body))
cols[1].metric("Recovery", len(recovery))
cols[2].metric("Cycling", len(activities))
cols[3].metric("Nutrition", len(nutrition))
cols[4].metric("Proteina 7d", _fmt(avg_protein, "g"))
