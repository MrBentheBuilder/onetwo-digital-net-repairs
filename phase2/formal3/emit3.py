import json,hashlib,re
from pathlib import Path
ot=Path('../../raw/ot').read_bytes()
assert hashlib.sha256(ot).hexdigest()=='6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51'
X=[int(w,16)>>16 for j,w in enumerate(re.findall(rb'0x[0-9a-fA-F]{8}',ot)) if j%52<16]
assert len(X)==692*16
def read(k):return json.loads(Path('../'+k+'.json').read_text())
out='import Direct\nopen Direct Opt\nnamespace Trial\n'
for key,data in [('raw',X),('single',read('bestcommon')['coefficients'])]+[(name+c,list(L)) for name in ('pairs','flips') for c,L in zip(('A','B'),zip(*read('ref-multi/'+name)['masks']))]:
 out+='def '+key+' : Tab := vec "'+' '.join(map(str,data))+'"\n'
Path('Data.lean').write_text(out+'end Trial\n')
