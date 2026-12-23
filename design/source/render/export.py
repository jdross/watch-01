import bpy,json,numpy as np,os
import os;os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('web',exist_ok=True);bpy.ops.wm.open_mainfile(filepath='watch.blend'); out=[]; blob=bytearray()
# merge everything that moves together and shares a material
G={}
for o in bpy.data.objects:
    if 'part' not in o.keys(): continue
    me=o.data; me.calc_loop_triangles(); nt=len(me.loop_triangles); 
    if not nt: continue
    vi=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('vertices',vi); li=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',li)
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    cn=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)
    G.setdefault((o['part'],o['grp'],me.materials[0].name),[]).append((co[vi],cn[li]))
for (p,g,m),L in G.items():
    P=np.concatenate([a for a,_ in L]); N=np.concatenate([b for _,b in L]); X=np.c_[P,N].astype(np.float32); u,ix=np.unique(np.round(X,4),axis=0,return_inverse=True); ix=ix.astype(np.uint32).ravel()
    out.append(dict(part=p,grp=g,mat=m,v=len(u),i=len(ix),off=len(blob))); blob+=u[:,:3].astype(np.float32).tobytes()+u[:,3:].astype(np.float32).tobytes()+ix.tobytes()
open('web/watch.bin','wb').write(blob); json.dump(out,open('web/watch.json','w')); print(len(out),'meshes',sum(o['i'] for o in out)//3,'tris',len(blob)/1e6,'MB')
