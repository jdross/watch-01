"""Artwork of the trunk (320) and the roots (206): every strand runs from a root, up through the trunk, into one bough.
Carriage frame = frame of the full tree (18:00), mm. The root strands follow the same centre lines as the trunk strands, so at 18:00 the bark runs through.
Each strand: list of (x, y, width). trunk() and roots() give outline and relief height field."""
import numpy as np,math,shapely
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely.affinity import scale
def cr(Pn,step=.06):
    """smooth curve through the points, evenly spaced"""
    Pn=np.array(Pn,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(Pn[:,:2],axis=0).T)**.5)]
    from scipy.interpolate import CubicSpline,PchipInterpolator
    c=CubicSpline(d,Pn[:,:2],bc_type='natural'); w=PchipInterpolator(d,Pn[:,2]); t=np.linspace(0,d[-1],600); q=c(t); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.interp(np.linspace(0,s[-1],max(8,int(s[-1]/step))),s,t)
    return np.c_[c(u),w(u)]
def limb(q):
    c=[Point(x,y).buffer(max(w,.02)/2,quad_segs=8) for x,y,w in q]; return unary_union([a.union(b).convex_hull for a,b in zip(c,c[1:])])
def setup(A,P):
    """trunk strands: root end first. m=1 right, -1 left"""
    arc=lambda k,d,w,off=0.:(lambda a:(*P(a,a['Rm']+off,d),w))(next(a for a in A if a['k']==k))
    R=[   # (name, points on the trunk, points along the bough, lift, amp)
     ('k4',[(2.62,-9.75,1.15),(2.02,-7.6,1.02),(1.72,-5.3,.98),(1.62,-3.3,1.0),(1.30,-1.45,.98)],[arc(4,27,.84),arc(4,33,.62),arc(4,40,.36),arc(4,47,.10)],.030,.105),
     ('k5',[(.80,-9.9,1.05),(1.22,-7.0,1.0),(1.66,-4.6,1.02),(1.90,-2.75,1.04),(2.02,-1.30,.96)],[arc(5,47,.80,-.10),arc(5,56,.58,-.05),arc(5,64,.34),arc(5,72,.09)],.052,.110),
     ('k1',[(.36,-9.9,1.0),(.42,-8.0,1.0),(.62,-5.9,1.02),(.64,-3.7,.98),(.66,-1.6,.60)],[arc(1,4.4,.46,-.02),arc(1,6.2,.40),arc(1,7.6,.26),arc(1,9.0,.09)],.040,.105),
     ('k3',[(-1.40,-9.9,1.12),(-.78,-7.9,1.05),(.10,-5.7,1.05),(.78,-3.7,.98),(1.0,-1.7,.86)],[arc(3,17,.74),arc(3,22,.56),arc(3,27,.34),arc(3,32,.10)],.062,.112),
     ('k2',[(.98,-6.2,.10),(1.04,-4.6,.46),(.92,-2.8,.72),(.82,-1.2,.70)],[arc(2,12.5,.60),arc(2,15.5,.48),arc(2,18.5,.30),arc(2,21.5,.09)],.046,.100),
     ('mid',[(.42,-6.9,.09),(.22,-5.2,.42),(.20,-3.4,.66),(.26,-1.9,.66),(.54,-.75,.42),(.68,.4,.26),(.92,1.7,.09)],[],.070,.095)]
    L=[   # the left side is a sibling, not a mirror image
     ('k4',[(2.42,-9.75,1.15),(1.84,-7.5,1.04),(1.76,-5.2,1.0),(1.74,-3.2,1.0),(1.34,-1.45,.98)],[arc(4,27,.84),arc(4,33.5,.62),arc(4,41,.36),arc(4,49,.10)],.034,.105),
     ('k5',[(.95,-9.9,1.08),(.86,-7.2,1.02),(1.42,-4.7,1.04),(1.90,-2.75,1.04),(2.05,-1.25,.96)],[arc(5,47,.80,-.10),arc(5,55,.58,-.05),arc(5,62,.34),arc(5,69,.09)],.056,.110),
     ('k1',[(.10,-9.9,1.0),(-.02,-8.1,1.0),(.52,-5.9,1.02),(.60,-3.7,.98),(.66,-1.6,.60)],[arc(1,4.4,.46,-.02),arc(1,6.4,.40),arc(1,8.0,.26),arc(1,9.5,.09)],.044,.105),
     ('k3',[(-1.50,-9.9,1.12),(-1.02,-7.8,1.05),(-.12,-5.6,1.05),(.86,-3.6,.98),(1.02,-1.7,.86)],[arc(3,17,.74),arc(3,21.5,.56),arc(3,26,.34),arc(3,30.5,.10)],.024,.112),
     ('k2',[(1.16,-6.6,.10),(1.10,-4.7,.46),(.95,-2.8,.72),(.82,-1.2,.70)],[arc(2,12.5,.60),arc(2,16,.48),arc(2,19.5,.30),arc(2,23,.09)],.048,.100),
     ('mid',[(.08,-4.85,.09),(.13,-3.9,.36),(.17,-2.5,.58),(.30,-1.35,.56),(.55,-.45,.38),(.70,.5,.24),(.90,1.6,.09)],[],.058,.095)]
    o=[]
    for m,T in((1,R),(-1,L)):
        for n,a,b,l,amp in T: o.append(dict(n=n,m=m,q=cr([(m*x,y,w) for x,y,w in a+b]),lift=l,amp=amp,cut=len(a),g=.3 if (n,m)==('k3',-1) else 1.))      # g: depth of the graver lines, light where strands cross
    o.append(dict(n='web',m=1,q=cr([(.08,-4.4,.09),(.04,-3.4,.42),(.04,-2.5,.54),(.0,-1.5,.72),(.0,-.80,.78),(.0,-.30,.70)]),lift=.0,amp=.10,cut=0))      # closes the fork over the mechanism
    o[0]['pads']=[(0,-2.15),(0,-6.6)]
    # outer edge: one long strand on each side closes the outline over the guide plates
    for m,E in((1,[(2.95,-9.95,.9),(2.26,-8.1,.80),(2.06,-6.2,.62),(2.02,-4.6,.62),(2.08,-3.1,.66),(2.10,-1.9,.62),(1.86,-.9,.40),(1.60,-.2,.10)]),(-1,[(2.85,-9.95,.9),(2.20,-8.0,.80),(2.04,-6.2,.64),(2.02,-4.6,.62),(2.08,-3.1,.66),(2.10,-1.9,.62),(1.86,-.9,.40),(1.62,-.25,.10)])): o.append(dict(n='edge',m=m,q=cr([(m*x,y,w) for x,y,w in E]),lift=.0,amp=.10,cut=0))
    return o
