"""tiny blood vessels in the roof of the mouth: a web of soft red tubes with cells running through them, and frost"""
from mouth import *
from cells import *
def mat_tube(name='tubm',es=.55,rough=.22):
    """wet tube, colour from the vertices, lit from inside at the edges"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; a=t.n('ShaderNodeAttribute',attribute_name='Col'); t.l(a.outputs['Color'],I['Base Color']); I['Roughness'].default_value=rough; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.04; I['Subsurface Weight'].default_value=.3; I['Subsurface Radius'].default_value=(1,.3,.25); I['Subsurface Scale'].default_value=.12; lw=t.n('ShaderNodeLayerWeight',_Blend=.35); g=t.n('ShaderNodeAttribute',attribute_name='Glo'); t.l(a.outputs['Color'],I['Emission Color']); t.l(t.math('ADD',t.math('MULTIPLY',g.outputs['Fac'],1.),t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],1.8),es)),I['Emission Strength']); tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise',_Scale=5.,_Detail=4.); t.l(tc.outputs['Object'],n.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.35,_Distance=.06); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(b.outputs[0],I['Coat Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
class Net:
    """random web of curved tubes. C centre lines (n,m,3), R radii, S length along the tube"""
    def __init__(s,seed=3,box=((-7,-7,-6),(7,9,6)),d=2.5,k=3,m=26,big=((( -8,2,-1.0),(-3,2.6,.4),(1.0,2.0,-.2),(5,3.0,.9),(9,2.4,.2)),),mat=None,nseg=16,r0=(.13,.30)):
        r=np.random.default_rng(seed); lo,hi=np.array(box[0],float),np.array(box[1],float); P=[]
        for _ in range(6000):
            q=r.uniform(lo,hi)
            if all(np.linalg.norm(q-p)>d for p in P): P.append(q)
        P=np.array(P); T=cKDTree(P); E=set()
        for i,p in enumerate(P):
            _,j=T.query(p,k+1)
            for a in j[1:]: E.add((min(i,a),max(i,a)))
        E=np.array(sorted(E)); u=np.linspace(0,1,m); C=[]; R=[]; rad=r.uniform(*r0,len(P))
        for a,b in E: L=np.linalg.norm(P[b]-P[a]); n1,n2=r.normal(0,.30*L,3),r.normal(0,.30*L,3); C.append(P[a]*(1-u)[:,None]+P[b]*u[:,None]+n1*np.sin(u*np.pi)[:,None]+n2*(np.sin(2*u*np.pi)*.45)[:,None]); rr=rad[a]*(1-ss(0,1,u))+rad[b]*ss(0,1,u); R.append(rr*(1-.18*np.sin(u*np.pi)))
        s.nb=len(big)
        for b in big: C.append(Path(np.array(b,float),m*8).P[::8][:m]); R.append(np.full(m,.62))
        s.C=np.array(C); s.R=np.array(R); s.P=P; s.rad=rad; s.n=len(C); s.m=m; s.k=nseg; s.S=np.concatenate([np.zeros((s.n,1)),np.cumsum(np.linalg.norm(np.diff(s.C,axis=1),axis=-1),axis=1)],1); s.ph=r.uniform(0,9,s.n); s.dr=np.where(r.random(s.n)<.5,1,-1); s.mat=mat or mat_tube(); s.nm=f'net{seed}'
        s.jm=ico('jn'+s.nm,s.mat,3); s.jv=nrm(np.array([v.co for v in s.jm.vertices])); s.jo=D.meshes.new('jo'+s.nm); s.jo.materials.append(s.mat); link(D.objects.new('jo'+s.nm,s.jo)); s.jf=np.array([[v for v in f.vertices] for f in s.jm.polygons])
    def set(s,t,cold=None,shake=0.,shrink=.0,hot=0.,speed=3.,base=(.95,.035,.05),ice=(.10,.45,1.)):
        """cold(P)->0..1 frost front"""
        C=s.C; k=cold(C) if cold else np.zeros(C.shape[:2]); j=shake*k[...,None]*np.sin(t*np.array([71,83,67.])+C@np.array([[2.1,0,1],[0,1.7,1],[1,1,2.]])*2.); R=s.R*(1-shrink*k+hot); C=C+j; o=strands(s.nm,C,R,s.mat,nseg=s.k); x=s.S*1.0-s.dr[:,None]*t*speed*(1-.8*k); blob=np.clip(np.sin(x*4.2+s.ph[:,None])*.5+.5,0,1)**1.5*(.75+.25*np.sin(x*1.3)); c=np.array(base)*(.45+.75*blob[...,None])+np.array([.25,.10,.03])*(blob[...,None]**3); ci=np.array(ice)*(.55+.55*blob[...,None])+np.array([.25,.30,.0])*(blob[...,None]**3); c=c*(1-k[...,None])+ci*k[...,None]; me=D.meshes[s.nm]; colattr(me,np.repeat(c,s.k,1).reshape(-1,3)); fattr(me,np.repeat(.03+.22*blob,s.k,1),'Glo')
        kp=cold(s.P) if cold else np.zeros(len(s.P)); rp=s.rad*1.16*(1-shrink*kp+hot); jp=shake*kp[:,None]*np.sin(t*np.array([71,83,67.])+s.P*2.); V=(s.P+jp)[:,None]+s.jv[None]*rp[:,None,None]; nv=len(s.jv); 
        if len(s.jo.vertices)==0: fast_mesh(s.jo,V.reshape(-1,3),(s.jf[None]+nv*np.arange(len(s.P))[:,None,None]).reshape(-1,3))
        else: s.jo.vertices.foreach_set('co',V.astype(np.float32).ravel()); s.jo.update()
        c=np.array(base)*.85*(1-kp[:,None])+np.array(ice)*.85*kp[:,None]; colattr(s.jo,np.repeat(c,nv,0)); fattr(s.jo,np.full(len(s.P)*nv,.10),'Glo')
class Spikes:
    """ice needles that grow on given places. P roots, N directions, L lengths, W widths; set(g) growth 0..1 each"""
    def __init__(s,P,Nn,L,W,mat,name='spk',seed=1,ns=6):
        r=np.random.default_rng(seed); s.P,s.N,s.L,s.W=[np.asarray(x,float) for x in (P,nrm(np.asarray(Nn,float)),L,W)]; n=len(s.P); X=nrm(np.cross(s.N,r.normal(0,1,(n,3)))); Y=np.cross(s.N,X); a=np.linspace(0,2*np.pi,ns,endpoint=False); s.X,s.Y,s.a=X,Y,a; s.n=n; s.ns=ns; s.me=D.meshes.new(name); s.me.materials.append(mat); s.o=link(D.objects.new(name,s.me)); s.wb=r.uniform(.75,1.2,(n,ns)); i=np.arange(ns); j=(i+1)%ns; F=np.concatenate([np.stack([i,j,j+ns],1),np.stack([i,j+ns,i+ns],1),np.stack([i+ns,j+ns,0*i+2*ns],1)]); s.F=(F[None]+(2*ns+1)*np.arange(n)[:,None,None]).reshape(-1,3); s.first=True
    def set(s,g,off=None,vel=None):
        g=np.asarray(g,float); L=s.L*g; W=s.W*np.clip(g*1.6,0,1); r0=(np.cos(s.a)[None,:,None]*s.X[:,None]+np.sin(s.a)[None,:,None]*s.Y[:,None])*(s.wb*W[:,None])[...,None]; P=s.P if off is None else s.P+off; A=P[:,None]+r0; B=P[:,None]+r0*.80+(s.N*(L*.72)[:,None])[:,None]; T=(P+s.N*L[:,None])[:,None]; V=np.concatenate([A,B,T],1).reshape(-1,3)
        if s.first: fast_mesh(s.me,V,s.F); s.me.polygons.foreach_set('use_smooth',np.zeros(len(s.F),bool)); s.first=False
        else: s.me.vertices.foreach_set('co',V.astype(np.float32).ravel())
        if vel is not None: velocity(s.me,np.repeat(np.asarray(vel),2*s.ns+1,0))
        s.me.update()
