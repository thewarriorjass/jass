"""2D screen track of the glowing drop (YOU) -> tmp/tr_<scene>.json"""
import sys,json,os,importlib; A=sys.argv[1:]; sys.argv=['x','o','0:1:1','0','1']; os.environ['FRES']='.2'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import tl
import bpy
from cells import *
from bpy_extras.object_utils import world_to_camera_view as wv
NEED={}
for n,d,a,k in tl.SHOTS: NEED.setdefault(d,[]).append((n,a,a+k))
for shot in A:
    reset(); s=setup(1080,1920,1); m=importlib.import_module(shot); m.build(s); linear(); o=bpy.data.objects['you']; X=[]
    for n,a,b in NEED[shot]:
        for f in range(a,b):
            s.frame_set(f); c=s.camera; p=o.matrix_world.translation; r=o.matrix_world.to_scale()[0]; v=wv(s,c,p); q=wv(s,c,p+c.matrix_world.to_3x3().col[0]*r); X.extend([None]*(f+1-len(X))); X[f]=[round(v.x*1080,1),round((1-v.y)*1920,1),round(abs(q.x-v.x)*1080,1),round(v.z,2)]
    json.dump({shot:X},open(f'tmp/tr_{shot}.json','w')); print(shot,[X[i] for i in (next(j for j,q in enumerate(X) if q),-1)],flush=True)
