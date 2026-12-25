"""Thumbnails: she stands turned sideways, full of blood, needle in the vessel. VERT=1 keeps 9:16, else 16:9 with room for words on the left."""
import os
os.environ.setdefault('YAWT','48')
from w2 import *
import p1
N=84
def build(s):
    upd=p1.build(s); c=s.camera
    if os.environ.get('VERT'): c.data.shift_x=float(os.environ.get('SX','-.17')); c.data.shift_y=float(os.environ.get('SY','0')); c.data.lens=float(os.environ.get('LENS','18'))
    else: c.data.sensor_fit='VERTICAL'; c.data.shift_x=-float(os.environ.get('SX','.42')); c.data.shift_y=float(os.environ.get('SY','-.08')); c.data.lens=float(os.environ.get('LENS','25'))
    for f in (54,55,56): c.data.dof.aperture_fstop=float(os.environ.get('FS','6')); c.data.dof.keyframe_insert('aperture_fstop',frame=f)
    return upd
if __name__=='__main__': run('pw',build,w=720,h=1280) if os.environ.get('VERT') else run('pw',build,w=1280,h=720)
