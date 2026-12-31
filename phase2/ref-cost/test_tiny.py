"""Tiny exhaustive test for incoming and outgoing edge indexing and multiplicity."""
from itertools import product
from random import Random
from verify_cost import basis, component, holds
rng=Random(734)
for case in range(100):
    ps=[]
    es=[]
    for i in range(3):
        frozen=[2<<j for j in range(4,30)]
        ps.append(basis(frozen+[rng.randrange(1,16)<<1 for _ in range(rng.randrange(4))]))
        if i:
            es.append(basis([((rng.randrange(16)<<30 | rng.randrange(16))<<1)
                             for _ in range(rng.randrange(5))]))
    sol=[rng.choice([k for k in range(16) if holds(k,p)]) for p in ps]
    for i,e in enumerate(es):
        x=sol[i] | sol[i+1]<<30
        es[i]=tuple(y|((x&(y>>1)).bit_count()%2) for y in e)
    costs=[sum(x.bit_count() for x in xs) for xs in product(range(16),repeat=3)
           if all(holds(x,p) for x,p in zip(xs,ps))
           and all(holds(xs[i]|xs[i+1]<<30,e) for i,e in enumerate(es))]
    assert component(tuple(ps),tuple(es),True)[:2]==(min(costs),costs.count(min(costs)))
    assert component(tuple(ps),tuple(es),False)[0]==min(costs)
print('PASS 100 random three-pair checks, 4096 assignments per check')
