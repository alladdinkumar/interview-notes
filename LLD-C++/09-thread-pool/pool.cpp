#include <atomic>
#include <barrier>
#include <cassert>
#include <condition_variable>
#include <cstdio>
#include <functional>
#include <future>
#include <memory>
#include <mutex>
#include <queue>
#include <stdexcept>
#include <thread>
#include <vector>

// @@ pool
class ThreadPool {
public:
    explicit ThreadPool(size_t n) {
        for (size_t i = 0; i < n; ++i) threads_.emplace_back([this] { work(); });
    }
    ~ThreadPool() { shutdown(); }

    template <class F> auto submit(F f) -> std::future<decltype(f())> {
        using R = decltype(f());
        auto task = std::make_shared<std::packaged_task<R()>>(std::move(f));    // carries result or exception
        auto result = task->get_future();
        {
            std::lock_guard g(m_);
            if (stop_) throw std::runtime_error("pool is closed");
            queue_.push([task] { (*task)(); });
        }
        wake_.notify_one();
        return result;
    }
    void shutdown() {                                       // finishes what has been accepted
        { std::lock_guard g(m_); stop_ = true; }
        wake_.notify_all();
        for (auto& t : threads_) if (t.joinable()) t.join();
    }
private:
    void work() {
        while (true) {
            std::function<void()> task;
            {
                std::unique_lock g(m_);
                wake_.wait(g, [this] { return stop_ || !queue_.empty(); });     // against false alarms
                if (queue_.empty()) return;                 // closed and nothing left
                task = std::move(queue_.front());
                queue_.pop();
            }
            task();                                         // WITHOUT the lock
        }
    }
    std::mutex m_;
    std::condition_variable wake_;
    std::queue<std::function<void()>> queue_;
    std::vector<std::thread> threads_;
    bool stop_ = false;
};
// @@ end

int main() {
    // @@ use
    ThreadPool pool(4);
    auto answer = pool.submit([] { return 6 * 7; });
    auto broken = pool.submit([]() -> int { throw std::runtime_error("no network"); });
    assert(answer.get() == 42);
    try { broken.get(); assert(false); }
    catch (const std::runtime_error& e) { assert(std::string(e.what()) == "no network"); }
    // @@ end

    std::barrier meet(4);                                   // only possible if four really run at once
    std::vector<std::future<void>> four;
    for (int i = 0; i < 4; ++i) four.push_back(pool.submit([&] { meet.arrive_and_wait(); }));
    for (auto& f : four) f.get();

    std::atomic<int> done{0};
    for (int i = 0; i < 10000; ++i) pool.submit([&] { ++done; });
    pool.shutdown();
    assert(done == 10000);                                  // accepted means executed
    try { pool.submit([] {}); assert(false); } catch (const std::runtime_error&) {}

    for (int i = 0; i < 100; ++i) { ThreadPool p(2); p.submit([&] { ++done; }); }       // closed at once
    assert(done == 10100);
    std::puts("ok");
}
