from lift import *
if __name__=='__main__':
 m,p,w=list(systems())[-1]
 for i in [280,281]:T[i]=extend(i,38)
 for depth in range(34,39):p[140].update(group(280,depth,2))
 # A relaxation. Ignore new constraints on all pairs but number 141.
 minimize('lower38',p,w)
 assert len(pivots(p[140]))==15
 assert json.loads(Path('bestlower38.json').read_text())['weight']==json.loads(Path('bestcommon.json').read_text())['weight']==1202
 print('all-depth lower bound meets upper bound')
