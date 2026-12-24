"""Every custom part as stacked flat layers (outline, z0, z1). Fixed frame, tree full, 18:00."""
from car import *
from gears import *
import pickle
C=lambda r,x=0,y=0,q=32: Point(x,y).buffer(r,quad_segs=q)
def ring(r0,r1,x=0,y=0): return C(r1,x,y,48).difference(C(r0,x,y,48))
pol=lambda r,d:(r*math.cos(math.radians(d)),r*math.sin(math.radians(d)))
PARTS=[]
def add(no,name,title,layers,mat,fin,proc,qty=1,grp='fixed',tol=None,note='',color='#888'):
    L=[]
    for g,z0,z1 in layers:
        g=g.buffer(0); assert not g.is_empty,(name,z0); L.append((g,round(z0,3),round(z1,3)))
    PARTS.append(dict(no=no,name=name,title=title,layers=L,mat=mat,fin=fin,proc=proc,qty=qty,grp=grp,tol=tol or [],note=note,color=color))
NIP='Nickel-phosphorus NiP12 (UV-LIGA)'; TI='Titanium Ti-6Al-4V (grade 5), sheet 0.18'; ST='Steel 1.4197 (20AP equivalent)'; CU='Copper-beryllium CuBe2, hardened'; BR='Brass CuZn39Pb3 (CW614N)'; SS='Stainless steel 316L'; AU5='Rose gold 18k 5N'
BLACK='Black rhodium or black DLC, matt'; RG='PVD rose gold 5N, 0.5 to 1.0 um; leaf faces yellow gold 2N'
# ---- drive
add(101,'minute_arbor','Minute arbor',[(ring(.45,.65),.38,.65),(C(.65),.65,.80),(C(.15),.80,3.77)],ST,'Hardened 600 to 650 HV, polished','Turn, harden, polish',grp='minute',color='#c3c8cf')
G28,G42,G30,G40=[gear(z,.08).buffer(-.005,join_style=2) for z in (28,42,30,40)]
TB=(0,2.8)
add(102,'hour_bell','Hour bell',[(G28.difference(C(.75)),.12,.28),(ring(.75,1.0),.0,.12),(ring(.75,1.0),.28,.84),(ring(.17,1.0),.84,1.0),(ring(.17,.25),1.0,3.56)],ST,'Hardened 550 to 600 HV, polished','Turn, gear-cut, harden, polish',grp='hour',color='#c3c8cf')
add(103,'reduction_wheel','Reduction wheel',[(translate(rotate(G42,mesh_ang(28,42,90),origin=(0,0)),*TB).difference(C(.26,*TB)),.12,.28),(translate(rotate(G30,0,origin=(0,0)),*TB).difference(C(.26,*TB)),.28,.44)],CU,'Circular grained, no plating on teeth','Turn, gear-cut',grp='reduction',color='#b99a63')
add(104,'reduction_stud','Reduction stud',[(C(.8,*TB),.0,.10),(C(.25,*TB),.10,.45)],ST,'Hardened 600 HV','Turn, harden',color='#c3c8cf')
# ---- cam. drawn at 18:00
def Rc(h): return -ZR+LIFT*(1-grow(h))
hs=np.arange(6,30,.05); H0=18.
path=[(Rc(h)*math.cos(math.radians(-90+15*(h-H0))),Rc(h)*math.sin(math.radians(-90+15*(h-H0)))) for h in hs]
GRV=Polygon(path).exterior.buffer(RR+.01,quad_segs=8)
CAMO=C(8.75,q=60)
holes=[]
web=CAMO.difference(C(1.262,q=48))
free=CAMO.buffer(-.7).difference(GRV.buffer(.45)).difference(C(2.35))
free=[f for f in getattr(free,'geoms',[free]) if f.area>2]
spk=unary_union([LineString([(0,0),pol(9,a)]).buffer(.35) for a in range(15,375,40)])
opened=unary_union([p.buffer(-.3).buffer(.3) for f in free for p in getattr(f.difference(spk),'geoms',[f.difference(spk)]) if p.area>.8])
add(105,'cam_wheel','24-hour cam wheel',[(rotate(G40,mesh_ang(30,40,-90),origin=(0,0)).difference(C(1.262,q=48)),.32,.46),(web.difference(opened),.46,.60),(web.difference(opened).difference(GRV),.60,.80)],CU,'Black rhodium; groove walls bare and polished, Ra 0.1','CNC mill, gear-cut, polish groove',grp='cam',color='#4e515a')
# ---- plates
BOSS=[pol(16.75,a) for a in (42,138,-22,202)]
boss=unary_union([C(.62,*b) for b in BOSS]).intersection(C(17.4,q=60)); sc=lambda r:unary_union([C(r,*b) for b in BOSS])
plate=C(17.4,q=60)
pn=unary_union([C(.152,*pol(17.15,a)) for a in (60,240)]); HS=lambda r:unary_union([C(r,*pol(15.2,a)) for a in (90,210,330)])
pocket=C(1.45).union(C(1.95,*TB)).union(C(1.75))
wins=[]
for a0,a1 in ((20,70),(80,100),(110,160),(170,215),(222,262),(278,318),(325,370)):
    aa=np.linspace(a0+2,a1-2,14); wins.append(Polygon([pol(15.6,a) for a in aa]+[pol(9.6,a) for a in aa[::-1]]).buffer(-.5).buffer(.5))
