"""Shot 9a: some of you sneaks into the blood. Tiny green bubbles tiptoe between red blood cells."""
from gut import *
E_=lambda k,d: float(os.environ.get(k,d)); N=100; HB=(.42,.02,.03)
AX=Path([(0,-14,0),(0,-6,0),(0,0,0),(.8,6,.5),(3.2,12,1.2),(7,17,.4),(11,22,-2.),(15,28,-3.)],900); RV=3.5
def build(s):
    world((.10,.004,.008),1.); s.view_settings.exposure=.16; s.cycles.transmission_bounces=5; s.cycles.max_bounces=7; s.cycles.transparent_max_bounces=12; r=np.random.default_rng(9)
    G=Gut(AX,.5,AX.L-.5,300,180,col=((.96,.05,.07),(1.,.10,.06),(.80,.02,.10)),cs=(0,20,42),es=.12,vl=.35,name='ves',hz=(HB,10.,27.)); G.color(G.C*(1+.25*np.clip(G.n2,-.5,.5))[...,None]); G.set(RV*(1+.06*np.cos(2*G.T+G.S*.3)+.05*np.sin(3*G.T-G.S*.5))+.12*G.n1)
    rm=haze(mat_rbc(es=.14),HB,10.,27.) or D.materials['rbc']; n=120; cr=Crowd(n,D.materials['rbc'],seed=5,size=(.62,.86),res=(16,40)); u0=r.uniform(0,34,n); an=r.uniform(0,6.28,n); q=np.sqrt(r.uniform(.04,.92,n))*2.75; sp=r.uniform(.85,1.2,n)
    m=mat_gas('leak',c=(.35,1.,.06),film=430.,body=.13); me=ico('leak',m,5); k=26; B=[inst(me,'leak') for _ in range(k)]; bu=r.uniform(0,24,k); ba=r.uniform(0,6.28,k); bq=np.sqrt(r.uniform(.02,.6,k))*2.3; br=np.exp(r.normal(-1.25,.35,k)).clip(.16,.55); br[0]=.62; bu[0]=9.; bq[0]=.55; ba[0]=3.6
    c=cam(20,2.2); light('POINT',(-1.3,1.1,.3),150,(1,.80,.68),.4,parent=c); light('POINT',(1.4,-.7,-.5),90,(1,.40,.30),.4,parent=c); Gl=glow('POINT',(0,0,0),90,(.4,1.,.2),.5); glow('POINT',tuple(AX.at(26.)),700,(1.,.35,.15),1.2)
    for f in range(-1,N+2):
        t=f/FPS; cp=AX.pos(np.array(5.+1.1*t),np.array(.5*math.sin(t*1.4)),np.array(.4*math.cos(t*1.1))); lk=AX.pos(np.array(12.5+1.1*t),np.array(0.),np.array(0.)); sh=shk(t,.03,10); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,-.35),(3.3,.30)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,15),(.4,19),(3.3,22)))
        uu=(u0+7.0*sp*t)%34+2.5; P=AX.pos(uu,np.cos(an+.3*t)*q,np.sin(an+.3*t)*q); ok=np.linalg.norm(P-cp,axis=1)>1.7; P=np.where(ok[:,None]&((u0+7*sp*t)%34>.4)[:,None],P,[0,-80,0]); cr.put(f,t,P,1.)
        # the leaked bubbles hop from cell to cell
        w=(bu+(5.2+.9*np.sin(np.arange(k)*2.1))*t)%24+7.; hp_=.28*np.abs(np.sin(t*6+np.arange(k))); Q=AX.pos(w,np.cos(ba+.5*t)*bq,np.sin(ba+.5*t)*bq+hp_); 
        for i,o in enumerate(B): d=np.linalg.norm(Q[i]-cp); key(o,f,Q[i],scale=float(br[i]*(1 if d>1.4+br[i] else .001)*(1+.10*math.sin(t*12+i))))
        key(Gl,f,AX.pos(np.array(11.+1.1*t),np.array(.5),np.array(.8))); keyv(c.data.dof,'focus_distance',f,5.2)
    return lambda f: None
if __name__=='__main__': run('g7',build)
