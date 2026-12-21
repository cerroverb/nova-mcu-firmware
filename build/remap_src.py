"""Rewrites the Odin addresses in src/**/ledger.tsv and src/**/symbols.txt to Nova addresses (addrmap.txt,
addrmap-extra.txt; RAM by the shift rule found in addrmap.txt). Prints every address it cannot map."""
import glob
amap = {}
for path in ('addrmap.txt', 'addrmap-extra.txt'):
    for line in open(path):
        if line.strip() and not line.startswith('#'):
            a, b = line.split()[:2]
            amap[int(a, 16)] = int(b, 16)


def nova(a):
    thumb, a = a & 1, a & ~1
    if a in amap:
        return amap[a] | thumb
    if 0x20000000 <= a < 0x20000772:
        return a | thumb
    if 0x20000774 <= a < 0x20000910:
        return (a + 4) | thumb
    return None


for path in set(glob.glob('../src/**/symbols.txt', recursive=True)):
    out = []
    for line in open(path):
        f = line.split()
        if len(f) == 2 and not line.startswith('#'):
            n = nova(int(f[0], 16))
            if n is None:
                print(f'unmapped {path} {line.strip()}')
            else:
                line = f'{n:08x} {f[1]}\n'
        out.append(line)
    open(path, 'w').write(''.join(out))
for path in set(glob.glob('../src/**/ledger.tsv', recursive=True)):
    out = []
    for line in open(path):
        f = line.rstrip('\n').split('\t')
        if len(f) > 3 and not line.startswith('#'):
            n = nova(int(f[0], 16))
            if n is None:
                print(f'unmapped {path} {f[0]} {f[2]}')
            else:
                f[0] = f'{n:08x}'
            line = '\t'.join(f) + '\n'
        out.append(line)
    open(path, 'w').write(''.join(out))
