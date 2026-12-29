#include <algorithm>
#include <chrono>
#include <cstdio>
#include <numeric>
#include <vector>

// @@ harness
template <class T> void keep(const T& value) {              // the result counts as "used"
#if defined(__GNUC__)
    asm volatile("" : : "r,m"(value) : "memory");
#else
    static volatile const void* sink; sink = &value;
#endif
}

template <class F> double median_ms(F f, int runs = 9) {
    using clock = std::chrono::steady_clock;                // never goes backwards
    f();                                                    // warm-up, not measured
    std::vector<double> t;
    for (int i = 0; i < runs; ++i) {
        auto start = clock::now();
        f();
        t.push_back(std::chrono::duration<double, std::milli>(clock::now() - start).count());
    }
    std::nth_element(t.begin(), t.begin() + runs / 2, t.end());
    return t[runs / 2];
}
// @@ end

int main() {
    // @@ order
    const int n = 4000;                                     // 64 MB of int
    std::vector<int> m(n * n, 1);
    auto by_rows = [&] {
        long long sum = 0;
        for (int r = 0; r < n; ++r) for (int c = 0; c < n; ++c) sum += m[r * n + c];
        keep(sum);
    };
    auto by_columns = [&] {
        long long sum = 0;
        for (int c = 0; c < n; ++c) for (int r = 0; r < n; ++r) sum += m[r * n + c];
        keep(sum);
    };
    double rows = median_ms(by_rows), columns = median_ms(by_columns);
    // @@ end
    std::printf("by rows %.1f ms, by columns %.1f ms, factor %.1f\n", rows, columns, columns / rows);
    return columns > rows ? 0 : 1;
}