wins=unary_union(wins)
FEET=[(11.60,3.78),(-11.60,-3.78)]; ft=lambda r:unary_union([C(r,*f) for f in FEET])     # Sellita SW300-1 dial feet, dial side, stem at 3
add(201,'module_plate','Module plate',[(plate.difference(C(1.05)).difference(C(.8,*TB)).difference(sc(.25)).difference(pn).difference(HS(.32)).difference(ft(.25)),0,.10),(plate.difference(pocket).difference(sc(.25)).difference(pn).difference(HS(.32)).difference(ft(.25)),.10,.33),(plate.difference(pocket).difference(sc(.25)).difference(pn),.33,.45)],BR,BLACK,'CNC mill',color='#3a3d44')
add(211,'module_foot','Module foot',[(ft(.372),-1.75,0),(ft(.248),0,.32)],ST,'Hardened 500 HV','Turn; press into the module plate and laser-weld',qty=2,color='#c3c8cf',note='Takes the place of a dial foot. The two dial-foot screws of the movement clamp it.')
XR=XP+M*ZA/2
SLOT=box(-XR-M-.04,-13.3,XR+M+.04,-1.62); REC=box(-2.42,-13.3,2.42,-1.62)
rack=rack_teeth(XR,YP-LIFT-.75,YP+.75,out=False)     # teeth that point inward from the slot edge
arms=unary_union([ring(15.95,17.4),C(1.62),box(-3.15,-13.9,3.15,-1.3)]+[LineString([(0,0),pol(3.2,a),pol(9.5,a+s),pol(16.6,a+1.6*s)]).buffer(w,join_style=1) for a,s,w in ((38,8,.5),(142,-8,.5),(76,-6,.42),(104,6,.42),(8,-6,.45),(172,6,.45))]+[LineString([(m*2.6,-12.8),pol(16.6,-90+m*28)]).buffer(.5) for m in(1,-1)]+[box(-1,-16.5,1,-13)]).buffer(.35).buffer(-.35)
land=SLOT.difference(rack)
add(202,'tree_bridge','Tree bridge',[(ring(16.75,17.4).union(boss).difference(sc(.32)).difference(pn),.45,.84),(arms.union(boss).difference(REC).difference(C(1.25,q=48)).difference(sc(.32)).difference(pn),.84,.99),(arms.union(boss).difference(land).difference(C(1.25,q=48)).difference(sc(.32)).difference(pn),.99,1.18)],BR,BLACK+'; slideways and rack bare','CNC mill; slot and rack by wire EDM',color='#33363d')
add(203,'center_tube','Center tube',[(ring(1.05,1.25),.48,1.04),(ring(.27,1.25),1.04,1.18),(ring(.27,RPOST),1.18,3.34)],ST,'Hardened 600 HV, bore polished','Turn, harden, hone',color='#c3c8cf')
add(204,'spacer_ring','Spacer ring',[(ring(16.9,17.4).union(boss).difference(sc(.32)).difference(pn),1.18,3.13)],BR,BLACK,'Turn, mill bosses',color='#33363d')
ROOTF=unary_union([Polygon(g.exterior) for g in getattr(ROOTS.buffer(.012),'geoms',[ROOTS.buffer(.012)])]).buffer(-.012); ROOTF=ROOTF.union(ROOTS); _E=ring(16.4,17.4).union(EARTH).union(boss).intersection(C(17.4,q=60)).difference(ROOTF.buffer(.01)); ROOTF=unary_union([ROOTF]+[q.buffer(.0125) for q in sorted(getattr(_E,'geoms',[_E]),key=lambda q:q.area)[:-1]]).buffer(.002).buffer(-.002)     # roots with the soil between the strands closed
add(205,'earth_plate','Earth plate',[(ring(16.4,17.4).union(EARTH).union(boss).intersection(C(17.4,q=60)).difference(ROOTF.buffer(.01)).difference(sc(.32)).difference(pn),3.13,3.25)],'Steel 1.4310, sheet 0.12',BLACK,'Laser or wire EDM',color='#2f3138')
add(209,'module_screw','Module screw S0.6',[(sc(.245),.02,3.25),(sc(.42),3.25,3.43)],ST,'Hardened 500 HV, polished head','Turn, thread S0.6 on the last 0.45',qty=4,color='#c3c8cf',note='Goes in from the dial side and threads into the module plate. Head slot 0.10 wide, 0.08 deep.')
add(210,'locating_pin','Locating pin',[(unary_union([C(.15,*pol(17.15,a)) for a in (60,240)]),.02,3.24)],ST,'Hardened 600 HV','Turn, press into module plate',qty=2,color='#c3c8cf')
add(206,'roots','Roots',[(ROOTF,3.13,3.21),(ROOTS,3.21,3.36)],AU5,'Hand engraved bark, relief 0.05 to 0.20, bright cut edges','CNC mill, hand engrave, set flush into the earth plate, laser weld from the back',color='#b8784c',note='One piece. The floor between the root strands is 0.08 thick and black rhodium plated, so it reads as soil.')
# ---- carriage
WING=box(-2.405,-7.3,2.405,-1.72); BBODY=box(-.98,-7.3,.98,-1.72); BIG=unary_union([box(-.98,-7.3,.98,-1.72)])
shank=unary_union([C(.25,*s) for s in SCR]); head=unary_union([C(.45,*s) for s in SCR])
SCR0=[(0,-2.15),(0,-6.6)]
sh=unary_union([C(.205,*s) for s in SCR0]); hd=unary_union([C(.35,*s) for s in SCR0]); piv=unary_union([C(.064,m*XP,YP) for m in(1,-1)]); rol=C(.14,0,ZR)
add(301,'slide','Slide',[(WING.difference(hd).difference(piv).difference(rol),.84,.96),(BBODY.difference(hd).difference(rol),.96,1.0),(BBODY.difference(sh).difference(rol),1.0,1.18),(BBODY.difference(sh),1.18,1.24)],CU,'Sliding faces polished, Ra 0.1','CNC mill, wire EDM',grp='carriage',color='#8d7a4e')
add(302,'cam_roller_pin','Roller pin',[(C(.20,0,ZR),.59+.02,.625),(C(.12,0,ZR),.625,.82),(C(.14,0,ZR),.82,1.18)],ST,'Hardened 700 HV, polished','Turn, harden, press into slide',grp='carriage',color='#c3c8cf')
add(303,'cam_roller','Cam roller',[(ring(.125,RR,0,ZR),.64,.79)],'Synthetic ruby','Polished, Ra 0.05','Bought or ground to size',grp='carriage',color='#d0214f')
for k in range(6):
    z=layer(k); fl=FLOORP.difference(sh)
    W=unary_union([w.difference(sh) for w in walls(k)])
    add(310+k,f'guide_{k}',f'Guide plate {k}',[(fl,z,z+FLOOR),(W,z+FLOOR,z+PITCH)],NIP,'As grown, channel walls Ra 0.05','UV-LIGA, two levels',grp='carriage',color='#6d5a45')
