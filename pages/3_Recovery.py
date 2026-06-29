from __future__ import annotations

import requests
import streamlit as st

from src.charts import line_chart
from src.database import read_table
from src.metrics import hrv_average_7d, rhr_average_7d, recovery_trend, sleep_average_7d
from src.ultrahuman import credentials_ready, sync


st.set_page_config(page_title="Recovery", layout="wide")
recovery = read_table("ultrahuman_daily")


def _fmt(value, suffix: str) -> str:
    if value is None:
        return "Sin datos"
    return f"{value:.1f} {suffix}".strip()


st.title("Recovery")

with st.expander("Ultrahuman API", expanded=recovery.empty):
    days = st.number_input("Days to sync", min_value=1, max_value=90, value=7, step=1)
    if st.button("Sync Ultrahuman metrics", disabled=not credentials_ready()):
        try:
            rows = sync(days=int(days))
            st.success(f"Synced {rows} Ultrahuman rows.")
            st.rerun()
        except requests.HTTPError as exc:
            st.error(f"Ultrahuman sync failed: {exc.response.text}")
        except Exception as exc:
            st.error(str(exc))
    if not credentials_ready():
        st.warning("Set ULTRAHUMAN_TOKEN in .env to sync recovery metrics.")

cols = st.columns(4)
cols[0].metric("Sueño 7d", _fmt(sleep_average_7d(recovery), "h"))
cols[1].metric("HRV 7d", _fmt(hrv_average_7d(recovery), "ms"))
cols[2].metric("Resting HR 7d", _fmt(rhr_average_7d(recovery), "bpm"))
cols[3].metric("Recovery trend", _fmt(recovery_trend(recovery), "%"))

left, right = st.columns(2)
for container, charts in (
    (left, [("sleep_score", "Sleep score"), ("hrv_ms", "HRV"), ("steps", "Pasos diarios")]),
    (right, [("sleep_duration_hours", "Horas de sueño"), ("resting_heart_rate", "Resting heart rate"), ("total_calories", "Calorias totales")]),
):
    with container:
        for column, title in charts:
            st.plotly_chart(line_chart(recovery, "date", column, title), width="stretch")

st.plotly_chart(line_chart(recovery, "date", "recovery_score", "Recovery score"), width="stretch")
