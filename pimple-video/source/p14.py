"""Shot 14: what stays behind. The redness fades, the skin sinks in: a scar."""
from w2 import *
N=49; E=N/FPS
def build(s):
    world((1,1,1),.16,f'{HERE}/tex/garden2.hdr',rot=2.); s.view_settings.exposure=.05; sk=Skin(cell=.20,relief=.30,tone=(.74,.44,.33)); sk.fuzz(free=1.5,g=.02); c=cam(26,2.8); light('AREA',(-6,-1.4,2.0),900,(.72,.84,1.),.9,look=(0,0,0)); light('AREA',(5,4,2.2),380,(1,.42,.22),1.4,look=(0,0,0)); light('AREA',(1,-6,5),150,(.75,.72,1),2.,look=(0,0,0))
    he=Hero()
    for f in range(-1,N+2):
        t=f/FPS; a=kf(t,(0,-.55),(E,.15)); D_=kf(t,(0,4.6),(E,2.05)); sh=shk(t,.012,8); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,2.1),(E,1.55))]); lk=np.array([0,0,-.05]); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,.22),(E,-.08)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk))-.1); he.put(f,(1.35+.25*t,.55,.24+.02*math.sin(t*9)),.24)
    def upd(f):
        t=f/FPS; u=float(ss(.05,.95,t)); sk.set(g=.55*(1-u)+.015,head=0,pit=.36*u,pr=.44); sk.colour(red=1.0-.62*u,head=0,scar=.75*u); he.shape(t,.06)
    return upd
if __name__=='__main__': run('p14',build)
