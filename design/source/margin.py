"""How far can a pinion and its mating teeth be pushed together before they bind? The mating part may roll freely within its backlash.
usage: margin.py parts.pkl"""
import pickle,sys
from geo import *
from multiprocessing import Pool
P={p['name']:p for p in pickle.load(open(sys.argv[1],'rb'))}
big=lambda n:max(P[n]['layers'],key=lambda l:l[0].area)[0]
def job(t):
    k,m=t; nm='right' if m>0 else 'left'; best=9
    for u in np.linspace(0,.19,8):
        if k==-1: g=translate(rotate(big(f'pinion_0_{nm}'),m*math.degrees(u/(M*ZA/2)),origin=(m*XP,YP)),0,-u); f=P['tree_bridge']['layers'][-1][0].intersection(g.buffer(.4)); D=[(1,0),(-1,0)]; sl=lambda s:translate(g,0,s)
        elif k==0: g=rotate(big(f'pinion_1_{nm}'),m*math.degrees(u/(M*ZA/2)),origin=(m*XP,YP)); f=translate(P['shoot']['layers'][0][0],0,-u).intersection(g.buffer(.4)); D=[(1,0),(-1,0)]; sl=lambda s:translate(g,0,s)
        else:
            a=next(a for a in A if a['k']==k); g=rotate(big(f'pinion_{k+1}_{nm}'),m*math.degrees(u/(M*ZA/2)),origin=(m*XP,YP)); f=rotate(P[f'bough_{k}_{nm}']['layers'][-1][0],a['tv']*u/LIFT*m,origin=(m*a['Xc'],a['y0'])).intersection(g.buffer(.4))
            v=np.array([m*(XP-a['Xc']),YP-a['y0']]); v/=np.hypot(*v); D=[tuple(v),tuple(-v)]; sl=lambda s:translate(g,-v[1]*s,v[0]*s)
        for d in D:
            lo,hi=0,.08
            for _ in range(9):
                s=(lo+hi)/2
                if any(translate(sl(e),d[0]*s,d[1]*s).intersection(f).area<1e-7 for e in np.linspace(-.024,.024,25)): lo=s
                else: hi=s
            best=min(best,lo)
    return k,m,round(best,4)
if __name__=='__main__':
    with Pool(4) as p: print(sys.argv[1],p.map(job,[(k,m) for k in range(-1,6) for m in(1,-1)],chunksize=1))
