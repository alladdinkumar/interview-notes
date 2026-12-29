### In C
- `bsearch` in `<stdlib.h>` finds **some** equal element, not the first, and returns `NULL` when there is none.
- `mid = left + (right - left) / 2` matters here, because signed overflow is undefined behaviour.
- With `size_t` indexes, never write `right = mid - 1`: for `mid = 0` it wraps around. The half-open form avoids this.
