"""Measure a token stream, and calculate time, cost and memory. The clock is passed in, so tests are exact."""
import math


# @@ measure
def measure_stream(chunks, clock):
    """chunks: any iterator of tokens. Returns the numbers that users notice."""
    start, times = clock(), []
    for _ in chunks:
        times.append(clock())
    if not times:
        return {"ttft": None, "tokens": 0}
    gaps = sorted(b - a for a, b in zip(times, times[1:]))
    return {
        "ttft": times[0] - start,
        "total": times[-1] - start,
        "tokens": len(times),
        "gap_p95": gaps[math.ceil(0.95 * len(gaps)) - 1] if gaps else 0.0,
    }


def cost_per_success(requests, success_rate, tokens_in, tokens_out, price_in, price_out):
    """Prices per million tokens. Failed answers are paid for too."""
    paid = requests * (tokens_in * price_in + tokens_out * price_out) / 1_000_000
    return paid / (requests * success_rate)


def weights_gb(parameters_billion, bits):
    return parameters_billion * bits / 8
# @@ end


if __name__ == "__main__":
    now = [0.0]

    def stream(waits):
        for w in waits:
            now[0] += w
            yield "token"

    m = measure_stream(stream([0.6] + [0.02] * 400), lambda: now[0])
    assert round(m["ttft"], 3) == 0.6 and round(m["total"], 3) == 8.6 and m["tokens"] == 401
    now[0] = 0
    jerky = measure_stream(stream([0.3] + ([0.01] * 9 + [0.5]) * 5), lambda: now[0])
    assert round(jerky["gap_p95"], 2) == 0.5
    assert measure_stream([], lambda: 0)["tokens"] == 0
    assert round(cost_per_success(1000, 0.8, 2000, 500, 1.0, 4.0), 4) == 0.005
    assert (weights_gb(7, 16), weights_gb(7, 4)) == (14.0, 3.5)
    assert round(0.95 ** 13, 2) == 0.51