def field(S,mask,res,amp=1.,groove=.020,seed=4,ends=1.):
    """height above the ground plane of the relief; -1 where no strand lies"""
    x0,y0,x1,y1=mask.bounds; X=np.arange(x0-res,x1+2*res,res); Y=np.arange(y0-res,y1+2*res,res); H=np.full((len(Y),len(X)),-1.)
    for i,s in enumerate(S):
        C=s['q']; rs=np.random.RandomState(seed+i*7); L=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]; W=C[:,2].max()/2+res
        ix=np.where((X>C[:,0].min()-W)&(X<C[:,0].max()+W))[0]; iy=np.where((Y>C[:,1].min()-W)&(Y<C[:,1].max()+W))[0]
        if not len(ix) or not len(iy): continue
        gx,gy=np.meshgrid(X[ix],Y[iy]); T=np.gradient(C[:,:2],axis=0); T/=np.hypot(*T.T)[:,None]+1e-9
        best=np.full(gx.shape,1e9); sl=np.zeros(gx.shape); lat=np.zeros(gx.shape)
        for j in range(len(C)-1):                # nearest point on the centre line, so nothing steps from one point to the next
            ax,ay=C[j,:2]; bx,by=C[j+1,0]-ax,C[j+1,1]-ay; ll=bx*bx+by*by+1e-12; u=np.clip(((gx-ax)*bx+(gy-ay)*by)/ll,0,1); dx=gx-ax-u*bx; dy=gy-ay-u*by; d=np.hypot(dx,dy); k=d<best; best[k]=d[k]
            sl[k]=(L[j]+u*math.sqrt(ll))[k]; lat[k]=(np.sign(-dx*by+dy*bx)*d)[k]
        hw=np.maximum(np.interp(sl,L,C[:,2]/2),.01); r=lat/hw; inn=np.abs(r)<1; a=s['amp']*np.tanh((hw/.30)**1.2)      # a thin strand is also a low one
        dome=1-np.abs(np.clip(r,-1,1))**2.3
        cut=np.zeros(gx.shape); n=max(2,int(round(hw.max()*7)))
        for c in range(n):                       # graver lines that run with the strand, wander a little, swell and die away
            r0=-.78+1.56*(c+.5)/n+rs.uniform(-.06,.06); ph=rs.uniform(0,6.28,2); per=rs.uniform(3.5,6.); rr=r0+.10*np.sin(sl*2*math.pi/per+ph[0]); deep=np.clip(.62+.55*np.sin(sl*2*math.pi/(per*.83)+ph[1]),0,1)*np.clip((L[-1]-sl)/.9,0,1)*np.clip(sl/.5,0,1)
            cut=np.maximum(cut,deep*np.exp(-((lat-rr*hw)/.034)**2)*np.clip(hw/.20,0,1))
        h=s['lift']+a*dome-groove*s.get('g',1.)*cut*dome; sub=H[np.ix_(iy,ix)]; sub[inn]=np.maximum(sub[inn],h[inn]); H[np.ix_(iy,ix)]=sub
    for px,py in S[0].get('pads',[]):            # full thickness over the two blind screw holes, blended into the bark
        gx,gy=np.meshgrid(X,Y); d=np.hypot(gx-px,gy-py); H=np.maximum(H,.158-np.clip(d-.26,0,9)**2*1.1)
    return X,Y,H
