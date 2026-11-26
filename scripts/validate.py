"""Validate a paper or a complete aligned JSONL file against the project schemas."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.paper_loader import load_paper, read_jsonl
from src.validation import validate_record


def indexed(path, key="instance_id", *, allow_empty=False):
    rows = {}
    for line_no, row in enumerate(read_jsonl(path), 1):
        if not isinstance(row, dict) or not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"{path}:{line_no}: missing or invalid {key}")
        if row[key] in rows:
            raise ValueError(f"{path}:{line_no}: duplicate {key} {row[key]}")
        rows[row[key]] = row
    if not rows and not allow_empty:
        raise ValueError(f"{path}: no records")
    return rows


def aligned(expected, actual, context):
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    if missing or extra:
        raise ValueError(f"{context}: missing IDs {missing}, unexpected IDs {extra}")


def load_inputs(path):
    inputs = indexed(path)
    papers = {}
    for instance_id, record in inputs.items():
        try:
            validate_record("input", record)
            key = (record["paper_id"], record["article_path"])
            if key not in papers:
                papers[key] = load_paper(record)
        except (ValueError, OSError) as exc:
            raise ValueError(f"{path}: {instance_id}: {exc}") from exc
    return inputs, {i: papers[r["paper_id"], r["article_path"]] for i, r in inputs.items()}


def validate_rows(path, kind, papers=None):
    rows = indexed(path)
    if papers is not None:
        aligned(papers, rows, path)
    for instance_id, row in rows.items():
        try:
            validate_record(kind, row, None if papers is None else papers[instance_id])
        except ValueError as exc:
            raise ValueError(f"{path}: {instance_id}: {exc}") from exc
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", required=True, choices=["paper", "input", "prediction", "annotation", "review"])
    parser.add_argument("--path", required=True, type=Path)
    parser.add_argument("--inputs", type=Path, help="aligned inputs.jsonl for validating paper block references")
    args = parser.parse_args()
    if args.kind == "paper":
        validate_record("paper", json.loads(args.path.read_text(encoding="utf-8")))
        count = 1
    elif args.kind == "input":
        inputs, _ = load_inputs(args.path)
        count = len(inputs)
    else:
        inputs_path = args.inputs or args.path.with_name("inputs.jsonl")
        _, papers = load_inputs(inputs_path)
        count = len(validate_rows(args.path, args.kind, papers))
    print(f"OK: {args.path} ({count} records)")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
