"""Adds the sky and the hills to the finished mesh: run after export.py. Adds the 24-hour wheel, the bridge and the ruby supports to web/watch.bin."""
import os,sys,json,math,pickle
RENDER=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.dirname(RENDER); os.chdir(SRC); sys.path[1:1]=[RENDER,SRC]
import numpy as np, shapely
import sky as SK
P={p['name']:p for p in pickle.load(open('parts.pkl','rb'))}
geoms=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1e-5]
def tri(g):
    V=np.array([t.exterior.coords[:3] for q in geoms(g) for t in shapely.constrained_delaunay_triangles(q).geoms]).reshape(-1,2)
    return V,np.arange(len(V)).reshape(-1,3)
def ext(g,z0,z1,b=.03):
    """prism with a bevelled top edge; flat normals"""
    g=g.simplify(.003); inn=g.buffer(-b,join_style=2); T=[]
    v,f=tri(inn); T.append(np.c_[v,np.full(len(v),z1)][f])
    br=g.difference(inn); v,f=tri(br); d=shapely.distance(g.boundary,shapely.points(v)); z=np.where(d<b*.5,z1-b,z1); t=np.c_[v,z][f]; T.append(t)
    for q in geoms(g):
        for r in [q.exterior]+list(q.interiors):
            p=np.array(r.coords); a=p[:-1];c=p[1:]; k=np.ones(len(a)); A0=np.c_[a,k*z0];A1=np.c_[a,k*(z1-b)];C0=np.c_[c,k*z0];C1=np.c_[c,k*(z1-b)]
            T+= [np.stack([A0,C0,C1],1),np.stack([A0,C1,A1],1)]
    T=np.concatenate(T); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(n,axis=1); T=T[l>1e-10]; n=(n[l>1e-10].T/l[l>1e-10]).T
    up=n[:,2]<-1e-6; n[up]*=-1
    return T.reshape(-1,3),np.repeat(n,3,0)
def dome(x,y,r,z0,z1,n=96,m=14):
    V=[];N=[];g=[]
    for i in range(m+1):
        t=i/m; rr=r*math.sin(t*math.pi/2); zz=z0+(z1-z0)*math.cos(t*math.pi/2)
        for k in range(n):
            a=2*math.pi*k/n; V.append((x+rr*math.cos(a),y+rr*math.sin(a),zz)); s=(z1-z0)/r*math.tan(min(t,.97)*math.pi/2); nn=np.array([s*math.cos(a),s*math.sin(a),1]); N.append(nn/np.linalg.norm(nn))
    F=[]
    for i in range(m):
        for k in range(n): a=i*n+k;b=i*n+(k+1)%n;c=a+n;d=b+n; F+=[(a,c,d),(a,d,b)]
    F=np.array(F).ravel(); return np.array(V)[F],np.array(N)[F]
W=RENDER+'/web/'; ME=json.load(open(W+'watch.json')); B=open(W+'watch.bin','rb').read(); o=[]; blob=bytearray()
NEW=('cam_wheel','tree_bridge','sun','moon','stars','support_low','support_high','signature')
K,F="'cam'","'fixed'"
for m in ME:
    if m['part'] in NEW: continue
    n=m['v']*24+m['i']*4; o.append(dict(m,off=len(blob))); blob+=B[m['off']:m['off']+n]
def put(part,grp,m,VN):
    X=np.c_[VN[0],VN[1]].astype(np.float32); u,ix=np.unique(np.round(X,4),axis=0,return_inverse=True); ix=ix.astype(np.uint32).ravel()
    o.append(dict(part=part,grp=grp,mat=m,v=len(u),i=len(ix),off=len(blob))); blob.extend(u[:,:3].tobytes()+u[:,3:].tobytes()+ix.tobytes())
L=P['tree_bridge']['layers']; put('tree_bridge',F,'black',ext(L[0][0],.45,.84)); put('tree_bridge',F,'hillfar',ext(L[1][0],.84,.99,.005))
put('tree_bridge',F,'hillfar',ext(L[2][0].difference(L[3][0].buffer(-.02)),.99,1.12,.03)); put('tree_bridge',F,'hillnear',ext(L[3][0],.99,1.18,.03))
L=P['cam_wheel']['layers']; put('cam_wheel',K,'cam',ext(L[0][0],.32,.46,.01)); put('cam_wheel',K,'cam',ext(L[1][0],.46,.49,.005))
put('cam_wheel',K,'skyC',ext(L[4][0],.49,.66,.012)); put('cam_wheel',K,'skyC',ext(L[5][0],.60,.80,.010)); put('cam_wheel',K,'skyC',ext(SK.G,.5,.605,.002))
put('sun',K,'sunr',ext(SK.SUNG,.60,.72,.02)); put('sun',K,'sund',dome(*SK.S0,1.42,.70,.79)); put('moon',K,'moon',ext(SK.MOONG,.60,.76,.05))
put('stars',K,'starm',ext(SK.STARS1,.60,.69,.012)); put('stars',K,'starm',ext(SK.STARS2,.75,.83,.012))
put('support_low',F,'ruby',ext(SK.LOW,.18,.475)); put('support_high',F,'ruby',ext(SK.HIGH,.68,.98))
# the signature: a laser mark on the front ridge, drawn a hair above it
v,f=tri(SK.SIGN); a,b=v[f][:,1]-v[f][:,0],v[f][:,2]-v[f][:,0]; f=np.where((a[:,0]*b[:,1]-a[:,1]*b[:,0]<0)[:,None],f[:,::-1],f); v=np.c_[v,np.full(len(v),1.183)][f].reshape(-1,3)
put('signature',F,'sig1',(v,np.tile([0,0,1.],(len(v),1))))
json.dump(o,open(W+'watch.json','w')); open(W+'watch.bin','wb').write(blob); print(len(o),'meshes',round(len(blob)/1e6,1),'MB')
