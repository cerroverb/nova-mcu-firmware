"""Places each function of the built image (Odin sources) in the Nova key: walks both in address order and, for
every built function, picks the key offset ahead of the cursor where most of its halfwords are equal, BL pairs
and literal words not counted. Prints key address, built size, score and name.
Usage: python3 -I align.py BUILT.bin KEY.bin BUILT.axf"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elfsyms import read_object  # noqa: E402

BASE = 0x08002800
WINDOW = 20000

built, key = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read()
_, _, symbols = read_object(sys.argv[3])
functions = sorted({(s['value'] & ~1, s['size'], s['name']) for s in symbols if s['kind'] == 2 and s['name']})


def code_mask(blob, start, size):
    """Halfword indexes that hold opcodes, not BL immediates; a halfword starting a BL pair counts as an opcode."""
    keep, at = [], 0
    while at + 2 <= size:
        high, = struct.unpack_from('<H', blob, start + at)
        if high >> 11 == 0x1e and at + 4 <= size:
            keep.append(at)
            at += 4
            continue
        keep.append(at)
        at += 2
    return keep


def score(b_start, k_start, size, keep):
    if k_start + size > len(key):
        return 0
    same = sum(built[b_start + a:b_start + a + 2] == key[k_start + a:k_start + a + 2] for a in keep)
    return same / max(len(keep), 1)


cursor = 0
for addr, size, name in functions:
    b_start = addr - BASE
    keep = code_mask(built, b_start, size)
    best = max(((score(b_start, k, size, keep), k) for k in range(cursor, min(cursor + WINDOW, len(key) - 1), 2)),
               default=(0, cursor))
    if best[0] >= 0.6 and size >= 16:
        cursor = best[1] + size
    print(f'{BASE + best[1]:08x} {size:5d} {best[0]:.2f} {BASE + b_start:08x} {name}')
