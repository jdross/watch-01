"""Relief of the ring lettering (208): outlines from ring_letters.pkl (mm, dial side, 12 up). Each stroke rises from an upright edge to a ridge down its middle.
relief() gives a closed triangle mesh: Voronoi cells of the edge samples, so every facet keeps the same slope and the ridge is the true middle line."""
import pickle,os,struct,numpy as np,shapely
from scipy.spatial import Delaunay
HERE=os.path.dirname(os.path.abspath(__file__)); Z0,EDGE,SLOPE=3.58,.012,.5
def letters(): return pickle.load(open(HERE+'/ring_letters.pkl','rb'))
polys=lambda g:list(getattr(g,'geoms',[g]))
def loop(r,s):
    """samples along a closed edge; those between corners lie a hair outside, so that no three are in line"""
    c=np.array(r.coords); o=[]
    for a,b in zip(c[:-1],c[1:]):
        d=b-a; n=max(1,int(np.ceil(np.hypot(*d)/s))); m=np.array([d[1],-d[0]])/max(np.hypot(*d),1e-12); o+=[a+d*i/n+m*4e-5*(i/n)*(1-i/n) for i in range(n)]
    return np.array(o)
def cells(p,s):
    """boundary loops, triangles (sample, sample or centre, centre) covering the letter, ridge segments"""
    L=[loop(r,s) for r in [p.exterior]+list(p.interiors)]
    for _ in range(12):          # split every edge piece that the triangulation does not keep
        X=np.vstack(L); n0=np.cumsum([0]+[len(l) for l in L]); T=Delaunay(X).simplices; K={(min(i,j),max(i,j)) for t in T for i,j in((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))}; more=0; N=[]
        for k,l in enumerate(L):
            o=[]
            for m in range(len(l)):
                i,j=n0[k]+m,n0[k]+(m+1)%len(l); o.append(l[m])
                if (min(i,j),max(i,j)) not in K: o.append((X[i]+X[j])/2); more+=1
            N.append(np.array(o))
        if not more: break
        L=N
    a,b,c=X[T[:,0]],X[T[:,1]],X[T[:,2]]; T=T[shapely.contains_xy(p,(a+b+c)/3)]; a,b,c=X[T[:,0]],X[T[:,1]],X[T[:,2]]
    d=2*(a[:,0]*(b[:,1]-c[:,1])+b[:,0]*(c[:,1]-a[:,1])+c[:,0]*(a[:,1]-b[:,1])); q=lambda v:(v**2).sum(1)
    C=np.c_[(q(a)*(b[:,1]-c[:,1])+q(b)*(c[:,1]-a[:,1])+q(c)*(a[:,1]-b[:,1]))/d,(q(a)*(c[:,0]-b[:,0])+q(b)*(a[:,0]-c[:,0])+q(c)*(b[:,0]-a[:,0]))/d]; R=np.hypot(*(C-a).T)
    E={}
    for t,(i,j,k) in enumerate(T):
        for u,v in((i,j),(j,k),(k,i)): E.setdefault((min(u,v),max(u,v)),[]).append(t)
    n=len(X); F=[]; ridge=[]
    for (u,v),t in E.items():
        if len(t)==1: F.append((u,v,n+t[0]))
        else: F+=[(u,n+t[0],n+t[1]),(v,n+t[0],n+t[1])]; ridge.append((n+t[0],n+t[1]))
    edges={(min(i,j),max(i,j)) for k in range(len(L)) for i,j in ((n0[k]+m,n0[k]+(m+1)%len(L[k])) for m in range(len(L[k])))}; miss=edges-{e for e,t in E.items() if len(t)==1}
    return L,n0,np.vstack([X,C]),np.r_[np.zeros(n),R],np.array(F),ridge,len(miss)
def relief(g,z0=Z0,s=.02,down=0.):
    tri=[]; bad=0
    for p in polys(g):
        L,n0,X,h,F,_,m=cells(shapely.geometry.polygon.orient(p),s); bad+=m; P=np.c_[X,z0+EDGE+SLOPE*h]; A=P[F]; f=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])[:,2]<0; A[f]=A[f][:,::-1]
        ar=abs(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])).sum(1); tri.append(A[ar>1e-10])
        zb=z0-down; n=n0[-1]; Q=X[F]; G=np.concatenate([Q,np.full(Q.shape[:2]+(1,),zb)],2); g_=np.cross(G[:,1]-G[:,0],G[:,2]-G[:,0])[:,2]>0; G[g_]=G[g_][:,::-1]; tri.append(G[ar>1e-10])
        for l in L:
            a=l; b=np.roll(l,-1,0); o=np.ones(len(a)); lo,hi=o*zb,o*(z0+EDGE)
            tri.append(np.stack([np.c_[a,lo],np.c_[b,lo],np.c_[b,hi]],1)); tri.append(np.stack([np.c_[a,lo],np.c_[b,hi],np.c_[a,hi]],1))
    return np.vstack(tri),bad
def stl(T,fn):
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; r=np.zeros(len(T),dtype=[('n','<3f4'),('v','<9f4'),('a','<u2')]); r['n']=n; r['v']=T.reshape(-1,9)
    open(fn,'wb').write(b'L dor v dor relief, mm'.ljust(80)+struct.pack('<I',len(T))+r.tobytes())
if __name__=='__main__':
    g=letters(); T,b=relief(g); v=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(n,axis=1); top=(T[:,:,2].max(1)>Z0+EDGE+1e-9); sl=np.hypot(n[:,0],n[:,1])[top]/n[:,2][top]; w=l[top]
    print('triangles',len(T),'edges not kept',b,'volume mm3',round(v,4),'highest above ring',round(T[:,:,2].max()-Z0,4),'slope 5/50/95%',np.round(np.interp([.05,.5,.95],np.cumsum(w[np.argsort(sl)])/w.sum(),np.sort(sl)),3))
    from collections import Counter
    k=Counter(); 
    for t in np.round(T,6): 
        for i in range(3): k[tuple(sorted((tuple(t[i]),tuple(t[(i+1)%3]))))]+=1
    print('open edges',sum(1 for q in k.values() if q%2))
