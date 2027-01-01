"""Memory samples of pinned real CLIs and RunWitness literal-log projections."""
from pathlib import Path
import importlib.util,subprocess,time,json,tempfile,sys,statistics
root=Path.cwd();base=root/'benchmarks/phase2/competitors';sys.path[:0]=[str(base),str(root/'benchmarks')]
def module(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
paired=module('paired_product',base/'run.py');bench=module('measure_product',root/'benchmarks/run.py');project=module('project_product',base/'project.py')
real_run=subprocess.run;last={}
def measured_run(command,**kwargs):
 timeout=kwargs.pop('timeout',90);kwargs.pop('capture_output',None)
 start=time.perf_counter_ns()
 with subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**kwargs)as p:
  stdout,stderr=p.communicate(timeout=timeout);peak=bench.working_set(p)
 last.clear();last.update(ns=time.perf_counter_ns()-start,peak_bytes=peak,code=p.returncode)
 return subprocess.CompletedProcess(command,p.returncode,stdout,stderr)
result={}
work=root/'dist/product/competitor-final'
subprocess.run=measured_run
try:
 for tool in ('B3','B4'):
  samples=[]
  for _ in range(3):
   r=paired.invoke(tool,paired.cases,work,work/'local.exe');paired.verify(tool,paired.cases,r)
   samples.append(dict(**last,ids=r['ids'],hits=r['hits']))
  result[tool]=samples
finally:subprocess.run=real_run
binary=root/'dist/v0.1.0-beta.1/runwitness-windows-amd64.exe'
for name,group in [('pairs',project.cases),('pagination_projection',project.paged)]:
 samples=[]
 for key,(description,blob)in group.items():
  row=project.row(key,blob)
  with tempfile.TemporaryDirectory()as tmp:
   d=Path(tmp);(d/'source.json').write_text(json.dumps(row['data']),encoding='utf8');(d/'incident.json').write_text(json.dumps(row['incident']),encoding='utf8')
   info,stdout=bench.invoke(str(binary),'import',str(d/'source.json'),'--incident',str(d/'incident.json'),'--output',str(d/'case'),'--json')
   if info['code']not in (0,1,2,3):raise ValueError(info)
   report=json.loads(stdout);digest=bench.sha((d/'case/manifest.json').read_bytes())
   v,_=bench.invoke(str(binary),'verify',str(d/'case'),'--strict','--digest',digest)
   if v['code']:raise ValueError('verification')
   samples.append(dict(id=key,description=description,measurement=info,verify=v,report=report))
 result[name]=samples
with Path('benchmarks/product/tool-measurements.json').open('x',encoding='utf8')as f:json.dump(result,f,indent=2)
print('Actual CLI memory and literal-projection records retained')
