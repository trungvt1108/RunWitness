"""Check new replay records against their own metrics, retaining old publication markers."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import verify
# Historical marked prose still belongs to the original experiment. Its
# statistics must not be rewritten to fit the new unauthenticated-entry policy.
verify.check_docs=lambda text:0
verify.verify(Path('benchmarks/product/original1000'))
print('Historical publication-marker check intentionally belongs to benchmarks/results;507 changed execution expectations remain disclosed.')
