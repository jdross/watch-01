"""Remove the leaves that would touch something in their own layer at any hour; report what went."""
from geo import *
import pickle
US=np.linspace(0,LIFT,51); GAP=.16
post=Point(0,0).buffer(RPOST+.06)
out={}; tot=kept=0
def bough(i,a,sd):
    tot_=[0,0]
    S={m:strip(a,m,sd*7+m) for m in (1,-1)}
    pin={m:Point(m*XP,YP).buffer(a['b']+M+.05) for m in (1,-1)}
    pieces={m:[('t',t.union(unary_union(l)),t,l) for t,l in S[m]['items']]+[('l',l,l,[]) for l in S[m]['leaves']] for m in (1,-1)}
    def hits(g,m,others,body=0):
        pn=Point(m*XP,YP).buffer(a['b']+M+(.005 if body else .05))
        for u in US:
            c=move(g,a,m,u,'car')
            if c.intersects(pn) or translate(c,0,-u).intersects(post): return True
            w=translate(c,0,-u)
            if w.hausdorff_distance(Point(0,0))>16.15 and u==0: return True
            for o in others:
                if c.distance(move(o,a,-m,u,'car'))<GAP: return True
        return False
    final={}
    # bodies first
    assert not hits(S[1]['body'],1,[S[-1]['body']],1) , ('body',a['k'])
    done={1:[],-1:[]}; gild={1:[],-1:[]}
    for order in range(max(len(pieces[1]),len(pieces[-1]))):
        for m in (1,-1):
            if order>=len(pieces[m]): continue
            kind,g,t,ls=pieces[m][order]; oth=[S[-m]['body']]+done[-m]
            if kind=='l':
                tot_[0]+=1
                if not hits(g,m,oth): done[m].append(g); gild[m].append(g); tot_[1]+=1
            else:
                tot_[0]+=len(ls)
                if hits(t,m,oth): continue
                good=[l for l in ls if not hits(l,m,oth)]; tot_[1]+=len(good); gild[m]+=good; done[m].append(t.union(unary_union(good)) if good else t)
    for m in (1,-1):
        g=unary_union([S[m]['body']]+done[m]); 
        if g.geom_type!='Polygon': g=max(g.geoms,key=lambda q:q.area)
        g=g.buffer(.035,quad_segs=3).buffer(-.075,quad_segs=3).buffer(.04,quad_segs=3).simplify(.003); g=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
        S[m]['full']=g; S[m]['foliage']=done[m]; S[m]['leafs']=gild[m]; S[m]['gild']=unary_union(gild[m]).intersection(g)
    return S,tot_,unary_union([S[1]['gild'],S[-1]['gild']]).area
from multiprocessing import Pool
def job(x):
    try: return x,bough(*[x[0],A[x[0]],x[1]])
    except AssertionError as e: return x,None
if __name__=='__main__':
    with Pool(4) as p: R=p.map(job,[(i,sd) for i in range(len(A)) for sd in ({0:[10],1:[12],2:range(40),3:[15],4:[17]}[i])],chunksize=1)
    for i,a in enumerate(A):
        q=[(r[2],x[1],r) for x,r in R if x[0]==i and r]; assert q,('body',a['k']); ar,sd,r=max(q,key=lambda v:v[0]); out[a['k']]=r[0]; tot+=r[1][0]; kept+=r[1][1]; print(a['k'],'seed',sd,'gold area',round(ar,2),r[1],flush=True)
s=shoot(); good=[]
g=unary_union([s['body']]+[t.union(unary_union(l)) for t,l in s['items']]+s['leaves']); assert g.geom_type=='Polygon'
z=ZA*M/2
bad=[u for u in US if translate(g,0,-2*u).intersects(Point(0,0).buffer(RPOST+.05))]
print('shoot hits post at',bad,'r',max(math.hypot(*p) for p in g.exterior.coords)); g=g.buffer(.035,quad_segs=3).buffer(-.075,quad_segs=3).buffer(.04,quad_segs=3).simplify(.003); s['full']=g; s['gild']=unary_union([l for t,q in s['items'] for l in q]+s['leaves']).intersection(g); out[0]=s
pickle.dump(out,open('tree.pkl','wb')); print('kept',kept,'of',tot)
