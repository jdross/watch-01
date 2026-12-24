"""Sun, moon, stars, hills and ruby supports. Drawn at 18:00: sun at 3 o'clock, moon at 9 o'clock."""
import math,numpy as np
from shapely.geometry import Point,Polygon,box
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
from car import LIFT,ZR,RR
from geo import grow
C=lambda r,x=0,y=0,q=48:Point(x,y).buffer(r,quad_segs=q); pol=lambda r,d:(r*math.cos(math.radians(d)),r*math.sin(math.radians(d)))
ring=lambda a,b:C(b,q=90).difference(C(a,q=90))
S0=(12.35,0.); M0=(-12.35,0.); RPAD=15.45; PAD=.35
SUNG=translate(unary_union([C(1.55)]+[rotate(Polygon([(1.4,-.13),(2.62 if i%2==0 else 2.15,-.03),(2.62 if i%2==0 else 2.15,.03),(1.4,.13)]),i*11.25,origin=(0,0)) for i in range(32)]),*S0); SUND=C(1.42,*S0)
MOONG=C(1.6,*M0).difference(C(1.36,M0[0]+.72,M0[1]+.5)).buffer(-.05).buffer(.05); MOONG=max(getattr(MOONG,'geoms',[MOONG]),key=lambda q:q.area)
SUNF=unary_union([C(.2,S0[0]+d,S0[1],q=12) for d in(-.8,.8)]); MOONF=unary_union([C(.16,*(M0[0]+1.12*math.cos(math.radians(a)),M0[1]+1.12*math.sin(math.radians(a))),q=12) for a in(172,258)])
assert MOONG.contains(MOONF),MOONG.bounds
FEET=SUNF.union(MOONF)
LOW=unary_union([C(PAD,*pol(RPAD,a),q=16) for a in(-3,183,270,90)]); HIGH=unary_union([C(PAD,*pol(RPAD,a),q=16) for a in(-3,183,270)])
path=[((-ZR+LIFT*(1-grow(h)))*math.cos(math.radians(-90+15*(h-18))),(-ZR+LIFT*(1-grow(h)))*math.sin(math.radians(-90+15*(h-18)))) for h in np.arange(6,30,.05)]
G=Polygon(path).exterior.buffer(RR+.01,quad_segs=8)
night=lambda x,y:max(0,min(1,(110-abs(math.degrees(math.atan2(y,-x))))/45))
def _stars(n=150,seed=5):
    r_=np.random.RandomState(seed);L=[]
    while len(L)<n:
        r=math.sqrt(r_.uniform(6,228)); a=r_.uniform(0,360); x,y=pol(r,a); s=.10+.20*r_.rand()**3.2
        if r_.rand()>night(x,y) or x>-3.6 or r+s*1.5>15.0 or any(math.hypot(x-p[0],y-p[1])<.62 for p in L) or math.hypot(x-M0[0],y-M0[1])<2.3 or G.distance(Point(x,y))<s*1.5+.05 or abs(r-8.75)<s*1.5+.08: continue
        L.append((x,y,s))
    return L
def star(x,y,r): return translate(Polygon([pol(r if i%2==0 else r*.30,45*i) for i in range(8)]),x,y)
ST=_stars(); shape=lambda x,y,s:star(x,y,s*1.5) if s>.19 else C(s*.62,x,y,q=5)
STARS1=unary_union([shape(*q) for q in ST if math.hypot(q[0],q[1])>8.75]); STARS2=unary_union([shape(*q) for q in ST if math.hypot(q[0],q[1])<8.75])
xs=np.linspace(-17.2,17.2,160)
hill=lambda x:-2.9+3.6*(abs(x)/16)**1.7+.42*math.sin(x*.62+.8)*min(1,abs(x)/6)+.16*math.sin(x*1.7+2)*min(1,abs(x)/6)
hill2=lambda x:-6.6+2.6*(abs(x)/16)**1.6+.5*math.sin(x*.5+3.4)+.15*math.sin(x*1.5)
land_=lambda h:Polygon([(x,h(x)) for x in xs]+[(17.2,-18),(-17.2,-18)]).intersection(C(16.8,q=90))
_t=np.linspace(0,1,24)   # foot of the hill that carries the center: soft shoulders behind the trunk
_sh=[(1.6+2.7*t**.8,-.3-3.1*t**1.6) for t in _t]; MOUND=Polygon(_sh+[(4.3,-6),(-4.3,-6)]+[(-x,y) for x,y in _sh[::-1]])
def hills(arms_all,SLOT,REC,rackland,holes):
    zone=box(-3.15,-13.9,3.15,-1.3); rim=arms_all.intersection(ring(15.95,17.5)).union(ring(15.95,17.4)).intersection(C(17.4,q=60)); hub=C(1.62).union(zone)
    fin=lambda g:g.buffer(.3).buffer(-.3)
    HB=fin(unary_union([rim,land_(hill),MOUND,hub])); H2=fin(unary_union([rim,land_(hill2),box(-2.7,-13.9,2.7,-1.7).buffer(.4).buffer(-.4)]))
    cut=holes.union(C(1.25)); return HB.difference(REC).difference(cut).difference(HIGH),HB.difference(rackland).difference(cut),H2.difference(rackland).difference(cut)
# signature on the near hills, laser marked; outline in mm, seen from the dial
import shapely.wkt as _wkt, os as _os
SIGN=_wkt.loads(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'signature.wkt')).read())
