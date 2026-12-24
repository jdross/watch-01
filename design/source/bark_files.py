"""write the carved trunk (320) and roots (206) as closed solids: STL and npz, heights from the dial seat"""
import sys,numpy as np; from car import *; import pickle
out=sys.argv[1] if len(sys.argv)>1 else '.'; P_={p['name']:p for p in pickle.load(open('parts.pkl','rb'))} if False else None
def stl(fn,V,F):
    a=V[F].astype('<f4'); n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; d=np.zeros(len(F),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); d['n']=n; d['v']=a
    open(fn,'wb').write(b'\0'*80+np.uint32(len(F)).tobytes()+d.tobytes())
for n,S,m,z0,zb in(('320_trunk_relief',TRS,BARK,2.88,2.88),('206_roots_relief',RTS,ROOTS,3.21,3.21)):
    V,F=bark.solid(S,m,z0-.002,zb); np.savez_compressed(f'{out}/{n}.npz',V=V.astype(np.float32),F=F.astype(np.int32)); stl(f'{out}/{n}.stl',V,F); e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); print(n,len(F),'open edges',(c!=2).sum(),V.min(0).round(3),V.max(0).round(3))
