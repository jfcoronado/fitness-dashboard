from __future__ import annotations

import pandas as pd
import requests
import streamlit as st

from src.charts import bar_chart, line_chart, scatter_chart
from src.database import read_table
from src.metrics import average_power_watts, average_speed_kmh, weekly_distance_km, weekly_elevation_gain_m, weekly_moving_time_hours
from src.strava import authorization_url, credentials_ready, exchange_code_for_token, save_env_value, sync


st.set_page_config(page_title="Cycling", layout="wide")
activities = read_table("strava_activities")
body = read_table("body_metrics")


def _merge_body_activity(body: pd.DataFrame, activities: pd.DataFrame) -> pd.DataFrame:
    if body.empty or activities.empty:
        return pd.DataFrame()
    body_daily = body.dropna(subset=["date"]).copy()
    ride_daily = activities.dropna(subset=["start_date"]).copy()
    body_daily["merge_date"] = body_daily["date"].dt.date
    ride_daily["merge_date"] = ride_daily["start_date"].dt.date
    return ride_daily.merge(body_daily[["merge_date", "weight_lb"]], on="merge_date", how="left")


def _sum(df: pd.DataFrame, column: str):
    if df.empty or column not in df.columns:
        return None
    return df[column].sum()


def _mean(df: pd.DataFrame, column: str):
    if df.empty or column not in df.columns:
        return None
    return df[column].mean()


def _fmt(value, suffix: str) -> str:
    if value is None or pd.isna(value):
        return "Sin datos"
    return f"{value:.1f} {suffix}".strip()


st.title("Cycling")

with st.expander("Strava API", expanded=activities.empty):
    if credentials_ready(include_refresh_token=False):
        st.link_button("Authorize Strava", authorization_url())
        code = st.text_input("Authorization code", type="password")
        if st.button("Save refresh token", disabled=not code):
            try:
                token = exchange_code_for_token(code)
                save_env_value("STRAVA_REFRESH_TOKEN", token["refresh_token"])
                st.success("Refresh token saved. You can sync activities now.")
            except requests.HTTPError as exc:
                st.error(f"Strava rejected the authorization code: {exc.response.text}")
            except Exception as exc:
                st.error(str(exc))
    else:
        st.warning("Set STRAVA_CLIENT_ID and STRAVA_CLIENT_SECRET in .env to authorize Strava.")

    if st.button("Sync Strava activities", disabled=not credentials_ready()):
        try:
            rows = sync()
            st.success(f"Synced {rows} Strava rides.")
            st.rerun()
        except requests.HTTPError as exc:
            st.error(f"Strava sync failed: {exc.response.text}")
        except Exception as exc:
            st.error(str(exc))

cols = st.columns(5)
cols[0].metric("Velocidad 7d", _fmt(average_speed_kmh(activities), "km/h"))
cols[1].metric("Potencia 7d", _fmt(average_power_watts(activities), "W"))
cols[2].metric("Kilojoules", _fmt(_sum(activities, "kilojoules"), "kJ"))
cols[3].metric("HR promedio", _fmt(_mean(activities, "average_heartrate"), "bpm"))
cols[4].metric("Suffer score", _fmt(_sum(activities, "suffer_score"), ""))

left, right = st.columns(2)
with left:
    st.plotly_chart(bar_chart(weekly_distance_km(activities), "week", "distance_km", "Km semanales", "km"), width="stretch")
    st.plotly_chart(bar_chart(weekly_moving_time_hours(activities), "week", "moving_time_hours", "Tiempo semanal en bici", "h"), width="stretch")
    st.plotly_chart(line_chart(activities, "start_date", "distance_km", "Distancia por actividad", "km"), width="stretch")
with right:
    st.plotly_chart(bar_chart(weekly_elevation_gain_m(activities), "week", "elevation_gain_m", "Desnivel acumulado", "m"), width="stretch")
    merged = _merge_body_activity(body, activities)
    st.plotly_chart(scatter_chart(merged, "weight_lb", "average_speed_kmh", "Peso vs velocidad promedio"), width="stretch")
    st.plotly_chart(scatter_chart(merged, "weight_lb", "average_watts", "Peso vs watts promedio"), width="stretch")
