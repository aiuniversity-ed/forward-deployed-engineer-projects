from datetime import datetime, timedelta, timezone
import uuid

def generate_traces(scenario="healthy", count=30, project="Agent"):
    """Create deterministic synthetic teaching traces (not production telemetry)."""
    now = datetime.now(timezone.utc)
    rows = []
    for i in range(count):
        latency, cost, quality, status, error = 900 + (i % 7) * 90, 0.008 + (i % 4) * 0.001, 94 + (i % 5), "success", ""
        if scenario == "latency_spike":
            latency = 4200 + (i % 5) * 250
        elif scenario == "error_spike":
            if i % 3 != 0:
                status, error = "error", "ToolTimeout"
        elif scenario == "cost_spike":
            cost = 0.035 + (i % 4) * 0.004
        elif scenario == "quality_drop":
            quality = 65 + (i % 6) * 3
        elif scenario != "healthy":
            raise ValueError(f"Unknown scenario: {scenario}")
        rows.append({
            "trace_id": str(uuid.uuid4())[:8],
            "timestamp": (now - timedelta(minutes=count-i)).isoformat(timespec="seconds"),
            "project": project,
            "operation": "answer_question" if project == "RAG" else "handle_customer_request",
            "status": status,
            "latency_ms": latency,
            "cost_usd": round(cost, 4),
            "quality_score": quality,
            "error_type": error,
            "detail": f"Synthetic {scenario} trace #{i+1}"
        })
    return rows
