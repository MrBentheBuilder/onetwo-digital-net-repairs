"""Independent check of witnesses and the 61 disjoint obstructions. Standard Python only."""
import json,hashlib,itertools
from pathlib import Path
assert __debug__
base=Path(__file__).resolve().parent
data=(base/'../../raw/ot').read_bytes()
assert hashlib.sha256(data).hexdigest()=='6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51'
O=[[int(t,16) for t in line.split('{')[1].split('}')[0].split(',') if t.strip()] for line in data.decode().splitlines() if '0x' in line]
assert len(O)==692 and all(len(g)==52 and all(x&-x==1<<(31-c) for c,x in enumerate(g[:16])) for g in O)
def rank(v):
 b={}
 for x in v:
  while x:
   j=x.bit_length()
   if j not in b:b[j]=x;break
   x^=b[j]
 return len(b)
def rows(O):
 return [[sum((col>>(31-r)&1)<<j for j,col in enumerate(g[:16])) for r in range(12)] for g in O]
def stacks(G,i):
 A,B,C,D=G[i:i+4]
 for a in range(13):
  for b in range(13-a):
   for c in range(13-a-b):
    yield A[:a]+B[:b],C[:c]+D[:12-a-b-c]
def impossible(i):
 # Solve for the relative right-pair mask in column 16. Bit 15 is the RHS.
 equations=[]
 for l,r in stacks(original,i):
  basis={}
  for j,x in enumerate(l+r):
   eq=(x>>15)<<15
   if j>=len(l):eq|=x&32767
   x&=32767
   while x:
    p=x.bit_length()
    if p not in basis:basis[p]=(x,eq);break
    u,v=basis[p];x^=u;eq^=v
   else:equations.append(eq^32768)
  if len(basis)<11:return True
 return rank(equations)>rank([x&32767 for x in equations])
original=rows(O)
bad=[i+1 for i in range(0,690,2) if impossible(i)]
matching=json.loads((base/'matching.json').read_text())
assert len(bad)==79 and len(matching)==61 and set(matching)<=set(bad)
assert all(y>=x+4 for x,y in zip(matching,matching[1:]))
print('79 single-column obstructions, 61 vertex-disjoint')
for name,n,cost in [('pairs',61,170),('flips',63,166),('six',61,216),('pairs-tight',61,170),('flips-tight',63,166)]:
 f=json.loads((base/f'{name}.json').read_text())
 U=f['masks']
 assert len(U)==346 and all(0<=x<(64 if name=='six' else 16384) and 0<=y<32768 for x,y in U)
 assert f['pairs_changed15']==n==sum(bool(x) for x,y in U)
 P=[g[:] for g in O]
 patch=[]
 for d,g in enumerate(O):
  for j,m in enumerate(U[d//2],14):
   for k in range(j):
    if (m>>k)&1:P[d][j]^=g[k]
   patch.extend([d+1,j+1,r+1] for r in range(j) if ((P[d][j]^g[j])>>(31-r))&1)
 assert patch==f['flips'] and f['flips15']==cost==sum(j==15 for d,j,r in patch)
 assert f['flips16']==len(patch)-cost
 G=rows(P)
 count=0
 for i in range(0,690,2):
  for l,r in stacks(G,i):
   assert rank(l+r)==12,(name,i)
   count+=1
 assert count==345*455
 print(name,n,'pairs changed early,',cost,'early flips,',f['flips16'],'late flips,',count,'full ranks')
