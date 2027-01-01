"""Explicit public-copy integrity policy; original acceptance bytes stay private."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def public_equivalent(data,original_digest):
 actual=hashlib.sha256(data).hexdigest()
 if actual==original_digest:return True
 manifest=json.loads((ROOT/'docs/release/publication-transformations.json').read_bytes())
 return any(row['original_sha256']==original_digest and row['public_sha256']==actual for row in manifest['transformations'])
