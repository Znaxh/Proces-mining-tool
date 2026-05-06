from __future__ import annotations

from io import BytesIO
from typing import Any

import pandas as pd
from pm4py import format_dataframe

REQUIRED_COLUMNS = ["case_id", "activity", "timestamp"]
OPTIONAL_COLUMNS = ["resource", "cost"]
MAX_ROWS = 50_000


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [col.strip() for col in df.columns]
    return df


def validate_and_prepare(
    file_bytes: bytes,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], list[str]]:
    df = pd.read_csv(BytesIO(file_bytes))
    df = _normalize_columns(df)

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    sampled = False
    original_row_count = len(df)
    if original_row_count > MAX_ROWS:
        df = df.sample(MAX_ROWS, random_state=42).copy()
        sampled = True

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    if df["timestamp"].isna().any():
        raise ValueError("Invalid timestamp values found. Use ISO 8601 format.")

    if "cost" in df.columns:
        df["cost"] = pd.to_numeric(df["cost"], errors="coerce").fillna(0.0)
    else:
        df["cost"] = 0.0

    if "resource" not in df.columns:
        df["resource"] = "Unknown"

    df = df.sort_values(["case_id", "timestamp"]).reset_index(drop=True)
    df["next_timestamp"] = df.groupby("case_id")["timestamp"].shift(-1)
    df["duration_seconds"] = (
        (df["next_timestamp"] - df["timestamp"]).dt.total_seconds().fillna(0.0).clip(lower=0.0)
    )

    case_durations = (
        df.groupby("case_id")["timestamp"]
        .agg(["min", "max"])
        .assign(case_duration_seconds=lambda g: (g["max"] - g["min"]).dt.total_seconds().clip(lower=0.0))
    )
    df = df.merge(case_durations["case_duration_seconds"], left_on="case_id", right_index=True, how="left")

    pm_df = format_dataframe(
        df.copy(),
        case_id="case_id",
        activity_key="activity",
        timestamp_key="timestamp",
    )

    preview = {
        "row_count": int(len(df)),
        "case_count": int(df["case_id"].nunique()),
        "columns_found": list(df.columns),
        "missing_required_columns": missing,
        "sampled": sampled,
        "original_row_count": int(original_row_count),
    }
    notes: list[str] = []
    if sampled:
        notes.append(f"Input had {original_row_count} rows; sampled down to {MAX_ROWS} rows.")

    return df, pm_df, preview, notes
