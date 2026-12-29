#include <algorithm>
#include <cassert>
#include <string>
#include <utility>
#include <vector>
using namespace std;

// @@ subsets
void subsetsFrom(const vector<int>& a, size_t start, vector<int>& path, vector<vector<int>>& out) {
    out.push_back(path);                                    // copies the path
    for (size_t i = start; i < a.size(); ++i) {
        path.push_back(a[i]);                               // choose
        subsetsFrom(a, i + 1, path, out);                   // explore
        path.pop_back();                                    // undo
    }
}

// @@ permutations
void permuteFrom(vector<int>& a, size_t first, vector<vector<int>>& out) {
    if (first == a.size()) { out.push_back(a); return; }
    for (size_t i = first; i < a.size(); ++i) {
        swap(a[first], a[i]);
        permuteFrom(a, first + 1, out);
        swap(a[first], a[i]);
    }
}

// @@ combination-sum
void combineFrom(const vector<int>& sorted, size_t start, int rest, vector<int>& path, vector<vector<int>>& out) {
    if (rest == 0) { out.push_back(path); return; }
    for (size_t i = start; i < sorted.size() && sorted[i] <= rest; ++i) {   // too large: stop
        path.push_back(sorted[i]);
        combineFrom(sorted, i, rest - sorted[i], path, out);                // i again
        path.pop_back();
    }
}

// @@ word-search
bool walk(vector<vector<char>>& b, const string& word, int r, int c, size_t i) {
    if (i == word.size()) return true;
    if (r < 0 || c < 0 || r >= (int)b.size() || c >= (int)b[0].size() || b[r][c] != word[i]) return false;
    char keep = exchange(b[r][c], '#');                     // on the path now
    bool found = walk(b, word, r + 1, c, i + 1) || walk(b, word, r - 1, c, i + 1)
              || walk(b, word, r, c + 1, i + 1) || walk(b, word, r, c - 1, i + 1);
    b[r][c] = keep;                                         // undo, also after success
    return found;
}
bool exist(vector<vector<char>>& b, const string& word) {
    for (int r = 0; r < (int)b.size(); ++r)
        for (int c = 0; c < (int)b[0].size(); ++c)
            if (walk(b, word, r, c, 0)) return true;
    return false;
}

// @@ queens
class Queens {
    int n;
    vector<bool> column, falling, rising;
    vector<int> cols;                                       // cols[r]: column of the queen in row r
public:
    vector<vector<int>> solutions;
    explicit Queens(int n) : n(n), column(n), falling(2 * n), rising(2 * n) { place(0); }
private:
    void place(int r) {
        if (r == n) { solutions.push_back(cols); return; }
        for (int c = 0; c < n; ++c) {
            if (column[c] || falling[r - c + n] || rising[r + c]) continue;
            column[c] = falling[r - c + n] = rising[r + c] = true;
            cols.push_back(c);
            place(r + 1);
            cols.pop_back();
            column[c] = falling[r - c + n] = rising[r + c] = false;
        }
    }
};
// @@ end

int main() {
    vector<vector<int>> out;
    vector<int> path, a{1, 2, 3};
    subsetsFrom(a, 0, path, out);
    assert((out == vector<vector<int>>{{}, {1}, {1, 2}, {1, 2, 3}, {1, 3}, {2}, {2, 3}, {3}}));
    out.clear();
    permuteFrom(a, 0, out);
    sort(out.begin(), out.end());
    assert(out.size() == 6 && unique(out.begin(), out.end()) == out.end() && (a == vector<int>{1, 2, 3}));
    out.clear();
    combineFrom({2, 3, 6, 7}, 0, 7, path, out);
    assert((out == vector<vector<int>>{{2, 2, 3}, {7}}) && path.empty());
    vector<vector<char>> b{{'A', 'B', 'C', 'E'}, {'S', 'F', 'C', 'S'}, {'A', 'D', 'E', 'E'}};
    assert(exist(b, "ABCCED") && exist(b, "SEE") && !exist(b, "ABCB") && b[0][0] == 'A');
    assert(Queens(1).solutions.size() == 1 && Queens(3).solutions.empty() && Queens(8).solutions.size() == 92);
}
