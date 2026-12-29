#include <algorithm>
#include <cassert>
#include <functional>
#include <istream>
#include <map>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using namespace std;

// @@ percentile
int percentile(vector<int> values, int p) {                 // nearest rank, p from 1 to 100
    if (values.empty()) throw invalid_argument("no values");
    size_t rank = (p * values.size() + 99) / 100;           // rounded up
    auto at = values.begin() + (rank - 1);
    nth_element(values.begin(), at, values.end());          // O(n), no complete sorting
    return *at;
}

// @@ log-summary
struct Summary { int count = 0, errors = 0; vector<int> times; };

// 2026-12-29T10:00:01 GET /orders?page=2 200 35ms
pair<map<string, Summary>, int> summarise(istream& log) {
    map<string, Summary> result;
    int bad = 0;
    for (string line; getline(log, line);) {                // line by line, any size
        istringstream in(line);
        string time, method, path, unit, rest;
        int status, ms;
        if (!(in >> time >> method >> path >> status >> ms >> unit) || unit != "ms" || in >> rest) {
            ++bad;                                          // counted, never hidden
            continue;
        }
        Summary& s = result[method + " " + path.substr(0, path.find('?'))];
        ++s.count;
        s.errors += status >= 500;
        s.times.push_back(ms);
    }
    return {move(result), bad};
}

// @@ retry
struct Temporary : runtime_error { using runtime_error::runtime_error; };   // only this is retried

template <class Call>
auto retry(Call call, int attempts, double base, double limit, const function<void(double)>& sleep) {
    static mt19937 rng{random_device{}()};                  // one thread; otherwise thread_local
    for (int n = 0;; ++n) {
        try {
            return call();
        } catch (const Temporary&) {
            if (n + 1 >= attempts) throw;                   // the last error, unchanged
        }
        sleep(uniform_real_distribution<>(0, min(limit, base * (1 << n)))(rng));    // full jitter
    }
}

// @@ rate-limit
class TokenBucket {
    double rate, burst, tokens, last;
public:
    TokenBucket(double perSecond, double burst, double now) : rate(perSecond), burst(burst), tokens(burst), last(now) {}
    bool allow(double now) {                                // seconds from a steady clock
        tokens = min(burst, tokens + (now - last) * rate);
        last = now;
        if (tokens < 1) return false;
        --tokens;
        return true;
    }
};

// @@ compare-records
struct Difference { vector<int> missing, extra, changed; };

Difference compare(const map<int, string>& expected, const map<int, string>& actual) {
    Difference d;
    for (const auto& [key, value] : expected) {
        auto it = actual.find(key);
        if (it == actual.end()) d.missing.push_back(key);
        else if (it->second != value) d.changed.push_back(key);
    }
    for (const auto& [key, value] : actual)
        if (!expected.contains(key)) d.extra.push_back(key);
    return d;
}
// @@ end

int main() {
    vector<int> hundred;
    for (int i = 100; i > 0; --i) hundred.push_back(i);
    assert(percentile(hundred, 1) == 1 && percentile(hundred, 50) == 50 && percentile(hundred, 99) == 99 && percentile(hundred, 100) == 100 && percentile({7}, 99) == 7);
    istringstream log("t GET /orders?page=1 200 10ms\nt GET /orders?page=2 503 90ms\nt POST /orders 201 40ms\n\nbroken line\nt GET /x 200 fast\n");
    auto [result, bad] = summarise(log);
    assert(bad == 3 && result.size() == 2 && result["GET /orders"].count == 2 && result["GET /orders"].errors == 1 && percentile(result["GET /orders"].times, 95) == 90);
    vector<double> waits;
    auto note = [&](double s) { waits.push_back(s); };
    int calls = 0;
    assert(retry([&] { if (++calls < 3) throw Temporary("busy"); return calls; }, 4, 0.2, 5, note) == 3);
    assert(waits.size() == 2 && waits[0] <= 0.2 && waits[1] <= 0.4);
    calls = 0;
    try { retry([&]() -> int { ++calls; throw Temporary("busy"); }, 4, 0.2, 5, note); assert(false); } catch (const Temporary&) { assert(calls == 4); }
    calls = 0;
    try { retry([&]() -> int { ++calls; throw logic_error("defect"); }, 4, 0.2, 5, note); assert(false); } catch (const logic_error&) { assert(calls == 1); }
    TokenBucket b(2, 3, 0);
    assert(b.allow(0) && b.allow(0) && b.allow(0) && !b.allow(0) && b.allow(0.5) && !b.allow(0.5));
    int passed = 0;
    for (int i = 0; i < 10; ++i) passed += b.allow(100);
    assert(passed == 3);
    Difference d = compare({{1, "a"}, {2, "b"}, {3, "c"}}, {{2, "b"}, {3, "x"}, {4, "d"}});
    assert(d.missing == vector<int>{1} && d.extra == vector<int>{4} && d.changed == vector<int>{3});
}
