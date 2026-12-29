#include <algorithm>
#include <cassert>
#include <numeric>
#include <string>
#include <utility>
#include <vector>
using namespace std;

// @@ lcs
int longestCommonSubsequence(const string& a, const string& b) {
    vector<int> row(b.size() + 1, 0);
    for (char x : a) {
        int diagonal = 0;                                   // the cell above and to the left
        for (size_t j = 1; j <= b.size(); ++j) {
            int above = row[j];
            row[j] = x == b[j - 1] ? diagonal + 1 : max(above, row[j - 1]);
            diagonal = above;
        }
    }
    return row.back();
}

// @@ edit-distance
int minDistance(const string& a, const string& b) {
    vector<int> row(b.size() + 1);
    iota(row.begin(), row.end(), 0);                        // from the empty text: only inserts
    for (size_t i = 1; i <= a.size(); ++i) {
        int diagonal = exchange(row[0], (int)i);            // to the empty text: only deletes
        for (size_t j = 1; j <= b.size(); ++j) {
            int above = row[j];
            row[j] = a[i - 1] == b[j - 1] ? diagonal : 1 + min({diagonal, above, row[j - 1]});
            diagonal = above;
        }
    }
    return row.back();
}

// @@ lis
int lengthOfLIS(const vector<int>& a) {
    vector<int> tails;                                      // tails[k]: smallest end of length k + 1
    for (int x : a) {
        auto it = lower_bound(tails.begin(), tails.end(), x);
        if (it == tails.end()) tails.push_back(x);
        else *it = x;
    }
    return (int)tails.size();
}

// @@ palindrome
string longestPalindrome(const string& s) {
    int n = (int)s.size(), start = 0, best = 0;
    for (int center = 0; center < n; ++center) {
        for (int right : {center, center + 1}) {            // odd, even
            int left = center;
            while (left >= 0 && right < n && s[left] == s[right]) --left, ++right;
            if (right - left - 1 > best) best = right - left - 1, start = left + 1;
        }
    }
    return s.substr(start, best);
}
// @@ end

int main() {
    assert(longestCommonSubsequence("abcde", "ace") == 3 && longestCommonSubsequence("abc", "def") == 0 && longestCommonSubsequence("", "a") == 0);
    assert(minDistance("horse", "ros") == 3 && minDistance("intention", "execution") == 5 && minDistance("", "abc") == 3 && minDistance("abc", "") == 3);
    assert(lengthOfLIS({10, 9, 2, 5, 3, 7, 101, 18}) == 4 && lengthOfLIS({7, 7, 7}) == 1 && lengthOfLIS({}) == 0);
    assert(longestPalindrome("babad") == "bab" && longestPalindrome("cbbd") == "bb" && longestPalindrome("").empty());
}
