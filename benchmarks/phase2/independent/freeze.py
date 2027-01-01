"""Create a once-only canonical evaluation corpus before running any detector."""
from pathlib import Path
import hashlib
import json
import gzip
import subprocess
import sys

here = Path(__file__).resolve().parent
def digest(data):
    return hashlib.sha256(data).hexdigest()

def build():
    raw = subprocess.check_output([sys.executable, str(here/'generate.py')])
    rows = [json.loads(s) for s in raw.splitlines()]
    assert len({r['id'] for r in rows}) == len(rows) >= 1000
    assert len({digest(json.dumps(r['data'],sort_keys=True).encode()) for r in rows}) == len(rows)
    assert all(r['decision'] in ('positive','negative','abstain') and r['id'] not in str(r['data']) for r in rows)
    return b''.join(json.dumps(r,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode()+b'\n' for r in rows)

def ledger(data):
    return {**{name: digest((here/name).read_bytes().replace(b'\r\n',b'\n')) for name in ('generate.py','PROTOCOL.md','freeze.py')},
            'raw_sha256':digest(data),'count':len(data.splitlines()),'format':'schedule-projection-v2'}

def read():
    data=gzip.decompress((here/'cases.jsonl.gz').read_bytes())
    if ledger(data)!=json.loads((here/'seal.json').read_bytes()):
        raise ValueError('independent evaluation lock changed')
    return map(json.loads,data.splitlines())

if __name__=='__main__':
    data=build()
    if sys.argv[1:]==['--freeze']:
        with (here/'cases.jsonl.gz').open('xb') as out:
            out.write(gzip.compress(data,mtime=0))
        with (here/'seal.json').open('x',encoding='utf-8',newline='\n') as out:
            out.write(json.dumps(ledger(data),indent=2,sort_keys=True)+'\n')
    assert len(list(read()))==len(data.splitlines()) and ledger(data)==json.loads((here/'seal.json').read_bytes())
    print('Frozen corpus',ledger(data)['count'],ledger(data)['raw_sha256'])
