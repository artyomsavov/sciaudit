"""Load full local papers and write UTF-8 experiment files."""
import json
import os
import tempfile
from pathlib import Path

from .validation import ROOT, validate_record


def read_jsonl(path):
    rows = []
    with Path(path).open(encoding="utf-8-sig") as handle:
        for number, line in enumerate(handle, 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except ValueError as exc:
                    raise ValueError(f"{path}:{number}: {exc}") from exc
    return rows


def load_paper(input_record, root=ROOT):
    root = Path(root).resolve()
    path = (root / input_record["article_path"]).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"article_path outside the project: {path}")
    paper = json.loads(path.read_text(encoding="utf-8-sig"))
    validate_record("paper", paper)
    validate_record("input", input_record, paper)
    return paper


def write_text(path, content):
    """Replace complete files, including on Windows; never expose a partial JSON."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        temporary.write_text(content, encoding="utf-8", newline="\n")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def write_json(path, record):
    write_text(path, json.dumps(record, ensure_ascii=False, indent=2) + "\n")


def write_jsonl(path, records):
    write_text(path, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records))
