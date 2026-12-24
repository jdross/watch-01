import pickle,os
P=pickle.load(open('parts.pkl','rb')); os.makedirs('out/dxf',exist_ok=True)
import numpy as np
def ents(g,layer):
    s=[]
    for q in getattr(g,'geoms',[g]):
        for r in [q.exterior]+list(q.interiors):
            p=np.array(r.coords)[:-1]; m=(p.max(0)+p.min(0))/2; d=np.hypot(*(p-m).T)
            if len(p)>40 and d.max()-d.min()<1e-3: s.append(f"0\nCIRCLE\n8\n{layer}\n10\n{m[0]:.5f}\n20\n{m[1]:.5f}\n30\n0\n40\n{d.max():.5f}")
            else: s.append(f"0\nPOLYLINE\n8\n{layer}\n66\n1\n70\n1\n10\n0\n20\n0\n30\n0\n"+"\n".join(f"0\nVERTEX\n8\n{layer}\n10\n{x:.5f}\n20\n{y:.5f}\n30\n0" for x,y in p)+f"\n0\nSEQEND\n8\n{layer}")
    return s
from car import *
P_=__import__('geo').P
P=pickle.load(open('parts.pkl','rb'))
def veins(name):
    k=0 if name=='shoot' else int(name[6]); S=T[0] if k==0 else T[k][1 if name.endswith('right') else -1]
    LV=[]
    if k==0: LV=S['leaves']+[l for _,q in S['items'] for l in q]
    else: LV=S['leafs']
    o=[]
    for l in LV:
        c=list(l.minimum_rotated_rectangle.exterior.coords)[:4]; e=[math.dist(c[i],c[(i+1)%4]) for i in range(4)]; i=0 if e[0]<e[1] else 1
        a=np.array([(c[i][j]+c[(i+1)%4][j])/2 for j in(0,1)]); b=np.array([(c[(i+2)%4][j]+c[(i+3)%4][j])/2 for j in(0,1)]); o.append((a+(b-a)*.16,b-(b-a)*.16))
    return o
def path3(pts,layer,closed=0): return "0\nPOLYLINE\n8\n%s\n66\n1\n70\n%d\n10\n0\n20\n0\n30\n0\n"%(layer,closed)+"\n".join(f"0\nVERTEX\n8\n{layer}\n10\n{x:.5f}\n20\n{y:.5f}\n30\n0" for x,y in pts)+f"\n0\nSEQEND\n8\n{layer}"
if __name__=='__main__':
    os.system('rm -f out/dxf/*'); n=0
    for p in P:
        if p['name'] in ('case','bezel','case_back'): continue      # turned and milled shapes: STEP only
        if p['name'].endswith('_left') and p['name'][:5]!='bough' or p['name']=='movement': continue
        zmin=min(a for _,a,_ in p['layers']); L=[]
        for i,(g,a,b) in enumerate(p['layers']): L+=ents(g,f"Z{round((a-zmin)*1000):04d}_TO_{round((b-zmin)*1000):04d}_UM")
        if p['name'][:5]=='bough' or p['name']=='shoot': L+=[path3(v,'ENGRAVE_VEIN_WIDTH_60_DEPTH_30_UM') for v in veins(p['name'])]
        if p['grp'][0]=='bough':
            a=next(a for a in A if a['k']==p['grp'][1]); m=p['grp'][2]; L.append(path3([(m*x,y) for x,y in (P_(a,a['Rr']+.05,a['dc']),P_(a,a['Ro']-.05,a['dc']))],'ENGRAVE_INDEX_LINE_30_UM'))
        if p['name']=='cam_wheel':
            L.append(path3([((3+LIFT*(1-grow(h)))*math.cos(math.radians(-90+15*(h-18))),(3+LIFT*(1-grow(h)))*math.sin(math.radians(-90+15*(h-18)))) for h in np.arange(6,30,.05)],'ROLLER_CENTER_PATH',1))
        if p['name']=='cam_wheel' and 'sky' in p['title']:      # engraved rays around the sun and the two lines between which the bronze fades out
            import sky as SK; from shapely.geometry import LineString; from shapely.ops import unary_union
            face=Point(0,0).buffer(15.88,quad_segs=90).difference(Point(0,0).buffer(1.28)).difference(SK.G).difference(SK.SUNG.buffer(.04)); ss=lambda v:min(1,max(0,(v+.02)/.64)); w=lambda x,y:(lambda t:t*t*(3-2*t))(ss(x/(math.hypot(x,y)+4.5)))
            for k in range(100):
                a=2*math.pi*k/100; pts=[(12.35+r*math.cos(a),r*math.sin(a)) for r in np.arange(1.5,29,.05)]; pts=[q for q in pts if math.hypot(*q)<15.88 and w(*q)>.05]
                if len(pts)<3: continue
                line=LineString([pts[0],pts[-1]]); g=line.intersection(face); gf=line.intersection(SK.G.buffer(-.02))
                for s in getattr(gf,'geoms',[gf]):
                    if s.length>.05: L.append(path3(list(s.coords),'LASER_SKY_RAY_GROOVE_FLOOR_DEPTH_10_UM'))
                for s in getattr(g,'geoms',[g]):
                    if s.length>.05: L.append(path3(list(s.coords),'ENGRAVE_SKY_RAY_DEPTH_20_UM_FADING_WITH_BRONZE'))
            for lv,nm in((.95,'BRONZE_FULL_TOWARDS_SUN'),(.05,'BRONZE_ENDS_BLACK_BEYOND')):
                c=[]
                for y in np.arange(-15.8,15.81,.2):
                    xm=math.sqrt(max(0,15.88**2-y*y)); xs=np.linspace(-1,xm,400); v=[w(x,y) for x in xs]; i=next((i for i,q in enumerate(v) if q>lv),None)
                    if i is not None: c.append((xs[i],y))
                L.append(path3(c,nm))
        if p['name']=='tree_bridge' and os.path.exists('signature.wkt'):      # signature on the front ridge
            import shapely.wkt as _w; L+=ents(_w.loads(open('signature.wkt').read()),'LASER_MARK_SIGNATURE')
        if p['name'] in('module_screw','locating_pin','carriage_screw','back_screw','holder_screw'):
            L=[]; g0=p['layers'][0][0]; c=max(g0.geoms,key=lambda q:q.centroid.y).centroid
            for i,(g,a_,b_) in enumerate(p['layers']): L+=ents(min(g.geoms,key=lambda q:q.distance(c)),f"Z{round((a_-zmin)*1000):04d}_TO_{round((b_-zmin)*1000):04d}_UM")
        open(f"out/dxf/{p['no']}_{p['name'].replace('_right','') if p['name'][:5]!='bough' else p['name']}.dxf",'w').write("0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n9\n$INSUNITS\n70\n4\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n"+"\n".join(L)+"\n0\nENDSEC\n0\nEOF\n"); n+=1
    print(n,'dxf')
