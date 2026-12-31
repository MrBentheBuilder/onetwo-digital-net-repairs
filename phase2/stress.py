"""Brute force small systems to falsify the path rule and both edit algorithms."""
from minimum import trellis
from repair import pivots,split
from audit import reverse_cost
import random,itertools
random.seed(61984)
for t in range(700):
 n=random.randrange(1,11)
 E={random.randrange(1<<(n+1)) for _ in range(random.randrange(0,14))}
 feasible=[k.bit_count()for k in range(1<<n) if all((x&(2*k+1)).bit_count()%2==0 for x in E)]
 assert (pivots(E)!=None)==bool(feasible)
 if feasible:
  assert trellis(E,0,0)[0].bit_count()==reverse_cost(E-{0})==min(feasible)
# A random path with one Boolean variable per vertex, padded by empty edges.
# Include a constructed instance where both edges are locally feasible but jointly infeasible.
for t in range(400):
 n=random.randint(3,9)
 p=[{} for _ in range(346)]
 w=[{} for _ in range(345)]
 if not t:w[0]={4:1};w[1]={5:1}
 else:
  for j in range(n-1):
   for _ in range(random.randint(0,3)):w[j][(random.randint(1,3)<<(j+1))|random.randint(0,1)]=1
 B,C,N=split(p,w)
 exact=min(sum(any((x&(2*k+1)).bit_count()&1 for x in e)for e in w[:n-1])for k in range(1<<n))
 assert exact==len(C)
 if not t:assert not N and exact==1
print('700 parity systems and 400 paths verified by exhaustive enumeration')
