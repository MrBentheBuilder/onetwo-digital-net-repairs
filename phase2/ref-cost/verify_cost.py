"""Independent minimum-edit check for the OneTwo table, Python >= 3.10."""
from pathlib import Path
import hashlib
from itertools import combinations
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
B = 1 << 30
T = 1 << 15

def source(name,digest):
    data = (ROOT/'raw'/name).read_bytes()
    if hashlib.sha256(data).hexdigest()!=digest:
        raise ValueError('Unexpected '+name)
    return data.decode().splitlines()

def directions():
    packed = source('ot','6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51')
    words = [[int(x,16) for x in re.findall(r'0x[0-9a-fA-F]+',line)]
             for line in packed if '0x' in line]
    init = source('init','3a0ce0f9eca917df771f457613825e5ae9019f70a496f3d3c43131735b062483')
    assert len(init)==693 and len(words)==692
    out = []
    for d,line in enumerate(init[1:]):
        index,s,a,*seeds = map(int,line.split('#')[0].split())
        assert d==index and len(seeds)==s
        if d==0:
            v = [1<<(51-j) for j in range(52)]
        else:
            v = [x<<(51-j) for j,x in enumerate(seeds)]
            while len(v)<52:
                nxt = v[-s] ^ (v[-s]>>s)
                for j in range(s-1):
                    if a >> j & 1:
                        nxt ^= v[j+1-s]
                v.append(nxt)
        assert [x>>20 for x in v]==words[d]
        assert all(x%(1<<(52-j))==1<<(51-j) for j,x in enumerate(v))
        out.append([sum(((x>>(51-r))&1)<<j for j,x in enumerate(v)) for r in range(38)])
    return out

def local(rows,d,m,sizes):
    # Encode rows by (fixed columns; change indicators; original column 16).
    # A zero fixed part reveals a relation. Last bit of equation stores RHS.
    n=15*len(sizes)
    pivots=[0]*m
    found=None
    for i,k in enumerate(sizes):
        for r in range(k):
            row=rows[d+i][r]
            fixed=(row & ((1<<m)-1)) & ~T
            v=(fixed<<(n+1)) | ((1<<(15*i+r+1)) if r<15 else 0) | int(bool(row&T))
            while v>>(n+1):
                p=v.bit_length()-n-2
                if not pivots[p]:
                    pivots[p]=v
                    break
                v ^= pivots[p]
            else:
                if found is not None:
                    return 1    # Nullity >=2.
                found=v^1
    return found or 0

def basis(eqs):
    # highest coefficient pivot. Singleton word 1 denotes contradiction.
    h={}
    for eq in eqs:
        while eq>1:
            k=eq.bit_length()
            if k not in h:
                h[k]=eq
                break
            eq ^= h[k]
        if eq==1:
            return (1,)
    return tuple(sorted(h.values()))

def move(eqs):
    return tuple(((x&~1)<<30)|(x&1) for x in eqs)

def windows(rows):
    parts=[(a,b-a-1,c-b-1,14-c) for a,b,c in combinations(range(15),3)]
    assert len(parts)==455 and all(sum(p)==12 for p in parts)
    return [basis(local(rows,d,16,p) for p in parts) for d in range(0,690,2)]

def pairs(rows,m):
    return [basis(local(rows,d,m,(j,m-1-j)) for j in range(m)) for d in range(0,692,2)]


from functools import cache
from math import prod
import json

def signature(col, equations):
    return sum(((x>>col)&1)<<j for j,x in enumerate(equations))

def kernel(left, internal, right, exhaustive):
    # Column elimination in the internal homogeneous equations, tagging
    # each basis vector with both incident edge signatures and its edit.
    seen={(0,0,0)}
    pivots={}
    free=[]
    for j in range(1,31):
        a=signature(j+30,left)
        b=signature(j,right)
        c=signature(j,internal)
        if not exhaustive and (a,b,c) in seen:
            continue  # An optimum needs at most one bit per identical column.
        seen.add((a,b,c))
        x=1<<(j-1)
        while c:
            k=c.bit_length()
            if k not in pivots:
                pivots[k]=(a,b,c,x)
                break
            aa,bb,cc,xx=pivots[k]
            a,b,c,x=a^aa,b^bb,c^cc,x^xx
        else:
            free.append((a,b,x))
    assert len(pivots)==len(internal)
    if exhaustive:
        assert len(free)==30-len(internal)
    return free

