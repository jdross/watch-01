import pickle; from geo import *
PARTS=pickle.load(open('parts.pkl','rb')); T=pickle.load(open('tree.pkl','rb'))
rho=lambda m:next(v for k,v in {'Nick':8.0,'Tita':4.43,'Steel':7.7,'Copp':8.3,'Brass':8.5,'Stain':8,'Rose':15,'White':15.7,'Yell':15.5,'Ster':10.4,'Sapp':3.98,'Synt':4,'Boug':6,'Hytr':1.2}.items() if m.startswith(k))
M_={}
for p in PARTS:
    m=sum(g.area*(b-a) for g,a,b in p['layers'])*rho(p['mat']); M_.setdefault(p['grp'] if p['grp'] in('carriage','shoot') else ('boughs' if p['grp'][0]=='bough' else 'pinions' if p['grp'][:6]=='pinion' else p['grp']),0); 
    k=p['grp'] if p['grp'] in('carriage','shoot') else ('boughs' if p['grp'][0]=='bough' else 'pinions' if p['grp'][:6]=='pinion' else p['grp']); M_[k]+=m
print({k:round(v,1) for k,v in M_.items()},'mg')
mv=(M_['carriage']+M_['boughs']+M_['pinions']+M_['shoot'])*1e-6; g=9.81
hs=np.arange(6,30,.05); dR=max(abs(np.gradient([LIFT*(1-grow(h)) for h in hs],hs)))  # mm per hour
print('moving mass kg',mv,'max rate mm/h',dR)
F=mv*g*2.0 # weight of all plus boughs' extra travel, conservative ×2
Fr=.2*mv*g*4
print('lift force mN',F*1e3,'friction',Fr*1e3)
Tc=(F+Fr)*dR*1e-3/math.radians(15); print('cam torque uNm',Tc*1e6,'at minute wheel uNm',Tc/24*1e6/.6)
for h in hs[::1]: pass
Rr=[(3+LIFT*(1-grow(h))) for h in hs]; pa=max(math.degrees(math.atan(abs(d)/math.radians(15)/r)) for d,r in zip(np.gradient([LIFT*(1-grow(h)) for h in hs],hs),Rr)); print('pressure angle',pa)
for a in A:
    for m in (1,):
        s=T[a['k']][m]; g_=s['full']; ex=[q for q in g_.exterior.coords if q[1]>-1]; L=max(math.hypot(x-1,y+1) for x,y in ex)
        # moment about the guide exit, uniform accel per g
        n=0;Mx=0
        for q in s['foliage']+[s['body']]:
            c=q.centroid; Mx+=q.area*TS*4.43e-6*9.81*math.hypot(c.x-1,c.y+1)   # N*mm*... kg*m/s2*mm
        w=BODY-.075; Z=w*TS**2/6; I=w*TS**3/12
        print(a['k'],'reach',round(L,1),'root stress per g MPa',round(Mx/Z,3),'g to 880 MPa',round(880/(Mx/Z)),'sag um/g ~',round(Mx*L*L/(3*110e3*I)*1e3*.8,1))
sh=mv*g*500; print('500 g on cam roller N',sh,'Hz')
