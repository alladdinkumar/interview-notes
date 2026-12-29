#include <atomic>
#include <cassert>
#include <condition_variable>
#include <cstdio>
#include <mutex>
#include <optional>
#include <queue>
#include <thread>
#include <vector>

// @@ queue
template <class T> class BoundedQueue {
    std::queue<T> items;
    const size_t limit;
    bool closed = false;
    std::mutex m;
    std::condition_variable not_full, not_empty;

public:
    explicit BoundedQueue(size_t limit) : limit(limit) {}

    bool push(T x) {
        std::unique_lock lock(m);
        not_full.wait(lock, [&] { return items.size() < limit || closed; });   // the loop is inside wait
        if (closed) return false;
        items.push(std::move(x));
        not_empty.notify_one();
        return true;
    }
    std::optional<T> pop() {                    // nothing = closed and empty
        std::unique_lock lock(m);
        not_empty.wait(lock, [&] { return !items.empty() || closed; });
        if (items.empty()) return std::nullopt;
        T x = std::move(items.front());
        items.pop();
        not_full.notify_one();
        return x;
    }
    void close() {
        { std::lock_guard lock(m); closed = true; }
        not_full.notify_all();                  // wake everyone, otherwise some sleep for ever
        not_empty.notify_all();
    }
};
// @@ end

// @@ cas
std::atomic<int> stock{100};

bool sell_one() {
    int seen = stock.load();
    while (seen > 0)
        if (stock.compare_exchange_weak(seen, seen - 1)) return true;   // failed: `seen` now has the new value
    return false;
}
// @@ end

int main() {
    BoundedQueue<int> q(10);
    std::atomic<long long> sum{0};
    std::vector<std::thread> producers, consumers;
    for (int c = 0; c < 4; ++c) consumers.emplace_back([&] { while (auto x = q.pop()) sum += *x; });
    for (int p = 0; p < 3; ++p) producers.emplace_back([&] { for (int i = 1; i <= 10000; ++i) q.push(i); });
    for (auto& t : producers) t.join();
    q.close();
    for (auto& t : consumers) t.join();
    assert(sum == 3LL * 10000 * 10001 / 2);     // nothing lost, nothing twice
    assert(!q.push(1) && !q.pop());

    std::atomic<int> sold{0};
    std::vector<std::thread> buyers;
    for (int b = 0; b < 8; ++b) buyers.emplace_back([&] { for (int i = 0; i < 50; ++i) sold += sell_one(); });
    for (auto& t : buyers) t.join();
    assert(sold == 100 && stock == 0);          // 400 wishes, 100 pieces: never oversold
    std::puts("ok");
}
