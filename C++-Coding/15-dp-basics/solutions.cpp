#include <algorithm>
#include <bitset>
#include <cassert>
#include <numeric>
#include <vector>
using namespace std;

// @@ robber
int rob(const vector<int>& houses) {
    int before = 0, best = 0;                               // best up to two back, best so far
    for (int money : houses) {
        int now = max(best, before + money);
        before = best;
        best = now;
    }
    return best;
}

// @@ coins
int coinChange(const vector<int>& coins, int amount) {
    vector<int> best(amount + 1, amount + 1);               // amount + 1 means: not possible
    best[0] = 0;
    for (int s = 1; s <= amount; ++s)
        for (int coin : coins)
            if (coin <= s) best[s] = min(best[s], best[s - coin] + 1);
    return best[amount] > amount ? -1 : best[amount];
}

// @@ partition
bool canPartition(const vector<int>& a) {                   // total up to 20,000
    int total = accumulate(a.begin(), a.end(), 0);
    if (total % 2) return false;
    bitset<10001> reachable(1);                             // bit s: sum s can be reached
    for (int x : a) reachable |= reachable << x;            // with and without x
    return reachable[total / 2];
}

// @@ max-subarray
int maxSubArray(const vector<int>& a) {
    int here = a[0], best = a[0];                           // not 0: all may be negative
    for (size_t i = 1; i < a.size(); ++i) {
        here = max(a[i], here + a[i]);                      // start new, or extend
        best = max(best, here);
    }
    return best;
}

// @@ unique-paths
int uniquePaths(int rows, int cols) {
    vector<int> row(cols, 1);                               // one way along the top edge
    for (int r = 1; r < rows; ++r)
        for (int c = 1; c < cols; ++c) row[c] += row[c - 1];    // from above + from the left
    return row.back();
}
// @@ end

int main() {
    assert(rob({2, 7, 9, 3, 1}) == 12 && rob({}) == 0 && rob({2, 1, 1, 2}) == 4);
    assert(coinChange({1, 2, 5}, 11) == 3 && coinChange({2}, 3) == -1 && coinChange({1}, 0) == 0 && coinChange({1, 3, 4}, 6) == 2);
    assert(canPartition({1, 5, 11, 5}) && !canPartition({1, 2, 3, 5}) && !canPartition({2, 2, 1, 1, 8}));
    assert(maxSubArray({-2, 1, -3, 4, -1, 2, 1, -5, 4}) == 6 && maxSubArray({-3, -1, -2}) == -1);
    assert(uniquePaths(3, 7) == 28 && uniquePaths(1, 1) == 1);
}
