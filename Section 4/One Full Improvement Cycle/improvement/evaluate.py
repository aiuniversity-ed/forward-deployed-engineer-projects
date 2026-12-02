from collections import defaultdict
from .dataset import CASES
from .retrieval import retrieve

def evaluate(strategy="baseline"):
    rows = []
    for case in CASES:
        result = retrieve(case["query"], strategy, 1)[0]
        rows.append({"case_id":case["id"], "query":case["query"], "query_type":case["query_type"],
                     "expected_doc":case["expected_doc"], "retrieved_doc":result["doc_id"],
                     "score":result["score"], "correct":result["doc_id"] == case["expected_doc"]})
    return rows

def accuracy_by_type(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["query_type"]].append(bool(row["correct"]))
    return {k: {"correct":sum(v), "total":len(v), "accuracy_pct":round(100*sum(v)/len(v),1)}
            for k,v in sorted(groups.items())}

def weakest_type(rows):
    stats = accuracy_by_type(rows)
    return min(stats, key=lambda k:(stats[k]["accuracy_pct"], k)) if stats else None
