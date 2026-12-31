from repair import *
def common(i):
 # Eliminate 15 coefficients in C_left u, C_right u out of local equations. Require flip=(C_left u,C_right u).
 B={}
 for d in range(i,i+2):
  for r in reversed(range(15)):
   x=T[d][r]&32767;v=2<<(d*15+r)
   while x:
    bit=x&-x
    if bit not in B:B[bit]=x,v;break
    y,w=B[bit];x^=y;v^=w
   else:yield v
def getU(i,v):
 u=0
 for r in reversed(range(15)):
  u|=(((v>>(i*15+r))^(T[i][r]&u).bit_count())&1)<<r
 for d in [i,i+1]:
  assert all(((v>>(d*15+r))^(T[d][r]&u).bit_count())%2==0 for r in range(15))
 return u
def common_system():
 return [dict.fromkeys(common(i)) for i in range(0,692,2)]
if __name__=='__main__':
 p=common_system()
 for m,g,w in systems():
  assert all(len(pivots(x|y))==15 for x,y in zip(p,g))
 print('exceptions',[(2*i+1,len(pivots(y)))for i,y in enumerate(g)if len(pivots(y))!=15])
 B,C,N=split(p,w)
 v=sum(greedy(e)for a,b,e in B)
 u=[getU(i,v)for i in range(0,692,2)]
 print('all',345-len(C),len(N),[i for i in N if i not in json.loads(Path('span33.json').read_text())['individual']],v.bit_count())
 print('width',max(width(e)for a,b,e in B))
 Path('infinite.json').write_text(json.dumps(dict(coefficients=u,patch=hex(v),individual=N)))
