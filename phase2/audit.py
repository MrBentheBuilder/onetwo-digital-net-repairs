"""Independent verification from upstream direction numbers only. No imports from search.
Equations use bit 0 as RHS, low projection row at bit 1. Column orthogonal
complements give constraints on flips. All trajectory assignments and all
exclusion labels are checked. The cost checker runs in reverse bit order."""
import hashlib,json,itertools,sys
from pathlib import Path
import numpy as np
assert __debug__
data=Path('../raw/ot').read_bytes()
assert hashlib.sha256(data).hexdigest()=='6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51'
O=[[int(t.strip(),16)for t in line.split('{')[1].split('}')[0].split(',') if t.strip()]for line in data.decode().splitlines() if '0x'in line]
assert len(O)==692 and all(len(c)==52 for c in O)
init=Path('../raw/init').read_bytes()
assert hashlib.sha256(init).hexdigest()=='3a0ce0f9eca917df771f457613825e5ae9019f70a496f3d3c43131735b062483'
# Independent recurrence on 52-bit aligned directions, cross-check every upstream word.
for i,line in enumerate(init.decode().splitlines()[2:],1):
 if not line.strip():continue
 j,d,p,*v=map(int,line.split());assert i==j and d==len(v)
 c=[x<<(51-r)for r,x in enumerate(v)]
 while len(c)<52:
  h=c[-d]^(c[-d]>>d)
  for a in range(d-1):
   if p>>a&1:h^=c[-d+1+a]
  c.append(h)
 assert [x>>20 for x in c]==O[i]
 O[i]=c
assert i==691
assert O[0]==[1<<(31-j) if j<32 else 0 for j in range(52)]
O[0]=[1<<(51-j) for j in range(52)]
def chunks(a):
 while a:
  b=a&-a;yield b.bit_length()-1;a-=b
def forms(n,s):
 if s==2:
  for i in range(n+1):yield (i,n-i)
 else:
  for a in range(n+1):
   for b in range(n-a+1):
    for c in range(n-a-b+1):yield a,b,c,n-a-b-c
def derive(i,m,a):
 k=sum(a);basis={}
 for j in range(m):
  if j==15:continue
  x=0
  for l,d in enumerate(a):x=x<<d|O[i+l][j]>>(52-d)
  while x:
   t=x&-x
   if t not in basis:basis[t]=x;break
   x^=basis[t]
 if len(basis)==k:return None
 assert len(basis)==k-1
 u=0
 for h in reversed(range(k)):
  if (1<<h) not in basis or (u&basis[1<<h]).bit_count()&1:u|=1<<h
 assert u and all((x&u).bit_count()%2==0 for x in basis.values())
 sel=[(l,r)for l,d in enumerate(a) for r in range(d)]
 v=1
 for j in chunks(u):
  l,r=sel[-1-j]
  v^=(O[i+l][15]>>(51-r))&1
  if r<15:v^=2<<(15*(i+l)+r)
 return v
def collect(i,s,m):
 out={}
 for a in forms(m-(1 if s==2 else 4),s):
  e=derive(i,m,a)
  if e is not None:
   if s==2:assert e&1==0
   out[(i+1,m,a)]=e
 return out
def valid(E,v):return all((x&v).bit_count()%2==0 for x in E.values())
def getpatch(label):
 f=json.loads(Path(f'best{label}.json').read_text())
 x=int(f['patch'],16)
 assert x.bit_length()<=10380 and x.bit_count()==len(f['flips'])==f['weight']
 assert list(chunks(x))==[(i-1)*15+r for i,r in f['flips']]
 return f,x*2+1
