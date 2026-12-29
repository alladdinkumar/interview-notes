#include <cassert>
#include <cstdio>
#include <functional>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

// @@ core
struct Fixture {                                            // base of every test
    virtual ~Fixture() = default;
    virtual void setup() {}
    virtual void teardown() {}
    virtual void body() = 0;
    std::vector<std::string> errors;                        // collected by soft assertions
};
struct Fatal : std::runtime_error { using std::runtime_error::runtime_error; };

struct Entry { std::string name; std::function<std::unique_ptr<Fixture>()> make; };
std::vector<Entry>& registry() { static std::vector<Entry> all; return all; }
struct Register {
    Register(std::string n, std::function<std::unique_ptr<Fixture>()> m) {
        registry().push_back({std::move(n), std::move(m)});
    }
};

struct Result { std::string name; std::vector<std::string> errors; };
using Reporter = std::function<void(const Result&)>;        // observer: console, XML, dashboard

int run_all(const std::string& filter, const std::vector<Reporter>& reporters) {
    int failed = 0;
    for (auto& entry : registry()) {
        if (entry.name.find(filter) == std::string::npos) continue;
        auto test = entry.make();                           // fresh object: nothing left over
        auto safe = [&](auto step) {
            try { step(); return true; }
            catch (const std::exception& e) { test->errors.push_back(e.what()); return false; }
            catch (...) { test->errors.push_back("unknown exception"); return false; }
        };
        if (safe([&] { test->setup(); })) safe([&] { test->body(); });
        safe([&] { test->teardown(); });                    // always, also after a failure
        failed += !test->errors.empty();
        for (auto& report : reporters) report({entry.name, test->errors});
    }
    return failed;
}
// @@ end

// @@ macros
#define TEST_F(fixture, name)                                                                   \
    struct fixture##_##name : fixture { void body() override; };                                \
    static Register register_##fixture##_##name(#fixture "." #name,                             \
        [] { return std::make_unique<fixture##_##name>(); });                                   \
    void fixture##_##name::body()

template <class A, class B> std::string compare(const A& a, const B& b, const char* text, int line) {
    if (a == b) return "";
    std::ostringstream s;
    s << "line " << line << ": " << text << ": got " << a << ", expected " << b;
    return s.str();
}
#define EXPECT_EQ(a, b) if (auto e = compare(a, b, #a, __LINE__); !e.empty()) errors.push_back(e)   // soft
#define ASSERT_EQ(a, b) if (auto e = compare(a, b, #a, __LINE__); !e.empty()) throw Fatal(e)        // hard
// @@ end

// @@ tests
static std::vector<std::string> events;

struct CartTest : Fixture {
    std::vector<int> cart;
    void setup() override { cart = {40}; }
    void teardown() override { events.push_back("clean"); }
};
TEST_F(CartTest, starts_with_one) { EXPECT_EQ(cart.size(), 1u); cart.push_back(5); }
TEST_F(CartTest, is_fresh)        { EXPECT_EQ(cart.size(), 1u); }
// @@ end

// These must fail: they prove that the framework notices errors.
TEST_F(CartTest, bad_soft)  { EXPECT_EQ(cart[0], 41); EXPECT_EQ(cart.size(), 9u); }
TEST_F(CartTest, bad_hard)  { ASSERT_EQ(cart[0], 41); events.push_back("never"); }
TEST_F(CartTest, bad_throw) { throw std::runtime_error("no connection"); }

int main() {
    std::vector<Result> results;
    int failed = run_all("CartTest", {[&](const Result& r) { results.push_back(r); }});
    assert(failed == 3 && results.size() == 5);
    assert(results[0].errors.empty() && results[1].errors.empty());
    assert(results[2].errors.size() == 2);                          // soft: both reported
    assert(results[2].errors[0].find("cart[0]: got 40, expected 41") != std::string::npos);
    assert(results[3].errors.size() == 1 && results[4].errors[0] == "no connection");
    assert((events == std::vector<std::string>(5, "clean")));       // cleared up five times, "never" not reached
    assert(run_all("is_fresh", {}) == 0);
    std::puts("ok");
}
