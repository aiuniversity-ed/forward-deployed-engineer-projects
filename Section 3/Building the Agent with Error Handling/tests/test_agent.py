import tempfile, unittest
from pathlib import Path
from agent_project.agent import ProductionStyleAgent
from agent_project.config import AgentConfig
from agent_project.logger import StructuredLogger
from agent_project.tools import FailurePlan, SupportTools

class AgentTests(unittest.TestCase):
    def setUp(self): self.tmp = tempfile.TemporaryDirectory(); self.log = str(Path(self.tmp.name)/"events.jsonl")
    def tearDown(self): self.tmp.cleanup()
    def build(self, failures=0, retries=2, steps=5):
        logger=StructuredLogger(self.log)
        return ProductionStyleAgent(SupportTools(FailurePlan(failures)), AgentConfig(steps,retries,0,self.log), logger), logger
    def test_order_success(self):
        a,l=self.build(); r=a.run("Where is my order ORD-1042?")
        self.assertEqual(r["status"],"success"); self.assertIn("shipped",r["answer"])
    def test_retry_then_success(self):
        a,l=self.build(2,2); r=a.run("Where is my order ORD-1042?")
        self.assertEqual(r["status"],"success")
        self.assertEqual(len([e for e in l.read_events() if e["event"]=="tool_attempt"]),3)
    def test_graceful_failure(self):
        a,l=self.build(5,2); r=a.run("Where is my order ORD-1042?")
        self.assertEqual(r["status"],"failed")
        self.assertEqual(len([e for e in l.read_events() if e["event"]=="tool_attempt"]),3)
    def test_refund_escalates(self):
        a,l=self.build(); r=a.run("I want a refund.")
        self.assertEqual(r["status"],"needs_human_review")
        self.assertTrue(any(e["event"]=="human_escalation" for e in l.read_events()))
    def test_max_steps_stops_remaining_plan(self):
        a,l=self.build(steps=1)
        r=a.run("Check order ORD-1042 and create a support ticket")
        self.assertEqual(r["status"], "max_steps_reached")
        self.assertEqual(r["planned_actions"], 2)
        self.assertTrue(any(e["event"]=="max_steps_reached" for e in l.read_events()))
    def test_empty_input(self):
        a,l=self.build(); self.assertEqual(a.run(" ")["status"],"invalid_input")

if __name__=="__main__": unittest.main()
