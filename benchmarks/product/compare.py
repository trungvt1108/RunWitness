"""Pinned CLI tasks using the retained loopback fixtures and local workflow inventory."""
from pathlib import Path
import importlib.util,json,sys,subprocess,hashlib,os
root=Path.cwd();here=Path(__file__).resolve().parent
old=root/'benchmarks/phase2/competitors';sys.path[:0]=[str(old),str(root/'benchmarks')]
spec=importlib.util.spec_from_file_location('paired',old/'run.py');paired=importlib.util.module_from_spec(spec);spec.loader.exec_module(paired)
work=Path(sys.argv[1]).resolve();work.mkdir(exist_ok=False)
binary=paired.build(work)
results=paired.measure(work,binary)
(work/'upstream.json').write_text(json.dumps(results,indent=2),encoding='utf8')
spec=importlib.util.spec_from_file_location('measurement',root/'benchmarks/run.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
abom=root/'dist/product/abom.exe'
head=subprocess.check_output(['git','-C','dist/product/abom','rev-parse','HEAD']).decode().strip()
assert head=='6dd6c79f0ec7a63165bd92608fd02ba5f31541d6'
samples=[]
for key in ('GH_TOKEN','GITHUB_TOKEN'):os.environ.pop(key,None)
for _ in range(3):
 info,stdout=m.invoke(str(abom),'scan','benchmarks/product/abom_fixture','--no-network','--offline','--output','json','--quiet')
 assert info['code']==0
 body=json.loads(stdout)
 samples.append(dict(measurement=info,report=body))
record=dict(upstream=results,abom=dict(pin=head,binary_sha256=hashlib.sha256(abom.read_bytes()).hexdigest(),command=['scan','benchmarks/product/abom_fixture','--no-network','--offline','--output','json','--quiet'],samples=samples))
out=here/'comparison.json'
with out.open('x',encoding='utf8')as f:json.dump(record,f,indent=2)
print('Pinned upstream CLI and local ABOM measurements complete')
