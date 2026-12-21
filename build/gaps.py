"""From align.txt (key addr, size, score, built addr, name), lists anchors in built order and, between consecutive
anchors, the key byte gap against the built byte gap, so new or resized code shows up as a difference."""
import sys
rows = [l.split() for l in open(sys.argv[1])]
rows = [(int(k, 16), int(s), float(sc), int(b, 16), n) for k, s, sc, b, n in rows if int(s) > 0]
anchors = [r for r in rows if r[1] >= 16 and r[2] >= 0.6]
for a, b in zip(anchors, anchors[1:]):
    dk, db = b[0] - a[0], b[3] - a[3]
    if dk != db:
        print(f'{a[4]:32s} {a[0]:08x} -> {b[4]:32s} {b[0]:08x}  key {dk:5d} built {db:5d}  extra {dk - db:+d}')
