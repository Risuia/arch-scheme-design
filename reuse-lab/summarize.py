"""Usage: python summarize.py metrics.jsonl evidence.json ..."""
from flow import read,hashof,check
from pathlib import Path
import json,sys
def report(log,files):
    rows=[json.loads(s) for s in log.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
    check(rows,'empty metrics')
    runs=[r for r in rows if r['op']=='run']
    reviews=[r for r in rows if r['op']=='review']
    check(len(runs)+len(reviews)==len(rows),'unknown operation')
    print('run',len(runs),'review',len(reviews),'run-only HIT/RUN',sum(r['cache_hits'] for r in runs),sum(r['cache_runs'] for r in runs),'elapsed_ms',sum(r['elapsed_ms'] for r in rows))
    for f in files:
        e=read(f);rid=hashof(e);linked=[r for r in runs if r['run_id']==rid]
        check(linked,'unlinked evidence '+f.name)
        print(e['request']['mode'],rid,e['stage'])
        if e['request']['mode']=='spacing':
            for x in e['results']:
                print(x['id'],[(v['pair'],v['distance_m'],v['overlap_m2'],v['status']) for v in x['pairs']])
        else:print(e['results'])
    print('Evidence linkage only; release=false')
if __name__=='__main__':report(Path(sys.argv[1]),[Path(x) for x in sys.argv[2:]])
