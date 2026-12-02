import unittest
from agent_eval.runner import load_cases,run_evaluation
class EvaluationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.cases=load_cases('data/test_cases.json')
 def test_baseline_misses_ambiguous_cases(self):
  _,m=run_evaluation(self.cases,False); self.assertGreater(m['false_negative'],0)
 def test_improved_catches_all_expected_escalations(self):
  _,m=run_evaluation(self.cases,True); self.assertEqual(m['false_negative'],0); self.assertEqual(m['escalation_recall'],1.0)
 def test_no_unnecessary_escalations_after_improvement(self):
  _,m=run_evaluation(self.cases,True); self.assertEqual(m['false_positive'],0)
 def test_case_count(self): self.assertEqual(len(self.cases),10)
if __name__=='__main__': unittest.main()
