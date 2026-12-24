"""Outer shape of the case (602), case back (605) and crystal edge: domed back, tapered band, rounded bezel, lugs with rounded tips.
Used by the CAD, the drawings and the renders."""
import numpy as np
from scipy.interpolate import CubicSpline
# Bowl shape: the module and movement go in from the front, under a threaded bezel, so the underside can follow the narrower movement.
ZJ,RJ=-2.42,18.10                                                   # joint between case and case back: height, outside radius
ZB=1.60                                                             # joint between case and bezel, a hairline on the smooth side
SIDE=[(14.88,-3.58),(15.50,-3.545),(16.20,-3.40),(16.95,-3.13),(17.60,-2.79),(RJ,ZJ),(18.62,-1.86),(19.12,-1.05),(19.53,0.0),(19.83,1.0),(20.0,2.05),(19.88,2.90),(19.49,3.68),(18.96,4.27),(18.42,4.55)]   # one curve from the back window to the glass: radius, height. The joints lie on it
BEZIN=[(18.32,4.55),(18.32,3.95),(17.35,3.95),(17.35,3.58),(17.70,3.58),(17.70,3.05),(18.24,3.05),(18.24,ZB)]                       # bezel inside: crystal seat, shoulder on the base ring, thread 36.5 x 0.35
CASEIN=[(18.20,ZB),(18.20,3.00),(17.60,3.00),(17.60,-1.00),(16.15,-1.00),(16.15,-1.65),(15.45,-1.65),(15.45,-2.32),(17.60,-2.32),(17.60,ZJ)]                   # case inside from the top: threaded neck, bore, shelf for the holder, floor, back opening, step that centers the back
INNER=[(17.55,ZJ),(17.55,-2.32),(14.95,-2.32),(14.95,-2.70),(14.60,-2.70),(14.60,-2.95),(14.88,-2.95)]   # case back inside: centering step, flat face for the O-ring, hollow, crystal ledge
RS,ZS,A0=16.55,-2.76,30                                             # back screws: circle radius, head seat, first angle
IN=10.0                                                             # lug inner face, strap 20
TOP=[(11.5,1.56),(18.4,1.56),(20.9,.84),(22.6,-.70),(23.30,-2.90)] # lug side view: y, height
TIP=(22.92,-3.45)                                                   # rounded tip, one arc through this point
BOT=[(22.28,-3.20),(21.0,-2.22),(19.2,-1.62),(11.5,-1.05)]
OUT=[(11.4,15.22),(12.2,14.62),(14.2,13.52),(16.5,12.90),(19.0,12.75),(21.3,13.0),(23.6,13.6)]   # lug plan: y, outer x
def sp(p,n=40):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; return CubicSpline(d,p)(np.linspace(0,d[-1],n))
def outer(y): p=np.array(OUT); return CubicSpline(p[:,0],p[:,1])(y)
def arc(a,m,b,n=16):
    (ax,ay),(bx,by),(cx,cy)=a,m,b; d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ux=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d; uy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    f=lambda p:np.arctan2(p[1]-uy,p[0]-ux); t0,tm,t1=f(a),f(m),f(b); r=np.hypot(ax-ux,ay-uy)
    s=1 if ((tm-t0)%(2*np.pi))<((t1-t0)%(2*np.pi)) else -1; T=t0+s*np.linspace(0,(s*(t1-t0))%(2*np.pi),n); return np.c_[ux+r*np.cos(T),uy+r*np.sin(T)]
def shift(p,d):      # a profile moved inward (up into the metal) by d along its normal
    p=np.array(p); t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]; return p+d*np.c_[-t[:,1],t[:,0]]
_U=sp(SIDE,1200); _iJ=int(np.argmin(np.hypot(_U[:,0]-RJ,_U[:,1]-ZJ))); _iB=int(np.argmin(abs(_U[:,1]-ZB))); RB=round(float(_U[_iB,0]),3)   # RB: outside radius at the joint of case and bezel
def _cut(i0,i1,n,ends):
    q=_U[np.linspace(i0,i1,n).round().astype(int)].copy()
    for k,e in ends: q[k]=e
    return q
def back(n=40): return _cut(0,_iJ,n,[(-1,(RJ,ZJ))])
def band(n=40): return _cut(_iJ,_iB,n,[(0,(RJ,ZJ)),(-1,(RB,ZB))])
def bezel(n=40): return _cut(_iB,1199,n,[(0,(RB,ZB))])
def rout(z): return float(np.interp(z,_U[:,1],_U[:,0]))
