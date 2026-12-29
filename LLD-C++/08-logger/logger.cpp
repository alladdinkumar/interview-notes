#include <cassert>
#include <condition_variable>
#include <cstdio>
#include <deque>
#include <map>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

// @@ types
enum class Level { Debug, Info, Warn, Error };

struct Record { Level level; std::string text; };

struct Sink {                                               // target: file, console, network, memory
    virtual ~Sink() = default;
    virtual void write(const Record& r) = 0;
    virtual void flush() {}
};
// @@ end

// @@ logger
class Logger {
public:
    Logger(Level level, size_t limit) : level_(level), limit_(limit), writer_([this] { work(); }) {}
    ~Logger() {
        { std::lock_guard g(m_); stop_ = true; }
        wake_.notify_all();
        writer_.join();                                     // writes the rest first
    }
    void add(std::shared_ptr<Sink> s) { std::lock_guard g(m_); sinks_.push_back(std::move(s)); }

    template <class MakeText> void log(Level level, MakeText make) {
        if (level < level_) return;                         // before the text is even built
        Record r{level, make()};
        {
            std::unique_lock g(m_);
            if (queue_.size() >= limit_) {
                if (level < Level::Warn) { ++dropped_; return; }    // unimportant: discard, but count
                room_.wait(g, [this] { return queue_.size() < limit_; });   // important: wait
            }
            queue_.push_back(std::move(r));
        }
        wake_.notify_one();
    }
    size_t dropped() const { std::lock_guard g(m_); return dropped_; }
private:
    void work() {
        std::unique_lock g(m_);
        while (true) {
            wake_.wait(g, [this] { return stop_ || !queue_.empty(); });
            if (queue_.empty()) return;                     // stop, and nothing left
            std::deque<Record> batch;
            batch.swap(queue_);                             // take everything at once
            auto sinks = sinks_;
            g.unlock();                                     // write WITHOUT the lock
            room_.notify_all();
            for (auto& r : batch)
                for (auto& s : sinks) {
                    try {
                        s->write(r);
                        if (r.level == Level::Error) s->flush();
                    } catch (...) {}                        // a broken target must not stop the program
                }
            g.lock();
        }
    }
    Level level_; size_t limit_;
    mutable std::mutex m_;
    std::condition_variable wake_, room_;
    std::deque<Record> queue_;
    std::vector<std::shared_ptr<Sink>> sinks_;
    size_t dropped_ = 0;
    bool stop_ = false;
    std::thread writer_;                                    // last: starts when all else exists
};
// @@ end

struct Memory : Sink {
    std::vector<std::string> lines; int flushed = 0;
    void write(const Record& r) override { lines.push_back(r.text); }
    void flush() override { ++flushed; }
};
struct Broken : Sink { void write(const Record&) override { throw std::runtime_error("disk full"); } };
struct Slow : Memory {
    void write(const Record& r) override { std::this_thread::sleep_for(std::chrono::microseconds(200)); Memory::write(r); }
};

int main() {
    auto memory = std::make_shared<Memory>();
    int built = 0;
    {
        Logger log(Level::Info, 1 << 20);
        log.add(std::make_shared<Broken>());
        log.add(memory);
        log.log(Level::Debug, [&] { ++built; return std::string("expensive"); });
        std::vector<std::thread> threads;
        for (int t = 0; t < 8; ++t)
            threads.emplace_back([&log, t] {
                for (int i = 0; i < 2000; ++i)
                    log.log(Level::Info, [&] { return std::to_string(t) + ":" + std::to_string(i); });
            });
        for (auto& t : threads) t.join();
        log.log(Level::Error, [] { return std::string("9:0"); });
    }                                                       // the destructor empties the queue
    assert(built == 0 && memory->flushed == 1);
    assert(memory->lines.size() == 16001);                  // nothing lost, in spite of the broken target
    std::map<char, int> next;
    for (auto& line : memory->lines) assert(std::stoi(line.substr(2)) == next[line[0]]++);      // order per thread

    auto slow = std::make_shared<Slow>();
    size_t dropped;
    {
        Logger log(Level::Info, 10);
        log.add(slow);
        for (int i = 0; i < 500; ++i) log.log(Level::Info, [] { return std::string("info"); });
        for (int i = 0; i < 50; ++i) log.log(Level::Error, [] { return std::string("error"); });
        dropped = log.dropped();
    }
    size_t errors = 0;
    for (auto& line : slow->lines) errors += line == "error";
    assert(dropped > 0 && errors == 50 && slow->lines.size() + dropped == 550);
    std::puts("ok");
}
