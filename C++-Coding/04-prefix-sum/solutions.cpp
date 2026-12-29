#include <algorithm>
#include <array>
#include <cassert>
#include <unordered_map>
#include <vector>
using namespace std;

// @@ subarray-sum
int subarraySum(const vector<int>& a, int k) {
    unordered_map<long long, int> seen{{0, 1}};             // the empty prefix
    long long total = 0;
    int count = 0;
    for (int x : a) {
        total += x;
        if (auto it = seen.find(total - k); it != seen.end()) count += it->second;
        ++seen[total];
    }
    return count;
}

// @@ product-except-self
vector<int> productExceptSelf(const vector<int>& a) {
    int n = (int)a.size();
    vector<int> out(n, 1);
    for (int i = 1; i < n; ++i) out[i] = out[i - 1] * a[i - 1];   // everything on the left
    for (int i = n - 1, right = 1; i >= 0; --i) {
        out[i] *= right;                                          // times the right side
        right *= a[i];
    }
    return out;
}

// @@ balanced-array
int findMaxLength(const vector<int>& bits) {
    unordered_map<int, int> first{{0, -1}};
    int total = 0, best = 0;
    for (int i = 0; i < (int)bits.size(); ++i) {
        total += bits[i] ? 1 : -1;
        auto [it, isNew] = first.try_emplace(total, i);     // keeps the first index
        if (!isNew) best = max(best, i - it->second);
    }
    return best;
}

// @@ car-pooling
bool carPooling(const vector<vector<int>>& trips, int capacity) {
    array<int, 1001> change{};                              // places 0 to 1000
    for (const auto& t : trips) {
        change[t[1]] += t[0];
        change[t[2]] -= t[0];
    }
    int onBoard = 0;
    for (int c : change)
        if ((onBoard += c) > capacity) return false;
    return true;
}
// @@ end

int main() {
    assert(subarraySum({1, 1, 1}, 2) == 2 && subarraySum({1, -1, 0}, 0) == 3 && subarraySum({}, 0) == 0);
    assert((productExceptSelf({1, 2, 3, 4}) == vector<int>{24, 12, 8, 6}) && (productExceptSelf({0, 4, 0}) == vector<int>{0, 0, 0}));
    assert(findMaxLength({0, 1, 0}) == 2 && findMaxLength({1, 1}) == 0 && findMaxLength({0, 0, 1, 0, 0, 1, 1, 0}) == 6);
    assert(!carPooling({{2, 1, 5}, {3, 3, 7}}, 4) && carPooling({{2, 1, 5}, {3, 5, 7}}, 3));
}
