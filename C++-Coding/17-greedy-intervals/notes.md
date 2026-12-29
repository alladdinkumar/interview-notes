### In C++
- `sort` on `vector<vector<int>>` compares element by element, so by start first.
- A comparison must be **strict** (`<`, never `<=`). Otherwise `sort` has undefined behaviour and may crash.
- `ranges::sort(v, {}, [](auto& i) { return i[1]; })` sorts by the end (C++20).