zb=layer(6)
add(320,'trunk','Trunk',[(BARK.difference(piv).difference(unary_union([C(.20,*s) for s in SCR0])),zb,zb+.14),(BARK,zb+.14,zb+.32)],AU5,'Hand engraved twisting bark, relief up to 0.15, bright cut edges','CNC mill, tap from the back, hand engrave',grp='carriage',color='#b8784c',note='Two blind holes S0.4 from the back, 0.25 deep. Two pivot holes 0.128, 0.13 deep.')
add(321,'carriage_screw','Carriage screw S0.4',[(unary_union([C(.33,*s) for s in SCR0]),.85,1.0),(unary_union([C(.195,*s) for s in SCR0]),1.0,round(zb-.02,3)),(unary_union([C(.195,*s) for s in SCR0]),round(zb-.02,3),round(zb+.22,3))],ST,'Hardened 500 HV, polished','Turn, thread S0.4',qty=2,grp='carriage',color='#c3c8cf')
# ---- pinion arbors
def D(g,r=.12): # flat bore
    return g.difference(C(r).difference(box(-1,.07,1,1)))
Dsh=C(.118).difference(box(-1,.068,1,1))
for m,nm in ((1,'right'),(-1,'left')):
    f=(lambda g:translate(g,XP,YP)) if m>0 else (lambda g:mir(translate(g,XP,YP)))
    add(330 if m>0 else 331,f'arbor_{nm}',f'Pinion arbor, {nm}',[(f(C(.06)),.86,.98),(f(Dsh),.98,zb-.01),(f(C(.06)),zb-.01,zb+.12)],ST,'Hardened 650 HV, pivots burnished','Turn, mill flat, harden, burnish',grp=f'pinion{m}',color='#c3c8cf',note='Right and left are the same part, turned over at assembly.' )
    lv=[(.98,1.22,ZA)]+[(layer(k)+ZS0,layer(k)+ZS0+TS,ZA if k==0 else next(a['z'] for a in A if a['k']==k)) for k in range(6)]
    for i,(z0,z1,n) in enumerate(lv):
        add(340+i,f'pinion_{i}_{nm}',f'Pinion {n} teeth',[(f(D(pinion(n))),z0,z1)],NIP,'As grown','UV-LIGA',grp=f'pinion{m}',qty=1,color='#b99a63')
