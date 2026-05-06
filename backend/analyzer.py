from __future__ import annotations

from collections import Counter, defaultdict
from statistics import median
from typing import Any

import numpy as np
import pandas as pd
import pm4py


def _case_paths(df: pd.DataFrame) -> dict[str, list[str]]:
    grouped = df.sort_values(["case_id", "timestamp"]).groupby("case_id")["activity"].apply(list)
    return grouped.to_dict()


def _deviation_types(actual: list[str], expected: list[str]) -> list[tuple[str, str]]:
    deviations: list[tuple[str, str]] = []
    actual_set, expected_set = set(actual), set(expected)

    skipped = [a for a in expected if a not in actual_set]
    if skipped:
        deviations.append(("SKIPPED_STEP", f"Missing expected activities: {', '.join(skipped)}"))

    extra = [a for a in actual if a not in expected_set]
    if extra:
        deviations.append(("EXTRA_STEP", f"Additional activities found: {', '.join(sorted(set(extra)))}"))

    repeated = [activity for activity, c in Counter(actual).items() if c > 1]
    if repeated:
        deviations.append(("REPEATED", f"Repeated activities: {', '.join(sorted(repeated))}"))

    if not skipped and not extra and list(dict.fromkeys(actual)) != list(dict.fromkeys(expected)):
        deviations.append(("REORDERED", "Activities appear in a different order than the happy path"))

    return deviations


def analyze(df: pd.DataFrame, pm_df: pd.DataFrame) -> dict[str, Any]:
    durations = df.groupby("activity")["duration_seconds"]
    activity_stats = durations.agg(["mean", "median", lambda s: np.percentile(s, 95), "count"]).reset_index()
    activity_stats.columns = ["activity", "avg_duration_seconds", "median_duration", "p95_duration", "frequency"]
    global_median = float(median(activity_stats["avg_duration_seconds"])) if len(activity_stats) else 0.0

    activity_stats["total_time_consumed"] = activity_stats["avg_duration_seconds"] * activity_stats["frequency"]
    activity_stats["is_bottleneck"] = activity_stats["avg_duration_seconds"] > (2 * global_median if global_median else 0)
    activity_stats = activity_stats.sort_values("total_time_consumed", ascending=False).reset_index(drop=True)
    activity_stats["bottleneck_rank"] = None
    bottleneck_indices = activity_stats.index[activity_stats["is_bottleneck"]].tolist()
    for rank, idx in enumerate(bottleneck_indices, start=1):
        activity_stats.at[idx, "bottleneck_rank"] = rank
    bottlenecks = activity_stats.to_dict(orient="records")

    variants = pm4py.get_variants(pm_df)
    variant_counts: dict[tuple[str, ...], int] = {}
    for key, value in variants.items():
        if isinstance(value, int):
            variant_counts[tuple(key)] = value
        else:
            variant_counts[tuple(key)] = len(value)
    sorted_variants = sorted(variant_counts.items(), key=lambda x: x[1], reverse=True)
    happy_path = list(sorted_variants[0][0]) if sorted_variants else []
    happy_cases = int(sorted_variants[0][1]) if sorted_variants else 0
    total_cases = int(df["case_id"].nunique())

    case_sequences = _case_paths(df)
    deviations: list[dict[str, Any]] = []
    repeated_case_ids = set()
    for case_id, actual_path in case_sequences.items():
        if actual_path == happy_path:
            continue
        for dtype, description in _deviation_types(actual_path, happy_path):
            if dtype == "REPEATED":
                repeated_case_ids.add(case_id)
            deviations.append(
                {
                    "case_id": case_id,
                    "deviation_type": dtype,
                    "description": description,
                    "activities_actual": actual_path,
                    "activities_expected": happy_path,
                }
            )

    variant_rows: list[dict[str, Any]] = []
    case_duration_lookup = df.groupby("case_id")["case_duration_seconds"].max().to_dict()
    seq_to_cases: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for case_id, seq in case_sequences.items():
        seq_to_cases[tuple(seq)].append(case_id)

    for idx, (seq, count) in enumerate(sorted_variants, start=1):
        cases = seq_to_cases.get(tuple(seq), [])
        avg_case_duration = float(np.mean([case_duration_lookup.get(c, 0.0) for c in cases])) if cases else 0.0
        variant_rows.append(
            {
                "variant_id": f"V{idx}",
                "activity_sequence": list(seq),
                "case_count": int(count),
                "percentage": float((count / total_cases * 100.0) if total_cases else 0.0),
                "avg_case_duration": avg_case_duration,
                "is_happy_path": idx == 1,
            }
        )

    case_duration_series = df.groupby("case_id")["case_duration_seconds"].max()
    throughput = {
        "avg": float(case_duration_series.mean() if len(case_duration_series) else 0.0),
        "min": float(case_duration_series.min() if len(case_duration_series) else 0.0),
        "max": float(case_duration_series.max() if len(case_duration_series) else 0.0),
        "median": float(case_duration_series.median() if len(case_duration_series) else 0.0),
    }

    activity_utilization = (
        (df["activity"].value_counts() / total_cases if total_cases else df["activity"].value_counts() * 0)
        .rename_axis("activity")
        .reset_index(name="utilization_per_case")
        .to_dict(orient="records")
    )

    rework_rate = float(len(repeated_case_ids) / total_cases) if total_cases else 0.0
    compliance_rate = float(happy_cases / total_cases * 100.0) if total_cases else 0.0

    return {
        "bottlenecks": bottlenecks,
        "deviations": deviations,
        "variants": variant_rows,
        "happy_path": happy_path,
        "kpis": {
            "throughput_time_seconds": throughput,
            "activity_utilization": activity_utilization,
            "rework_rate": rework_rate,
            "compliance_rate": compliance_rate,
            "happy_path_percentage": compliance_rate,
        },
    }
