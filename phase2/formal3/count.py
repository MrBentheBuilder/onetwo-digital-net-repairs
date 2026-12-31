import sys
import os;os.chdir('..');sys.path.insert(0,'.')
from minimum import *
from lift import extend
m,p,w=list(systems())[-1]
for i in range(692):T[i]=extend(i,38)
for m in range(34,39):
 for i in range(346):p[i].update(group(2*i,m,2))
B,C,N=split(p,w)
# Independently count paths to final residual zero in a bit-by-bit trellis.
def multiplicity(E):
 _,R=span(E)
 if not R:return 0,1
 starts={length(x):x for x in R}
 dp=np.array([0],np.int32);ways=np.array([1],np.uint64);active=[]
 for i in range(min(starts),max(e.bit_length()-1 for e in R)):
  if i in starts:
   x=starts[i];active.append(x)
   dp=np.concatenate((dp,np.full_like(dp,100000))[::1-(x%2)*2])
   ways=np.concatenate((ways,np.zeros_like(ways))[::1-(x%2)*2])
  y=sum(((x>>(i+1))&1)<<j for j,x in enumerate(active))
  alt=np.arange(len(dp),dtype=np.int32)^y
  g=dp[alt]+1
  ways=np.minimum(np.uint64(2**63-1),ways*(dp<=g)+ways[alt]*(g<=dp))
  dp=np.minimum(dp,g)
  j=next((a for a,x in enumerate(active) if x.bit_length()==i+2),None)
  if j!=None:
   active.pop(j)
   dp=dp.reshape(-1,2,1<<j)[:,0,:].ravel()
   ways=ways.reshape(-1,2,1<<j)[:,0,:].ravel()
 assert len(dp)==1 and 0<ways[0]<2**63-1
 return int(dp[0]),int(ways[0])
total=0;count=1;out=[]
for a,b,E in B:
 cost,n=multiplicity(E);total+=cost;count*=n;out.append([a,b,cost,n])
print(total,count,len(out))
assert total==1202
Path('formal3/counts.json').write_text(json.dumps([total,count,out]))

