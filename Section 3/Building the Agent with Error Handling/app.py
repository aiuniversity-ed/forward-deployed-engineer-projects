import json, uuid
import pandas as pd
import streamlit as st
from agent_project.agent import ProductionStyleAgent
from agent_project.config import AgentConfig
from agent_project.logger import StructuredLogger
from agent_project.tools import FailurePlan, SupportTools

st.set_page_config(page_title="Production-Style Agent Lab", page_icon="🛠️", layout="wide")
st.title("🛠️ Production-Style Customer Support Agent")
st.caption("Lecture 3.3 | Retries • Step limits • Graceful failures • Structured logs")
with st.sidebar:
    st.header("Agent controls")
    max_steps = st.slider("Maximum agent steps", 1, 10, 5)
    max_retries = st.slider("Maximum retries per tool", 0, 5, 2)
    failures = st.slider("Simulated failures before success", 0, 5, 0)
    st.caption("Failure injection is for teaching and testing only.")
    if st.button("Clear event log"):
        StructuredLogger().clear()
        st.success("Log cleared.")
st.subheader("1. Send a customer request")
examples = ["Where is my order ORD-1042?", "Can you explain the delivery policy?", "I want a refund for my order.", "Please create a ticket: my package arrived damaged."]
chosen = st.selectbox("Example request", examples)
message = st.text_input("Customer message", value=chosen)
if st.button("Run agent", type="primary"):
    logger = StructuredLogger()
    tools = SupportTools(FailurePlan(failures_before_success=failures))
    config = AgentConfig(max_steps=max_steps, max_retries=max_retries, retry_delay_seconds=0.1)
    result = ProductionStyleAgent(tools, config, logger).run(message, run_id=str(uuid.uuid4())[:8])
    st.session_state["last_result"] = result
if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    st.subheader("2. Agent response")
    if result["status"] == "success": st.success(result["answer"])
    elif result["status"] == "needs_human_review": st.warning(result["answer"])
    elif result["status"] == "failed": st.error(result["answer"])
    else: st.info(result["answer"])
    with st.expander("Inspect result details"): st.json(result)
st.subheader("3. Structured event log")
events = StructuredLogger().read_events()
if events:
    df = pd.DataFrame(events)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Download CSV log", df.to_csv(index=False).encode(), "agent_events.csv", "text/csv")
    jsonl = "\\n".join(json.dumps(e, ensure_ascii=False) for e in events)
    st.download_button("Download JSONL log", jsonl, "agent_events.jsonl", "application/json")
else: st.info("No events yet. Run the agent to generate structured logs.")
st.subheader("4. Suggested live experiments")
st.markdown("""
- **Normal run:** failures `0`, retries `2`; ask for order status.
- **Retry then success:** failures `2`, retries `2`; attempts 1–2 fail, attempt 3 succeeds.
- **Graceful failure:** failures `5`, retries `2`; agent stops after 3 attempts and returns a safe message.
- **Human escalation:** ask for a refund; the request is queued for review rather than executed.
""")
st.caption("Teaching demo: deterministic planner + mock tools. No LLM or real e-commerce API is connected.")
