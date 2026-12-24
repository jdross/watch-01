"""Carriage, bark, earth, roots. Carriage frame unless said."""
from geo import *
import pickle,json,re
T=pickle.load(open('tree.pkl','rb')); G_CH=.012
D=json.load(open('growth-sketch.json'))
def fine(Pn,n=5):
    o=[]
    for i in range(len(Pn)-1):
        a=Pn[i-1] if i else Pn[i]; b=Pn[i]; c=Pn[i+1]; d=Pn[i+2] if i+2<len(Pn) else c
        for k in range(n):
            t=k/n; o.append([.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in range(3)])
    return o+[Pn[-1]]
mir=lambda g:scale(g,-1,1,origin=(0,0))
SIL=Polygon([(-1.72,-.45),(-2.12,-1.7),(-2.12,-3.5),(-1.9,-5),(-1.95,-7.35),(1.95,-7.35),(1.9,-5),(2.12,-3.5),(2.12,-1.7),(1.72,-.45)]); SIL=scale(SIL,2.22/2.12,1,origin=(0,0))
SCR=[(0,-1.05),(0,-6.6)]; ZR=-3.0; RR=.30
def sector(a,r0,r1,d0,d1,m):
    n=max(8,int((d1-d0)*a['Ro']/8)); dd=np.linspace(d0,d1,n)
    g=Polygon([P(a,r1/math.cos(math.radians((d1-d0)/n/2)),d) for d in dd]+[P(a,r0,d) for d in dd[::-1]]); return g if m>0 else mir(g)
postslot=LineString([(0,0),(0,6)]).buffer(.42)
def walls(k):
    if k==0:
        ch=box(.40,-9.5,XP-ZA*M/2+M+G_CH,.5); ch=ch.union(mir(ch)); arb=unary_union([Point(m*XP,YP).buffer(ZA*M/2+M+.06) for m in(1,-1)]); g=SIL.difference(ch).difference(arb)
    else:
        a=next(a for a in A if a['k']==k); g=SIL
        for m in (1,-1):
            g=g.difference(sector(a,a['Rp']-M-G_CH,a['Ro']+G_CH,a['tail']-a['tv']-2,a['slide_end']+a['tv'],m))
            sw=unary_union([move(q,a,m,u,'car') for u in np.linspace(0,LIFT,101) for q in T[k][m]['foliage']]).buffer(.05)
            g=g.difference(sw).difference(Point(m*XP,YP).buffer(a['b']+M+.04))
    g=g.difference(postslot).buffer(-.05).buffer(.05)
    return [q for q in getattr(g,'geoms',[g]) if q.area>.12]
FLOORP=SIL.difference(postslot).difference(unary_union([Point(m*XP,YP).buffer(.24) for m in(1,-1)]))
# bark: silhouette plus collars that run on to the boughs
def collar(a,m):
    s=math.degrees(math.asin(max(-1,min(1,(-1.6-a['y0'])/a['Rm'])))); r=a['Rm']; e=s+(26 if r<6.5 else 24 if r<8 else 19 if r<10 else 16 if r<12 else 13 if r<20 else 8 if r<30 else 4)
    q=[(*P(a,a['Rm'],d),1.35+(.62-1.35)*t) for t,d in zip(np.linspace(0,1,16),np.linspace(s-10,e,16))]
    return [(m*x,y,w) for x,y,w in q]
COL=[collar(a,m) for a in A[::-1] for m in(1,-1)]
def braid(y0,y1,w0,w1,ph,n=6):
    L=[]
    for i in range(n):
        an=ph+i*2*math.pi/n; q=[]; z=0
        for j in range(27):
            t=j/26; y=y0+(y1-y0)*t; w=w0+(w1-w0)*t**.8; u=an+(y+9)*.2; q.append((math.sin(u)*w*.36,y,w*.42)); z+=math.cos(u)
        L.append((z,q))
    return [q for _,q in sorted(L,key=lambda v:v[0])]
STR=braid(-7.35,-.75,3.77,3.46,0.2)
BARK=unary_union([SIL]+[limb(q) for q in COL]).difference(postslot)
BARK=BARK.buffer(-.06).buffer(.12).buffer(-.06).difference(postslot)
ear=lambda x:-8.7-.022*x*x
ROUT=16.7
EARTH=Polygon([(x,ear(x)) for x in np.linspace(-17.4,17.4,60)]+[(17.4,-18),(-17.4,-18)]).intersection(Point(0,0).buffer(17.3,quad_segs=48))
ROOTL=[fine(q) for q in D['roots']]+[[v for v in fine(q) if v[1]<-8.3] for q in D['strands']]+[[v for v in q if v[1]<-7.95] for q in braid(-11.5,-7.95,4.6,3.7,0)]
ROOTS=unary_union([limb(q) for q in ROOTL]).buffer(.05).buffer(-.05).intersection(Point(0,0).buffer(16.25,quad_segs=48))
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    for k in range(6): W=walls(k); print(k,[(round(q.area,2),[round(v,2) for v in q.bounds]) for q in W])
    print(ROOTS.geom_type,EARTH.geom_type,BARK.geom_type)
    fig,ax=plt.subplots(2,4,figsize=(20,10.4),facecolor='#d1986d')
    def fill(x,g,c,e='k',lw=.3,z=1):
        for q in getattr(g,'geoms',[g]):
            from matplotlib.path import Path; from matplotlib.patches import PathPatch
            v=[];cd=[]
            for r in [q.exterior]+list(q.interiors):
                p=list(r.coords); v+=p; cd+=[1]+[2]*(len(p)-2)+[79]
            x.add_patch(PathPatch(Path(v,cd),fc=c,ec=e,lw=lw,zorder=z))
    def lim(x,q,u,z):
        fill(x,translate(limb(q),0,-u),'#b8784c','#5f3820',.5,z)
    for x,h in zip(ax.flat,(6,8,10,12,14,16,18,2+24)):
        u=LIFT*(1-grow(h)); fill(x,Point(0,0).buffer(17.6,quad_segs=40),'#34363c'); fill(x,Point(0,0).buffer(16.3,quad_segs=40),'#212329',z=1.1)
        fill(x,translate(T[0]['full'],0,-2*u),'#b8784c',z=2)
        for l in T[0]['leaves']+[l for t,L in T[0]['items'] for l in L]: fill(x,translate(l,0,-2*u),'#ecc052','#7d5d16',z=2.1)
        for a in A[::-1]:
            for m in(1,-1):
                S=T[a['k']][m]; z=2+a['k']*.1
                for f in S['foliage']: fill(x,move(f,a,m,u),'#ecc052','#7d5d16',z=z)
                fill(x,move(S['body'],a,m,u),'#b8784c','#5f3820',z=z+.05)
        for q in COL: lim(x,q,u,4)
        for q in STR: lim(x,q,u,4.1)
        fill(x,EARTH.intersection(Point(0,0).buffer(16.3)),'#2f3138',z=5)
        for q in ROOTL: fill(x,limb(q).intersection(ROOTS),'#b8784c','#5f3820',.5,5.1)
        fill(x,Point(0,0).buffer(.85),'#d5d8dc',z=7)
        x.set_xlim(-18,18);x.set_ylim(-18,18);x.set_aspect('equal');x.axis('off');x.set_title(f'{h%24:02d}:00')
    plt.subplots_adjust(0,0,1,.95,.02,.05); plt.savefig('/tmp/m.png',dpi=80)
