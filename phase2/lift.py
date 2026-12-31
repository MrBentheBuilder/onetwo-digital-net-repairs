from minimum import *
data=Path('../raw/init').read_bytes()
assert hashlib.sha256(data).hexdigest()=='3a0ce0f9eca917df771f457613825e5ae9019f70a496f3d3c43131735b062483'
init=data.decode().splitlines()
def extend(i,n):
 if not i:return [1<<k for k in range(n)]
 d,s,a,*v=map(int,init[i+1].split())
 assert i==d and s==len(v)
 for j in range(s,n):
  x=v[j-s]^(v[j-s]<<s)
  for t in range(1,s):
   if (a>>(s-1-t))&1:x^=v[j-t]<<t
  v.append(x)
 return [sum(((v[j]>>(j-r))&1)<<j for j in range(r,n)) for r in range(n)]
if __name__=='__main__':
 for i in range(692):
  t=extend(i,52)
  assert t[:32]==T[i],i
 print('matched all 692 x 52 columns, 32 rows')
 _,p,w=list(systems())[-1]
 for i in [280,281]:T[i]=extend(i,129)
 G=p[140]|p[141]|w[140]
 for m in range(34,130):
  g=group(280,m,2);G.update(g);p[140].update(g)
  rk=len(pivots(p[140]))
  v,k,n=trellis(G,140,141)
  if m<=40 or m%10==0 or rk==15:print(m,rk,v.bit_count(),flush=True)
  if rk==15:break
