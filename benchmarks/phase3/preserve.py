"""Capture the pre-edit control, or validate preserved research without altering it."""
import sys, json, hashlib, zipfile, csv, collections as c, platform, gzip, subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
repo=here.parents[1]
v=here.parent/'phase2'/'v2'
def sha(b):
    return hashlib.sha256(b).hexdigest()

def measurements():
    with (v/'independent/scores.csv').open() as fp:
        scores=list(csv.DictReader(fp))
    raw=[json.loads(b) for b in gzip.open(v/'independent/raw.jsonl.gz')]
    assert len(raw)==len(scores)==1728
    assert all(x['id']==y['id'] and x["result"]["scoped"]==y['predicted'] and x["result"]["identical"] and x["result"]["verify"]["code"]==0 for x,y in zip(raw,scores))
    with (v/'live/jobs.csv').open() as fp:
        jobs=list(csv.DictReader(fp))
    case=json.load(open(v/'live/case/report.json'))
    print('lab',len(jobs),len(case['gaps']),c.Counter(j['result']for j in jobs))
    print('independent',c.Counter((r['label'],r['predicted'])for r in scores))
    print('mandatory',c.Counter((r['family'],r['predicted'])for r in scores if r['label']=='abstain' and r['predicted']!='abstain'))
    prior=list(map(json.loads,gzip.open(v/'regression/raw.jsonl.gz')))
    print('execution',c.Counter(z['methods']['B5']['answer'] for z in prior if z['stratum']!='integrity'))
    print('integrity',sum(x['methods']['B5'].get('changed',{}).get('code')==4 for x in prior))
    print('reusable',[r['job'] for r in jobs if r['result']=='UNRESOLVED'])
    return sha((v/'live/case/manifest.json').read_bytes())


def freeze():
    src=Path('dist/phase3')/'control.zip'
    with zipfile.ZipFile(src,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name in subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z']).split(b'\0'):
            if name and not name.startswith(b'benchmarks/phase3/'):
                z.write(Path(name.decode()),name.decode())
    controls={p.relative_to(repo).as_posix():sha(p.read_bytes()) for folder in ('release','results','initial','phase2') for p in (here.parent/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    with (here/'control.json').open('x',encoding='utf8') as fp:
        json.dump(dict(paths=controls,zip_sha256=sha(src.read_bytes()),go=subprocess.check_output(['go','version']).decode().strip(),host=platform.platform(),python=platform.python_version(),binary=json.load(open(v/"live/collection.json"))["binary"],build_inputs=json.load(open(v/'independent/candidate.json'))['sources']),fp,indent=2)


if __name__=='__main__':
    if sys.flags.optimize: raise ValueError('assertions required')
    if "--capture" in sys.argv:freeze()
    ref=json.load(open(here/'control.json'))
    for name,h in ref["paths"].items():
        assert sha((repo/name).read_bytes())==h,name
    print('verified',len(ref['paths']),'immutable files')
    print('reference',measurements())
