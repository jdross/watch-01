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
import sky as SK
_ad=C(15.9,q=90).difference(SK.FEET)
add(105,'cam_wheel','24-hour wheel with the sky',[(rotate(G40,mesh_ang(30,40,-90),origin=(0,0)).difference(C(1.262,q=48)),.32,.46),(web,.46,.49),(C(15.9,q=90).difference(C(1.262,q=48)).difference(SK.FEET),.49,.60),(web.difference(GRV),.60,.66),(C(15.9,q=90).difference(C(8.6,q=90)).difference(SK.FEET),.60,.66),(web.difference(GRV),.66,.80)],CU,'Front and groove black DLC. Day half with 100 engraved rays, bronze PVD over the DLC, fading out. Groove floor and edges the same, no gold. Underside and gear bare, rim polished, Ra 0.1','CNC mill, gear-cut, engrave rays on a rose engine, on the groove floor by laser, polish groove walls, coat below 200 C, bronze through a raised mask',grp='cam',color='#4e515a',note='One piece. The rim runs between ruby supports 211 and 212. This sheet and the DXF files 105 to 108 show the 18:00 position, sun at 3. The STEP files show 06:00, half a turn on.')
add(106,'sun','Sun',[(SK.SUNF,.49,.66),(SK.SUNG,.66,.72),(SK.SUND,.72,.79)],'Yellow gold 18k 2N','Domed, 40 engraved rays, polished','Turn, engrave, press two feet into the wheel and laser-weld from the back',grp='cam',color='#ecc052')
add(107,'moon','Moon',[(SK.MOONF,.49,.66),(SK.MOONG,.66,.76)],'White gold 18k (Pd 13%)','Polished','Laser cut, press two feet into the wheel and laser-weld from the back',grp='cam',color='#e6e8ea')
add(108,'stars','Stars',[(SK.STARS1,.65,.665),(SK.STARS2,.79,.805)],'Sterling silver 925','Bright cut','Engrave 0.05 deep, fill with silver, finish flush; shown 0.005 proud',grp='cam',color='#dfe3e8')
# ---- plates
BOSS=[pol(16.75,a) for a in (42,138,-22,202)]
boss=unary_union([C(.62,*b) for b in BOSS]).intersection(C(17.4,q=60)); sc=lambda r:unary_union([C(r,*b) for b in BOSS])
plate=C(17.4,q=60)
pn=unary_union([C(.152,*pol(17.15,a)) for a in (60,240)]); HS=lambda r:unary_union([C(r,*pol(16.72,a)) for a in (90,210,330)])
pocket=C(1.45).union(C(1.95,*TB)).union(C(1.75))
wins=[]
for a0,a1 in ((20,70),(80,100),(110,160),(170,215),(222,262),(278,318),(325,370)):
    aa=np.linspace(a0+2,a1-2,14); wins.append(Polygon([pol(15.6,a) for a in aa]+[pol(9.6,a) for a in aa[::-1]]).buffer(-.5).buffer(.5))
