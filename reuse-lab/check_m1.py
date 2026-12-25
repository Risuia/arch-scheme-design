import tempfile,subprocess,sys
from pathlib import Path
from flow import save,read,init,check
with tempfile.TemporaryDirectory() as tmp:
    w=Path(tmp);init(w)
    def put(k,x):save(w/(k+'.json'),x)
    def test(exitcode,state):
        p=subprocess.run([sys.executable,str(Path(__file__).with_name('m1.py')),str(w)],capture_output=True)
        r=read(w/'m1/current.json')
        check(p.returncode==exitcode and r['state']==state and not r['release'],(r,p.stdout,p.stderr))
        return r
    rule=dict(id='C-FIRE-SEP',level='HARD',min_m=10,tol_m=.001)
    put('project_constraints',dict(constraints=[rule]));put('locked',{'A':[0,0,5,5]})
    put('target','S0');test(1,'BLOCKED')
    put('target','S3');r=test(1,'MISSING')
    ext=dict(id='S3',geometry_hash=r['geometry_hash'],rule_hash=r['rule_hash'],unit='m',min_m=10,pairs=[dict(pair=['B','A'],distance_m=10,overlap_m2=0,status='CLEAR')])
    put('gate',ext);test(1,'MISSING');put('audit',ext);test(0,'MATCH_SCOPE_ONLY')
    ext['pairs'][0].update(distance_m=9.9999,status='SHORT');put('audit',ext);test(1,'BLOCKED')
    put('audit',dict(ext,geometry_hash='old'));test(2,'INVALID')
    put('audit',dict(ext,pairs=[]));test(2,'INVALID')
    put('audit',dict(ext,pairs=ext['pairs']*2));test(2,'INVALID')
    put('audit',ext);put('locked',{'A':[0,0,8,5]});test(2,'INVALID')
    put('locked',{});put('project_constraints',dict(constraints=[rule,rule]));test(2,'INVALID')
    put('project_constraints',dict(constraints=[dict(rule,level='SOFT')]));test(2,'INVALID')
    print('PASS 11 synthetic checks')
