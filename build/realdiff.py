"""For each function in align.txt (score >= 0.6, size >= 8), compares built and key instructions with BL targets
and PC-relative load offsets ignored, and prints the functions whose code really differs."""
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
BASE = 0x08002800
built, key = open(sys.argv[2], 'rb').read(), open(sys.argv[3], 'rb').read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)


def norm(blob, addr, size):
    out = []
    for ins in md.disasm(blob[addr - BASE:addr - BASE + size], addr):
        if ins.mnemonic == 'bl':
            out.append('bl')
        elif ins.mnemonic.startswith('b') and ins.mnemonic not in ('bic', 'bics', 'bx', 'blx', 'bkpt'):
            out.append(ins.mnemonic)
        elif '[pc' in ins.op_str or ins.mnemonic == 'adr':
            out.append(ins.mnemonic + ' ' + ins.op_str.split(',')[0])
        else:
            out.append(ins.mnemonic + ' ' + ins.op_str)
    return out


for line in open(sys.argv[1]):
    k, s, sc, b, name = line.split()
    k, s, sc, b = int(k, 16), int(s), float(sc), int(b, 16)
    if s < 8 or sc < 0.6:
        continue
    nb, nk = norm(built, b, s), norm(key, k, s)
    if nb != nk:
        n = sum(x != y for x, y in zip(nb, nk))
        print(f'{name:32s} key {k:08x} built {b:08x} size {s:4d} differing {n} of {len(nb)}')