wins=unary_union(wins)
ft=lambda r:Polygon()     # the holder locates and holds the movement; dial feet can be added when Vaucher's drawing is here
add(201,'module_plate','Module plate',[(plate.difference(C(1.05)).difference(C(.8,*TB)).difference(sc(.25)).difference(pn).difference(HS(.32)).difference(ft(.25)),0,.10),(plate.difference(pocket).difference(sc(.25)).difference(pn).difference(HS(.32)).difference(ft(.25)),.10,.18),(plate.difference(pocket).difference(sc(.25)).difference(pn).difference(HS(.32)).difference(SK.LOW),.18,.33),(plate.difference(pocket).difference(sc(.25)).difference(pn).difference(SK.LOW),.33,.45)],BR,BLACK,'CNC mill',color='#3a3d44')
XR=XP+M*ZA/2
SLOT=box(-XR-M-.04,-13.3,XR+M+.04,-1.62); REC=box(-2.42,-13.3,2.42,-1.62)
rack=rack_teeth(XR,YP-LIFT-.75,YP+.75,out=False)     # teeth that point inward from the slot edge
arms=unary_union([ring(15.95,17.4),C(1.62),box(-3.15,-13.9,3.15,-1.3)]+[LineString([(0,0),pol(3.2,a),pol(9.5,a+s),pol(16.6,a+1.6*s)]).buffer(w,join_style=1) for a,s,w in ((38,8,.5),(142,-8,.5),(76,-6,.42),(104,6,.42),(8,-6,.45),(172,6,.45))]+[LineString([(m*2.6,-12.8),pol(16.6,-90+m*28)]).buffer(.5) for m in(1,-1)]+[box(-1,-16.5,1,-13)]).buffer(.35).buffer(-.35)
land=SLOT.difference(rack)
HL=SK.hills(arms.union(boss),SLOT,REC,land,sc(.32).union(pn))
add(202,'tree_bridge','Tree bridge with hills',[(ring(16.75,17.4).union(boss).difference(sc(.32)).difference(pn),.45,.84),(HL[0],.84,.99),(HL[1],.99,1.12),(HL[2],1.12,1.18)],BR,BLACK+'; slideways and rack bare. Signature: a slight change of gloss only','CNC mill; slot and rack by wire EDM; coat; laser mark the signature',color='#33363d',note='The skyline is the bridge: two ridges, the front one 0.06 higher. The signature is the layer LASER_MARK_SIGNATURE in the DXF file. Mark a sample first, for approval.')
add(211,'support_low','Lower ruby support',[(SK.LOW,.18,.475)],'Synthetic ruby','Polished, Ra 0.05','Bought, press in, set height 0.475',qty=4,color='#d0214f',note='The wheel rim rests on these. Clearance 0.015.')
add(212,'support_high','Upper ruby support',[(SK.HIGH,.68,.99)],'Synthetic ruby','Polished, Ra 0.05','Bought, press into the bridge from below, set height 0.68',qty=3,color='#d0214f',note='Keeps the rim from tipping up. Clearance 0.02.')
add(203,'center_tube','Center tube',[(ring(1.05,1.25),.48,1.04),(ring(.27,1.25),1.04,1.18),(ring(.27,RPOST),1.18,3.34)],ST,'Hardened 600 HV, bore polished','Turn, harden, hone',color='#c3c8cf')
add(204,'spacer_ring','Spacer ring',[(ring(16.9,17.4).union(boss).difference(sc(.32)).difference(pn),1.18,3.13)],BR,BLACK,'Turn, mill bosses',color='#33363d')
ROOTF=unary_union([Polygon(g.exterior) for g in getattr(ROOTS.buffer(.012),'geoms',[ROOTS.buffer(.012)])]).buffer(-.012); ROOTF=ROOTF.intersection(EARTH).union(ROOTS); _E=ring(16.4,17.4).union(EARTH).union(boss).intersection(C(17.4,q=60)).difference(ROOTF.buffer(.01)); ROOTF=unary_union([ROOTF]+[q.buffer(.0125) for q in sorted(getattr(_E,'geoms',[_E]),key=lambda q:q.area)[:-1]]).buffer(.002).buffer(-.002)     # roots with the soil between the strands closed
add(205,'earth_plate','Earth plate',[(ring(16.4,17.4).union(EARTH).union(boss).intersection(C(17.4,q=60)).difference(ROOTF.buffer(.01)).difference(sc(.32)).difference(pn),3.13,3.25)],'Steel 1.4310, sheet 0.12',BLACK,'Laser or wire EDM',color='#2f3138')
add(209,'module_screw','Module screw S0.6',[(sc(.245),.02,3.25),(sc(.42),3.25,3.43)],ST,'Hardened 500 HV, polished head','Turn, thread S0.6 on the last 0.45',qty=4,color='#c3c8cf',note='Goes in from the dial side and threads into the module plate. Head slot 0.10 wide, 0.08 deep.')
add(210,'locating_pin','Locating pin',[(unary_union([C(.15,*pol(17.15,a)) for a in (60,240)]),.02,3.24)],ST,'Hardened 600 HV','Turn, press into module plate',qty=2,color='#c3c8cf')
add(206,'roots','Roots',[(ROOTF,3.13,3.21),(ROOTS,3.21,3.36)],AU5,'Carved bark, relief up to 0.15, polished along the lines; floor black rhodium','CNC mill to the STL file, finish by hand along the bark, plate the floor, set flush into the earth plate, laser weld from the back',color='#b8784c',note='One piece. The floor between the root strands is 0.08 thick and black rhodium plated, so it reads as soil.')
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
add(320,'trunk','Trunk',[(BARK.difference(piv).difference(unary_union([C(.20,*s) for s in SCR0])),zb,zb+.14),(BARK,zb+.14,zb+.32)],AU5,'Carved bark, relief up to 0.17, polished along the lines','CNC mill to the STL file, tap from the back, finish by hand along the bark',grp='carriage',color='#b8784c',note='Two blind holes S0.4 from the back, 0.25 deep. Two pivot holes 0.128, 0.13 deep.')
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
# lettering on the ring: own outlines, cut in relief on the ring itself (lettering.py has the exact facets)
import lettering; MOT=lettering.letters()
add(207,'base_ring','Base ring with lettering',[(ring(16.3,17.55).difference(sc(.50)),3.25,3.45),(ring(16.3,17.55),3.45,3.58)],'Yellow gold 18k 2N','Black rhodium, matt; letter facets bare gold, polished','Turn; mill the ground around the letters; plate black; cut the letter facets with a diamond',color='#35373d',note='One piece with the letters: see sheet 208.')
add(208,'motto','Lettering relief, cut on part 207',[(MOT,3.58,3.592),(MOT.buffer(-.012),3.592,3.624)],'Yellow gold 18k 2N','Facets bare gold, polished, no black left on them','Same piece as 207, not a separate part. Diamond cutter, 126.9 degrees included',color='#ecc052',note='Two flat facets on every stroke, 26.6 degrees from the ring, meeting in a ridge along the middle. Height of the ridge = 0.012 + half the distance to the nearest edge, 0.044 at most.')
# ---- base movement (bought): published size 30.00 x 2.60 mm. Rim height, stem height and hand fits are PROVISIONAL until Vaucher's drawing is here. The visible model is movement_model.py
RIM=-1.85; CY=-1.20
add(1,'movement','Base movement, Vaucher VMF 5501, no date',[(C(15.0,q=60),RIM,0),(C(14.75,q=60),-2.60,RIM),(ring(.45,.74),0,.35),(C(.445),0,.65)],'Bought','Bridges and rotor engraved','Bought; see engraving sheet',grp='base',color='#7d818a')
CLB=box(12,-1.2,18,1.2)
add(601,'movement_holder','Movement holder',[(ring(14.80,15.38),-2.05,RIM),(ring(15.03,15.38).difference(CLB),RIM,-1.60),(ring(15.03,16.05).difference(CLB),-1.60,-1.00),(ring(15.03,17.45).difference(CLB).difference(HS(.55)),-1.00,-.69),(ring(15.03,17.45).difference(CLB).difference(HS(.42)),-.69,-.02)],BR,BLACK,'CNC mill, turn the bore and lip in one setting',color='#33363d',note='The movement drops in from the front and its rim rests on the lip. The module plate closes it from above. Lip height 1.85 is PROVISIONAL.')
add(609,'holder_screw','Holder screw S0.6',[(HS(.50),-.97,-.69),(HS(.39),-.69,-.02),(HS(.30),-.02,.31)],ST,'Hardened 500 HV','Bought or turned, shank 0.78, thread S0.6 on the last 0.33',qty=3,color='#c3c8cf')
def lug(z): return unary_union([box(min(sx*10,sx*13),min(sy*14,sy*w),max(sx*10,sx*13),max(sy*14,sy*w)) for sx in(1,-1) for sy in(1,-1) for w in [z]]).buffer(-.3).buffer(.3)
body=lambda r,l:C(r,q=90).union(lug(l)) if l else C(r,q=90)
crown_h=None
import casegeo as CG
S6=[pol(CG.RS,a) for a in range(CG.A0,CG.A0+360,60)]; _hol=lambda q:unary_union([C(q,*p) for p in S6])
_zs=[CG.ZJ,-2.32,-2.02,-1.65,-1.50,-1.0,-.4,.4,1.0,1.30,CG.ZB]; _cs=[]
for _a,_b in zip(_zs,_zs[1:]):
    _m=(_a+_b)/2; _g=body(CG.rout(_m),23.3 if _m<-1.2 else 22.6 if _m<.5 else 20.5) if _a>=-2.32 else C(CG.rout(_m),q=90)
    _g=_g.difference(C(17.6 if _b<=-2.32 else 15.45 if _b<=-1.65 else 16.15 if _b<=-1.0 else 17.6,q=90)); _g=_g.difference(_hol(.40)) if -2.32<=_a and _b<=-1.50 else _g
    _cs.append((_g.difference(ring(15.55,16.05)) if _a==-2.32 else _g.difference(ring(18.50,19.00)) if _a==1.30 else _g,_a,_b))
