# Lecture 4.2 — Monitoring and Alerts

A complete beginner-friendly Streamlit project for demonstrating application monitoring.

## Included features
- Populated `data/sample_traces.jsonl` with 30 ready-to-load sample records.
- Load and validate JSONL trace files.
- Generate five synthetic scenarios: healthy, latency spike, error spike, cost spike, and quality drop.
- Calculate request count, error rate, average latency, P95 latency, average cost/request, and average quality score.
- Compare metrics with configurable thresholds and show alerts.
- Inspect traces and export CSV or JSONL.
- Unit tests for metrics, alerts, and JSONL loading/saving.

## Requirements
- Python 3.10 or newer recommended.
- Windows, macOS, or Linux.

## Run on Windows (PowerShell)
```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell blocks activation, use Command Prompt:
```bat
.venv\\Scripts\\activate.bat
pip install -r requirements.txt
streamlit run app.py
```

## Run tests
```bash
python -m unittest discover -s tests -v
```

## JSONL file format
Each line in `data/sample_traces.jsonl` is one JSON object. Required fields:
`trace_id`, `timestamp`, `project`, `operation`, `status`, `latency_ms`, `cost_usd`.

Optional fields:
`quality_score`, `error_type`, `detail`.

Example:
```json
{"trace_id":"a12bc345","timestamp":"2026-11-14T10:00:00+00:00","project":"Agent","operation":"handle_customer_request","status":"success","latency_ms":850,"cost_usd":0.008,"quality_score":95,"error_type":"","detail":"Sample trace"}
```

## Important scope note
This is a **teaching simulation**. The included JSONL records are synthetic examples, not real customer traffic. The project does not automatically instrument Lecture 2.3 or Lecture 3.3, and it does not send external notifications. Those are production integration steps to implement later.
