"""Replay the saved subagent experiment using only inputs, articles and responses."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from run import run
from src import agent, baseline
from src.paper_loader import read_jsonl
from src.validation import ROOT


class ReproductionTest(unittest.TestCase):
    def test_rebuild_all_predictions_and_traces(self):
        with tempfile.TemporaryDirectory() as directory:
            logs = Path(directory)
            shutil.copytree(ROOT / "logs/responses", logs / "responses")
            for method, group, filename in (
                (baseline, "submission", "llm_raw"),
                (agent, "submission", "agent_raw"),
                (agent, "robustness", "predictions"),
            ):
                data = ROOT / "data" / group
                output = logs / f"{filename}.jsonl"
                self.assertEqual(run(method, data / "inputs.jsonl", output, logs), 0)
                self.assertEqual(read_jsonl(output), read_jsonl(data / output.name))
            for kind in ("requests", "traces"):
                expected = ROOT / "logs" / kind
                actual = logs / kind
                files = {p.relative_to(expected) for p in expected.rglob("*.json")}
                self.assertEqual(files, {p.relative_to(actual) for p in actual.rglob("*.json")})
                for name in files:
                    with self.subTest(name=name):
                        saved = json.loads((expected / name).read_text("utf-8"))
                        rebuilt = json.loads((actual / name).read_text("utf-8"))
                        if kind == "traces":
                            self.assertEqual(len(saved["candidates"]), len(rebuilt["candidates"]))
                            for left, right in zip(saved["candidates"], rebuilt["candidates"]):
                                self.assertAlmostEqual(left.pop("score"), right.pop("score"), delta=1e-12)
                        self.assertEqual(saved, rebuilt)

    def test_new_claim_and_stale_response(self):
        with tempfile.TemporaryDirectory() as directory:
            logs = Path(directory)
            inputs = ROOT / "data/examples/inputs.jsonl"
            output = logs / "result.jsonl"
            self.assertEqual(run(baseline, inputs, output, logs), 2)
            request = next((logs / "requests/baseline").glob("*.json"))
            response = logs / "responses/baseline" / request.name
            response.parent.mkdir(parents=True)
            response.write_text(json.dumps({"request_sha256": "wrong"}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Stale response"):
                run(baseline, inputs, output, logs)
            self.assertFalse(output.exists())
