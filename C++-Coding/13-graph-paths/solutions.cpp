#include <algorithm>
#include <cassert>
#include <functional>
#include <numeric>
#include <queue>
#include <utility>
#include <vector>
using namespace std;

const int INF = 1'000'000'000;                              // INF + a weight still fits

// @@ dijkstra
int networkDelayTime(const vector<vector<int>>& times, int n, int source) {
    vector<vector<pair<int, int>>> graph(n + 1);
    for (const auto& t : times) graph[t[0]].push_back({t[1], t[2]});
    vector<int> dist(n + 1, INF);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> heap;
    heap.push({dist[source] = 0, source});
    while (!heap.empty()) {
        auto [d, node] = heap.top();
        heap.pop();
        if (d > dist[node]) continue;                       // an old entry
        for (auto [other, w] : graph[node])
            if (d + w < dist[other]) heap.push({dist[other] = d + w, other});
    }
    int far = *max_element(dist.begin() + 1, dist.end());
    return far == INF ? -1 : far;
}

// @@ topological
vector<int> findOrder(int n, const vector<vector<int>>& prerequisites) {
    vector<vector<int>> followers(n);
    vector<int> open(n), order;
    for (const auto& p : prerequisites) {
        followers[p[1]].push_back(p[0]);
        ++open[p[0]];
    }
    for (int c = 0; c < n; ++c)
        if (!open[c]) order.push_back(c);
    for (size_t i = 0; i < order.size(); ++i)               // order is also the queue
        for (int f : followers[order[i]])
            if (--open[f] == 0) order.push_back(f);
    return (int)order.size() == n ? order : vector<int>{};  // fewer: there is a cycle
}

// @@ union-find
class UnionFind {
    vector<int> parent, size;
public:
    int groups;
    explicit UnionFind(int n) : parent(n), size(n, 1), groups(n) { iota(parent.begin(), parent.end(), 0); }
    int find(int x) {
        while (parent[x] != x) x = parent[x] = parent[parent[x]];   // shortens the path
        return x;
    }
    bool unite(int a, int b) {
        a = find(a), b = find(b);
        if (a == b) return false;                           // this edge closes a cycle
        if (size[a] < size[b]) swap(a, b);
        parent[b] = a;                                      // the small group joins the large one
        size[a] += size[b];
        --groups;
        return true;
    }
};
int countComponents(int n, const vector<vector<int>>& edges) {
    UnionFind uf(n);
    for (const auto& e : edges) uf.unite(e[0], e[1]);
    return uf.groups;
}

// @@ k-stops
int findCheapestPrice(int n, const vector<vector<int>>& flights, int source, int target, int k) {
    vector<int> price(n, INF);
    price[source] = 0;
    for (int flight = 0; flight <= k; ++flight) {           // k stops are k + 1 flights
        vector<int> next = price;                           // read the old round, write the new
        for (const auto& f : flights) next[f[1]] = min(next[f[1]], price[f[0]] + f[2]);
        price = move(next);
    }
    return price[target] >= INF ? -1 : price[target];
}
// @@ end

int main() {
    assert(networkDelayTime({{2, 1, 1}, {2, 3, 1}, {3, 4, 1}}, 4, 2) == 2 && networkDelayTime({{1, 2, 1}}, 2, 2) == -1);
    assert(networkDelayTime({{1, 2, 9}, {1, 3, 1}, {3, 2, 1}}, 3, 1) == 2);    // the detour is cheaper
    assert(findOrder(2, {{1, 0}, {0, 1}}).empty());
    auto order = findOrder(4, {{1, 0}, {2, 0}, {3, 1}, {3, 2}});
    assert(order.size() == 4 && order.front() == 0 && order.back() == 3);
    assert(countComponents(5, {{0, 1}, {1, 2}, {3, 4}, {0, 2}}) == 2 && countComponents(3, {}) == 3);
    vector<vector<int>> f{{0, 1, 100}, {1, 2, 100}, {0, 2, 500}};
    assert(findCheapestPrice(3, f, 0, 2, 1) == 200 && findCheapestPrice(3, f, 0, 2, 0) == 500 && findCheapestPrice(3, f, 2, 0, 5) == -1);
}
