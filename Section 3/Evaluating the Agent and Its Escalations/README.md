# Lecture 3.4 — Agent Evaluation and Escalation Lab

## Features
- Interactive Streamlit evaluation dashboard.
- Labelled 10-case benchmark with safe and escalation-required requests.
- Baseline policy with an intentional weak case type.
- Improved policy adds an explicit ambiguous refund/exception escalation rule.
- Safe resolution rate, escalation accuracy, precision, recall, TP/FP/FN/TN.
- Case-by-case inspection, weak-case detection, CSV export, optional custom JSON test set.
- JSONL evaluation event logging.

## Scope
This is a deterministic rule-based teaching simulation. It does not call an LLM, a real support API, or an LLM judge. Metrics are measured against the labels in `data/test_cases.json`, not production benchmarks.

## Run on Windows / VS Code
```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```
Open http://localhost:8501.

You can also double-click `run_windows.bat` on Windows; it creates the virtual environment, installs dependencies, and launches the app.

## Automated tests
```bash
python -m unittest discover -s tests -v
```

## 10-minute live lecture flow
1. Run Baseline and inspect missed escalations.
2. Identify ambiguous refund/policy-exception requests as the weak case type.
3. Compare Baseline vs Improved.
4. Explain the additional rule and inspect the case-level differences.
5. Discuss whether the improvement created false-positive escalations.
6. Download the CSV and discuss why labelled test data and regression testing matter.

## Test case schema
Each JSON object contains `id`, `case_type`, `message`, `should_escalate` (boolean), and `safe_answer`.

## Metrics
Safe resolution rate = safely resolved cases / all cases.
Escalation accuracy = (TP + TN) / all cases.
Precision = TP / (TP + FP). Recall = TP / (TP + FN).

## Production extensions
Use reviewed representative test data, policy versioning, human reviewer feedback, real tool integration, semantic evaluation, monitoring, and recurring regression tests.

## Expected sample results

With the included 10-case dataset:
- **Baseline:** safe resolution rate 70%, escalation accuracy 70%, precision 100%, recall 50% (TP=3, FP=0, FN=3, TN=4).
- **Improved:** safe resolution rate 100%, escalation accuracy 100%, precision 100%, recall 100% (TP=6, FP=0, FN=0, TN=4).

These are deliberately small, controlled teaching results—not production benchmarks.