# ---- boughs
# the stem of a bough is 0.18 thick; twigs and leaves are laser-thinned from the back to 0.12, so the faces stay level and the leaves weigh less
def split(g,stem,z):
    st=g.intersection(g.intersection(stem.buffer(.03)).buffer(-.02).buffer(.032));   # exact same edge as the full outline wherever the stem reaches it
    st=max(getattr(st,'geoms',[st]),key=lambda q:q.area); return [(st,z,z+TS-TLEAF),(g,z+TS-TLEAF,z+TS)]
SHR=box(.412,-3.3,XP-M*ZA/2+M-TRIM,3.2)     # toothed legs of the shoot: they reach past the pitch line, and slide on the center bar of guide 0
sh0=T[0]['full'].union(SHR).union(mir(SHR)).difference(rack_cut_shoot()); sh0=max(getattr(sh0,'geoms',[sh0]),key=lambda q:q.area)
add(400,'shoot','Center shoot',split(sh0,T[0]['body'].union(SHR).union(mir(SHR)),layer(0)+ZS0),TI,RG,'Femtosecond laser; thin twigs and leaves from the back by 0.06; deburr, engrave veins 0.03, PVD',grp='shoot',color='#b8784c')
for a in A[::-1]:
    for m in (1,-1):
        g=T[a['k']][m]['full'].union(sector(a,a['Rp']-M+TRIM,a['Rr']+.03,a['tail'],a['slide_end'],m)).difference(ring_cut(a,m).intersection(sector(a,a['Rp']-.1,a['Rr']+.03,a['tail']-3,a['slide_end']-.3,m))); g=max(getattr(g,'geoms',[g]),key=lambda q:q.area); e=g.difference(g.buffer(-.03).buffer(.034)); e=unary_union([q for q in getattr(e,'geoms',[e]) if q.distance(sector(a,a['Rp']-.07,a['Rr'],a['tail']-3,a['slide_end']-1.2*360/a['N'],m))>.01] or [Point(99,99).buffer(.01)]); g=g.difference(e.buffer(.001)); g=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
        g=Polygon(g.exterior,[h for h in g.interiors if Polygon(h).area>.05])
        z=layer(a['k'])+ZS0; add(400+a['k']*2-(m>0),f"bough_{a['k']}_{'right' if m>0 else 'left'}",f"Bough {a['k']}, {'right' if m>0 else 'left'}",split(g,T[a['k']][m]['body'].union(sector(a,a['Rp']-M-.02,a['Rr']+.05,a['tail']-1,a['slide_end']+1,m)),z),TI,RG,'Femtosecond laser; thin twigs and leaves from the back by 0.06; deburr, engrave veins 0.03, PVD',grp=('bough',a['k'],m),color='#b8784c')

