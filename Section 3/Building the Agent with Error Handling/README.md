# Lecture 3.3 — Production-Style Agent with Error Handling

A runnable teaching project demonstrating a bounded agent loop, bounded retries, graceful tool-failure handling, human escalation, and structured JSON Lines logs.

## Scope
This is a deterministic teaching agent with mock business tools. It does not call an LLM or a real e-commerce API. This makes the code-along reproducible and keeps attention on production control flow. In a real system, an LLM may propose a tool call, but trusted application code must validate permissions and execute it.

## Run on Windows (VS Code)
Open this folder in VS Code → Terminal → New Terminal:

```bash
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501 if the browser does not open automatically.

## Live experiments
1. Normal success: failures=0, retries=2; ask `Where is my order ORD-1042?`
2. Retry then success: failures=2, retries=2. Attempts 1–2 fail; attempt 3 succeeds.
3. Graceful failure: failures=5, retries=2. Agent stops after 3 total attempts and returns a safe message.
4. Human escalation: ask `I want a refund.` It queues the request for review rather than issuing a refund.
5. Maximum-step limit: set max steps to `1`, then ask `Check order ORD-1042 and create a support ticket`. The first action runs; the remaining action is not executed.
6. Inspect the structured event log and download CSV or JSONL.

## Run automated tests
```bash
python -m unittest discover -s tests -v
```
Expected: 6 tests pass.

## Error-handling rules
- `ToolError`: retry up to `max_retries` (so total attempts = `max_retries + 1`).
- `PermissionError`: deny immediately; do not retry.
- Unexpected exception: log and return a safe failure; do not blindly retry.
- Sensitive actions: route to human review.
- The agent loop is bounded by `max_steps`. This scenario uses one tool action; extend the planner for multi-tool plans as an exercise.

## Production considerations
Add exponential backoff with jitter, deadlines, idempotency keys for writes, per-tool timeouts, circuit breakers, backend authorization, secret/PII redaction, durable review queues, metrics, tracing, alerts, and runbooks before production use.

This is a teaching lab, not production-ready software.
