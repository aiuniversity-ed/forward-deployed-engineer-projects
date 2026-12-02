import json
import tempfile
import unittest
from pathlib import Path

from monitoring.metrics import calculate_metrics
from monitoring.alerts import evaluate_alerts
from monitoring.simulator import generate_traces
from monitoring.store import load_jsonl, save_jsonl

class MonitoringTests(unittest.TestCase):
    def test_healthy_metrics_and_no_alerts(self):
        rows = generate_traces("healthy", 30, "Agent")
        metrics = calculate_metrics(rows)
        self.assertEqual(metrics["request_count"], 30)
        self.assertEqual(metrics["error_rate_pct"], 0)
        self.assertEqual(evaluate_alerts(metrics), [])

    def test_error_spike_triggers_alert(self):
        rows = generate_traces("error_spike", 30, "Agent")
        self.assertGreater(calculate_metrics(rows)["error_rate_pct"], 5)
        self.assertTrue(any("Error rate" in x for x in evaluate_alerts(calculate_metrics(rows))))

    def test_jsonl_round_trip(self):
        rows = generate_traces("healthy", 3, "RAG")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "traces.jsonl"
            save_jsonl(rows, path)
            loaded = load_jsonl(path)
            self.assertEqual(len(loaded), 3)
            self.assertEqual(loaded[0]["project"], "RAG")

    def test_invalid_jsonl_reports_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.jsonl"
            path.write_text('{"not":"a trace"}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "line 1"):
                load_jsonl(path)

    def test_quality_drop_triggers_alert(self):
        rows = generate_traces("quality_drop", 20, "RAG")
        self.assertTrue(any("quality" in x.lower() for x in evaluate_alerts(calculate_metrics(rows))))

if __name__ == "__main__":
    unittest.main()
