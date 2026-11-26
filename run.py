"""Generate model work orders, or replay the responses for a completed run."""
import argparse
import sys
from pathlib import Path

from src import agent, baseline
from src.paper_loader import load_paper, read_jsonl, write_jsonl
from src.validation import ROOT, validate_record


def run(method, input_path, output_path, logs):
    items = read_jsonl(input_path)
    if not items:
        raise ValueError(f"Empty input: {input_path}")
    seen = set()
    predictions = []
    pending = []
    papers = {}
    for item in items:
        validate_record("input", item)
        iid = item["instance_id"]
        if iid in seen:
            raise ValueError(f"Duplicate instance_id: {iid}")
        seen.add(iid)
        path = item["article_path"]
        if path not in papers:
            papers[path] = load_paper(item)
        paper = papers[path]
        validate_record("input", item, paper)
        result = method.predict(item, paper, logs)
        if result is None:
            pending.append(iid)
        else:
            predictions.append(result)
    if pending:
        print(f"Waiting for subagent responses for {len(pending)} instances: {', '.join(pending)}. "
              f"See {logs}/requests. Output requires a complete batch.", file=sys.stderr)
        return 2
    write_jsonl(output_path, predictions)
    print(f"Wrote {len(predictions)} predictions to {output_path}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=["baseline", "agent"], required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--logs", type=Path, default=ROOT / "logs")
    args = parser.parse_args()
    try:
        return run(baseline if args.method == "baseline" else agent, args.input, args.output, args.logs)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
