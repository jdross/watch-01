"""Rebuild the watch in Blender with real materials. Units: 1 BU = 1 mm."""
import os,sys,pickle,math
RENDER=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.dirname(RENDER); os.chdir(SRC); sys.path[1:1]=[RENDER,SRC]
import numpy as np, bpy
from car import *
from gears import *
from shapely.geometry import MultiPolygon
PARTS=pickle.load(open('parts.pkl','rb'))
import shapely
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
# ---------- materials
def mat(name,rgb,rough,metal=1.,aniso=0.,noise=0.,nscale=8.,coat=0.,em=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat
    if noise:
        tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=nscale; n.inputs['Detail'].default_value=3
        mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs['To Min'].default_value=max(.03,rough-noise); mp.inputs['To Max'].default_value=rough+noise
        nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs[0],mp.inputs['Value']); nt.links.new(mp.outputs[0],b.inputs['Roughness'])
    return m
def thin_glass(name,tint,refl):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); t=nt.nodes.new('ShaderNodeBsdfTransparent'); g=nt.nodes.new('ShaderNodeBsdfGlossy'); mx=nt.nodes.new('ShaderNodeMixShader'); f=nt.nodes.new('ShaderNodeFresnel'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=refl
    t.inputs[0].default_value=(*tint,1); g.inputs['Roughness'].default_value=.02; f.inputs[0].default_value=1.5
    L=nt.links.new; L(f.outputs[0],mu.inputs[0]); L(mu.outputs[0],mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(g.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); return m
RGOLD=mat('rose',(.80,.40,.25),.27,noise=.07,nscale=3); RG2=mat('rosebough',(.82,.42,.26),.22,noise=.05,nscale=4)
YG=mat('yellow',(1.,.70,.26),.17,noise=.05,nscale=3); MOTG=mat('mottogold',(1.,.72,.28),.2)
BLK=mat('black',(.040,.043,.050),.38,noise=.06,nscale=1.5); BLK2=mat('blackring',(.022,.024,.028),.42); EAR=mat('earth',(.028,.028,.032),.5,noise=.08,nscale=3)
CAMM=mat('cam',(.10,.105,.12),.26); CAMW=mat('camtrack',(.95,.62,.36),.18)
STL=mat('steel',(.72,.73,.75),.16); CASEP=mat('casepolish',(.86,.47,.30),.10); CASES=mat('casesatin',(.78,.42,.265),.30,noise=.03,nscale=2); WGM=mat('white',(.86,.86,.85),.13)
CUB=mat('cube',(.90,.60,.34),.22); ENGG=mat('enggold',(.86,.47,.30),.14); ROTG=mat('rotgold',(.84,.44,.27),.2); NIP=mat('nip',(.50,.43,.36),.25); RUBY=mat('ruby',(.55,.01,.05),.05,metal=0,coat=1); RUB=mat('rubber',(.02,.02,.02),.6,metal=0)
MOVM=mat('movement',(.60,.60,.62),.3,noise=.05,nscale=1.2); RHOD=mat('rhod',(.6,.61,.63),.3); RHB=mat('rhodb',(.75,.76,.78),.22); TUNG=mat('tung',(.4,.4,.42),.25); DKS=mat('dksteel',(.3,.31,.33),.25); MOVB=mat('movbridge',(.52,.53,.55),.24); INK=mat('ink',(.006,.006,.007),.6,metal=0)
GLS=thin_glass('sapphire',(1,1,1),.55); GLB=thin_glass('smoked',(.80,.82,.85),.8)
BYNAME=dict(cam_wheel=CAMM,roots=RGOLD,trunk=RGOLD,earth_plate=EAR,base_ring=BLK2,motto=MOTG,hour_hand=WGM,minute_hand=WGM,crystal=GLS,back_crystal=GLB,cam_roller=RUBY,movement=MOVM,slide=CUB,reduction_wheel=CUB,case_back=CASES,crystal_gasket=RUB,back_gasket=RUB)
def mfor(p):
    if p['name'] in BYNAME: return BYNAME[p['name']]
    s=p['mat']
    return RG2 if s.startswith('Ti') else NIP if s.startswith('Nick') else BLK if s.startswith('Brass') else STL
# ---------- meshes
def clean(r):
    p=np.array(r.coords)[:-1]; k=np.hypot(*(p-np.roll(p,1,0)).T)>.002; return p[k]
def ext(name,geom,z0,z1,m,bev=.02,simp=.004,ang=35):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; h=(z1-z0)/2; bev=min(bev,h*.45)
    cu.extrude=h-bev; cu.bevel_depth=bev; cu.offset=-bev; cu.bevel_resolution=0
    for g in getattr(geom,'geoms',[geom]):
        if g.geom_type!='Polygon' or g.area<.0008: continue
        g=g.simplify(simp)
        for r in [g.exterior]+[i for i in g.interiors if Polygon(i).area>.0006]:
            p=clean(r)
            if len(p)<3: continue
            s=cu.splines.new('POLY'); s.points.add(len(p)-1); s.points.foreach_set('co',np.c_[p,np.zeros(len(p)),np.ones(len(p))].ravel()); s.use_cyclic_u=True
    o=bpy.data.objects.new(name,cu); col.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); dg.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co[2::3]+=(z0+z1)/2; me.vertices.foreach_set('co',co)
    return fin(name,me,m,ang)
def fin(name,me,m,ang=35):
    me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.set_sharp_from_angle(angle=math.radians(ang)); me.update()
    o=bpy.data.objects.new(name,me); col.objects.link(o); return o
def raw(name,v,f,m,ang=35):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(),[],np.asarray(f).tolist() if isinstance(f,np.ndarray) else f); me.validate(); return fin(name,me,m,ang)
OBJ={}
def reg(o,part,grp): o['part']=part; o['grp']=repr(grp); return o
def lathe(name,prof,m,n=300,ang=30,closed=True):
    prof=np.array(prof,float); k=len(prof); t=np.linspace(0,2*np.pi,n,endpoint=False)
    V=np.concatenate([np.c_[prof[:,0]*math.cos(a),prof[:,0]*math.sin(a),prof[:,1]] for a in t]); F=[]
    for i in range(n):
        for j in range(k if closed else k-1): F.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F); 
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); return fin(name,me,m,ang)
def relief(name,limbs,mask,base,zfun,m,res,groove=.018):
    """hand-engraved surface: every strand is a rounded ridge with bark lines along it"""
    x0,y0,x1,y1=mask.bounds; X=np.arange(x0,x1+res,res); Y=np.arange(y0,y1+res,res); H=np.full((len(Y),len(X)),-1.)
    rs=np.random.RandomState(4)
    for i,q in enumerate(limbs):
        q=np.array(q,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]
        if s[-1]<.05: continue
        t=np.linspace(0,s[-1],max(12,int(s[-1]/.05))); C=np.c_[[np.interp(t,s,q[:,j]) for j in range(3)]].T; W=C[:,2].max()/2
        ix=np.where((X>C[:,0].min()-W)&(X<C[:,0].max()+W))[0]; iy=np.where((Y>C[:,1].min()-W)&(Y<C[:,1].max()+W))[0]
        if not len(ix) or not len(iy): continue
        gx,gy=np.meshgrid(X[ix],Y[iy]); best=np.full(gx.shape,9.); S=np.zeros(gx.shape); SG=np.zeros(gx.shape)
        T_=np.gradient(C[:,:2],axis=0); T_/=np.hypot(*T_.T)[:,None]+1e-9
        for j in range(len(C)):
            dx=gx-C[j,0]; dy=gy-C[j,1]; r=np.hypot(dx,dy)/(C[j,2]/2+1e-6); k=r<best; best[k]=r[k]; S[k]=t[j]; SG[k]=(np.sign(dx*-T_[j,1]+dy*T_[j,0])*r)[k]
        lift,amp=zfun(i,len(limbs)); inn=best<1; dome=np.sqrt(np.clip(1-best**2,0,1)); w=float(np.median(C[:,2])); ph=rs.rand()*6
        lines=np.sin(SG*(3.2+5*w)+1.1*np.sin(S*1.3+ph)+ph)*.6+np.sin(SG*(8+9*w)+1.5*np.sin(S*2.1+ph*2)+ph)*.4
        h=lift+amp*dome+groove*min(1,w)*lines*dome; sub=H[np.ix_(iy,ix)]; sub[inn]=np.maximum(sub[inn],h[inn]); H[np.ix_(iy,ix)]=sub
    import shapely
    gx,gy=np.meshgrid(X,Y); ok=shapely.contains_xy(mask.buffer(-.015),gx.ravel(),gy.ravel()).reshape(gx.shape); bad=~ok|(H<0)
    pts=shapely.points(gx.ravel(),gy.ravel()); sd=shapely.distance(mask.boundary,pts).reshape(gx.shape); sd=np.where(shapely.contains_xy(mask,gx.ravel(),gy.ravel()).reshape(gx.shape),sd,-sd)
    Z=np.maximum(np.minimum(np.where(H<0,0.,H),(sd-.02)*2.2),-.12); q=ok[:-1,:-1]|ok[1:,:-1]|ok[:-1,1:]|ok[1:,1:]
    idx=np.arange(gx.size).reshape(gx.shape); F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1)[q]
    # keep the mesh from hanging outside the plate
    used=np.unique(F); mp=np.full(gx.size,-1); mp[used]=np.arange(len(used)); V=np.c_[gx.ravel(),gy.ravel(),(base+Z).ravel()][used]
    return raw(name,V,mp[F],m,80)
