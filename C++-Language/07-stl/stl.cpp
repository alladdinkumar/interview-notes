#include <algorithm>
#include <cassert>
#include <cstdio>
#include <map>
#include <numeric>
#include <queue>
#include <ranges>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

// @@ words
std::vector<std::pair<std::string, int>> top_words(const std::string& text, size_t k) {
    std::unordered_map<std::string, int> count;
    std::istringstream in(text);
    for (std::string w; in >> w;) ++count[w];               // [] creates missing keys with 0
    std::vector<std::pair<std::string, int>> v(count.begin(), count.end());
    k = std::min(k, v.size());
    auto before = [](auto& a, auto& b) {                    // frequent first, then by name
        return a.second != b.second ? a.second > b.second : a.first < b.first;
    };
    std::partial_sort(v.begin(), v.begin() + static_cast<long>(k), v.end(), before);
    v.resize(k);
    return v;
}
double percentile(std::vector<double> v, double p) {        // by value: may be changed
    auto n = v.begin() + static_cast<long>(p * static_cast<double>(v.size() - 1));
    std::nth_element(v.begin(), n, v.end());                // O(n), no complete sorting
    return *n;
}
// @@ end

// @@ custom
struct Point {
    int x, y;
    bool operator==(const Point&) const = default;
};
struct PointHash {
    size_t operator()(const Point& p) const { return std::hash<int>{}(p.x) * 31 + std::hash<int>{}(p.y); }
};
using Visited = std::unordered_set<Point, PointHash>;

struct Job { int priority; std::string name; };
struct Later { bool operator()(const Job& a, const Job& b) const { return a.priority > b.priority; } };
using Jobs = std::priority_queue<Job, std::vector<Job>, Later>;             // smallest priority on top
// @@ end

int main() {
    auto top = top_words("b a b c a b", 2);
    assert(top[0].first == "b" && top[0].second == 3 && top[1].first == "a" && top_words("", 5).empty());
    std::vector<double> ms(1000);
    std::iota(ms.rbegin(), ms.rend(), 1.0);
    assert(percentile(ms, 0.99) == 990 && percentile(ms, 0.5) == 500);

    // @@ remove
    std::vector v{1, 2, 3, 4, 5, 6};
    std::erase_if(v, [](int x) { return x % 2; });                          // C++20
    v.erase(std::remove(v.begin(), v.end(), 4), v.end());                   // before: remove only moves
    assert((v == std::vector{2, 6}));

    std::map<std::string, int> stock{{"lamp", 0}, {"cup", 3}, {"desk", 0}};
    for (auto it = stock.begin(); it != stock.end();)
        it = it->second == 0 ? stock.erase(it) : std::next(it);             // erase returns the next one
    assert(stock.size() == 1 && !stock.contains("lamp"));
    // @@ end

    Visited seen;
    assert(seen.insert({1, 2}).second && !seen.insert({1, 2}).second);
    Jobs jobs;
    jobs.push({5, "report"}); jobs.push({1, "alarm"});
    assert(jobs.top().name == "alarm");

    // @@ growth
    std::vector<int> g;
    int moves = 0;
    for (int i = 0; i < 1000; ++i) {
        const int* before = g.data();
        g.push_back(i);
        moves += before != g.data();                        // everything moved: old pointers are invalid
    }
    assert(moves < 20);                                     // rarely, because the capacity doubles
    std::vector<int> r;
    r.reserve(1000);
    const int* start = r.data();
    for (int i = 0; i < 1000; ++i) r.push_back(i);
    assert(r.data() == start);                              // reserve: never moved
    // @@ end

    auto squares = r | std::views::filter([](int x) { return x % 2 == 0; })
                     | std::views::transform([](int x) { return x * x; });
    assert(*std::ranges::next(squares.begin(), 3) == 36);
    std::puts("ok");
}