@cache
def component(pairs_here,edges_here,exhaustive):
    inf=100000
    costs=[0]
    ways=[1]
    visits=0
    left=()
    for pair,right in zip(pairs_here,edges_here+((),),strict=True):
        changes=kernel(left,pair,right,exhaustive)
        n=1<<len(changes)
        visits+=n
        new=[inf]*(1<<len(right))
        counts=[0]*len(new)
        a,b,x=0,signature(0,right),0
        for k in range(n):
            if k:
                aa,bb,xx=changes[(k&-k).bit_length()-1]
                a^=aa
                b^=bb
                x^=xx
            z=costs[a]+x.bit_count()
            if z<new[b]:
                new[b]=z
                counts[b]=ways[a]
            elif z==new[b]:
                counts[b]+=ways[a]
        costs,ways,left=new,counts,right
    assert len(costs)==1 and costs[0]<inf and ways[0]>0
    return costs[0],ways[0] if exhaustive else None,visits

def holds(x,eqs):
    return all((x & (y>>1)).bit_count()%2==(y&1) for y in eqs)

def compare_witness(name,rows,blocks,edges,bad,runs):
    data=json.loads((ROOT/'phase2'/('best'+name+'.json')).read_text())
    assert data['starts_excluded']==[2*i+1 for i in bad]
    assert data['success']==345-len(bad)
    assert data['blocks']==[run[:3] for run in runs]
    flips=data['flips']
    assert all(1<=d<=692 and 0<=r<15 for d,r in flips)
    x=sum(1<<(15*(d-1)+r) for d,r in flips)
    assert x==int(data['patch'],16)
    assert x.bit_count()==len(flips)==data['weight']==sum(run[2] for run in runs)
    assert all(holds(x>>(30*i),b) for i,b in enumerate(blocks))
    assert [i for i,e in enumerate(edges) if not holds(x>>(30*i),e)]==bad
    if name=='common':
        masks=data['coefficients']
        assert len(masks)==346 and all(0<=u<T for u in masks)
        for d,rs in enumerate(rows):
            delta=sum(((masks[d//2]&v).bit_count()%2)<<r for r,v in enumerate(rs))
            assert delta==((x>>(15*d))&(T-1))

def analyze(rows,check):
    edges=windows(rows)
    assert edges[0]==() and edges.count((1,))==49
    blocks=[()]*346
    results={}
    for m in range(16,39):
        blocks=[basis(old+new) for old,new in zip(blocks,pairs(rows,m),strict=True)]
        assert all(all(x%2==0 for x in b) for b in blocks)
        bad=[i for i,e in enumerate(edges) if basis(blocks[i]+move(blocks[i+1])+e)==(1,)]
        runs=[]
        start=0
        for end in bad+[345]:
            val,num,vis=component(tuple(blocks[start:end+1]),tuple(edges[start:end]),m>=37)
            runs.append([start,end,val,num,vis])
            start=end+1
        count=prod(run[3] for run in runs) if m>=37 else None
        edits=sum(run[2] for run in runs)
        print('H',m,'windows',345-len(bad),'edits',edits,'assignments',sum(run[4] for run in runs))
        results[m]=dict(success=345-len(bad),edits=edits,starts_excluded=[2*i+1 for i in bad],
                        ranks=list(map(len,blocks)),optimal_assignments=count,
                        runs=runs)
        if check:
            compare_witness(str(m),rows,blocks,edges,bad,runs)
        if m>=37:
            print('full optimizer count',count,'critical run',next(run for run in runs if run[0]==140))
            assert all(len(b)==(7 if i==0 else 14 if i==140 and m==37 else 15)
                       for i,b in enumerate(blocks))
    if check:
        compare_witness('common',rows,blocks,edges,bad,runs)
    return results

if __name__=='__main__':
    import sys
    if not __debug__:
        raise RuntimeError('Run without -O')
    report=analyze(directions(),'--compare' in sys.argv)
    Path(__file__).with_name('results.json').write_text(json.dumps(report,indent=1)+'\n')