# ---- hands and dial furniture
def handp(L,W,x0,neck,hub,bore):
    t=np.linspace(0,1,24); up=[(W/2*math.sin(math.pi*v**.75),x0+(L-x0)*v) for v in t]
    o=Polygon(up+[(-x,y) for x,y in up[::-1][1:-1]]).buffer(.05).buffer(0); i=[(x-.2,y) for x,y in up if x>.24]
    q=Polygon(i+[(-x,y) for x,y in i[::-1]]) if len(i)>3 else None
    g=unary_union([o,LineString([(0,0),(0,x0+.6)]).buffer(neck/2),C(hub)]).difference(C(bore)); return g.difference(q) if q is not None else g
WG='White gold 18k (Pd 13%)'
HH_=rotate(handp(10.2,.95,2.2,.36,.85,.243),180,origin=(0,0)); MH_=handp(15.0,.75,2.2,.28,.62,.145)
add(501,'hour_hand','Hour hand',[(ring(.243,.50),3.38,3.44),(HH_,3.44,3.54)],WG,'Satin face, polished edges','CNC mill or wire EDM, broach, finish',grp='hour',color='#eceeef',note='The collar under the hub gives the press fit 0.16 of length.')
add(502,'minute_hand','Minute hand',[(ring(.145,.40),3.60,3.66),(MH_,3.66,3.76)],WG,'Satin face, polished edges','CNC mill or wire EDM, broach, finish',grp='minute',color='#eceeef',note='The collar under the hub gives the press fit 0.16 of length.')
LET=lambda: None
from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
def glyph(ch,h):
    tp=TextPath((0,0),ch,size=10,prop=FontProperties(family='DejaVu Serif')); g=Polygon()
    for q in tp.to_polygons(): g=g.symmetric_difference(Polygon(q).buffer(0))
    cap=TextPath((0,0),'D',size=10,prop=FontProperties(family='DejaVu Serif')).get_extents().height; k=h/cap
    x0,_,x1,_=g.bounds; return translate(scale(g,k,k,origin=(0,0)),-(x0+x1)/2*k,0),(x1-x0)*k
MOT=[]
def arc(txt,base,top):      # centered on 12 (top) or 6; letters always upright to the wearer
    gl=[glyph(c,.72) if c!=' ' else (None,.45) for c in txt]; gap=.24; x=-(sum(w for _,w in gl)+gap*(len(gl)-1))/2
    for g,w in gl:
        if g is not None: MOT.append(rotate(translate(g,0,base),(-1 if top else 1)*math.degrees((x+w/2)/16.85),origin=(0,0)))
        x+=w+gap
