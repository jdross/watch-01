import pickle,math,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle; from shapely.geometry import LineString
from scipy.interpolate import CubicSpline
P=pickle.load(open('parts.pkl','rb'))
from movement_model import MV
PD=[p for p in P if p['name']!='movement']+MV
def section(axis,at,lo,hi,fn,title,labels,asp,size):
    f,x=plt.subplots(figsize=size); ln=LineString([(lo,at),(hi,at)]) if axis=='y' else LineString([(at,lo),(at,hi)])
    true=hi-lo>20 and axis=='y'
    if true:      # case parts with their true outline
        import casegeo as CG
        for q in (np.vstack([CG.band(),[(19.0,CG.ZB),(19.0,1.30),(18.5,1.30),(18.5,CG.ZB)],CG.CASEIN]),np.vstack([CG.bezel(),CG.BEZIN]),np.vstack([CG.back(),CG.INNER])):
            for m in(1,-1): x.fill(m*q[:,0],q[:,1],fc='#dda184',ec='k',lw=.4)
    for p in PD:
        if true and p['name'] in('case','bezel','case_back'): continue
        for g,a,b in p['layers']:
            q=g.intersection(ln)
            for s in getattr(q,'geoms',[q]):
                if s.length<.004: continue
                c=[t[0 if axis=='y' else 1] for t in s.coords]; x.add_patch(Rectangle((min(c),a),max(c)-min(c),b-a,fc=p['color'],ec='k',lw=.3))
    for t,(u,v),(tu,tv) in labels: x.annotate(t,(u,v),(tu,tv),fontsize=7.5,arrowprops=dict(arrowstyle='-',lw=.5),va='center',bbox=dict(fc='w',ec='none',pad=1.2,alpha=.9))
    x.set_xlim(lo,hi); x.set_ylim(-4.7 if hi-lo>20 else -.2,5.4 if hi-lo>20 else 4.2); x.set_aspect(asp); x.set_xlabel(('x' if axis=='y' else 'y')+' from the hand axis, mm',fontsize=8); x.set_ylabel('height above dial seat, mm',fontsize=8); x.tick_params(labelsize=7); x.set_title(title,fontsize=9,loc='left')
    f.tight_layout(); f.savefig(fn,dpi=200); plt.close(f)
section('y',0.0,-20.5,20.5,'out/sec_full.png','Section through the hand axis, across the watch. Heights drawn 1.6 times larger.',[],1.6,(10,4.6))
section('y',-2.6,-3.2,3.2,'out/sec_mech.png','Section through the two pinion arbors, y = -2.600. True proportions.',
 [('trunk',(0,2.93),(-3.1,3.7)),('guide 5 with bough pair 5',(-.4,2.64),(-3.1,3.35)),('guide 0 with center shoot',(-.6,1.36),(-3.1,.62)),('slide wing',(-2.2,.9),(-3.1,.2)),('24-hour wheel',(1.8,.7),(2.3,.15)),('arbor',(1.415,2.8),(2.3,3.6)),('pinion 6, 15 teeth',(1.85,2.66),(2.3,3.25)),('pinion 0 on the rack',(1.55,1.1),(2.35,.45))],1,(10,6.9))
