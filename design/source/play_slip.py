"""As play_day.py, and each bough also at either end of the free travel its gears allow. Boughs against everything but their pinions.
usage: play_slip.py part (0 to 15)"""
import sys,itertools
from play_day import *
def slip(a): return math.degrees((.0131+.0131*a['z']/ZA)/a['Rp'])   # half of the total free travel, at the pitch arc
if __name__=='__main__':
    hs=np.r_[np.arange(6,30,.5)]; pairs=[]
    bg=lambda p:p['grp'][0]=='bough'; pn=lambda p:p['grp'] in('pinion1','pinion-1')
    for i,p in enumerate(PARTS):
        for q in PARTS[i+1:]:
            if p['grp']==q['grp'] or not(bg(p) or bg(q)) or pn(p) or pn(q): continue
            for g,a0,a1 in p['layers']:
                for f,b0,b1 in q['layers']:
                    if min(a1,b1)-max(a0,b0)>1e-4: pairs.append((p,g,q,f))
    mind={}
    for n,(c,sr,sl) in enumerate(itertools.product(C,(1,-1),(1,-1))):
        if n%16!=int(sys.argv[1]): continue
        worst={}
        for h in hs:
            cache={}
            def ps(g,grp):
                if id(g) not in cache:
                    e=g
                    if grp[0]=='bough': a=next(a for a in A if a['k']==grp[1]); m=grp[2]; e=rotate(g,m*(sr if m>0 else sl)*slip(a),origin=(m*a['Xc'],a['y0']))
                    cache[id(g)]=shifted(e,grp,h,c)
                return cache[id(g)]
            for p,g,q,f in pairs:
                a=ps(g,p['grp']); b=ps(f,q['grp']); k=(p['name'],q['name'])
                if a.intersects(b):
                    x=a.intersection(b).area
                    if x>worst.get(k,(0,))[0]: worst[k]=(x,float(h))
                elif 'guide' not in k[0]+k[1]:
                    d=a.distance(b)
                    if d<mind.get(k,(9,))[0]: mind[k]=(d,float(h))
        print(c,sr,sl,len(pairs),'pairs',len(hs),'poses',len(worst),'overlaps',{k:(round(v[0],6),v[1]) for k,v in worst.items()})
    print('tightest',[(k,round(v[0],3),v[1]) for k,v in sorted(mind.items(),key=lambda t:t[1][0])[:5]])
