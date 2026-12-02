import json
from pathlib import Path
from .policy import EscalationPolicy
from .metrics import calculate_metrics
def load_cases(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def run_evaluation(cases, improved=False):
    ds=[EscalationPolicy(improved).evaluate(c) for c in cases]
    return ds,calculate_metrics(ds)