BAR=(21.70,-1.90)
def case_fig():
    import casegeo as CG
    f,(x,y,w)=plt.subplots(1,3,figsize=(12.4,5.9),gridspec_kw=dict(width_ratios=[1.35,1.25,.72]))
    lab=lambda ax,u,v,dx=.12,ha='left',dy=0: (ax.plot(u,v,'o',ms=2.5,color='#1f4e79'),ax.annotate(f'({u:.2f}, {v:.2f})',(u,v),(u+dx,v+dy),fontsize=5.8,ha=ha,va='center',color='#1f4e79',arrowprops=dict(arrowstyle='-',lw=.25,color='#1f4e79')))
    case=np.vstack([CG.band(),[(19.0,CG.ZB),(19.0,1.30),(18.5,1.30),(18.5,CG.ZB)],CG.CASEIN]); bez=np.vstack([CG.bezel(),CG.BEZIN]); bk=np.vstack([CG.back(),CG.INNER])
    for q,c in((case,'#dda184'),(bez,'#ecc3ac'),(bk,'#c98a6c')): x.fill(q[:,0],q[:,1],fc=c,ec='k',lw=.7)
    for (a,b,c,d) in((18.55,18.95,1.30,1.60),(15.60,16.00,-2.32,-2.02)): x.add_patch(Rectangle((a,c),b-a,d-c,fc='#222'))
    x.text(17.35,.2,'case 602',fontsize=6.5,rotation=90,ha='right'); x.text(17.2,4.9,'bezel 615',fontsize=6.5,ha='right'); x.text(14.4,-3.3,'case back 605',fontsize=6.5,ha='right',va='center'); x.text(17.3,2.5,'thread\n36.5 x 0.35',fontsize=6,ha='right',va='center')
    x.axhline(-1.20,color='#a33',lw=.5,ls='-.'); x.text(10.95,-.62,"crown bore dia 1.60,\n1.20 below dial seat,\nPROVISIONAL",fontsize=5.8,color='#a33',va='bottom')
    x.plot([CG.RS]*2,[-4.4,-1.4],color='#a33',lw=.5,ls='-.'); x.text(CG.RS,-4.5,'screw circle, radius 16.55',fontsize=5.8,color='#a33',ha='left',va='top')
    for (u,v),dy in zip(CG.SIDE,(-.1,-.62,-.3,-.28,-.3,-.25,-.15,-.1,0,0,0,.05,.05,.1,.25)): lab(x,u,v,-.35 if u<15 else .55,'right' if u<15 else 'left',dy if u>14 else -.05)
    lab(x,CG.RB,CG.ZB,.55,dy=-.1)
    for u,v in [(18.32,3.95),(17.35,3.58),(17.60,3.00),(17.60,-1.00),(16.15,-1.65),(15.45,-2.32),(14.60,-2.70)]: lab(x,u,v,-.5,'right',.12)
    x.set_xlim(10.8,22.7); x.set_ylim(-5.6,5.5); x.set_title('Half section (radius, height). Outside of case back, case and bezel:\none spline from the back window to the glass, finished together.',fontsize=7.5,loc='left')
    TT=CG.sp(CG.TOP[1:]); BB=CG.sp(CG.BOT[:3]); L=np.vstack([CG.TOP[:1],TT,CG.arc(CG.TOP[-1],CG.TIP,CG.BOT[0]),BB,CG.BOT[3:],CG.TOP[:1]]); y.fill(L[:,0],L[:,1],fc='#dda184',ec='k',lw=.8)
    y.plot(*BAR,'o',ms=8,mfc='w',mec='k'); y.text(15.6,.1,f'spring bar hole dia 1.00 x 1.2 deep\nat ({BAR[0]:.2f}, {BAR[1]:.2f}), from inside',fontsize=6.3,ha='center',va='center')
    for u,v in CG.TOP: lab(y,u,v,.15,dy=.3)
    lab(y,*CG.TIP,.15,dy=-.35)
    for u,v in CG.BOT: lab(y,u,v,-.15,'right' if u>12 else 'left',dy=-.35)
    y.set_xlim(11,26); y.set_ylim(-5.6,3); y.set_title('Lug, 4 off, side: (y, height). Inner face at x = 10.00, strap 20.00.\nTip: one arc. Edges rounded 0.50 outside, 0.30 inside.',fontsize=7.5,loc='left')
    Y=np.linspace(CG.OUT[0][0],23.3,60); w.fill(np.r_[CG.outer(Y),10,10],np.r_[Y,23.3,CG.OUT[0][0]],fc='#dda184',ec='k',lw=.8); a=np.linspace(.6,1.1,40); w.plot(20*np.cos(a),20*np.sin(a),'k--',lw=.6)
    for v,u in CG.OUT: lab(w,u,v)
    w.set_xlim(9.4,18.6); w.set_ylim(11,24.2); w.set_title('Lug from the front: (x, y).\nOuter face is one spline.',fontsize=7.5,loc='left')
    for q in(x,y,w): q.set_aspect('equal'); q.tick_params(labelsize=6.5)
    f.suptitle('Case (602), bezel (615) and case back (605). Six blind threads S0.6, 0.72 deep from the back, on radius 16.55 at 30, 90, 150, 210, 270 and 330 degrees, clear of the stem.',fontsize=9,x=.02,ha='left'); f.tight_layout(); f.savefig('out/case_fig.png',dpi=170); plt.close(f)
case_fig()
def zoom():
    N={p['name']:p for p in P}; f,a=plt.subplots(1,3,figsize=(11,4.6))
    def dr(x,n,b,t,extra=()):
        for m in (n,)+tuple(extra):
            for g,_,_ in N[m]['layers']:
                for q in getattr(g,'geoms',[g]):
                    x.fill(*q.exterior.xy,fc=N[m]['color'],alpha=.35,ec='k',lw=.6)
                    for h in q.interiors: x.fill(*h.xy,fc='w',ec='k',lw=.6)
        x.set_xlim(b[0],b[1]); x.set_ylim(b[2],b[3]); x.set_aspect('equal'); x.set_title(t,fontsize=8,loc='left'); x.tick_params(labelsize=6.5)
    dr(a[0],'pinion_6_right',(.1,2.4,-3.8,-1.5),'Pinion 6, 15 teeth, with bough 5 right',('bough_5_right',)); dr(a[1],'pinion_0_right',(.8,2,-3.2,-2.0),'Pinion 0, 8 teeth, on the bridge rack'); 
    g=N['tree_bridge']['layers'][2][0]
    for q in getattr(g,'geoms',[g]):
        a[1].plot(*q.exterior.xy,'k',lw=.6)
        for h in q.interiors: a[1].plot(*h.xy,'k',lw=.6)
    dr(a[2],'slide',(-3,3,-8,-1),'Slide in the bridge slot, tree full')
    for g,_,_ in N['tree_bridge']['layers'][1:]:
        for q in getattr(g,'geoms',[g]):
            a[2].plot(*q.exterior.xy,'k',lw=.5)
            for h in q.interiors: a[2].plot(*h.xy,'k',lw=.5)
    f.tight_layout(); f.savefig('out/zoom.png',dpi=190)
zoom()
