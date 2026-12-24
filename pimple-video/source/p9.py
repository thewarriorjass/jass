"""Shot 9: seen from the pimple. Two giant fingertips come down out of the sky."""
from w2 import *
N=57; E=N/FPS
def build(s):
    outside(rot=.35,w=.78,ex=.02,warm=.9); sk=Skin(); sk.colour(head=.9); sk.fuzz(); c=cam(15,None); H=Head(); m=mat_finger(); F=[Finger(sd,m) for sd in (1,-1)]; sun=light('AREA',(-2,-9,8),900,(1,.85,.66),2.,look=(0,0,4)); r=np.random.default_rng(2); k=160; points('dst',np.stack([r.uniform(-4,4,k),r.uniform(-3,4,k),r.uniform(.8,7,k)],1),r.uniform(.006,.02,k),emit('dst',(1,.9,.6),2.))
    for f in range(-1,N+2):
        t=f/FPS; u=float(ss(.05,E-.10,t)); th=max(0,t-(E-.14)); sh=shk(t,.03+.08*u,10); cp=np.array([kf(t,(0,-.55),(E,.25)),kf(t,(0,-3.5),(E,-3.05)),kf(t,(0,.95),(E,1.15))]); lk=np.array([0,.4,kf(t,(0,3.3),(.7,3.5),(E,2.05))]); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,-.20),(E,.10)),up=(0,0,1)); g=1.0; H.put(f,t,ztop(g)-.05*u,g,.018*math.sin(t*64)*u)
        for sd,o in zip((1,-1),F): q=u**1.25; x=lerp(2.05,1.42,q)+.12*math.sin(t*3+sd); z=lerp(7.4,1.75,q)+(.25*math.sin(t*2.6+sd))*(1-u); y=lerp(1.6,.10,q); key(o.o,f,(sd*x,y,z),eul=(lerp(-.55,-.10,q),sd*lerp(.55,.12,q),sd*lerp(-.35,0,q)),scale=1.75)
    def upd(f): t=f/FPS; sk.set(g=1.0,head=.25,hr=.72); H.he.shape(t,.16,axis=(math.sin(t*4),0,1),st=1+.16*math.sin(t*22))
    return upd
if __name__=='__main__': run('p9',build)
