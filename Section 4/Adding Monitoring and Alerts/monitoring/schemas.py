from dataclasses import dataclass, asdict
from typing import Optional

@dataclass
class Trace:
    trace_id: str
    timestamp: str
    project: str
    operation: str
    status: str
    latency_ms: float
    cost_usd: float
    quality_score: Optional[float] = None
    error_type: str = ""
    detail: str = ""

    def to_dict(self):
        return asdict(self)

REQUIRED_FIELDS = {
    "trace_id", "timestamp", "project", "operation", "status",
    "latency_ms", "cost_usd"
}

def validate_trace(row):
    missing = REQUIRED_FIELDS - set(row)
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(sorted(missing))}")
    if row["status"] not in {"success", "error"}:
        raise ValueError("status must be 'success' or 'error'")
    for key in ("latency_ms", "cost_usd"):
        if float(row[key]) < 0:
            raise ValueError(f"{key} cannot be negative")
    if row.get("quality_score") not in (None, ""):
        score = float(row["quality_score"])
        if not 0 <= score <= 100:
            raise ValueError("quality_score must be between 0 and 100")
    return row
