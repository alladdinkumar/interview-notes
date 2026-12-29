#include <algorithm>
#include <array>
#include <cassert>
#include <numeric>
#include <string>
#include <vector>
using namespace std;

// @@ max-average
double findMaxAverage(const vector<int>& a, int k) {
    long long total = accumulate(a.begin(), a.begin() + k, 0LL), best = total;
    for (int i = k; i < (int)a.size(); ++i) {
        total += a[i] - a[i - k];                           // one in, one out
        best = max(best, total);
    }
    return (double)best / k;
}

// @@ longest-unique
int lengthOfLongestSubstring(const string& s) {
    array<int, 256> last;
    last.fill(-1);
    int left = 0, best = 0;
    for (int right = 0; right < (int)s.size(); ++right) {
        unsigned char c = s[right];
        left = max(left, last[c] + 1);                      // only forward, never back
        last[c] = right;
        best = max(best, right - left + 1);
    }
    return best;
}

// @@ replace-letters
int characterReplacement(const string& s, int k) {
    array<int, 256> count{};
    int left = 0, highest = 0, n = (int)s.size();
    for (int right = 0; right < n; ++right) {
        highest = max(highest, ++count[(unsigned char)s[right]]);
        if (right - left + 1 - highest > k) --count[(unsigned char)s[left++]];
    }
    return n - left;                                        // the window never shrinks
}

// @@ min-window
string minWindow(const string& s, const string& t) {
    array<int, 256> need{};
    for (unsigned char c : t) ++need[c];
    int missing = (int)t.size(), left = 0, start = 0, n = (int)s.size(), length = n + 1;
    for (int right = 0; right < n; ++right) {
        if (need[(unsigned char)s[right]]-- > 0) --missing;
        while (missing == 0) {
            if (right - left + 1 < length) length = right - left + 1, start = left;
            if (++need[(unsigned char)s[left++]] > 0) ++missing;
        }
    }
    return length > n ? "" : s.substr(start, length);
}
// @@ end

int main() {
    assert(findMaxAverage({1, 12, -5, -6, 50, 3}, 4) == 12.75);
    assert(lengthOfLongestSubstring("abcabcbb") == 3 && lengthOfLongestSubstring("abba") == 2 && lengthOfLongestSubstring("") == 0);
    assert(characterReplacement("AABABBA", 1) == 4 && characterReplacement("ABAB", 2) == 4);
    assert(minWindow("ADOBECODEBANC", "ABC") == "BANC" && minWindow("a", "aa").empty() && minWindow("aa", "aa") == "aa");
}
