"""The gut: a wet pink tunnel along any path, a ring-muscle door, the gas bubble (you). Radius is a function of (arc length, angle, time)."""
from cells import *
from mouth import *
from q13 import mat_gas
class Gut:
    def __init__(s,path,s0=0.,s1=None,ns=420,nt_=200,col=((1.,.13,.40),(1.,.30,.10),(.62,.05,.62)),cs=(0,40,80),es=.035,vl=.30,name='gut',hz=((.16,.0,.085),7.,30.)):
        s.p=path; S=np.linspace(s0,s1 or path.L,ns); th=np.linspace(0,2*np.pi,nt_,endpoint=False); s.S,s.T=np.meshgrid(S,th,indexing='ij'); s.A=path.at(s.S); s.N=path.at(s.S,path.N)*np.cos(s.T)[...,None]+path.at(s.S,path.B)*np.sin(s.T)[...,None]; P0=s.A+s.N*2.; s.n1=fbm(P0*.6,4); s.n2=noise(P0*3.); i=np.arange(ns*nt_).reshape(ns,nt_); a,b=i[:-1],i[1:]; F=np.stack([a,b,np.roll(b,-1,1),np.roll(a,-1,1)],-1).reshape(-1,4); s.m=mat_wet(name+'m',bs=3.2,bst=.95,sss=.22,es=es,vl=vl,rough=.26,spk=((.90,.78,.84),(1,.97,.97))); s.me=D.meshes.new(name); fast_mesh(s.me,P0.reshape(-1,3),np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); s.me.materials.append(s.m); s.o=link(D.objects.new(name,s.me))
        if hz: haze(s.m,*hz)
        C=np.stack([np.interp(s.S,cs,[c[k] for c in col]) for k in range(3)],-1); s.C=C*(1+.14*s.n1)[...,None]
    def color(s,C): colattr(s.me,np.clip(C,0,1.2).reshape(-1,3))
    def set(s,R): s.me.vertices.foreach_set('co',(s.A+s.N*np.asarray(R)[...,None]).astype(np.float32).ravel()); s.me.update()
def folds(S,T,t=0.,k=2.,d=.34,w=1.6): sq=.5+.5*np.cos(S*k-t*w); return 1-d*sq**3*(.8+.2*np.cos(T*3))-.05*np.cos(T*3+S*.7)
def door(S,T,S0,c,wide=0.,flut=0.,t=0.,w=1.9):
    """ring muscle at S0: returns a factor and an added part. c 0 open .. 1 shut, flut: loose edge that flaps"""
    g=np.exp(-(np.abs(S-S0)/w)**2.2); k=np.clip(c*g,0,1); ple=np.cos(9*T+.6*np.sin(S*2))*.5+np.cos(5*T+1.)*.22; add=k*(1-k)*ple*1.35+.09*ple*k; e=np.exp(-((S-S0)/.9)**2); add=add+flut*e*(.55*np.sin(5*T+t*15.)+.40*np.sin(3*T-t*21.+1)+.25*np.sin(8*T+t*26.)); return (1-.985*k)*(1+wide*g),add
class Bubble:
    """you: a shiny green gas bubble with a rainbow skin"""
    def __init__(s,name='you',c=(.30,1.,.05),film=430.,body=.16,sub=6,light_=60.):
        s.m=mat_gas(name+'m',c=c,film=film,body=body); s.me=ico(name,s.m,sub); s.V=nrm(np.array([v.co for v in s.me.vertices])); s.o=inst(s.me,name); s.o.rotation_mode='QUATERNION'; s.L=glow('POINT',(0,0,0),light_,(.45,1.,.25),.6); s.pw=light_
    def put(s,f,loc,scale,quat=None,cam=None,pw=None):
        from mathutils import Quaternion as Q; key(s.o,f,loc,scale=scale,quat=quat if quat is not None else Q()); loc=np.asarray(loc,float); r=scale if np.isscalar(scale) else float(np.mean(scale)); d=(np.asarray(cam)-loc) if cam is not None else np.array([0,-1.,0]); key(s.L,f,loc+d/np.linalg.norm(d)*r*1.9+np.array([0,0,r*1.0])); keyv(s.L.data,'energy',f,(s.pw if pw is None else pw)*max(r,.05)**1.4)
    def wob(s,t,a=1.,flat=0.,ax=None,spike=0.):
        V=s.V; w=.045*np.sin(V[:,0]*4+t*8)*np.sin(V[:,2]*3.4-t*7)+.030*np.sin(V[:,1]*6+t*12)+spike*.018*np.sin(V[:,0]*13+t*40)*np.sin(V[:,2]*11-t*31); P=V*(1+w*a)[:,None]
        if flat: h=P@ax; P=P-np.outer(h,ax)*flat+(P-np.outer(h,ax))*flat*.55
        s.me.vertices.foreach_set('co',P.astype(np.float32).ravel()); s.me.update()
class Minis:
    """small gas bubbles that drift with you"""
    def __init__(s,n,c=(.75,1.,.10),film=520.,seed=6,name='mini',size=(-1.35,.5,.07,.5)):
        r=np.random.default_rng(seed); m=mat_gas(name+'m',c=c,film=film,body=.14); me=ico(name,m,4); s.o=[inst(me,name) for _ in range(n)]; s.n=n; s.u=r.random(n); s.a=r.uniform(0,6.28,n); s.q=np.sqrt(r.uniform(.15,.85,n)); s.r=np.exp(r.normal(size[0],size[1],n)).clip(*size[2:]); s.w=r.normal(0,1,n)
    def put(s,f,P,R): 
        for i,o in enumerate(s.o): key(o,f,P[i],scale=float(max(R[i],.001)))
