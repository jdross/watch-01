import pickle,math,numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.path import Path; from matplotlib.patches import PathPatch,Rectangle
from matplotlib.font_manager import FontProperties
from shapely.geometry import Point,box; from shapely.ops import unary_union
from spec_data import *; import dxf; import textwrap
zh=FontProperties(fname='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
P=pickle.load(open('parts.pkl','rb')); mm=1/25.4
COL=['#f2efe9','#dcd6cb','#c3bbad','#a9a091','#8f8675','#776f60']
def one(p):
    """first copy only, for parts that the assembly holds several times"""
    if p['name'] not in('module_screw','locating_pin','carriage_screw','back_screw','holder_screw'): return p['layers']
    c=max(p['layers'][0][0].geoms,key=lambda q:q.centroid.y).centroid; return [(max((q for q in g.geoms),key=lambda q:-q.distance(c)),a,b) for g,a,b in p['layers']]
def patch(ax,g,fc,lw=.35,ec='k',ls='-',z=1):
    for q in getattr(g,'geoms',[g]):
        v=[];c=[]
        for r in [q.exterior]+list(q.interiors):
            pts=list(r.coords); v+=pts; c+=[1]+[2]*(len(pts)-2)+[79]
        ax.add_patch(PathPatch(Path(v,c),fc=fc,ec=ec,lw=lw,ls=ls,zorder=z))
def circles(L):
    o={}
    for g,a,b in L:
        for q in getattr(g,'geoms',[g]):
            for r,h in [(q.exterior,0)]+[(i,1) for i in q.interiors]:
                p=np.array(r.coords)[:-1]; m=(p.max(0)+p.min(0))/2; d=np.hypot(*(p-m).T)
                if len(p)>40 and d.max()-d.min()<1e-3: o.setdefault((round(2*d.max(),3),h),set()).add((round(m[0],3),round(m[1],3)))
    return o
def dim(ax,a,b,off,txt,vert=False):
    kw=dict(arrowstyle='<->',lw=.5,color='#1f4e79',shrinkA=0,shrinkB=0)
    if vert: ax.annotate('',(off,a),(off,b),arrowprops=kw); ax.text(off,(a+b)/2,txt,rotation=90,ha='right',va='center',fontsize=6.5,color='#1f4e79')
    else: ax.annotate('',(a,off),(b,off),arrowprops=kw); ax.text((a+b)/2,off,txt,ha='center',va='bottom',fontsize=6.5,color='#1f4e79')
SC=[1,2,4,5,8,10,15,20,25,30,40,50]
def sheet(pdf,p,name,qty,no,sheetno,total):
    L=one(p); U=unary_union([g for g,_,_ in L]); x0,y0,x1,y1=U.bounds; z0=min(a for _,a,_ in L); z1=max(b for *_,b in L)
    W,H=x1-x0,y1-y0; vw,vh=150,128; s=max([k for k in SC if W*k<=vw-26 and H*k<=vh-22] or [1])
    if W>vw-20: s=round((vw-24)/W,1)
    fig=plt.figure(figsize=(297*mm,210*mm)); fig.add_artist(Rectangle((.02,.025),.96,.95,fill=False,lw=.8,transform=fig.transFigure))
    ax=fig.add_axes([12/297,58/210,vw/297,vh/210]); cx,cy=(x0+x1)/2,(y0+y1)/2; ax.set_xlim(cx-vw/2/s,cx+vw/2/s); ax.set_ylim(cy-vh/2/s,cy+vh/2/s); ax.axis('off')
    for i,(g,a,b) in enumerate(sorted(L,key=lambda t:t[2])): patch(ax,g,COL[min(i,5)],z=i+1)
    if name[:5]=='bough' or name=='shoot':
        for v in dxf.veins(name): ax.plot([v[0][0],v[1][0]],[v[0][1],v[1][1]],lw=.3,color='#7d5d16',zorder=9)
        hid=L[0][0].boundary.difference(L[1][0].boundary.buffer(.004))      # where the thicker stem ends, on the back
        for q in getattr(hid,'geoms',[hid]):
            if q.length>.03: ax.plot(*q.xy,lw=.7,ls=(0,(3,1.5)),color='#1f4e79',zorder=9)
    if name=='tree_bridge':
        import shapely.wkt as _w; G=_w.loads(open('signature.wkt').read()); patch(ax,G,'#1f4e79',z=9); b=G.bounds
        iw,ih=63,35; k=17; ia=fig.add_axes([224/297,57/210,iw/297,ih/210]); ia.set_xlim((b[0]+b[2])/2-iw/2/k,(b[0]+b[2])/2+iw/2/k); ia.set_ylim((b[1]+b[3])/2-ih/2/k,(b[1]+b[3])/2+ih/2/k); ia.set_xticks([]); ia.set_yticks([]); [v.set_linewidth(.4) for v in ia.spines.values()]; patch(ia,G,'#3a3d44',z=2)
        ia.text(.02,.95,f'Signature, {k}:1. Center (11.75, -6.75)',transform=ia.transAxes,fontsize=6.2,va='top'); dim(ia,b[0],b[2],b[1]-.22,f'{b[2]-b[0]:.2f}'); dim(ia,b[1],b[3],b[0]-.10,f'{b[3]-b[1]:.2f}',True)
        ax.add_patch(Rectangle((b[0]-.25,b[1]-.25),b[2]-b[0]+.5,b[3]-b[1]+.5,fill=False,lw=.4,ec='#1f4e79',zorder=10))
    dim(ax,x0,x1,y1+4/s,f'{W:.3f}'); dim(ax,y0,y1,x0-4/s,f'{H:.3f}',True)
    if x0<0<x1: ax.plot([0,0],[y0-2/s,y1+2/s],lw=.3,color='#a33',ls='-.',zorder=9)
    if y0<0<y1: ax.plot([x0-2/s,x1+2/s],[0,0],lw=.3,color='#a33',ls='-.',zorder=9)
    fig.text(12/297,197/210,f'View from the dial side, {s:g}:1. Darker = nearer the dial. Red lines: hand axis (0, 0).',fontsize=7)
    if name[:5]=='bough' or name=='shoot': fig.text(12/297,193/210,'Blue dashed line: edge of the 0.180 stem, on the back. Everything beyond it is thinned to 0.120 from the back.',fontsize=7,color='#1f4e79')
    # side stack
    bx=fig.add_axes([170/297,120/210,50/297,64/210]); bx.axis('off'); T=z1-z0; bx.set_xlim(-.25,1.3); bx.set_ylim(-.08*T,1.12*T); Wm=max(W,1e-6)
    for i,(g,a,b) in enumerate(sorted(L,key=lambda t:t[1])):
        gx0,_,gx1,_=g.bounds; l,r=(gx0-x0)/Wm*.6,(gx1-x0)/Wm*.6; bx.add_patch(Rectangle((l,a-z0),r-l,b-a,fc=COL[min(i,5)],ec='k',lw=.4))
    lev=sorted({round(v-z0,3) for _,a,b in L for v in(a,b)}); last=-9
    for v in lev:
        y=max(v,last+.055*T); last=y; bx.plot([.62,.7,.74],[v,v,y],lw=.3,color='#1f4e79'); bx.text(.76,y,f'{v:.3f}',fontsize=6.5,va='center',color='#1f4e79')
    fig.text(170/297,189/210,'Heights from the back face (not to scale)',fontsize=7)
    # circles
    y=112; rows=[]
    for (d,h),c in sorted(circles(L).items(),key=lambda t:-t[0][0])[:9]:
        c=sorted(c); rows.append(f"{'Hole' if h else 'Outside'} Ø{d:.3f}"+(f' x{len(c)}' if len(c)>1 else '')+'  at '+', '.join(f'({u:g}, {v:g})' for u,v in c[:4])+(' ...' if len(c)>4 else ''))
    fig.text(170/297,y/210,'Round features (x, y from the hand axis)',fontsize=7,weight='bold'); 
    for r in rows:
        for i,l in enumerate(textwrap.wrap(r,52,subsequent_indent='      ')): y-=3.7 if i==0 else 3.0; fig.text(170/297,y/210,l,fontsize=6.2)
    # tolerances
    y=184; fig.text(224/297,189/210,'Critical dimensions',fontsize=7,weight='bold')
    for f,v,w in TOL.get(name.replace('_right','') if name[:5]!='bough' else name,[]) or [('All','general tolerances','')]:
        for k,l in enumerate(textwrap.wrap(f,46)): fig.text(224/297,y/210,l,fontsize=6.4,weight='bold'); y-=3.1
        for l in textwrap.wrap(v+('. '+w if w else ''),52): fig.text(224/297,y/210,l,fontsize=6.2); y-=3.1
        y-=.8
    # title block
    m=next((v for k,v in ZH.items() if p['mat'].startswith(k)),'')
    X=[12,95,178,240]; fig.add_artist(Rectangle((.02,.025),.96,26/210,fill=False,lw=.6,transform=fig.transFigure))
    def t(x,y,s_,**k): fig.text(x/297,y/210,s_,**{'fontsize':7,**k})
    t(12,24.5,f"{no}  {p['title'].replace(', right','') if name=='arbor' else p['title']}",fontsize=12,weight='bold'); t(12,19,f"Quantity per watch: {qty}"); 
    t(12,14.5,'Material: '+p['mat']); t(12,10,'材料: '+m,fontproperties=zh,fontsize=7.5)
    a_=textwrap.wrap('Finish: '+p['fin'],70); b_=textwrap.wrap('Process: '+p['proc'],70); assert len(a_)+len(b_)<=6,(name,len(a_),len(b_))
    q_=3.6 if len(a_)<3 and len(b_)<3 else 2.5
    for i,l in enumerate(a_): t(105,24.8-q_*i,l,fontsize=6.6)
    y_=24.8-q_*len(a_)-.6 if q_<3 else 16.8
    for i,l in enumerate(b_): t(105,y_-q_*i,l,fontsize=6.6)
    dx=f'dxf/{no}_{name}.dxf' if name not in ('case','bezel','case_back') else 'STEP file rules; case figure in section 9'
    t(105,8.6,f'Profile: {dx}    '+({206:'Carved face: stl/206_roots_relief.stl',320:'Carved face: stl/320_trunk_relief.stl',208:'Facets: stl/208_letters_relief.stl'}.get(no) or f'Solid: step/{no}_{name}.step'))
    t(200,24.5,'Units mm. Profiles follow the DXF file, layer by layer.'); t(200,20.9,'General: profile +/-0.010, height +/-0.010, position +/-0.010,'); t(200,17.3,'case parts +/-0.03. Break edges 0.01 max. No burrs under 10x.'); t(200,12.5,'L\u2019dor V\u2019dor, Vaucher version, revision J, provisional. 2026-12-24'); t(200,8.6,f'Sheet {sheetno} of {total}')
    if p['note']:
        [t(12,52-3.4*i,l) for i,l in enumerate(textwrap.wrap('Note: '+p['note'],190))]
    pdf.savefig(fig); plt.close(fig)
def listing():
    o=[]
    for p in P:
        n=p['name']
        if n in('movement',) or (n.endswith('_left') and n[:5]!='bough'): continue
        q=2 if n.endswith('_right') and n[:5]!='bough' else p['qty']; nn=n.replace('_right','') if n[:5]!='bough' else n
        o.append((p,nn,q,p['no']))
    return o
if __name__=='__main__':
    LI=listing()
    with PdfPages('out/drawings_body.pdf') as pdf:
        for i,(p,n,q,no) in enumerate(LI,1): sheet(pdf,p,n,q,no,i,len(LI))
    print(len(LI),'sheets')
