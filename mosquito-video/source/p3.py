"""Shot 3: the soft sheath peels back and six needles fan out, one after the other."""
from cells import *
N=66; T0=[float(x) for x in os.environ.get('T3','.52,.64,.76,.88,1.00,1.12').split(',')]
TZ,TN,TH_=.70,13,.13
def sty(kind,L=5.4,n=260,m=16):
    """one needle along -z, tip at z=-L. 0 labrum (drinking tube, slanted tip), 1 spit needle, 2-3 spreaders, 4-5 saws"""
    if kind==4: n,m=900,24
    u=np.linspace(0,1,n); th=np.linspace(0,2*np.pi,m,endpoint=False); U,T=np.meshgrid(u,th,indexing='ij'); w0={0:(.120,.120),1:(.085,.040),2:(.070,.026),4:(.090,.030)}[kind]
    tip={0:np.clip((1-U)/.075,0,1)**.55,1:np.clip((1-U)/.05,0,1)**.6,2:np.where(U>.90,np.sin(np.clip((1-U)/.10,0,1)*np.pi*.62)**.7*1.45,1),4:np.clip((1-U)/.09,0,1)**.7}[kind]; x=np.cos(T)*w0[0]*tip; y=np.sin(T)*w0[1]*np.maximum(tip,.05)
    z=-U*L
    if kind==0: z=z+np.where(U>.86,(U-.86)/.14*(np.cos(T)*.36+.05),0); g=np.exp(-((T-np.pi*1.5)/.35)**2); y=y+g*.075*(U>.05)
    if kind==4: zz=(U-TZ)/(.985-TZ); tooth=((zz*TN)%1.)*((zz>0)&(zz<.95)); k=np.clip((np.cos(T)-.55)/.45,0,1)**1.3; x=x+TH_*1.25*tooth**1.15*(1-.35*zz)*k; y=y*(1-.75*tooth*(np.cos(T)>.5))
    x=x+.014*np.sin(U*26+kind); P=np.stack([x,y,z],-1).reshape(-1,3); i=np.arange(n*m).reshape(n,m); a,b=i[:-1],i[1:]; F=np.stack([a,np.roll(a,-1,1),np.roll(b,-1,1),b],-1).reshape(-1,4); return P,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
SP=[(0.,0.,0),(-.10,-.30,1),(.24,.20,2),(-.30,.17,2),(.43,-.10,4),(-.48,-.12,4)]        # angle x, angle y, kind
def mats():
    a=mat_needle('n0',(.50,.15,.02),(.85,.36,.06),.10,.45); b=mat_needle('n1',(.04,.30,.05),(.16,.62,.10),.10,.50); c=mat_needle('n2',(.45,.16,.05),(.82,.40,.14),.15,.30); d=mat_needle('n4',(.36,.34,.36),(.72,.70,.72),.17,.0,.95); 
    for m in (a,b,c,d):
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED': [m.node_tree.links.remove(l) for l in list(n.inputs['Emission Strength'].links)]; n.inputs['Emission Strength'].default_value=.05
    return {0:a,1:b,2:c,4:d}
