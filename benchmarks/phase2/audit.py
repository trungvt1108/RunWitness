"""Audit old observations and pair cases without changing the frozen reference."""
from pathlib import Path
import sys, gzip, csv, json, hashlib, collections as co, zipfile
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'benchmarks'))
from dataset import read_cases
from run import classify

v=Path(__file__).resolve().parent/'v2'
ledger=json.loads((v/'baseline.json').read_bytes())
def check():
    changed=[]
    reports=zipfile.ZipFile(v/"original-reports.zip")
    for f,ref in ledger['paths'].items():
        path=root/f
        if not path.exists() and f.startswith(('dist/','coverage.')):
            continue
        blob=reports.read(f) if f.startswith("docs/") and f in reports.namelist() else path.read_bytes() if path.exists() else None
        if blob is not None and hashlib.sha256(blob).hexdigest()!=ref and f.endswith((".md",".py",".json",".txt",".yml",".jsonl",".csv")):
            blob=blob.replace(b"\r\n",b"\n")
        if blob is None or hashlib.sha256(blob).hexdigest()!=ref:
            changed.append(f)
    if changed:
        raise ValueError('original data changed: '+str(changed[:3]))
    reports.close()
    with zipfile.ZipFile(v/"original-source.zip") as archived:
        for name,ref in ledger["sources"].items():
            assert hashlib.sha256(archived.read(name).replace(b"\r\n",b"\n")).hexdigest()==ref, name
    print('Verified preserved v1 reports and production sources, plus all original ledger paths available')

def load(folder):
    return {row['id']:row['methods']['B5'] for row in map(json.loads,gzip.open(folder/'raw.jsonl.gz'))}

def cancelled(row,prior):
    runs=row['data']['runs']
    jobs=[(r['id'],a['number'],j) for r in runs for a in r['history'] for j in a['jobs'] if j['conclusion']=='cancelled']
    for _,_,j in jobs:
        assert j['steps'][-1]['conclusion']=='cancelled' and j['log'] and all(st.get('end') or st['conclusion']=='skipped' for st in j['steps'])
    targets={f['job'] for f in prior['report']['findings']}
    kinds=[]
    for _,_,j in jobs:
        st=j['steps'][-1]
        if j['id'] not in targets:
            kinds.append('different-job')
        elif any(f['job']==j['id'] and f['step']==st['number'] for f in prior['report']['findings']):
            kinds.append('during')
        else:
            kinds.append('later-step')
    return ','.join(sorted(set(kinds))),','.join('%d.%d/%d/%d'%(r,a,j['id'],j['steps'][-1]['number']) for r,a,j in jobs)

def main(folder,save):
    check()
    original=load(root/'benchmarks/release')
    updated=load(folder)
    errors=json.loads((root/'benchmarks/release/failures.json').read_bytes())
    total=co.Counter()
    rows=[]
    for row in read_cases():
        uid=row['id']
        if row['mutation'] is not None:
            continue
        old=original[uid]; new=updated[uid]
        if uid not in errors and old['answer']!='abstain':
            continue
        gaps=sorted({x['kind'] for x in old['report']['gaps']})
        category='outside'
        reason=''
        if uid in errors:
            stages,loc=cancelled(row,old)
            assert stages and gaps==['unfinished_job'] and row['visibility']=='full'
            reason='Terminal outcomes with step observations. Fixture truth covers the scheduled handlers, not unseen cleanup.'
            category='A' if old['answer']=='abstain' else 'decided'
        else:
            stages=loc=''
            if row['visibility']=='conflicting':
                category='E';reason='Contradictory historical identities. Manual review.'
            elif row['omitted_attempts']:
                category='B';reason='Recoverable only if read-only lookup of the missing attempt and jobs succeeds.'
            elif row['stratum']=='expired':
                category='C';reason='A retained independent runner observation would be needed. No such artifact supplied.'
            elif row['stratum']=='denied':
                category='B';reason='Read authorization might recover a retained log. No prediction of retention.'
            else:
                category='D';reason='The projected sources lack the historical action revision. Retention unknown.'
        label='implementation defect' if uid in errors else ''
        total[category]+=1
        rows.append(dict(id=uid,split=row['split'],stratum=row['stratum'],truth=int(row['truth']),visibility=row['visibility'],
            discrepancy=label,recovery=category,cancellation=stages,locators=loc,old_answer=old['answer'],new_answer=new['answer'],
            original_scope=old['report']['completeness'],new_scope=new['report']['completeness'],before='|'.join(gaps),after='|'.join(sorted({x['kind'] for x in new['report']['gaps']})),basis=reason))
    assert len(errors)==311 and sum(r['discrepancy']!='' for r in rows)==311
    assert sum(r['old_answer']=='abstain' for r in rows)==503
    if save:
        with (v/'crosswalk.csv').open('x',encoding='utf8',newline='') as fp:
            out=csv.DictWriter(fp,list(rows[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
    else:
        with (v/'crosswalk.csv').open(encoding='utf8') as fp:
            assert list(csv.DictReader(fp))==[{k:str(x) for k,x in r.items()} for r in rows]
    print('Ledger',len(rows),dict(total))
    print('Moves',dict(co.Counter((r['recovery'],r['old_answer'],r['new_answer']) for r in rows)))
    print('Terminal locations',dict(co.Counter(r['cancellation'] for r in rows if r['discrepancy'])))
if __name__=='__main__':
    main(v/'regression','--write' in sys.argv)
