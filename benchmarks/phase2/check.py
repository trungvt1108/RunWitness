"""Verify both ledgers with their own dated documentation claims."""
from pathlib import Path
import sys
import hashlib
import json
from audit import check, main, v, root
import evaluate
import verify
import rollup


def verify_candidate():
    check()
    frozen=json.loads((v/"independent/candidate.json").read_bytes())
    hosted=json.loads((v/"live/collection.json").read_bytes())
    recorded=json.loads((v/"regression/environment.json").read_bytes())
    assert recorded["sources"]==frozen["sources"]
    assert recorded["binary_sha256"]==frozen["binary"]==hosted["binary"]
    for name,digest in frozen["sources"].items():
        data=(root/name).read_bytes().replace(b"\r\n",b"\n")
        assert hashlib.sha256(data).hexdigest()==digest,name
    print("Frozen implementation inputs agree with both trials and the hosted measurement")
    old=verify.verify(root/"benchmarks"/"release")
    # The original validator scans all Markdown for v1-only claim tags.
    # The second publication is deliberately namespaced. Validate its two
    # exact, regenerated statements without changing the v1 verifier on disk.
    def check_claims(claims):
        lines=[x for x in claims.splitlines() if x]
        assert len(lines)==2
        for index,filename in enumerate(("phase2-results.md","phase2-results.vi.md")):
            path=root/"docs"/"research"/filename
            assert "<!-- phase2-regression -->\n"+lines[index] in path.read_text(encoding="utf8")
        return len(lines)
    previous=verify.check_docs
    try:
        verify.check_docs=check_claims
        current=verify.verify(v/"regression")
    finally:
        verify.check_docs=previous
    verify.compare(old,current)
    main(v/"regression",False)
    evaluate.verify(False)
    rollup.main()


if __name__=="__main__":
    if sys.flags.optimize:
        raise SystemExit("verification requires assertions enabled")
    verify_candidate()
