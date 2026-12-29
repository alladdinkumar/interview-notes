#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <thread>

// @@ layout
struct Close { std::atomic<long> a{0}, b{0}; };                     // both in one line of 64 bytes
struct Apart { alignas(64) std::atomic<long> a{0}; alignas(64) std::atomic<long> b{0}; };

template <class Counters> double milliseconds(long n) {
    Counters c;
    auto count = [n](std::atomic<long>& x) { for (long i = 0; i < n; ++i) x.fetch_add(1, std::memory_order_relaxed); };
    auto start = std::chrono::steady_clock::now();
    std::thread one(count, std::ref(c.a)), two(count, std::ref(c.b));
    one.join(); two.join();
    std::chrono::duration<double, std::milli> time = std::chrono::steady_clock::now() - start;
    assert(c.a == n && c.b == n);
    return time.count();
}
// @@ end

int main() {
    static_assert(sizeof(Close) <= 64 && sizeof(Apart) == 128);
    double close = milliseconds<Close>(10'000'000), apart = milliseconds<Apart>(10'000'000);
    std::printf("same line %.0f ms, own lines %.0f ms, factor %.1f\n", close, apart, close / apart);
}
