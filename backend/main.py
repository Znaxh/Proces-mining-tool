from __future__ import annotations

from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from analyzer import analyze
from miner import discover_process
from preprocessor import OPTIONAL_COLUMNS, REQUIRED_COLUMNS, validate_and_prepare
from reporter import build_report, to_json_bytes, to_markdown, to_pdf

app = FastAPI(title="Business Process Mining Tool", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_last_result: dict[str, Any] | None = None


def api_response(success: bool, data: Any = None, error: str | None = None) -> dict[str, Any]:
    return {"success": success, "data": data, "error": error}


@app.get("/health")
async def health() -> dict[str, Any]:
    return api_response(True, {"status": "ok"}, None)


@app.post("/upload")
async def upload(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")
    try:
        raw = await file.read()
        _, _, preview, notes = validate_and_prepare(raw)
        validation = {
            "required": {col: (col in preview["columns_found"]) for col in REQUIRED_COLUMNS},
            "optional": {col: (col in preview["columns_found"]) for col in OPTIONAL_COLUMNS},
        }
        preview["validation"] = validation
        preview["notes"] = notes
        return api_response(True, preview, None)
    except ValueError as exc:
        return api_response(False, None, str(exc))
    except Exception as exc:  # noqa: BLE001
        return api_response(False, None, f"Upload failed: {exc}")


@app.post("/mine")
async def mine(file: UploadFile = File(...)) -> dict[str, Any]:
    global _last_result
    try:
        raw = await file.read()
        df, pm_df, preview, notes = validate_and_prepare(raw)
        mining = discover_process(df, pm_df)
        analysis = analyze(df, pm_df)
        _last_result = {"preview": preview, "notes": notes, "mining": mining, "analysis": analysis}
        return api_response(True, _last_result, None)
    except ValueError as exc:
        return api_response(False, None, str(exc))
    except Exception as exc:  # noqa: BLE001
        return api_response(False, None, f"Mining failed: {exc}")


def _require_result() -> dict[str, Any]:
    if _last_result is None:
        raise HTTPException(status_code=400, detail="Run /mine first to generate results.")
    return _last_result


@app.post("/report/json")
async def report_json() -> Response:
    report = build_report(_require_result())
    return Response(
        content=to_json_bytes(report),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=process_report.json"},
    )


@app.post("/report/markdown")
async def report_markdown() -> Response:
    report = build_report(_require_result())
    return Response(
        content=to_markdown(report),
        media_type="text/markdown",
        headers={"Content-Disposition": "attachment; filename=process_report.md"},
    )


@app.post("/report/pdf")
async def report_pdf() -> Response:
    report = build_report(_require_result())
    return Response(
        content=to_pdf(report),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=process_report.pdf"},
    )