arc('L\u2019DOR V\u2019DOR',-17.19,False)      # bottom only, the top stays blank
MOT=unary_union(MOT)
add(207,'base_ring','Base ring',[(ring(16.3,17.55).difference(sc(.50)),3.25,3.45),(ring(16.3,17.55),3.45,3.46),(ring(16.3,17.55).difference(MOT.buffer(.004)),3.46,3.58)],'Sterling silver 925',BLACK+'; letter pockets 0.12 deep','Turn, engrave or laser',color='#35373d')
add(208,'motto','Lettering inlay',[(MOT,3.46,3.58)],'Yellow gold 18k 2N','Flush with ring, polished','Laser cut, press and laser-weld from the front',color='#ecc052')
# ---- base movement (bought): envelope from Sellita drawings SW100559, SW102573, SW111406. The visible model is movement_model.py
mv=lambda r:C(r,q=60).difference(ft(.385))
add(1,'movement','Base movement, Sellita SW300-1, no date',[(mv(12.80),-.80,0),(mv(13.10),-1.10,-.80),(mv(12.80),-1.80,-1.10),(C(12.65,q=60),-3.25,-1.80),(C(12.45,q=60),-3.36,-3.25),(C(12.2,q=60),-3.60,-3.36),(C(3.65),-3.75,-3.60),(ring(.45,.74),0,.35),(C(.445),0,.65)],'Bought','As supplied','Bought; see modification note',grp='base',color='#7d818a')
CY=-1.50
CLA=(-28,152); atc=lambda g:unary_union([rotate(g,a,origin=(0,0)) for a in CLA])
CLP=atc(box(12.4,-1.35,13.65,1.35).buffer(-.2).buffer(.2)); CLB=box(12,-1.2,18,1.2)
_h=lambda a,b,q:ring(a,b).difference(CLB).difference(HS(q))
add(601,'movement_holder','Movement holder',[(_h(12.83,16.1,.75).difference(CLP),-2.20,-1.83),(_h(12.83,16.1,.42).difference(CLP),-1.83,-1.43),(_h(12.83,16.1,.42),-1.43,-1.10),(_h(13.13,16.1,.42),-1.10,-1.00),(_h(13.13,17.45,.42),-1.00,-.02)],BR,BLACK,'CNC mill, turn the bore and step in one setting',color='#33363d',note='The 26.20 flange of the movement sits on the step at 1.10. The two clamps pull on the 0.33 ledge behind it.')
add(612,'casing_clamp','Casing clamp, Sellita 093.030.00001',[(atc(box(10.75,-1.0,13.42,1.0).buffer(-.3).buffer(.3).difference(C(.53,11.8,0))),-1.68,-1.43)],'Steel, bought from Sellita','As supplied','Bought',qty=2,grp='base',color='#c3c8cf')
add(613,'casing_clamp_screw','Clamp screw S1.0, Sellita 088.542.00027',[(atc(C(.80,11.8,0).difference(box(11,-.09,12.6,.09))),-2.10,-1.68),(atc(C(.48,11.8,0)),-1.68,-.70)],'Steel, bought from Sellita','As supplied','Bought',qty=2,grp='base',color='#dfe3e8')
add(609,'holder_screw','Holder screw S0.6',[(HS(.70),-2.12,-1.84),(HS(.39),-1.84,-.02),(HS(.30),-.02,.31)],ST,'Hardened 500 HV','Bought or turned, shank 0.78, thread S0.6 on the last 0.33',qty=3,color='#c3c8cf')
def lug(z): return unary_union([box(min(sx*10,sx*13),min(sy*14,sy*w),max(sx*10,sx*13),max(sy*14,sy*w)) for sx in(1,-1) for sy in(1,-1) for w in [z]]).buffer(-.3).buffer(.3)
body=lambda r,l:C(r,q=90).union(lug(l)) if l else C(r,q=90)
crown_h=None
import casegeo as CG
S6=[pol(CG.RS,a) for a in range(CG.A0,CG.A0+360,60)]; _hol=lambda q:unary_union([C(q,*p) for p in S6])
_zs=[CG.ZJ,-2.75,-2.45,-2.25,-1.6,-1.0,-.4,.4,1.0,1.30,CG.ZB]; _cs=[]
for _a,_b in zip(_zs,_zs[1:]):
    _m=(_a+_b)/2; _g=body(CG.rout(_m),23.3 if _m<-1.6 else 22.6 if _m<.5 else 20.5) if _a>=-2.45 else C(CG.rout(_m),q=90)
    _g=_g.difference(C(14.9 if _b<=-2.25 else 16.25 if _b<=-1.0 else 17.6,q=90)); _cs.append((_g.difference(_hol(.40)) if _b<=-2.45 else _g.difference(ring(18.50,19.00)) if _a==1.30 else _g,_a,_b))
