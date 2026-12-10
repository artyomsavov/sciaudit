"""Exercise the local HTTP protocol with synthetic replies for a new claim."""
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from run import run
from src import agent, baseline
from src.ollama import Ollama
from src.paper_loader import read_jsonl
from src.validation import ROOT


class LocalGenerationTest(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.invalid = False
        transport = patch("src.ollama.urlopen", side_effect=self.synthetic_reply)
        transport.start()
        self.addCleanup(transport.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.logs = Path(tmp.name)
        self.backend = Ollama("test-model")
        self.inputs = ROOT / "data/examples/inputs.jsonl"

    def synthetic_reply(self, request, timeout):
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertEqual(request.get_method(), "POST")
        body = json.loads(request.data)
        self.calls.append(body)
        data = json.loads(body["messages"][1]["content"])
        bid = "not-in-paper" if self.invalid else data["blocks"][0]["bid"]
        pred = {"instance_id": data["instance_id"], "verdict": "warranted", "confidence": 0.6,
                "predicted_eids": [bid], "issue_tags": [], "rationale_short": "Protocol fixture."}
        reply = {"message": {"content": json.dumps(pred)}, "model": body["model"],
                 "done": True, "done_reason": "stop", "eval_count": 10}
        return io.BytesIO(json.dumps(reply).encode())

    def test_agent_baseline_and_resume(self):
        output = self.logs / "agent.jsonl"
        self.assertEqual(run(agent, self.inputs, output, self.logs, self.backend), 0)
        self.assertEqual(len(self.calls), 2)
        self.assertIn("draft", json.loads(self.calls[1]["messages"][1]["content"]))
        self.assertEqual(self.calls[0]["format"]["type"], "object")
        self.assertEqual(len(read_jsonl(output)), 1)
        self.assertEqual(run(agent, self.inputs, output, self.logs, self.backend), 0)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(run(baseline, self.inputs, self.logs / "baseline.jsonl", self.logs, self.backend), 0)
        self.assertEqual(len(self.calls), 3)

    def test_invalid_evidence_is_not_cached(self):
        self.invalid = True
        output = self.logs / "agent.jsonl"
        with self.assertRaisesRegex(ValueError, "unknown predicted_eids"):
            run(agent, self.inputs, output, self.logs, self.backend)
        self.assertFalse(output.exists())
        self.assertFalse((self.logs / "responses").exists())
