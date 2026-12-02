DEFAULT_THRESHOLDS = {
    "max_error_rate_pct": 5.0,
    "max_p95_latency_ms": 3000.0,
    "max_avg_cost_usd": 0.02,
    "min_avg_quality_score": 90.0
}

def evaluate_alerts(metrics, thresholds=None):
    t = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    alerts = []
    if metrics["request_count"] == 0:
        return ["No trace data available. Load or generate traces before evaluating alerts."]
    if metrics["error_rate_pct"] > t["max_error_rate_pct"]:
        alerts.append(f"Error rate is {metrics['error_rate_pct']:.1f}% (limit {t['max_error_rate_pct']:.1f}%).")
    if metrics["p95_latency_ms"] > t["max_p95_latency_ms"]:
        alerts.append(f"P95 latency is {metrics['p95_latency_ms']:.0f} ms (limit {t['max_p95_latency_ms']:.0f} ms).")
    if metrics["avg_cost_usd"] > t["max_avg_cost_usd"]:
        alerts.append(f"Average cost is ${metrics['avg_cost_usd']:.4f}/request (limit ${t['max_avg_cost_usd']:.4f}).")
    q = metrics["avg_quality_score"]
    if q is not None and q < t["min_avg_quality_score"]:
        alerts.append(f"Average quality is {q:.1f}% (minimum {t['min_avg_quality_score']:.1f}%).")
    return alerts
