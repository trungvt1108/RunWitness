"""Check raw historical bytes without rewriting historical results."""
from pathlib import Path
import json,hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from publication import public_equivalent
root=Path(__file__).resolve().parents[2]
control=json.loads((root/'benchmarks/product/control.json').read_bytes())
for name,want in control['files'].items():
 if not public_equivalent((root/name).read_bytes(),want):raise ValueError('historical drift: '+name)
print('Verified',len(control['files']),'historical references under the documented public-copy policy')
