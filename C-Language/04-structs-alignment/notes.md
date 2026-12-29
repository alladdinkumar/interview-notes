---
title: Structs, padding and endianness
priority: 2
jd: C / C++, Computer architecture / hardware
---
## Keywords to say
alignment: address divisible by the size · padding between and at the end · sort from large to small · packed only for protocols and hardware · `offsetof`, `container_of` · union: one memory, several views · bit field: order not fixed · little endian: low byte first · network order = big endian · flexible array member

## 30-second answer
The CPU reads values fastest at addresses that are divisible by their size. So the compiler inserts **padding**: `char, int, char` needs 12 bytes and not 6. Sorted from **large to small** it is 8. **Packed** structs switch that off. I use them only where the layout is fixed from outside, for file formats, protocols, registers, since access can be slower or fail on some CPUs. **Endianness** is the order of the bytes: x86 and usual ARM are little endian, network protocols big endian. So data from outside is read byte by byte with shifts, not by casting a struct.

## Learn
### Padding made visible
{{diagram: padding}}

{{code: structs.c#padding}}

### Endianness
{{code: structs.c#endian}}

### Union, container_of, flexible array
{{code: structs.c#patterns}}

## Interview questions
### Why is the struct larger than the sum of its members?
Padding so that each member is aligned, plus padding at the end so that the next one in an array is aligned too.

### How do you make it smaller?
Order from large to small. With millions of objects this saves memory and cache misses. `pahole` shows the gaps.

### When do you use a packed struct?
For layouts given from outside. Do not take pointers to its members, as they may be unaligned.

### May you compare structs with `memcmp`?
No, the padding bytes have undefined content. Compare member by member.

### What is endianness? How do you find out which one you have?
See above. Test: number 1, look at the first byte. With `htonl` and `ntohl` you convert to and from network order.

### Struct or union?
Struct: all members at once. Union: one at a time, size of the largest. Always with a tag that says which one is valid.

### What does `container_of` do?
From the address of a member it calculates the address of the surrounding struct. The Linux kernel builds its lists this way: the list node sits inside the data.

### What is a flexible array member?
`char text[];` as the last member. One `malloc` for header and content. `sizeof` does not count it.

### What are the dangers of bit fields?
Order and packing are decided by the compiler, no address, not atomic. For hardware registers masks and shifts are safer.

### Can you assign structs?
Yes, `a = b` copies everything, including pointers as addresses (shallow copy).

### What is false sharing?
Two threads change different members in the same cache line of 64 bytes, and the line jumps between the cores. Solution: distance or `alignas(64)`.

## Traps
- Writing a struct directly to a file or to the network.
- `sizeof(struct)` assumed as the sum in a test.
- Reading a `uint32_t` through a cast from any `char` address.

## Lead angle
Typical bug between two systems: correct on x86, wrong values on the other side. Ask in the test plan: "Which byte order does the interface document?" and test with a value such as 0x01020304, which shows every swap. A value such as 0 or 0xFFFFFFFF never does.
