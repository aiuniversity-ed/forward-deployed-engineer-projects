# Lecture 4.3 — One Full Improvement Cycle

A beginner-friendly Streamlit code-along: find the weakest query type, diagnose its failure, fix retrieval, re-measure, and protect the fix with regression tests.

## Included
- `data/evaluation_queries.json`: 12 labelled queries across four categories.
- `data/knowledge_base.json`: 11 small knowledge-base articles.
- `improvement/`: retrieval, evaluation, weakest-category detection and regression checks.
- `tests/`: four automated tests.
- `app.py`: interactive Streamlit dashboard.

## Run on Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m streamlit run app.py
```

If activation is blocked, use Command Prompt:
```bat
.venv\Scripts\activate.bat
pip install -r requirements.txt
python -m streamlit run app.py
```

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Code-along
1. Run baseline evaluation.
2. Find the weakest query category and inspect its failed examples.
3. Diagnose the mismatch between customer wording and article wording.
4. Apply the synonym/intent expansion fix.
5. Re-run the same evaluation set and compare before/after results.
6. Run regression checks to ensure the fix stays.

## Scope
Offline deterministic teaching simulation. No API key, LLM, embedding model, vector database or live support integration is required. The baseline weakness is intentional. Metrics are calculated from the included small labelled dataset and are not production benchmarks.
