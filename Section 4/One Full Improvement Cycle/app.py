import sys
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from improvement.evaluate import evaluate, accuracy_by_type, weakest_type
from improvement.regression import run_regression_tests

st.set_page_config(page_title="One Full Improvement Cycle", page_icon="🔁", layout="wide")
st.title("🔁 One Full Improvement Cycle")
st.caption("Lecture 4.3 | Measure → Diagnose → Fix → Re-measure → Regression test")

if "strategy" not in st.session_state:
    st.session_state.strategy = "baseline"

with st.sidebar:
    st.header("Experiment controls")
    st.write("The baseline has an intentional weakness in one query category.")
    if st.button("Run baseline"):
        st.session_state.strategy = "baseline"
    if st.button("Apply improvement"):
        st.session_state.strategy = "improved"
    st.info("Current mode: " + st.session_state.strategy.title())

rows = evaluate(st.session_state.strategy)
stats = accuracy_by_type(rows)
weak = weakest_type(rows)
overall = round(100 * sum(r["correct"] for r in rows) / len(rows), 1)

st.subheader("1. Measure")
a,b,c = st.columns(3)
a.metric("Test queries", len(rows))
b.metric("Overall retrieval accuracy", f"{overall:.1f}%")
c.metric("Weakest query type", weak.replace("_"," ").title())
chart = pd.DataFrame([{"Query type":k.replace("_"," ").title(),"Accuracy (%)":v["accuracy_pct"]} for k,v in stats.items()])
st.bar_chart(chart.set_index("Query type"))
st.dataframe(pd.DataFrame([{"Query type":k,"Correct":v["correct"],"Total":v["total"],"Accuracy (%)":v["accuracy_pct"]} for k,v in stats.items()]), use_container_width=True, hide_index=True)

st.subheader("2. Diagnose")
weak_rows = [r for r in rows if r["query_type"] == weak]
st.write(f"Weakest category: **{weak}**. Inspect the expected and retrieved documents to see why customer wording is not matching the knowledge-base wording.")
st.dataframe(pd.DataFrame(weak_rows), use_container_width=True, hide_index=True)

st.subheader("3. Fix")
st.write("The improvement adds a small synonym/intent expansion layer before lexical scoring. For example, 'refund has not arrived' is expanded with 'processed', 'payment method' and 'business days'.")
st.code('if "arrived" in query.lower():\n    expanded_query += " processed payment method business days pending"', language="python")
st.caption("Select **Apply improvement** in the sidebar to switch to the improved retrieval strategy.")

st.subheader("4. Re-measure")
before, after = evaluate("baseline"), evaluate("improved")
before_acc = round(100*sum(x["correct"] for x in before)/len(before),1)
after_acc = round(100*sum(x["correct"] for x in after)/len(after),1)
x,y = st.columns(2)
x.metric("Baseline accuracy", f"{before_acc:.1f}%")
y.metric("Improved accuracy", f"{after_acc:.1f}%", delta=f"{after_acc-before_acc:+.1f} points")
comparison = []
for kind in sorted({r["query_type"] for r in before}):
    bstats = accuracy_by_type([r for r in before if r["query_type"] == kind])[kind]
    astats = accuracy_by_type([r for r in after if r["query_type"] == kind])[kind]
    comparison.append({"Query type":kind,"Before (%)":bstats["accuracy_pct"],"After (%)":astats["accuracy_pct"],"Change (points)":round(astats["accuracy_pct"]-bstats["accuracy_pct"],1)})
st.dataframe(pd.DataFrame(comparison), use_container_width=True, hide_index=True)
st.bar_chart(pd.DataFrame([{"Version":"Baseline","Accuracy (%)":before_acc},{"Version":"Improved","Accuracy (%)":after_acc}]).set_index("Version"))
st.download_button("Download before/after results CSV", pd.DataFrame(comparison).to_csv(index=False).encode(), "improvement_cycle_results.csv", "text/csv")

st.subheader("5. Add and run regression tests")
checks = run_regression_tests("improved")
passed = sum(item["passed"] for item in checks)
st.metric("Regression checks passed", f"{passed}/{len(checks)}")
for item in checks:
    if item["passed"]:
        st.success(f"PASS — {item['query']} → {item['actual_doc']}")
    else:
        st.error(f"FAIL — {item['query']} expected {item['expected_doc']}, got {item['actual_doc']}")

with st.expander("Teaching project scope"):
    st.write("This is an offline deterministic retrieval simulation with 12 labelled queries. It uses lexical matching and synonym expansion, not embeddings or an LLM. Results are teaching measurements, not production performance claims.")
