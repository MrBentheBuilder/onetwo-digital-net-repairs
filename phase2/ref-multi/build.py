from optimum import *
def witness(name,V,R):
 U=[[V[0],0]]
 for v,t,req in zip(V,V[1:],R):
  b=last((x^(((y&(t^v)).bit_count()&1)<<14),y) for x,y in req)
  assert b is not None
  u=mul([t^v,b],U[-1])
  assert u[0]==t
  U.append(u)
 patch=[]
 for d,g in enumerate(G):
  for j,m in enumerate(U[d//2],15):
   for r,x in enumerate(g,1):
    if (x&m).bit_count()&1:patch.append([d+1,j,r])
 result=dict(pairs_changed15=sum(bool(x) for x,y in U),flips15=sum(j==15 for d,j,r in patch),flips16=sum(j==16 for d,j,r in patch),masks=U,flips=patch)
 (folder/f'{name}.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
 print(name,result['pairs_changed15'],result['flips15'],result['flips16'])
if __name__=='__main__':
 R=[requirements(i,14) for i in range(345)]
 A=[allowed(r) for r in R]; C=[costs(i) for i in range(346)]
 disjoint=[]
 for i,a in enumerate(A):
  if not a[0] and (not disjoint or i>disjoint[-1]+1):disjoint.append(i)
 assert len(disjoint)==61
 (folder/'matching.json').write_text(json.dumps([2*i+1 for i in disjoint])+'\n')
 for name,D,target in [('pairs',[10000*(c>0)+c for c in C],610170),('flips',[347*c+(c>0) for c in C],57665),('six',[c[:64]*0+(c[:64]>0) for c in C],61)]:
  z,V=dp(A,D)
  assert z==target
  witness(name,V,R)
