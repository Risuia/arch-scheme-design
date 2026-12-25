"""ReuseLab Local 2.0. Python 3.10+. No shell, API key, package installation or network."""
import sys, json, math, contextlib, io, tempfile, itertools, hashlib, os
from pathlib import Path
from collections import Counter
import reuse
ROOT=Path(__file__).resolve().parent
def check(ok,msg):
    if not ok: raise ValueError(msg)
def encode(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))
def hashof(x):return hashlib.sha256(encode(x).encode()).hexdigest()
def unique(pairs):
    d=dict(pairs);check(len(d)==len(pairs),'duplicate field');return d
def read(p):
    x=json.loads(p.read_text(encoding='utf-8-sig'),object_pairs_hook=unique);encode(x);return x
def save(p,x):
    p.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False,mode='w',encoding='utf8') as f:
        json.dump(x,f,ensure_ascii=False,allow_nan=False,indent=2);tmp=f.name
    os.replace(tmp,p)
def keys(x,s):check(type(x)==dict and set(x)==set(s.split()),'expected fields '+s)
def label(x):check(type(x)==str and 0<len(x.strip())<=500,'missing/oversized text')
def number(x):return type(x) in (float,int) and math.isfinite(x) and abs(x)<1e10
def rect(r):
    check(type(r)==list and len(r)==4 and all(map(number,r)) and min(r[2:])>0,'expected [x,y,width,depth]')
    return r[0],r[1],r[0]+r[2],r[1]+r[3]
def geometry(plan,policy):
    keys(plan,'id buildings');label(plan['id'])
    b=plan['buildings'];check(type(b)==dict and set(b)==set(policy['ids']),'building IDs changed')
    for k,v in policy['locked'].items():check(b[k]==v,'locked building changed '+k)
    out=[]
    for a,c in itertools.combinations(sorted(b),2):
        x,y,u,v=rect(b[a]);X,Y,U,V=rect(b[c])
        dx=min(u,U)-max(x,X);dy=min(v,V)-max(y,Y)
        dist=math.hypot(max(-dx,0),max(-dy,0));area=max(dx,0)*max(dy,0)
        state='OVERLAP' if area>0 else 'TOUCH' if dist==0 else 'SHORT' if dist<policy['min_m'] else 'CLEAR'
        out.append(dict(pair=[a,c],distance_m=dist,overlap_m2=area,status=state))
    return dict(id=plan['id'],pairs=out,spacing_only=all(r['status']=='CLEAR' for r in out))
def shape(points):
    check(type(points)==list and len(points)==4,'four corners required')
    for p in points:check(type(p)==list and len(p)==2 and all(map(number,p)),'bad point')
    q=tuple(sorted(map(tuple,points)));check(len(set(q))==4,'degenerate vertices')
    return q
def legacy(data):
    rows=data['stalls'];check(type(rows)==list and rows,'empty stalls')
    out={}
    for row in rows:
        k=row['plan'];label(k);label(row['id']);q=shape(row['corners'])
        ids=out.setdefault(k,{});check(row['id'] not in ids,'duplicate ID');ids[row['id']]=q
    return {k:dict(ids=len(v),distinct=len(set(v.values())),duplicate_groups=sum(n>1 for n in Counter(v.values()).values())) for k,v in out.items()}
def cached(folder,tag,x,fn,log):
    k=hashof([tag,x,Path(__file__).read_text(encoding='utf8'),sys.version])
    p=folder/'cache'/(k+'.json')
    if p.exists():
        try:
            d=read(p)
            if d['digest']==hashof([k,d['value']]):log.append(tag+' HIT');return d['value']
        except (ValueError,TypeError,KeyError):pass
    v=fn();save(p,dict(value=v,digest=hashof([k,v])));log.append(tag+' RUN');return v
