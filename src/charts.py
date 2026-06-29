from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def line_chart(df: pd.DataFrame, x: str, y: str, title: str, y_title: str | None = None):
    if df.empty or x not in df.columns or y not in df.columns or df[y].dropna().empty:
        return empty_figure(title, "No hay datos disponibles.")
    fig = px.line(df.dropna(subset=[x, y]).sort_values(x), x=x, y=y, markers=True, title=title)
    fig.update_layout(yaxis_title=y_title or y, xaxis_title="", hovermode="x unified")
    return fig


def bar_chart(df: pd.DataFrame, x: str, y: str, title: str, y_title: str | None = None):
    if df.empty or x not in df.columns or y not in df.columns or df[y].dropna().empty:
        return empty_figure(title, "No hay datos disponibles.")
    fig = px.bar(df.dropna(subset=[x, y]).sort_values(x), x=x, y=y, title=title)
    fig.update_layout(yaxis_title=y_title or y, xaxis_title="")
    return fig


def scatter_chart(df: pd.DataFrame, x: str, y: str, title: str):
    if df.empty or x not in df.columns or y not in df.columns or df[[x, y]].dropna().empty:
        return empty_figure(title, "No hay datos suficientes.")
    fig = px.scatter(df.dropna(subset=[x, y]), x=x, y=y, title=title)
    fig.update_layout(hovermode="closest")
    return fig


def empty_figure(title: str, message: str):
    fig = go.Figure()
    fig.add_annotation(text=message, x=0.5, y=0.5, showarrow=False, font={"size": 16})
    fig.update_layout(title=title, xaxis={"visible": False}, yaxis={"visible": False})
    return fig
