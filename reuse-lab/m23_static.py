"""R2 flattened DXF, metres only. Static screening, not circulation approval."""
import sys,ezdxf,json,hashlib,itertools
from pathlib import Path
from collections import defaultdict
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union,nearest_points
def need(x):
    if not x:raise ValueError('Unsupported DXF or ambiguous identity')
def run(path,out):
    path=Path(path);out=Path(out);out.mkdir(exist_ok=True,parents=True)
    d=ezdxf.readfile(path);need(d.units==6);m=d.modelspace();L=defaultdict(list)
    for e in m:
        need(e.dxftype() in ('TEXT','LWPOLYLINE'))
        if e.dxftype()=='TEXT' or e.dxf.layer=='TRUCK_PATH':continue
        need(e.closed and not e.has_arc and e.dxf.extrusion.isclose((0,0,1)))
        p=Polygon(e.get_points('xy'));need(p.is_valid and p.area>0);L[e.dxf.layer].append(p)
    def named(k,t):
        b={}
        for p in L[k]:
            name,=[e.dxf.text.split()[0] for e in m.query('TEXT') if e.dxf.layer==t and p.contains(Point(e.dxf.insert.x,e.dxf.insert.y))]
            need(name not in b);b[name]=p
        return b
    B=named('BUILDING','TEXT');S=named('STALLS','STALL_ID')
    need(set(B)=={'F1','F2','O'} and S and len(L['CONTROL_5M'])==3)
    site,=L['SITE'];inner,outer=sorted(L['ROAD'],key=lambda p:p.area);need(outer.contains(inner))
    road=outer.difference(inner)
    for k in ['AISLE','YARD','PLAZA','GREEN','TRUCK_SWEEP']:need(L[k])
    layers={'ROAD':road,'BUILDING':unary_union(list(B.values())),**{k:unary_union(L[k]) for k in ['AISLE','YARD','PLAZA','GREEN','TRUCK_SWEEP']}}
    def hits(p,objs):return {k:round(p.intersection(v).area,7) for k,v in objs.items() if p.intersection(v).area>1e-8}
    def mark(p,msg):
        m.add_lwpolyline(p.exterior.coords[:-1],close=True,dxfattribs={'layer':'M23_CHECK','color':1})
        m.add_text(msg,height=.42,dxfattribs={'layer':'M23_CHECK','color':1}).set_placement(p.centroid.coords[0])
    d.layers.add('M23_CHECK',color=1)
    pairs=[];flags=[]
    for i,j in itertools.combinations(B,2):
        p,q=B[i],B[j];gap=p.distance(q)
        pairs.append([i,j,gap,p.intersection(q).area])
        if gap<10:
            flags.append(i+'-'+j);a,b=nearest_points(p,q)
            m.add_line(a.coords[0],b.coords[0],dxfattribs={'layer':'M23_CHECK','color':1})
            mark(p,f'{i}-{j} {gap:.4f}m')
    stalls={}
    for k,p in S.items():
        h=hits(p,layers);others=hits(p,{i:q for i,q in S.items() if i!=k})
        gap=min(p.distance(q) for q in B.values())
        adj=[i for i,q in enumerate(L['AISLE'],1) if p.boundary.intersection(q.boundary).length>1e-6]
        row=dict(area=p.area,outside=p.difference(site).area,overlaps=h,other_stalls=others,building_distance=gap,within5=gap<5,aisle_edges=adj)
        stalls[k]=row
        if h or others or gap<5 or not adj or row['outside']>1e-8:flags.append(k);mark(p,k+' CHECK')
    ctrl={};building={}
    for k,p in B.items():
        old,=[q for q in L['CONTROL_5M'] if q.contains(p.centroid)]
        new=p.buffer(5,join_style=2)
        ctrl[k]=new.symmetric_difference(old).area
        if ctrl[k]>0.01:m.add_lwpolyline(new.exterior.coords[:-1],close=True,dxfattribs={'layer':'M23_CHECK','color':6})
        building[k]=hits(p,{i:q for i,q in layers.items() if i!='BUILDING'})
    lanes=[dict(index=i,road_area=q.intersection(road).area,road_gap=q.distance(road),outside=q.difference(site).area,conflicts=hits(q,{k:v for k,v in layers.items() if k not in ('ROAD','AISLE')})) for i,q in enumerate(L['AISLE'],1)]
    result=dict(source=hashlib.sha256(path.read_bytes()).hexdigest(),release=False,reachability='UNVERIFIED',pairs=pairs,buildings=building,control_delta_m2=ctrl,flags=flags,stalls=stalls,lanes=lanes)
    dest=out/'diagnostic.dxf';need(dest.resolve()!=path.resolve())
    d.saveas(dest);need(len(ezdxf.readfile(dest).modelspace())==len(m))
    (out/'static.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
    print(pairs,building,ctrl,flags,lanes)
    print([(k,round(r['building_distance'],3),r['overlaps'],r['aisle_edges']) for k,r in stalls.items() if k in flags])
    return 1 if flags or any(building.values()) or max(ctrl.values())>.01 or any(v['conflicts'] or v['road_gap']>0 or v['outside']>0 for v in lanes) else 0
if __name__=='__main__':sys.exit(run(*sys.argv[1:]))