def rootset(ROOTPTS,trunk):
    """main roots: each starts as a point that lies on a trunk strand, swells, and runs out into the ground; side roots grow out of them"""
    by={(s['n'],s['m']):s['q'] for s in trunk}; o=[]
    def climb(key,ytip,run,wmax=1.06):  # the lower end of a trunk strand, ending in a long blade shape on the same line
        q=by[key]; q=q[(q[:,1]<ytip)&(q[:,1]>-9.4)][::-1]; t=np.clip((ytip-q[:,1])/run,0,1); w=.07+(q[:,2]*(1.16 if key[0]=='k4' else wmax)-.07)*(1-(1-t)**2.1); return [(a,b,c) for a,b,c in np.c_[q[:,:2],w][::5]]
    lift={(s['n'],s['m']):s['lift'] for s in trunk}
    M=[(('k3',-1),-5.3,[(1.95,-10.35,1.10),(3.55,-11.75,.98),(6.10,-12.55,.74),(9.4,-12.86,.34),(10.3,-12.82,.12)],.044),     # crosses from the left bough to the right root, as in the sketch
       (('k3',1),-7.9,[(-1.95,-10.45,1.10),(-3.45,-11.72,.98),(-6.2,-12.62,.74),(-9.3,-12.80,.34),(-10.1,-12.72,.12)],.042),
       (('k4',-1),-5.7,[(-2.95,-10.05,1.05),(-4.55,-10.95,.86),(-7.0,-11.05,.60),(-9.6,-9.98,.28),(-10.3,-9.55,.11)],.032),
       (('k4',1),-6.15,[(3.15,-10.15,1.05),(4.75,-11.0,.86),(7.15,-10.92,.60),(9.55,-10.05,.28),(10.2,-9.62,.11)],.030),
       (('k5',-1),-6.2,[(-1.25,-11.75,1.0),(-2.70,-13.38,.80),(-4.5,-13.98,.55),(-6.5,-14.36,.28),(-7.2,-14.40,.11)],.026),
       (('k5',1),-6.0,[(1.15,-11.65,1.0),(2.50,-13.30,.80),(4.5,-14.04,.55),(6.4,-14.28,.28),(7.1,-14.26,.11)],.028),
       (('k1',-1),-8.5,[(-.30,-11.0,.98),(-.75,-13.1,.76),(-1.70,-14.5,.50),(-2.2,-15.6,.22),(-2.32,-15.95,.10)],.014),
       (('k1',1),-8.6,[(.42,-10.9,.98),(.98,-13.0,.74),(1.45,-14.4,.48),(2.2,-15.6,.22),(2.40,-15.95,.10)],.016)]
    for key,yt,tail,l in M: o.append(dict(n=key[0],m=key[1],q=cr(climb(key,yt,{('k3',-1):3.3,('k5',-1):3.0,('k5',1):3.0}.get(key,2.7))+tail),lift=.75*lift[key],amp=.105))
    for m in(1,-1):                          # outer strand: from the edge of the trunk onto the upper side of the outer root
        q=by[('edge',m)]; yt=-4.7 if m<0 else -5.3; q=q[(q[:,1]<yt)&(q[:,1]>-8.0)][::-1]; o.append(dict(n='edge',m=m,q=cr([(a+m*.10*(1-min(1,(yt-b)/1.6)),b,.07+(c*1.08-.07)*(1-(1-min(1,(yt-b)/2.2))**2)) for a,b,c in q[::5]]+[(m*2.72,-9.15,.74),(m*3.62,-10.02,.54),(m*4.9,-10.66,.34),(m*6.3,-10.88,.10)]),lift=.0,amp=.10))
    o.append(dict(n='heart',m=1,q=cr([(-.10,-6.7,.30),(-.10,-7.3,.66),(-.13,-8.1,.84),(-.24,-8.9,.92),(-.36,-9.8,.86),(-.40,-10.8,.60),(-.46,-11.8,.09)]),lift=.045,amp=.10))      # fills the middle of the root crown
    # side roots leave a main root along its own line and then turn away, so no blunt start shows
    B=[(('k3',-1),4.3,[(6.5,-12.02,.42),(8.1,-11.62,.28),(9.5,-11.62,.16),(10.35,-11.40,.08)]),(('k3',1),4.1,[(-6.3,-12.10,.42),(-7.8,-11.72,.28),(-9.2,-11.55,.16),(-10.1,-11.70,.08)]),
       (('k3',-1),5.0,[(7.35,-13.42,.36),(8.6,-13.62,.20),(9.3,-13.50,.08)]),(('k3',1),4.9,[(-7.3,-13.40,.36),(-8.5,-13.66,.20),(-9.2,-13.58,.08)]),
       (('k4',-1),4.0,[(-6.55,-10.12,.42),(-8.1,-9.55,.26),(-9.2,-8.62,.10)]),(('k4',1),4.2,[(6.75,-10.05,.42),(8.15,-9.58,.26),(9.3,-8.55,.10)]),
       (('k5',-1),2.0,[(-3.05,-14.32,.40),(-3.75,-15.05,.24),(-4.55,-15.36,.08)]),(('k5',1),1.9,[(2.95,-14.30,.40),(3.70,-14.92,.24),(4.45,-15.34,.08)]),
       (('k1',-1),.42,[(.10,-13.35,.46),(-.16,-14.55,.30),(.02,-15.35,.18),(.14,-15.95,.08)])]
    main={(s['n'],s['m']):s['q'] for s in o}
    for key,x,tail in B:                     # x: how far out along the main root the side root leaves it
        q=main[key]; q=q[q[:,1]<-9.6]; i=int(np.argmin(abs(np.abs(q[:,0])-x))); i=max(i,14); pre=[(*q[j,:2],w) for j,w in((i-14,.10),(i-7,.34),(i,.50))]
        o.append(dict(n='side',m=key[1],q=cr(pre+tail),lift=.004,amp=.090))
    return o
