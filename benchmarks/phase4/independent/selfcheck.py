"""Synthetic scorer tests only. Never opens private records."""
from score import matrix,rows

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
    print('Scorer matrix orientation, unsupported directions, NA and malformed wire checks passed.')

if __name__=='__main__':check()