add(602,'case','Case',_cs+[(ring(17.6,18.20),CG.ZB,3.00)],AU5,'Mirror all over; lug edges rounded','CNC mill and turn, hand finish',color='#dda184',note='Neck thread 36.5 x 0.35 for the bezel. Steps drawn here only show the levels: the outside is one smooth curve, see the case figure.')
_bz=[(CG.ZB,2.0,18.24),(2.0,2.5,18.24),(2.5,3.05,18.24),(3.05,3.58,17.70),(3.58,3.95,17.35),(3.95,4.25,18.32),(4.25,4.45,18.32),(4.45,4.55,18.32)]
add(615,'bezel','Bezel',[(ring(i,CG.rout((a+b)/2) if b<2.1 or a>2.1 else 20.0),a,b) for a,b,i in _bz],AU5,'Mirror all over','Turn, thread 36.5 x 0.35, hand finish',color='#dda184',note='Screws onto the case neck and clamps the tree module through the base ring. Outside: one smooth curve with the case. Finish both screwed together. See the case figure.')
add(616,'bezel_gasket','Bezel O-ring',[(ring(18.55,18.95),1.30,1.60)],'Hytrel or nitrile (NBR 70)','As moulded','Bought, 37.1 x 0.40',color='#222222')
add(603,'crystal','Front crystal',[(C(18.0,q=90),3.95,4.85)],'Sapphire','Flat, anti-reflective both faces, top edge rounded 0.30','Bought to drawing',color='#dfeaf2')
add(604,'crystal_gasket','Crystal gasket',[(ring(18.0,18.34),3.97,4.55)],'Hytrel or nylon 6.6','As moulded','Bought to size',color='#e8e8e8')
# Hebrew engraved in the case back, on the gold ring around the window. One line, centered at 12.
# Laid out as seen from the back (right to left), then mirrored into the dial-side frame that every part uses.
HEBF=FontProperties(fname='fonts/FrankRuhlLibre-Hebrew-Bold.ttf')
HBASE,HH,HGAP,HWORD,HDEEP=14.25,1.95,.42,1.35,.12   # baseline radius, letter height, letter gap, word gap, depth
def heb(ch):
    tp=TextPath((0,0),ch,size=10,prop=HEBF); g=Polygon()
    for q in tp.to_polygons(): g=g.symmetric_difference(Polygon(q).buffer(0))
    k=HH/TextPath((0,0),'\u05d3',size=10,prop=HEBF).get_extents().height; g=scale(g,k,k,origin=(0,0)); b=g.bounds
    return translate(g,-(b[0]+b[2])/2,-b[1]),b[2]-b[0]
HEB='\u05dc\u05d3\u05d5\u05e8 \u05d5\u05d3\u05d5\u05e8'   # lamed dalet vav resh, vav dalet vav resh
gl=[heb(c) if c!=' ' else (None,HWORD-2*HGAP) for c in HEB]; x=(sum(w for _,w in gl)+HGAP*(len(gl)-1))/2; HB=[]
for g,w in gl:      # start at the right edge and step left
    if g is not None: HB.append(rotate(translate(g,0,HBASE),-math.degrees((x-w/2)/(HBASE+HH/2)),origin=(0,0)))
    x-=w+HGAP
LETB=scale(unary_union(HB),-1,1,origin=(0,0)); print('hebrew',[round(v,2) for v in LETB.bounds],len(LETB.geoms),'radii',round(LETB.distance(Point(0,0)),2),round(LETB.hausdorff_distance(Point(0,0)),2))
_zs=[-4.55,-4.45,-4.30,-4.10,-3.97,-3.75,CG.ZS,-3.40,CG.ZJ]; _bk=[]
for _a,_b in zip(_zs,_zs[1:]):
    _ri=13.2 if _b<=-3.97 else 12.9 if _b<=-3.40 else 13.7
    _bk.append((C(CG.rout((_a+_b)/2),q=90).difference(C(_ri,q=60)).difference(_hol(.66 if _b<=CG.ZS else .45)),_a,_b))
add(605,'case_back','Case back',_bk+[(ring(13.7,14.87),CG.ZJ,-3.08),(ring(13.7,14.53),-3.08,-2.56),(ring(13.7,14.87),-2.56,-2.36)],AU5,'Mirror; Hebrew letters engraved into the dome, floor laser-blackened','Turn, drill, 5-axis engrave',color='#dda184',note='Outside: smooth curve, continuous with the case. Finish both screwed together. See the case figure.')
add(607,'back_gasket','Back O-ring',[(ring(14.53,14.9),-3.06,-2.58)],'Hytrel or nitrile (NBR 70)','As moulded','Bought, 28.9 x 0.45',color='#222222')
add(608,'back_screw','Case back screw S0.8',[(_hol(.60),-3.83,CG.ZS),(_hol(.38),CG.ZS,-2.50)],SS,'Polished head','Bought or turned',qty=6,color='#c3c8cf')
add(606,'back_crystal','Back crystal',[(C(13.17,q=60),-4.55,-3.97)],'Sapphire, smoked','Flat, edge rounded 0.10','Bought to drawing',color='#8b929b')
json_ok=1
pickle.dump(dict(LETB=LETB,SOIL=ROOTF.difference(ROOTS.buffer(.01))),open("letters.pkl","wb")); pickle.dump(PARTS,open("parts.pkl","wb"))
