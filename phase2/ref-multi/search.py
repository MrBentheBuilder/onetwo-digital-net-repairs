"""Find power-of-two prefix preserving relative transformations on the path."""
import re, hashlib, json, itertools
from pathlib import Path
assert __debug__
folder=Path(__file__).resolve().parent
data=(folder/'../../raw/ot').read_bytes()
assert hashlib.sha256(data).hexdigest()=='6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51'
words=[int(x,16) for x in re.findall(rb'0x[0-9a-fA-F]{8}',data)]
assert len(words)==692*52
G=[[sum(((words[52*d+c]>>(31-r))&1)<<c for c in range(16)) for r in range(16)] for d in range(692)]
assert all((x&-x)==1<<r for g in G for r,x in enumerate(g))
def parts():
 for a,b,c in itertools.combinations(range(15),3):
  yield a,b-a-1,c-b-1,14-c
def app(x,v):
 for j,m in enumerate(v,16-len(v)):
  x^=((x&m).bit_count()&1)<<j
 return x
def mul(v,u): # v * u as column masks for each of the trailing columns
 n=max(len(v),len(u))
 v=[0]*(n-len(v))+v
 u=[0]*(n-len(u))+u
 return [x^y^xor(z for k,z in enumerate(v,16-n) if (y>>k)&1) for x,y in zip(v,u)]
def xor(it):
 x=0
 for t in it:x^=t
 return x
def requirements(i,cut):
 # Nonzero left-kernel dependencies of stacks truncated through column cut.
 # Each dependency gives xor x (combined output), y (right block alone).
 req=set()
 for a,b,c,d in parts():
  basis={}
  deps=[(0,0)]
  for g,r in ((0,a),(1,b),(2,c),(3,d)):
   for x in G[2*i+g][:r]:
    y=x if g>=2 else 0
    while x&((1<<cut)-1):
     key=x&-x
     if key not in basis:
      basis[key]=x,y
      break
     z,h=basis[key]; x^=z;y^=h
    else:
     deps+= [(x^z,y^h) for z,h in deps]
  if len(deps)>1<<(16-cut):return None
  req.update(deps[1:])
 return sorted(req)
def last(req):
 piv={}
 for x,y in req:
  if x&32767:continue
  eq=(y&32767)*2+1-(x>>15)
  while eq>1:
   j=eq.bit_length()-1
   if j not in piv:
    piv[j]=eq
    break
   eq^=piv[j]
  else:
   if eq:return None
 u=1
 for j,eq in sorted(piv.items()):
  if (u&eq).bit_count()&1:u|=1<<j
 return u>>1

