"""R2 sample only: local single-arc screening, m; not traffic approval."""
from pathlib import Path
from collections import defaultdict
import ezdxf,sys,json,math
from shapely.geometry import Polygon,Point,box,MultiPoint
from shapely.ops import unary_union as U
from shapely.affinity import rotate

def load(f):
 d=ezdxf.readfile(f);L=defaultdict(list);m=d.modelspace()
 if d.units!=6:raise ValueError('need metres')
 for e in m.query('LWPOLYLINE'):
    if e.dxf.layer not in ['SITE','BUILDING','ROAD','STALLS','GREEN','PLAZA','YARD','AISLE','CONTROL_5M']:continue
    p=Polygon(e.get_points('xy'))
    if not p.is_valid or not e.closed or e.has_arc:raise ValueError('unsupported')
    L[e.dxf.layer].append(p)
 def ids(k,t):
    out={}
    for p in L[k]:
        name,=[e.dxf.text.split()[0] for e in m.query('TEXT') if e.dxf.layer==t and p.contains(Point(e.dxf.insert.x,e.dxf.insert.y))]
        if name in out:raise ValueError(name)
        out[name]=p
    return out
 return d,L,ids('BUILDING','TEXT'),ids('STALLS','STALL_ID')
def run(root,out):
 root=Path(root);out=Path(out);out.mkdir(exist_ok=True,parents=True)
 f,=root.glob('R2*联动*.dxf');g,=root.glob('M23*诊断*.dxf')
 d,L,b,s=load(f);_,K,c,t=load(g)
 if set(b)!=set(c) or set(s)!=set(t) or len(s)!=16:raise ValueError('identity')
 changes={k:U(L[k]).symmetric_difference(U(K[k])).area for k in L}
 print(changes)
 src=json.loads((root/'identity_buildings.json').read_text(encoding='utf-8-sig'))
 base={r['id']:box(*r['bbox']) for r in src['R2']['objects']}
 inner,outer=sorted(L['ROAD'],key=lambda p:p.area);road=outer-inner
 m=d.modelspace();d.layers.add('TURN_TEST',color=1)
 def draw(p,color):
    for q in getattr(p,'geoms',[p]):
        if q.geom_type=='Polygon':m.add_lwpolyline(q.exterior.coords[:-1],close=True,dxfattribs={'layer':'TURN_TEST','color':color})
 def report(o):
    return dict(distance=o.distance(b['F2']),plaza=o.intersection(U(L['PLAZA'])).area,green=o.intersection(U(L['GREEN'])).area,outside=(o-inner.buffer(-5,join_style=2)).area,P11=o.distance(s['P11']),P15=o.distance(s['P15']))
 print(report(base['O']),report(b['O']))
 print('rotation delta',rotate(base['O'],10,origin='centroid').symmetric_difference(b['O']).area)
 lanes=L['AISLE'];obstacles=U(L['GREEN']+L['YARD']+L['PLAZA']+L['BUILDING'])
 drive=U([road]+lanes).difference(obstacles)
 results=[]
 for name,p in sorted(s.items()):
    i,=[i for i,q in enumerate(lanes) if q.boundary.intersection(p.boundary).length>1]
    q=lanes[i];seg=q.boundary.intersection(p.boundary)
    v=complex(seg.centroid.x-p.centroid.x,seg.centroid.y-p.centroid.y);v/=abs(v)
    # front facing aisle. 4.6 x 1.8, rear overhang 0.9, wheelbase 2.7, front 1.0
    start=complex(p.centroid.x,p.centroid.y)-1.4*v
    free=U([drive,p]).difference(U([x for n,x in s.items() if n!=name]))
    def poses(R,k,h):
        for j in range(91):
            a=math.radians(j);u=v*complex(math.cos(a),h*math.sin(a))
            z=start+v*complex(k+R*math.sin(a),h*R*(1-math.cos(a)))
            yield Polygon([(w.real,w.imag) for w in [z+u*complex(x,y) for x,y in [(-.9,-.9),(3.7,-.9),(3.7,.9),(-.9,.9)]]])
    def fits(space,r,k,h):
        gen=poses(r,k,h);first=next(gen);parked=next(poses(r,0,h))
        if not space.covers(U([parked,first]).convex_hull.buffer(.001)):return False
        last=first
        for pos in gen:
            if not space.covers(U([last,pos]).convex_hull.buffer(.001)):return False
            last=pos
        return True
    passing=[]
    for r in (4.5,5.,5.5):
        for h in (1,-1):
            for k in [j/4 for j in range(17)]:
                if fits(free,r,k,h):passing.append([r,k,h])
    row=dict(id=name,aisle=i+1,gap=q.distance(road),passing=len(passing),sample=passing[:1])
    if i in (2,3,4,5):
        x,y,X,Y=q.bounds
        extra=box(x-3,y,X+3,Y) if i in (2,3) else box(x,y-3,X,Y+3)
        bridge=box(6.8,49.4,7.4,55.4) if i==2 else box(15.2,7,21.2,7.75) if i==5 else q
        for title,reg in [('link',bridge),('wide',extra)]:
            area=reg.difference(U([drive,p]))
            region=U([free,reg.intersection(L['SITE'][0]).difference(obstacles)]).difference(U([x for n,x in s.items() if n!=name]))
            row[title]=[sum(fits(region,r,j/4,h) for r in (4.5,5,5.5) for h in (-1,1) for j in range(17)),area.area,area.intersection(obstacles).area]
        if row['wide'][0]:
            def option(r,k,h):
                path=list(poses(r,k,h))
                arc=U([U([a,b]).convex_hull for a,b in zip(path,path[1:])]+[U([next(poses(r,0,h)),path[0]]).convex_hull]).buffer(.001)
                add=arc.difference(free)
                return add.area,add,r,k,h
            cost,add,r,k,h=min((option(r,j/4,h) for r in (4.5,5,5.5) for h in (-1,1) for j in range(17) if fits(region,r,j/4,h)),key=lambda z:z[0])
            draw(add,2)
            row['local_extra_m2']=cost
            row['alternative']=[r,k,h]
            for j,pos in enumerate(poses(r,k,h)):
                if j%15==0:draw(pos,5)
        print(row)
    results.append(row)
    draw(p,1 if not passing else 4)
    if passing and name=='P05':
        for j,pos in enumerate(poses(*passing[0])):
            if j%15==0:draw(pos,3)
 print([(r['id'],r['passing']) for r in results])
 for idx,test in [(2,box(6.8,49.4,7.4,55.4)),(5,box(15.2,7,21.2,7.75))]:
    print(idx+1,test.intersection(road).area,test.intersection(obstacles).area)
    draw(test,6)
 d.saveas(out/'turn_check.dxf')
 if len(ezdxf.readfile(out/'turn_check.dxf').modelspace())!=len(m):raise ValueError('export')
 (out/'turn.json').write_text(json.dumps(dict(release=False,changes=changes,baseline_bbox=report(base['O']),rotated=report(b['O']),tests=results),indent=2))
if __name__=='__main__':run(*sys.argv[1:])
