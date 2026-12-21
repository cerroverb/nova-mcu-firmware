"""fdiff.py NAME KEYADDR [KEYSIZE]: side by side Thumb disassembly of built function NAME (from nova.axf) and the
key bytes at KEYADDR, branch targets and PC-relative offsets left out of the comparison mark."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elfsyms import read_object
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
BASE = 0x08002800
here = os.path.dirname(os.path.abspath(__file__))
built = open(os.path.join(here, 'nova.bin'), 'rb').read()
key = open(os.environ.get('STOCK_FIRMWARE', '/opt/nova-mcu-answer-key/mcuapp_firmware.bin'), 'rb').read()
_, _, syms = read_object(os.path.join(here, 'nova.axf'))
sym = next(s for s in syms if s['name'] == sys.argv[1] and s['kind'] == 2)
b, bs = sym['value'] & ~1, sym['size']
k = int(sys.argv[2], 16)
ks = int(sys.argv[3]) if len(sys.argv) > 3 else bs
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
def lines(blob, a, n):
    return [f'{i.address:08x} {i.mnemonic:6s} {i.op_str}' for i in md.disasm(blob[a - BASE:a - BASE + n], a)]
def core(l):
    m, _, ops = l[9:].partition(' ')
    return m if m.startswith('b') and m not in ('bic', 'bics', 'bx') else (m + ops.split(',')[0] if '[pc' in ops else l[9:])
L, R = lines(built, b, bs), lines(key, k, ks)
for i in range(max(len(L), len(R))):
    l = L[i] if i < len(L) else ''
    r = R[i] if i < len(R) else ''
    mark = ' ' if l and r and core(l) == core(r) else '*'
    print(f'{mark} {l:44s} | {r}')