def relief2(name,S,mask,z0,zb,m,res=.019,seed=4):
    V,F=bark.solid(S,mask,z0,zb,res,seed); u=np.unique(F); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); return raw(name,V[u],mp[F],m,62)
def leafmesh(name,leaves,z,m):
    """each leaf: bevelled edge, faces sloping to an engraved midrib"""
    V=[];F=[]
    for g in leaves:
        for g in getattr(g,'geoms',[g]):
            if g.geom_type!='Polygon' or g.area<.03: continue
            p=np.array(g.simplify(.008).exterior.coords)[:-1]
            if Polygon(p).exterior.is_ccw is False: p=p[::-1]
            i,j=max(((i,j) for i in range(len(p)) for j in range(i)),key=lambda t:np.hypot(*(p[t[0]]-p[t[1]]))); a,b=p[i],p[j]; d=b-a; L=np.hypot(*d); d/=L; n=np.array([-d[1],d[0]])
            c=np.array([a+d*L*.5]); q=(p-a)@np.c_[d,n]; s=q[:,0]; w=np.abs(q[:,1]).max()+1e-6
            k=len(p); o=len(V); mid=a+np.outer(s,d)
            inner=mid+(p-mid)*.86
            V+=[(*v,z-.02) for v in p]+[(*v,z+.018) for v in inner]+[(*v,z-.012) for v in mid+(inner-mid)*.06]
            for e in range(k):
                f=(e+1)%k; F+=[(o+e,o+f,o+k+f,o+k+e),(o+k+e,o+k+f,o+2*k+f,o+2*k+e)]
    return raw(name,V,F,m,24)
