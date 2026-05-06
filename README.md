# Business Process Mining Tool

This full-stack app analyzes business event logs and turns raw operational history into process insights, similar to consulting tools like Celonis used in process improvement engagements.

## What Process Mining Is

Process mining reconstructs how work actually happens from event logs (`case_id`, `activity`, `timestamp`) exported from systems like ERP, CRM, ticketing, and BPM tools. Instead of relying on documented SOPs, it reveals real execution paths, bottlenecks, and deviations.

## Consulting Context (Celonis-style)

In real engagements, consulting teams use process mining to:
- compare real process execution vs target process design
- identify cycle-time bottlenecks and rework
- estimate business impact from deviation reduction
- propose targeted process optimization and governance controls

## Architecture

- Backend: FastAPI + PM4Py + pandas + numpy + ReportLab
- Frontend: React + TypeScript + Tailwind + Recharts + React Flow
- Sample data: realistic order-fulfillment event log with injected deviations

## Algorithms (Plain English)

- Alpha Miner: infers a process model by observing ordering patterns between activities and building a Petri net that represents probable workflow behavior.
- Directly-Follows Graph (DFG): counts how often one activity is immediately followed by another, useful for showing dominant and rare transition paths.

## Setup

## 1) Backend

```bash
cd backend
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## 2) Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:5173`, backend on `http://localhost:8000`.

## API Endpoints

- `GET /health`
- `POST /upload` (CSV validation + preview)
- `POST /mine` (full mining + analysis pipeline)
- `POST /report/json`
- `POST /report/pdf`
- `POST /report/markdown`

All JSON responses follow:

```json
{ "success": true, "data": {}, "error": null }
```

## How to Interpret Visuals

- Process Map (React Flow): nodes are activities, edges are transitions. Darker nodes mean higher frequency. Bottlenecks are highlighted in red borders.
- Bottleneck Chart: compares average activity durations. Red bars indicate likely bottlenecks.
- Deviation Table: shows cases diverging from happy path (skipped/extra/reordered/repeated steps).
- Variant List: ranked process paths with percentage share and average case duration.

## Sample Data

Use `sample-data/event_log.csv`:
- 200 cases
- 1,610 events
- core order-fulfillment flow
- 20% deviation cases (skips, repeats, extra manual review steps)
