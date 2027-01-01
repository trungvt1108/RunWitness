"""Optional validation with jsonschema installed into the active Python environment."""
from audit import v,read
from pathlib import Path
import jsonschema
for fname in ('source','report','incident','manifest'):
 doc=read(Path('schemas')/(fname+'.schema.json'))
 for kind in ('literal','enriched','readonly'):
    errs=list(jsonschema.Draft202012Validator(doc).iter_errors(read(v/'hosted'/kind/(fname+'.json'))))
    assert not errs
    print(fname,kind,len(errs),[(list(y.path)[:5],y.message[:100])for y in errs[:1]])
