import sys,subprocess,tempfile,json
from pathlib import Path
from flow import read,save
def suite(w):
    def call(op,expect=0):
        p=subprocess.run([sys.executable,str(Path(__file__).with_name('flow.py')),op,str(w)],capture_output=True)
        if p.returncode!=expect:raise RuntimeError((op,p.stdout,p.stderr))
    def status():return read(w/'out/current.json')
    def require(x):
        if not x:raise RuntimeError('wrong output')
    call('init');call('run')
    require(status()['steps'].count('spacing RUN')==4)
    def results():return read(w/'out'/status()['run_id']/'evidence.json')['results']
    require([s['pairs'][0]['status'] for s in results()]==['OVERLAP','TOUCH','SHORT','CLEAR'])
    call('run');require(status()['steps'].count('spacing HIT')==4)
    r=dict(run_id=status()['run_id'],decision='ACK_SCOPE',reviewer='test fixture',reason='scope only',test='repeat',lesson='sample')
    save(w/'review.json',r)
    p=w/'input.json';x=read(p);x['plans'][0]['buildings']['B'][0]=3
    save(p,x);call('review',2);call('run');require(status()['steps'].count('spacing HIT')==3)
    call('review',2);r.update(run_id=status()['run_id']);save(w/'review.json',r);call('review')
    x['plans'].pop();save(p,x);call('run',1)
    r.update(run_id=status()['run_id']);save(w/'review.json',r);call('review',2)
    r.update(decision='REVISE');save(w/'review.json',r);call('review',1);call('review',1)
    require(len((w/'.reuse-local/lessons.jsonl').read_text(encoding='utf8').splitlines())==2)
    x['plans'][0]['buildings']['A'][0]=1;save(p,x);call('run',2)
    x['plans']=[];save(p,x);call('run',2);require(status()['status']=='INVALID')
    q=read(w/'request.json');q.update(mode='legacy');save(w/'request.json',q)
    a=[[0,0],[2,0],[2,5],[0,5]]
    save(p,dict(stalls=[dict(plan='X',id='1',corners=a),dict(plan='X',id='2',corners=a[::-1])]))
    call('run',1);require(results()['X']['distinct']==1)
    q.update(mode='research',query='CAD');save(w/'request.json',q);call('run')
    print('PASS: cold 4, warm 0, edited 1; geometry, stale, locks, empty, review, dedup, research')
with tempfile.TemporaryDirectory() as tmp:suite(Path(tmp)/'demo')

