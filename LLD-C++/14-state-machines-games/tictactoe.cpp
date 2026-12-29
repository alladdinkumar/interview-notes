#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>

// @@ game
enum class Outcome { Refused, Continue, Win, Draw };

class TicTacToe {
public:
    explicit TicTacToe(int n) : n_(n), board_(n * n, 0), rows_(n, 0), columns_(n, 0) {}

    Outcome play(int row, int column) {
        if (over_ || row < 0 || column < 0 || row >= n_ || column >= n_ || board_[row * n_ + column])
            return Outcome::Refused;
        int p = player_;                                    // +1 or -1
        board_[row * n_ + column] = p;
        ++moves_;
        bool win = std::abs(rows_[row] += p) == n_;
        win |= std::abs(columns_[column] += p) == n_;
        if (row == column) win |= std::abs(diagonal_ += p) == n_;
        if (row + column == n_ - 1) win |= std::abs(other_ += p) == n_;
        over_ = win || moves_ == n_ * n_;
        player_ = -p;
        return win ? Outcome::Win : over_ ? Outcome::Draw : Outcome::Continue;
    }
    const std::vector<int>& board() const { return board_; }
private:
    int n_, player_ = 1, moves_ = 0, diagonal_ = 0, other_ = 0;
    std::vector<int> board_, rows_, columns_;
    bool over_ = false;
};
// @@ end

bool slow_check(const std::vector<int>& b, int n) {         // obvious and slow: the reference for the test
    auto line = [&](int start, int step) {
        int sum = 0;
        for (int i = 0; i < n; ++i) sum += b[start + i * step];
        return std::abs(sum) == n;
    };
    bool win = line(0, n + 1) || line(n - 1, n - 1);
    for (int i = 0; i < n; ++i) win = win || line(i * n, 1) || line(i, n);
    return win;
}

int main() {
    TicTacToe t(3);
    assert(t.play(0, 0) == Outcome::Continue && t.play(0, 0) == Outcome::Refused && t.play(3, 0) == Outcome::Refused);
    t.play(1, 0); t.play(0, 1); t.play(1, 1);
    assert(t.play(0, 2) == Outcome::Win && t.play(2, 2) == Outcome::Refused);

    std::mt19937 rng(1);
    int wins = 0, draws = 0;
    for (int game = 0; game < 2000; ++game) {
        int n = 3 + static_cast<int>(rng() % 3);
        TicTacToe g(n);
        for (Outcome o = Outcome::Continue; o == Outcome::Continue || o == Outcome::Refused;) {
            o = g.play(static_cast<int>(rng() % n), static_cast<int>(rng() % n));
            assert((o == Outcome::Win) == slow_check(g.board(), n));
            wins += o == Outcome::Win; draws += o == Outcome::Draw;
        }
    }
    assert(wins + draws == 2000 && wins > 100 && draws > 100);
    std::puts("ok");
}
