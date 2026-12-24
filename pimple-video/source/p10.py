"""Shot 10: the squeeze. Everything bulges and trembles, then holds its breath."""
from w2 import *
N=60; E=1.42
def sq(t): return float(ss(.0,E,t))*(1+.012*math.sin(t*57))
def build(s):
    outside(rot=1.2,w=.48,ex=.02,warm=1.0,cool=1.3); sk=Skin(); sk.fuzz(free=2.2); c=cam(30,2.6); H=Head(); m=mat_finger(); F=[Finger(sd,m) for sd in (1,-1)]
    for f in range(-1,N+2):
        t=f/FPS; q=sq(t); hold=t>E+.12; sh=shk(t,(.015+.09*q**1.5)*(1 if not hold else .06),13); D_=kf(t,(0,6.2),(E,4.55),(E+.15,4.45),(3,4.0)); a=kf(t,(0,-.42),(E,.10),(3,.16)); lk=np.array([0,0,1.28+.35*q]); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,2.7),(E,2.35))]); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,.14),(E,-.05)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk))-.55); tr=.016*math.sin(t*70)*q*(1 if not hold else .15); H.put(f,t,ztop(1.)+.46*q,1.,tr,sx=1-.10*q,sy=1+.10*q,up=1+.30*q,hs=.27+.03*q)
        for sd,o in zip((1,-1),F): key(o.o,f,(sd*(lerp(2.3,1.02,q)+tr*sd),-.05,lerp(1.7,1.02,q)),eul=(-.12,sd*lerp(.10,.02,q),0),scale=1.15)
    def upd(f):
        t=f/FPS; q=sq(t); sk.set(g=1.0,head=.25,hr=.72,sq=q); sk.colour(red=1.05,head=.9,hr=.66,pale=.75*q); H.he.shape(t,.10+.08*q,axis=(1,0,0),st=1-.22*q+.10*q*math.sin(t*41)*(t<E+.1))
    return upd
if __name__=='__main__': run('p10',build)
