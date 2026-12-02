import unittest
from improvement.evaluate import evaluate, weakest_type
from improvement.regression import regression_test_improved_retrieval, run_regression_tests

class ImprovementCycleTests(unittest.TestCase):
    def test_weakest_category_is_found(self):
        self.assertEqual(weakest_type(evaluate("baseline")), "refunds")

    def test_improvement_does_not_reduce_overall_correct_count(self):
        before, after = evaluate("baseline"), evaluate("improved")
        self.assertGreaterEqual(sum(r["correct"] for r in after), sum(r["correct"] for r in before))

    def test_refund_regression_guard(self):
        regression_test_improved_retrieval()

    def test_all_regression_examples_pass(self):
        self.assertTrue(all(r["passed"] for r in run_regression_tests("improved")))

if __name__ == "__main__":
    unittest.main()
