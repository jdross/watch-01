"""per-shot binary: for every frame and sub-pass, part transforms, camera, lights. Also the studio picture at several roughness levels."""
import sys,json,math,numpy as np
from shots import *
NPS=dict(hook=16,dive=24,heart=24); nps=lambda s:NPS.get(s,12)
ME=json.load(open('web/watch.json')); G=[(m['part'],eval(m['grp']) if m['grp'][0]=='(' else m['grp'].strip("'")) for m in ME]
rs=np.random.RandomState(3)
halt=lambda i,b:(lambda f:f(f,i,1.))(lambda f,i,s:0 if i==0 else (i%b)*s/b+f(f,i//b,s/b))
def cambasis(s):
    p=np.array(s['pos']);t=np.array(s['tgt'],float); f=t-p; d=np.linalg.norm(f); f/=d; el,az=R(s['el']),R(s['az'])
    up=np.array((-math.sin(az)*math.sin(el),math.cos(az)*math.sin(el),math.cos(el)))*(1 if el>=0 else -1); up=np.array(s['up'],float) if 'up' in s else up; x=np.cross(f,up); x/=np.linalg.norm(x); y=np.cross(x,f); return p,t,x,y,f,d
BELOW={'case_back','back_crystal','back_screw','back_gasket','movement','movement_holder','holder_screw'}   # behind the module plate
ABOVE={'crystal','crystal_gasket','hour_hand','minute_hand','base_ring','motto','roots','trunk','earth_plate','spacer_ring'}|{f'guide_{k}' for k in range(6)}|{f'pinion_{k}_{s}' for k in range(7) for s in('right','left')}|{f'bough_{k}_{s}' for k in range(6) for s in('right','left')}|{'shoot'}
CULL={}
def main(names):
    meta={}
    for sh in names:
        NP=nps(sh)
        D,fn=SHOTS[sh]; N=round(D*FPS); out=np.zeros((N,NP,len(G),6),np.float32); cam=np.zeros((N,NP,24),np.float32)
        for f in range(N):
            for i in range(NP):
                c0=fn(f/FPS); t=f/FPS+((halt(i+1,2)-.5)*c0['shut'])/FPS; s=fn(max(0,t))
                P={}
                for j,(p,grp) in enumerate(G):
                    k=(repr(grp))
                    if k not in P:
                        a,cc,tr=pose(grp,s['h'],s['mt'],s['rot']); a=R(a); c_,s_=math.cos(a),math.sin(a)
                        P[k]=(c_,s_,cc[0]-(cc[0]*c_-cc[1]*s_)+tr[0],cc[1]-(cc[0]*s_+cc[1]*c_)+tr[1])
                    u=UOF[p]; out[f,i,j]=(*P[k],s['off'].get(u,0),1 if (u in s['hide'] and not (sh=='cam' and p in('cam_roller','cam_roller_pin'))) or p in s['hide'] or (sh in CULL and p in CULL[sh]) else 0)
                p,tg,x,y,fw,d=cambasis(s); r=math.sqrt(halt(i+1,3)); th=2*math.pi*halt(i+1,5); lens=s['f']*.09
                eye=p+x*lens*r*math.cos(th)+y*lens*r*math.sin(th)
                offs=[v for v in s['off'].values()] or [0]; zc=(max(offs)+min(offs))/2 if sh=='explode' else 0; rad=25.5+((max(offs)-min(offs))/2 if sh=='explode' else 0)
                # light: even passes = key softbox, odd passes = sky dome (gives soft contact shadows)
                q=i//2; nq=NP//2; sgn=max(-1,min(1,s['el']/22))
                if i%2==0: az,el=-48+s['env']*.5+(halt(q+1,2)-.5)*34,48+(halt(q+1,3)-.5)*26
                else: az,el=360*(q+.5)/nq+20,90-math.degrees(math.asin(math.sqrt(.05+.75*halt(q+1,2))))
                L=orb((0,0,0),1,az,sgn*el)
                cam[f,i]=(*eye,*tg,*y,s['fov'],halt(i+1,2)-.5,halt(i+1,3)-.5,*L,1-i%2,zc,rad,s['env'],360*abs(fn((f+1)/FPS)['h']-c0['h'])*c0['shut']/NP,0,0,0,0)
        out.tofile(f'web/{sh}.obj.bin'); cam.tofile(f'web/{sh}.cam.bin'); meta[sh]=N
    try: old=json.load(open('web/meta.json'))
    except Exception: old={}
    old.update(meta); old['NPS']={s:nps(s) for s in SHOTS}; json.dump(old,open('web/meta.json','w')); print(old)
def studio():
    H,W=128,256
    lon=(np.arange(W)+.5)/W*2*np.pi-np.pi; lat=np.pi/2-(np.arange(H)+.5)/H*np.pi; lo,la=np.meshgrid(lon,lat); d=np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)
    def b(az,el,w,h,soft,rgb):
        n=np.array(orb((0,0,0),1,az,el)); up=np.array([0,0,1.]) if abs(el)<80 else np.array([0,1.,0]); x=np.cross(up,n); x/=np.linalg.norm(x); y=np.cross(n,x)
        f=d@n; px=np.degrees(np.arctan2(d@x,f)); py=np.degrees(np.arctan2(d@y,f)); s=lambda v,q:1/(1+np.exp((np.abs(v)-q)/soft)); return (s(px,w)*s(py,h)*(f>0))[...,None]*np.array(rgb)
    E=np.full((H,W,3),.02)+.05*np.clip(d[...,2:],0,1)
    E+=b(-55,48,24,16,2.5,(5.2,4.9,4.5))+b(70,35,8,30,2,(3.6,3.9,4.4))+b(180,40,40,7,2,(4.6,4.4,4.1))+b(15,74,13,5,3,(2.0,1.9,1.8))+b(0,12,60,3,2,(1.2,1.1,1.0))
    E+=b(0,89,48,40,9,(.36,.34,.32))
    E+=b(-60,-50,24,16,2.5,(4.6,4.5,4.4))+b(60,-60,14,24,3,(2.6,2.8,3.1))+b(180,-35,40,8,2,(3.,3.,3.))
    E+=b(176,-62,17,26,8,(.80,.78,.76))+b(0,-88,40,30,12,(.16,.16,.165))
    lv=[E]; h,w=64,128; e=E.reshape(h,2,w,2,3).mean((1,3)); dd=d.reshape(h,2,w,2,3).mean((1,3)).reshape(-1,3); dd/=np.linalg.norm(dd,axis=1)[:,None]; sa=np.cos((np.pi/2-(np.arange(h)+.5)/h*np.pi)).repeat(w); ev=e.reshape(-1,3)
    for r in (.2,.35,.5,.75,1.):
        a=r*r; c=np.clip(dd@dd.T,-1,1); nh2=(1+c)/2; D=a*a/((nh2*(a*a-1)+1)**2)*np.clip(c,0,1)*sa[None]; D/=D.sum(1,keepdims=True); g=(D@ev).reshape(h,w,3)
        lv.append(np.repeat(np.repeat(g,2,0),2,1) if 0 else np.stack([np.stack([np.interp((np.arange(W)+.5)/2-.5,np.arange(w),row,period=w) for row in g[...,k]]) for k in range(3)],-1))
        g=lv[-1]; yy=np.clip((np.arange(H)+.5)/2-.5,0,h-1); y0=yy.astype(int); y1=np.minimum(y0+1,h-1); t=(yy-y0)[:,None,None]; lv[-1]=g[y0]*(1-t)+g[y1]*t
    np.concatenate([np.c_[l.reshape(-1,3),np.ones(H*W)] for l in lv]).astype(np.float32).tofile('web/env.bin')
if __name__=='__main__':
    studio(); main(sys.argv[1:] or list(SHOTS))
