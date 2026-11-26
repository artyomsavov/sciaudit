"""BM25 over all article blocks. Ties preserve original block order."""
import math
import re
import unicodedata
from collections import Counter

K = 12
K1 = 1.2
B = 0.75
STOP = frozenset("a an and are as at be by for from in into is it of on or that the their this to under we which with".split())


def tokens(text):
    words = re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold())
    return [word for word in words if word not in STOP]


def rank_blocks(blocks, claim, k=K):
    query = set(tokens(claim))
    documents = [
        Counter(tokens(" ".join(str(block.get(field, "")) for field in ("section", "label", "text"))))
        for block in blocks
    ]
    lengths = [sum(counts.values()) for counts in documents]
    avg_len = sum(lengths) / len(documents) or 1
    df = Counter(term for counts in documents for term in query.intersection(counts))
    ranked = []
    for index, (counts, length) in enumerate(zip(documents, lengths)):
        norm = K1 * (1 - B + B * length / avg_len)
        score = sum(
            math.log1p((len(documents) - df[t] + 0.5) / (df[t] + 0.5))
            * counts[t] * (K1 + 1) / (counts[t] + norm)
            for t in sorted(query.intersection(counts))
        )
        ranked.append((index, score))
    return sorted(ranked, key=lambda pair: -pair[1])[:k]
