"""2D screen track of the hero drop in each shot (labels, effects) -> track5.json. args: shots (default all with a hero)"""
import sys,json,os,importlib; A=sys.argv[1:] or ['p1','p6','p7','p8','p9','p14']; sys.argv=['x','o','0:1:1','0','1']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from cells import *
from bpy_extras.object_utils import world_to_camera_view as wv
out=json.load(open('track5.json')) if os.path.exists('track5.json') else {}
for shot in A:
    reset(); s=setup(1080,1920,1); m=importlib.import_module(shot); m.build(s); linear(); L=[]; o=[o for o in bpy.data.objects if o.data is not None and o.data.name.startswith('you') and o.type=='MESH'][0]
    for f in range(m.N+2):
        s.frame_set(f); c=s.camera; M=o.matrix_world; p=M.translation; v=wv(s,c,p); r=M.to_scale()[0]*1.0; q=wv(s,c,p+c.matrix_world.to_3x3().col[0]*r); L.append([round(v.x*1080,1),round((1-v.y)*1920,1),round(abs(q.x-v.x)*1080,1),round(v.z,2)])
    out[shot]=L; print(shot,L[0],L[len(L)//2],L[-1],flush=True); json.dump(out,open('track5.json','w'))
