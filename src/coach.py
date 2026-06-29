from __future__ import annotations

import pandas as pd

from src.metrics import average_protein_7d, sleep_average_7d, weekly_average_weight


def build_recommendation(
    body: pd.DataFrame,
    recovery: pd.DataFrame,
    nutrition: pd.DataFrame,
    activities: pd.DataFrame,
) -> str:
    recommendations: list[str] = []
    weight_weekly = weekly_average_weight(body)
    protein_avg = average_protein_7d(nutrition)
    sleep_avg = sleep_average_7d(recovery)

    if len(weight_weekly) >= 4:
        last_three_change = weight_weekly["weight_lb"].iloc[-1] - weight_weekly["weight_lb"].iloc[-4]
        if last_three_change > -0.5 and _calorie_adherence_good(nutrition):
            recommendations.append("bajar 100 kcal al dia y revisar el promedio semanal de peso.")

    if len(weight_weekly) >= 3:
        weekly_loss_1 = weight_weekly["weight_lb"].iloc[-2] - weight_weekly["weight_lb"].iloc[-1]
        weekly_loss_2 = weight_weekly["weight_lb"].iloc[-3] - weight_weekly["weight_lb"].iloc[-2]
        if weekly_loss_1 > 1.5 and weekly_loss_2 > 1.5:
            recommendations.append("subir 100-150 kcal o reducir intensidad para proteger recuperacion.")

    if _hrv_down_rhr_up(recovery):
        recommendations.append("reducir intensidad por 1-2 dias porque HRV bajo y resting HR subio.")

    if protein_avg is not None and protein_avg < 160:
        recommendations.append("priorizar proteina hasta acercarte a 180 g diarios.")

    if _has_long_ride_tomorrow(activities):
        recommendations.append("subir carbohidratos la noche anterior al ride largo.")

    if sleep_avg is not None and sleep_avg < 7:
        recommendations.append("priorizar sueño antes de bajar mas calorias.")

    if not recommendations:
        recommendations.append("mantener calorias, proteina y carga de entrenamiento actuales.")

    return "Recomendacion: " + " ".join(recommendations)


def weekly_summary_text(body: pd.DataFrame, recovery: pd.DataFrame, nutrition: pd.DataFrame, activities: pd.DataFrame) -> str:
    weight_delta = _latest_week_weight_delta(body)
    protein_avg = average_protein_7d(nutrition)
    hrv_delta = _recent_pct_change(recovery, "hrv_ms")
    km_week = _current_week_sum(activities, "distance_km", "start_date")

    weight_text = _format_delta(weight_delta, "lb")
    protein_text = f"{protein_avg:.0f} g" if protein_avg is not None else "sin datos"
    hrv_text = f"{hrv_delta:+.1f}%" if hrv_delta is not None else "sin datos"
    km_text = f"{km_week:.1f} km" if km_week is not None else "sin datos"

    return (
        f"Esta semana bajaste {weight_text}. "
        f"Tu promedio de proteina fue {protein_text}. "
        f"Tu HRV cambio {hrv_text}. "
        f"Tus kilometros de ciclismo fueron {km_text}. "
        f"{build_recommendation(body, recovery, nutrition, activities)}"
    )


def _calorie_adherence_good(nutrition: pd.DataFrame) -> bool:
    if nutrition.empty or "calories_consumed" not in nutrition.columns:
        return False
    recent = nutrition.dropna(subset=["calories_consumed"]).tail(14)
    if recent.empty:
        return False
    return recent["calories_consumed"].between(1900, 2400).mean() >= 0.7


def _hrv_down_rhr_up(recovery: pd.DataFrame) -> bool:
    hrv = _recent_pct_change(recovery, "hrv_ms")
    rhr = _recent_abs_change(recovery, "resting_heart_rate")
    return hrv is not None and rhr is not None and hrv < -10 and rhr > 5


def _has_long_ride_tomorrow(activities: pd.DataFrame) -> bool:
    if activities.empty or "moving_time_min" not in activities.columns or "start_date" not in activities.columns:
        return False
    tomorrow = pd.Timestamp.today().normalize() + pd.Timedelta(days=1)
    rides = activities.dropna(subset=["start_date", "moving_time_min"]).copy()
    ride_dates = _naive_datetime(rides["start_date"]).dt.normalize()
    return bool(((ride_dates == tomorrow) & (rides["moving_time_min"] > 90)).any())


def _latest_week_weight_delta(body: pd.DataFrame) -> float | None:
    weekly = weekly_average_weight(body)
    if len(weekly) < 2:
        return None
    return float(weekly["weight_lb"].iloc[-2] - weekly["weight_lb"].iloc[-1])


def _recent_pct_change(df: pd.DataFrame, column: str) -> float | None:
    if df.empty or column not in df.columns or "date" not in df.columns:
        return None
    data = df.dropna(subset=["date", column]).sort_values("date")
    if len(data) < 8:
        return None
    recent = data.tail(7)[column].mean()
    previous = data.iloc[-14:-7][column].mean()
    if pd.isna(previous) or previous == 0:
        return None
    return float(((recent - previous) / previous) * 100)


def _recent_abs_change(df: pd.DataFrame, column: str) -> float | None:
    if df.empty or column not in df.columns or "date" not in df.columns:
        return None
    data = df.dropna(subset=["date", column]).sort_values("date")
    if len(data) < 8:
        return None
    return float(data.tail(7)[column].mean() - data.iloc[-14:-7][column].mean())


def _current_week_sum(df: pd.DataFrame, column: str, date_col: str) -> float | None:
    if df.empty or column not in df.columns or date_col not in df.columns:
        return None
    data = df.dropna(subset=[date_col]).copy()
    if data.empty:
        return None
    dates = _naive_datetime(data[date_col])
    valid_dates = dates.dropna()
    if valid_dates.empty:
        return None
    last = valid_dates.max()
    week_start = last.to_period("W").start_time
    value = data[dates >= week_start][column].sum()
    return float(value)


def _naive_datetime(values: pd.Series) -> pd.Series:
    return pd.to_datetime(values, errors="coerce", utc=True).dt.tz_convert(None)


def _format_delta(value: float | None, unit: str) -> str:
    if value is None:
        return "sin datos"
    return f"{value:.1f} {unit}"
