"""M1 read-only bridge. Python 3.10+. See M1.md."""
import sys, itertools, time, json, math
from pathlib import Path
from flow import read, save, check, keys, label, hashof, number, rect, geometry

def export(lib,model,locks):
    rows=lib['constraints']
    if isinstance(rows,dict):
        row=rows['C-FIRE-SEP']
        check(row.get('id','C-FIRE-SEP')=='C-FIRE-SEP','rule ID')
    else:
        check(type(rows)==list,'constraints array or mapping')
        row,=[r for r in rows if r['id']=='C-FIRE-SEP']
    # Reject unknown rule semantics (exceptions, conditional applicability).
    check(not set(row)-set('id level severity type min_m tol_m unit source description name enabled'.split()),'map unsupported rule fields explicitly')
    levels=[row[k] for k in ('level','severity','type') if k in row]
    check(levels and all(v=='HARD' for v in levels) and row.get('enabled',True) is True,'not active HARD')
    m=row['min_m'];t=row['tol_m']
    check(number(m) and m>0 and number(t) and 0<=t<m and row.get('unit','m')=='m','invalid threshold')
    keys(model,'unit plans');check(model['unit']=='m' and model['plans'],'empty or wrong unit')
    ids=sorted(model['plans'][0]['buildings'])
    check(len(ids)>=2 and type(locks)==dict and set(locks)<=set(ids),'locks or ids')
    for i in ids:label(i)
    for r in locks.values():rect(r)
    p=dict(unit='m',ids=ids,locked=locks,min_m=m,source='C-FIRE-SEP HARD '+hashof(row))
    seen=set()
    for a in model['plans']:
        keys(a,'id buildings');label(a['id']);check(a['id'] not in seen,'duplicate plan');seen.add(a['id'])
        check(sorted(a['buildings'])==ids,'changed IDs')
        for k,v in a['buildings'].items():
            rect(v);check(k not in locks or locks[k]==v,'locked change')
    return p,t

def index(rows,ids,m):
    d={}
    for r in rows:
        keys(r,'pair distance_m overlap_m2 status')
        check(type(r['pair'])==list and len(r['pair'])==2,'bad pair')
        k=tuple(sorted(r['pair']));check(k not in d,'duplicate pair')
        s=r['distance_m'];a=r['overlap_m2']
        check(number(s) and number(a) and min(s,a)>=0 and not(s and a),'invalid measurement')
        check(r['status'] in ('OVERLAP','TOUCH','SHORT','CLEAR'),'status')
        check(r['status']==('OVERLAP' if a else 'TOUCH' if not s else 'SHORT' if s<m else 'CLEAR'),'inconsistent classification')
        d[k]=(s,a,r['status'])
    check(set(d)==set(itertools.combinations(sorted(ids),2)),'missing or extra pair')
    return d

def compare(e,plan,policy,t,other):
    check(e['request']['mode']=='spacing' and e['policy']==policy,'policy mismatch')
    target,=[x for x in e['results'] if x['id']==plan['id']]
    m=policy['min_m'];ids=policy['ids']
    base=index(target['pairs'],ids,m)
    check(base==index(geometry(plan,policy)['pairs'],ids,m),'evidence geometry mismatch')
    sets={}
    for name,r in other.items():
        keys(r,'id geometry_hash rule_hash unit min_m pairs')
        check(r['id']==plan['id'] and r['unit']=='m' and r['min_m']==m and r['geometry_hash']==hashof(plan) and r['rule_hash']==hashof(policy),'wrong version '+name)
        sets[name]=index(r['pairs'],ids,m)
    out=[]
    for k,(s,a,status) in base.items():
        bad=[n for n,x in sets.items() if abs(x[k][0]-s)>t or abs(x[k][1]-a)>1e-8 or x[k][2]!=status]
        out.append(dict(pair=k,reuse=base[k],gate=sets.get('gate',{}).get(k),audit=sets.get('audit',{}).get(k),differences=bad))
    state='BLOCKED' if any(x['differences'] or x['reuse'][2]!='CLEAR' for x in out) else 'MISSING' if len(sets)<2 else 'MATCH_SCOPE_ONLY'
    return dict(state=state,release=False,rows=out,missing=sorted({'gate','audit'}-sets.keys()))

def main(w):
    out=w/'m1';save(out/'current.json',dict(state='INVALID',release=False))
    lib,model,locks,req,target=[read(w/(k+'.json')) for k in ('project_constraints','input','locked','request','target')]
    label(target);p,t=export(lib,model,locks)
    check(req['mode']=='spacing','spacing only')
    plan,=[x for x in model['plans'] if x['id']==target]
    from flow import run
    import reuse
    job=out/'job';reuse.home=job/'.reuse-local'
    for name,data in [('input',model),('policy',p),('request',req)]:save(job/(name+'.json'),data)
    start=time.perf_counter();run(job)
    cur=read(job/'out/current.json');rid=cur['run_id'];e=read(job/'out'/rid/'evidence.json')
    check(hashof(e)==rid and e['inputs']==hashof([p,model]),'stale')
    other={n:read(w/(n+'.json')) for n in ['gate','audit'] if (w/(n+'.json')).exists()}
    r=compare(e,plan,p,t,other)
    r.update(id=target,run_id=rid,geometry_hash=hashof(plan),rule_hash=hashof(p),source_hash=hashof(lib),external_hashes={k:hashof(v) for k,v in other.items()},tol_m=t,
             run_steps=cur['steps'],target_rechecks=1,model_calls=0,execution_ms=round((time.perf_counter()-start)*1000,2))
    save(out/'current.json',r);print(r['state'],out/'current.json')
    return int(r['state']!='MATCH_SCOPE_ONLY')

if __name__=='__main__':
    try:sys.exit(main(Path(sys.argv[1]).resolve()))
    except (ValueError,TypeError,KeyError,IndexError,OSError,OverflowError) as err:print('INVALID',err);sys.exit(2)
