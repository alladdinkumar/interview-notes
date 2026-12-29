#include <algorithm>
#include <cassert>
#include <vector>
using namespace std;

// @@ binary-search
int lowerBound(const vector<int>& a, int target) {
    int left = 0, right = (int)a.size();
    while (left < right) {
        int mid = left + (right - left) / 2;                // cannot overflow
        if (a[mid] >= target) right = mid;                  // mid may be the answer
        else left = mid + 1;
    }
    return left;
}
int search(const vector<int>& a, int target) {
    int i = lowerBound(a, target);
    return i < (int)a.size() && a[i] == target ? i : -1;
}

// @@ first-last
vector<int> searchRange(const vector<int>& a, int target) {
    auto [first, last] = equal_range(a.begin(), a.end(), target);   // both bounds at once
    if (first == last) return {-1, -1};
    return {int(first - a.begin()), int(last - a.begin()) - 1};
}

// @@ rotated
int searchRotated(const vector<int>& a, int target) {
    int left = 0, right = (int)a.size() - 1;
    while (left <= right) {
        int mid = left + (right - left) / 2;
        if (a[mid] == target) return mid;
        if (a[left] <= a[mid]) {                            // the left half is sorted
            if (a[left] <= target && target < a[mid]) right = mid - 1;
            else left = mid + 1;
        } else {                                            // the right half is sorted
            if (a[mid] < target && target <= a[right]) left = mid + 1;
            else right = mid - 1;
        }
    }
    return -1;
}

// @@ min-speed
int minEatingSpeed(const vector<int>& piles, int hours) {
    auto enough = [&](int speed) {
        long long need = 0;
        for (int p : piles) need += (p + (long long)speed - 1) / speed;   // rounded up
        return need <= hours;
    };
    int left = 1, right = *max_element(piles.begin(), piles.end());
    while (left < right) {
        int mid = left + (right - left) / 2;
        if (enough(mid)) right = mid; else left = mid + 1;
    }
    return left;
}
// @@ end

int main() {
    vector<int> a{1, 2, 2, 2, 5, 9};
    assert(search(a, 5) == 4 && search(a, 1) == 0 && search(a, 9) == 5 && search(a, 3) == -1 && search({}, 1) == -1);
    assert(lowerBound(a, 2) == 1 && lowerBound(a, 10) == 6 && lowerBound(a, 0) == 0);
    assert((searchRange(a, 2) == vector<int>{1, 3}) && (searchRange(a, 4) == vector<int>{-1, -1}) && (searchRange({}, 0) == vector<int>{-1, -1}));
    vector<int> r{0, 1, 2, 4, 5, 6, 7};
    for (size_t cut = 0; cut < r.size(); ++cut) {
        for (int t = -1; t < 9; ++t) {
            auto it = find(r.begin(), r.end(), t);
            assert(searchRotated(r, t) == (it == r.end() ? -1 : int(it - r.begin())));
        }
        rotate(r.begin(), r.begin() + 1, r.end());
    }
    assert(minEatingSpeed({3, 6, 7, 11}, 8) == 4 && minEatingSpeed({30, 11, 23, 4, 20}, 6) == 23);
    assert(minEatingSpeed({805306368, 805306368, 805306368}, 1000000000) == 3);
}
