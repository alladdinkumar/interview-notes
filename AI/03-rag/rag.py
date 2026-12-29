"""A complete small RAG without any service: keyword search, meaning search, fusion, grounded answer."""
import math
import re
from collections import Counter

DOCS = {
    "reset": "To reset a forgotten password open Settings and choose Reset password. The link expires in 30 minutes.",
    "refund": "Refunds are paid to the original card within 5 working days after approval.",
    "e4012": "Error E4012 means the payment provider did not answer in time. Retry with the same key.",
    "lock": "After five failed sign in attempts the account is locked for 15 minutes.",
}
SYNONYMS = {"login": "sign", "signin": "sign", "money": "refunds", "back": "paid", "blocked": "locked"}   # stands in for embeddings


STOP = set("a an the is are was what how do does i to of in for and or my it with".split())


def words(text):
    """Without the stop list, "is" would weigh as much as "E4012" in a collection this small."""
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def bm25(question, docs, k1=1.5, b=0.75):
    """Keyword search: rare words count more, repeated words count less and less, long texts are discounted."""
    parsed = {d: Counter(words(t)) for d, t in docs.items()}
    average = sum(sum(c.values()) for c in parsed.values()) / len(parsed)
    scores = Counter()
    for w in set(words(question)):
        n = sum(w in c for c in parsed.values())
        idf = math.log(1 + (len(parsed) - n + 0.5) / (n + 0.5))
        for d, c in parsed.items():
            if w in c:
                scores[d] += idf * c[w] * (k1 + 1) / (c[w] + k1 * (1 - b + b * sum(c.values()) / average))
    return [d for d, _ in scores.most_common()]


def by_meaning(question, docs):
    return bm25(" ".join(SYNONYMS.get(w, w) for w in words(question)), docs)


# @@ fusion
def fuse(*rankings, k=60):
    """Reciprocal rank fusion: needs only positions, so different scores can be combined."""
    scores = Counter()
    for ranking in rankings:
        for position, doc in enumerate(ranking, start=1):
            scores[doc] += 1 / (k + position)
    return [doc for doc, _ in scores.most_common()]


def recall_at_k(found, relevant, k):
    return len(set(found[:k]) & set(relevant)) / len(relevant)
# @@ end


def build_prompt(question, docs, k=2):
    top = fuse(bm25(question, docs), by_meaning(question, docs))[:k]
    if not top:
        return None                               # nothing found: say so, do not ask the model to guess
    context = "\n".join(f"[{d}] {docs[d]}" for d in top)
    return f"Answer only from the sources and cite them. If they do not contain the answer, say so.\n{context}\nQuestion: {question}"


if __name__ == "__main__":
    assert bm25("what is E4012", DOCS)[0] == "e4012"
    assert by_meaning("login blocked", DOCS)[0] == "lock" and bm25("login blocked", DOCS) == []
    assert fuse(["a", "b", "c"], ["b", "d"])[0] == "b"                 # in both lists beats first in one
    assert recall_at_k(["a", "b", "c"], ["b", "z"], 3) == 0.5
    assert "[lock]" in build_prompt("login blocked", DOCS)
    assert build_prompt("zebra", DOCS) is None
