#include <algorithm>
#include <cassert>
#include <functional>
#include <queue>
#include <random>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

struct ListNode {
    int val;
    ListNode* next;
};

// @@ heap
class MinHeap {
    vector<int> a;
public:
    bool empty() const { return a.empty(); }
    void push(int x) {
        size_t i = a.size();
        a.push_back(x);
        for (; i && a[(i - 1) / 2] > x; i = (i - 1) / 2) a[i] = a[(i - 1) / 2];
        a[i] = x;
    }
    int pop() {
        int top = a.front(), x = a.back();                  // x needs a new place
        a.pop_back();
        if (a.empty()) return top;
        size_t i = 0;
        for (size_t child; (child = 2 * i + 1) < a.size(); i = child) {
            if (child + 1 < a.size() && a[child + 1] < a[child]) ++child;
            if (a[child] >= x) break;
            a[i] = a[child];                                // the smaller child moves up
        }
        a[i] = x;
        return top;
    }
};

// @@ kth-largest
int findKthLargest(const vector<int>& a, int k) {
    priority_queue<int, vector<int>, greater<>> best;       // min-heap with the k largest
    for (int x : a) {
        best.push(x);
        if ((int)best.size() > k) best.pop();               // the weakest goes
    }
    return best.top();
}

// @@ top-k-frequent
vector<int> topKFrequent(const vector<int>& a, int k) {
    unordered_map<int, int> count;
    for (int x : a) ++count[x];
    vector<pair<int, int>> byCount;
    for (auto [value, times] : count) byCount.push_back({times, value});
    nth_element(byCount.begin(), byCount.begin() + (k - 1), byCount.end(), greater<>());
    vector<int> out;
    for (int i = 0; i < k; ++i) out.push_back(byCount[i].second);
    return out;
}

// @@ merge-k
ListNode* mergeKLists(const vector<ListNode*>& lists) {
    auto later = [](const ListNode* a, const ListNode* b) { return a->val > b->val; };
    priority_queue<ListNode*, vector<ListNode*>, decltype(later)> heads(later);
    for (ListNode* l : lists)
        if (l) heads.push(l);
    ListNode dummy{0, nullptr}, *tail = &dummy;
    while (!heads.empty()) {
        tail = tail->next = heads.top();
        heads.pop();
        if (tail->next) heads.push(tail->next);
    }
    return dummy.next;
}

// @@ median-stream
class MedianFinder {
    priority_queue<int> low;                                // max-heap: the lower half
    priority_queue<int, vector<int>, greater<>> high;       // min-heap: the upper half
public:
    void addNum(int x) {
        low.push(x);
        high.push(low.top());
        low.pop();
        if (high.size() > low.size()) { low.push(high.top()); high.pop(); }
    }
    double findMedian() const {
        if (low.size() > high.size()) return low.top();
        return low.top() + (high.top() - (double)low.top()) / 2;
    }
};
// @@ end

int main() {
    mt19937 rng(1);
    for (int round = 0; round < 200; ++round) {
        vector<int> a(1 + rng() % 12), s;
        MinHeap heap;
        MedianFinder stream;
        for (int& x : a) {
            x = (int)(rng() % 19) - 9;
            heap.push(x);
            stream.addNum(x);
            s.insert(upper_bound(s.begin(), s.end(), x), x);
            assert(stream.findMedian() == (s[(s.size() - 1) / 2] + s[s.size() / 2]) / 2.0);
        }
        for (int x : s) assert(heap.pop() == x);
        assert(heap.empty());
        int k = 1 + rng() % a.size();
        assert(findKthLargest(a, k) == s[s.size() - k]);
    }
    auto top = topKFrequent({1, 1, 1, 2, 2, 3}, 2);
    sort(top.begin(), top.end());
    assert((top == vector<int>{1, 2}));
    ListNode a3{5, nullptr}, a2{4, &a3}, a1{1, &a2}, b2{3, nullptr}, b1{1, &b2};
    vector<int> out;
    for (ListNode* n = mergeKLists({&a1, nullptr, &b1}); n; n = n->next) out.push_back(n->val);
    assert((out == vector<int>{1, 1, 3, 4, 5}) && !mergeKLists({}));
}
