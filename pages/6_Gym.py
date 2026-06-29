from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.charts import bar_chart, line_chart
from src.database import get_connection, init_db, read_table
from src.metrics import weekly_sum


st.set_page_config(page_title="Gym", layout="wide")
init_db()

st.title("Gym")

EXPECTED_COLUMNS = ["date", "workout_type", "muscle_group", "exercise", "sets", "reps", "weight_lb", "notes"]
MUSCLE_GROUPS = ["Chest", "Back", "Shoulders", "Arms", "Legs", "Glutes", "Core", "Full Body", "Cardio", "Other"]
WORKOUT_TYPES = ["Strength", "Hypertrophy", "Conditioning", "Mobility", "Cardio", "Other"]


def _insert_gym_session(row: dict) -> None:
    sql = """
        INSERT INTO gym_sessions (date, workout_type, muscle_group, exercise, sets, reps, weight_lb, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """
    values = tuple(row[column] for column in EXPECTED_COLUMNS)
    with get_connection() as conn:
        conn.execute(sql, values)
        conn.commit()


with st.form("add_gym_session", clear_on_submit=True):
    st.subheader("Agregar ejercicio")
    top = st.columns([1, 1, 1])
    workout_date = top[0].date_input("Fecha", value=date.today())
    workout_type = top[1].selectbox("Tipo", WORKOUT_TYPES)
    muscle_group = top[2].selectbox("Grupo muscular", MUSCLE_GROUPS)

    exercise = st.text_input("Ejercicio", placeholder="Bench Press, Squat, Lat Pulldown")
    metrics = st.columns(3)
    sets = metrics[0].number_input("Sets", min_value=1, max_value=20, value=3, step=1)
    reps = metrics[1].number_input("Reps", min_value=1, max_value=100, value=10, step=1)
    weight_lb = metrics[2].number_input("Peso", min_value=0.0, max_value=1000.0, value=0.0, step=5.0)
    notes = st.text_area("Notas", height=80, placeholder="RPE, variante, molestias, etc.")
    submitted = st.form_submit_button("Guardar ejercicio")

    if submitted:
        if not exercise.strip():
            st.error("Escribe el nombre del ejercicio.")
        else:
            _insert_gym_session(
                {
                    "date": workout_date.isoformat(),
                    "workout_type": workout_type,
                    "muscle_group": muscle_group,
                    "exercise": exercise.strip(),
                    "sets": int(sets),
                    "reps": int(reps),
                    "weight_lb": float(weight_lb),
                    "notes": notes.strip() or None,
                }
            )
            st.success("Ejercicio guardado.")
            st.rerun()

with st.expander("Importar CSV"):
    uploaded = st.file_uploader("Cargar CSV de gimnasio", type=["csv"])
    if uploaded is not None:
        df = pd.read_csv(uploaded)
        missing = [col for col in EXPECTED_COLUMNS if col not in df.columns]
        if missing:
            st.error("Faltan columnas: " + ", ".join(missing))
        else:
            df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date.astype("string")
            with get_connection() as conn:
                df[EXPECTED_COLUMNS].dropna(subset=["date"]).to_sql("gym_sessions", conn, if_exists="append", index=False)
            st.success(f"Importadas {len(df)} filas.")
            st.rerun()

gym = read_table("gym_sessions")
if gym.empty:
    st.info("No hay sesiones de gimnasio.")
else:
    gym["volume"] = gym["sets"].fillna(0) * gym["reps"].fillna(0) * gym["weight_lb"].fillna(0)
    cols = st.columns(3)
    cols[0].metric("Sesiones", gym["date"].dt.date.nunique())
    cols[1].metric("Dias entrenados", gym["date"].dt.date.nunique())
    cols[2].metric("Volumen total", f"{gym['volume'].sum():,.0f} lb")

    by_group = gym.groupby("muscle_group", as_index=False)["volume"].sum()
    by_exercise = gym.groupby("exercise", as_index=False)["volume"].sum().sort_values("volume", ascending=False).head(15)
    progress = gym.groupby(["date", "exercise"], as_index=False)["weight_lb"].max()

    left, right = st.columns(2)
    with left:
        st.plotly_chart(bar_chart(weekly_sum(gym, "volume", "date"), "week", "volume", "Volumen semanal", "lb"), width="stretch")
        st.plotly_chart(bar_chart(by_group, "muscle_group", "volume", "Volumen por grupo muscular", "lb"), width="stretch")
    with right:
        st.plotly_chart(bar_chart(by_exercise, "exercise", "volume", "Ejercicios principales", "lb"), width="stretch")
        exercise = st.selectbox("Progreso por ejercicio", sorted(progress["exercise"].dropna().unique()))
        st.plotly_chart(line_chart(progress[progress["exercise"] == exercise], "date", "weight_lb", f"Progreso: {exercise}", "lb"), width="stretch")

    st.subheader("Registros recientes")
    recent = gym.sort_values("date", ascending=False).head(20)
    st.dataframe(
        recent[["date", "workout_type", "muscle_group", "exercise", "sets", "reps", "weight_lb", "notes"]],
        width="stretch",
        hide_index=True,
    )
