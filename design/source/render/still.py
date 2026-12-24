"""stills: front three-quarter, front flat, back, back three-quarter, exploded"""
import shots
from shots import *
from prep import *
import prep
def f1(t): return S(17.5+.0,(0,-1.0,0),150,34,50,23,f=4,env=6,rot=20,mt=0,shut=0.)
def f2(t): return S([6.17,12.17,18.17][min(2,int(t*FPS+1e-6))],(0,-.6,0),146,0,88,23.5,env=6,rot=20,shut=0.)
def back(el,az,D,tg):
    th=R(180-az); tl=R(el); d=(math.sin(th)*math.cos(tl),math.sin(tl),math.cos(th)*math.cos(tl)); s=S(18.17,tg,D,0,math.degrees(math.asin(d[2])),23.5,env=24,rot=0,shut=0.); s['pos']=tuple(a+D*b for a,b in zip(tg,d)); s['up']=(0,1,0); return s
def f3(t): return back(4,8,146,(0,.4,-.6))
def f4(t): return back(-26,34,120,(0,0,-1.5))
def f5(t):   # the sky wheel gets more room below the bridge
    x=shots.explode(2.6); x['shut']=0.; x['off']={u:v-(8.5 if u in('back','case','mvb','drive','plate') else 5.5 if u=='cam' else -2.5) for u,v in x['off'].items()}; p,q=x['pos'],x['tgt']; x['tgt']=(q[0],q[1],q[2]-3.); x['pos']=(p[0],p[1],p[2]-3.); x['fov']=25.2; return x
def f6(t): return S(18.17,(0,0,0),150,58,7,26,env=10,rot=20,shut=0.)
def f7(t): return S(18.17,(20.6,0,-1.2),46,62,24,15,env=14,rot=290,shut=0.)
for i,(f,n) in enumerate(((f1,1),(f2,3),(f3,1),(f4,1),(f5,1),(f6,1),(f7,1)),1): SHOTS[f's{i}']=(n/FPS,f); NPS[f's{i}']=48
if __name__=='__main__': studio(); main([f's{i}' for i in range(1,8)])