SKIP={'cam_wheel','tree_bridge','sun','moon','stars','support_low','support_high',   # sky_add.py makes these
      'case','crystal','bezel','back_crystal','back_gasket','movement_holder','casing_clamp','casing_clamp_screw','holder_screw','back_screw'}
for p in PARTS:
    n=p['name']
    if n in SKIP: continue
    M_=mfor(p)
    if n=='trunk':
        zb=p['layers'][0][1]; reg(relief2('trunk_relief',TRS,BARK,zb,zb+.14,M_),n,'carriage'); continue
    if n=='roots':
        _g,_a,_b=p['layers'][0]; reg(ext(n,_g,_a,_b,EAR,.01),n,'fixed'); reg(relief2('roots_relief',RTS,ROOTS,3.17,3.21,M_),n,'fixed'); continue
    if n=='movement':
        import mm
        MM=dict(plate=RHOD,bridges=RHB,wheels=CUB,balance=CUB,steel=STL,chatons=ENGG,jewels=RUBY,rotor=ROTG,hub=STL)
        for q in mm.MV:
            k=q['name'][9:]; grp={'rotor':'rotor','hub':'rotor','balance':'balance'}.get(k,'base')
            for i,(g,z0,z1) in enumerate(q['layers']):
                m2=MM[k]; bv={'steel':.05,'chatons':.03,'jewels':.03,'wheels':.015,'hub':.04}.get(k,.0)
                if k=='balance' and i==1: m2=STL; bv=.005
                if k=='rotor' and i==1: m2=DKS
                if k=='hub' and i==1: m2=RUBY
                reg(ext('mv_'+k,g,z0,z1,m2,bv,.002),'movement_'+k,grp)
        continue
    if n=='case_back':
        import casegeo as CG, bmesh
        def solid(name,prof,m,k=240): return lathe(name,prof,m,k,25)
        def cut(o,c,op='DIFFERENCE'):
            md=o.modifiers.new('b','BOOLEAN'); md.object=c; md.operation=op; md.solver='EXACT'; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
        B=[tuple(q) for q in CG.back(46)]; o=solid('case_back',B+CG.INNER,CASEP)
        def drop(q): bpy.data.objects.remove(q)
        # the case back is plain: the words are in the rotor
        for a in range(CG.A0,CG.A0+360,60):
            c=lathe('cone',[(0.0005,CG.ZS),(.49,CG.ZS),(.49,-3.9),(.0005,-3.9)],CASES,48,25); c.location=(CG.RS*math.cos(math.radians(a)),CG.RS*math.sin(math.radians(a)),0); bpy.context.view_layer.update(); cut(o,c); drop(c)
        o.data.materials.clear(); o.data.materials.append(CASEP); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.data.set_sharp_from_angle(angle=math.radians(25)); reg(o,n,'fixed')
        pass
        continue
    if n=='motto':
        import lettering; T3,_=lettering.relief(lettering.letters(),s=.012); v=np.round(T3.reshape(-1,3),6); u_,ix_=np.unique(v,axis=0,return_inverse=True); f_=ix_.reshape(-1,3); f_=f_[(f_[:,0]!=f_[:,1])&(f_[:,1]!=f_[:,2])&(f_[:,2]!=f_[:,0])]
        reg(raw('letters',u_,f_,YG,24),n,'fixed'); continue
    small=n.startswith(('pinion','arbor')) ; big=n in('module_plate','tree_bridge','movement_holder','spacer_ring')
    for i,(g,a,b) in enumerate(p['layers']):
        if n=='base_ring' and i==0: pass
        bv=.008 if small else .012 if n.startswith(('bough','shoot','reduction','cam','guide','motto')) else .035 if big else .03
        m2=M_
        if n=='cam_wheel' and i==0: m2=CUB
        reg(ext(n,g,a,b,m2,bv,.002 if small else .004),n,p['grp'])
    if n=='cam_wheel':   # bare polished groove walls
        g=p['layers'][2][0]; 
        pc=sorted(g.geoms,key=lambda q:q.area); inn=[q for q in pc if q.distance(Point(0,0))<2][0]; edge=Polygon(inn.exterior)
        reg(ext('groove_floor',edge.buffer(2*RR+.02).difference(edge),.595,.606,CAMW,.002),n,'cam')
