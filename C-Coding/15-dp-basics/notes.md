### In C
- If the largest size is given, a static array avoids `malloc`. Otherwise allocate once and free at one place.
- A `bool` array is enough for "can this sum be reached". Walk it **downwards** so that each number counts once.
- Rolling variables need no array at all, which makes C solutions very short.
