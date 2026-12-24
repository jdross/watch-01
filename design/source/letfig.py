"""Lettering figure for the specification, drawn from the final part layers, seen from the dial side."""
import pickle,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch
P={p['name']:p for p in pickle.load(open('parts.pkl','rb'))}
def pat(ax,g,c,z):
    for q in getattr(g,'geoms',[g]):
        v=[];k=[]
        for r in [q.exterior]+list(q.interiors): p=list(r.coords); v+=p; k+=[1]+[2]*(len(p)-2)+[79]
        ax.add_patch(PathPatch(Path(v,k),fc=c,ec='k',lw=.3,zorder=z))
f,x=plt.subplots(1,1,figsize=(13,5.0)); f2=f; x.remove()
for i,(box_,t) in enumerate([((-5.6,5.6,-17.45,-15.0),'Ring, 6 o\'clock: L\u2019DOR V\u2019DOR, two leaves as apostrophes. Two facets on every stroke, bare gold on black. The rest of the ring is plain.')]):
    a=f.add_axes([.14,.63,.72,.33]); pat(a,P['base_ring']['layers'][1][0],'#4a4c52',1)
    import lettering,numpy as np; from matplotlib.collections import PolyCollection
    T3,_=lettering.relief(lettering.letters(),s=.015); n=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; q=n[:,2]>.3; L=np.array([-.55,.65,.53]); s=np.clip(n[q]@L,0,1)[:,None]
    a.add_collection(PolyCollection(T3[q][:,:,:2],facecolors=np.clip(np.array([[.93,.75,.32]])*(.35+.95*s),0,1),edgecolors='none',antialiased=False,zorder=2))
    a.set_xlim(*box_[:2]); a.set_ylim(*box_[2:]); a.set_aspect('equal'); a.set_title(t,fontsize=8,loc='left'); a.tick_params(labelsize=6)
import os
if not os.path.exists('rotor_art.pkl'): raise SystemExit(f.savefig('out/ring_fig.png',dpi=170))   # the rotor of the movement is not part of the open files
a=f.add_axes([.03,.05,.95,.47]); R=pickle.load(open('rotor_art.pkl','rb')); pat(a,R['outline'],'#4a3328',1)
for k in('rim','ring','field','flowers','words'): pat(a,R[k],'#dda184',2)
a.set_facecolor('w'); a.set_xlim(-14,14); a.set_ylim(-7.4,1.8); a.set_aspect('equal'); a.tick_params(labelsize=6)
a.set_title('Rotor of the movement, SEEN FROM THE BACK, hanging at rest. Read from right to left: lamed, dalet, vav, resh, space, vav, dalet, vav, resh. Light = raised, dark = cut 0.10 below.',fontsize=8,loc='left')
f.savefig('out/letters_fig.png',dpi=170)
