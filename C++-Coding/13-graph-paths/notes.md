### In C++
- Min-heap of pairs: `priority_queue<pair<int,int>, vector<pair<int,int>>, greater<>>`, distance first.
- Choose "infinity" so that adding a weight cannot overflow, for example `1e9` with `int`, and check before adding to `INT_MAX`.
- `iota(parent.begin(), parent.end(), 0)` starts union-find.
