#include <algorithm>
#include <cassert>
#include <numeric>
#include <random>
#include <utility>
#include <vector>
using namespace std;

mt19937 rng(1);

// @@ merge-sort
void mergeSort(vector<int>& a, vector<int>& buffer, int low, int high) {     // sorts [low, high)
    if (high - low < 2) return;
    int middle = low + (high - low) / 2;
    mergeSort(a, buffer, low, middle);
    mergeSort(a, buffer, middle, high);
    int i = low, j = middle, out = low;
    while (i < middle && j < high) buffer[out++] = a[j] < a[i] ? a[j++] : a[i++];   // equal: left first
    while (i < middle) buffer[out++] = a[i++];
    while (j < high) buffer[out++] = a[j++];
    copy(buffer.begin() + low, buffer.begin() + high, a.begin() + low);
}

// @@ quick-sort
pair<int, int> split(vector<int>& a, int low, int high) {   // the place of the values equal to the pivot
    int pivot = a[uniform_int_distribution(low, high)(rng)];
    int left = low, i = low, right = high;
    while (i <= right) {
        if (a[i] < pivot) swap(a[i++], a[left++]);
        else if (a[i] > pivot) swap(a[i], a[right--]);
        else ++i;
    }
    return {left, right};
}
void quickSort(vector<int>& a, int low, int high) {
    while (low < high) {
        auto [left, right] = split(a, low, high);
        if (left - low < high - right) { quickSort(a, low, left - 1); low = right + 1; }    // small side
        else { quickSort(a, right + 1, high); high = left - 1; }
    }
}

// @@ quick-select
int kthSmallest(vector<int> a, int k) {                     // k counts from 1
    int low = 0, high = (int)a.size() - 1, want = k - 1;
    while (true) {
        auto [left, right] = split(a, low, high);
        if (want < left) high = left - 1;                   // follow one side only
        else if (want > right) low = right + 1;
        else return a[want];
    }
}

// @@ sort-colors
void sortColors(vector<int>& a) {
    int zeros = 0, i = 0, twos = (int)a.size() - 1;
    while (i <= twos) {
        if (a[i] == 0) swap(a[i++], a[zeros++]);
        else if (a[i] == 2) swap(a[i], a[twos--]);          // i stays: not checked yet
        else ++i;
    }
}
// @@ end

int main() {
    for (int round = 0; round < 300; ++round) {
        vector<int> a(rng() % 20);
        for (int& x : a) x = (int)(rng() % 19) - 9;
        if (round == 0) { a.resize(100000); iota(a.begin(), a.end(), 0); }      // already sorted
        if (round == 1) a.assign(100000, 7);                                    // all equal
        vector<int> want = a, b = a, c = a, buffer(a.size());
        sort(want.begin(), want.end());
        mergeSort(b, buffer, 0, (int)b.size());
        quickSort(c, 0, (int)c.size() - 1);
        assert(b == want && c == want);
        if (!a.empty()) {
            int k = 1 + rng() % a.size();
            assert(kthSmallest(a, k) == want[k - 1]);
        }
        for (int& x : a) x = (x % 3 + 3) % 3;
        want = a;
        sort(want.begin(), want.end());
        sortColors(a);
        assert(a == want);
    }
}
