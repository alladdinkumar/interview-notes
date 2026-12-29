#include <algorithm>
#include <cassert>
#include <compare>
#include <cstdio>
#include <format>
#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <variant>
#include <vector>

// @@ types
struct Passed { double seconds; };
struct Failed { std::string message; };
struct Skipped {};
using Result = std::variant<Passed, Failed, Skipped>;           // exactly one of these

template <class... Fs> struct overloaded : Fs... { using Fs::operator()...; };

std::string describe(const Result& r) {
    return std::visit(overloaded{                               // a forgotten case does not compile
        [](const Passed& p) { return std::format("passed in {:.1f} s", p.seconds); },
        [](const Failed& f) { return "failed: " + f.message; },
        [](const Skipped&) { return std::string("skipped"); },
    }, r);
}

std::optional<int> port(const std::map<std::string, int>& config) {
    if (auto it = config.find("port"); it != config.end()) return it->second;       // variable only in the if
    return std::nullopt;
}
// @@ end

// @@ small
struct Version {
    int major, minor;
    auto operator<=>(const Version&) const = default;           // all six comparisons
};
enum class Env { Dev, Prod };                                   // Env::Dev, no silent int
struct Options { std::string url = "localhost"; int users = 1; bool verbose = false; };

int total(std::span<const int> numbers) {                       // vector, array or part of them, no copy
    int sum = 0;
    for (int n : numbers) sum += n;
    return sum;
}
// @@ end

int main() {
    assert(describe(Passed{1.25}).starts_with("passed in 1.") && describe(Failed{"404"}) == "failed: 404");
    assert(describe(Skipped{}) == "skipped");
    assert(port({{"port", 80}}) == 80 && port({}).value_or(8080) == 8080);

    // @@ lambda
    int limit = 10;
    auto by_copy = [limit](int x) { return x > limit; };        // the value at this moment
    auto by_reference = [&limit](int x) { return x > limit; };  // must not outlive limit
    limit = 100;
    assert(by_copy(50) && !by_reference(50));

    auto counter = [n = 0]() mutable { return ++n; };           // own state
    counter();
    assert(counter() == 2);

    auto big = std::make_unique<int>(7);
    auto owner = [p = std::move(big)] { return *p; };           // takes over the unique_ptr
    assert(owner() == 7 && !big);
    // @@ end

    assert((Version{1, 9} < Version{1, 10}) && (Version{2, 0} != Version{2, 1}) && Env::Dev != Env::Prod);
    Options o{.users = 50};                                     // designated: the rest stays at the default
    assert(o.url == "localhost" && o.users == 50 && !o.verbose);
    std::vector v{1, 2, 3, 4};
    int raw[]{5, 6};
    assert(total(v) == 10 && total(raw) == 11 && total(std::span(v).last(2)) == 7);
    std::map<std::string, int> stock{{"lamp", 3}};
    for (auto& [name, count] : stock) count += static_cast<int>(name.size());
    assert(stock["lamp"] == 7);
    std::ranges::sort(v, std::greater{});
    assert(v.front() == 4 && std::format("{:>5}|{:04}|{:x}", "ab", 42, 255) == "   ab|0042|ff");
    std::puts("ok");
}
