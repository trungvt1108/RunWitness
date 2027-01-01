"""Recheck sealed data, complete prediction closure, and independently rebuild score."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
RELEASE=HERE/'independent-v3'
RESULTS=HERE/'results/independent-v3-final'
CANDIDATE='b123f726c40b7000ba4c6ce0d95fdf6a4cbf56734ba6b131541d42d742454d6c'
SEAL='3b8d6d568d2bba08fc3f3547d719425fc36ed4099d06d2873754931b3e059779'


def require(value,message):
    if not value:raise ValueError(message)


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    require(sha(RELEASE/'manifest.json')==SEAL,'held manifest mismatch')
    require((RELEASE/'SEAL.sha256').read_bytes()==(SEAL+'  manifest.json\n').encode(),'seal wire mismatch')
    manifest=json.loads((RELEASE/'manifest.json').read_bytes())
    for name,digest in manifest['files'].items():
        path=(RELEASE/name).resolve()
        require(path.is_relative_to(RELEASE.resolve()),'manifest escape')
        require(sha(path)==digest,'changed sealed input '+name)
    lock=json.loads((RESULTS/'lock.json').read_bytes())
    closure=json.loads((RESULTS/'closures.json').read_bytes())
    require(lock['candidate_sha256']==CANDIDATE and lock['manifest_sha256']==SEAL,'candidate mismatch')
    require(sha(RESULTS/'raw.jsonl.gz')==closure['raw_sha256'],'raw transcript changed')
    require(sha(RESULTS/'predictions.jsonl')==closure['predictions_sha256'],'predictions changed')
    with tempfile.TemporaryDirectory()as temp:
        directory=Path(temp)
        for name in ('lock.json','closures.json','predictions.jsonl'):
            shutil.copyfile(RESULTS/name,directory/name)
        subprocess.run([sys.executable,str(RELEASE/'score.py'),str(directory),'--candidate-sha256',CANDIDATE,'--held-seal',SEAL],check=True,capture_output=True,timeout=90)
        for name in ('score.json','failures.json'):
            require((directory/name).read_bytes()==(RESULTS/name).read_bytes(),'recomputed score differs '+name)
    if len(sys.argv)>1:
        require(sha(Path(sys.argv[1]))==CANDIDATE,'executable differs from frozen candidate')
    print('Independent 480-case seal, raw transcript, ordered predictions and recomputed scores agree. Positive performance NOT DEMONSTRATED.')


if __name__=='__main__':main()
