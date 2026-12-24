"""Shot 1: straight out of episode 3. The pimple trembles, the oil drop glows inside its head, the camera dives in."""
from w2 import *
N=89; E=N/FPS
def grow(t): return .98+.05*abs(math.sin(t*2*math.pi*1.4))**6+.05*float(ss(1.2,2.8,t))
def build(s):
    outside(); sk=Skin(); sk.colour(head=.9); sk.fuzz(); c=cam(24,2.4)
    H=Head(); he=H.he
    for f in range(-1,N+2):
        t=f/FPS; g=grow(t); a=kf(t,(0,1.25),(.55,.42),(1.65,-.60),(E,-.75)); D_=kf(t,(0,6.4),(.30,4.0),(.60,3.3),(1.65,2.75),(2.35,2.6),(E,.35)); h=kf(t,(0,1.05),(.55,1.75),(1.15,2.75),(1.75,2.05),(2.45,2.9),(E,1.95)); u=float(ss(2.3,E,t)); sh=shk(t,.018+.05*float(ss(.8,2.4,t)),12); zt=ztop(g); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,h]); lk=np.array([0,0,zt+.22*(1-u)]); key(c,f,cp+sh,lk+sh*.6,roll=kf(t,(0,-.38),(.5,.10),(1.2,.14),(2.3,-.06),(E,.5)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,max(.35,float(np.linalg.norm(cp-lk))-.3))
        tr=.012*math.sin(t*70)*float(ss(.6,2.4,t)); H.put(f,t,zt,g,tr)
    def upd(f):
        t=f/FPS; g=grow(t); sk.set(g=g,head=.25,hr=.72); he.shape(t,.12,axis=(math.sin(t*4),0,1),st=1+.16*math.sin(t*15))
    return upd
if __name__=='__main__': run('p1',build)
