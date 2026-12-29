"""Shot 1: a ball of air floats in front of a giant face. HIC! The whole head jumps."""
from air import *
HI=ENV('H1HIC',2.9); HC=ENV('H1H0',.52); OP=os.environ.get('OP','C'); SH=.36; N=int(ENV('H1N',110))
def build(s):
    env('sunrise',1.05,rot=2.4,sat=1.6,ex=.05); s.cycles.transmission_bounces=4; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(4); p=Person(shirt=dict(col=(1.,.03,.22),col2=(1.,.62,.05))); h=Air(6.); faces3(); light('AREA',(5,-11,2),420,(.45,.75,1),2.,look=(0,-6,-2)); c=cam(34,2.4)
    k=260; fp=np.stack([r.uniform(-7,7,k),r.uniform(-14,4,k),r.uniform(-9,8,k)],1); fr=np.exp(r.normal(-3.7,.4,k)).clip(.012,.045); mo=emit('mo',(1.,.86,.62),1.8)
    def hp0(t): HI=globals()['HI']-(SH if OP!='A' else 0); q=max(t-HI,0); return np.array([.75+.18*math.sin(t*2.3)-.5*float(ss(1.,HI,t))+3.2*(1-math.exp(-q*5)),-5.2+.9*float(ss(.6,HI,t))-3.8*(1-math.exp(-q*4)),-2.55+.20*math.sin(t*3.1)+.35*float(ss(0,1.2,t))+1.3*(1-math.exp(-q*6))])
    def hp(t):
        if OP=='A': return hp0(t)
        q=t-HC; H0=np.array([.25+.10*math.sin(t*5),-3.9,-3.0+.08*math.sin(t*6)]) if OP=='C' else hp0(0.); out=np.array([2.5,-11.8,-4.1]) if OP=='C' else np.array([3.2,-7.5,-.8])
        return lerp(lerp(H0,out,1-math.exp(-max(q,0)*11)),hp0(max(t-SH,0)),float(ss(HC+.16,HC+.62,t)))
    for f in range(-1,N+2):
        t=f/FPS; q=t-HI; L,E_,op=jump(q,1.); L1,E1,op1=jump(t-HC,.62) if OP!='A' else (0*L,0*E_,False); L=L+L1; E_=E_+E1; op=op or op1; p.face(f,'open' if op else 'shut'); key(p.g,f,L+[.08*math.sin(t*2),0,0],eul=E_+[.03*math.sin(t*2.7),.03*math.sin(t*1.9),.07*math.sin(t*1.5)-.05]); H=hp(t); e=max(q,0); t0=t; t=max(t-SH,0) if OP!='A' else t; HI_=HI-(SH if OP!='A' else 0)
        a=kf(t,(0,-.50),(.75,.42),(1.45,-.38),(HI_,-.20),(N/FPS,.12)); D_=kf(t,(0,3.6),(.45,5.6),(1.1,7.4),(HI_-.04,4.7),(HI_+.10,10.5),(N/FPS,9.4)); tg=lerp(H*np.array([.95,1,.85]),np.array([0,-1.,-.6]),float(ss(HI_-.05,HI_+.1,t))); cp=tg+np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,-.9),(1.,.2),(HI_,-.1),(HI_+.1,.3))]); lk=tg+np.array([0,2,kf(t,(0,.1),(1.,1.4),(HI_-.1,.9),(HI_+.1,.6))]); sh=shk(t,.012+.5*math.exp(-e*7)*(q>=0),12)
        if OP!='A':
            q1=t0-HC; v=float(ss(HC+.14,HC+.66,t0)); pu=1-math.exp(-max(q1,0)*13)
            if OP=='C': c0=lerp(np.array([.9-.5*t0,-8.6+1.0*t0,-3.9]),np.array([1.6,-15.2,-3.2]),pu); l0=lerp(np.array([.1,-1.,-2.7]),np.array([0,-1.,-1.5]),pu)
            else: c0=lerp(np.array([1.2-.8*t0,-15.6+1.5*t0,-2.4]),np.array([.8,-17.,-2.6]),pu); l0=np.array([0,-1.,-1.1])
            cp=lerp(c0,cp,v); lk=lerp(l0,lk,v); sh=sh+shk(t0,.42*math.exp(-max(q1,0)*8)*(q1>=0),12)
        key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.24),(.6,-.05),(HI_,.06),(HI_+.2,-.08)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,30),(HI_,33),(HI_+.1,30))); keyv(c.data.dof,'focus_distance',f,lerp(float(np.linalg.norm(cp-H))-.3,float(np.linalg.norm(cp-np.array([0,-1,0.]))),float(ss(HI_-.3,HI_,t)))); keyv(c.data.dof,'aperture_fstop',f,3.2 if t0>HC+.5 or OP=='A' else 5.6); h.put(f,H,(.80 if OP!='C' else lerp(.55,.80,float(ss(HC,HC+.3,t0))))*(1+.05*math.sin(t*8)),eul=(.3*math.sin(t*2),.2*t,.6*t),cam=cp)
    def upd(f):
        t=f/FPS; e=max(t-HI,0); h.shape(t,wob=.09+.2*(t>HI)*math.exp(-e*4)+(.22*(t>HC)*math.exp(-max(t-HC,0)*5) if OP!='A' else 0)); h.blow(t); s.frame_set(f); cp=np.array(c.location); v=np.array([1.,-6.,2.])*(1-math.exp(-e*4)); P=fp+np.stack([.3*np.sin(t*1.1+fp[:,1]),0*fp[:,0],.3*np.sin(t*.9+fp[:,0])],1)+v; points('mot',P,fr*(np.linalg.norm(P-cp,axis=1)>2.)+1e-5,mo)
    return upd
if __name__=='__main__': run('h1',build)
