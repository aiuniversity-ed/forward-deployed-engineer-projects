from .retrieval import retrieve

def run_regression_tests(strategy="improved"):
    cases = [
        ("My refund has not arrived yet.", "refund_timeline"),
        ("Where is my package?", "shipping_tracking"),
        ("How do I reset my password?", "password_reset"),
        ("Can I change the delivery address?", "address_change"),
    ]
    return [{"query":q, "expected_doc":expected,
             "actual_doc":retrieve(q, strategy, 1)[0]["doc_id"],
             "passed":retrieve(q, strategy, 1)[0]["doc_id"] == expected}
            for q, expected in cases]

def regression_test_improved_retrieval():
    actual = retrieve("My refund has not arrived yet.", "improved", 1)[0]["doc_id"]
    assert actual == "refund_timeline", f"Expected refund_timeline, got {actual}"
