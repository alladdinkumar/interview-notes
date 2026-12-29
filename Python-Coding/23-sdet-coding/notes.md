### In Python
- `for line in file` reads line by line. `Counter`, `defaultdict(list)` and `re` do most of the work.
- `time.monotonic()` for durations, `time.time()` only for timestamps.
- Default parameters `sleep=time.sleep, clock=time.monotonic` make the code testable without mocks.
- `statistics.quantiles` interpolates, so its values differ from nearest rank.
