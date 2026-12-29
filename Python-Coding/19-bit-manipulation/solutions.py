import random
from functools import reduce
from operator import xor

MASK = 0xFFFFFFFF


# @@ single-number
def single_number(nums):
    return reduce(xor, nums, 0)                 # equal values cancel each other


# @@ count-bits
def count_ones(x):
    ones = 0
    while x:
        x &= x - 1                              # removes the lowest 1
        ones += 1
    return ones


# @@ field
def read_field(register, low, width):
    return register >> low & (1 << width) - 1


def write_field(register, low, width, value):
    mask = (1 << width) - 1 << low
    if value << low & ~mask:
        raise ValueError("value does not fit into the field")
    return register & ~mask | value << low      # clear the field, then set it


# @@ reverse-bits
def reverse_bits(x):
    x = x >> 16 | x << 16 & MASK
    x = (x & 0xFF00FF00) >> 8 | (x & 0x00FF00FF) << 8
    x = (x & 0xF0F0F0F0) >> 4 | (x & 0x0F0F0F0F) << 4
    x = (x & 0xCCCCCCCC) >> 2 | (x & 0x33333333) << 2
    return (x & 0xAAAAAAAA) >> 1 | (x & 0x55555555) << 1


# @@ add
def add(a, b):
    a, b = a & MASK, b & MASK                   # work with 32 bits, like C
    while b:
        a, b = a ^ b, (a & b) << 1 & MASK       # sum without carry, carry
    return a if a < 1 << 31 else a - (1 << 32)  # back to a signed number
# @@ end


if __name__ == "__main__":
    assert single_number([4, 1, 2, 1, 2]) == 4
    register = 0xABCD
    assert read_field(register, 4, 4) == 0xC and write_field(register, 4, 4, 0x5) == 0xAB5D
    assert write_field(0xFFFF, 8, 4, 0) == 0xF0FF
    try:
        write_field(0, 4, 4, 16)
        assert False
    except ValueError:
        pass
    random.seed(1)
    for x in [0, 1, MASK, 1 << 31, 0x55555555, 0xAAAAAAAA] + [random.getrandbits(32) for _ in range(200)]:
        assert count_ones(x) == x.bit_count()
        assert reverse_bits(x) == int(f"{x:032b}"[::-1], 2)
    for _ in range(200):
        a, b = random.randint(-10**9, 10**9), random.randint(-10**9, 10**9)
        assert add(a, b) == a + b
