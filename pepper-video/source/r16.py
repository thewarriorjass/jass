"""Shot 16: the same person, calm again, looks at you... HIC! The whole head jumps and a little ball of fire pops out of the mouth."""
from r8 import *
HI=float(os.environ.get('R16HIC','2.1')); H1=float(os.environ.get('R16H1','1.26')); B0=int(os.environ.get('R16B0','58')); N=int(os.environ.get('R16N','148')); WA=(B0-6)/FPS
# frames 0..B0-6: close and low, a first small hiccup. frames B0..: the front view, the big one with fire
def build(s):
    r=np.random.default_rng(12); env('sunset',1.0,rot=4.7,sat=1.5,ex=.04); s.cycles.transparent_max_bounces=24; H=head(s); g=H['g']; c=cam(36,2.6)
    light('AREA',(-7,-9,7),1500,(1,.80,.55),3,look=(0,0,1)); light('AREA',(9,2,6),1500,(.45,.60,1),3,look=(0,0,2)); light('AREA',(0,9,10),1500,(1,.55,.35),3,look=(0,2,3)); FM=glow('POINT',(.6,-4.,-3.0),0,(1,.38,.05),1.)
    j1=Fire('wall',12,rep=(2.,.8),k=1.2,dens=1.6); j2=Fire('wall',44,rep=(1.,.7),k=1.05,dens=1.4); JD=(.30,-1,-.10); J=[jet(j1,MO+[0,.3,0],JD,L=6.5,r0=.55,r1=2.0,name='j1',up=.22),jet(j2,MO+[0,.3,0],JD,L=8.,r0=.40,r1=2.7,name='j2',up=.26)]; [setattr(o,'parent',g) for o in J]
    em=emit('emb',(1.,.20,.008),1.6); m_=700; sd=nrm(r.normal(0,.75,(m_,3))+[.30,-1.1,.25])*np.exp(r.normal(1.9,.5,m_))[:,None]; sr=np.exp(r.normal(-3.9,.55,m_)).clip(.010,.06); sk_=mat_fog('smk',(.86,.88,.94),.28,.05,1.5); ns=420; sa=r.random(ns); sj=r.normal(0,1,(ns,3)); redden(H,-20.,k=0.)
    for f in range(-1,N+2):
        A=f<B0-3; t=f/FPS if A else (f-B0)/FPS; q=t-(H1 if A else HI); am=.62 if A else 1.; op=0<=q<(.20 if A else .30); vis(H['shut'],f,not op); vis(H['open'],f,op); e=max(q,0)
        an=float(ss(-.34,-.04,q))*(q<0); jm=(q>=0)*(math.exp(-e*5.5)*math.cos(e*13))*am; eul=(.02+.03*math.sin(t*3.1)+.10*an-.30*jm,.03*math.sin(t*2.2)+.10*jm,.10*math.sin(t*2.6+.5)+.14*jm); loc=(.10*math.sin(t*2.6),.25*an,-.45*an+1.35*am*(q>=0)*math.exp(-e*5)*min(1,e/.05+.35))
        if A: cp=np.array([kf(t,(0,-6.2),(H1,-3.0),(WA,-2.4)),kf(t,(0,-7.0),(H1-.05,-7.6),(H1+.10,-10.4),(WA,-9.8)),kf(t,(0,-4.2),(H1,-3.2),(WA,-3.0))]); lk=np.array([0,-.6,kf(t,(0,-1.6),(H1-.05,-1.2),(H1+.1,-.4),(WA,-.4))]); le=kf(t,(0,34),(H1,38),(WA,36)); rl=-.10+.06*t
        else: cp=np.array([kf(t,(0,3.4),(HI,.6),(HI+.7,0.)),kf(t,(0,-12.5),(HI-.06,-9.6),(HI+.10,-12.8),(HI+.7,-12.0)),kf(t,(0,-.8),(HI,.1),(HI+.7,.2))]); lk=np.array([0,0,kf(t,(0,.7),(HI-.06,.1),(HI+.1,.6),(HI+.7,.6))]); le=36; rl=.04*math.sin(t*1.7)
        sh=shk(t,.02+.55*am*math.exp(-e*7)*(q>=0),13)
        key(g,f,loc,eul=eul); key(c,f,cp+sh,lk+sh*.4,roll=rl+.08*jm,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-np.array([0,-.9,-1.6 if A else .4])))); keyv(FM.data,'energy',f,900*am*(q>=0)*math.exp(-e*7))
    def upd(f):
        A=f<B0-3; t=f/FPS if A else (f-B0)/FPS; h_=H1 if A else HI; q=max(t-h_,0); on=0<t-h_+1e-6<.34 and not A; [x.at(f) for x in (j1,j2)]; gr=min(1.,q/.10+.2)*float(ss(.34,.14,q))
        for o in J: o.hide_render=not on; o.scale=(max(gr,.02),)*3; o.location=MO*(1-max(gr,.02))
        s.frame_set(f); cp=np.array(c.location); T_=.30*(1-math.exp(-q*8))+.08*q; P=MO+np.array([0,-.5,.8])+sd*T_-np.array([0,0,3.])*q*q; points('spa',P,sr*(t>=h_)*(np.arange(m_)<(170 if A else m_))*(np.linalg.norm(P-cp,axis=1)>2.5)*max(0.,1-1.2*q)+1e-5,em,vel=sd*(2.4*math.exp(-q*8))/FPS)
        points('fogC',sj*0-90,0*sa+1e-5,sk_)
    return upd
if __name__=='__main__': run('r16',build)
