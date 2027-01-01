"""Synthetic scorer tests only. Never opens private records."""
from score import matrix,rows
from generate import build,encoded
from oracle import judge
import random

def check():
    labels=('positive','negative','abstain')
    pairs=[(a,b)for a in labels for b in labels]
    result=matrix(pairs)
    assert result['count']==9
    assert result['unsupported_positives']==result['unsupported_negatives']==2
    assert result['precision']['value']==result['positive_recall']['value']==1/3
    assert result['decidable_coverage']['value']==4/6
    abstain=matrix([('abstain','abstain')])
    assert abstain['positive_recall']['value']=='NA'
    assert abstain['precision']['value']=='NA'
    assert abstain['required_withhold']['value']==1
    try:rows(b'{"a":1,"a":2}\n')
    except ValueError:pass
    else:raise AssertionError('duplicate key accepted')
    try:rows(b'{}')
    except ValueError:pass
    else:raise AssertionError('unterminated stream accepted')
    for family in ('pre_group_lost','post_group_lost','failed_pre_main_skip','cancelled_post_main_skip','neutral_pre_main_skip','both_hooks_main_skip'):
        source,incident,_=build(random.Random(177),family)
        assert judge(encoded(source),encoded(incident))[0]=='abstain',family
    for family in ('all_phases_skipped','foreign_owner','immutable_clean'):
        source,incident,_=build(random.Random(177),family)
        assert judge(encoded(source),encoded(incident))[0]=='negative',family
    print('Scorer matrix orientation, unsupported directions, NA and malformed wire checks passed.')

if __name__=='__main__':check()
