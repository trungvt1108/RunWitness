"""Exercise transport-independent trust checks on the collected hosted evidence."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

here=Path(__file__).resolve().parent
base=here/"v3"/"hosted"
ledger=dict(binary=json.loads((here/"v3/freeze.json").read_bytes())["candidate"],
            manifest=json.loads((base/"receipts.json").read_bytes())["manifest"])
binary=Path(sys.argv[1]).resolve()
sha=lambda data:hashlib.sha256(data).hexdigest()
if sha(binary.read_bytes())!=ledger['binary']:
    raise ValueError("supply the measured executable")


def probe(n):
    with tempfile.TemporaryDirectory() as d:
        target=Path(d)/"local"
        shutil.copytree(base/"readonly",target)
        name="source.json" if n%2 else "report.json"
        p=target/name
        body=json.loads(p.read_bytes())
        if n%2:
            body["runs"][n%48]["branch"]="retained-copy-"+str(n)
        else:
            body["findings"][n]["explanation"]="modified "+str(n)
        p.write_text(json.dumps(body,ensure_ascii=False),encoding="utf8")
        manifest=target/"manifest.json"
        if n%4>=2:
            m=json.loads(manifest.read_bytes())
            m["files"][name]=sha(p.read_bytes())
            manifest.write_text(json.dumps(m,separators=(",",":"))+"\n")
        args=[binary,"verify",target,"--strict","--digest",ledger["manifest"],"--json"]
        res=subprocess.run(args,capture_output=True,timeout=30)
        assert res.returncode==4
        return dict(index=n,component=name,rehash=n%4>=2,modified_sha=sha(p.read_bytes()),code=res.returncode)


with ThreadPoolExecutor(4) as pool:
    attempts=list(pool.map(probe,range(100)))
output=here/"v3"/"trusted-changes.json"
if '--write' in sys.argv:
    with output.open("x",encoding="utf8",newline="\n") as log:
        json.dump(attempts,log,indent=2)
        log.write("\n")
assert attempts==json.loads(output.read_bytes())
print("Detected",len(attempts),"changes across report and source against the archived trusted digest.")
