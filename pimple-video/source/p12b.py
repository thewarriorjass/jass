"""Shot 12: time almost stops. The freed drop tumbles through sunlight among ribbons and beads."""
from w2 import *
N=104
def tau(t): return .60*(1-math.exp(-t*8))+.105*t
r=np.random.default_rng(22)
def build(s):
    world((1,1,1),.85,f'{HERE}/tex/garden2.hdr',rot=2.6); s.view_settings.exposure=.05; s.cycles.transmission_bounces=5; s.cycles.max_bounces=6; sk=Skin(n=460); sk.set(g=.75,head=.05,hr=.5,sq=.35,pit=.22,pr=.30); sk.colour(red=1.1,head=.45,hr=.45); m=mat_finger(); F=[Finger(sd,m) for sd in (1,-1)]; [setattr(o.o,'location',(sd*2.2,.1,1.35)) or setattr(o.o,'scale',(1.2,)*3) or setattr(o.o,'rotation_euler',(-.1,sd*.45,0)) for sd,o in zip((1,-1),F)]
    light('AREA',(-5,-5,9),900,(1,.80,.50),2.2,look=(0,0,4)); light('AREA',(4,6,8),1500,(1,.86,.55),2.2,look=(0,0,4)); light('AREA',(6,-4,3),420,(.35,.66,1),2.6,look=(0,0,4)); n=1500; O=np.array([0,0,1.4]); d=np.stack([r.normal(0,.34,n),r.normal(0,.34,n),np.ones(n)],1); v=12*np.exp(r.normal(-.50,.55,n)); vel=d*v[:,None]; R=np.exp(r.normal(-3.35,.62,n)).clip(.010,.17); kd=r.random(n); g=mat_gold('oil',.34); wa=glassy('wat',(1.,.97,.86),body=.05,mixc=(1,.95,.75)); pu=mat_pus('pus12',es=.10); mist=emit('mist',(1,.92,.66),1.5); k=3200; mv=np.stack([r.normal(0,.36,k),r.normal(0,.36,k),np.ones(k)],1)*(13*r.uniform(.08,1,k)**.8)[:,None]; mr=r.uniform(.003,.009,k)
    ks=54; lv=np.stack([r.normal(0,.30,ks),r.normal(0,.30,ks),np.ones(ks)],1)*r.uniform(2.5,9.5,ks)[:,None]; ld=r.normal(0,1,(ks,3)); ld[:,2]*=1.5; ld/=np.linalg.norm(ld,axis=1,keepdims=True); ll=r.uniform(.4,1.35,ks); ph=r.uniform(0,6.28,(ks,3)); u=.5-.5*np.cos(np.linspace(0,np.pi,28)); cap=np.sqrt(np.clip(1-np.abs(2*u-1)**10,0,1)); gl=np.arange(ks)%3
    he=Hero('hero',6); c=cam(38,1.6); HV=6.6
    def hero(t): T=tau(t); return O+np.array([.06,-.03,1.])*HV*T-np.array([0,0,.10])*T*T*3
    for f in range(-1,N+2):
        t=max(f,0)/FPS; T=tau(t); hp=hero(t); a=kf(t,(0,-.35),(.4,-.05),(3.5,.85)); D_=kf(t,(0,3.4),(.32,5.6),(3.5,4.1)); el=kf(t,(0,1.9),(.4,1.5),(3.5,.2)); cp=hp+np.array([math.sin(a)*D_,-math.cos(a)*D_,el]); sh=shk(t,.012+.22*math.exp(-t*6),12); key(c,f,cp+sh,hp+np.array([0,0,.12])+sh*.6,roll=kf(t,(0,.35),(.4,-.12),(3.5,.14)),up=(0,0,1)); he.put(f,hp,.62*kf(t,(0,.6),(.2,1.),(9,1.))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(hp-cp))-.35)
    def upd(f):
        t=max(f,0)/FPS; T=tau(t); dT=(tau(t+.5/FPS)-tau(max(t-.5/FPS,0))); s.frame_set(f); cp=np.array(D.objects['cam'].location); hp=hero(t); X=O+vel*T-np.array([0,0,.10])*T*T*3; w=(hp-cp)/np.linalg.norm(hp-cp); q=X-cp; al=q@w; off=np.linalg.norm(q-al[:,None]*w,axis=1); ok=(al>1.1)&~((al<np.linalg.norm(hp-cp)+.6)&(off<.20+.62*al/np.linalg.norm(hp-cp)+R)); rr=R*ok*(1+.10*np.sin(t*14+np.arange(n)))
        for nm,a_,b_,mt in (('a',0,.40,g),('b',.40,.72,wa),('c',.72,1.1,pu)): z=(kd>=a_)&(kd<b_); points('d'+nm,X[z],rr[z],mt,vel=(vel*dT)[z])
        mp=O+mv*T; points('mis',mp,mr*(np.linalg.norm(mp-cp,axis=1)>1.),mist,vel=mv*dT); C=[];Q=[]
        for i in range(ks): e=min(1,T*2.2); b=O+lv[i]*T-np.array([0,0,.3])*T*T; o=np.stack([np.sin(u*6+ph[i,0]+t*1.7),np.sin(u*5+ph[i,1]+t*1.3),np.cos(u*7+ph[i,2]+t*1.5)],1)*.14*ll[i]; C.append(b+ld[i]*((u-.5)*ll[i]*e)[:,None]+o*e); qb=b-cp; ab=qb@w; ofb=np.linalg.norm(qb-ab*w); k_=(ab>1.7)&~((ab<np.linalg.norm(hp-cp)+.9)&(ofb<1.35*ab/np.linalg.norm(hp-cp)+.2)); Q.append(k_*(.010+.040*np.abs(np.sin(u*10+ph[i,1]))**4+.085*np.exp(-((u-.95)/.06)**2)+.070*np.exp(-((u-.05)/.06)**2))*cap+1e-4)
        C,Q=np.array(C),np.array(Q)
        for j,mt in ((0,g),(1,pu),(2,wa)): strands(f'l{j}',C[gl==j],Q[gl==j],mt,nseg=10); velocity(D.meshes[f'l{j}'],np.repeat((lv*dT)[gl==j],280,0))
        he.shape(t,.055+.20*math.exp(-t*2.2),axis=(math.sin(t*1.1),.2,1),st=1+.07*math.sin(t*7.),f=2.1)
    return upd
if __name__=='__main__': run('p12b',build)
