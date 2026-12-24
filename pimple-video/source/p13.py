"""Shot 13: what the squeeze does below. The follicle balloons, tears, and the goo shoots deeper into the skin."""
from w2 import *
N=84; RIP=float(os.environ.get('RIP','1.30'))
r=np.random.default_rng(31); nb=120; A=r.uniform(0,6.28,nb); CO=np.abs(r.normal(0,.36,nb)); CO[:16]*=.3; SP=r.uniform(3.2,9.5,nb)*(1-.3*CO); BO=r.uniform(0,.75,nb)**1.6; RR=np.exp(r.normal(-1.55,.40,nb)).clip(.09,.40)
AX=np.array([.34,-.40,-.86]); AX/=np.linalg.norm(AX); U1=np.cross(AX,[1,0,0]); U1/=np.linalg.norm(U1); U2=np.cross(AX,U1); O=np.array([.42,-.62,-1.30]); DIR=AX[None]*np.cos(CO)[:,None]+(U1[None]*np.cos(A)[:,None]+U2[None]*np.sin(A)[:,None])*np.sin(CO)[:,None]
def swell(t): return float(ss(0,RIP,t)) if t<RIP else .35+.65*math.exp(-(t-RIP)*2.6)
def rad(z,t):
    g=swell(t); bulb=np.exp(-((z+.45)/1.0)**2.0*1.15); neck=.52+.06*np.sin(z*5); pinch=.30*float(ss(0,.5,t))*np.exp(-((z-2.1)/.55)**2); wave=.13*g*np.sin(z*3.2+t*17)*np.exp(-((z-.8)/1.6)**2)*(t<RIP); return np.maximum(neck*(z>-1.2)+(1.02+.44*g)*bulb*(1+.0*z)-pinch+wave,.03)*np.sqrt(np.clip(1-((-.45-z)/(1.35+.25*g))**2,0,1)*(z<-.45)+(z>=-.45))
