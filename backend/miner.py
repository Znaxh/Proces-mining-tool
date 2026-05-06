from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

import numpy as np
import pandas as pd
import pm4py


def _topological_positions(edges: list[dict[str, Any]], nodes: list[str]) -> dict[str, dict[str, float]]:
    adjacency: dict[str, list[str]] = defaultdict(list)
    indegree: dict[str, int] = {n: 0 for n in nodes}
    for edge in edges:
        src, tgt = edge["source"], edge["target"]
        adjacency[src].append(tgt)
        if tgt in indegree:
            indegree[tgt] += 1

    queue = deque([n for n in nodes if indegree[n] == 0])
    level: dict[str, int] = {n: 0 for n in nodes}
    visited = set()
    while queue:
        current = queue.popleft()
        visited.add(current)
        for nxt in adjacency[current]:
            level[nxt] = max(level[nxt], level[current] + 1)
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)

    # Fall back for cycles.
    for i, node in enumerate(nodes):
        if node not in visited:
            level[node] = level.get(node, 0) + (i % 3)

    grouped: dict[int, list[str]] = defaultdict(list)
    for node, lv in level.items():
        grouped[lv].append(node)

    positions: dict[str, dict[str, float]] = {}
    for lv, lv_nodes in grouped.items():
        for idx, node in enumerate(sorted(lv_nodes)):
            positions[node] = {"x": float(lv * 260), "y": float(idx * 130)}
    return positions


def discover_process(df: pd.DataFrame, pm_df: pd.DataFrame) -> dict[str, Any]:
    net, im, fm = pm4py.discover_petri_net_alpha(pm_df)
    dfg, start_activities, end_activities = pm4py.discover_dfg(pm_df)
    replay = pm4py.conformance_diagnostics_token_based_replay(pm_df, net, im, fm)

    activity_stats = (
        df.groupby("activity")
        .agg(
            frequency=("activity", "count"),
            avg_duration_seconds=("duration_seconds", "mean"),
        )
        .reset_index()
    )
    stat_map = activity_stats.set_index("activity").to_dict(orient="index")

    edge_json: list[dict[str, Any]] = []
    all_nodes = set()
    for (source, target), freq in dfg.items():
        all_nodes.add(source)
        all_nodes.add(target)
        edge_json.append(
            {
                "id": f"{source}->{target}",
                "source": source,
                "target": target,
                "frequency": int(freq),
                "label": str(int(freq)),
            }
        )

    positions = _topological_positions(edge_json, sorted(all_nodes))
    node_json: list[dict[str, Any]] = []
    for activity in sorted(all_nodes):
        metrics = stat_map.get(activity, {"frequency": 0, "avg_duration_seconds": 0.0})
        node_json.append(
            {
                "id": activity,
                "label": activity,
                "frequency": int(metrics["frequency"]),
                "avg_duration_seconds": float(metrics["avg_duration_seconds"] or 0.0),
                "position": positions.get(activity, {"x": 0.0, "y": 0.0}),
                "is_start": activity in start_activities,
                "is_end": activity in end_activities,
            }
        )

    fitness_values = [result.get("trace_fitness", 0.0) for result in replay]
    conformance_rate = float(np.mean(fitness_values) * 100.0) if fitness_values else 0.0

    return {
        "nodes": node_json,
        "edges": edge_json,
        "conformance_rate": conformance_rate,
        "total_cases": int(df["case_id"].nunique()),
        "total_events": int(len(df)),
        "petri_net_places": len(net.places),
        "petri_net_transitions": len(net.transitions),
    }
