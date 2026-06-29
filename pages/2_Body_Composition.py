from __future__ import annotations

import streamlit as st

from src.charts import line_chart
from src.config import TARGET_WEIGHT_LB
from src.database import read_table
from src.metrics import (
    estimated_body_fat_lb,
    estimated_lean_mass_lb,
    latest_value,
    weekly_average_weight,
    weight_change_30d,
    weight_change_7d,
)


st.set_page_config(page_title="Body Composition", layout="wide")
body = read_table("body_metrics")


def _fmt(value, suffix: str) -> str:
    if value is None:
        return "Sin datos"
    return f"{value:.1f} {suffix}".strip()


st.title("Body Composition")
current_weight = latest_value(body, "weight_lb")
body_fat = latest_value(body, "body_fat_pct")
cols = st.columns(4)
cols[0].metric("Peso", _fmt(current_weight, "lb"))
cols[1].metric("Cambio 7 dias", _fmt(weight_change_7d(body), "lb"))
cols[2].metric("Cambio 30 dias", _fmt(weight_change_30d(body), "lb"))
cols[3].metric("Fat mass", _fmt(estimated_body_fat_lb(current_weight, body_fat), "lb"))

cols = st.columns(2)
with cols[0]:
    st.plotly_chart(line_chart(body, "date", "weight_lb", f"Peso vs meta {TARGET_WEIGHT_LB:.0f} lb", "lb"), width="stretch")
    st.plotly_chart(line_chart(body, "date", "body_fat_pct", "Body fat %", "%"), width="stretch")
    st.plotly_chart(line_chart(body, "date", "lean_body_mass_lb", "Lean body mass", "lb"), width="stretch")
with cols[1]:
    st.plotly_chart(line_chart(body, "date", "bmi", "BMI"), width="stretch")
    st.plotly_chart(line_chart(body, "date", "body_water_pct", "Body water %", "%"), width="stretch")
    st.plotly_chart(line_chart(body, "date", "visceral_fat", "Visceral fat"), width="stretch")

st.subheader("Promedio semanal")
st.plotly_chart(line_chart(weekly_average_weight(body), "week", "weight_lb", "Tendencia semanal de peso", "lb"), width="stretch")
st.metric("Masa libre de grasa estimada", _fmt(estimated_lean_mass_lb(current_weight, body_fat), "lb"))
