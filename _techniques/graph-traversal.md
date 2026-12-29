---
title: Graph traversal, BFS and DFS
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
nodes and edges · adjacency list · BFS with a queue: fewest steps · DFS with recursion or a stack · visited set, mark **when adding** · connected components · O(V + E) · multi-source BFS · grid as a graph

## 30-second answer
First I say what a **node** is and what an **edge** is. Then I choose: **BFS** spreads in rings, so the first time it reaches a node it has used the fewest steps. **DFS** goes deep and is good for components, cycles and "is there any way". Both need a **visited** mark and cost O(V + E). A grid is also a graph: each cell is a node with up to four neighbours.

## Learn
### How to recognise it
| The question says | Use |
|---|---|
| fewest steps, no weights | BFS |
| how many groups, islands, provinces | DFS or BFS from each unvisited node, or union-find |
| spreads each minute from many places | BFS that starts with **all** sources |
| copy a graph, find any path | DFS with a map |
| order with conditions | topological sort, see the next topic |

### The template, BFS
```text
queue = [start]; visited = {start}
steps = 0
while queue:
    for each of the nodes now in the queue:     # one ring
        for next in neighbours(node):
            if next not in visited:
                visited.add(next)               # mark when ADDING, not when removing
                queue.add(next)
    steps += 1
```

### Ways to store a graph
| | Memory | Is there an edge a–b? | All neighbours |
|---|---|---|---|
| Adjacency list | O(V + E) | O(degree) | O(degree) |
| Adjacency matrix | O(V²) | O(1) | O(V) |

Real graphs have few edges per node, so the list is the normal choice.

{{language-notes}}

### 1. Number of islands (LC 200)
For each land cell not seen yet: count one, and sink the whole island.

{{solution: islands}}

### 2. Rotting oranges (LC 994)
Start the BFS with **all** rotten oranges at once. Each ring is one minute. At the end check whether a fresh one remains.

{{solution: rotting}}

### 3. Clone graph (LC 133)
A map from the original to the copy is also the visited set. Put the copy into the map **before** visiting its neighbours, or a cycle never ends.

{{solution: clone}}

### 4. Word ladder (LC 127)
Words are nodes, and one changed letter is an edge. Fewest changes, so BFS. Neighbours are found by trying all 26 letters at each position.

{{solution: word-ladder}}

### Practise next
Max area of island (LC 695) · Flood fill (LC 733) · Number of provinces (LC 547) · Pacific Atlantic water flow (LC 417) · Surrounded regions (LC 130) · Shortest path in binary matrix (LC 1091) · 01 Matrix (LC 542)

## Interview questions
### BFS or DFS: how do you choose?
Fewest steps without weights: BFS. Everything reachable, components, cycle: either one, and DFS is shorter to write. Memory: BFS holds a whole ring, DFS a whole path. In a wide graph DFS needs less, in a deep one BFS.

### Why does BFS find the shortest path?
It handles all nodes at distance d before any at distance d + 1. So the first visit is on a shortest path. This holds only when all edges cost the same.

### Why mark as visited when adding to the queue?
Otherwise a node can enter the queue many times before it is taken out: wasted work, and memory can grow a lot.

### What is the complexity for a grid with R rows and C columns?
O(R × C), because each cell is visited once and has at most four edges.

### How can BFS be made faster when start and end are known?
Search from both sides and always extend the smaller ring. With b neighbours and distance d this is about b^(d/2) twice, not b^d.

### How would you test it?
Empty graph, one node, no edges, a cycle, an edge from a node to itself, two separate parts, start equals end, target not reachable. For grids: one row, one column, all water, all land.

## Traps
- DFS for a shortest path without weights: finds **a** path, not the shortest.
- Recursion on a grid of 1,000 × 1,000: a snake-shaped island gives up to a million nested calls.
- Changing the input grid without asking.
- Forgetting separate parts of the graph.

## Lead angle
A web crawler for broken links is BFS with a depth limit. A state model of an application is a graph too: screens are nodes, actions are edges, and a tool can generate a test path that covers each edge. This is called **model-based testing**.
