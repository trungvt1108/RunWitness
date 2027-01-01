"""Repeat the provisioned, pinned upstream comparison on loopback fixtures only."""
from pathlib import Path
import importlib.util,json,sys
root=Path.cwd();old=root/'benchmarks/phase2/competitors'
sys.path.insert(0,str(old))
spec=importlib.util.spec_from_file_location('paired',old/'run.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
work=Path(sys.argv[1]).resolve();work.mkdir(exist_ok=False)
binary=module.build(work)
results=module.measure(work,binary)
(work/'results.json').write_text(json.dumps(dict(pins=module.PINS,results=results),indent=2),encoding='utf8')
print('Requires the exact previously provisioned B3 and B4 checkouts under dist/phase2. See the Phase2 competitor protocol.')
