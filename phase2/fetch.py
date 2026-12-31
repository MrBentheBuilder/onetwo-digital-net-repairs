from pathlib import Path
import hashlib,urllib.request
base='https://raw.githubusercontent.com/liris-origami/OneTwoSobolSequences/163127a0c1731ffe2d43cd685067795c2689a308/sampler/'
Path('../raw').mkdir(exist_ok=True)
for k,path,h in [('ot','onetwo_matrices.cpp','6f865af6a63983188e1ef8a03adaaa54fc9826ef98f9d4ccda649b1683566e51'),('init','export_matrices/data/onetwo_init_tab.dat','3a0ce0f9eca917df771f457613825e5ae9019f70a496f3d3c43131735b062483')]:
 f=Path('../raw')/k
 d=f.read_bytes() if f.exists() else urllib.request.urlopen(base+path,timeout=45).read()
 if hashlib.sha256(d).hexdigest()!=h:raise ValueError(k+' does not match upstream reference')
 if not f.exists():f.write_bytes(d)
 print(k,h)
