#include <cassert>
#include <queue>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;

const vector<pair<int, int>> steps{{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

// @@ islands
int numIslands(vector<vector<char>> g) {                    // a copy: the caller's grid stays
    int rows = (int)g.size(), cols = rows ? (int)g[0].size() : 0, islands = 0;
    for (int r = 0; r < rows; ++r) {
        for (int c = 0; c < cols; ++c) {
            if (g[r][c] != '1') continue;
            ++islands;
            vector<pair<int, int>> stack{{r, c}};
            g[r][c] = '0';
            while (!stack.empty()) {                        // sink the whole island
                auto [y, x] = stack.back();
                stack.pop_back();
                for (auto [dy, dx] : steps) {
                    int ny = y + dy, nx = x + dx;
                    if (ny < 0 || nx < 0 || ny >= rows || nx >= cols || g[ny][nx] != '1') continue;
                    g[ny][nx] = '0';                        // mark when adding
                    stack.push_back({ny, nx});
                }
            }
        }
    }
    return islands;
}

// @@ rotting
int orangesRotting(vector<vector<int>> g) {
    int rows = (int)g.size(), cols = (int)g[0].size(), fresh = 0, minutes = 0;
    queue<pair<int, int>> q;
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c) {
            if (g[r][c] == 2) q.push({r, c});               // all sources at once
            fresh += g[r][c] == 1;
        }
    for (; fresh && !q.empty(); ++minutes) {
        for (size_t ring = q.size(); ring > 0; --ring) {
            auto [r, c] = q.front();
            q.pop();
            for (auto [dr, dc] : steps) {
                int nr = r + dr, nc = c + dc;
                if (nr < 0 || nc < 0 || nr >= rows || nc >= cols || g[nr][nc] != 1) continue;
                g[nr][nc] = 2;
                --fresh;
                q.push({nr, nc});
            }
        }
    }
    return fresh ? -1 : minutes;
}

// @@ clone
struct Node {
    int val;
    vector<Node*> neighbors;
};

Node* cloneGraph(Node* node, unordered_map<Node*, Node*>& copy) {
    if (!node) return nullptr;
    if (auto it = copy.find(node); it != copy.end()) return it->second;
    Node* twin = copy[node] = new Node{node->val, {}};      // into the map BEFORE the neighbours
    for (Node* n : node->neighbors) twin->neighbors.push_back(cloneGraph(n, copy));
    return twin;
}

// @@ word-ladder
int ladderLength(const string& begin, const string& end, const vector<string>& words) {
    unordered_set<string> unused(words.begin(), words.end());
    if (!unused.contains(end)) return 0;
    queue<string> q;
    q.push(begin);
    for (int length = 1; !q.empty(); ++length) {
        for (size_t ring = q.size(); ring > 0; --ring) {
            string word = q.front();
            q.pop();
            if (word == end) return length;
            for (char& place : word) {
                char original = place;
                for (place = 'a'; place <= 'z'; ++place)
                    if (unused.erase(word)) q.push(word);   // erase says whether it was there
                place = original;
            }
        }
    }
    return 0;
}
// @@ end

int main() {
    assert(numIslands({{'1', '1', '0'}, {'0', '0', '0'}, {'1', '0', '1'}}) == 3 && numIslands({}) == 0);
    assert(numIslands(vector<vector<char>>(500, vector<char>(500, '1'))) == 1);
    assert(orangesRotting({{2, 1, 1}, {1, 1, 0}, {0, 1, 1}}) == 4 && orangesRotting({{2, 1, 1}, {0, 1, 1}, {1, 0, 1}}) == -1 && orangesRotting({{0, 2}}) == 0);
    Node a{1, {}}, b{2, {}}, c{3, {}};
    a.neighbors = {&b, &c}; b.neighbors = {&a, &c}; c.neighbors = {&a, &b};
    unordered_map<Node*, Node*> copy;
    Node* x = cloneGraph(&a, copy);
    assert(copy.size() == 3 && x != &a && x->neighbors[0]->val == 2 && x->neighbors[0]->neighbors[0] == x);
    for (auto [from, to] : copy) delete to;
    assert(ladderLength("hit", "cog", {"hot", "dot", "dog", "lot", "log", "cog"}) == 5 && ladderLength("hit", "cog", {"hot", "dot"}) == 0);
}
