"""Feed the same literal root logs to the offline CLI with explicit fixture metadata."""
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parents[1])]
from fixture import ACTION, SHA, REPO, STAMP, cases, paged
import importlib.util
spec = importlib.util.spec_from_file_location("benchmark", here.parents[1]/"run.py")
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)


def row(key,blob):
    use=ACTION+("@"+SHA if key==12 else "@0.34.2")
    conf = dict(version="1", id="pair", title="Inert archive projection", description="Text only",
                components=[dict(repo=ACTION,shas=[SHA],refs=["0.34.2"])],
                start="",end="",advisories=["EXERCISE"],sources=["https://example.org/projection"],
                verified="2026-03-20",confidence="verified",limitations="Paired text fixture only.")
    yaml="jobs:\n  build:\n    steps:\n      - uses: "+use+"\n"
    log = ZipFile(BytesIO(blob)).read("0_build.txt").decode() if blob else ""
    steps=[dict(number=1,name="Set up job",conclusion="success",start=STAMP,end=STAMP.replace("00Z","19Z"))]
    if "##[group]Run " in log:
        steps[0]["end"]=log.split("##[group]Run ")[0].splitlines()[-2][:19]+"Z"
        begin=log.split("##[group]Run ")[0].splitlines()[-1][:19]+"Z"
        steps.append(dict(number=2,name="Run "+use,start=begin,end=begin,conclusion="success"))
    job=dict(id=key,name="build",conclusion="cancelled" if key==2 else "success",
             log_status="ok" if log else "missing",steps=steps,log=log)
    n=2 if key==8 else 1
    case=dict(id=key,workflow=".github/workflows/build.yml",created=STAMP,attempts=n,yaml=yaml,
              history=[dict(number=n,expected_jobs=1,jobs=[job],started=STAMP)])
    return dict(data=dict(repo=REPO,runs=[case]),incident=conf,mutation=None)


def sample(exe,group):
    results={}
    for i,(description,blob) in group.items():
        with TemporaryDirectory() as folder:
            case=row(i,blob)
            call=cli.measure_cli(exe,Path(folder),case)
            if call['unsupported'] or not call['identical']:
                raise ValueError((i,call.get("error"),call["import"]["code"]))
            results[i]=dict(description=description,**call)
    return results


if __name__=='__main__':
    executable=Path(sys.argv[1]).resolve()
    data=dict(binary=cli.sha(executable.read_bytes()),pairs=sample(executable,cases),
              page=sample(executable,paged))
    (here/"projection.json").write_text(json.dumps(data,indent=2)+"\n")
