#include <algorithm>
#include <cassert>
#include <cstdio>
#include <memory>
#include <string>
#include <vector>

namespace before {
// @@ before
// Before: calculates, chooses the discount and sends mail. Three reasons to change, not testable.
struct Order {
    double amount; std::string customer;
    double checkout() {
        double total = amount;
        if (customer == "gold") total *= 0.9;           // each new kind of customer changes this class
        else if (customer == "staff") total *= 0.7;
        std::printf("SMTP: mail to %s\n", customer.c_str());    // real mail even in a test
        return total;
    }
};
// @@ end
}

// @@ after
struct Discount { virtual ~Discount() = default; virtual int percent(int amount) const = 0; };      // O
struct Gold : Discount { int percent(int) const override { return 10; } };
struct Large : Discount { int percent(int amount) const override { return amount > 1000 ? 15 : 0; } };

struct Notifier { virtual ~Notifier() = default; virtual void send(const std::string& text) = 0; }; // I: small

class Checkout {                                                    // S: only the course of the purchase
public:
    Checkout(std::vector<std::unique_ptr<Discount>> d, Notifier& n) : discounts_(std::move(d)), notifier_(n) {}
    int pay(int amount) {                                           // D: knows only interfaces
        int best = 0;
        for (const auto& d : discounts_) best = std::max(best, d->percent(amount));
        int total = amount - amount * best / 100;
        notifier_.send("paid " + std::to_string(total));
        return total;
    }
private:
    std::vector<std::unique_ptr<Discount>> discounts_;
    Notifier& notifier_;
};
// @@ end

struct Recorder : Notifier {                                        // replacement for the test
    std::vector<std::string> sent;
    void send(const std::string& text) override { sent.push_back(text); }
};

// Liskov: the square breaks the promise of the rectangle
struct Rectangle {
    virtual ~Rectangle() = default;
    virtual void width(int v) { w = v; }
    virtual void height(int v) { h = v; }
    int area() const { return w * h; }
    int w = 0, h = 0;
};
struct Square : Rectangle {
    void width(int v) override { w = h = v; }
    void height(int v) override { w = h = v; }
};
int area_of_5_by_4(Rectangle& r) { r.width(5); r.height(4); return r.area(); }

int main() {
    std::vector<std::unique_ptr<Discount>> d;
    d.push_back(std::make_unique<Gold>());
    d.push_back(std::make_unique<Large>());
    Recorder mail;
    Checkout checkout(std::move(d), mail);
    assert(checkout.pay(1000) == 900 && checkout.pay(2000) == 1700);
    assert(mail.sent.size() == 2 && mail.sent[1] == "paid 1700");
    assert((before::Order{100, "gold"}.checkout() == 90));

    Rectangle r; Square s;
    assert(area_of_5_by_4(r) == 20);
    assert(area_of_5_by_4(s) == 16);                                // not 20: a surprise for the caller
    std::puts("ok");
}
