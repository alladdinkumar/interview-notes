from bisect import bisect_left


# @@ trie
class Trie:
    def __init__(self):
        self.root = {}

    def insert(self, word):
        node = self.root
        for c in word:
            node = node.setdefault(c, {})
        node["$"] = True                        # end mark: a word stops here

    def _walk(self, text):
        node = self.root
        for c in text:
            node = node.get(c)
            if node is None:
                return None
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and "$" in node

    def starts_with(self, prefix):
        return self._walk(prefix) is not None


# @@ wildcard
def matches(node, word, i=0):
    """'.' stands for exactly one letter. Start with matches(trie.root, word)."""
    if i == len(word):
        return "$" in node
    if word[i] != ".":
        return word[i] in node and matches(node[word[i]], word, i + 1)
    return any(matches(child, word, i + 1) for c, child in node.items() if c != "$")


# @@ suggest
def suggest(products, typed):
    products, out = sorted(products), []
    for end in range(1, len(typed) + 1):
        prefix = typed[:end]
        first = bisect_left(products, prefix)   # the first word that is not smaller
        out.append([w for w in products[first:first + 3] if w.startswith(prefix)])
    return out
# @@ end


if __name__ == "__main__":
    t = Trie()
    for w in ("apple", "bad", "dad", "app"):
        t.insert(w)
    assert t.search("app") and t.search("apple") and not t.search("appl") and t.starts_with("appl") and not t.starts_with("x")
    assert [matches(t.root, w) for w in ("bad", ".ad", "b..", "....", "a....", ".", "")] == [True, True, True, False, True, False, False]
    shop = ["mobile", "mouse", "moneypot", "monitor", "mousepad"]
    assert suggest(shop, "mouse") == [["mobile", "moneypot", "monitor"]] * 2 + [["mouse", "mousepad"]] * 3
    assert suggest(["bat"], "x") == [[]]
