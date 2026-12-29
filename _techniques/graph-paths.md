---
title: Graph paths, order and union-find
priority: 2
jd: Data structures and algorithms
---
## Keywords to say
Dijkstra with a min-heap · no negative weights · relax an edge · Bellman-Ford for negative weights or a limit on stops · topological sort, in-degree · directed acyclic graph · union-find, path compression · minimum spanning tree

## 30-second answer
With weights, BFS is not enough. **Dijkstra** always finishes the cheapest open node next, using a min-heap: O((V + E) log V), only without negative weights. **Bellman-Ford** relaxes all edges V − 1 times and handles negative weights. For "do A before B" I use **topological sort**: take nodes with no open conditions. If some are left over, there is a cycle. For "are these connected?" with edges that arrive one by one, **union-find** answers in almost constant time.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| cheapest or fastest way, weights ≥ 0 | Dijkstra |
| at most K stops, or negative weights | Bellman-Ford |
| all pairs, few nodes (up to about 400) | Floyd-Warshall, O(V³) |
| order of tasks, prerequisites, build order | topological sort |
| connect everything at the lowest cost | Kruskal with union-find, or Prim |
| groups that merge over time | union-find |

{{language-notes}}

### 1. Network delay time (LC 743): Dijkstra
When a node leaves the heap for the first time, its distance is final. Later entries for it are old and are skipped.

{{solution: dijkstra}}

### 2. Course schedule II (LC 210): topological sort
Count the open conditions of each node. Those with zero can go. Each finished node reduces the count of its followers.

{{solution: topological}}

### 3. Number of connected components (LC 323): union-find
Each group has a representative. Union joins two groups. Path compression makes the way to the representative short.

{{solution: union-find}}

### 4. Cheapest flights within K stops (LC 787): Bellman-Ford
K stops mean at most K + 1 flights, so K + 1 rounds. Each round must read the prices of the **previous** round, or it would use two flights at once.

{{solution: k-stops}}

### Practise next
Course schedule (LC 207) · Redundant connection (LC 684) · Path with minimum effort (LC 1631) · Min cost to connect all points (LC 1584) · Accounts merge (LC 721) · Alien dictionary (LC 269)

## Interview questions
### Why does Dijkstra fail with negative weights?
It declares a node final when it leaves the heap. A later negative edge could make that node cheaper after all, and Dijkstra would not notice.

### What is the difference between Dijkstra and BFS?
BFS is Dijkstra with all weights equal to one: a simple queue is then already sorted. If the weights are only 0 and 1, a deque is enough: 0 to the front, 1 to the back.

### How do you find a cycle in a directed graph?
Topological sort: if not all nodes come out, the rest contains a cycle. Or DFS with three colours: an edge to a node that is still "in work" closes a cycle.

### How fast is union-find?
With path compression and union by size, nearly constant per operation: O(α(n)), where α is below 5 for every real size.

### What is A*?
Dijkstra with an estimate of the remaining distance. It looks towards the target first. The estimate must never be too high, or the result may be wrong.

### Is a topological order unique?
Only if each two neighbours in the order are joined by an edge. In general there are many correct orders, so a **test** must check the conditions, not compare with one fixed list.

### How do you test a shortest path function?
Source only, node not reachable, two ways with equal cost, a direct edge that costs more than a detour, parallel edges. Random small graphs compared with Floyd-Warshall.

## Traps
- Missing the check for old heap entries: still correct, but much slower.
- Bellman-Ford with a limit on stops, updated in the same array.
- Union-find on a **directed** question.
- Prerequisite pairs read the wrong way round.

## Lead angle
Service start order, pipeline stages and test dependencies are topological sorts, and a cycle there is a real defect. When you plan parallel test stages, the longest chain of dependencies gives the shortest possible time, no matter how many machines you add.
