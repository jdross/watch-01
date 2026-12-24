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
for i,(box_,t) in enumerate([((-9.5,9.5,-17.8,-14.2),'Ring, 6 o\'clock: L\u2019DOR V\u2019DOR. The rest of the ring is plain.')]):
    a=f.add_axes([.27,.62,.46,.3]); pat(a,P['base_ring']['layers'][2][0],'#9a9da4',1); pat(a,P['motto']['layers'][0][0],'#ecc052',2)
    a.set_xlim(*box_[:2]); a.set_ylim(*box_[2:]); a.set_aspect('equal'); a.set_title(t,fontsize=8,loc='left'); a.tick_params(labelsize=6)
a=f.add_axes([.03,.05,.95,.50]); R=pickle.load(open('rotor_art.pkl','rb')); pat(a,R['outline'],'#4a3328',1)
for k in('rim','ring','field','flowers','words'): pat(a,R[k],'#dda184',2)
a.set_facecolor('w'); a.set_xlim(-14,14); a.set_ylim(-7.4,1.8); a.set_aspect('equal'); a.tick_params(labelsize=6)
a.set_title('Rotor of the movement, SEEN FROM THE BACK, hanging at rest. Read from right to left: lamed, dalet, vav, resh, space, vav, dalet, vav, resh. Light = raised, dark = cut 0.10 below.',fontsize=8,loc='left')
f.savefig('out/letters_fig.png',dpi=170)
