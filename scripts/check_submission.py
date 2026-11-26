"""Check dataset completeness, aligned IDs, source references and review provenance."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

from validate import aligned, indexed, load_inputs, validate_rows


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_robustness(directory, inputs, papers):
    variants, variant_papers = load_inputs(directory / "inputs.jsonl")
    manifest = indexed(directory / "manifest.jsonl", "variant_instance_id")
    aligned(variants, manifest, "robustness manifest")
    validate_rows(directory / "predictions.jsonl", "prediction", variant_papers)
    require(not (variants.keys() & inputs.keys()), "Variant IDs must differ from source IDs")
    coverage = defaultdict(set)
    changes = {"claim_paraphrase", "article_format"}
    for vid, entry in manifest.items():
        sid = entry.get("source_instance_id")
        transform = entry.get("transformation")
        require(sid in inputs and transform in changes, f"{vid}: invalid source or transformation")
        require(entry.get("semantic_equivalence_checked") is True and entry.get("checked_by"),
                f"{vid}: missing equivalence check")
        require(transform not in coverage[sid], f"{sid}: duplicate {transform}")
        coverage[sid].add(transform)
        src, var = inputs[sid], variants[vid]
        require(src["paper_id"] == var["paper_id"], f"{vid}: wrong paper")
        if transform == "claim_paraphrase":
            require(src["claim"]["text"] != var["claim"]["text"] and src["article_path"] == var["article_path"],
                    f"{vid}: paraphrase must change claim only")
            require(dict(src["claim"], text=var["claim"]["text"]) == var["claim"],
                    f"{vid}: paraphrase changed claim metadata")
        else:
            require(src["article_path"] != var["article_path"] and src["claim"] == var["claim"],
                    f"{vid}: format variant must point to reformatted paper with identical claim")
            original = papers[sid]["blocks"]
            reformatted = variant_papers[vid]["blocks"]
            require(original != reformatted, f"{vid}: unchanged article")
            require([b["bid"] for b in original] == [b["bid"] for b in reformatted],
                    f"{vid}: block IDs/order changed")
            for before, after in zip(original, reformatted):
                require(dict(before, text=after["text"]) == after,
                        f"{vid}: block metadata changed in {before['bid']}")
                require(before["text"].split() == after["text"].split(),
                        f"{vid}: text changed beyond whitespace in {before['bid']}")
    require(len(coverage) >= 8 and all(kinds == changes for kinds in coverage.values()),
            "Need both robustness transformations for each of at least eight source claims")
    return len(variants)


def check(data_dir, robustness_dir, model_only):
    inputs, papers = load_inputs(data_dir / "inputs.jsonl")
    sources = indexed(data_dir / "paper_sources.jsonl", "paper_id")
    counts = Counter(row["paper_id"] for row in inputs.values())
    aligned(counts, sources, "paper sources")
    for paper_id, count in counts.items():
        require(count >= 6, f"{paper_id}: fewer than 6 claims")
        claims = [row["claim"] for row in inputs.values() if row["paper_id"] == paper_id]
        require(len({c["text"].strip() for c in claims}) == count, f"{paper_id}: duplicate claims")
        require(all(c.get("source_location", "").strip() for c in claims), f"{paper_id}: missing claim location")
    predictions = {name: validate_rows(data_dir / f"{name}_raw.jsonl", "prediction", papers)
                   for name in ("llm", "agent")}
    annotations = {}
    for name, method in (("manual", "manual"), ("agent_corrected", "agent_corrected"),
                         ("llm_corrected", "llm_corrected"), ("final_annotations", "final")):
        rows = validate_rows(data_dir / f"{name}.jsonl", "annotation", papers)
        require(all(r["method"] == method for r in rows.values()), f"{name}: incorrect method")
        annotations[name] = rows
    for name, raw in predictions.items():
        for iid, result in raw.items():
            corrected = annotations[name + "_corrected"][iid]
            changed = (result["verdict"] != corrected["verdict"] or
                       set(result["predicted_eids"]) != set(corrected["supporting_eids"]))
            require(not changed or bool(corrected["changes_from_raw"]),
                    f"{iid}: undocumented change to {name} verdict or evidence")
    reviews_path = data_dir / "reviews.jsonl"
    reviews = indexed(reviews_path, allow_empty=True)
    if reviews:
        validate_rows(reviews_path, "review", papers)
    variants = check_robustness(robustness_dir, inputs, papers)
    if model_only:
        return f"Model-only experiment complete: {len(inputs)} claims, {variants} variants; human review unverified."
    require(bool(reviews), "Independent human review missing: reviews.jsonl is empty")
    for sid, review in reviews.items():
        author = annotations["manual"][sid]["annotator_id"]
        reviewer = review["reviewer_id"]
        final = annotations["final_annotations"][sid]
        require(review["author_id"] == author and reviewer != author and review["source_checked"],
                f"{sid}: independent source review missing")
        require(final["reviewer_id"] == reviewer and final["review_status"] in {"agreed", "resolved"},
                f"{sid}: final independent agreement missing")
        require(review["agreed"] or final["review_status"] == "resolved",
                f"{sid}: disagreement has not been resolved")
        identities = [author, reviewer] + [table[sid]["annotator_id"] for table in annotations.values()]
        require(not any(s in identity.lower() for identity in identities for s in ("codex", "model", "agent", "proxy", "llm")),
                f"{sid}: model provenance cannot establish a human annotation or review")
    for name in ("manual", "llm_corrected", "agent_corrected"):
        require(any(r["human_minutes"] > 0 for r in annotations[name].values()),
                f"{name}: no recorded human work time")
    return f"Submission structurally complete: {len(inputs)} claims, {variants} variants; human provenance is self-reported."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/submission"))
    parser.add_argument("--robustness-dir", type=Path, help="defaults to robustness/ alongside the submission directory")
    parser.add_argument("--model-only", action="store_true", help="check technical artifacts without certifying human review")
    args = parser.parse_args()
    try:
        print(check(args.data_dir, args.robustness_dir or args.data_dir.parent / "robustness", args.model_only))
    except (OSError, ValueError) as error:
        sys.exit(str(error))
