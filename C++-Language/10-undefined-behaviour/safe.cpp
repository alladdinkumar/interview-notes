#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <limits>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// @@ safe
std::optional<int> add(int a, int b) {                      // check BEFORE it happens
    if (b > 0 && a > std::numeric_limits<int>::max() - b) return std::nullopt;
    if (b < 0 && a < std::numeric_limits<int>::min() - b) return std::nullopt;
    return a + b;
}
uint32_t bits(float f) { return std::bit_cast<uint32_t>(f); }       // instead of *(uint32_t*)&f

int middle(int low, int high) { return low + (high - low) / 2; }    // (low + high) / 2 can overflow

std::string& log_name() { static std::string s = "app.log"; return s; }     // fixed order of initialisation
// @@ end

struct Empty {};
struct Base { virtual ~Base() = default; int f(int) { return 1; } };
struct Derived : Base { int f(double) { return 2; } };
int order = 0;
struct Member { int number; Member() : number(++order) {} };
struct Two { Member first, second; };

int main() {
    const int max = std::numeric_limits<int>::max();
    assert(add(max, 1) == std::nullopt && add(-5, 3) == -2);
    assert(add(std::numeric_limits<int>::min(), -1) == std::nullopt);
    assert(bits(1.0f) == 0x3F800000 && middle(max - 1, max) == max - 1 && log_name() == "app.log");

    // @@ quiz
    unsigned u = 0;
    assert(u - 1 == 4294967295u);                           // unsigned wraps around: defined
    assert(!std::cmp_less(std::vector<int>{}.size(), -1));  // cmp_less compares correctly
    assert(sizeof(Empty) == 1);                             // never 0
    assert(7 / -2 == -3 && -7 % 3 == -1);                   // towards zero, sign of the left number
    assert('a' + 1 == 98 && sizeof('a') == 1);              // int when adding; in C sizeof('a') is 4
    assert(0.1 + 0.2 != 0.3);
    int i = 5, j = i++;
    assert(i == 6 && j == 5);
    Derived d;
    assert(d.f(1) == 2);                                    // Derived::f hides Base::f(int)
    Two t;
    assert(t.first.number == 1 && t.second.number == 2);    // members in the order of declaration
    const char* p = "abc";
    assert(p[1] == 'b' && 1[p] == 'b');                     // p[1] is *(p + 1)
    std::string s = "x";
    s += 65;
    assert(s == "xA");                                      // a number becomes a character
    bool b = 5;
    assert(b == 1 && b + b == 2);
    // @@ end
    std::puts("ok");
}
