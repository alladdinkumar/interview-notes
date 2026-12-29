# @@ estimate
def per_second(per_day, peak_factor=3):
    average = per_day / 100_000                     # 86,400 rounded: easy in the head
    return average, average * peak_factor


def storage_tb(per_day, size_bytes, years, copies=3):
    return per_day * size_bytes * 365 * years * copies / 1e12


def instances(peak, per_instance, zones=3):
    need = -(-peak // per_instance)                 # rounded up
    return int(-(-need * zones // (zones - 1)))     # one zone may fail


def in_progress(rate, seconds):
    return rate * seconds                           # Little's law
# @@ end


# @@ shortener
# URL shortener: 100 million new links per day, 10 reads per write, 500 bytes, 5 years
write_avg, write_peak = per_second(100_000_000)
read_avg, read_peak = per_second(1_000_000_000)
assert (write_avg, write_peak) == (1_000, 3_000)
assert (read_avg, read_peak) == (10_000, 30_000)            # -> cache in front of the database
assert round(storage_tb(100_000_000, 500, 5)) == 274        # -> more than one server: shards
assert instances(read_peak, per_instance=2_000) == 23
assert in_progress(read_peak, 0.01) == 300                  # connections at the same time
# @@ end
print("all checks passed")