# leaves
nl=0
for k in range(6):
    for m in ((0,) if k==0 else (1,-1)):
        S=T[0] if k==0 else T[k][m]; L=S['leaves']+[l for t,q in S['items'] for l in q] if k==0 else S['leafs']; nl+=len(L)
        full=S['full']; L=[l.intersection(full.buffer(.01)) for l in L]
        reg(leafmesh(f'leaf_{k}_{m}',L,layer(k)+ZS0+TS+.006,YG),'shoot' if k==0 else f"bough_{k}_{'right' if m>0 else 'left'}",'shoot' if k==0 else ('bough',k,m))
print('leaves',nl)
# ---------- case, lugs, crown, crystal
import casegeo as CG
P2=lambda a:[tuple(q) for q in a]
_cp=P2(CG.band(30))+CG.CASEIN; reg(lathe('case',_cp+[_cp[0]],CASEP,300,30,False),'case','fixed')
_bz=P2(CG.bezel(36))+[(18.34,4.50)]+CG.BEZIN[1:]; reg(lathe('bezel',_bz+[_bz[0]],CASEP,300,24,False),'bezel','fixed')
def lugmesh():
    N=70; T=np.vstack([CG.sp(CG.TOP[1:],N)]); B=CG.sp(CG.BOT[:3],N)[::-1]
    T=np.vstack([[[y,CG.TOP[0][1]] for y in np.linspace(11.6,18.2,20)],T]); B=np.vstack([[[y,float(np.interp(y,[CG.BOT[3][0],CG.BOT[2][0]],[CG.BOT[3][1],CG.BOT[2][1]]))] for y in np.linspace(11.6,19.1,20)],B]); R=.5; rows=[]
    M=len(T)
    for i in range(M):
        rows.append((T[i],B[i],0))
    A_=CG.arc(CG.TOP[-1],CG.TIP,CG.BOT[0],41)
    for q in range(1,20): rows.append((A_[q],A_[40-q],.42*(1-math.cos(q/20*1.45))))
    V=[]; 
    for t,b,e in rows:
        h=np.hypot(*(t-b)); u=(t-b)/h; Rz=min(R,h*.48); ym=(t[0]+b[0])/2; XI=max(CG.IN,math.sqrt(max(0,18.3**2-ym**2))); w=float(CG.outer(ym))-XI; pts=[]
        for cx,cz,a0 in((w-R,h-Rz,0),(R,h-Rz,90),(R,Rz,180),(w-R,Rz,270)):
            for a in np.linspace(a0,a0+90,7): pts.append((cx+max(.02,R-e)*math.cos(math.radians(a)),cz+max(0,Rz-e)*math.sin(math.radians(a))))
        for x,s in pts: p=b+u*s; V.append((XI+x,p[0],p[1]))
    n=28; F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(rows)-1) for k in range(n)]+[tuple(range((len(rows)-1)*n,len(rows)*n))]
    return np.array(V),F
