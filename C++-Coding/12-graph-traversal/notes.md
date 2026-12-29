### In C++
- Adjacency list: `vector<vector<int>>` when nodes are numbers.
- `queue<pair<int,int>>` for grids. Structured bindings, `auto [r, c] = q.front();`, copy the pair, so `pop()` afterwards is safe. With `auto& [r, c]` it is not.
- Pass the grid by value if you must change it and the caller should not see that.
