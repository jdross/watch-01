import os,sys,math,pickle
import numpy as np
R=math.radians
LIFT=5.;M=.08;ZA=8;XP=1.415;YP=-2.6;FPS=24
W0=os.getcwd(); SRC=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(SRC); sys.path[1:1]=[os.path.dirname(os.path.abspath(__file__)),SRC]
from geo import A,grow
from mm import PIV,NMS as mm_NMS
os.chdir(W0); AK={a['k']:a for a in A}
def pose(grp,h,mt=0,rot=0):
    """rotation in degrees about a point, then a shift: same rules as check.py"""
    u=LIFT*(1-grow(h))
    if grp=='rotor': return rot,PIV['rotor'],(0,0)
    if grp=='balance': return 135*math.sin(2*math.pi*1.6*mt),PIV['balance'],(0,0)
    if grp=='carriage': return 0,(0,0),(0,-u)
    if grp=='shoot': return 0,(0,0),(0,-2*u)
    if grp in('pinion1','pinion-1'): m=1 if grp=='pinion1' else -1; return m*math.degrees(u/(M*ZA/2)),(m*XP,YP),(0,-u)
    if grp=='cam': return -15*(h-18),(0,0),(0,0)
    if grp=='hour': return -30*(h-18),(0,0),(0,0)
    if grp=='minute': return -360*(h-18),(0,0),(0,0)
    if grp=='reduction': return 30*(h-18)*28/42,(0,2.8),(0,0)
    if grp[0]=='bough': a=AK[grp[1]]; m=grp[2]; return (a['tv']*u/LIFT)*m,(m*a['Xc'],a['y0']),(0,-u)
    return 0,(0,0),(0,0)
# assembly units, bottom to top, with the distance each lifts in the taken-apart view
U=[('back',['case_back','back_crystal','back_screw','back_gasket'],-42),('case',['case','crown'],-34),('mvb',['movement_'+k for k in list(mm_NMS)+['engraving','rotor_engraving']]+['movement_holder','holder_screw','casing_clamp','casing_clamp_screw'],-20),
 ('drive',['hour_bell','minute_arbor'],-13),('plate',['module_plate','module_foot','locating_pin','reduction_wheel','reduction_stud'],-8.5),('cam',['cam_wheel'],-5),('bridge',['tree_bridge','center_tube'],1),
 ('slide',['slide','cam_roller','cam_roller_pin','carriage_screw','arbor_right','arbor_left','pinion_0_right','pinion_0_left'],7)]
for k in range(8): U.append((f'b{k}',[f'guide_{k}',f'pinion_{k+1}_right',f'pinion_{k+1}_left']+(['shoot'] if k==0 else [f'bough_{k}_right',f'bough_{k}_left']),10+2.7*k))
U+=[('trunk',['trunk'],32),('roots',['spacer_ring','earth_plate','roots','module_screw'],36),('ring',['base_ring','motto'],41),('hands',['hour_hand','minute_hand'],45),('bezel',['bezel','bezel_gasket'],48),('glass',['crystal','crystal_gasket'],54)]
UOF={p:u for u,l,_ in U for p in l}; UOF.update(sun="cam",moon="cam",stars="cam",support_low="plate",support_high="bridge",signature="bridge"); GAP={u:d for u,_,d in U}
cl=lambda x:min(1.,max(0.,x)); ss=lambda x:(lambda x:x*x*(3-2*x))(cl(x)); s5=lambda x:(lambda x:x**3*(x*(6*x-15)+10))(cl(x))
eo=lambda x:1-(1-cl(x))**3
mix=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
def orb(tgt,dist,az,el):  # az 0 = from below 6 o'clock, el 90 = straight down
    return (tgt[0]+dist*math.cos(R(el))*math.sin(R(az)),tgt[1]-dist*math.cos(R(el))*math.cos(R(az)),tgt[2]+dist*math.sin(R(el)))
# every shot: duration, f(t seconds)-> state. fov is the vertical field of view
def S(h,tgt,dist,az,el,fov=24,off=None,hide=(),roll=0,f=0,shut=.5,env=0,rot=20,mt=0): return dict(mt=mt,h=h,tgt=tgt,pos=orb(tgt,dist,az,el),el=el,az=az,fov=fov,off=off or {},hide=hide,roll=roll,f=f,shut=shut,env=env,rot=rot)


def hook(t):
    e=ss(t/3.6); return S(6.4+9.6*ss(t/3.4),mix((0,-2.2,3),(0,-1.,1.5),e),48+38*e,-20+26*e,54+7*e,22,f=5,env=-14+34*e,mt=t,rot=30*math.sin(t*1.3))
def day(t):
    e=t/8; return S(6+24*cl((t-.25)/7.5),(0,-3.2,0),146,-5+10*ss(e),84,23.5,shut=1.,env=-20+45*e,mt=t,rot=40*math.sin(t*.9))
