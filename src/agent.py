from pathlib import Path

from .inference import model_step
from .paper_loader import write_json
from .retrieval import B, K, K1, rank_blocks


def predict(item, paper, logs, backend=None):
    ranked = rank_blocks(paper["blocks"], item["claim"]["text"])
    selected = [paper["blocks"][idx] for idx, _ in ranked]
    draft = model_step("verify", item, paper, selected, logs, backend=backend)
    trace = {
        "instance_id": item["instance_id"],
        "retrieval": {"method": "BM25", "k": K, "k1": K1, "b": B},
        "total_blocks": len(paper["blocks"]),
        "candidates": [{"bid": paper["blocks"][idx]["bid"], "score": score} for idx, score in ranked],
        "draft": draft,
    }
    result = None
    if draft is not None:
        result = model_step("check", item, paper, selected, logs, draft, backend=backend)
        trace["checked"] = result
        if result is not None:
            trace["changed_fields"] = [field for field in draft if draft[field] != result[field]]
    write_json(Path(logs) / "traces" / f"{item['instance_id']}.json", trace)
    return result