add(602,'case','Case',_cs+[(ring(17.6,18.20),CG.ZB,3.00)],AU5,'Mirror all over; lug edges rounded','CNC mill and turn, hand finish',color='#dda184',note='Neck thread 36.5 x 0.35 for the bezel. Steps drawn here only show the levels: the outside is one smooth curve, see the case figure.')
_bz=[(CG.ZB,2.0,18.24),(2.0,2.5,18.24),(2.5,3.05,18.24),(3.05,3.58,17.70),(3.58,3.95,17.35),(3.95,4.25,18.32),(4.25,4.45,18.32),(4.45,4.55,18.32)]
add(615,'bezel','Bezel',[(ring(i,CG.rout((a+b)/2) if b<2.1 or a>2.1 else 20.0),a,b) for a,b,i in _bz],AU5,'Mirror all over','Turn, thread 36.5 x 0.35, hand finish',color='#dda184',note='Screws onto the case neck and clamps the tree module through the base ring. Outside: one smooth curve with the case. Finish both screwed together. See the case figure.')
add(616,'bezel_gasket','Bezel O-ring',[(ring(18.55,18.95),1.30,1.60)],'Hytrel or nitrile (NBR 70)','As moulded','Bought, 37.1 x 0.40',color='#222222')
add(603,'crystal','Front crystal',[(C(18.0,q=90),3.95,4.85)],'Sapphire','Flat, anti-reflective both faces, top edge rounded 0.30','Bought to drawing',color='#dfeaf2')
add(604,'crystal_gasket','Crystal gasket',[(ring(18.0,18.34),3.97,4.55)],'Hytrel or nylon 6.6','As moulded','Bought to size',color='#e8e8e8')
_zs=[-3.58,-3.54,-3.45,-3.30,-3.12,-2.95,-2.82,CG.ZS,-2.55,CG.ZJ]; _bk=[]
for _a,_b in zip(_zs,_zs[1:]):
    _ri=14.88 if _b<=-2.95 else 14.60 if _b<=-2.70 else 14.95
    _bk.append((C(CG.rout((_a+_b)/2),q=90).difference(C(_ri,q=60)).difference(_hol(.66 if _b<=CG.ZS else .45)),_a,_b))
add(605,'case_back','Case back',_bk+[(ring(14.95,17.55).difference(_hol(.35)),CG.ZJ,-2.32)],AU5,'Mirror all over, plain, no lettering','Turn, drill',color='#dda184',note='Outside: smooth curve, continuous with the case. Finish both screwed together. See the case figure.')
add(607,'back_gasket','Back O-ring',[(ring(15.60,16.0),-2.32,-2.02)],'Hytrel or nitrile (NBR 70)','As moulded','Bought, 31.2 x 0.40',color='#222222')
add(608,'back_screw','Case back screw S0.6',[(_hol(.45),-3.06,CG.ZS),(_hol(.28),CG.ZS,-1.72)],SS,'Polished head','Bought or turned',qty=6,color='#c3c8cf')
add(606,'back_crystal','Back crystal',[(C(14.85,q=60),-3.58,-2.95)],'Sapphire','Flat, clear, anti-reflective inside, edge rounded 0.10','Bought to drawing',color='#c9d3da')
json_ok=1
pickle.dump(dict(SOIL=ROOTF.difference(ROOTS.buffer(.01))),open("letters.pkl","wb")); pickle.dump(PARTS,open("parts.pkl","wb"))
