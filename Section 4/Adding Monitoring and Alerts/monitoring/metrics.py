import math
import statistics

def calculate_metrics(records):
    if not records:
        return {
            "request_count": 0, "error_rate_pct": 0.0,
            "avg_latency_ms": 0.0, "p95_latency_ms": 0.0,
            "avg_cost_usd": 0.0, "avg_quality_score": None
        }
    latencies = sorted(float(r["latency_ms"]) for r in records)
    # Nearest-rank percentile: rank = ceil(0.95 * N)
    p95 = latencies[max(0, math.ceil(0.95 * len(latencies)) - 1)]
    errors = sum(1 for r in records if r["status"] == "error")
    quality = [float(r["quality_score"]) for r in records
               if r.get("quality_score") not in (None, "")]
    return {
        "request_count": len(records),
        "error_rate_pct": errors / len(records) * 100,
        "avg_latency_ms": statistics.mean(latencies),
        "p95_latency_ms": p95,
        "avg_cost_usd": statistics.mean(float(r["cost_usd"]) for r in records),
        "avg_quality_score": statistics.mean(quality) if quality else None
    }
