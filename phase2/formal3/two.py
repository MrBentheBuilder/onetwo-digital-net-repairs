"""Independent two-column audit. Enumerate every relative first mask, solve the second.
Use only the published data. Numba accelerates 5.65 million tiny eliminations."""
from pathlib import Path
import json,hashlib
import numpy as np
from numba import njit
assert __debug__
data=Path('../../raw/ot').read_bytes()
assert hashlib.sha256(data).hexdigest()=='6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51'
T=[[int(x,16)>>16 for x in r.split('{')[-1].split('}')[0].split(',') if x.strip()][:16]for r in data.decode().splitlines()if '0x'in r]
assert len(T)==692
def requirements(i):
 # Transpose each 12-row sample stack directly from direction columns.
 conditions=set()
 for a in range(13):
  for b in range(13-a):
   for c in range(13-a-b):
    d=12-a-b-c
    L=[((x>>(16-a))<<b)|(y>>(16-b)) for x,y in zip(T[i],T[i+1])]
    R=[((x>>(16-c))<<d)|(y>>(16-d)) for x,y in zip(T[i+2],T[i+3])]
    V=[(x<<(c+d))|y for x,y in zip(L,R)]
    bs={}
    for x in V[:14]:
     while x:
      p=x&-x
      if p not in bs:bs[p]=x;break
      x^=bs[p]
    assert len(bs)>=10
    for h in range(1,1<<(12-len(bs))):
     v=0;j=0
     for q in reversed(range(12)):
      if 1<<q in bs:t=(bs[1<<q]&v).bit_count()%2
      else:t=h>>j&1;j+=1
      v|=t<<q
     assert v and all(not (x&v).bit_count()%2 for x in V[:14])
     y=sum(((x&v).bit_count()%2)<<k for k,x in enumerate(R[:15]))
     conditions.add((y,(V[14]&v).bit_count()%2,1-(V[15]&v).bit_count()%2))
 return np.array(sorted(conditions),dtype=np.int64).reshape(-1,3)
@njit
def legal(E,P):
 r=np.ones(16384,dtype=np.bool_)
 for t in range(16384):
  piv=np.zeros(15,dtype=np.int64)
  for z in range(len(E)):
   y=E[z,0]
   if P[y&t]==E[z,1]:
    w=y*2+E[z,2]
    for k in range(15):
     if w&(2<<k):
      if piv[k]:w^=piv[k]
      else:piv[k]=w;break
    if w==1:r[t]=False;break
 return r
@njit
def advance(dp,cost,possible):
 idx=np.argsort(dp)
 result=np.empty_like(dp)
 for i in range(len(dp)):
  result[i]=10**8
  for k in idx:
   if possible[i^k]:
    result[i]=dp[k]+cost[i];break
 return result
def weights(i):
 vals=np.array([0])
 for x,y in zip(T[i][:14],T[i+1][:14]):vals=np.concatenate((vals,vals^((x<<16)|y)))
 return np.bitwise_count(vals).astype(np.int64)
P=np.array([i.bit_count()%2 for i in range(16384)],dtype=np.int64)
d=weights(0)
beta=d*347+(d>0);alpha=d+(d>0)*10000
bad=[];A=[];B=[]
for i in range(345):
 ok=legal(requirements(i*2),P)
 if not ok[0]:bad.append(2*i+1)
 c=weights(i*2+2)
 alpha=advance(alpha,c+(c>0)*10000,ok)
 beta=advance(beta,c*347+(c>0),ok)
 A.append(int(min(alpha)));B.append(int(min(beta)))
assert (len(bad),A[-1],B[-1])==(79,610170,57665)
print(len(bad),divmod(A[-1],10000),divmod(B[-1],347))
Path('two-costs.json').write_text(json.dumps([bad,A,B]))
