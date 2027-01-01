from pathlib import Path
import subprocess,time,json,hashlib
out=Path('benchmarks/product/linux.json')
if out.exists():raise ValueError('existing output')
command=['docker','run','--rm','-v',str(Path.cwd())+':/src:ro','-w','/src','golang:1.27.5-bookworm','sh','/src/benchmarks/product/linux.sh']
start=time.perf_counter_ns();p=subprocess.run(command,capture_output=True,timeout=900)
raw=p.stdout+b'\n'+p.stderr;Path('benchmarks/product/linux.log').write_bytes(raw)
out.write_text(json.dumps(dict(command=command,code=p.returncode,ns=time.perf_counter_ns()-start,sha256=hashlib.sha256(raw).hexdigest()),indent=2),encoding='utf8')
print(p.returncode,raw.decode('utf8','replace')[-1200:]);raise SystemExit(p.returncode)