LV,LF=lugmesh()
import bmesh
for sx in(1,-1):
    for sy in(1,-1):
        c=LV*[sx,sy,1]; o=raw('lug',c,LF,CASEP,40); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); reg(o,'case','fixed')
CY=-1.20
def yz(name,g,x0,x1,m,bev):
    o=ext(name,g,x0,x1,m,bev); me=o.data; c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); me.vertices.foreach_set('co',np.c_[c[:,2],c[:,0],c[:,1]+CY].ravel()); me.update(); reg(o,'crown','fixed')
kn=Point(0,0).buffer(2.2,quad_segs=40).difference(unary_union([Point(2.25*math.cos(a),2.25*math.sin(a)).buffer(.17) for a in np.linspace(0,2*math.pi,30,endpoint=False)]))
import crown as CR
def crx(name,rows,m,closed=False,ang=40):   # rows of (x,y,z) rings about the crown axis
    n=len(rows[0]); V=[p for r_ in rows for p in r_]; F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(rows)-1) for k in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); reg(fin(name,me,m,ang),'crown','fixed')
circ=lambda x,r,n=160:[(x,r*math.cos(2*math.pi*k/n),CY+r*math.sin(2*math.pi*k/n)) for k in range(n)]
CB=CR.BODY; crx('cr_body',[circ(x,max(r,1e-4)) for x,r in CB[:CR.CAP+1]],CASEP,ang=20); crx('cr_face',[circ(x,max(r,1e-4)) for x,r in CB[CR.CAP:]],CASES,ang=20)
crx('cr_rope',[circ(CR.X0,2.2*.84,CR.N*14)]+[[(CR.X0+(CR.X1-CR.X0)*t,y,z) for y,z in CR.ring(t,14)] for t in np.linspace(0,1,22)]+[circ(CR.X1,2.2*.84,CR.N*14)],CASEP,ang=50)
reg(lathe('tubex',[(.8,0),(1.72,0),(1.8,.03),(1.83,.1),(1.86,.25),(1.95,.42),(2.1,.6),(2.3,.8),(2.5,1.1),(2.5,1.6),(.8,1.6),(.8,0)],CASEP,96,30,False),'case','fixed'); _t=bpy.data.objects[-1] if 0 else [q for q in bpy.data.objects if q.name.startswith('tubex')][0]; _c=np.empty(len(_t.data.vertices)*3); _t.data.vertices.foreach_get('co',_c); _c=_c.reshape(-1,3); _d=np.clip(_c[:,2]/1.1,0,1); _d=_d*_d*(3-2*_d); _k=np.where(_c[:,0]<0,1-.52*_d,1-.12*_d); _q=_c[:,2]+np.where(_c[:,2]>1.59,1.6,0); _t.data.vertices.foreach_set('co',np.c_[19.64-_q,_c[:,1]*.84*(1-.18*_d),_c[:,0]*.84*_k+CY].ravel()); _t.data.update(); yz('stem',Point(0,0).buffer(.8,quad_segs=20),17,19.9,STL,.02)
reg(lathe('crystal',[(0.001,4.85),(17.7,4.85),(17.815,4.827),(17.912,4.762),(17.977,4.665),(18,4.55)],GLS,200,20,False),'crystal','fixed')
reg(lathe('back_crystal',[(0.001,-2.95),(14.82,-2.95),(14.85,-2.98),(14.85,-3.50),(14.78,-3.58),(0.001,-3.585)],GLS,200,20,False),'back_crystal','fixed')
from shapely.affinity import rotate as _r
for i in range(6):
    a=math.radians(CG.A0+60*i); c=(CG.RS*math.cos(a),CG.RS*math.sin(a)); g=Point(*c).buffer(.45,quad_segs=24).difference(_r(Polygon([(c[0]-.6,c[1]-.07),(c[0]+.6,c[1]-.07),(c[0]+.6,c[1]+.07),(c[0]-.6,c[1]+.07)]),35+i*49,origin=c)); reg(ext('bs',g,-3.06,-2.76,STL,.05,.002),'back_screw','fixed'); reg(ext('bs2',Point(*c).buffer(.45),-2.94,-2.72,STL,.0),'back_screw','fixed')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RENDER,'watch.blend'),compress=False)
print('objects',len(bpy.data.objects),'faces',sum(len(o.data.polygons) for o in bpy.data.objects))
