#include <algorithm>
#include <cassert>
#include <vector>
using namespace std;

// @@ two-sum-sorted
vector<int> twoSumSorted(const vector<int>& a, int target) {
    int left = 0, right = (int)a.size() - 1;
    while (left < right) {
        int total = a[left] + a[right];
        if (total == target) return {left + 1, right + 1};  // counts from 1
        if (total < target) ++left; else --right;
    }
    return {};
}

// @@ three-sum
vector<vector<int>> threeSum(vector<int> a) {
    sort(a.begin(), a.end());
    vector<vector<int>> out;
    int n = (int)a.size();
    for (int i = 0; i < n && a[i] <= 0; ++i) {
        if (i && a[i] == a[i - 1]) continue;                // already done
        int left = i + 1, right = n - 1;
        while (left < right) {
            int total = a[i] + a[left] + a[right];
            if (total < 0) ++left;
            else if (total > 0) --right;
            else {
                out.push_back({a[i], a[left++], a[right]});
                while (left < right && a[left] == a[left - 1]) ++left;
            }
        }
    }
    return out;
}

// @@ most-water
int maxArea(const vector<int>& h) {
    int left = 0, right = (int)h.size() - 1, best = 0;
    while (left < right) {
        best = max(best, (right - left) * min(h[left], h[right]));
        if (h[left] < h[right]) ++left; else --right;       // move the shorter wall
    }
    return best;
}

// @@ remove-duplicates
int removeDuplicates(vector<int>& a) {
    int write = 0;
    for (int x : a)
        if (write == 0 || x != a[write - 1]) a[write++] = x;
    return write;
}

// @@ trap-water
int trap(const vector<int>& h) {
    int left = 0, right = (int)h.size() - 1, maxLeft = 0, maxRight = 0, water = 0;
    while (left < right) {
        if (h[left] < h[right]) {                           // the right side is high enough
            maxLeft = max(maxLeft, h[left]);
            water += maxLeft - h[left++];
        } else {
            maxRight = max(maxRight, h[right]);
            water += maxRight - h[right--];
        }
    }
    return water;
}
// @@ end

int main() {
    assert((twoSumSorted({2, 7, 11, 15}, 9) == vector<int>{1, 2}) && twoSumSorted({}, 9).empty());
    assert((threeSum({-1, 0, 1, 2, -1, -4}) == vector<vector<int>>{{-1, -1, 2}, {-1, 0, 1}}) && threeSum({0, 0, 0, 0}).size() == 1);
    assert(maxArea({1, 8, 6, 2, 5, 4, 8, 3, 7}) == 49);
    vector<int> a{0, 0, 1, 1, 1, 2, 2, 3};
    a.resize(removeDuplicates(a));
    assert((a == vector<int>{0, 1, 2, 3}));
    assert(trap({0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1}) == 6 && trap({}) == 0 && trap({4, 2, 0, 3, 2, 5}) == 9);
}
