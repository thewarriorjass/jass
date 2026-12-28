"""Thumbnail picture: the tooth cut open like a dollhouse, party inside. VERT=1 upright, else wide with room on the left for the words."""
import c5
from c5 import *
def build(s):
    v=os.environ.get('VERT'); g=lambda k,d:[float(x) for x in os.environ.get(k,d).split(',')]; u=c5.build(s); s.render.use_motion_blur=False; c=s.camera; c.animation_data_clear(); c.data.animation_data_clear(); c.data.dof.use_dof=False
    c.data.sensor_fit='AUTO' if v else 'VERTICAL'; c.data.lens=g('LENS','34')[0]; c.data.shift_x=g('SX','0' if v else '-.42')[0]; c.data.shift_y=g('SY','.10' if v else '0')[0]
    p=np.array([g('CX','-1.6' if v else '1.2')[0],g('CY','-13.5')[0],g('CZ','1.4')[0]]); l=np.array([0,0,g('LZ','.1')[0]]); c.location=tuple(p); d=Vector(tuple(l-p)); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('-Z','Y')
    if not v:
        for n in ('gum','bone'):
            for o in [o for o in D.objects if o.type=='MESH' and o.data.name.startswith(n)]: q=o.copy(); q.location.x-=30.5; link(q)
    return u
if __name__=='__main__': run('pw8',build,w=720,h=1280) if os.environ.get('VERT') else run('pw8',build,w=1280,h=720)
