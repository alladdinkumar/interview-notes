from collections import OrderedDict, deque

# @@ translate
PAGE = 4096


class SegmentationFault(Exception):
    pass


def translate(address, table, write=False):
    """table: page number -> (frame, may be written)"""
    page, offset = divmod(address, PAGE)            # upper bits: page, lower 12 bits: position in it
    if page not in table:
        raise SegmentationFault(hex(address))
    frame, writable = table[page]
    if write and not writable:
        raise SegmentationFault("write to a read-only page")
    return frame * PAGE + offset


table = {0: (7, False), 1: (3, True)}               # neighbours for the program, far apart in RAM
assert translate(0x1010, table, write=True) == 3 * PAGE + 0x10
# @@ end
for bad in (lambda: translate(0x5000, table), lambda: translate(0x10, table, write=True)):
    try:
        bad()
        raise SystemExit("must fail")
    except SegmentationFault:
        pass


# @@ replace
def faults_lru(pages, frames):
    ram, faults = OrderedDict(), 0
    for p in pages:
        if p in ram:
            ram.move_to_end(p)                      # used just now
            continue
        faults += 1
        if len(ram) == frames:
            ram.popitem(last=False)                 # not used for the longest time
        ram[p] = True
    return faults


def faults_fifo(pages, frames):
    ram, order, faults = set(), deque(), 0
    for p in pages:
        if p in ram:
            continue
        faults += 1
        if len(ram) == frames:
            ram.remove(order.popleft())             # in RAM for the longest time
        ram.add(p)
        order.append(p)
    return faults
# @@ end


# @@ belady
pages = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
assert (faults_fifo(pages, 3), faults_fifo(pages, 4)) == (9, 10)    # more memory, more faults!
assert (faults_lru(pages, 3), faults_lru(pages, 4)) == (10, 8)

loop = list(range(5)) * 100                         # working set of 5 pages
assert faults_lru(loop, 5) == 5                     # fits: only the first round loads
assert faults_lru(loop, 4) == 500                   # one frame too few: every access is a fault
# @@ end
assert 1536 * 4096 == 6 * 2 ** 20 and 1536 * 2 * 2 ** 20 == 3 * 2 ** 30
print("all checks passed")