def trunk_outline(sil,S,slot):
    b=unary_union([sil.buffer(.06)]+[limb(s['q']) for s in S]).buffer(.12).buffer(-.12).intersection(box(-9,-9.3,9,9)).buffer(-.03).buffer(.03).difference(slot); return max(getattr(b,'geoms',[b]),key=lambda g:g.area)
# upper edge of the root crown: one line that sweeps down from the left edge of the trunk, climbs a single blade of bark and leaves at the right edge
CREST=[(-2.62,-4.40),(-2.36,-4.52),(-2.14,-4.82),(-1.96,-5.28),(-1.74,-5.86),(-1.44,-6.44),(-1.06,-6.95),(-.62,-7.32),(-.18,-7.38),(.10,-7.08),(.20,-6.60),(.19,-6.10),(.21,-5.72),(.34,-5.70),(.60,-6.06),(.92,-6.52),(1.26,-6.78),(1.56,-6.60),(1.80,-6.14),(2.00,-5.64),(2.24,-5.28),(2.62,-5.10)]
def crest(): return Polygon([tuple(p[:2]) for p in cr([(x,y,.1) for x,y in CREST],.02)]+[(9,-5.1),(9,-20),(-9,-20),(-9,-4.4)]).buffer(0)
def nohole(g,a=.06):                             # no pin holes between the strands
    return unary_union([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>a]) for p in getattr(g,'geoms',[g])])
