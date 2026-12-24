"""2D screen track of the hero pollen in each shot (for labels and effects) -> track.json"""
import sys,json,importlib,bpy; sys.argv=['x','o','0:1:1','0','1']
from w import *
from bpy_extras.object_utils import world_to_camera_view as wv
out={}
import s4 as S4
for shot,ob,n in (('s1','hero',92),('s2','pollen',66),('s3','pollen',48),('s4','pollen',34),('s4head','',86),('s9','pollen',30),('s10','pollen',100),('s12','pollen',126)):
    reset(); s=setup(1080,1920,1); m=importlib.import_module('s4' if shot=='s4head' else shot); m.build(s); linear(); L=[]
    for f in range(n):
        s.frame_set(f); o=bpy.data.objects[ob or 'pollen']; c=s.camera; p=o.matrix_world.translation if ob else Vector(m.PATH.at(m.sp(f/30))); v=wv(s,c,p); r=o.scale[0]*1.25; q=wv(s,c,p+c.matrix_world.to_3x3().col[0]*r); L.append([round(v.x*1080,1),round((1-v.y)*1920,1),round(abs(q.x-v.x)*1080,1),round(v.z,2)])
    out[shot]=L; print(shot,L[0],L[-1],flush=True)
json.dump(out,open('track.json','w'))
