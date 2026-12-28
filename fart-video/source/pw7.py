"""Thumbnails: the lift right after it happened. Three victims, one happy grandma. VERT=1 upright, else wide with the red hall wall on the left for the words."""
from lift import *
def build(s):
    v=os.environ.get('VERT'); s.render.use_motion_blur=False; L=Lift(); C=crew(res=float(os.environ.get('FRES','.07'))); s.cycles.max_bounces=5; c=cam(37,None); g=lambda k,d:[float(x) for x in os.environ.get(k,d).split(',')]
    if not v: c.data.sensor_fit='VERTICAL'
    c.data.shift_x=g('SX','0' if v else '-.42')[0]; c.data.shift_y=g('SY','.05' if v else '0')[0]; cy,le=g('CY','-46' if v else '-46')[0],g('LENS','37' if v else '50')[0]
    c.data.lens=le
    glow('POINT',(3,6,-20),16000,(.35,1.,.12),4.); glow('POINT',(0,-10,-24),9000,(.45,1.,.15),4.)
    AT=dict(teen=dict(head=(-.10,.30,-.50),state='open',blown=True,flush=.0,green=.45,gl=(0,-.38,0),glo=(0,-.45,.5)),boss=dict(head=(-.16,.18,-.38),state='open',blown=True,green=.30,gl=(0,.34,0),glo=(0,-.45,-.6)),curl=dict(head=(-.12,-.22,.36),state='open',blown=True,green=.40,gl=(0,-.30,0),glo=(0,-.45,.7)),gran=dict(head=(.02,.10,-.10),state='shut',smile=1.1))
    for f in (0,1,2):
        key(c,f,(g('CX','0')[0],cy,1.),np.array([g('CX','0')[0],0,g('LZ','0')[0]]),roll=g('ROLL','.03' if v else '0')[0],up=(0,0,1)); L.doors(f,1.03)
        for n,p in C.items(): l,sc=SPOT[n]; l=np.array(l,float); p.put(f,tuple(l),scale=sc,**AT[n])
    return None
if __name__=='__main__': run('pw7',build,w=720,h=1280) if os.environ.get('VERT') else run('pw7',build,w=1280,h=720)