def root_outline(S,r=16.25):
    b=unary_union([limb(s['q']) for s in S]).buffer(.07).buffer(-.07)
    up=b.intersection(box(-9,-10.4,9,0)).buffer(.5,quad_segs=24).buffer(-.5,quad_segs=24).intersection(crest())      # above the ground the crown ends in one line
    b=nohole(b.difference(box(-9,-8.9,9,0)).union(up.intersection(box(-9,-8.9,9,0))))
    return b.buffer(-.02).buffer(.045).buffer(-.025).intersection(Point(0,0).buffer(r,quad_segs=48))
def solid(S,mask,z0,zb,res=.019,seed=4,smooth=1.25):
    """closed solid: flat back at z0, carved top above zb, walls exactly on the outline. Returns points and triangles"""
    from scipy.ndimage import gaussian_filter,map_coordinates
    from scipy.spatial import Delaunay
    X,Y,H=field(S,mask,res*.75,seed=seed); r1=X[1]-X[0]; ok=H>=0; w=gaussian_filter(ok*1.,5); f=gaussian_filter(np.where(ok,H,0.),5)/np.maximum(w,1e-4); H=gaussian_filter(np.where(ok,H,np.where(w>.01,f*.45,0.)),smooth)      # webs between strands carry the bark on
    P=[]; T=[]; n0=0; tops=[]; loops=[]
    for g in getattr(mask,'geoms',[mask]):
        g=g.simplify(.0015); B=[]; loops=[]
        for ring_ in [g.exterior]+list(g.interiors):
            c=np.array(shapely.segmentize(ring_,res*.8).coords)[:-1]; keep=np.hypot(*(c-np.roll(c,1,0)).T)>.003; c=c[keep]; loops.append((len(B) and sum(map(len,B)) or 0,len(c))); B.append(c)
        B=np.concatenate(B); x0,y0,x1,y1=g.bounds; gx,gy=np.meshgrid(np.arange(x0,x1,res),np.arange(y0,y1,res*.866)); gx[::2]+=res/2; q=np.c_[gx.ravel(),gy.ravel()]; shapely.prepare(g); q=q[shapely.contains_xy(g,q[:,0],q[:,1])]
        d=shapely.distance(g.boundary,shapely.points(q)); q=q[d>res*.6]; d=d[d>res*.6]; V=np.r_[B,q]; sd=np.r_[np.zeros(len(B)),d]
        tr=Delaunay(V).simplices; ce=V[tr].mean(1); tr=tr[shapely.contains_xy(g,ce[:,0],ce[:,1])]; ar=(lambda p,q:p[:,0]*q[:,1]-p[:,1]*q[:,0])(V[tr[:,1]]-V[tr[:,0]],V[tr[:,2]]-V[tr[:,0]]); tr=tr[abs(ar)>1e-9]; ar=ar[abs(ar)>1e-9]; tr[ar<0]=tr[ar<0][:,::-1]
        h=map_coordinates(H,[(V[:,1]-Y[0])/r1,(V[:,0]-X[0])/r1],order=1,mode='nearest'); z=zb+np.minimum(h,.006+sd*1.6); m=len(V)
        # walls from the triangulation's own border, so the solid closes
        e=np.concatenate([tr[:,[0,1]],tr[:,[1,2]],tr[:,[2,0]]]); k=e[:,0].astype(np.int64)*m+e[:,1]; rk=e[:,1].astype(np.int64)*m+e[:,0]; bd=e[~np.isin(k,rk)]
        P.append(np.c_[V,z]); P.append(np.c_[V,np.full(m,z0)]); T.append(tr+n0); T.append(tr[:,::-1]+n0+m); a,b=bd[:,0]+n0,bd[:,1]+n0; T.append(np.c_[b,a,a+m]); T.append(np.c_[b,a+m,b+m]); n0+=2*m
    return np.concatenate(P),np.concatenate(T)
