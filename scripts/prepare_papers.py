"""Rebuild the two original papers and whitespace variants from the exact v1 PDFs."""
import argparse
import hashlib
import json
import re
import textwrap
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PAPERS = {
    "TK": ("An Optimal Second-Order Algorithm for Finite-Sum Optimization under Average Smoothness and Convexity",
           ["Artem Tsedenov", "Dmitry Kovalev"], "2610.10495v1",
           "707766f52f9c30010c40662852414906a623ce983b6f04cf47f0baeba2395a6c"),
    "ZC": ("Near-Optimal Second-Order Convex Finite-Sum Optimization under Individual Smoothness",
           ["Xinliang Zhang", "Lesi Chen", "Zonghan Li", "Jingzhao Zhang"], "2610.42040v1",
           "ea2686b7fae2d01c02716c10f3748461b829bc5797b85f1175961d2edb1eb7bb"),
}

# Transcription of all four rows of ZC, Table 1. PDF text separates cells from their rows.
TABLE = """Oracle | Smoothness & convexity | Upper bound | Lower bound
First-order | Averaged | O(n + n^(3/4) ε^(-1/2)), Allen-Zhu [5] | Ω(n + n^(3/4) ε^(-1/2)), Zhou and Gu [56]
First-order | Individual | Õ(n + n^(1/2) ε^(-1/2)), Allen-Zhu [4] | Ω(n + n^(1/2) ε^(-1/2)), Woodworth and Srebro [51]
Second-order | Averaged | Õ(n + n^(6/7) ε^(-2/7)), Tsedenov and Kovalev [49] | Ω(n + n^(6/7) ε^(-2/7)), Tsedenov and Kovalev [49]
Second-order | Individual | Õ(n + n^(5/7) ε^(-2/7)), this paper | Ω(n + n^(5/7) ε^(-2/7)), this paper"""


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def extract(pdf, paper_id):
    title, authors, version, expected = PAPERS[paper_id]
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != expected:
        raise ValueError(f"PDF SHA-256 does not match the supplied {version} version")
    blocks = []
    section = "Front matter"
    for page_no, page in enumerate(PdfReader(pdf).pages, 1):
        # Replace TeX's embedded control glyphs with whitespace (never join adjacent numbers).
        raw = re.sub(r"[\x00-\x09\x0b-\x1f]", " ", page.extract_text())
        lines = [s.strip() for s in raw.splitlines() if s.strip()]
        lines = [s for s in lines if not s.startswith("arXiv:") and
                 s != "Second Order Finite-Sum Optimization under Average Smoothness and Convexity"]
        if lines and lines[-1] == str(page_no):
            lines.pop()
        pending = []

        def emit(kind="text"):
            if pending:
                blocks.append(dict(bid=f"b{len(blocks)+1:03d}", kind=kind, section=section,
                                   page=page_no, text="\n".join(pending)))
                pending.clear()

        for line in lines:
            if paper_id == "ZC" and page_no == 2 and line.startswith("Oracle Smoothness"):
                emit("caption")
                pending.append(TABLE)
                emit("table")
                break
            heading = (line in {"ABSTRACT", "Abstract", "References"} or
                       re.fullmatch(r"(?:[1-9AB](?:\.\d+)*) [A-Z][a-zA-Z 0-9.\-]+", line)
                       and len(line) < 85 and line != "A PREPRINT" and not line.endswith("."))
            if heading:
                emit()
                section = line
                pending.append(line)
                emit("heading")
                continue
            new_unit = re.match(r"^(?:(?:Lemma|Theorem|Corollary|Definition|Assumption|Algorithm|Table)\s*\d|Proof\.|\([iv]+\) |\[\d+\] [A-Z])", line)
            if pending and (new_unit or (re.match(r"[A-Z]", line) and
                    pending[-1].endswith(".") and len(" ".join(pending)) > 150)):
                emit()
            pending.append(line)
        emit()
    return dict(paper_id=paper_id, title=title, blocks=blocks,
                source=dict(url="https://arxiv.org/abs/" + version, authors=authors, year=2026))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tk", required=True, type=Path)
    parser.add_argument("--zc", required=True, type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    sources = []
    for paper_id, pdf in (("TK", args.tk), ("ZC", args.zc)):
        paper = extract(pdf, paper_id)
        save(args.root / "data/papers" / f"{paper_id}.json", paper)
        source = {"paper_id": paper_id, "title": paper["title"], **paper["source"],
                  "version": PAPERS[paper_id][2], "pdf_sha256": PAPERS[paper_id][3]}
        sources.append(json.dumps(source, ensure_ascii=False))
        for block in paper["blocks"]:
            original = block["text"]
            block["text"] = textwrap.fill(" ".join(original.split()), width=66,
                                          break_long_words=False, break_on_hyphens=False)
            assert original.split() == block["text"].split()
        save(args.root / "data/robustness/papers" / f"{paper_id}.json", paper)
    dest = args.root / "data/submission/paper_sources.jsonl"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(sources) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