def dive(t):
    e=ss(t/4.2); return S(6.45+.12*t/4.2,mix((7.6,7.4,-1),(-5.6,7.2,-1),e),50,20-34*e,60+5*e,17,f=5,env=30-50*e,mt=t,rot=-20+150*ss(t/4.2))
def tumble(t):   # the watch turns over like a page: 12 stays up
    e=ss((t-.35)/3.4); th=R(172*e); tl=R(-6+12*e); tg=(0,-3.2*(1-e)+.4*e,.8-.6*e); D=146
    d=(math.sin(th)*math.cos(tl),math.sin(tl),math.cos(th)*math.cos(tl)); s=S(18.17,tg,D,0,math.degrees(math.asin(d[2])),23.5,env=-10+40*e,mt=t,rot=-160+148*ss((t-1.)/3.6))
    s['pos']=tuple(a+D*b for a,b in zip(tg,d)); s['up']=(0,1,0); return s
def heart(t):
    e=ss(t/4.4); return S(18.17,mix((-5.,-6.6,-2.3),(-3.2,4.6,-2.3),e),50+8*e,-14+30*e,-(58+8*e),17,f=5,env=-20+50*e,mt=t,rot=-10+330*ss((t-.5)/4.2))
def explode(t):
    x=s5((t-.25)/2.3); off={u:.72*d*x for u,d in GAP.items()}; e=ss((t-.1)/2.6)
    return S(18+(t*.2),(0,0,mix((0,),(1.5,),e)[0]),146+112*e,8+34*e+t*3,76-52*e-t*.5,23.5,off=off,env=20*e,mt=t,rot=20+30*t)
def edge(t):   # low along the side to the crown: the one-curve case
    e=ss(t/4.); return S(18.17,mix((3.,-6.,1.4),(14.5,-.8,.7),e),mix((126,),(82,),e)[0],16+58*e,24-15*e,mix((22,),(18.5,),e)[0],f=2,env=-30+60*e,mt=t,rot=20)
BUILD=[(['mvb'],0.),(['drive','plate'],1.1),(['cam'],2.2),(['bridge'],3.3),(['slide'],4.4)]+[([f'b{k}'],5.5+.22*k) for k in range(8)]+[(['trunk'],8.0),(['roots'],8.9),(['ring'],9.8),(['hands'],10.6),(['case'],11.3),(['bezel','glass'],12.1),(['back'],12.4)]
FALL=.62
def build(t):  # the module is built up, then goes into the case, the bezel screws on from the front
    off={};hide=set()
    for us,t0 in BUILD:
        for u in us:
            x=(t-t0+.35)/FALL
            if x<=0 and t0>0: hide.add(u)
            d=(1-eo(x))*(26 if u not in('back','case') else -34); off[u]=d if t0>0 else 0
    e=t/13.4; return S(18.17,(0,-3.2+.4*e,0),mix((124,),(142,),ss((t-10.3)/2.4))[0],-26+56*e,mix((50,),(62,),e)[0],23.5,off=off,hide=hide,env=-10+50*e,mt=t)
def mech(t):
    e=ss(t/8); return S(6+12*ss((t-.3)/7.2),mix((0,-1.6,1),(0,.6,1),e),mix((56,),(84,),ss((t-2.6)/4))[0],-12+22*e,mix((66,),(74,),e)[0],22,hide={'roots','ring','hands','glass','trunk'},env=-10+30*e,mt=t)
def cam(t):
    e=t/3.; return S(5.5+13*s5((t-.1)/2.9),(0,-.6,.6),58-6*e,24-20*e,60+6*e,22,hide={'roots','ring','hands','glass','bezel','trunk','bridge','case',*[f'b{k}' for k in range(8)],'arbor_right','arbor_left','pinion_0_right','pinion_0_left','slide','carriage_screw'},env=-30+50*e,mt=t)
def let2(t):
    e=t/2.1; return S(20.17,(-.35+.7*e,-14.9,3.4),50,5-10*e,74,16.5,f=6,env=25-50*e,mt=t)
def end(t):
    e=eo(t/4.8); return S(18.17,(0,-5,0),146,-30+34*e,60+21*e,24.5,env=-40+60*e,mt=t,rot=40*math.sin(t*.8))
SPD=dict(hook=(3.2,3.6),day=(7.5,8.),edge=(3.6,4.),tumble=(4.4,4.6),explode=(4.,4.6),build=(9.2,13.4),cam=(3.,3.),mech=(5.4,8.),let2=(2.4,2.1),end=(4.2,4.8))
SHOTS={k:(d,(lambda f,s:lambda t:f(t*s))(globals()[k],o/d)) for k,(d,o) in SPD.items()}
ORDER=[]
