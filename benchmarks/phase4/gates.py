"""Print acceptance status; use --require-rc to reject a blocked release."""
import sys,json,csv
from pathlib import Path
h=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
def gates():
 s=read(h/'results/independent-v3-final/score.json')['default']
 c=read(h/'checks-final/coverage-summary.json')
 q={p.stem:read(p)for p in (h/'checks-final').glob('*.json')if p.stem in ('windows','race','vet','lint','vuln')}
 x=lambda f:list(csv.DictReader((h/'review/results-release'/f).open(encoding='utf8')))
 return {
 'old16':'PASS'if len(x('false_positive_16.csv'))==16 and all(t['corrected']=='abstain'for t in x('false_positive_16.csv'))else 'FAIL',
 'cross80':'PASS'if len(x('cross_model_80.csv'))==80 and all(t['corrected']=='abstain'for t in x('cross_model_80.csv'))else 'FAIL',
 'independent_unsupported':'PASS'if s['unsupported_negatives']==s['unsupported_positives']==0 else 'FAIL',
 'positive_precision_recall':'NOT DEMONSTRATED',
 'negative_recall':'PASS'if s['negative_recall']['value']>=.99 else 'FAIL',
 'decidable_coverage':'PASS'if s['decidable_coverage']['value']>=.95 else 'FAIL',
 'original_decision_contract':'PARTIAL',
 'live_budget':'PASS'if read(h/'live/summary.json')['dispatches']==48 and read(h/'live/summary.json')['reruns']==8 else 'FAIL',
 'runtime':'PASS'if read(h/'checks-final/runtime.json')['linux_exit']==0 and all(t['exit']==0 for t in q.values())else 'FAIL',
 'trusted_integrity':'PASS'if len(read(h/'results/trusted-changes.json'))==100 and all(t['code']==4 for t in read(h/'results/trusted-changes.json'))else 'FAIL',
 'overall_coverage':'PASS'if c['overall']>=85 else 'FAIL',
 'analysis_coverage':'PASS'if c['analysis']>=95 else 'FAIL',
 'organizational_independence':'PARTIAL',
 'release':'BLOCKED'
 }
if __name__=='__main__':
 g=gates()
 for k,v in g.items():print(k,v)
 if '--require-rc'in sys.argv and any(x!='PASS'for x in g.values()):raise SystemExit(1)
