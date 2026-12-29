#include <algorithm>
#include <cassert>
#include <climits>
#include <vector>
using namespace std;

// @@ merge-intervals
vector<vector<int>> merge(vector<vector<int>> a) {
    sort(a.begin(), a.end());                               // by start
    vector<vector<int>> out;
    for (const auto& i : a) {
        if (!out.empty() && i[0] <= out.back()[1]) out.back()[1] = max(out.back()[1], i[1]);
        else out.push_back(i);
    }
    return out;
}

// @@ keep-most
int eraseOverlapIntervals(vector<vector<int>> a) {
    sort(a.begin(), a.end(), [](const auto& x, const auto& y) { return x[1] < y[1]; });   // earliest end
    int kept = 0, lastEnd = INT_MIN;
    for (const auto& i : a)
        if (i[0] >= lastEnd) ++kept, lastEnd = i[1];
    return (int)a.size() - kept;
}

// @@ rooms
int minMeetingRooms(const vector<vector<int>>& meetings) {
    vector<int> starts, ends;
    for (const auto& m : meetings) starts.push_back(m[0]), ends.push_back(m[1]);
    sort(starts.begin(), starts.end());
    sort(ends.begin(), ends.end());
    int rooms = 0, freed = 0;
    for (int s : starts) {
        if (s < ends[freed]) ++rooms;                       // nobody has left yet
        else ++freed;                                       // take over the free room
    }
    return rooms;
}

// @@ jumps
int jump(const vector<int>& a) {
    int jumps = 0, end = 0, farthest = 0;
    for (int i = 0; i + 1 < (int)a.size(); ++i) {
        farthest = max(farthest, i + a[i]);
        if (i == end) ++jumps, end = farthest;              // the current jump ends here
    }
    return jumps;
}
// @@ end

int main() {
    assert((merge({{8, 10}, {1, 3}, {2, 6}, {15, 18}}) == vector<vector<int>>{{1, 6}, {8, 10}, {15, 18}}));
    assert((merge({{1, 9}, {2, 3}}) == vector<vector<int>>{{1, 9}}) && merge({}).empty());
    assert(eraseOverlapIntervals({{1, 2}, {2, 3}, {3, 4}, {1, 3}}) == 1 && eraseOverlapIntervals({{1, 2}, {1, 2}, {1, 2}}) == 2 && eraseOverlapIntervals({{1, 100}, {2, 3}, {4, 5}}) == 1);
    assert(minMeetingRooms({{0, 30}, {5, 10}, {15, 20}}) == 2 && minMeetingRooms({{1, 2}, {2, 3}}) == 1 && minMeetingRooms({}) == 0);
    assert(jump({2, 3, 1, 1, 4}) == 2 && jump({0}) == 0 && jump({1, 1, 1}) == 2);
}
