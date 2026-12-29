#include <cassert>
#include <cstdio>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

// @@ decorator
struct Client { virtual ~Client() = default; virtual std::string get(const std::string& path) = 0; };

class Retry : public Client {                           // same interface, more behaviour
public:
    Retry(Client& inner, int tries) : inner_(inner), tries_(tries) {}
    std::string get(const std::string& path) override {
        for (int i = 1;; ++i) {
            try { return inner_.get(path); }
            catch (const std::runtime_error&) { if (i == tries_) throw; }
        }
    }
private:
    Client& inner_; int tries_;
};
class Log : public Client {
public:
    Log(Client& inner, std::vector<std::string>& lines) : inner_(inner), lines_(lines) {}
    std::string get(const std::string& path) override {
        lines_.push_back("GET " + path);
        return inner_.get(path);
    }
private:
    Client& inner_; std::vector<std::string>& lines_;
};
// @@ end

// @@ adapter
struct OldLibrary {
    int fetch(const char* url, std::string& out) { out = std::string("old:") + url; return 0; }
};

class OldAdapter : public Client {                      // makes the foreign interface fit ours
public:
    std::string get(const std::string& path) override {
        std::string out;
        if (old_.fetch(path.c_str(), out) != 0) throw std::runtime_error("fetch");
        return out;
    }
private:
    OldLibrary old_;
};
// @@ end

// @@ composite
struct Runnable { virtual ~Runnable() = default; virtual int run() = 0; };          // returns number of tests
struct Test : Runnable { int run() override { return 1; } };
struct Suite : Runnable {                               // contains tests and other suites
    std::vector<std::unique_ptr<Runnable>> parts;
    int run() override { int n = 0; for (auto& p : parts) n += p->run(); return n; }
};
// @@ end

struct Shaky : Client {
    int fail;
    explicit Shaky(int n) : fail(n) {}
    std::string get(const std::string&) override { if (fail-- > 0) throw std::runtime_error("503"); return "ok"; }
};

int main() {
    std::vector<std::string> lines;
    Shaky shaky(2);
    Log log(shaky, lines);
    Retry client(log, 3);                               // retry( log( real ) )
    assert(client.get("/a") == "ok" && lines.size() == 3);
    Shaky dead(9);
    Retry give_up(dead, 3);
    try { give_up.get("/a"); assert(false); } catch (const std::runtime_error&) {}
    assert(OldAdapter().get("/b") == "old:/b");

    auto smoke = std::make_unique<Suite>();
    smoke->parts.push_back(std::make_unique<Test>());
    smoke->parts.push_back(std::make_unique<Test>());
    Suite all;
    all.parts.push_back(std::move(smoke));
    all.parts.push_back(std::make_unique<Test>());
    assert(all.run() == 3);
    std::puts("ok");
}
