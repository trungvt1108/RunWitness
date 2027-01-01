from pathlib import Path
import tempfile,shutil,hashlib,json,subprocess,concurrent.futures,sys
h=Path(__file__).resolve().parent
binary=Path(sys.argv[1]).resolve();source=h/'live/case'
digest=hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest()
def probe(i):
 with tempfile.TemporaryDirectory()as tmp:
  d=Path(tmp)/'case';shutil.copytree(source,d)
  name='source.json'if i%2 else 'report.json'
  b=json.loads((d/name).read_bytes())
  if i%2:b['runs'][i%48]['branch']='edited'
  else:b['findings'][i]['explanation']='edited'
  (d/name).write_text(json.dumps(b),encoding='utf8')
  if i%3==0:
   m=json.loads((d/'manifest.json').read_bytes())
   m['files'][name]=hashlib.sha256((d/name).read_bytes()).hexdigest()
   (d/'manifest.json').write_text(json.dumps(m),encoding='utf8')
  p=subprocess.run([binary,'verify',d,'--strict','--digest',digest],capture_output=True,timeout=40)
  assert p.returncode==4
  return dict(index=i,code=p.returncode,field=name,rehashed=i%3==0)
with concurrent.futures.ThreadPoolExecutor(4)as pool:rows=list(pool.map(probe,range(100)))
(h/'results/trusted-changes.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
print('Detected100/100changes against external manifest digest')
