// check: c++23
#include <cassert>
#include <charconv>
#include <cstdio>
#include <expected>
#include <string>
#include <string_view>

// @@ expected
std::expected<int, std::string> parse(std::string_view s) {
    int value{};
    auto [end, error] = std::from_chars(s.data(), s.data() + s.size(), value);
    if (error != std::errc{}) return std::unexpected("not a number");
    return value;
}

int port_after(std::string_view text) {
    return parse(text).transform([](int p) { return p + 1; }).value_or(8080);
}
// @@ end

int main() {
    assert(port_after("9000") == 9001 && port_after("abc") == 8080);
    assert(parse("abc").error() == "not a number");
    std::puts("ok");
}
