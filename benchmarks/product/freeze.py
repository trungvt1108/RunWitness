from pathlib import Path
import json,hashlib,subprocess
root=Path(__file__).resolve().parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')if p.suffix in ('.go','.mod','.sum')else p.read_bytes()).hexdigest()
binary=root/'dist/v0.1.0-beta.1/runwitness-windows-amd64.exe'
sources=[root/'go.mod',root/'go.sum']
for name in ('internal','cmd','incidents'):
 sources += [p for p in (root/name).rglob('*')if p.is_file()and p.suffix in ('.go','.json')and not p.name.endswith('_test.go')]
record=dict(version='0.1.0-beta.1',binary=sha(binary),sources={p.relative_to(root).as_posix():sha(p)for p in sorted(sources)},protocol=sha(root/'benchmarks/product/independent/protocol.md'),seal=(root/'benchmarks/product/independent/SEAL.sha256').read_text().split()[0])
with(root/'benchmarks/product/candidate.json').open('x',encoding='utf8')as f:json.dump(record,f,indent=2)
print(record['version'],record['binary'],record['seal'])
