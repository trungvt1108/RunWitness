"""Run from repository root before opening final detector inputs."""
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parent
parent=root.parent
def sha(p):
    data=p.read_bytes()
    if p.suffix in {'.go','.py','.md','.sum','.mod'}:data=data.replace(b'\r\n',b'\n')
    return hashlib.sha256(data).hexdigest()
lock=json.loads((root/'validation/lock.json').read_bytes())
files=[Path('go.mod'),Path('go.sum'),parent/'trial.py',parent/'custodian.py',parent/'PREREGISTRATION.md',parent/'blind/manifest.json']
for d in ('cmd','internal','incidents'):
    files.extend(f for f in Path(d).rglob('*') if f.suffix in ('.go','.json'))
assert lock['adapter']==sha(parent/'trial.py') and lock['seal']==sha(parent/'blind/manifest.json')
assert lock['exe']==sha(Path(sys.argv[1]))
frozen=dict(files={p.resolve().relative_to(parent.parents[1]).as_posix():sha(p) for p in files},candidate=lock['exe'],seal=lock['seal'],parallelism=5,timeout_seconds=40,command='import --json --step-model',primary='main_decision',secondary='decision',blind_count=1408)
if '--record' in sys.argv:
    with (root/'freeze.json').open('x',encoding='utf8',newline='\n') as fp:json.dump(frozen,fp,indent=2,sort_keys=True)
assert frozen==json.loads((root/'freeze.json').read_bytes())
print('Candidate frozen',lock['exe'],len(files))
