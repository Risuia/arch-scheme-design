"""Offline lookup, duplicate scan, local lesson capture, optional public search. Python 3.10+."""
import ast, sys, hashlib, json, re, zipfile, io, datetime, urllib.parse, urllib.request
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parent
home=Path.cwd()/'.reuse-local'
def digest(b): return hashlib.sha256(b).hexdigest()
def write(name,obj):
    home.mkdir(exist_ok=True)
    with (home/name).open('a',encoding='utf8') as f:f.write(json.dumps(obj,ensure_ascii=False)+'\n')
def scan(p):
    if p.is_dir():
        for f in sorted(p.rglob('*.py')):
            if not set(f.relative_to(p).parts)&{'.git','.venv','node_modules','__pycache__','.reuse-local'}:yield str(f.relative_to(p)),f.read_bytes()
    elif p.suffix.lower()=='.zip':
        with zipfile.ZipFile(p) as z:
            if sum(i.file_size for i in z.infolist())>500_000_000: raise ValueError('archive too large')
            for n in sorted(z.namelist()):
                if n.endswith('.py'): yield n,z.read(n)
    else:yield p.name,p.read_bytes()
def inventory(p):
    items=list(scan(p))
    if not items: raise ValueError('no Python inputs')
    key=digest(Path(__file__).read_bytes()+sys.version.encode()+json.dumps([(n,digest(b)) for n,b in items]).encode())
    out=home/(key+'.json')
    if out.exists():
        try:
            hit=json.loads(out.read_text(encoding='utf8'))
            if hit['key']==key and hit['count']==len(items) and hit.get('groups') is not None and hit.get('errors')==[]:
                print('CACHE HIT',out);return
        except (ValueError,KeyError,TypeError): pass
    groups=defaultdict(list);errors=[]
    for name,data in items:
        try:t=ast.parse(data)
        except (SyntaxError,ValueError) as e:errors.append([name,str(e)]);continue
        for node in ast.walk(t):
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.end_lineno-node.lineno>=4:
                h=digest(ast.dump(ast.Module(body=node.body,type_ignores=[])).encode())
                groups[h].append([name,node.name,node.lineno])
    g=[v for v in groups.values() if len(v)>1]
    home.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(key=key,count=len(items),groups=g,errors=errors),ensure_ascii=False,indent=2),encoding='utf8')
    print(len(items),'files',len(g),'groups',sum(len(v)-1 for v in g),'extra bodies',len(errors),'parse errors',out)
    if errors:raise SystemExit(1)
def search(q):
    aliases=['CAD DXF 块 图纸 坐标 ezdxf','车位 停车 强排 车库 车场','扫掠 货车 轨迹 倒车 转弯 车辆','立面 窗户 分割 透视 深度 facade','成组 爆炸 拆分 解组 SketchUp 嵌套','缓存 增量 重跑 额度 依赖','错配 语义 契约 模型切换 回归 评测','建筑间距 贴合 重叠 穿插 相交 shapely','视频 切镜 转码','网页 移动端 浏览器']
    q=q.lower().strip()
    if not q: raise ValueError('empty query')
    keys=set(q.split())
    for a in aliases:
        if any(t in q for t in a.lower().split()):keys.update(a.lower().split());keys.update(t+' ' for t in a.lower().split() if t in q)
    hits=[]
    for f in [root/'catalog.md',root/'lessons.md',home/'lessons.jsonl',home/'inbox.jsonl']:
        if not f.exists():continue
        for row in f.read_text(encoding='utf8').splitlines():
            if not (' | ' in row or row.startswith('{')):continue
            s=row.lower();score=sum(k in s for k in keys)+sum(3 for t in keys if t in q and t in s)+5*(q in s)
            if score:hits.append((score,f.name,row))
    for _,f,row in sorted(hits,key=lambda x:-x[0])[:10]:print(f,row)
    if not hits:print('NO MATCH: expand keywords before building')
def discover(q):
    # Only explicitly supplied public keywords leave the computer.
    url='https://api.github.com/search/repositories?'+urllib.parse.urlencode(dict(q=q,per_page=20))
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'DesignReuseLab'}),timeout=20) as r:data=json.load(r)
    f=home/'inbox.jsonl'
    known=set(re.findall(r'https://github.com/[\w.-]+/[\w.-]+',(root/'catalog.md').read_text(encoding='utf8').lower()))
    if f.exists():known.update(json.loads(x)['url'].lower() for x in f.read_text(encoding='utf8').splitlines())
    added=0
    for x in data['items']:
        u=x['html_url']
        if u.lower() in known:continue
        write('inbox.jsonl',dict(status='UNTRUSTED_METADATA',query=q,url=u,archived=x['archived'],pushed=x['pushed_at'],license_hint=(x.get('license') or {}).get('spdx_id'),date=str(datetime.date.today())))
        known.add(u.lower());added+=1
    print(added,'new candidates; no code installed')
if __name__=='__main__':
    args=sys.argv[1:]
    if len(args)==2 and args[0]=='scan':inventory(Path(args[1]))
    elif len(args)==2 and args[0]=='find':search(args[1])
    elif len(args)==2 and args[0]=='discover':discover(args[1])
    elif len(args)==6 and args[0]=='learn' and all(x.strip() for x in args[1:]):
        write('lessons.jsonl',dict(status='DRAFT',**dict(zip(['trigger','failure','fix','test','evidence'],args[1:]))))
    else:raise SystemExit('find "关键词" | scan PATH | discover "public keywords" | learn trigger failure fix test evidence')
