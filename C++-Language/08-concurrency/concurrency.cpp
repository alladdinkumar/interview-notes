#include <atomic>
#include <cassert>
#include <chrono>
#include <condition_variable>
#include <cstdio>
#include <future>
#include <map>
#include <mutex>
#include <shared_mutex>
#include <string>
#include <thread>
#include <vector>

// @@ turns
std::string in_turns(int threads, int until) {              // thread 0 prints 1, thread 1 prints 2, ...
    std::mutex m;
    std::condition_variable cv;
    int next = 1;
    std::string out;
    auto work = [&](int me) {
        while (true) {
            std::unique_lock lock(m);
            cv.wait(lock, [&] { return next > until || (next - 1) % threads == me; });      // my turn?
            if (next > until) return;
            out += std::to_string(next++) + " ";
            lock.unlock();
            cv.notify_all();                                // all: only one of them is the right one
        }
    };
    {
        std::vector<std::jthread> all;
        for (int i = 0; i < threads; ++i) all.emplace_back(work, i);
    }                                                       // jthread joins here
    return out;
}
// @@ end

// @@ transfer
struct Account { std::mutex m; long balance; explicit Account(long b) : balance(b) {} };

void transfer(Account& from, Account& to, long amount) {
    if (&from == &to) return;                               // locking the same mutex twice is not allowed
    std::scoped_lock both(from.m, to.m);                    // takes both without a deadlock, in any order
    from.balance -= amount;
    to.balance += amount;
}
// @@ end

// @@ shared
class Settings {                                            // read often, changed rarely
public:
    std::string get(const std::string& key) const {
        std::shared_lock lock(m_);                          // several readers at once
        auto it = values_.find(key);
        return it == values_.end() ? "" : it->second;       // a copy, not a reference
    }
    void set(const std::string& key, std::string v) { std::unique_lock lock(m_); values_[key] = std::move(v); }
private:
    mutable std::shared_mutex m_;
    std::map<std::string, std::string> values_;
};
// @@ end

int main() {
    assert(in_turns(2, 10) == "1 2 3 4 5 6 7 8 9 10 " && in_turns(3, 7) == "1 2 3 4 5 6 7 ");

    Account a(1000), b(1000);
    {
        std::jthread one([&] { for (int i = 0; i < 20000; ++i) transfer(a, b, 1); });
        std::jthread two([&] { for (int i = 0; i < 20000; ++i) transfer(b, a, 2); });       // other order
    }
    assert(a.balance == 21000 && b.balance == -19000);

    Settings s;
    {
        std::jthread writer([&] { for (int i = 0; i < 1000; ++i) s.set("url", std::to_string(i)); });
        std::jthread reader([&] { for (int i = 0; i < 1000; ++i) s.get("url"); });
    }
    assert(s.get("url") == "999" && s.get("none").empty());

    // @@ stop
    std::atomic<long> beats{0};
    {
        std::jthread heartbeat([&](std::stop_token stop) {
            while (!stop.stop_requested()) {
                ++beats;
                std::this_thread::sleep_for(std::chrono::milliseconds(1));
            }
        });
        while (beats < 3) std::this_thread::yield();
    }                                                       // destructor: request_stop() and join()
    long after = beats;
    std::this_thread::sleep_for(std::chrono::milliseconds(5));
    assert(beats == after);                                 // it has really ended
    // @@ end

    std::promise<int> p;
    auto f = p.get_future();
    std::jthread t([&] { p.set_value(42); });
    assert(f.get() == 42);
    std::puts("ok");
}
