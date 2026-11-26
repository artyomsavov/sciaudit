"""Describe this experiment from the saved predictions, including paired variants."""

import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read(directory, name):
    return [json.loads(line) for line in (directory / name).read_text("utf-8").splitlines() if line.strip()]


def indexed(directory, name):
    rows = read(directory, name)
    result = {row["instance_id"]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate instance in {name}")
    return result


def agreement(reference, predictions):
    matches = selected = expected = exact = correct = 0
    errors = {}
    for key, truth in reference.items():
        pred = predictions[key]
        gold = set(truth["supporting_eids"])
        found = set(pred["predicted_eids"])
        correct += pred["verdict"] == truth["verdict"]
        exact += gold == found
        matches += len(gold & found)
        selected += len(found)
        expected += len(gold)
        if gold != found or pred["verdict"] != truth["verdict"]:
            errors[key] = dict(extra=sorted(found-gold), missing=sorted(gold-found),
                               predicted=pred["verdict"], reference=truth["verdict"])
    return dict(n=len(reference), correct=correct, exact_sets=exact, matches=matches,
                selected=selected, expected=expected, errors=errors)


def retrieval_coverage(reference, predictions, trace_dir):
    """Attribute missed reference blocks to candidate selection or verification."""
    total = retrieved = selected = 0
    misses = {}
    for iid, annotation in reference.items():
        trace = json.loads((trace_dir / f"{iid}.json").read_text("utf-8"))
        candidates = {entry["bid"] for entry in trace["candidates"]}
        evidence = set(predictions[iid]["predicted_eids"])
        if trace["instance_id"] != iid or evidence - candidates:
            raise ValueError(f"{iid}: prediction and retrieval trace disagree")
        gold = set(annotation["supporting_eids"])
        total += len(gold)
        retrieved += len(gold & candidates)
        selected += len(gold & evidence)
        if gold - evidence:
            misses[iid] = {"outside_candidates": sorted(gold - candidates),
                           "in_candidates_unused": sorted((gold & candidates) - evidence)}
    return dict(reference_blocks=total, in_candidates=retrieved, in_answer=selected, misses=misses)


def main():
    sub = DATA / "submission"
    rob = DATA / "robustness"
    reference = indexed(sub, "final_annotations.jsonl")
    inputs = indexed(sub, "inputs.jsonl")
    methods = {name: indexed(sub, name + "_raw.jsonl") for name in ("llm", "agent")}
    variants = indexed(rob, "predictions.jsonl")
    manifest = read(rob, "manifest.jsonl")
    summary = {"reference_classes": dict(Counter(r["verdict"] for r in reference.values()))}
    for name, predictions in methods.items():
        if predictions.keys() != reference.keys() or inputs.keys() != reference.keys():
            raise ValueError("Main experiment IDs differ")
        summary[name] = {"all": agreement(reference, predictions)}
        for paper in sorted({r["paper_id"] for r in inputs.values()}):
            group = {k: v for k, v in reference.items() if inputs[k]["paper_id"] == paper}
            summary[name][paper] = agreement(group, predictions)
    by_transform = {}
    for row in manifest:
        group = by_transform.setdefault(row["transformation"], dict(n=0, verdict_same=0, evidence_same=0,
                                        original_correct=0, variant_correct=0, evidence_changed=[]))
        source, variant = row["source_instance_id"], row["variant_instance_id"]
        orig, new = methods["agent"][source], variants[variant]
        group["n"] += 1
        group["verdict_same"] += orig["verdict"] == new["verdict"]
        group["original_correct"] += orig["verdict"] == reference[source]["verdict"]
        group["variant_correct"] += new["verdict"] == reference[source]["verdict"]
        same = set(orig["predicted_eids"]) == set(new["predicted_eids"])
        group["evidence_same"] += same
        if not same:
            group["evidence_changed"].append(source)
    summary["robustness"] = by_transform
    summary["agent_retrieval"] = retrieval_coverage(reference, methods["agent"], ROOT / "logs/traces")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
