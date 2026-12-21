"""Builds the built-to-key address map: function starts from align.txt (manual corrections in align-fix.txt),
and data, rodata and function-pointer addresses from the literal words that same-code functions load."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elfsyms import read_object
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
from capstone.arm import ARM_OP_MEM, ARM_REG_PC
BASE = 0x08002800
built = open('nova.bin', 'rb').read()
key = open(os.environ.get('STOCK_FIRMWARE', '/opt/nova-mcu-answer-key/mcuapp_firmware.bin'), 'rb').read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
md.detail = True
pairs = {}
for line in open('align.txt'):
    k, s, sc, b, n = line.split()
    if float(sc) >= 0.6 and int(s) >= 16:
        pairs[n] = (int(b, 16), int(k, 16), int(s))
if os.path.exists('align-fix.txt'):
    _, _, syms = read_object('nova.axf')
    for line in open('align-fix.txt'):
        if line.strip() and not line.startswith('#'):
            n, k = line.split()[:2]
            s = next(x for x in syms if x['name'] == n and x['kind'] == 2)
            pairs[n] = (s['value'] & ~1, int(k, 16), s['size'])


def loads(blob, a, n):
    out = []
    for i in md.disasm(blob[a - BASE:a - BASE + n], a):
        if i.mnemonic == 'ldr' and len(i.operands) == 2 and i.operands[1].type == ARM_OP_MEM and i.operands[1].mem.base == ARM_REG_PC:
            at = ((i.address + 4) & ~3) + i.operands[1].mem.disp
            out.append(struct.unpack_from('<I', blob, at - BASE)[0] if BASE <= at < BASE + len(blob) else None)
        elif i.mnemonic == 'bl':
            out.append(('bl', i.operands[0].imm))
    return out


def shape(blob, a, n):
    out = []
    for i in md.disasm(blob[a - BASE:a - BASE + n], a):
        m = i.mnemonic
        out.append(m if m.startswith('b') and m not in ('bic', 'bics', 'bx') else (m + i.op_str.split(',')[0] if '[pc' in i.op_str else m + i.op_str))
    return out


amap, conflicts = {}, {}
for n, (b, k, s) in pairs.items():
    if shape(built, b, s) != shape(key, k, s):
        print(f'# differs {n}', file=sys.stderr)
        continue
    amap[b] = k
    lb, lk = loads(built, b, s), loads(key, k, s)
    if len(lb) != len(lk):
        continue
    for x, y in zip(lb, lk):
        if isinstance(x, tuple) != isinstance(y, tuple):
            continue
        if isinstance(x, tuple):
            x, y = x[1], y[1]
        if x is None or y is None or not (0x08002800 <= x < 0x08008000 or 0x20000000 <= x < 0x20002000):
            continue
        if amap.get(x, y) != y:
            conflicts.setdefault(x, set()).update({amap[x], y})
        amap.setdefault(x, y)
for x in sorted(amap):
    print(f'{x:08x} {amap[x]:08x}')
for x, ys in sorted(conflicts.items()):
    print(f'# conflict {x:08x} -> {" ".join(f"{y:08x}" for y in sorted(ys))}', file=sys.stderr)
