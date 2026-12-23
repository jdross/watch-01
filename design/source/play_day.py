"""Collision check through the full day with every sliding part pushed to the end of its play.
Slide 0.015 to one side, each bough 0.0118 of its 0.012 in or out from its arc. usage: play_day.py case"""
import sys
from check import *
C=[(sx,r,l) for sx in(.015,-.015) for r in(.0118,-.0118) for l in(.0118,-.0118)]
CV={'fixed','base','cam','hour','minute','reduction'}
def shifted(g,grp,h,c):
    """bough shift is along the radius from its arc centre to the pinion, + is away from the centre"""
    g=pose(g,grp,h); sx,r,l=c
    if grp in CV: return g
    dx,dy=sx,0
    if grp=='shoot': dx+=r
    if grp[0]=='bough':
        a=next(a for a in A if a['k']==grp[1]); m=grp[2]; u=LIFT*(1-grow(h)); v=np.array([XP-a['Xc'],YP-a['y0']]); v/=np.hypot(*v); s=r if m>0 else l
        dx+=m*v[0]*s; dy+=v[1]*s
    return translate(g,dx,dy)
if __name__=='__main__':
    c=C[int(sys.argv[1])]; hs=np.r_[np.arange(6,30,1/3),18+np.arange(0,.5,.05)]; pairs=[]
    for i,p in enumerate(PARTS):
        for q in PARTS[i+1:]:
            if p['grp']==q['grp'] or (p['grp'] in CV and q['grp'] in CV): continue
            for g,a0,a1 in p['layers']:
                for f,b0,b1 in q['layers']:
                    if min(a1,b1)-max(a0,b0)>1e-4: pairs.append((p,g,q,f))
    worst={}
    for h in hs:
        cache={}
        def ps(g,grp):
            if id(g) not in cache: cache[id(g)]=shifted(g,grp,h,c)
            return cache[id(g)]
        for p,g,q,f in pairs:
            a=ps(g,p['grp']); b=ps(f,q['grp'])
            if a.intersects(b):
                x=a.intersection(b).area; k=(p['name'],q['name'])
                if x>worst.get(k,(0,))[0]: worst[k]=(x,round(float(h),2))
    print(c,len(pairs),'pairs',len(hs),'poses',len(worst),'overlaps')
    for k,v in sorted(worst.items(),key=lambda t:-t[1][0]): print(' HIT',k,'%.6f mm2 at %s'%v)
