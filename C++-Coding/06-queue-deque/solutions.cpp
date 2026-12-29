#include <cassert>
#include <deque>
#include <optional>
#include <queue>
#include <stack>
#include <vector>
using namespace std;

// @@ window-maximum
vector<int> maxSlidingWindow(const vector<int>& a, int k) {
    vector<int> out;
    deque<int> window;                                      // indexes, their values fall
    for (int i = 0; i < (int)a.size(); ++i) {
        while (!window.empty() && a[window.back()] <= a[i]) window.pop_back();
        window.push_back(i);
        if (window.front() <= i - k) window.pop_front();    // left the window
        if (i >= k - 1) out.push_back(a[window.front()]);
    }
    return out;
}

// @@ circular-queue
class CircularQueue {
    vector<int> items;
    size_t head = 0, size = 0;
public:
    explicit CircularQueue(size_t capacity) : items(capacity) {}
    bool push(int x) {
        if (size == items.size()) return false;             // full: the caller must wait
        items[(head + size++) % items.size()] = x;
        return true;
    }
    optional<int> pop() {
        if (size == 0) return nullopt;
        int x = items[head];
        head = (head + 1) % items.size();
        --size;
        return x;
    }
};

// @@ queue-from-stacks
class QueueFromStacks {
    stack<int> in, out;
public:
    void push(int x) { in.push(x); }
    int pop() {
        if (out.empty())                                    // only when empty
            while (!in.empty()) { out.push(in.top()); in.pop(); }
        int x = out.top();
        out.pop();
        return x;
    }
};

// @@ recent-calls
class RecentCounter {
    queue<int> times;
public:
    int ping(int t) {
        times.push(t);
        while (times.front() < t - 3000) times.pop();
        return (int)times.size();
    }
};
// @@ end

int main() {
    assert((maxSlidingWindow({1, 3, -1, -3, 5, 3, 6, 7}, 3) == vector<int>{3, 3, 5, 5, 6, 7}));
    CircularQueue q(2);
    assert(q.push(1) && q.push(2) && !q.push(3) && *q.pop() == 1 && q.push(3) && *q.pop() == 2 && *q.pop() == 3 && !q.pop());
    QueueFromStacks s;
    s.push(1); s.push(2);
    assert(s.pop() == 1);
    s.push(3);
    assert(s.pop() == 2 && s.pop() == 3);
    RecentCounter r;
    assert(r.ping(1) == 1 && r.ping(100) == 2 && r.ping(3001) == 3 && r.ping(3002) == 3);
}
