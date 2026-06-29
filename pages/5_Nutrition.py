from __future__ import annotations

import pandas as pd
import streamlit as st

from src.charts import line_chart
from src.database import read_table
from src.metrics import average_calories_7d, average_protein_7d, protein_compliance_pct


st.set_page_config(page_title="Nutrition", layout="wide")
nutrition = read_table("nutrition_daily")
activities = read_table("strava_activities")


def _long_ride_days(activities: pd.DataFrame) -> pd.DataFrame:
    if activities.empty or "moving_time_min" not in activities.columns or "start_date" not in activities.columns:
        return pd.DataFrame(columns=["date"])
    rides = activities[activities["moving_time_min"] > 90].copy()
    rides["date"] = rides["start_date"].dt.date
    return rides[["date"]].drop_duplicates()


def _fmt(value, suffix: str) -> str:
    if value is None or pd.isna(value):
        return "Sin datos"
    return f"{value:.1f} {suffix}".strip()


st.title("Nutrition")
avg_calories = average_calories_7d(nutrition)
avg_protein = average_protein_7d(nutrition)
cols = st.columns(4)
cols[0].metric("Calorias 7d", _fmt(avg_calories, "kcal"))
cols[1].metric("Proteina 7d", _fmt(avg_protein, "g"))
cols[2].metric("Objetivo normal", "2,150-2,250 kcal")
cols[3].metric("Cumplimiento proteina", _fmt(protein_compliance_pct(avg_protein), "%"))

long_ride_days = _long_ride_days(activities)
if not long_ride_days.empty:
    st.caption("Long ride days detectados: " + ", ".join(long_ride_days["date"].astype(str).tail(8)))

left, right = st.columns(2)
with left:
    st.plotly_chart(line_chart(nutrition, "date", "calories_consumed", "Calorias consumidas", "kcal"), width="stretch")
    st.plotly_chart(line_chart(nutrition, "date", "protein_g", "Proteina", "g"), width="stretch")
with right:
    st.plotly_chart(line_chart(nutrition, "date", "carbs_g", "Carbohidratos", "g"), width="stretch")
    st.plotly_chart(line_chart(nutrition, "date", "fat_g", "Grasa", "g"), width="stretch")

st.info("Días normales: 2,150 a 2,250 kcal y 180 g proteína. Días de ruta larga: 2,600 a 2,800 kcal, 180 g proteína y más carbohidratos.")
