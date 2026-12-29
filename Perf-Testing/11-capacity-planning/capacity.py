"""How many servers, and what the Universal Scalability Law says about adding more."""
import math


# @@ plan
def servers_needed(peak_rate, rate_at_target, use=0.7, spare=2):
    """rate_at_target: what one server handles while still meeting the latency target."""
    return math.ceil(peak_rate / (rate_at_target * use)) + spare


def relative_capacity(n, contention, coherency):
    """Universal Scalability Law: how many servers' worth of work n servers really do."""
    return n / (1 + contention * (n - 1) + coherency * n * (n - 1))


def best_size(contention, coherency):
    return math.sqrt((1 - contention) / coherency)
# @@ end


if __name__ == "__main__":
    peak = 1200 * 1.6 * 2.5
    assert peak == 4800
    assert servers_needed(peak, 500) == 16
    got = {n: round(relative_capacity(n, 0.05, 0.001), 1) for n in (1, 8, 16, 32, 64)}
    assert got == {1: 1.0, 8: 5.7, 16: 8.0, 32: 9.0, 64: 7.8}, got
    assert [round(100 * relative_capacity(n, 0.05, 0.001) / n) for n in (8, 16, 32, 64)] == [71, 50, 28, 12]
    assert round(best_size(0.05, 0.001)) == 31
