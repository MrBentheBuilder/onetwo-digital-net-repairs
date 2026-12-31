"""Independent fixed-column system. Variables are flips, 15 per dimension. RHS is bit zero."""
import re,hashlib,json,itertools,collections,time
from pathlib import Path
assert __debug__
raw=Path('../raw/ot').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51'
D=[int(v,16) for v in re.findall(rb'0x[0-9A-Fa-f]{8}',raw)]
assert len(D)==692*52
T=[[sum((D[52*i+c]>>(31-r)&1)<<c for c in range(52))for r in range(32)] for i in range(692)]
assert all(x&-x==1<<r for g in T for r,x in enumerate(g))
def parts(k,s):
 for z in itertools.combinations(range(k+s-1),s-1):
  t=(-1,)+z+(k+s-1,)
  yield [y-x-1 for x,y in zip(t,t[1:])]
def group(i,m,s):
 # Keep all columns except #16. Carry both the original bit and sensitivity to each editable bit.
 E={}
 for a in parts(m-(1 if s==2 else 4),s):
  basis={};n=0
  for j,d in enumerate(a):
   for r in range(d):
    row=T[i+j][r];x=row&((1<<m)-1)^ (row&32768)
    v=((row>>15)&1)|((2<<(15*j+r)) if r<15 else 0)
    while x:
     p=x.bit_length()
     if p not in basis:basis[p]=x,v;break
     y,w=basis[p];x^=y;v^=w
    else:
     n+=1;assert n==1
     e=v^1
     if e:E[((e>>1)<<(15*i+1))|(e&1)]=(i+1,m,a)
     if s==2:assert not e&1
 return E
def systems():
 w=[group(i,16,4) for i in range(0,690,2)]
 p=[{} for i in range(346)]
 for m in range(16,34):
  for i,v in enumerate(p):v.update(group(2*i,m,2))
  yield m,p,w
def pivots(eqs):
 B={}
 for x in eqs:
  while x>1:
   j=length(x)+1
   if j not in B:B[j]=x;break
   x^=B[j]
  else:
   if x:return None
 return B
def trace(E):
 A=list(E);B={}
 for k,x in enumerate(A):
  z=1<<k
  while x>1:
   j=x.bit_length()
   if j not in B:B[j]=x,z;break
   y,q=B[j];x^=y;z^=q
  else:
   if x:
    return [E[a] for j,a in enumerate(A)if z>>j&1]
 raise AssertionError('feasible')
def span(E):
 B=pivots(E);assert B is not None
 R={}
 for j in sorted(B,reverse=True):
  x=B[j]
  while x.bit_length() in R:x^=R[x.bit_length()]
  R[x.bit_length()]=x
 return sorted(((x&~1)&-(x&~1)).bit_length()-2 for x in R.values()),list(R.values())
def split(p,w):
 # Greedy maximum. Each rejection exhibits a disjoint interval requiring at least one missing edge.
 a=0;E=dict(p[0]);blocks=[];cert=[];indiv=[]
 for i,v in enumerate(w):
  G=E|v|p[i+1]
  if pivots(G) is None:
   if pivots(p[i]|v|p[i+1]) is None:indiv.append(i)
   L=i;g=p[i]|v|p[i+1]
   while pivots(g)!=None:
    L-=1;assert L>=a;g.update(p[L]);g.update(w[L])
   cert.append([L,i,trace(g)])
   blocks.append((a,i,E));a=i+1;E=dict(p[a])
  else:E=G
 blocks.append((a,345,E))
 return blocks,cert,indiv
def length(x):return ((x&~1)&-(x&~1)).bit_length()-2
def width(E):
 _,R=span(E);e=collections.Counter()
 for x in R:e[length(x)]+=1;e[x.bit_length()-2]-=1
 return max(itertools.accumulate(e[k]for k in sorted(e)),default=0)
def greedy(E):
 b=pivots(E);v=1
 for j in sorted(b,reverse=True):
  if (b[j]&v).bit_count()%2:v|=1<<j
 return v>>1
if __name__=='__main__':
 for m,p,w in systems():
  B,C,N=split(p,w)
  widths=[width(e)for a,b,e in B]
  v=sum(greedy(e)for a,b,e in B)
  assert all(not((x&((v<<1)|1)).bit_count()%2)for a,b,e in B for x in e)
  print(m,'best',345-len(C),'nonlocal',len(C)-len(N),'rank30',sum(len(pivots(g))==30 for g in p),'max width',max(widths),'sum2^w',sum(1<<f for f in widths),'flips',v.bit_count(),flush=True)
  Path(f'span{m}.json').write_text(json.dumps(dict(conflicts=C,patch=hex(v),individual=N)))

