from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

import pandas as pd

from src.config import DB_DIR, SCHEMA_PATH, database_path


def get_connection() -> sqlite3.Connection:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(database_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text())


def read_table(table: str) -> pd.DataFrame:
    init_db()
    with get_connection() as conn:
        try:
            df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
        except pd.errors.DatabaseError:
            return pd.DataFrame()
    return normalize_dates(df)


def query_df(sql: str, params: Iterable | None = None) -> pd.DataFrame:
    init_db()
    with get_connection() as conn:
        df = pd.read_sql_query(sql, conn, params=params or [])
    return normalize_dates(df)


def normalize_dates(df: pd.DataFrame) -> pd.DataFrame:
    for column in ("date", "start_date", "created_at"):
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], errors="coerce", utc=True).dt.tz_localize(None)
    return df


def upsert_dataframe(df: pd.DataFrame, table: str, unique_columns: list[str]) -> int:
    if df.empty:
        return 0
    init_db()
    columns = list(df.columns)
    placeholders = ", ".join(["?"] * len(columns))
    column_sql = ", ".join(columns)
    update_columns = [c for c in columns if c not in unique_columns and c != "id"]
    update_sql = ", ".join([f"{c}=excluded.{c}" for c in update_columns])
    conflict_sql = ", ".join(unique_columns)
    sql = (
        f"INSERT INTO {table} ({column_sql}) VALUES ({placeholders}) "
        f"ON CONFLICT({conflict_sql}) DO UPDATE SET {update_sql}"
    )
    rows = [tuple(None if pd.isna(value) else value for value in row) for row in df.to_numpy()]
    with get_connection() as conn:
        conn.executemany(sql, rows)
        conn.commit()
    return len(rows)


def ensure_directories() -> None:
    for path in (Path("data/raw"), Path("data/processed"), Path("data/imports"), DB_DIR):
        (Path(__file__).resolve().parent.parent / path).mkdir(parents=True, exist_ok=True)
