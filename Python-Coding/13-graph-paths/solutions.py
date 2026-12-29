import heapq
import random
from collections import defaultdict

INF = float("inf")


# @@ dijkstra
def network_delay(times, n, source):
    graph = defaultdict(list)
    for a, b, w in times:
        graph[a].append((b, w))
    final, heap = {}, [(0, source)]
    while heap:
        d, node = heapq.heappop(heap)
        if node in final:
            continue                            # an old, more expensive entry
        final[node] = d
        for other, w in graph[node]:
            if other not in final:
                heapq.heappush(heap, (d + w, other))
    return max(final.values()) if len(final) == n else -1


# @@ topological
def find_order(n, prerequisites):
    followers, open_conditions = defaultdict(list), [0] * n
    for course, before in prerequisites:
        followers[before].append(course)
        open_conditions[course] += 1
    ready = [c for c in range(n) if open_conditions[c] == 0]
    for course in ready:                        # the list grows while we walk through it
        for f in followers[course]:
            open_conditions[f] -= 1
            if open_conditions[f] == 0:
                ready.append(f)
    return ready if len(ready) == n else []     # fewer: there is a cycle


# @@ union-find
class UnionFind:
    def __init__(self, n):
        self.parent, self.size, self.groups = list(range(n)), [1] * n, n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]    # shortens the path
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False                        # already connected: this edge closes a cycle
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a                      # the small group joins the large one
        self.size[a] += self.size[b]
        self.groups -= 1
        return True


def count_components(n, edges):
    uf = UnionFind(n)
    for a, b in edges:
        uf.union(a, b)
    return uf.groups


# @@ k-stops
def cheapest_price(n, flights, source, target, k):
    price = [INF] * n
    price[source] = 0
    for _ in range(k + 1):                      # k stops are k + 1 flights
        following = price[:]                    # read the old round, write the new one
        for a, b, cost in flights:
            following[b] = min(following[b], price[a] + cost)
        price = following
    return price[target] if price[target] < INF else -1
# @@ end


if __name__ == "__main__":
    assert network_delay([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2) == 2 and network_delay([[1, 2, 1]], 2, 2) == -1
    assert find_order(2, [[1, 0], [0, 1]]) == [] and find_order(1, []) == [0]
    order = find_order(4, [[1, 0], [2, 0], [3, 1], [3, 2]])
    assert all(order.index(b) < order.index(a) for a, b in [[1, 0], [2, 0], [3, 1], [3, 2]])     # check the rule
    assert count_components(5, [[0, 1], [1, 2], [3, 4]]) == 2 and count_components(3, []) == 3
    f = [[0, 1, 100], [1, 2, 100], [0, 2, 500]]
    assert [cheapest_price(3, f, 0, 2, k) for k in (1, 0)] == [200, 500] and cheapest_price(3, f, 2, 0, 5) == -1
    random.seed(1)
    for _ in range(100):                        # compare with Floyd-Warshall
        n = random.randint(1, 6)
        edges = [(random.randint(1, n), random.randint(1, n), random.randint(0, 9)) for _ in range(random.randint(0, 14))]
        d = {(a, b): 0 if a == b else INF for a in range(1, n + 1) for b in range(1, n + 1)}
        for a, b, w in edges:
            d[a, b] = min(d[a, b], w)
        for via in range(1, n + 1):
            for a, b in d:
                d[a, b] = min(d[a, b], d[a, via] + d[via, b])
        far = max(d[1, b] for b in range(1, n + 1))
        assert network_delay(edges, n, 1) == (-1 if far == INF else far)
