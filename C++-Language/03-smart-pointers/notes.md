---
title: Smart pointers
priority: 1
jd: C / C++
---
## Keywords to say
`unique_ptr`: one owner, no cost · `shared_ptr`: counter, control block, atomic · `weak_ptr`: observes, breaks cycles, `lock()` · `make_unique`, `make_shared` · raw pointer = does not own · custom deleter · pass `const T&`, not the pointer · `enable_shared_from_this`

## 30-second answer
Smart pointers say in the **type** who owns something. My default is **`unique_ptr`**: exactly one owner, as fast as a raw pointer, can be moved but not copied. **`shared_ptr`** only with really several owners. It counts atomically and needs additional memory. If two objects point to each other with `shared_ptr`, they never die, so one side becomes a **`weak_ptr`**. Functions that only use the object receive a **reference** and no smart pointer. Raw pointers are allowed, but they mean: I do not own this.

## Learn
### unique_ptr
{{code: pointers.cpp#unique}}

### shared_ptr and weak_ptr
{{code: pointers.cpp#cycle}}

{{diagram: control-block}}

The object dies when **strong** reaches 0, the control block when **weak** is 0 as well.

### What does a function tell by its parameter?
| Parameter | Statement |
|---|---|
| `const T&` | I only read |
| `T*` | I only use, may be null |
| `unique_ptr<T>` | give it to me, I become the owner |
| `shared_ptr<T>` | I become a co-owner |
| `const shared_ptr<T>&` | rarely sensible |

### Write a shared_ptr yourself
A popular task. The simple version without threads:

{{code: my_shared.cpp#shared}}

## Interview questions
### Which smart pointers exist, and when do you use which?
As above. Order of choice: value on the stack, `unique_ptr`, `shared_ptr`. `auto_ptr` was removed in C++17.

### What does `shared_ptr` cost?
Two pointers in size, a control block on the heap, atomic changes to the counter on copying. In loops with many threads that is noticeable.

### Is `shared_ptr` thread-safe?
The **counter** yes. The **object** no, and changing the same `shared_ptr` variable from two threads is not either. For this there is `std::atomic<std::shared_ptr<T>>`.

### Why `make_shared`?
One allocation instead of two, safe with exceptions, shorter. Disadvantage: the memory of the object is only released when the last `weak_ptr` is gone too.

### What does `weak_ptr::lock()` do?
Returns a `shared_ptr` if the object still lives, otherwise an empty one. Both in one step, therefore safe with threads.

### How does a cycle arise, and how do you break it?
Parent holds child, child holds parent: both counters stay at 1. The direction "back" becomes `weak_ptr` or a raw pointer.

### How do you use a smart pointer for a C resource?
With your own deleter: `unique_ptr<FILE, decltype(&fclose)> f(fopen(…), &fclose)`.

### What is `enable_shared_from_this` for?
If an object must hand out a `shared_ptr` to itself. `shared_ptr<T>(this)` would create a second counter, and the object would be deleted twice.

### Can a `unique_ptr` go into a vector?
Yes, with `push_back(std::move(p))` or `emplace_back`. Copying the vector is then no longer possible, which is what you want.

### `get()`, `release()`, `reset()`?
`get`: look, ownership stays. `release`: give up ownership without deleting. `reset`: delete and take a new one.

## Traps
- `shared_ptr` everywhere "to be safe": nobody knows any longer who is responsible.
- Two smart pointers from the same raw pointer.
- `unique_ptr<Base>` without a virtual destructor in `Base`.

## Lead angle
In a review ask with every `shared_ptr`: who are the **two** owners? If there is no answer, it should be a `unique_ptr`. The question alone clears up many designs.
