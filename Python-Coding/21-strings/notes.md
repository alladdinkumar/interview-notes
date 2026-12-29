### In Python
- `str` is immutable and holds Unicode code points. `encode("utf-8")` gives bytes.
- `"".join(parts)`, `s.split()` without an argument removes all extra spaces, `s[::-1]` reverses.
- `s.isalnum()`, `s.casefold()`, `unicodedata.normalize("NFC", s)`.
- `s.isdigit()` is also true for characters like `²`, for which `int()` fails. `isdecimal()` is the safe one.