def build(s):
    world((.035,.010,.12),1.); s.view_settings.exposure=.10; pm=mat_pus('pus13',(.97,.78,.24),(1.,.95,.60),.4,.16); me=D.meshes.new('goo'); me.materials.append(pm); link(D.objects.new('goo',me)); sm=glassy('sac',(1.,.62,.60),rough=.14,ior=1.12,body=.30,mixc=(1.,.16,.22)); mb=D.meshes.new('sac'); mb.materials.append(sm); link(D.objects.new('sac',mb))
    wm=hue(tissue('w13',tint=(.62,.40,1.),sat=1.2,glow=.12,glow_col=(.35,.10,1.),veins=.8,bump=.9),.42); bg=inst(ico('bg',wm,6,disp=lambda p:1+.05*math.sin(p.x*9)*math.cos(p.z*11))); bg.location=(0,9.5,-3); bg.scale=(12,2.5,17)
    # ceiling: underside of the skin
    cm=tissue('ce13',tint=(1.,.55,.50),glow=.12,veins=.4); ce=inst(ico('ceil',cm,6,disp=lambda p:1+.04*math.sin(p.x*13)*math.cos(p.y*12))); ce.location=(0,1,6.0); ce.scale=(12,9,2.7)
    C=[];R_=[]; u=np.linspace(0,1,40)
    for i in range(150):   # collagen: wavy ropes in crossing directions, kept out of the space in front of the sac
        a=r.choice([.25,-.45,1.2,-1.0])+r.normal(0,.15); y=r.uniform(1.7,6.5); z=r.uniform(-14,3.0); x=0; L=13; p0=np.array([x,y,z]); d=np.array([math.cos(a),0,math.sin(a)*.55]); w=r.uniform(.06,.20); pts=p0+d*((u-.5)*2*L)[:,None]; pts[:,2]+=.22*np.sin(u*r.uniform(9,16)+i); pts[:,1]+=.25*np.sin(u*r.uniform(6,12)+2*i); C.append(pts); R_.append(np.full(40,w))
    strands('col',np.array(C),np.array(R_),princ('colm',(.52,.12,.62),.30,coat=.9,sss=.3,sss_s=.2,col2=(.95,.36,.62),nscale=1.2,bump=.6,bscale=10,rim=(.45,.35,1.),rim_s=.35),nseg=10)
    vm=princ('ves',(.65,.0,.03),.14,coat=1,emis=(1,.02,.03),es=.25); C=[];R_=[]
    for i in range(5): z=-3.4-2.6*i; pts=np.stack([(u-.5)*22,1.2+.8*np.sin(u*8+i*2),z+1.0*np.sin(u*7+i)],1); C.append(pts); R_.append(.20+.05*np.sin(u*20))
    strands('ves',np.array(C),np.array(R_),vm,nseg=12); fg=ico('fat',princ('fatm',(.98,.60,.10),.2,coat=1,sss=.4,sss_s=.3,col2=(1,.80,.34),rim=(1,.55,.2),rim_s=.3),4)
    for i in range(130): o=inst(fg,'fat'); o.location=(r.uniform(-8,8),r.uniform(.5,6),r.uniform(-17,-11.2)); o.scale=(r.uniform(.7,1.35),)*3
    c=cam(21,None); light('AREA',(-5,-7,4),900,(1,.72,.55),2.4,look=(0,0,-1)); light('AREA',(6,-5,-5),900,(.32,.40,1),2.6,look=(0,0,-2)); light('AREA',(0,-6,-12),700,(.95,.25,.75),3,look=(0,2,-9)); BK=light('POINT',(0,2.6,-.6),500,(1,.25,.12),.8); JL=glow('POINT',(0,0,0),0,(1,.75,.25),.5)
    k=700; a=r.uniform(0,6.28,k); co=np.abs(r.normal(0,.5,k)); d=AX[None]*np.cos(co)[:,None]+(U1[None]*np.cos(a)[:,None]+U2[None]*np.sin(a)[:,None])*np.sin(co)[:,None]; v=d*r.uniform(2,12,k)[:,None]; rr=np.exp(r.normal(-3.1,.55,k)).clip(.012,.14); bo=r.uniform(0,.9,k); gm=princ('germ13',(.12,.62,.05),.25,coat=1,emis=(.3,1,.05),es=.5); gr=r.random(k)<.3; go=mat_gold('oil',.36)
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-RIP,0); g=swell(t); sh=shk(t,(.02+.08*g*(t<RIP))+.30*math.exp(-q*4.5)*(t>=RIP),13); a_=kf(t,(0,-.45),(RIP,-.05),(2.8,.25)); D_=kf(t,(0,8.2),(RIP,6.2),(RIP+.12,7.4),(2.8,8.0)); zc=kf(t,(0,.6),(RIP,-.7),(RIP+.75,-3.0),(2.8,-4.4)); lk=np.array([.15+.5*float(ss(RIP,RIP+1,t)),0,zc]); cp=lk+np.array([math.sin(a_)*D_,-math.cos(a_)*D_,kf(t,(0,.9),(2.8,-.2))]); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,-.16),(RIP,.05),(2.8,.16)),up=(0,0,1)); keyv(BK.data,'energy',f,260+520*g); L=(1-math.exp(-q*1.3))/1.3; key(JL,f,O+AX*(1.2+5*L)+[0,-1.6,0]); keyv(JL.data,'energy',f,0 if t<RIP else 260)
    X=np.stack(np.meshgrid(np.arange(-2.3,2.3,.06),np.arange(-2.2,2.2,.06),np.arange(-2.6,3.6,.06),indexing='ij'),-1); G=np.stack(np.meshgrid(np.arange(-3.4,5.2,.095),np.arange(-5.2,1.6,.095),np.arange(-9.5,-.2,.095),indexing='ij'),-1)
    def upd(f):
        from skimage.measure import marching_cubes
        t=f/FPS; h=math.hypot; Rr=np.hypot(X[...,0],X[...,1]); zz=X[...,2]; rd=rad(zz,t)*(1+.05*np.sin(3*np.arctan2(X[...,1],X[...,0])+zz*2+t*9)); d=(Rr-rd)*.8
        if t>=RIP: o_=1-math.exp(-(t-RIP)*12); ho=np.linalg.norm((X-O)*[1,1,.62],axis=-1)-(.34+.03*math.sin(t*60))*o_; d2=smax(d,-ho,.05)
        else: d2=d
        V,F,_,_=marching_cubes(np.abs(d2+.03).astype(np.float32)-.03 if False else d2.astype(np.float32),0.,spacing=(.06,)*3); fast_mesh(mb,V+X[0,0,0],F[:,::-1])
        din=d+.13+.03*np.sin(zz*7+t*20)*np.sin(np.arctan2(X[...,1],X[...,0])*4); V1,F1,_,_=marching_cubes(din.astype(np.float32),0.,spacing=(.06,)*3); V1=V1+X[0,0,0]; F1=F1[:,::-1]
        if t>=RIP:
            q=np.maximum(t-RIP-BO,0); L=(1-np.exp(-q*1.35))/1.35; P=O+DIR*(SP*L)[:,None]+.08*np.sin(t*12+A)[:,None]*U1; al=q>0; T=t-RIP; bs=[O-AX*.35+AX*(j*.20*min(1,T*7))+(.05+.02*j)*np.sin(j*.7+t*24)*U1+(.02*j)*np.cos(j*.9+t*20)*U2 for j in range(20)]; br=[(.34+.10*math.sin(j*1.3+T*16)+.008*j)*(.45+.55*math.exp(-T*2.0))*float(ss(1.25,.7,T)) for j in range(20)]; dd=balls(G,np.concatenate([bs,P[al]]),np.r_[br,RR[al]*(1+.1*np.sin(t*20+A[al]))],.26); V2,F2,_,_=marching_cubes(dd.astype(np.float32),0.,spacing=(.095,)*3); V2=V2+G[0,0,0]; F1=np.concatenate([F1,F2[:,::-1]+len(V1)]); V1=np.concatenate([V1,V2])
            qq=np.maximum(t-RIP-bo,0); L=(1-np.exp(-qq*1.3))/1.3; Y=O+v*L[:,None]; vel=v*np.exp(-qq*1.3)[:,None]/FPS; ok=qq>0; z=gr; points('dg',Y[z],(rr*ok*1.3)[z],gm,vel=vel[z]); points('dp',Y[~z],(rr*ok)[~z],go,vel=vel[~z])
        fast_mesh(me,V1,F1)
    return upd
if __name__=='__main__': run('p13',build)
