"""Shot 1: a ball of air floats in front of a giant face. HIC! The whole head jumps."""
from air import *
HI=ENV('H1HIC',2.5); N=int(ENV('H1N',110))
def build(s):
    env('sunrise',1.05,rot=2.4,sat=1.6,ex=.05); s.cycles.transmission_bounces=4; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(4); p=Person(shirt=dict(col=(1.,.03,.22),col2=(1.,.62,.05))); h=Air(6.); faces3(); light('AREA',(5,-11,2),420,(.45,.75,1),2.,look=(0,-6,-2)); c=cam(34,2.4)
    k=260; fp=np.stack([r.uniform(-7,7,k),r.uniform(-14,4,k),r.uniform(-9,8,k)],1); fr=np.exp(r.normal(-3.7,.4,k)).clip(.012,.045); mo=emit('mo',(1.,.86,.62),1.8)
    def hp(t): q=max(t-HI,0); return np.array([.75+.18*math.sin(t*2.3)-.5*float(ss(1.,HI,t))+3.2*(1-math.exp(-q*5)),-5.2+.9*float(ss(.6,HI,t))-3.8*(1-math.exp(-q*4)),-2.55+.20*math.sin(t*3.1)+.35*float(ss(0,1.2,t))+1.3*(1-math.exp(-q*6))])
    for f in range(-1,N+2):
        t=f/FPS; q=t-HI; L,E_,op=jump(q,1.); p.face(f,'open' if op else 'shut'); key(p.g,f,L+[.08*math.sin(t*2),0,0],eul=E_+[.03*math.sin(t*2.7),.03*math.sin(t*1.9),.07*math.sin(t*1.5)-.05]); H=hp(t); e=max(q,0)
        a=kf(t,(0,-.50),(.7,.10),(HI,-.16),(N/FPS,.12)); D_=kf(t,(0,3.6),(.45,5.6),(1.2,6.6),(HI-.04,4.9),(HI+.10,10.5),(N/FPS,9.4)); tg=lerp(H*np.array([.95,1,.85]),np.array([0,-1.,-.6]),float(ss(HI-.05,HI+.1,t))); cp=tg+np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,-.9),(1.,.2),(HI,-.1),(HI+.1,.3))]); lk=tg+np.array([0,2,kf(t,(0,.1),(1.,1.4),(HI-.1,.9),(HI+.1,.6))]); sh=shk(t,.012+.5*math.exp(-e*7)*(q>=0),12)
        key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.24),(.6,-.05),(HI,.06),(HI+.2,-.08)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,30),(HI,33),(HI+.1,30))); keyv(c.data.dof,'focus_distance',f,lerp(float(np.linalg.norm(cp-H))-.3,float(np.linalg.norm(cp-np.array([0,-1,0.]))),float(ss(HI-.3,HI,t)))); keyv(c.data.dof,'aperture_fstop',f,3.2); h.put(f,H,.80*(1+.05*math.sin(t*8)),eul=(.3*math.sin(t*2),.2*t,.6*t),cam=cp)
    def upd(f):
        t=f/FPS; e=max(t-HI,0); h.shape(t,wob=.09+.2*(t>HI)*math.exp(-e*4)); h.blow(t); s.frame_set(f); cp=np.array(c.location); v=np.array([1.,-6.,2.])*(1-math.exp(-e*4)); P=fp+np.stack([.3*np.sin(t*1.1+fp[:,1]),0*fp[:,0],.3*np.sin(t*.9+fp[:,0])],1)+v; points('mot',P,fr*(np.linalg.norm(P-cp,axis=1)>2.)+1e-5,mo)
    return upd
if __name__=='__main__': run('h1',build)
