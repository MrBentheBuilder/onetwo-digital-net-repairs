from common import *
import numpy as np
def trellis(E,lo,hi):
 # Minimal-span parity-check trellis. State holds outstanding right sides for open checks.
 L=15*2*lo;H=15*2*(hi+1)
 _,R=span(E);begin={length(x):x for x in R}
 assert len(begin)==len(R)
 live=[];dp=np.zeros(1,dtype=np.int32);log=[];work=0;peak=0
 for i in range(L,H):
  b=begin.get(i)
  k=len(live);rhs=(b&1)<<k if b else 0
  if b:live.append(b)
  mask=sum(((x>>(i+1))&1)<<j for j,x in enumerate(live))
  close=next((j for j,x in enumerate(live)if x.bit_length()==i+2),None)
  if close!=None:live.pop(close)
  n=len(live);peak=max(peak,n);work+=1<<n
  dst=np.arange(1<<n,dtype=np.int32)
  if close!=None:
   cut=1<<close;dst+=dst&-cut
  a=dst^rhs
  if b:
   # The value of the entering check determines the current flip.
   choose=a>>k;dp=dp[a^(choose*mask)]+choose
   log.append((close,rhs,mask,k,None))
  else:
   z=dp[a];o=dp[a^mask]+1
   log.append((close,rhs,mask,k,np.packbits(o<z,bitorder='little')))
   dp=np.minimum(z,o)
 assert not live
 s=v=0
 for j,(c,rhs,mask,k,pick) in reversed(list(enumerate(log))):
  t=s if c is None else s+(s&-(1<<c))
  t^=rhs
  h=(t>>k) if pick is None else int(pick[s>>3])>>(s%8)&1
  s=t^(h*mask);v|=h<<(L+j)
 assert s==0 and v.bit_count()==dp[0] and all((x&(1|v<<1)).bit_count()%2==0 for x in E)
 return v,peak,work
def minimize(m,p,w):
 B,C,N=split(p,w)
 assert len(N)==len(C)
 result=0;blocks=[];cnt=0;peak=0
 for a,b,e in B:
  v,k,n=trellis(e,a,b)
  blocks.append([a,b,v.bit_count()]);result|=v;cnt+=n;peak=max(peak,k)
 assert result.bit_count()==sum(x[2]for x in blocks)
 out=dict(m=m,success=345-len(C),weight=result.bit_count(),blocks=blocks,starts_excluded=[2*i+1 for i in N],patch=hex(result),flips=[[i//15+1,i%15]for i in range(692*15) if result>>i&1])
 if m=='common':out['coefficients']=[getU(i,result)for i in range(0,692,2)]
 Path(f'best{m}.json').write_text(json.dumps(out))
 print(m,out['success'],out['weight'],peak,cnt,flush=True)
if __name__=='__main__':
 print('depth maximum minimum_flips width states')
 for m,p,w in systems():
  if m in (16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33):minimize(m,p,w)
 minimize('common',common_system(),w)
