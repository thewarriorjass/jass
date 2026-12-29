"""Shot 12: the tongue again, all alarms red. A huge wave of milk rolls in, the alarms go out, and you are washed away."""
from r3 import *
HIT=float(os.environ.get('R12HIT','1.15')); N=int(os.environ.get('R12N','90'))
def mat_milk(name='milk'):
    m=princ(name,(.96,.95,.92),.16,coat=1,sss=.5,sss_r=(1,.85,.65),sss_s=.25,emis=(1.,.97,.92),es=.15,bump=.22,bscale=2.5); return m
PR=np.array([(9,1.0),(5,1.15),(3,1.5),(1.5,2.1),(.55,2.62),(-.10,2.70),(-.62,2.45),(-.86,2.08),(-.74,1.86),(-.50,1.98),(-.22,1.84),(-.02,1.35),(-.06,.82),(-.35,.36),(-.85,.10),(-1.35,-.02),(-1.7,-.20)],float)
def build(s):
    r,tg=stage(s); al=alarms(r,tg); h=Juice(light_=4.); c=cam(17,2.6); ML=light('AREA',(0,6.4,.6),520,(1,.90,.78),1.6,look=(0,-1,-2.2)); light('AREA',(-2.4,-4.,.4),95,(1,.94,.88),1.4,look=(.2,.6,-1.6)); light('AREA',(2.6,-3.,.3),110,(.55,.72,1),1.2,look=(-.2,.6,-1.6)); RD=glow('POINT',(0,.4,-.6),60,(1,.05,.015),.9); MW=glow('POINT',(0,-2.0,-.3),10,(.9,.95,1.),.8)
    z0=float(tg.z0.ravel()[np.argmin(np.hypot(tg.x,tg.y).ravel())])+TZ; S0=np.array([0,0,z0]); mm=mat_milk(); nx,ns=150,170; from scipy.interpolate import CubicSpline; d=np.r_[0,np.cumsum(np.hypot(*np.diff(PR,axis=0).T))]; cs=CubicSpline(d/d[-1],PR); S=np.linspace(0,1,ns)**.8; pf=cs(S); xs=np.linspace(-3.3,3.3,nx); i=np.arange((nx-1)*ns).reshape(nx-1,ns)[:,:-1]; F=np.stack([i,i+1,i+ns+1,i+ns],-1).reshape(-1,4); me=D.meshes.new('wave'); V0=np.stack([np.repeat(xs[:,None],ns,1),np.repeat(pf[None,:,0],nx,0),np.repeat(pf[None,:,1],nx,0)],-1); fast_mesh(me,V0.reshape(-1,3),np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); me.materials.append(mm); link(D.objects.new('wave',me)); n1=fbm(np.stack([xs*.7,0*xs,0*xs],1),3); n=900; SD=Drops(n,mm); sx=r.uniform(-3,3,n); t0=r.uniform(-.2,N/FPS,n); sv=np.stack([r.normal(0,1.,n),-r.uniform(1.,4.5,n),r.uniform(.4,3.4,n)],1); sr=np.exp(r.normal(-3.25,.6,n)).clip(.012,.16)
    yf=lambda t:kf(t,(0,6.2),(HIT*.55,3.4),(HIT,.75),(HIT+.55,-1.6),(HIT+1.2,-4.6),(N/FPS+.5,-6.5)); hk=lambda t:kf(t,(0,.55),(HIT*.6,.95),(HIT,1.12),(HIT+.8,1.2))
    def crest(x,t): q=np.interp(x,xs,n1); return yf(t)+.9*q+.10*np.sin(x*2+t*5), hk(t)*(1+.35*q)*(1-.05*x*x*.3)
    def hero(t):
        if t<HIT: return S0+np.array([0,.0,.22+.05*abs(math.sin(t*14))*float(ss(.2,HIT,t))])
        q=t-HIT; y,k=crest(.25,t); a=q*5.2; P=np.array([.15+.3*math.sin(q*3),y-.55-.32*math.cos(a),z0+2.05*k+.42*math.sin(a)]); return lerp(S0+np.array([0,0,.25]),P,float(ss(0,.28,q)))
    TT=cKDTree(np.c_[tg.x.ravel(),tg.y.ravel()]); zt=lambda x,y: float(tg.z0.ravel()[TT.query([x,y])[1]])+TZ; CPS=[]
    for f in range(-1,N+2):
        t=f/FPS; hp=hero(t); q=max(t-HIT,0); cp=np.array([kf(t,(0,-.95),(HIT,.35),(N/FPS,.15)),kf(t,(0,-1.9),(HIT*.6,-2.9),(HIT,-3.5),(N/FPS,-4.6)),kf(t,(0,-1.05),(HIT,-.82),(N/FPS,-.35))]); cp[2]=max(cp[2],zt(cp[0],cp[1])+.50); CPS.append(cp.copy()); lk=lerp(S0+np.array([0,.6,.75]),hp,.45*float(ss(.1,.6,q))); sh=shk(t,.015+.05*float(ss(.1,HIT,t))+.12*math.exp(-q*4)*(q>0),12); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.18),(HIT,-.05),(N/FPS,.14)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,max(float(np.linalg.norm(cp-hp))-.15,.6)); h.put(f,hp,.34*(1-.45*float(ss(.5,1.3,q))),cam=cp); keyv(RD.data,'energy',f,70*(1-float(ss(-.1,.5,q)))*(.85+.15*math.sin(t*8))); keyv(MW.data,'energy',f,10+16*float(ss(0,.5,q)))
    n2=fbm(np.stack([V0[...,0]*1.1,V0[...,1]*.8,V0[...,2]*1.1],-1),4)
    nearc=cKDTree(np.array(CPS)).query(al.P)[0]; al.R*=np.where(nearc<.42,.02,1.); al.C=al.P[:,None]+(al.C-al.P[:,None])*np.where(nearc<.42,.02,1.)[:,None,None]
    cache={}
    def upd(f):
        t=f/FPS; q=max(t-HIT,0); h.shape(t,wob=.08+.10*(q>0),flat=.16*(q<=0)); y,k=crest(xs,t); V=V0.copy(); V[...,1]=pf[None,:,0]*(.9+.1*k[:,None])+y[:,None]; V[...,2]=z0-.10+pf[None,:,1]*k[:,None]-.10*V0[...,0]**2*.55+.10*n2+.05*np.sin(V0[...,1]*2.5+t*9+V0[...,0]*2); V[...,2]=np.minimum(V[...,2],pz(V[...,0],V[...,1])-.05); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update()
        tg.set(lambda x,y_,z:dent(x,y_,z,9.,0)); cov=np.interp(al.P[:,0],xs,y)-1.3; lit=ss(-.15,.35,cov-al.P[:,1]); bk=np.arange(al.n)*1.3; al.set(lit,t,dent(al.P[:,0],al.P[:,1],0*bk,9.,0)-TZ); Rm=.50*np.clip(ss(-.3,.5,(np.interp(tg.x,xs,y)-1.2)-tg.y),0,1); tg.col(Rm,(1.,.05,.015)); s.frame_set(f); cp=np.array(c.location)
        a=(t-t0); on=(a>0)&(a<.8); CV=np.array([crest(a_,b_) for a_,b_ in zip(sx,t0)]) if 'CV' not in cache else cache['CV']; cache['CV']=CV; yy,kk=CV.T; P=np.stack([sx,yy-.7,z0+2.2*kk],1)+sv*np.maximum(a,0)[:,None]-np.array([0,0,4.5])*(np.maximum(a,0)**2)[:,None]; SD.set(P,sr*on*(np.linalg.norm(P-cp,axis=1)>.35)*(P[:,2]>z0-.4)+1e-5,(sv-np.array([0,0,9.])*np.maximum(a,0)[:,None])*on[:,None])
    return upd
if __name__=='__main__': run('r12',build)
