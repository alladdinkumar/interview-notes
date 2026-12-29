### In C
- For small graphs use Dijkstra with a matrix and a linear search for the next node: O(V²), no heap, 20 lines. For dense graphs it is even the better choice.
- Union-find is the easiest strong structure in C: one array.
- Topological order needs only an array of counters and an array that is result and queue together.