def build(s):
    env('sunset',.55,rot=float(os.environ.get('ER3','4.7')),sat=1.6,tint=(1.25,.55,1.35),ex=.10); M_=mats(); hub=D.objects.new('hub',None); link(hub); hub.location=(0,0,2.45); sk=Skin2(n=460,ext=13.,pw=1.6,tone=(.72,.50,.62)); sk.o.location=(0,1.5,-3.62); sk.hairs(k=60,free=1.4,L=(.6,1.6)).parent=sk.o; c=cam(31,1.3); r=np.random.default_rng(3); N_=[]
    light('AREA',(-4,-5,3),520,(1,.62,.86),1.3,look=(0,0,0)); light('AREA',(4.5,-1.5,2),620,(1,.72,.35),1.2,look=(0,0,-.4)); light('AREA',(1,5,2),700,(.55,.45,1),1.7,look=(0,0,0)); light('AREA',(-3,-3,-3),120,(.4,.6,1),1.5,look=(0,0,-1.4))
    for k,(ax,ay,kd) in enumerate(SP): P,F=sty(kd); me=D.meshes.new(f'st{k}'); fast_mesh(me,P,F); me.materials.append(M_[kd]); o=inst(me,f'st{k}',hub); N_.append(o)
    ch=mat_chitin(); sc=mat_scale(); ns=2600; su,sth=np.sort(r.uniform(.0,.985,ns)),r.uniform(-1,1,ns); sL=.26*r.uniform(.8,1.2,ns); sl=r.uniform(.14,.34,ns); sC=np.where((np.abs(su-.45)<.10)[:,None],GOLD*1.2,DARK*(1.1+r.random((ns,1)))); sme=D.meshes.new('ssc'); fast_mesh(sme,np.zeros((ns*8,3)),scale_faces(ns)); sme.materials.append(sc); colattr(sme,np.repeat(sC,8,0)*np.tile(np.repeat([.42,.88,1.08,1.2],2),ns)[:,None]); link(D.objects.new('ssc',sme)); gm=D.meshes.new('gut'); gm.materials.append(ch); link(D.objects.new('gut',gm)); lo=ico('lob3',princ('lobm3',(.20,.10,.05),.35,coat=.6,sss=.3,sss_s=.05,bump=.6,bscale=14),5); LO=[inst(lo,'lob3') for _ in (0,1)]
    def gutter(op):
        """open channel that bends away behind the needles; op 0..1"""
        n,m=90,30; u=np.linspace(0,1,n); an=1.95*op*u**1.5; L=5.5; dz=np.cos(an)*L/(n-1); dy=np.sin(an)*L/(n-1); C=np.stack([0*u,.02+np.r_[0,np.cumsum(dy)[:-1]]+.10*op*u,2.45-np.r_[0,np.cumsum(dz)[:-1]]],1); T=nrm(np.gradient(C,axis=0)); Y=np.cross(T,[1.,0,0]); Y*=np.sign((Y@np.array([0,1.,.0001]))[:,None]+1e-9) if False else 1; half=np.pi*(1-.38*op*np.clip(u*3,0,1)); return u,C,T,Y,half
    s.cycles.transparent_max_bounces=8
    def sheath(op):
        u,C,T,Y,half=gutter(op); n=len(u); m=34; a=np.linspace(-1,1,m); R=np.interp(u,[0,.85,.96,1],[.27,.215,.20,.16]); V=[]
        for rr in (R,R*.72): th=a[None]*half[:,None]; V.append(C[:,None]-Y[:,None]*0+(np.sin(th)*rr[:,None])[...,None]*np.array([1.,0,0])+(np.cos(th)*rr[:,None])[...,None]*(-Y[:,None]*SG))
        V=np.stack(V,2); i=np.arange(n*m*2).reshape(n,m,2); F=[]
        for k,fl in ((0,1),(1,0)): q=i[...,k]; p=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4); F.append(p if fl else p[:,::-1])
        for e in (0,m-1): F.append(np.stack([i[:-1,e,0],i[:-1,e,1],i[1:,e,1],i[1:,e,0]],-1).reshape(-1,4))
        F=np.concatenate(F); fast_mesh(gm,V.reshape(-1,3),np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); f=lambda A,x: np.stack([np.interp(x,u,A[:,k]) for k in range(3)],-1); th=sth*np.interp(su,u,half); y=-f(Y,su)*SG; Nn=np.sin(th)[:,None]*np.array([1.,0,0])+np.cos(th)[:,None]*y; sme.vertices.foreach_set('co',scale_geo(f(C,su)+Nn*np.interp(su,u,R)[:,None],Nn,f(T,su),sL,sL*.46,sl).astype(np.float32).ravel()); sme.update(); q=Vector(T[-1]).to_track_quat('Z','X')
        for sd,o in zip((1,-1),LO): o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; o.location=C[-1]+T[-1]*.14+np.array([sd*(.12+.16*op),0,0]); o.scale=(.14,.16,.34)
    SG=-1
    def bend(t): return float(ss(.12,.50,t))
    for f in range(-1,N+2):
        t=f/FPS
        for k,o in enumerate(N_): ax,ay,kd=SP[k]; q=max(t-T0[k],0); e=0 if t<T0[k] else 1-math.exp(-q*13)*math.cos(q*34); w=.012*math.sin(t*21+k*2)*e; key(o,f,(0,-.02*k,0),eul=(ay*e*.75+w,-ax*e+w,.5*ax*e))
        ki=sum(math.exp(-(t-a)*14) for a in T0 if t>=a); a=kf(t,(0,-.75),(T0[0],-.25),(2.2,.42)); D_=kf(t,(0,3.9),(.5,5.6),(1.15,6.1),(2.2,5.0)); cz=kf(t,(0,-2.0),(.55,-.9),(2.2,-1.9)); lk=np.array([0,0,kf(t,(0,-1.6),(.55,-.65),(2.2,-1.1))]); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,cz]); sh=shk(t,.02+.05*ki,14); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,.22),(.6,-.05),(2.2,-.16)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-.1); keyv(c.data.dof,'aperture_fstop',f,1.5)
    def upd(f): sheath(max(bend(f/FPS),1e-4))
    return upd
if __name__=='__main__': run('p3',build)
