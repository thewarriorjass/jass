"""2D screen track of the ice crystal (and of a few 3D points) in each shot -> track6.json. args: shots"""
import sys,json,os,importlib; A=sys.argv[1:] or ['q1','q2','q3','q10','q7']; sys.argv=['x','o','0:1:1','0','1']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from cells import *
from bpy_extras.object_utils import world_to_camera_view as wv
P_='track6.json'
for shot in A:
    reset(); s=setup(1080,1920,1); m=importlib.import_module(shot); m.build(s); linear(); L={}; T={}
    if shot=='q7': T={'q7':lambda f:Vector(m.BC+m.SPOT1*m.SC*1.02),'q7b':lambda f:Vector(m.BC+m.SPOT2*m.SC*1.02)}
    else: o=bpy.data.objects['you']; T={shot:lambda f:o.matrix_world.translation}
    for f in range(m.N+2):
        s.frame_set(f); c=s.camera
        for k,g in T.items(): p=g(f); v=wv(s,c,p); r=(o.matrix_world.to_scale()[0] if shot!='q7' else 1.); q=wv(s,c,p+c.matrix_world.to_3x3().col[0]*r); L.setdefault(k,[]).append([round(v.x*1080,1),round((1-v.y)*1920,1),round(abs(q.x-v.x)*1080,1),round(v.z,2)])
    out=json.load(open(P_)) if os.path.exists(P_) else {}; out.update(L); json.dump(out,open(P_,'w')); print(shot,[ (k,v[0],v[len(v)//2]) for k,v in L.items()],flush=True)
