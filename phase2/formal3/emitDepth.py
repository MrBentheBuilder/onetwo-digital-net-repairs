from pathlib import Path
import hashlib,json
raw=Path('../../raw/init').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='3a0ce0f9eca917df771f457613825e5ae9019f70a496f3d3c43131735b062483'
out=['import Data','namespace Trial']
v=[]
for line in raw.decode().splitlines()[2:]:
 if not line.strip():continue
 i,e,a,*init=map(int,line.split())
 assert len(init)==e and i==len(v)+1
 v.append(' '.join(map(str,[e,a]+init)))
out.append('def seeds : String := "'+';'.join(v)+'"')
for k in ['pairs','flips']:
 masks=json.loads(Path('../ref-multi/'+k+'-tight.json').read_text())['masks']
 out.append('def '+k+'T : Opt.Tab := Direct.vec "'+' '.join(str(b)for a,b in masks)+'"')
out.append('def matching : List Nat := '+Path('../ref-multi/matching.json').read_text())
out.append('end Trial')
Path('DepthData.lean').write_text('\n'.join(out)+'\n')
