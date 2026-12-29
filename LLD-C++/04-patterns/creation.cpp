#include <cassert>
#include <cstdio>
#include <functional>
#include <map>
#include <memory>
#include <set>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

// @@ factory
struct Browser { virtual ~Browser() = default; virtual std::string name() const = 0; };
struct Chrome : Browser { std::string name() const override { return "chrome"; } };
struct Firefox : Browser { std::string name() const override { return "firefox"; } };

class BrowserFactory {                                  // a new browser registers itself: no switch
public:
    using Make = std::function<std::unique_ptr<Browser>()>;
    void add(const std::string& name, Make make) { makers_[name] = std::move(make); }
    std::unique_ptr<Browser> create(const std::string& name) const {
        auto it = makers_.find(name);
        if (it == makers_.end()) throw std::invalid_argument("unknown browser: " + name);
        return it->second();
    }
private:
    std::map<std::string, Make> makers_;
};
// @@ end

// @@ builder
struct User { std::string name = "asha"; bool admin = false; int orders = 0; };

class UserBuilder {
public:
    UserBuilder& named(std::string n) { user_.name = std::move(n); return *this; }
    UserBuilder& admin() { user_.admin = true; return *this; }
    UserBuilder& orders(int n) { user_.orders = n; return *this; }
    User build() const {                                // the place to check rules
        if (user_.orders < 0) throw std::invalid_argument("orders");
        return user_;
    }
private:
    User user_;                                         // sensible defaults
};
// @@ end

// @@ singleton
class Settings {
public:
    static Settings& get() { static Settings one; return one; }     // created once, also with many threads
    Settings(const Settings&) = delete;
    Settings& operator=(const Settings&) = delete;
private:
    Settings() = default;
};
// @@ end

int main() {
    BrowserFactory f;
    f.add("chrome", [] { return std::make_unique<Chrome>(); });
    f.add("firefox", [] { return std::make_unique<Firefox>(); });
    assert(f.create("firefox")->name() == "firefox");
    try { f.create("opera"); assert(false); } catch (const std::invalid_argument&) {}

    User u = UserBuilder().admin().orders(3).build();
    assert(u.admin && u.orders == 3 && u.name == "asha");

    std::vector<Settings*> seen(8);
    std::vector<std::thread> threads;
    for (auto& s : seen) threads.emplace_back([&s] { s = &Settings::get(); });
    for (auto& t : threads) t.join();
    assert(std::set<Settings*>(seen.begin(), seen.end()).size() == 1);
    std::puts("ok");
}
