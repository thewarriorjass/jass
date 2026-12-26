"""Shot 7: the swollen vessel squeezes a giant golden nerve. Zap. The signal races up."""
from brain import *
N=112; ZP=float(os.environ.get('ZAP','.95')); HZ=(.004,.045,.10)
def build(s):
    world(HZ,1.); s.view_settings.exposure=.12; r=np.random.default_rng(6); nm=haze(mat_nerve(),HZ,9.,30.); nf=52; m=150; u=np.linspace(0,1,m); C=[];R=[];ph=r.uniform(0,2.4,nf); tr=Path([(0,0,1.8),(.1,.2,4.5),(.6,.6,8.),(.4,1.2,13.),(-1.2,1.6,19.),(-3.0,1.8,26.),(-3.6,2.,36.),(-1.,2.,50.),(4,2,66)],1200)
    for i in range(nf):
        x=(i+.5)/nf*2-1; x=x*5.2+r.normal(0,.12); y=r.uniform(-1.05,.9); an=r.uniform(0,6.28); q=math.sqrt(r.random())*.98; tw=r.uniform(.12,.2); sp=np.concatenate([np.linspace(0,26,80),np.linspace(26.6,tr.L,15)]); A=tr.pos(sp,q*np.cos(an+sp*tw),q*np.sin(an+sp*tw)); p0=np.array([x,y-.35,-1.55+.0*abs(x)]); p1=A[0]; v=np.linspace(0,1,55,endpoint=False)[:,None]; c1=p0+np.array([x*.10,-.1,1.5+.12*abs(x)]); c2=p1-np.array([0,0,1.5]); B=(1-v)**3*p0+3*(1-v)**2*v*c1+3*(1-v)*v**2*c2+v**3*p1; B+=np.sin(v*np.pi)*(.16*np.stack([np.sin(v[:,0]*9+i),np.cos(v[:,0]*8+i*2),0*v[:,0]],1)); C.append(np.concatenate([B,A])); 
    C=np.array(C); S=np.concatenate([np.zeros((nf,1)),np.cumsum(np.linalg.norm(np.diff(C,axis=1),axis=-1),axis=1)],1); W=r.uniform(.12,.21,nf)[:,None]*sausage(S,1.9,ph[:,None])*(1-.45*np.exp(-S/.8))+.09*np.exp(-(S/.16)**2); strands('nerve',C,W,nm,nseg=12); nme=D.meshes['nerve']
    vm=haze(mat_tube('vsm',es=.7),HZ,9.,30.); vx=np.linspace(-13,13,170); k0=96; V0=np.stack([vx,0*vx,-3.05+.10*np.sin(vx*.6)],1); ph2=fbm(np.stack([vx*.6,0*vx,0*vx],1),3)
    n2=Net(seed=12,box=((-14,5,-9),(14,17,14)),d=3.0,big=(),mat=haze(mat_tube('tb2',es=.35),HZ,7.,26.),r0=(.16,.34)); 
    c=cam(19,1.9); backdrop(c,cols=((.0,.012,.05),(.0,.035,.12),(.0,.13,.28),(.0,.42,.50)),z=-60,sc=52); light('POINT',(-1.4,1.0,.4),95,(1,.86,.62),.4,parent=c); light('AREA',(-7,-3,6),620,(1,.72,.30),1.8,look=(0,0,1)); light('AREA',(8,2,3),620,(.15,.60,1.),2.,look=(0,0,1)); light('AREA',(0,7,6),700,(.10,.85,.90),2.5,look=(0,0,2)); GL=glow('POINT',(0,-1.8,-.4),0,(1,.75,.30),.5); G2=glow('POINT',(0,-1.2,4.),0,(1,.80,.35),.5); lm=emit('zap',(1.,.90,.55),14.)
    k=700; fp=np.stack([r.uniform(-9,9,k),r.uniform(-7,12,k),r.uniform(-5,16,k)],1); fr=np.exp(r.normal(-3.8,.45,k)).clip(.010,.05); mo=emit('mo',(1.,.75,.30),1.5); sv=nrm(r.normal(0,1,(260,3))+[0,-.5,.6])*r.uniform(2,11,260)[:,None]; spr=np.exp(r.normal(-3.5,.45,260)).clip(.012,.08); sm=emit('spm',(1.,.80,.35),7.)
    thr=lambda t: .10*max(0,math.sin(t*2*math.pi*2.2))**2
    def vr(t): sw=float(ss(.05,ZP,t)); sq=float(ss(ZP-.10,ZP+.02,t)); return 1.45+.40*sw+.22*sq+thr(t)
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-ZP,0); go=float(ss(ZP+.45,N/FPS-.1,t)); cp=np.array([kf(t,(0,-3.4),(ZP,-1.2),(ZP+.7,1.0),(N/FPS,2.6)),kf(t,(0,-7.0),(ZP,-6.0),(ZP+.5,-7.4),(N/FPS,-6.2)),kf(t,(0,-1.7),(ZP,-1.0),(ZP+.8,-.2),(N/FPS,5.2))]); lk=np.array([kf(t,(0,-.6),(ZP,0),(N/FPS,.1)),0,kf(t,(0,-1.4),(ZP-.1,.0),(ZP+.5,2.4),(N/FPS,9.5)) ]); sh=shk(t,.02+.32*math.exp(-q*5)*(t>=ZP)+.05*(t>ZP),13); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,-.22),(ZP,.06),(N/FPS,.20)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk))-1.2); fl=math.exp(-q*4)*(t>=ZP); keyv(GL.data,'energy',f,520*fl+(110+50*math.sin(t*23))*(t>ZP)); keyv(G2.data,'energy',f,700*math.exp(-((q-.35)/.2)**2)*(t>ZP)+90*(t>ZP))
    def upd(f):
        t=f/FPS; q=max(t-ZP,0); R=vr(t)*(1+.06*ph2+.10*np.exp(-(vx/3.)**2)); L=V0.copy(); L[:,2]+=0; o=strands('vess',L[None],R[None],vm,nseg=k0); me=D.meshes['vess']; X=np.repeat(vx,k0); T=np.tile(np.arange(k0)/k0*2*np.pi,len(vx)); pat=fbm(np.stack([X*1.1-t*5.,np.cos(T)*2.2,np.sin(T)*2.2],1),3); hot=float(ss(.1,ZP,t)); c_=np.array([.95,.03,.05])*(.75+.9*np.clip(pat+.25,0,1))[:,None]+np.array([.25,.14,.02])*hot*np.clip(pat,0,1)[:,None]; colattr(me,c_); fattr(me,.12+.50*np.clip(pat,0,1)*(.6+hot),'Glo')
        n2.set(t,base=(.02,.30,.46),speed=4.); G=np.zeros_like(S)
        if q>0:
            for d_ in np.arange(0,4,.42): x=(q-d_)*17.; G+=(q>d_)*np.exp(-np.abs(S-x-ph[:,None]*.5)/np.where(S<x,1.6,.35))*(1. if d_==0 else .75)
            G+=.10+.05*np.sin(t*31+ph[:,None]*9)
        dz=(vr(t)-1.45)*np.exp(-(S/1.7)**2)*1.0; C2=C.copy(); C2[...,2]+=dz; tr_=.05*(q>0)*np.sin(t*np.array([77,91,69.])+C*1.3); strands('nerve',C2+tr_,W,nm,nseg=12); fattr(nme,np.repeat(np.clip(G,0,1.6),12,1),'Glo')
        rz=np.random.default_rng(f//2); on=(q>0)&(q<2.2); ks=9; i=rz.integers(0,nf,ks); a=C2[i,rz.integers(0,60,ks)]; b=a+rz.normal(0,1,(ks,3))*[1.3,.8,1.2]+[0,-.4,.3]; bolts('bol',a,b,lm,f//2,w=.015 if on else 1e-4)
        s.frame_set(f); cp=np.array(c.location); P=fp+np.stack([.3*np.sin(t*1.1+fp[:,1]),.3*np.cos(t*.9+fp[:,2]),.25*np.sin(t*1.3+fp[:,0])],1); points('mot',P,fr*(np.linalg.norm(P-cp,axis=1)>2.6),mo); P=np.array([0,-1.,-1.1])+sv*q-np.array([0,0,4.])*q*q; points('spa',P,spr*(q>0)*max(0,1-q/1.1)*(np.linalg.norm(P-cp,axis=1)>.8)+1e-5,sm,vel=sv/FPS*(q>0))
    return upd
if __name__=='__main__': run('q6',build)
