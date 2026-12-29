#include <algorithm>
#include <array>
#include <cassert>
#include <memory>
#include <string>
#include <vector>
using namespace std;

// @@ trie
class Trie {
public:
    struct Node {
        array<unique_ptr<Node>, 26> next;
        bool end = false;                                   // a word stops here
    };
    Node root;

    void insert(const string& word) {
        Node* node = &root;
        for (char c : word) {
            auto& child = node->next[c - 'a'];              // only a to z
            if (!child) child = make_unique<Node>();
            node = child.get();
        }
        node->end = true;
    }
    const Node* walk(const string& text) const {
        const Node* node = &root;
        for (char c : text)
            if (!(node = node->next[c - 'a'].get())) return nullptr;
        return node;
    }
    bool search(const string& word) const {
        const Node* node = walk(word);
        return node && node->end;
    }
    bool startsWith(const string& prefix) const { return walk(prefix) != nullptr; }
};

// @@ wildcard
bool matches(const Trie::Node* node, const string& word, size_t i = 0) {
    if (!node) return false;
    if (i == word.size()) return node->end;
    if (word[i] != '.') return matches(node->next[word[i] - 'a'].get(), word, i + 1);
    return any_of(node->next.begin(), node->next.end(),     // a dot: try every child
                  [&](const auto& child) { return matches(child.get(), word, i + 1); });
}

// @@ suggest
vector<vector<string>> suggestedProducts(vector<string> products, const string& typed) {
    sort(products.begin(), products.end());
    vector<vector<string>> out;
    auto from = products.begin();
    for (size_t length = 1; length <= typed.size(); ++length) {
        string prefix = typed.substr(0, length);
        from = lower_bound(from, products.end(), prefix);   // never moves back
        out.emplace_back();
        for (auto it = from; it != products.end() && it - from < 3 && it->starts_with(prefix); ++it)
            out.back().push_back(*it);
    }
    return out;
}
// @@ end

int main() {
    Trie t;
    for (string w : {"apple", "bad", "dad", "app"}) t.insert(w);
    assert(t.search("app") && t.search("apple") && !t.search("appl") && t.startsWith("appl") && !t.startsWith("x"));
    assert(matches(&t.root, ".ad") && matches(&t.root, "b..") && !matches(&t.root, "....") && matches(&t.root, "a....") && !matches(&t.root, ""));
    auto s = suggestedProducts({"mobile", "mouse", "moneypot", "monitor", "mousepad"}, "mouse");
    assert((s[0] == vector<string>{"mobile", "moneypot", "monitor"}) && s[1] == s[0] && (s[4] == vector<string>{"mouse", "mousepad"}));
    assert((suggestedProducts({"bat"}, "x") == vector<vector<string>>{{}}));
}
