"""Use from phase2 in a scratch copy. Performs every independent numerical check."""
import sys,subprocess,hashlib,json,os
from pathlib import Path
assert __debug__
def run(cmd,wd='.'):
 print('RUN',cmd,flush=True)
 subprocess.run([sys.executable,'-B',*cmd.split()],cwd=wd,check=True)
run('fetch.py')
run('stress.py')
run('audit.py')
run('ref-depth/pair_depth.py')
run('ref-cost/test_tiny.py')
run('ref-cost/verify_cost.py --compare')
run('count.py','formal3')
r=json.load(open('ref-cost/results.json'))['38']
a,b,c=json.load(open('formal3/counts.json'))
assert a==r['edits'] and b==r['optimal_assignments']==2912592813096960000
assert all(x==y[:4] for x,y in zip(c,r['runs'],strict=True))
run('ref-multi/verify.py')
run('two.py','formal3')
for f,script in [('Data.lean','emit3.py'),('DepthData.lean','emitDepth.py')]:
 p=Path('formal3')/f
 old=p.read_bytes();run(script,'formal3')
 assert old.splitlines()==p.read_bytes().splitlines()
print('PASS numerical review and Lean input binding')
