"""Shot 1: you. A green bubble of gas, deep in somebody's gut. It wobbles proudly, lets out one tiny toot, shrinks in shame."""
from gut import *
E_=lambda k,d: float(os.environ.get(k,d)); N=150; TINY=E_('TINY','1.55'); LND=.22
AX=Path([(0,-16,0),(0,-7,0),(0,0,0),(.4,6,.3),(1.6,12,1.4),(4.,17,3.4),(7.4,21,5.6),(11,25,6.)],900); RV=3.7; S0=float(np.interp(0,AX.P[:,1],AX.S))
def build(s):
    world((.10,.015,.03),1.); s.view_settings.exposure=.06; s.cycles.transmission_bounces=6; s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=14
    G=Gut(AX,.5,AX.L-.5,380,220,col=((1.,.09,.36),(1.,.12,.38),(1.,.20,.30),(.72,.05,.80)),cs=(0,S0,S0+12,S0+26)); G.color(G.C); B=Bubble(light_=70.,body=.20); M=Minis(34,size=(-1.25,.55,.08,.7)); c=cam(20,1.9)
    light('POINT',(-1.6,1.3,.3),120,(1,.82,.64),.4,parent=c); light('POINT',(1.7,-.9,-.5),62,(1,.42,.55),.4,parent=c); glow('POINT',tuple(AX.at(S0+13.)),620,(1.,.42,.30),1.2); glow('POINT',tuple(AX.at(S0+24.)),700,(.85,.22,1.),1.2); glow('POINT',(0,1.5,2.7),120,(1.,.45,.70),.8); Gb=glow('POINT',(0,3.2,0),190,(.4,1.,.2),1.)
    r=np.random.default_rng(4); k=70; ta=r.normal(0,1,(k,3)); tv=nrm(ta*[.5,.5,.5]+[0,1.3,-.1])*np.exp(r.normal(1.5,.4,k))[:,None]; tr=np.exp(r.normal(-2.9,.45,k)).clip(.02,.16); tm=mat_gas('tinym',c=(.70,1.,.10),film=500,body=.2)
    ps=r.uniform(-9,20,M.n)
    def big(t):
        q=max(t-TINY,0); y=kf(t,(0,3.4),(LND,.1),(LND+.25,.35),(TINY,.0),(5,.4)); R=1.9*(1+.10*math.exp(-max(t-LND,0)*6)*math.cos(max(t-LND,0)*24)*(t>LND)); R*=1+.045*math.sin(t*5.); R*=1+.10*math.exp(-q*12)*(q>0)-.30*float(ss(.02,.45,q)); return y,R,-.05-.55*float(ss(.1,.7,q))
    for f in range(-1,N+2):
        t=f/FPS; y,R,z=big(t); q=max(t-TINY,0); p=np.array([.10*math.sin(t*2.7),y,z+.10*math.sin(t*3.3)]); a=kf(t,(0,-.8),(.35,-.30),(TINY,.14),(5,.45)); d_=kf(t,(0,3.6),(.30,6.6),(TINY,5.4),(TINY+.35,5.0),(5,4.3)); cp=np.array([math.sin(a)*d_*.42,-d_,.35+.5*math.cos(t*.9)-.5*float(ss(0,.6,q))]); sh=shk(t,.012+.30*math.exp(-max(t-LND,0)*8)*(t>LND)+.10*math.exp(-q*12)*(q>0),12); key(c,f,cp+sh,p*[.6,1,.7]+sh*.4,roll=kf(t,(0,.55),(.35,-.10),(TINY,.10),(5,.22)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,max(float(np.linalg.norm(cp-p))-R*.85,.8)); keyv(c.data,'lens',f,kf(t,(0,12),(.32,19),(TINY,21),(5,24))); B.put(f,p,R,cam=cp)
        xx=(ps-t*1.5*(1+.4*np.sin(np.arange(M.n))))%29-9; pq=M.q*2.6; P=np.stack([np.cos(M.a+t*.5)*pq,xx,np.sin(M.a+t*.5)*pq],1); P=np.where(xx[:,None]>4,AX.pos(np.clip(S0+xx,1,AX.L-1),np.cos(M.a+t*.5)*pq,np.sin(M.a+t*.5)*pq),P); ok=(np.linalg.norm(P-p,axis=1)>R+M.r*1.05)&(np.linalg.norm(P-cp,axis=1)>1.5+M.r); M.put(f,P,M.r*np.where(ok,1,.001)*(1+.06*np.sin(t*11+M.w*5)))
    def upd(f):
        t=f/FPS; y,R,z=big(t); q=max(t-TINY,0); Rr=RV*folds(G.S,G.T,t*1.,2.,.36)+.17*G.n1+.035*G.n2; dy=np.abs(G.S-S0-y); Rr=Rr+np.clip(R*1.03-Rr,0,9)*np.exp(-(dy/(R*.95+.3))**4)*.6; G.set(Rr); B.wob(t,1.+2.2*math.exp(-max(t-LND,0)*4)*(t>LND)+3.0*math.exp(-q*7)*(q>0),flat=.20*math.exp(-q*8)*math.sin(q*40)*(q>0) or 1e-6,ax=np.array([0,1.,0]),spike=1.4*math.exp(-q*9)*(q>0))
        P=np.array([0,y+R*.9,z])+tv*(1-math.exp(-q*3.))*.73 if q>0 else np.zeros((k,3))+[0,-90,0]; points('tiny',P,tr*(q>0)*min(1,q*12)+1e-5,tm,vel=tv*2.2*math.exp(-q*3)/FPS*(q>0))
    return upd
if __name__=='__main__': run('g1',build)
