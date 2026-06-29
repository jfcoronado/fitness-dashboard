from __future__ import annotations

import streamlit as st

from src.charts import line_chart
from src.coach import weekly_summary_text
from src.database import read_table


st.set_page_config(page_title="Overview", layout="wide")
body = read_table("body_metrics")
recovery = read_table("ultrahuman_daily")
nutrition = read_table("nutrition_daily")
activities = read_table("strava_activities")

st.title("Overview")
st.info(weekly_summary_text(body, recovery, nutrition, activities))

left, right = st.columns(2)
with left:
    st.plotly_chart(line_chart(body, "date", "weight_lb", "Peso", "lb"), width="stretch")
    st.plotly_chart(line_chart(recovery, "date", "sleep_score", "Sleep score"), width="stretch")
with right:
    st.plotly_chart(line_chart(nutrition, "date", "calories_consumed", "Calorias consumidas", "kcal"), width="stretch")
    st.plotly_chart(line_chart(activities, "start_date", "distance_km", "Distancia por actividad", "km"), width="stretch")
