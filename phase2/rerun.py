import sys,subprocess,os
from pathlib import Path
assert __debug__
for script in ['fetch','stress','repair','minimum','tail','unbounded','audit','emit']:
 print('Running '+script,flush=True)
 result=subprocess.run([sys.executable,'-B',script+'.py'],stdout=subprocess.PIPE,check=True)
 Path('run-'+script+'.txt').write_bytes(result.stdout)
if '--lean' in sys.argv:
 subprocess.run([os.environ.get('LEAN','lean'),'Checks.lean'],check=True)
print('Replay finished.')
