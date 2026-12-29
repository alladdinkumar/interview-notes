#include <cassert>
#include <cstdio>
#include <memory>
#include <string>
#include <vector>

// @@ shapes
struct Shape {
    virtual ~Shape() = default;                             // deleted through the base: must be virtual
    virtual double area() const = 0;                        // pure virtual: Shape is abstract
    virtual std::string name(int detail = 1) const { return "shape" + std::to_string(detail); }
};
struct Square final : Shape {
    explicit Square(double s) : side(s) {}
    double area() const override { return side * side; }    // override: compiler checks the signature
    std::string name(int detail = 2) const override { return "square" + std::to_string(detail); }
    double side;
};
struct Circle final : Shape {
    explicit Circle(double r) : radius(r) {}
    double area() const override { return 3 * radius * radius; }        // roughly
    double radius;
};
// @@ end

struct Base {
    Base() { seen = who(); }
    virtual ~Base() = default;
    virtual std::string who() const { return "base"; }
    std::string seen;
};
struct Derived : Base { std::string who() const override { return "derived"; } };
std::string by_value(Base b) { return b.who(); }
std::string by_reference(const Base& b) { return b.who(); }

struct Plain { int x; };
struct WithVirtual { int x; virtual ~WithVirtual() = default; };

int main() {
    std::vector<std::unique_ptr<Shape>> all;
    all.push_back(std::make_unique<Square>(2));
    all.push_back(std::make_unique<Circle>(1));
    double sum = 0;
    for (auto& s : all) sum += s->area();                   // decided at run time
    assert(sum == 7);

    // @@ traps
    Derived d;
    assert(d.seen == "base");                               // virtual call in the constructor: not "derived"
    assert(by_value(d) == "base" && by_reference(d) == "derived");      // by value: sliced off
    const Shape& s = *all[0];
    assert(s.name() == "square1");                          // function of Square, default argument of Shape!
    assert(dynamic_cast<const Square*>(&s) && !dynamic_cast<const Circle*>(&s));
    static_assert(sizeof(Plain) == 4 && sizeof(WithVirtual) == 16);     // vptr plus alignment
    // @@ end
    std::puts("ok");
}
