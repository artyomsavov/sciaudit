"""Validate the supplied schemas and cross-references into a particular paper."""
import json
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = {
    "paper": "paper",
    "input": "claim_input",
    "prediction": "prediction",
    "annotation": "student_annotation",
    "review": "review",
}


@lru_cache(maxsize=None)
def validator_for(kind):
    schema_name = SCHEMAS.get(kind, kind)
    if schema_name not in SCHEMAS.values():
        raise ValueError(f"Unknown schema kind: {kind}")
    path = ROOT / "schemas" / f"{schema_name}.schema.json"
    return Draft202012Validator(json.loads(path.read_text(encoding="utf-8")))


def validate_record(kind, record, paper=None):
    error = next(validator_for(kind).iter_errors(record), None)
    if error:
        location = ".".join(map(str, error.absolute_path))
        raise ValueError(f"{kind} {location}: {error.message}")
    if kind == "paper":
        ids = [b["bid"] for b in record["blocks"]]
        if len(ids) != len(set(ids)):
            raise ValueError(f"Duplicate bid in {record['paper_id']}")
    if paper is None:
        return
    if "paper_id" in record and record["paper_id"] != paper["paper_id"]:
        raise ValueError(f"paper_id mismatch for {record.get('instance_id')}")
    valid = {block["bid"] for block in paper["blocks"]}
    for field in ("predicted_eids", "supporting_eids", "suggested_eids"):
        missing = set(record.get(field, [])) - valid
        if missing:
            raise ValueError(f"{record['instance_id']}: unknown {field}: {sorted(missing)}")
