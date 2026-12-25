"""Offline M1 receipt. python receipt.py current.json entry_summary.json adapter_log.json ARCHIVE"""
import hashlib,json,math,sys,itertools
from pathlib import Path

def require(ok,msg):
    if not ok:raise ValueError(msg)
def unique(items):
    d=dict(items);require(len(d)==len(items),'duplicate key');return d
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'),object_pairs_hook=unique)
def encode(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def signature(c,s,a):
    # Stable over cache hits, time and local paths. Keep failures even with missing fields.
    def omit(x,fields):return {k:v for k,v in x.items() if k not in fields}
    data=[omit(c,{'execution_ms','run_steps'}),omit(s,{'execution_ms','generated','paths','run_steps'}),
          omit(a,{'root','adapter_total_ms','generated','gate','audit'}),
          *[omit(a.get(k,{}),{'execution_ms'}) for k in ['gate','audit']]]
    return hashlib.sha256(encode(data).encode()).hexdigest()
def verify(c,s,a):
    for k in ['id','state','release','run_id','tol_m','rows','missing']:
        require(c[k]==s[k],'summary '+k)
    require(c['state']=='MATCH_SCOPE_ONLY' and c['release'] is False and s['release'] is False and s['exit']==0 and s['anomalies']==[] and c['missing']==[],'not clean scope')
    require(a['target']==c['id'] and c['target_rechecks']>=1,'target')
    for k in ['geometry_hash','rule_hash','external_hashes']:require(s['binding'][k]==c[k],k)
    require(set(c['external_hashes'])=={'gate','audit'},'missing hash')
    for h in [c[k] for k in ('run_id','geometry_hash','rule_hash','source_hash')]+list(c['external_hashes'].values()):
        require(isinstance(h,str) and len(h)==64 and all(ch in '0123456789abcdef' for ch in h),'bad hash')
    g=a['gate'];u=a['audit'];raw=g['raw_check']
    for source in [g,u]:
        for k in ('geometry_hash','rule_hash'):require(source['binding'][k]==c[k],'adapter '+k)
        require(source['source']['sha256']==a['geometry']['source'][c['id']]['source_sha256'],'source')
    require(g['gate_passed'] is True and g['hard_failures']==[] and u['audit_input_fatal']==[] and raw['BLD-SEP_passed'] is True and raw['BLD-OVERLAP_passed'] is True,'producer error')
    rule=a['constraints']['mapped'];m=rule['min_m'];t=c['tol_m']
    require(rule['id']=='C-FIRE-SEP' and rule['level']=='HARD' and rule['unit']=='m' and rule['tol_m']==t and 0<=t<m,'rule')
    pairs=a['constraints']['pairs_equivalence'];expected=set(itertools.combinations(['F1','F2','O'],2))
    require(pairs['equivalent_uniform_threshold'] is True,'nonuniform')
    for seq in [pairs['source_pairs'],pairs['all_unordered_pairs_of_ids'],[r['pair'] for r in c['rows']]]:
        require(len(seq)==3 and {tuple(sorted(x)) for x in seq}==expected,'pair coverage')
    edges=[]
    for r in c['rows']:
        pair=tuple(sorted(r['pair']));name='-'.join(pair);v=u['exact_values'][name];f=u['cross_check_findings'][name]
        require(f['fire_sep_status']==f['overlap_status']=='CONFIRMED' and not r['differences'],'finding '+name)
        require(r['gate'][:2]==[raw['BLD-SEP'][name],raw['BLD-OVERLAP'][str(pair)]] and r['audit'][:2]==[v['distance_m'],v['overlap_m2']],'raw '+name)
        for k in ('reuse','gate','audit'):
            d,area,st=r[k]
            require(type(d) in (int,float) and math.isfinite(d) and d>=m and area==0 and st=='CLEAR' and abs(d-r['reuse'][0])<=t,'measurement '+name)
        if min(r[k][0] for k in ('reuse','gate','audit'))-m<=t:edges.append(name)
    return edges
def main():
    c,s,a=[read(x) for x in sys.argv[1:4]]
    key=signature(c,s,a);folder=Path(sys.argv[4])/key
    result=dict(comparison_id=key,run_id=c.get('run_id'),release=False,scope='R2 spacing records only')
    try:
        result.update(boundary_pairs=verify(c,s,a),status='CONSISTENT_SCOPE_ONLY')
    except (ValueError,KeyError,TypeError,IndexError) as e:
        result.update(status='HOLD',reason=str(e))
    folder.mkdir(parents=True,exist_ok=True)
    for name,obj in [('current',c),('entry_summary',s),('adapter_log',a),('receipt',result)]:
        p=folder/(name+'.json')
        if not p.exists():p.write_text(encode(obj),encoding='utf8')
    require(signature(*(read(folder/(n+'.json')) for n in ['current','entry_summary','adapter_log']))==key and read(folder/'receipt.json')==result,'archive mismatch')
    print(encode(result));return int(result['status']=='HOLD')
if __name__=='__main__':
    try:sys.exit(main())
    except Exception as e:print('INVALID',e);sys.exit(2)
