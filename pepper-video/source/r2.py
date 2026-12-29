"""Shot 2: inside the mouth, looking out. The pepper comes in, the teeth close: CRUNCH, a wave of juice, and you fly right past the camera."""
from mouth import *
from hot import *
CR=float(os.environ.get('CRUNCH','1.55')); N=int(os.environ.get('R2N','92'))
def seeds(name,n,mat,seed=1):
    sl=Slush(n,mat,name,seed=seed,kinds=3); sl.K=np.stack([k/np.linalg.norm(k,axis=1,keepdims=True)*np.array([1,.86,.28])*(1+.12*np.cos(np.arctan2(k[:,1],k[:,0])*1.))[:,None] for k in sl.K]); return sl
def build(s):
    env('sunset',1.25,rot=4.5,sat=1.6,ex=.08); s.cycles.transmission_bounces=4; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(12); Palate(n=400); teeth(); cavity(1.75,col=(.42,.02,.04)); L_=lips(1.55,z=-1.05); tg=Tongue(nx=240,ny=340); lo=teeth(z=-2.1,sg=-1,name='tl',h=.9); L0=[np.array(o.location) for o in lo]; lamp(1.0,.22); light('AREA',(-2.6,-2.6,.2),130,(1,.80,.62),1.2,look=(.3,3.6,-1.6)); light('AREA',(2.7,-1.6,-2.2),70,(.75,.55,1),1.2,look=(0,3.6,-1.4)); light('AREA',(0,8.5,2.),900,(1,.86,.66),2.2,look=(0,4,-1.8))
    pe,PV=pepper(); pe.rotation_mode='XYZ'; me=pe.data; h=Juice(light_=3.); i=np.argmin(np.linalg.norm(PV-np.array([.25,-.8,-1.35]),axis=1)); HL=PV[i]+np.array([.02,-.20,-.10]); jm=h.m; c=cam(17,2.4)
    n=1300; d=nrm(r.normal(0,1,(n,3))*[1.15,.55,1.]+[0,-1.15,.1]); jv=d*np.exp(r.normal(1.95,.55,n))[:,None]; jr=np.exp(r.normal(-2.95,.55,n)).clip(.018,.22); JD=Drops(n,jm); j0=np.stack([r.uniform(-1.,1.,n),r.uniform(3.2,3.8,n),r.uniform(-1.8,-1.1,n)],1); m=240; pm=mat_pepper('chm',rough=.15,es=.08); ch=Slush(m,pm,'chunks',seed=5); cv=nrm(r.normal(0,1,(m,3))*[1.2,.5,1.]+[0,-1.,.25])*np.exp(r.normal(1.75,.45,m))[:,None]; cs=np.exp(r.normal(-2.05,.45,m)).clip(.05,.36); cw=r.uniform(4,16,m); q_=70; sm=princ('seed',(1.,.72,.30),.35,coat=.8,sss=.4,sss_s=.05); sd=seeds('seeds',q_,sm,8); sv=nrm(r.normal(0,1,(q_,3))*[1.2,.5,1.]+[0,-1.,.3])*np.exp(r.normal(1.7,.4,q_))[:,None]; sz=r.uniform(.09,.17,q_)
    # long ropes of juice between the teeth
    rp=10; ra=r.uniform(-1.4,1.4,rp); FL=glow('POINT',(0,3.,-1.4),0,(1,.45,.08),.5); K0=np.array([v.co for v in me.vertices])
    def jaw(t): q=max(t-CR,0); return kf(t,(0,-1.5),(CR-.30,-1.75),(CR-.06,-.55),(CR,.40))+.22*float(ss(.10,.8,q))*-3.+.06*math.sin(t*3)*(t<CR-.3)
    def pp(t): q=max(t-CR,0); return np.array([.05*math.sin(t*2),kf(t,(0,8.0),(CR*.5,5.7),(CR-.25,5.0),(CR,4.85)),kf(t,(0,-2.15),(CR-.3,-2.35),(CR,-1.62))-.8*q])
    def hero(t):
        q=max(t-CR,0); a=pp(min(t,CR)); b=np.array([a[0]+HL[0],a[1]+HL[2],a[2]-HL[1]]); 
        return b if q<=0 else b+np.array([-.75*q,-7.6*q+2.2*q*q,2.7*q-5.0*q*q])
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-CR,0); hp=hero(t); j=jaw(t)
        for o,l in zip(lo,L0): key(o,f,l+np.array([0,0,j]))
        L_.location=(0,0,.35*(j+1.5)); L_.scale=(1,1,1.); L_.keyframe_insert('location',frame=f)
        key(pe,f,pp(t),eul=(-math.pi/2+.08*math.sin(t*2.6)*(t<CR),0,.0)); cp=np.array([kf(t,(0,.75),(CR,-.25),(CR+.6,-.7)),kf(t,(0,-1.7),(CR,-.6),(CR+.08,-1.05),(CR+.7,-2.7)),kf(t,(0,-1.45),(CR,-1.62),(CR+.7,-1.15))]); lk=lerp(np.array([0,4.,-1.95]),hp,.55*float(ss(0,.12,q))); sh=shk(t,.010+.05*float(ss(CR-.5,CR,t))*(t<CR)+.38*math.exp(-q*6)*(t>=CR),13); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.16),(CR,-.05),(CR+.6,.30)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,17),(CR,21),(CR+.10,15),(N/FPS,14))); keyv(c.data.dof,'focus_distance',f,max(float(np.linalg.norm(cp-hp))-.25,.5)); keyv(c.data.dof,'aperture_fstop',f,2.6); h.put(f,hp,.34,eul=(q*5,q*3,0),cam=cp); keyv(h.L.data,'energy',f,3.+14*(q>0)); keyv(FL.data,'energy',f,190*math.exp(-q*5)*(q>0)+18*(q>0))
    def upd(f):
        t=f/FPS; q=max(t-CR,0); j=jaw(t); u=float(ss(CR-.10,CR+.01,t)); P=K0.copy(); y=pp(t)[1]+P[:,2]; w=np.exp(-((y-3.95)/.62)**2); P[:,1]*=1-.93*u*w; P[:,0]*=1+.30*u*w; sh_=.9*math.exp(-q*3); P*=1+.02*math.sin(t*50)*(q>0)*sh_
        if q>0: ins=y<3.95; P[ins,2]-=min(q*9,30.); P[ins,1]+=-q*2.; P=np.where((ins&(q>.035))[:,None],P*0+np.array([0,0,3.]),P)
        me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update()
        tg.set(lambda x,y,z:z-3.05+j*.82*np.clip((y+6.5)/8.,0,1)+.10*np.sin(y*1.4+t*5)*(1-.0)); h.shape(t,wob=.12,sq=.35*math.exp(-q*3)*(q>0),ax=(0,-1,.2)); s.frame_set(f); cp=np.array(c.location); T_=.16*(1-math.exp(-q*9))+.62*q; vs=(.16*9*math.exp(-q*9)+.62)
        P=j0+jv*T_-np.array([0,0,4.6])*q*q; P[:,2]=np.maximum(P[:,2],-3.0); P[:,2]=np.minimum(P[:,2],pz(P[:,0],P[:,1])-.05); dn=np.linalg.norm(P-cp,axis=1); hd=np.linalg.norm(P-hero(t),axis=1); JD.set(P,jr*(q>0)*np.clip((dn-.45)/.5,0,1)*(hd>.42)*float(np.interp(q,[0,.05],[.6,1]))+1e-5,(jv*vs-np.array([0,0,9.2])*q)*(q>0)); P=j0[:m]+cv*T_-np.array([0,0,4.6])*q*q; P[:,2]=np.maximum(P[:,2],-2.95); ch.set(P,cs*(q>0)*(np.linalg.norm(P-cp,axis=1)>.9)*(np.linalg.norm(P-hero(t),axis=1)>.6)+1e-5,spin=cw*T_*3,vel=cv*vs/FPS); P=j0[m:m+q_]+sv*T_-np.array([0,0,4.2])*q*q; P[:,2]=np.maximum(P[:,2],-2.95); sd.set(P,sz*(q>0)*(np.linalg.norm(P-cp,axis=1)>.6)+1e-5,spin=cw[:q_]*T_*3,vel=sv*vs/FPS)
    return upd
if __name__=='__main__': run('r2',build)
