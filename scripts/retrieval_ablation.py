"""Recompute top-k coverage and the effect of self-check on the original claims."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paper_loader import load_paper, read_jsonl
from src.retrieval import rank_blocks


def main():
    data = ROOT / "data/submission"
    reference = {r["instance_id"]: r for r in read_jsonl(data / "final_annotations.jsonl")}
    inputs = read_jsonl(data / "inputs.jsonl")
    total = sum(len(r["supporting_eids"]) for r in reference.values())
    ks = (4, 8, 12, 24)
    hits = dict.fromkeys(ks, 0)
    stages = {s: {"correct_verdicts": 0, "exact_evidence_sets": 0} for s in ("draft", "checked")}
    changed = {"verdict": 0, "evidence_set": 0}
    for row in inputs:
        iid = row["instance_id"]
        gold = reference[iid]
        evidence = set(gold["supporting_eids"])
        blocks = load_paper(row)["blocks"]
        ranked = [blocks[i]["bid"] for i, _ in rank_blocks(blocks, row["claim"]["text"], max(ks))]
        for k in ks:
            hits[k] += len(evidence.intersection(ranked[:k]))
        trace = json.loads((ROOT / "logs/traces" / (iid + ".json")).read_text("utf-8"))
        for name, result in stages.items():
            pred = trace[name]
            result["correct_verdicts"] += pred["verdict"] == gold["verdict"]
            result["exact_evidence_sets"] += set(pred["predicted_eids"]) == evidence
        draft, checked = trace["draft"], trace["checked"]
        changed["verdict"] += draft["verdict"] != checked["verdict"]
        changed["evidence_set"] += set(draft["predicted_eids"]) != set(checked["predicted_eids"])
    print(json.dumps({"claims": len(inputs), "reference_links": total, "retrieved_links_by_k": hits,
                      "stages": stages, "changes_after_self_check": changed}, indent=2))


if __name__ == "__main__":
    main()
