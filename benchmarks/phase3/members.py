"""Read only the scheduled lab runs. Never persist raw job or archive bodies."""
import json,base64,sys,hashlib,csv,subprocess as sp,zipfile,io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
lab=here.parent/'phase2/v2/live'
target="trungvt1108/runwitness-lab"
rows=list(csv.DictReader(open(lab/'attempts.csv')))
source=json.loads((lab/'case/source.json').read_bytes())
assert source['repo']==target
def fetch(route):
    args=['gh','api','repos/'+target+'/'+route,'--allow-escape-sequences']
    p=sp.run(args,capture_output=True,timeout=60)
    if p.returncode: raise RuntimeError('unable to read '+route)
    return p.stdout
def sha(x):return hashlib.sha256(x).hexdigest()


def compare(run):
    directory=here/'v3/hosted/readonly'
    candidates=json.loads((directory/'source.json').read_bytes())['runs']
    live=next(k for k in candidates if k['id']==run['id'])
    inventory=[]
    for a in live['history']:
        endpoint=f"actions/runs/{run['id']}/attempts/{a['number']}/logs"
        container=fetch(endpoint)
        item=a['archive_inventory']
        assert len(container)<=32<<20
        by_hash={k['digest']:k['job'] for k in item['receipts']}
        entries=[]
        with zipfile.ZipFile(io.BytesIO(container)) as records:
            assert sum(m.file_size for m in records.infolist())<64<<20
            for i,m in enumerate(records.infolist()):
                digest=sha(records.read(m))
                entries.append(dict(ordinal=i,basename=m.filename,length=m.file_size,compressed=m.compress_size,digest=digest,job_by_body=by_hash.get(digest)))
        inventory.append(dict(run=run['id'],attempt=a['number'],locator=endpoint,sha=sha(container),previous=item['retained'],entries=entries))
        assert sorted(item['root_log_digests'])==sorted(m['digest'] for m in entries if '/' not in m['basename']and m['basename'].endswith('.txt'))
    return inventory

if __name__=='__main__':
    cases=[r for r in source['runs']if any(int(t['run'])==r['id'] and t['mode']=='partial'for t in rows)]
    assert len(cases)==4
    with ThreadPoolExecutor(2)as pool:
        inventory=sum(pool.map(compare,cases),[])
    with Path(sys.argv[1]).open('x',encoding='utf8',newline='\n')as out:
        json.dump(inventory,out,indent=2)
    print(len(inventory),'archives',sum(len(a['entries']) for a in inventory),'items')
