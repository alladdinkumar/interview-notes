#include <algorithm>
#include <array>
#include <cassert>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;

// @@ two-sum
vector<int> twoSum(const vector<int>& a, int target) {
    unordered_map<int, int> seen;                          // value -> index
    for (int i = 0; i < (int)a.size(); ++i) {
        if (auto it = seen.find(target - a[i]); it != seen.end()) return {it->second, i};
        seen[a[i]] = i;                                    // after the check
    }
    return {};
}

// @@ group-anagrams
vector<vector<string>> groupAnagrams(const vector<string>& words) {
    unordered_map<string, vector<string>> groups;
    for (const string& w : words) {
        string key = w;
        sort(key.begin(), key.end());                      // same letters, same key
        groups[key].push_back(w);
    }
    vector<vector<string>> out;
    for (auto& [key, group] : groups) out.push_back(move(group));
    return out;
}

// @@ longest-consecutive
int longestConsecutive(const vector<int>& a) {
    unordered_set<int> s(a.begin(), a.end());
    int best = 0;
    for (int x : s) {
        if (s.contains(x - 1)) continue;                   // not the start of a run
        int end = x;
        while (s.contains(end + 1)) ++end;
        best = max(best, end - x + 1);
    }
    return best;
}

// @@ first-unique
int firstUniqChar(const string& s) {
    array<int, 256> count{};                               // an array is the fastest map here
    for (unsigned char c : s) ++count[c];
    for (int i = 0; i < (int)s.size(); ++i)
        if (count[(unsigned char)s[i]] == 1) return i;
    return -1;
}
// @@ end

int main() {
    assert((twoSum({2, 7, 11, 15}, 9) == vector<int>{0, 1}) && (twoSum({3, 3}, 6) == vector<int>{0, 1}) && twoSum({3}, 6).empty());
    auto g = groupAnagrams({"eat", "tea", "tan", "ate", "nat", "bat"});
    sort(g.begin(), g.end());
    assert((g == vector<vector<string>>{{"bat"}, {"eat", "tea", "ate"}, {"tan", "nat"}}));
    assert(longestConsecutive({100, 4, 200, 1, 3, 2, 2}) == 4 && longestConsecutive({}) == 0);
    assert(firstUniqChar("leetcode") == 0 && firstUniqChar("aabb") == -1);
}