def build(w,verify=False,snapshot=None):
    req=read(w/'request.json');keys(req,'goal mode query freeze')
    for k in ['goal','query','freeze']:label(req[k])
    mode=req['mode'];check(mode in ['research','spacing','legacy'],'unknown mode')
    folder=w/'out';log=[];results=[];evidence=[];blocked=False
    local=reuse.home
    try:
        reuse.home=ROOT/'.reuse-local'
        with contextlib.redirect_stdout(io.StringIO()) as buf:reuse.search(req['query'])
    finally:reuse.home=local
    hits=buf.getvalue().strip().splitlines()[:6]
    if verify:
        hits=snapshot
    elif (w/'.reuse-local'/'lessons.jsonl').exists():
        rows=(w/'.reuse-local'/'lessons.jsonl').read_text(encoding='utf8').splitlines()
        hits=[x for x in reversed(rows) if req['query'].lower() in x.lower()][:2]+hits
    if mode=='spacing':
        policy=read(w/'policy.json');keys(policy,'unit min_m ids locked source')
        label(policy['source']);check(policy['unit']=='m' and number(policy['min_m']) and policy['min_m']>0,'policy unit/threshold')
        ids=policy['ids'];check(type(ids)==list and len(set(ids))==len(ids)>=2,'bad id set')
        for k in ids:label(k)
        check(type(policy['locked'])==dict and set(policy['locked'])<=set(ids),'bad locks')
        data=read(w/'input.json');keys(data,'unit plans')
        check(data['unit']=='m' and type(data['plans'])==list and data['plans'],'empty plans or units')
        evidence=[policy,data]
        for plan in data['plans']:
            results.append(geometry(plan,policy) if verify else cached(folder,'spacing',[policy,plan],lambda:geometry(plan,policy),log))
        check(len(set(r['id'] for r in results))==len(results),'duplicate candidate')
        blocked=not any(r['spacing_only'] for r in results)
        scope='仅轴对齐矩形外包净距。通过者可进入后续验证，不得作为合规方案。冻结以policy.locked为准，人工复核文字要求。'
    elif mode=='legacy':
        data=read(w/'input.json');evidence=[data]
        results=legacy(data) if verify else cached(folder,'legacy',data,lambda:legacy(data),log)
        blocked=any(r['distinct']!=r['ids'] for r in results.values())
        scope='仅核同方案四角点集合重复，不证明停车可用。'
    else:
        scope='仅复用检索，候选未自动授权或运行。'
        blocked=all(x.startswith('NO MATCH') for x in hits)
    body=dict(request=req,scope=scope,stage='BLOCKED' if blocked else 'REVIEW_REQUIRED',results=results,
              sources_untrusted=hits,inputs=hashof(evidence),engine=hashof([Path(__file__).read_text(encoding='utf8'),(ROOT/'reuse.py').read_text(encoding='utf8')]))
    if mode=='spacing': body['policy']=policy
    rid=hashof(body)
    return rid,body,log
def run(w):
    save(w/'out'/'current.json',{'status':'INVALID'})
    rid,b,log=build(w);d=w/'out'/rid
    save(d/'evidence.json',b)
    sample=dict(run_id=rid,decision='REVISE' if b['stage']=='BLOCKED' else 'PENDING',reviewer='',reason='',test='',lesson='')
    save(d/'review.template.json',sample)
    save(w/'out'/'current.json',dict(status=b['stage'],run_id=rid,steps=log))
    print(b['stage'],d,' '.join(log))
    return int(b['stage']=='BLOCKED')
def review(w):
    prior=read(w/'out'/'current.json')['run_id']
    check(len(prior)==64 and all(c in '0123456789abcdef' for c in prior),'bad id')
    d=w/'out'/prior
    rid,b,_=build(w,True,read(d/'evidence.json')['sources_untrusted'])
    check(read(w/'out'/'current.json').get('run_id')==rid and read(d/'evidence.json')==b,'stale evidence, rerun')
    r=read(w/'review.json');keys(r,'run_id decision reviewer reason test lesson')
    for x in r.values():label(x)
    check(r['run_id']==rid and r['decision'] in ('ACK_SCOPE','REVISE'),'stale review or bad decision')
    check(b['stage']!='BLOCKED' or r['decision']=='REVISE','cannot override BLOCKED')
    dest=d/('review-'+hashof(r)+'.json')
    if not dest.exists():
        reuse.write('lessons.jsonl',dict(status='DRAFT',trigger=b['request']['query'],lesson=r['lesson'],test=r['test'],run_id=rid))
        save(dest,r)
    save(w/'out'/'review-status.json',dict(run_id=rid,decision=r['decision'],release=False))
    print('RECORDED',r['decision'],dest,'NO RELEASE')
    return int(r['decision']=='REVISE')
def init(w):
    w.mkdir(parents=True,exist_ok=True)
    check(not any(w.iterdir()),'use empty folder')
    save(w/'request.json',dict(goal='比较建筑净距，异常项退回',mode='spacing',query='建筑间距',freeze='A固定，最小间距取示例策略'))
    save(w/'policy.json',dict(unit='m',min_m=10,source='synthetic demo only',ids=['A','B'],locked={'A':[0,0,5,5]}))
    save(w/'input.json',dict(unit='m',plans=[dict(id='S'+str(i),buildings=dict(A=[0,0,5,5],B=[x,0,5,5])) for i,x in enumerate([4,5,7,15])]))
def main():
    check(len(sys.argv)==3,'python flow.py init|run|review DIRECTORY')
    w=Path(sys.argv[2]).resolve();reuse.home=w/'.reuse-local'
    return {'init':init,'run':run,'review':review}[sys.argv[1]](w)
if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError) as e:
        print('INVALID',e);sys.exit(2)
