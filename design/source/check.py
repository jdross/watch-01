import pickle,sys
from car import *
from shapely.prepared import prep
PARTS=pickle.load(open('parts.pkl','rb'))
def pose(g,grp,h,u=None):
    u=LIFT*(1-grow(h)) if u is None else u
    if grp in('fixed','base'): return g
    if grp=='carriage': return translate(g,0,-u)
    if grp=='shoot': return translate(g,0,-2*u)
    if grp in('pinion1','pinion-1'):
        m=1 if grp=='pinion1' else -1; return translate(rotate(g,m*math.degrees(u/(M*ZA/2)),origin=(m*XP,YP)),0,-u)
    if grp=='cam': return rotate(g,-15*(h-18),origin=(0,0))
    if grp=='hour': return rotate(g,-30*(h-18),origin=(0,0))
    if grp=='minute': return rotate(g,-360*(h-18),origin=(0,0))
    if grp=='reduction': return rotate(g,30*(h-18)*28/42,origin=(0,2.8))
    if grp[0]=='bough': return move(g,next(a for a in A if a['k']==grp[1]),grp[2],u)
if __name__=='__main__':
    hs=np.r_[np.arange(6,30,1/3), 18+np.arange(0,.5,.05)]
    if len(sys.argv)>2: hs=hs[int(sys.argv[1])::int(sys.argv[2])]     # check.py 0 4 takes every fourth pose, to run four at once
    # skip pairs where two layers only touch in z
    pairs=[]; name=lambda p:p['name']
    for i,p in enumerate(PARTS):
        for q in PARTS[i+1:]:
            if p['grp']==q['grp']: continue
            for g,a0,a1 in p['layers']:
                for f,b0,b1 in q['layers']:
                    if min(a1,b1)-max(a0,b0)>1e-4: pairs.append((p,g,q,f))
    print(len(pairs),'pairs',len(hs),'poses'); worst={}; mind={}
    for h in hs:
        cache={}
        def ps(g,grp):
            k=id(g)
            if k not in cache: cache[k]=pose(g,grp,h)
            return cache[k]
        for p,g,q,f in pairs:
            a=ps(g,p['grp']); b=ps(f,q['grp']); k=(name(p),name(q))
            if a.intersects(b):
                x=a.intersection(b).area
                if x>worst.get(k,(0,))[0]: worst[k]=(x,round(float(h),2))
            else:
                d=a.distance(b)
                if d<mind.get(k,(9,))[0]: mind[k]=(d,round(float(h),2))
    for k,v in sorted(worst.items(),key=lambda t:-t[1][0]): print('HIT',k,'%.5f mm2'%v[0],'at',v[1])
    print('--- tightest'); 
    for k,v in sorted(mind.items(),key=lambda t:t[1][0])[:45]: print(k,round(v[0],4),v[1])
