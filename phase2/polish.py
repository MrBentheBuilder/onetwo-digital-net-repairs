from minimum import *
import sys
sys.setrecursionlimit(30000)
for case in ['pairs','flips']:
 h=json.load(open('ref-multi/'+case+'.json'))
 A=[x for x,y in h['masks']]
 P=common_system()
 Z=[row[:] for row in T]
 for d,j,r in h['flips']:
  if j==15:T[d-1][r-1]^=16384
 W=[group(i,16,4)for i in range(0,690,2)]
 T[:]=[z[:] for z in Z]
 E={x for e in W+P for x in e}
 print(case,len(E),width(E),flush=True)
 v,k,n=trellis(E,0,345)
 B=[getU(2*i,v)for i in range(346)]
 patches=[e for e in h['flips']if e[1]==15]+[[i//15+1,16,1+i%15] for i in range(10380) if v>>i&1]
 patches.sort()
 h.update(masks=list(zip(A,B)),flips=patches,flips16=v.bit_count())
 for d,j,r in h['flips']:T[d-1][r-1]^=1<<(j-1)
 assert all(all(e&1==0 for e in group(i,16,4))for i in range(0,690,2))
 T[:]=[z[:] for z in Z]
 Path('ref-multi/'+case+'-tight.json').write_text(json.dumps(h))
 print(v.bit_count(),k,n,flush=True)

