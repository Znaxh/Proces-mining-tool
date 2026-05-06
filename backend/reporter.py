from __future__ import annotations

import json
from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _health_score(conformance_rate: float, rework_rate: float, happy_path_pct: float) -> float:
    return (
        (conformance_rate * 0.4)
        + ((1 - rework_rate) * 0.3 * 100)
        + ((happy_path_pct / 100.0) * 0.3 * 100)
    )


def _recommendations(bottlenecks: list[dict[str, Any]], deviations: list[dict[str, Any]]) -> list[str]:
    recs: list[str] = []
    for b in bottlenecks[:3]:
        if b.get("is_bottleneck"):
            recs.append(
                f"Reduce waiting time at '{b['activity']}' by introducing SLA alerts and queue balancing."
            )
    deviation_types = {d["deviation_type"] for d in deviations}
    if "SKIPPED_STEP" in deviation_types:
        recs.append("Enforce mandatory workflow checkpoints to prevent skipped critical steps.")
    if "EXTRA_STEP" in deviation_types:
        recs.append("Review extra approval/manual steps and standardize when they are truly required.")
    if "REPEATED" in deviation_types:
        recs.append("Address rework with root-cause analysis and quality gates earlier in the process.")
    if "REORDERED" in deviation_types:
        recs.append("Strengthen sequencing rules in the BPM/ERP system to guide execution order.")
    return recs or ["No major issues detected. Continue monitoring process conformance and cycle times."]


def build_report(result: dict[str, Any]) -> dict[str, Any]:
    mining = result["mining"]
    analysis = result["analysis"]

    total_cases = mining["total_cases"]
    total_events = mining["total_events"]
    unique_activities = len({n["label"] for n in mining["nodes"]})
    conformance_rate = float(mining["conformance_rate"])
    rework_rate = float(analysis["kpis"]["rework_rate"])
    happy_path_pct = float(analysis["kpis"]["happy_path_percentage"])
    health_score = _health_score(conformance_rate, rework_rate, happy_path_pct)

    return {
        "executive_summary": {
            "total_cases": total_cases,
            "total_events": total_events,
            "unique_activities": unique_activities,
            "conformance_rate": conformance_rate,
            "process_health_score": health_score,
        },
        "kpis": analysis["kpis"],
        "top_bottlenecks": [b for b in analysis["bottlenecks"] if b["is_bottleneck"]][:3],
        "deviation_summary": analysis["deviations"][:100],
        "variant_distribution": analysis["variants"],
        "recommendations": _recommendations(analysis["bottlenecks"], analysis["deviations"]),
    }


def to_json_bytes(report: dict[str, Any]) -> bytes:
    return json.dumps(report, indent=2).encode("utf-8")


def to_markdown(report: dict[str, Any]) -> bytes:
    ex = report["executive_summary"]
    lines = [
        "# Process Improvement Report",
        "",
        "## Executive Summary",
        f"- Total Cases: {ex['total_cases']}",
        f"- Total Events: {ex['total_events']}",
        f"- Unique Activities: {ex['unique_activities']}",
        f"- Conformance Rate: {ex['conformance_rate']:.2f}%",
        f"- Process Health Score: {ex['process_health_score']:.2f}/100",
        "",
        "## KPI Highlights",
        f"- Rework Rate: {report['kpis']['rework_rate'] * 100:.2f}%",
        f"- Compliance Rate: {report['kpis']['compliance_rate']:.2f}%",
        "",
        "## Top Bottlenecks",
    ]
    for b in report["top_bottlenecks"]:
        lines.append(
            f"- {b['activity']}: avg {b['avg_duration_seconds']:.1f}s, p95 {b['p95_duration']:.1f}s, freq {b['frequency']}"
        )
    lines.extend(["", "## Recommendations"])
    for rec in report["recommendations"]:
        lines.append(f"- {rec}")
    return "\n".join(lines).encode("utf-8")


def to_pdf(report: dict[str, Any]) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("Process Improvement Report", styles["Title"]), Spacer(1, 12)]

    ex = report["executive_summary"]
    story.append(Paragraph("Executive Summary", styles["Heading2"]))
    summary_table = Table(
        [
            ["Metric", "Value"],
            ["Total Cases", str(ex["total_cases"])],
            ["Total Events", str(ex["total_events"])],
            ["Unique Activities", str(ex["unique_activities"])],
            ["Conformance Rate", f"{ex['conformance_rate']:.2f}%"],
            ["Health Score", f"{ex['process_health_score']:.2f}/100"],
        ]
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ]
        )
    )
    story.extend([summary_table, Spacer(1, 12)])
    story.append(Paragraph("Recommendations", styles["Heading2"]))
    for rec in report["recommendations"]:
        story.append(Paragraph(f"- {rec}", styles["BodyText"]))
    doc.build(story)
    return buffer.getvalue()
