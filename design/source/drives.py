"""Does every drive engage? Each driven part is moved alone, both ways, until it touches its driver.
The free travel must be small, and never zero. A part with no teeth would move freely and fail. usage: drives.py [parts.pkl]"""
import pickle,sys
from check import *
Q={p['name']:p for p in pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'parts.pkl','rb'))}
def ov(d,D,f,s,h):   # overlap of driven part d, moved by s, with driver D
    t=0
    for g,a0,a1 in Q[d]['layers']:
        G=f(pose(g,Q[d]['grp'],h),s)
        for k,b0,b1 in Q[D]['layers']:
            if min(a1,b1)-max(a0,b0)>1e-4: t=max(t,G.intersection(pose(k,Q[D]['grp'],h)).area)
    return t
rot=lambda c,r:(lambda g,s:rotate(g,math.degrees(s/r),origin=c))
u=lambda h:LIFT*(1-grow(h))
T_=[]
for h in (18,15,12,8.5,6,2+24,23.5):
    y=-u(h); L=[('hour_bell','reduction_wheel',rot((0,0),1.12)),('reduction_wheel','cam_wheel',rot((0,2.8),1.2)),('slide','cam_roller_pin',lambda g,s:translate(g,0,s)),('cam_roller','cam_wheel',lambda g,s:translate(g,0,s))]
    for m,n in((1,'right'),(-1,'left')):
        c=(m*XP,YP+y); L+=[(f'pinion_0_{n}','tree_bridge',rot(c,ZA*M/2)),('shoot',f'pinion_1_{n}',lambda g,s:translate(g,0,s))]+[(f'pinion_{i}_{n}',f'arbor_{n}',rot(c,.1)) for i in range(7)]
        for a in A: L.append((f"bough_{a['k']}_{n}",f"pinion_{a['k']+1}_{n}",rot((m*a['Xc'],a['y0']+y),a['Rp'])))
    for d,D,f in L:
        o=[]
        for sg in(1,-1):
            lim=.12; s=next((s for s in np.arange(.001,lim,.001) if ov(d,D,f,sg*s,h)>1e-6),None); o.append(None if s is None else round(s,3))
        T_.append((d,D,h,*o))
bad=[t for t in T_ if None in t[3:]]; W={}
for d,D,h,a,b in T_: k=(d.replace('_left','').replace('_right',''),D.replace('_left','').replace('_right','')); W.setdefault(k,[]).append((a or 9)+(b or 9))
print(len(T_),'drive checks,',len(bad),'not engaged')
for k in sorted({(t[0],t[1]) for t in bad}): print(' NOT ENGAGED',k)
for k,v in W.items(): print(k,'free travel mm',round(min(v),3),'to',round(max(v),3))
