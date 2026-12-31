"""Run from phase2. Lean 4.24.0 with Std, no third-party Lean libraries."""
from pathlib import Path
import os,subprocess
run=os.environ.get('LEAN','lean')
def check(f,module=False):
 print('Checking',f,flush=True)
 args=[run]+(['-o',f+'.olean'] if module else [])+[f+'.lean']
 proc=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 print(proc.stdout.decode('utf8','replace'),flush=True)
 if proc.returncode or b'sorryAx' in proc.stdout:raise RuntimeError(f)
check('Checks')
os.chdir('formal3')
os.environ['LEAN_PATH']=str(Path.cwd())
for f in ['Bellman','Direct','Data','DepthData','Depth']:check(f,True)
for f in ['Seal','Transfer','Bridge']:check(f)
print('Lean checks passed')
