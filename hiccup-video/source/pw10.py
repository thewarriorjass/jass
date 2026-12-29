"""Thumbnail picture: the big hiccup above the jumping city. VERT=1 keeps 9:16 with room for words on top, else 16:9 with room for words on the left."""
import os
from air import *
import h8
F=int(os.environ.get('F','112'))
def build(s):
    upd=h8.build(s); c=s.camera; v=os.environ.get('VERT'); s.render.use_motion_blur=False
    cx,cy,cz,lx,lz=[float(x) for x in os.environ.get('CAM','-2.4,-24,-6.,0,.6' if v else '-2.0,-22,-5.0,0,-1.6').split(',')]
    if not v: c.data.sensor_fit='VERTICAL'
    c.data.shift_x=float(os.environ.get('SX','0' if v else '-.42')); c.data.shift_y=float(os.environ.get('SY','.10' if v else '0'))
    for f in (F-1,F,F+1): key(c,f,(cx,cy,cz),np.array([lx,0,lz]),roll=float(os.environ.get('ROLL','.05')),up=(0,0,1)); keyv(c.data,'lens',f,float(os.environ.get('LENS','32' if v else '35'))); keyv(c.data.dof,'focus_distance',f,abs(cy)-1.3); keyv(c.data.dof,'aperture_fstop',f,8.)
    return upd
if __name__=='__main__': run('pw10',build,w=720,h=1280) if os.environ.get('VERT') else run('pw10',build,w=1280,h=720)
