from search import *
def null(req):
 piv={}
 deps=[]
 for j,(x,y) in enumerate(req):
  z=(y&32767)*2+1-(x>>15)
  u=1<<j
  while z>1:
   k=z.bit_length()
   if k not in piv:piv[k]=z,u;break
   w,v=piv[k]
   z^=w;u^=v
  else:deps.append((z,u))
 return deps
import numpy as np
def odd(y):
 a=0
 # Parity table for all 2^14 choices t simultaneously
 for r in range(14):
  b=a^(((1<<(1<<r))-1) if ((y>>r)&1) else 0)
  a|=b<<(1<<r)
 return a

def allowed(req):
 all_t=(1<<16384)-1
 active=[odd(y)^(0 if (x>>14)&1 else all_t) for x,y in req]
 sums=[(0,0)]
 for a,b in null(req):
  sums+=[(x^a,y^b) for x,y in sums]
 bad=0
 for a,b in sums:
  if not a:continue
  t=all_t
  while t and b:
   low=b&-b
   t&=active[low.bit_length()-1]
   b^=low
  bad|=t
 return np.unpackbits(np.frombuffer((all_t^bad).to_bytes(2048,'little'),dtype=np.uint8),bitorder='little').astype(bool)

def costs(i,n=14):
 u=np.arange(1<<n,dtype=np.uint16)
 z=0*u
 for g in G[2*i:2*i+2]:
  for y in g[:n]:
   z+=np.bitwise_count(u&y)&1
 return z.astype(np.int32)
def dp(A,C):
 u=np.arange(len(C[0]),dtype=np.int32)
 prev=C[0]
 P=[]
 for ok,c in zip(A,C[1:]):
  h=np.empty_like(u); rem=u
  for s in np.argsort(prev,kind='stable'):
   y=ok[rem^s]
   h[rem[y]]=s
   rem=rem[~y]
   if len(rem)==0:break
  assert not len(rem)
  prev=c+prev[h]
  P.append(h)
 best=int(np.argmin(prev))
 path=[best]
 for h in reversed(P):path.append(int(h[path[-1]]))
 return int(prev[best]),path[::-1]
