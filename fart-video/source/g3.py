"""Shot 3: it all started... with beans. One bean, alone in the spotlight, like the villain of a crime film. Then the avalanche."""
from beans import *
E_=lambda k,d: float(os.environ.get(k,d)); N=120; LAND=E_('BLAND','.45'); AV=E_('AVAL','1.75')
def zf(x,y): x=np.asarray(x,float); y=np.asarray(y,float); return .10*np.sin(x*1.1+.5*np.sin(y*.8))*np.cos(y*.9)+.22*fbm(np.stack([x*.45,y*.45,0*x],-1),3)+.030*(x*x+(y-2)**2*.5)*np.minimum(1,(x*x+y*y)/30)
def build(s):
    from mathutils import Euler; world((.02,.004,.012),1.); s.view_settings.exposure=.20; X,Y,F=grid(420,520,-14,14,-9,22); Z=zf(X,Y); n1=fbm(np.stack([X,Y,0*X],-1)*.5,4); m=mat_wet('floor',bs=9.,bst=.6,sss=.3,es=.05,vl=.15,cr=.05,spk=((.85,.70,.78),(1,.97,.97))); me=D.meshes.new('floor'); fast_mesh(me,np.stack([X,Y,Z],-1).reshape(-1,3),F); me.materials.append(m); link(D.objects.new('floor',me)); C=np.array([.88,.09,.20])*(1+.35*n1)[...,None]; colattr(me,C.reshape(-1,3))
    hm=mat_bean('bh',*RED); H=inst(bean_me('hero',hm,1,6),'hero'); K=[mat_bean('b%d'%i,*q) for i,q in enumerate((RED,((.42,.015,.012),(.70,.06,.03)),((.62,.26,.05),(.85,.45,.14)),((.05,.012,.02),(.12,.02,.03)),((.88,.74,.50),(.98,.90,.70))))]; W=[bean_me('w%d'%i,K[i],i+2,4) for i in range(5)]; n=330; r=np.random.default_rng(12); O=[inst(W[(0,0,1,1,2,3,4,0)[i%8]],'bn') for i in range(n)]
    sp=light('SPOT',(0,.8,12.),5200,(1.,.86,.62),.25,look=(0,0,0),spot=26); rimL=light('AREA',(-7,8,5),900,(1.,.12,.16),3,look=(0,0,.4)); rimR=light('AREA',(8,7,4),800,(.25,.35,1.),3,look=(0,0,.4)); fl=glow('AREA',(-6,-9,9),0,(.75,.85,1.),6,look=(0,1,0)); c=cam(35,1.6)
    ax=r.uniform(-7.,7.,n); ay=r.uniform(-4.2,9.,n); t0=AV+r.beta(1.6,1.6,n)*1.5-.35*(ay<0); hz=np.sort(r.uniform(0,1,n)); lay=np.floor(np.argsort(np.argsort(t0))/ (n/5.)); zr=zf(ax,ay)+.45+lay*.62+r.uniform(0,.2,n); e0=r.uniform(0,6.28,(n,3)); w=r.normal(0,7,(n,3)); sc=r.uniform(.85,1.15,n)
    for f in range(-1,N+2):
        t=f/FPS; q=t-LAND; zb=float(zf(0,0))+.52; h=0 if q>0 else 5.2*(1-((t+.02)/(LAND+.02))**2) if t>0 else 5.2; bo=.55*abs(math.sin(min(max(q,0)*7.5,math.pi*2.)))*math.exp(-max(q,0)*4.5) if q>0 else 0; roll=.10*math.sin(max(q,0)*6)*math.exp(-max(q,0)*1.6); qa=max(t-AV,0); key(H,f,(0,0,zb+h+bo),eul=(-1.22+roll+(2.2*(1-math.exp(-max(-q,0)*4)) if q<0 else 0),.10*math.sin(t*1.7)+ (1.5*max(-q,0)),.55+.30*t)); D_=kf(t,(0,7.2),(LAND,6.2),(AV,4.1),(AV+.5,5.6),(N/FPS,7.4)); a=-.5+.28*t; cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,5.2),(LAND,4.2),(AV,2.5),(AV+.7,3.2),(N/FPS,4.2))]); cp[2]=max(cp[2],float(zf(cp[0],cp[1]))+.45); lk=np.array([0,0,kf(t,(0,1.2),(LAND,.55),(AV,.45),(AV+.4,1.),(N/FPS,1.0))]); sh=shk(t,.006+.16*math.exp(-max(q,0)*9)*(q>0)+.13*float(ss(AV-.1,AV+.4,t)),12); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,-.10),(AV,.10),(N/FPS,-.12)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,30),(AV,44),(AV+.35,26),(N/FPS,24))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-np.array([0,0,zb]))-.6)); keyv(c.data.dof,'aperture_fstop',f,1.6+2.*float(ss(AV,AV+.4,t)))
        th=1.0*math.exp(-max(q-.0,0)*7)*(q>=0); keyv(fl.data,'energy',f,2600*th+2200*float(ss(AV-.05,AV+.35,t))); keyv(sp.data,'energy',f,5200*(1+.5*th))
        for i,o in enumerate(O):
            u=t0[i]-t; tf=.55; 
            if u>tf: P=(ax[i],ay[i],90.)
            else: hh=0 if u<=0 else 4.905*4.2*(tf**2-(tf-u)**2); b_=.35*abs(math.sin(min(-u*9,math.pi)))*math.exp(u*5) if u<0 else 0; P=(ax[i],ay[i],zr[i]+hh+b_)
            near=math.dist(P,cp)<2.6 or (P[1]<1.5 and np.linalg.norm(np.cross(np.array(P)-cp,nrm(np.array([lk-cp]))[0]))<1.9); spn=max(u,-.12); key(o,f,P,eul=tuple(e0[i]+w[i]*spn),scale=float(sc[i]*(.001 if near else 1)))
    return lambda f: None
if __name__=='__main__': run('g3',build)
