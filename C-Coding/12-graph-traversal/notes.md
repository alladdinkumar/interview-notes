### In C
- Turn a cell into one number, `r * cols + c`. Then queue, stack and visited are simple arrays of size R × C.
- Adjacency list without many allocations: `head[node]`, `next[edge]`, `to[edge]` as three arrays.
- Mark when adding. Then the queue never needs more places than there are nodes.
