"""Shot 5: under the skin the needle bends left and right, feeling its way to the vessel."""
from cells import *
N=64; E=N/FPS
PT=Path([(0,-9,1.4),(.1,-6,.7),(1.7,-3.2,.1),(-1.5,-.2,-.7),(1.35,3.0,-1.4),(-.4,6.2,-2.0),(.0,8.6,-2.9),(0,12,-4.4)],1200)
def build(s):
    HZ=(.050,.008,.13); world(HZ,1.); s.view_settings.exposure=.12; r=np.random.default_rng(6); nm=mat_needle('ndl',(.62,.22,.03),(1.,.55,.13),.11,.22); u=np.linspace(0,1,90); u2=np.linspace(0,1,170); C=[];R=[]; PS=PT.P[::8]
    st=lambda t: 3.6+(PT.L-6.3)*float(np.interp(t,[0,.32,.42,.80,.92,1.32,E+.1],[0,.26,.30,.55,.60,.88,1.]))
    def campos(t):
        x=st(t); p=PT.at(np.array(x)); q=max(x-3.7,0); back=PT.at(np.array(q)); T=PT.at(np.array(x),PT.T); sd=np.cross(T,[0,0,1]); sd/=np.linalg.norm(sd); a=.55+.75*math.sin(t*2.6+.3); return back+sd*a*1.25+np.array([0,0,1.35]),p,T
    KP=[]
    for t in np.linspace(0,E,40): cp,p,T=campos(t); KP+= [cp+(p+T*1.2-cp)*u_ for u_ in np.linspace(-.05,1,9)]
    KP=np.array(KP)
    clear=lambda p,rad: np.linalg.norm(PS[None]-p[:,None],axis=-1).min()>rad and np.linalg.norm(KP[None]-p[:,None],axis=-1).min()>rad*1.15
    n=0
    while len(C)<150 and n<9000:   # collagen bundles crossing everywhere, but not where the needle goes
        n+=1; c0=np.array([r.uniform(-7,7),r.uniform(-9,17),r.uniform(-8,5.5)]); d=nrm(np.array([r.normal(0,1),r.normal(0,.55),r.normal(0,.5)])); w=np.exp(r.normal(-1.75,.42)); L=26; pts=c0+d*((u-.5)*L)[:,None]+np.stack([.45*np.sin(u*r.uniform(12,30)+n),.4*np.sin(u*r.uniform(12,30)+2*n),.45*np.cos(u*r.uniform(12,30)+3*n)],1)
        if clear(pts,.50+w): C.append(pts); R.append(w)
    co=haze(princ('col',(.62,.22,.40),.30,coat=.8,sss=.35,sss_s=.10,col2=(.92,.58,.60),nscale=1.2,bump=.55,bscale=14),HZ,5.,17.); bundles('col',C,R,co,r)
    C=[];R=[]; n=0
    while len(C)<130 and n<6000: n+=1; c0=np.array([r.uniform(-6,6),r.uniform(-9,16),r.uniform(-7,5)]); d=nrm(r.normal(0,1,3)*[1,.7,.8]); pts=c0+d*((u2-.5)*18)[:,None]+.5*np.stack([np.sin(u2*r.uniform(14,40)+n*j) for j in (1,2,3)],1); C+= [pts] if clear(pts,.28) else []
    strands('ela',np.array(C),np.exp(r.normal(-3.7,.4,len(C)))[:,None]*np.ones(170),haze(princ('ela',(.95,.62,.22),.25,coat=.8,emis=(1,.55,.2),es=.06),HZ,5,17),nseg=7)
    # sticky jelly drops and resting cells
    k=260; P=np.stack([r.uniform(-5,5,k*3),r.uniform(-8,15,k*3),r.uniform(-6,4,k*3)],1); ok=np.array([np.linalg.norm(PS-p,axis=1).min()>.6 for p in P]); P=P[ok][:k]; points('jel',P,np.exp(r.normal(-2.7,.5,len(P))).clip(.02,.22),haze(princ('jel',(.70,.30,.55),.08,coat=1,trans=.5,ior=1.3),HZ,5,17))
    # the vessel she is looking for
    vp=Path([(-9,9.4,-3.1),(-4,9.0,-2.7),(0,8.9,-3.3),(4,9.1,-2.8),(9,9.4,-3.2)]); vm=haze(mat_wall('vw',(.30,.004,.010),(.62,.02,.02),.22,bump=.9,scale=1.6),HZ,9,26,.6); tunnel(vp,lambda S,T:1.25+.05*np.cos(2*T+S)+0*S,vm,ns=260,nt=90,uv=(3,.22),disp=lambda V,S,T:.05*noise(V*2)); vl=glow('POINT',(0,6.9,-2.),150,(1,.12,.06),.6); VC=[]
    for k in range(26): x=np.linspace(-9,9,50); a=r.uniform(0,6.28); VC.append(np.stack([x,vp.at(np.interp(x,vp.P[:,0],vp.S))[:,1]+1.33*np.cos(a+x*.35*(1 if k%2 else -1)),vp.at(np.interp(x,vp.P[:,0],vp.S))[:,2]+1.33*np.sin(a+x*.35*(1 if k%2 else -1))],1))
    strands('vcap',np.array(VC),np.full((26,50),.045),haze(princ('vcm',(.75,.10,.14),.25,coat=1,sss=.2),HZ,9,26,.6),nseg=6)
    c=cam(19,2.2); light('POINT',(-1.4,.9,.6),44,(1,.82,.68),.35,parent=c); light('POINT',(1.8,.3,-2.6),95,(.55,.40,1),.5,parent=c); BL=glow('POINT',(0,0,0),120,(.75,.35,1.),.5); TL=glow('POINT',(0,0,0),30,(1,.74,.38),.15)
    wob=lambda t: np.array([.45*math.sin(t*9.5),0,.22*math.sin(t*13+1)])*float(ss(E,E-.5,t))
    for f in range(-1,N+2):
        t=f/FPS; x=st(t); cp,p,T=campos(t); lk=PT.at(np.array(min(x+.35,PT.L)))+wob(t)*.4; sh=shk(t,.05,11); key(c,f,cp+sh,lk,roll=.34*math.sin(t*3.6),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-p))); key(BL,f,PT.at(np.array(min(x+4.5,PT.L)))+[0,.0,1.5]); key(TL,f,p+T*.5+[0,-.2,.6])
    def upd(f):
        t=f/FPS; x=st(t); S=np.linspace(max(x-9,0),x,150); P=PT.at(S)+wob(t)*(np.clip((S-x+2.2)/2.2,0,1)**2)[:,None]; T=nrm(np.gradient(P,axis=0)); X=nrm(np.cross(T,[0,0,1.])); Y=np.cross(X,T); C=[];R=[]; v=(S-S[0])/(x-S[0]); d=x-S
        for i,(ox,oy,rr,cut) in enumerate(((0,0,.20,0),(.19,-.08,.10,.30),(-.19,-.08,.10,.46),(.10,.17,.075,.16),(-.10,.17,.075,.60))): e=np.clip((d-cut)/.55,0,1)**.6; C.append(P-T*0+X*(ox*np.clip(d/.9,.25,1))[:,None]+Y*(oy*np.clip(d/.9,.25,1))[:,None]); R.append(rr*e+.002)
        strands('ndl',np.array(C),np.array(R),nm,nseg=16)
    return upd
if __name__=='__main__': run('p5',build)
