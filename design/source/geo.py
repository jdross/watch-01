"""Master geometry of L’dor V’dor. Units mm. Origin: hand axis, on the movement's dial seat.
Carriage frame = fixed frame when the tree is full. u = how far the carriage is below full (0..5)."""
import numpy as np, math
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely.affinity import rotate, translate, scale
import shapely
LIFT=5.; M=.08; ZA=8; XP=1.415; RT=.095; YP=-2.6; RPOST=.35; BODY=.545
# z heights
ZF,PITCH,FLOOR,ZS0,TS=1.24,.25,.05,.06,.18; TLEAF=.12
layer=lambda k: ZF+PITCH*k
# k, N (internal teeth), y0, tip angle, z pinion
# revision G: five pairs. tips spread evenly round the same crown; ring sizes read off today's seven
_pol=[76.0,63.2,47.7,29.2,11.7,-1.7,-15.9]; _tip=[18.3,40.5,68,101,132,155,177]; _N=[1658,792,492,358,282,225,182]
POL=[73.5,54,32,8,-14.5]; ZP=[11,12,13,14,15]; WB=[.565,.62,.64,.64,.545]
_f=lambda p,v:float(np.interp(-p,[-q for q in _pol],v))
A=[dict(k=k,N=round((2*round(math.exp(_f(p,np.log(_N)))/2)+(6 if k==5 else 0))*.06/M),y0=[-3.0,-3.0,-3.1,-3.3,-3.7][k-1],tip=round(_f(p,_tip),1),z=z,B=w) for k,p,z,w in reversed(list(zip(range(1,6),POL,ZP,WB)))]
for a in A:
    a['Rp']=M*a['N']/2; a['b']=M*a['z']/2; D=a['Rp']-a['b']; dy=YP-a['y0']
    a['Xc']=XP+math.sqrt(D*D-dy*dy); a['dc']=math.degrees(math.asin(dy/D)); a['Ro']=a['Rp']+a['B']; a['Rr']=a['Rp']+RT; a['Rm']=(a['Ro']+a['Rr'])/2
    a['tv']=math.degrees(LIFT*a['z']/ZA/a['Rp']); a['slide_end']=a['dc']+a['tv']+math.degrees(.7/a['Rp']); a['tail']=a['dc']-math.degrees(.55/a['Rp'])
def P(a,rad,d): return (a['Xc']-rad*np.cos(np.radians(d)), a['y0']+rad*np.sin(np.radians(d)))
def leaf(x,y,ang,l):
    t=np.linspace(0,1,9)[1:-1]; q=lambda s:[(2*(1-v)*v*l*.45+v*v*l, s*2*(1-v)*v*l*.42) for v in t]
    # blunt tip, short neck so nothing is thinner than 0.1
    g=Polygon([(0,0)]+q(1)+[(l,0)]+q(-1)[::-1]).union(LineString([(0,0),(l*.35,0)]).buffer(.06,quad_segs=2))
    return translate(rotate(g,math.degrees(ang),origin=(0,0)),x,y)
LF=(1.37,1.44)
rnd=lambda i:(lambda v:v-math.floor(v))(math.sin(i*127.1+3.7)*43758.5)
def limb(q):
    c=[Point(x,y).buffer(w/2,quad_segs=5) for x,y,w in q]
    return unary_union([a.union(b).convex_hull for a,b in zip(c,c[1:])])
def decorate(path,seed,tw,lf0=.6):
    """twigs and leaves of the approved sketch. returns (list of twig polys with leaves, list of leaves)"""
    n=len(path)-1; items=[]
    ang=lambda q,i:math.atan2(q[min(len(q)-1,i+1)][1]-q[max(0,i-1)][1],q[min(len(q)-1,i+1)][0]-q[max(0,i-1)][0])
    for u,d,e in tw:
        i=int(u*n); a=path[i]; h=ang(path,i)+d*(.5+.15*rnd(seed+u)); t=np.linspace(0,1,16)
        J=[(e*s,-d*.12*e*s*s,.34+(.15-.34)*s) for s in t]; c,s_=math.cos(h),math.sin(h)
        J=[(a[0]+x*c-y*s_,a[1]+x*s_+y*c,w) for x,y,w in J]
        L=[]; k=0
        for j in range(4,15,3): L.append(leaf(J[j][0],J[j][1],ang(J,j)+(.8 if k%2 else -.8),LF[0])); k+=1
        L.append(leaf(J[-1][0],J[-1][1],ang(J,15),LF[0])); items.append((limb(J),L))
    L=[];k=0
    for i in range(int((n+1)*lf0),n+1,3): L.append(leaf(path[i][0],path[i][1],ang(path,i)+(.8 if k%2 else -.8),LF[1])); k+=1
    L.append(leaf(path[-1][0],path[-1][1],ang(path,n),LF[1]))
    return items,L
