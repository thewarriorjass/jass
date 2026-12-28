"""2D screen track: the bubble (g1, g6), faces and the mouth of the boss (g2), the balloon's rim (g8) -> track7.json"""
import sys,json,os,importlib; A=sys.argv[1:] or ['g1','g6','g2','g8']; sys.argv=['x','o','0:1:1','0','1']; os.environ['FRES']='.2'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from cells import *
from bpy_extras.object_utils import world_to_camera_view as wv
P_='track7.json'
for shot in A:
    reset(); s=setup(1080,1920,1); m=importlib.import_module(shot); m.build(s); linear(); L={}; O=bpy.data.objects
    if shot=='g2': T={'g2_'+n:((lambda f,n=n: O['H_'+n].matrix_world@Vector((0,-.6,1.1))),(lambda n=n: O['H_'+n].matrix_world.to_scale()[0]*3.6)) for n in m.ORDER}; T['g2_mouth']=((lambda f: O['H_boss'].matrix_world@Vector((0,1.0,-2.5))),lambda: 1.); T['g2_sign']=((lambda f: O[m_sign].matrix_world.translation) if (m_sign:=next((o.name for o in O if 'sign' in o.name.lower()),None)) else (lambda f: Vector((0,0,0))),lambda: 1.)
    elif shot=='g8': T={'g8':((lambda f: Vector(tuple(float(q) for q in m.RIM(f/30)))),lambda: 1.2)}
    else: o=O['you']; T={shot:((lambda f: o.matrix_world.translation),lambda: o.matrix_world.to_scale()[0])}
    for f in range(m.N+2):
        s.frame_set(f); c=s.camera
        for k,(g,rr) in T.items(): p=g(f); v=wv(s,c,p); q=wv(s,c,p+c.matrix_world.to_3x3().col[0]*rr()); L.setdefault(k,[]).append([round(v.x*1080,1),round((1-v.y)*1920,1),round(abs(q.x-v.x)*1080,1),round(v.z,2)])
    out=json.load(open(P_)) if os.path.exists(P_) else {}; out.update(L); json.dump(out,open(P_,'w')); print(shot,[(k,v[0],v[len(v)//2]) for k,v in L.items()],flush=True)
