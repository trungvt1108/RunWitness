"""Validate immutable Phase 1-3 material and the measured dev.3 archive."""
from pathlib import Path
import hashlib,json,sys,zipfile
here=Path(__file__).resolve().parent
root=here.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 if not __debug__:raise ValueError("assertions must be enabled")
 control=json.loads((here/'control.json').read_bytes())
 for name,digest in control['files'].items():
  assert sha(root/name)==digest,name
 print("Preserved",len(control['files']),"historical files")
if __name__=='__main__':verify()