def reverse_cost(eqs):
 # Reduce checks in order of decreasing last position, then reduce their starts.
 high={}
 for z in sorted(eqs,reverse=True):
  while z>1:
   k=z.bit_length()
   if k not in high:high[k]=z;break
   z^=high[k]
  else:assert z==0
 low={}
 for k in sorted(high):
  z=high[k]
  while True:
   t=(z&~1)&-(z&~1)
   assert t
   if t not in low:low[t]=z;break
   z^=low[t]
 if not low:return 0
 end={z.bit_length()-1:z for z in low.values()}
 active=[];cost=np.array([0],dtype=np.int32)
 for i in range(max(end),0,-1):
  if i in end:
   z=end[i];active.append(z)
   inf=np.full_like(cost,1<<25)
   cost=np.concatenate((inf,cost) if z&1 else (cost,inf))
  x=sum(1<<t for t,z in enumerate(active)if z>>i&1)
  if x:
   # Forward relaxation of both arcs, then discard states violating a completed check.
   cost=np.minimum(cost,1+cost[np.arange(len(cost),dtype=np.int32)^x])
  if 1<<i in low:
   k=active.index(low[1<<i]);active.pop(k)
   cost=cost.reshape((-1,2,1<<k))[:,0,:].flatten()
 assert not active and len(cost)==1 and cost[0]<1<<25
 return int(cost[0])
def verifycost(w,p,f):
 stops=[0]+[(i+1)//2 for i in f['starts_excluded']]+[346]
 total=0
 for a,b in zip(stops,stops[1:]):
  E={x for g in p[a:b]+w[a:b-1] for x in g.values() if x}
  assert all((x>>1)%(1<<(a*30))==0 and x.bit_length()<=b*30+1 for x in E)
  E=[((x>>1)>>(30*a))*2+(x&1) for x in E]
  total+=reverse_cost(E)
 assert total==f['weight']
 return total
def eval_patch(m,label,p,w,cert):
 f,v=getpatch(label)
 if label!='common':assert f['m']==m
 assert all(valid(d,v) for d in p)
 bad=[2*j+1 for j,g in enumerate(w)if not valid(g,v)]
 assert bad==f['starts_excluded']==[2*l+1 for l,r,rows in cert if r==l] and len(bad)==len(cert)==345-f['success']
 for l,r,rows in cert:
  s=0
  for i,h,a in rows:
   assert h<=m and ((len(a)==4 and h==16 and i==2*l+1)or (len(a)==2 and i in (2*l+1,2*l+3)))
   s^=(w if len(a)==4 else p)[(i-1)//2][(i,h,tuple(a))]
  assert s==1
 print(label,'verified maximum',345-len(bad),'minimum',verifycost(w,p,f),flush=True)
if __name__=='__main__':
 w=[collect(i,4,16) for i in range(0,690,2)];p=[{}for _ in range(346)]
 assert [2*j+1 for j,e in enumerate(w)if valid(e,1)]==[1,7,31,49,67,195,225,243,373]
 path=[]
 for m in range(16,34):
  for i in range(346):p[i].update(collect(2*i,2,m))
  if m==16:
   small={x for e in p[:16]+[w[j]for j in range(15) if 2*j+1 not in [11,13,17,19,25]] for x in e.values() if x}
   assert reverse_cost(small)==18
  s=json.loads(Path(f'span{m}.json').read_text())
  v=int(s['patch'],16)*2+1
  assert all(valid(d,v) for d in p)
  assert [i for i,g in enumerate(w)if not valid(g,v)]==s['individual']
  eval_patch(m,m,p,w,s['conflicts'])
  for l,r,rows in s['conflicts']:
   e=[(w if len(a)==4 else p)[(i-1)//2][(i,h,tuple(a))]for i,h,a in rows]
   path.append([m,2*l+1,[((x>>1)>>(30*l))*2+(x&1)for x in e]])
 for m in range(34,39):
  for i in range(346):p[i].update(collect(2*i,2,m))
  eval_patch(m,m,p,w,s['conflicts'])
 eval_patch(38,'common',p,w,s['conflicts'])
 f,v=getpatch('common')
 assert len(f['coefficients'])==346
 for i,row in enumerate(O):
  h=f['coefficients'][i//2];assert 0<=h<32768
  y=0
  for j in chunks(h):y^=row[j]
  assert y%(1<<37)==0
  assert all((v>>(15*i+1+r)&1)==(y>>(51-r)&1)for r in range(15))
 Path('xor.json').write_text(json.dumps(path))
 print('All independent checks passed including the common right action.',flush=True)


