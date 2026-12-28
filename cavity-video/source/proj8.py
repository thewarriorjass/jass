"""2D screen track of the lime germ in every scene, and of Grandma's gold tooth -> track8.json (one entry per source frame, null where not needed)"""
import sys,json,os,importlib; A=sys.argv[1:]; sys.argv=['x','o','0:1:1','0','1']; os.environ['FRES']='.2'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import tl
import bpy
from cells import *
from bpy_extras.object_utils import world_to_camera_view as wv
P_='track8.json'; NEED={}
for n,d,a,k in tl.SHOTS: NEED.setdefault(d,[]).append((n,a,a+k))
for shot in A:
    reset(); s=setup(1080,1920,1); m=importlib.import_module(shot); m.build(s); linear(); O=bpy.data.objects; L={}
    def add(key,f,p,r): c=s.camera; v=wv(s,c,p); q=wv(s,c,p+c.matrix_world.to_3x3().col[0]*r); X=L.setdefault(key,[]); X.extend([None]*(f+1-len(X))); X[f]=[round(v.x*1080,1),round((1-v.y)*1920,1),round(abs(q.x-v.x)*1080,1),round(v.z,2)]
    for n,a,b in NEED[shot]:
        if shot=='c2' and n!='gold': continue
        for f in range(a,b):
            s.frame_set(f)
            if shot=='c2': o=O['goldt']; vs=o.data.vertices; c_=sum((v.co for v in vs),Vector())/len(vs); add('c2_gold',f,o.matrix_world@c_,.4)
            else: o=O['GE_you']; add(shot,f,o.matrix_world.translation,o.matrix_world.to_scale()[0])
    json.dump(L,open(f'tmp/tr_{shot}.json','w')); print(shot,[(k,[v[i] for i in (next(j for j,q in enumerate(v) if q),-1)]) for k,v in L.items()],flush=True)
