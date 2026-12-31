"""Standalone verification of pair quality at *all* depths for OneTwo.

Run python -B pair_depth.py from any directory with assertions enabled.
The proof of reduction is in REPORT.md. No imports from the reviewed implementation.
"""
from pathlib import Path
from hashlib import sha256
import json, re
from itertools import combinations

if not __debug__:
    raise RuntimeError('Assertions must be enabled')

phase = Path(__file__).resolve().parents[1]
init = (phase.parent / 'raw' / 'init').read_bytes()
table = (phase.parent / 'raw' / 'ot').read_bytes()
assert sha256(init).hexdigest() == '3a0ce0f9eca917df771f457613825e5ae9019f70a496f3d3c43131735b062483'
assert sha256(table).hexdigest() == '6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51'
# The pseudo-entry stands for the identity sequence, i.e. polynomial x.
inputs = [(2, (1,))]
for row in init.decode().splitlines()[2:]:
    if not row.strip(): continue
    k, e, a, *v = map(int, row.split())
    assert k == len(inputs) and e == len(v) and 0 <= a < (1<<(e-1))
    assert all(z&1 and 0 < z < 1<<(i+1) for i,z in enumerate(v))
    inputs.append(((1<<e) | (a<<1) | 1, v))
assert len(inputs) == 692 and inputs[1] == (3,[1])
def product(f,g):
    ans = 0
    while g:
        if g&1: ans ^= f
        g >>= 1
        f <<= 1
    return ans
def indices(u):
    while u:
        j = u.bit_length()-1
        yield j
        u ^= 1<<j
def apply(columns,u):
    z = 0
    for i in indices(u): z ^= columns[i]
    return z
def generators(p,v):
    # Column j is C(x^j) with output bit 0 first. Impose C(p*x^j) = C(x^j)<<e.
    e = len(v)
    columns = [int(f'{u:0{i+1}b}'[::-1],2) for i,u in enumerate(v)]
    for j in range(80-e):
        columns.append((columns[j]<<e) ^ apply(columns,(p^(1<<e))<<j))
    assert all(c.bit_length()==i+1 for i,c in enumerate(columns))
    return columns
def transpose(cols):
    rows=[0]*len(cols)
    for j,v in enumerate(cols):
        for i in indices(v): rows[i] |= 1<<j
    return rows
def full_rank(rows,m):
    pivots={}
    for z in rows:
        z &= (1<<m)-1
        while z:
            h = z.bit_length()
            if h not in pivots:
                pivots[h]=z
                break
            z ^= pivots[h]
        else: return False
    return True
C = [generators(p,v) for p,v in inputs]
words = [int(w,16) for w in re.findall(rb'0x[0-9a-fA-F]+',table)]
assert len(words) == 692*52
assert [int(f'{z&0xffffffff:032b}'[::-1],2) for c in C for z in c[:52]]==words
print('Matched all',len(words),'packed words.',flush=True)
# Compare direct ranks at reduced depths with residual ranks after factoring.
tests = largest_m = 0
for i in range(0,692,2):
    p,q = inputs[i][0], inputs[i+1][0]
    e,d = p.bit_length()-1, q.bit_length()-1
    if i:
        assert d==2*e and q==product(p,p)^p^1 and e<=16
    else:
        assert (p,q)==(2,3)
    A,B = map(transpose,C[i:i+2])
    for a,h in enumerate((1,p,product(p,p)) if i else (1,)):
        H = transpose([apply(C[i+1],h<<j) & ((1<<d)-1) for j in range(e+d)])
        for r in range(e):
            for s in range(d):
                m = e*a+r+s+1
                assert full_rank(A[:e*a+r]+B[:s],m), (i,a,r,s)
                assert full_rank(A[:r]+H[:s],r+s+1), (i,a,r,s)
                tests += 1
                largest_m = max(largest_m,m)
print('All',tests,'reduced rank conditions passed twice. Maximum representative depth',largest_m,flush=True)
patch=json.loads((phase/'bestcommon.json').read_text())
coeff=patch['coefficients']
assert len(coeff)==346 and all(0<=u<32768 for u in coeff)
flips=[]
for i,c in enumerate(C):
    delta=apply(c,coeff[i//2])
    flips.extend((i+1,r) for r in indices(delta))
    c[15]^=delta
assert sorted(flips)==[tuple(x) for x in patch['flips']]
assert len(flips)==patch['weight']==1202
assert sum(1<<(15*(i-1)+r) for i,r in flips)==int(patch['patch'],16)
rows=[transpose(c) for c in C]
def good(i):
    for x,y,z in combinations(range(15),3):
        if not full_rank(rows[i][:x]+rows[i+1][:y-x-1]+rows[i+2][:z-y-1]+rows[i+3][:14-z],16):
            return False
    return True
failed=[i+1 for i in range(0,690,2) if not good(i)]
assert failed==patch['starts_excluded'] and len(failed)==79
print('Matched all 346 masks, 1202 flips and 266 successful windows.')
