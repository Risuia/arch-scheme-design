"""Check an existing handoff's 'decision' before acting. Never grants release."""
import json, sys
from pathlib import Path

def check(d):
    def need(*names):
        for k in names:
            if not isinstance(d.get(k),str) or d[k].strip().lower() in ('','未知','待定','todo','tbd','-','待核'):
                raise ValueError(k)
    if not isinstance(d,dict): raise ValueError('decision')
    need('goal','reason','action')
    a=d['action']
    if a=='stop':
        need('resume_if')
        return 'STOP'
    if a not in ('study','produce','optimize','deliver'): raise ValueError('action')
    need('user','acceptance','benchmark','reuse','owner','limit','stop_if','scope')
    if d['scope'] not in ('read_only','authorized'): raise ValueError('scope')
    if a!='study':
        need('authorization')
        if d['scope']!='authorized': raise ValueError('frozen')
    if a in ('optimize','deliver'):
        need('evidence','reviewer','finding')
    if a=='optimize':
        need('change','benefit')
        if d.get('cause') not in ('goal','benchmark','resource','execution','feedback'): raise ValueError('cause')
    if a=='deliver':
        need('independent_basis','verify_with','inherit')
        if d.get('status')!='PASS' or d.get('reviewer')==d.get('owner'): raise ValueError('review')
    return 'REVIEW_ONLY'

if __name__=='__main__':
    try:
        if len(sys.argv)!=2: raise ValueError('python decision.py HANDOFF.json')
        record=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
        print(check(record['decision']), 'release=false')
    except (ValueError,KeyError,TypeError,OSError) as e:
        print('HOLD',e,'release=false')
        sys.exit(2)
