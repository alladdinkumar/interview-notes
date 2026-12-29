### In C++
- `std::string` can be changed and grows like a `vector`: `reserve` when the size is known.
- `string_view` for reading parts without copying. Never return one that points to a local string.
- `isalnum` and `tolower` need an `unsigned char`. A negative `char` is undefined behaviour.
- `from_chars` is the fast, strict way to read numbers.
