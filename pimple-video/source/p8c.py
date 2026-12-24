"""Shot 8: the trap fills with pus and closes in on the drop from every side."""
from w2 import *
from mathutils import noise as mn
N=47; E=N/FPS
r=np.random.default_rng(6); nb=190; A=r.uniform(0,6.28,nb); Z0=r.uniform(-7.5,7.5,nb); RB=r.uniform(.45,1.05,nb); RO=r.uniform(-.25,.5,nb); SP=r.uniform(.6,1.8,nb); PH=r.uniform(0,6.28,(nb,2))
def st(t): q=3.55-1.75*float(ss(0,E,t))-.10*math.sin(t*2*math.pi*1.9); a=A+.35*np.sin(t*1.3+PH[:,0]); rr=q+RO+.12*np.sin(t*5+PH[:,1]); z=((Z0+SP*t*1.5+7.5)%15)-7.5; return np.stack([rr*np.cos(a)*.92,rr*np.sin(a)+1.0*0,z],1)
def build(s):
    world((.10,.015,.01),1); s.view_settings.exposure=-.05; m=mat_pus('pus8',(.95,.80,.36),(1.,.95,.70),.4,.05); me=D.meshes.new('goo'); me.materials.append(m); link(D.objects.new('goo',me)); wm=tissue('w8',tint=(1.,.42,.36),glow=.5,glow_col=(1,.06,.02),veins=.7); bg=inst(ico('bg',wm,5)); bg.location=(0,7.5,0); bg.scale=(17,1.2,24)
    G=np.meshgrid(np.arange(-4.6,4.6,.10),np.arange(-4.4,4.4,.10),np.arange(-6.6,6.6,.10),indexing='ij'); G=np.stack(G,-1)
    k=240; bub=glassy('bub',(1,.97,.75),ior=1.12,body=.20,mixc=(1,.95,.6)); bp=np.stack([r.uniform(-1.6,1.6,k),r.uniform(-2.5,2,k),r.uniform(-6,6,k)],1); br=np.exp(r.normal(-3.0,.6,k)).clip(.015,.17); bs=r.uniform(1,4,k); wb=ico('dead',princ('deadc',(.86,.90,.80),.34,coat=.6,sss=.6,sss_s=.25,bump=.9,bscale=9,trans=.72,ior=1.10,rim=(.75,.95,1),rim_s=.35),5,disp=lambda p:1+.13*mn.noise(p*1.5)+.10*mn.noise(p*3.4)+.05*abs(mn.noise(p*8))); dc=[(inst(wb,'d'),a,z,sc) for a,z,sc in zip(np.linspace(0,6.28,9,endpoint=False)+.3,r.permutation(np.linspace(-3.8,3.8,9)),r.uniform(.30,.55,9))]
    nm=ico('nuc',princ('nucm',(.42,.16,.62),.4,coat=.3,rim=(.7,.3,1),rim_s=.3),4,disp=lambda p:1+.12*mn.noise(p*2))
    for (o,_,_,_) in dc:
        for nx,ny,nz_,ns in ((-.36,.12,.1,.36),(.05,-.2,.16,.34),(.36,.16,-.08,.33)): q_=inst(nm,'n'); q_.parent=o; q_.location=(nx,ny,nz_); q_.scale=(ns,)*3
    he=Hero(); c=cam(20); light('AREA',(-4,-7,5),620,(1,.86,.62),2.2,look=(0,0,0)); light('AREA',(5,-6,-5),420,(1,.28,.30),2.5,look=(0,0,0)); RL=light('POINT',(0,3.6,0),700,(1,.12,.03),1.); hl=glow('POINT',(0,0,0),22,(1,.5,.08),.3); light('AREA',(0,-3,7),420,(.70,1.,.45),2,look=(0,0,0))
    for f in range(-1,N+2):
        t=f/FPS; g=float(ss(0,E,t)); hb=abs(math.sin(t*2*math.pi*1.9*.5))**6; sh=shk(t,.02+.13*g**1.4,13); a=kf(t,(0,-.30),(E,.28)); D_=kf(t,(0,8.6),(E,5.6)); key(c,f,np.array([math.sin(a)*D_,-math.cos(a)*D_,-1.2+1.4*t/E])+sh,np.array([0,0,.05])+sh*.6,roll=kf(t,(0,.30),(E,-.16))+sh[0]*.3,up=(0,0,1)); hp=np.array([.32*math.sin(t*6.1)*(1-.5*g),-.55,.35*math.sin(t*4.3+1)*(1-.5*g)]); he.put(f,hp,.92); key(hl,f,hp+[0,-1.3,.4]); keyv(RL.data,'energy',f,300+900*g*(.8+.2*hb))
        for i,(o,a_,z_,sc) in enumerate(dc): q=2.35-1.0*g; key(o,f,(q*math.cos(a_+t*.5),-.4+.4*math.sin(t*2+i),(z_+t*.7)*(1-.25*g)),eul=(t*2+i,t*1.4,i),scale=(sc,sc*(1-.2*g),sc))
    def upd(f):
        t=f/FPS; g=float(ss(0,E,t)); from skimage.measure import marching_cubes
        P=st(t); d=balls(G,P,np.where(P[:,1]<-1.0,.001,RB*(1.05+.25*g)),.42); V,F,_,_=marching_cubes(d.astype(np.float32),0.,spacing=(.10,)*3); fast_mesh(me,V+G[0,0,0],F[:,::-1]); dt=1/FPS; pz=((bp[:,2]+bs*t+6)%12)-6; points('bubs',np.stack([bp[:,0]+.1*np.sin(t*6+bs*9),bp[:,1],pz],1),br,bub,vel=np.stack([0*bs,0*bs,bs],1)*dt); sq=.35*g; he.shape(t,.10,axis=(1,0,.2),st=1-.30*g+.08*math.sin(t*23))
    return upd
if __name__=='__main__': run('p8c',build)
