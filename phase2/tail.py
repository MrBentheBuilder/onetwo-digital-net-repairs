from lift import *
_,p,w=list(systems())[-1]
for i in [280,281]:T[i]=extend(i,38)
F=json.load(open('best33.json'));base=int(F['patch'],16)
for m in range(34,39):
 p[140].update(group(280,m,2))
 v=trellis(p[140]|p[141]|w[140],140,141)[0]
 x=base&~(((1<<60)-1)<<(30*140)) | v
 assert all(not (z&(2*x+1)).bit_count()%2 for a in p for z in a)
 for i in range(0,692,2):
  if i!=280:getU(i,x)
 f=dict(F,m=m,weight=x.bit_count(),patch=hex(x),flips=[[i//15+1,i%15] for i in range(692*15)if x>>i&1])
 f['blocks']=[[a,b,v.bit_count() if a==140 else c]for a,b,c in F['blocks']]
 Path('best'+str(m)+'.json').write_text(json.dumps(f))
 print(m,len(pivots(p[140])),x.bit_count())