def strip(a,m,seed):
    """bough as drawn full, right-hand frame unless m=-1 (mirrored). body (no teeth) + foliage pieces"""
    tip=a['tip']+(0 if m>0 else -(2 if a["N"]*M/.06<240 else 3 if a["N"]*M/.06<400 else 2))
    slide_end=a['dc']+a['tv']+math.degrees(.7/a['Rp'])           # toothed up to here
    keep=min(max(slide_end+4,0),tip-3)
    D=np.linspace(a['tail'],tip,90)
    path=[]
    for d in D:
        t=max(0,(d-keep)/(tip-keep)); w=(a['B']-RT)*(1-t)+.20*t; path.append((*P(a,a['Ro']-w/2,d),w))
    coarse=[path[int(i)] for i in np.linspace(0,len(path)-1,45)]
    TW={5:[(.50,1,2.4),(.62,1,3.6),(.72,-1,2.0),(.80,1,3.3),(.88,-1,2.2),(.94,1,2.2)],4:[(.54,1,2.6),(.63,-1,3.3),(.71,1,3.3),(.80,-1,3.5),(.87,1,2.8),(.94,-1,2.2)]}.get(a['k'],[(.54,1,2.5),(.64,-1,3.0),(.72,1,3.2),(.81,-1,3.1),(.88,1,2.6),(.94,-1,1.9)])
    fx=lambda v:(v*(tip-24)+24-a['tail'])/(tip-a['tail']) if a['N']*M/.06<400 else v
    items,L=decorate(coarse,seed,[[fx(u),d,e] for u,d,e in TW],lf0=.58)
    f=(lambda g:g) if m>0 else (lambda g:scale(g,-1,1,origin=(0,0)))
    return dict(a=a,m=m,tip=tip,slide_end=slide_end,body=f(limb(path)),items=[(f(t),[f(x) for x in l]) for t,l in items],leaves=[f(x) for x in L])
def move(g,a,m,u,frame='world'):
    """position of a bough piece when the carriage is u below full. rotation about the arc centre, then the drop"""
    q=rotate(g,(a['tv']*u/LIFT)*(1 if m>0 else -1),origin=(m*a['Xc'],a['y0']))
    return translate(q,0,-u) if frame=='world' else q
def shoot():
    path=[(0+.12*math.sin((y-11)*1.2),y,.34+(.17-.34)*max(0,(y-11)/3.4)) for y in np.linspace(11.0,14.4,30)]
    full=[(.25*math.sin(5*t)*(1 if t>.65 else 0),3.4+11*t,.3) for t in np.linspace(0,1,45)]
    items,L=decorate([(x if y>11 else 0,y,w) for x,y,w in full],1,[[.68,1,2.4],[.74,-1,2.4],[.86,1,1.7]],lf0=.66)
    fork=unary_union([box(.42,-3.3,XP-M*ZA/2-RT,3.2),box(.42,3.0,.70,10.45)]+[Polygon([(.42,9.6),(.70,9.6),(.70,10.4),(.17,11.3),(-.17,11.3),(-.17,11.0),(.42,10.4)])])
    fork=fork.union(scale(fork,-1,1,origin=(0,0)))
    # leaves along the outside of the fork, so that it reads as two young stems
    for j,y in enumerate(np.arange(5.5,10.3,.95)):
        for m in (1,-1):
            if (j+(m>0))%2: L.append(leaf(m*.66,y,math.pi/2-m*.85,1.2)); L.append(leaf(m*.66,y+.42,math.pi/2-m*.45,1.1))
    return dict(body=fork.union(limb(path)),items=items,leaves=L)
def grow(h):
    s=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
    return s((h-6)/12) if h<18 else 1. if h<21 else 1-s((h-21)/9)
if __name__=='__main__':
    for a in A:
        r=P(a,a['Ro'],a['tail']-a['tv']); e=[P(a,a['Ro'],d) for d in np.arange(a['tail']-a['tv'],0,2)]
        mx=max(math.hypot(x,y-LIFT) for x,y in e)
        neck=a['Xc']-a['Ro']; h=[a['Xc']-a['Ro']*math.cos(math.asin((y-a['y0'])/a['Ro'])) for y in (-1.0,-6.6)]
        y=np.linspace(-a['y0'],LIFT-a['y0'],40); y=y[y<a['Ro']]; post=min(a['Xc']-np.sqrt(a['Ro']**2-y**2)) if len(y) else 9
        print(a['k'],'Rm',round(a['Rm'],2),'travel',round(a['tv'],1),'contact',round(a['dc'],1),'tail r',round(mx,2),'spine half: neck',round(neck,3),'at -1',round(h[0],2),'at -6.6',round(h[1],2),'at post',round(post,2))
