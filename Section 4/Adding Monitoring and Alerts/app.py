import json
from pathlib import Path
import pandas as pd
import streamlit as st

from monitoring.store import load_jsonl, save_jsonl
from monitoring.simulator import generate_traces
from monitoring.metrics import calculate_metrics
from monitoring.alerts import DEFAULT_THRESHOLDS, evaluate_alerts

ROOT = Path(__file__).parent
DATA_PATH = ROOT / "data" / "sample_traces.jsonl"

st.set_page_config(page_title="FDE Monitoring & Alerts", page_icon="📈", layout="wide")
st.title("📈 Monitoring and Alerts Dashboard")
st.caption("Lecture 4.2 | Synthetic teaching project — not connected to a live production system.")

if "records" not in st.session_state:
    try:
        st.session_state.records = load_jsonl(DATA_PATH)
    except Exception as exc:
        st.error(f"Could not load sample_traces.jsonl: {exc}")
        st.session_state.records = []

with st.sidebar:
    st.header("Trace data")
    project = st.selectbox("Project", ["Agent", "RAG"])
    scenario = st.selectbox("Demo scenario", ["healthy", "latency_spike", "error_spike", "cost_spike", "quality_drop"])
    count = st.slider("Number of traces", 10, 100, 30, 5)
    if st.button("Generate demo traces", use_container_width=True):
        st.session_state.records = generate_traces(scenario, count, project)
        st.success(f"Generated {count} synthetic traces.")
    uploaded = st.file_uploader("Or upload a JSONL trace file", type=["jsonl"])
    if uploaded is not None and st.button("Load uploaded traces", use_container_width=True):
        temp = ROOT / "data" / "_uploaded_tmp.jsonl"
        temp.write_bytes(uploaded.getvalue())
        try:
            st.session_state.records = load_jsonl(temp)
            st.success(f"Loaded {len(st.session_state.records)} traces.")
        except Exception as exc:
            st.error(str(exc))
        finally:
            temp.unlink(missing_ok=True)
    st.divider()
    st.subheader("Alert thresholds")
    max_error = st.number_input("Max error rate (%)", 0.0, 100.0, float(DEFAULT_THRESHOLDS["max_error_rate_pct"]), 0.5)
    max_p95 = st.number_input("Max P95 latency (ms)", 1.0, 60000.0, float(DEFAULT_THRESHOLDS["max_p95_latency_ms"]), 100.0)
    max_cost = st.number_input("Max average cost ($)", 0.0, 10.0, float(DEFAULT_THRESHOLDS["max_avg_cost_usd"]), 0.001, format="%.3f")
    min_quality = st.number_input("Minimum quality score (%)", 0.0, 100.0, float(DEFAULT_THRESHOLDS["min_avg_quality_score"]), 1.0)

records = st.session_state.records
metrics = calculate_metrics(records)
thresholds = {
    "max_error_rate_pct": max_error,
    "max_p95_latency_ms": max_p95,
    "max_avg_cost_usd": max_cost,
    "min_avg_quality_score": min_quality
}
alerts = evaluate_alerts(metrics, thresholds)

if not records:
    st.warning("No trace data loaded. Generate demo traces or upload a JSONL file.")
else:
    a, b, c, d, e, f = st.columns(6)
    a.metric("Requests", metrics["request_count"])
    b.metric("Error rate", f"{metrics['error_rate_pct']:.1f}%")
    c.metric("Avg latency", f"{metrics['avg_latency_ms']:.0f} ms")
    d.metric("P95 latency", f"{metrics['p95_latency_ms']:.0f} ms")
    e.metric("Avg cost / request", f"${metrics['avg_cost_usd']:.4f}")
    f.metric("Avg quality", "N/A" if metrics["avg_quality_score"] is None else f"{metrics['avg_quality_score']:.1f}%")

st.subheader("Alert status")
if not records:
    st.info(alerts[0])
elif alerts:
    for alert in alerts:
        st.error("🚨 " + alert)
else:
    st.success("✅ All configured thresholds are within limits.")

if records:
    df = pd.DataFrame(records)
    left, right = st.columns(2)
    with left:
        st.subheader("Latency over time")
        st.line_chart(df.set_index("timestamp")[["latency_ms"]])
    with right:
        st.subheader("Cost over time")
        st.line_chart(df.set_index("timestamp")[["cost_usd"]])
    st.subheader("Trace details")
    st.dataframe(df, use_container_width=True, hide_index=True)
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    jsonl_bytes = ("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\\n").encode("utf-8")
    x, y = st.columns(2)
    x.download_button("Download CSV", csv_bytes, "monitoring_traces.csv", "text/csv")
    y.download_button("Download JSONL", jsonl_bytes, "monitoring_traces.jsonl", "application/json")
    if st.button("Save current traces to data/sample_traces.jsonl"):
        save_jsonl(records, DATA_PATH)
        st.success("Saved traces to data/sample_traces.jsonl")

with st.expander("What this demo does and does not do"):
    st.markdown("""
- Reads real JSONL files with trace records and validates required fields.
- Calculates request count, error rate, average latency, P95 latency, average cost, and average quality.
- Compares those metrics with editable thresholds and displays dashboard alerts.
- Generates synthetic scenarios for classroom demonstrations.
- **Does not** instrument the earlier RAG/agent projects automatically.
- **Does not** send email, SMS, Slack, or pager notifications.
- **Does not** represent real production measurements.
""")
