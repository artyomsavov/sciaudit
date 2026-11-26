"""Compute exact block-ID evidence and verdict metrics over aligned examples."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from validate import aligned, validate_rows

VERDICTS = ("warranted", "overclaimed", "contradicted", "insufficient")


def score(gold, predictions):
    aligned(gold, predictions, "scoring")
    if not gold:
        raise ValueError("Cannot score zero examples")
    confusion = {label: dict.fromkeys(VERDICTS, 0) for label in VERDICTS}
    evidence = Counter()
    for instance_id, annotation in gold.items():
        pred = predictions[instance_id]
        confusion[annotation["verdict"]][pred["verdict"]] += 1
        expected = set(annotation["supporting_eids"])
        found = set(pred["predicted_eids"])
        evidence.update(tp=len(expected & found), fp=len(found - expected), fn=len(expected - found))
    tp, fp, fn = (evidence[key] for key in ("tp", "fp", "fn"))
    correct = sum(confusion[label][label] for label in VERDICTS)
    errors = {}
    f1 = {}
    for label, row in confusion.items():
        actual_count = sum(row.values())
        predicted_count = sum(other[label] for other in confusion.values())
        errors[label] = actual_count - row[label]
        if actual_count + predicted_count:
            f1[label] = 2 * row[label] / (actual_count + predicted_count)
    return {
        "count": len(gold), "verdict_correct": correct, "accuracy": correct / len(gold),
        "confusion_gold_rows_pred_columns": confusion, "errors_by_gold_class": errors,
        "f1_by_observed_class": f1, "macro_f1_observed_classes": sum(f1.values()) / len(f1),
        "evidence_tp": tp, "evidence_fp": fp, "evidence_fn": fn,
        "evidence_precision_micro": tp / (tp + fp) if tp + fp else None,
        "evidence_recall_micro": tp / (tp + fn) if tp + fn else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", type=Path, required=True)
    parser.add_argument("--pred", type=Path, required=True)
    args = parser.parse_args()
    gold = validate_rows(args.gold, "annotation")
    predictions = validate_rows(args.pred, "prediction")
    print(json.dumps(score(gold, predictions), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
