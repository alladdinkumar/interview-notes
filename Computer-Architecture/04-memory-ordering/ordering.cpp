#include <atomic>
#include <cassert>
#include <cstdio>
#include <string>
#include <thread>

// @@ publish
std::string message;                                // normal data
std::atomic<bool> ready{false};

void writer() {
    message = "price is 40";                        // 1. prepare
    ready.store(true, std::memory_order_release);   // 2. publish: 1 is visible before 2
}
std::string reader() {
    while (!ready.load(std::memory_order_acquire))  // if I see 2, I also see 1
        std::this_thread::yield();
    return message;
}
// With a plain bool this is a data race: it may work on x86 and fail on ARM.
// @@ end

int main() {
    for (int i = 0; i < 300; ++i) {
        message.clear();
        ready = false;
        std::string got;
        std::thread r([&] { got = reader(); }), w(writer);
        r.join(); w.join();
        assert(got == "price is 40");
    }
    std::puts("ok");
}
