"""Shot 3: SPLAT on the tongue between hundreds of little heat alarms (frames 0..). Shot 5 (from B0): they all go off, a red wave runs over the whole tongue."""
from mouth import *
from hot import *
LND=.16; B0=int(os.environ.get('R3B0','130')); GO=float(os.environ.get('R3GO','.12')); N=int(os.environ.get('R3N','200')); TZ=-2.05
def mat_alarm(name='alm'):
    """little glass dome with a lamp inside; attribute lit 0..1"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; a=t.n('ShaderNodeAttribute',attribute_name='lit').outputs['Fac']; lw=t.n('ShaderNodeLayerWeight',_Blend=.4); I['Base Color'].default_value=(.55,.006,.02,1); I['Roughness'].default_value=.08; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.02; I['Transmission Weight'].default_value=.25; cr=t.ramp(a,[(0,(.8,.0,.02)),(.45,(1.,.0,.0)),(.8,(1.,.025,.0)),(1,(1.,.10,.01))]).outputs[0]; t.l(cr,I['Emission Color']); t.l(t.math('ADD',t.math('MULTIPLY',a,.80),.07),I['Emission Strength']); t.l(p.outputs[0],t.out.inputs[0]); return m
class Alarms:
    def __init__(s,P,R,mat=None,fm=None,nm='al'):
        import bmesh; s.nm=nm
        s.P,s.R=np.asarray(P,float),np.asarray(R,float); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); V=nrm(np.array([v.co for v in bm.verts])); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); s.V=V*np.array([1,1,1.18]); s.m=len(V); n=s.n=len(P); s.az=np.arctan2(V[:,1],V[:,0]); s.me=D.meshes.new('alarm'); fast_mesh(s.me,(s.V[None]*s.R[:,None,None]+s.P[:,None]).reshape(-1,3),(F[None]+s.m*np.arange(n)[:,None,None]).reshape(-1,3)); s.me.materials.append(mat or mat_alarm()); s.o=link(D.objects.new('alarm',s.me)); fattr(s.me,np.zeros(n*s.m),'lit')
        a=np.linspace(0,2*np.pi,25); C=s.P[:,None]+np.stack([np.cos(a),np.sin(a),0*a-.30],1)[None]*(s.R*1.02)[:,None,None]; s.C=C; s.cm=fm or princ('alc',(.98,.62,.10),.22,coat=1,metallic=.65,emis=(1,.5,.1),es=.05); s.ring()
    def ring(s,dz=0.): strands(s.nm+'ring',s.C+np.array([0,0,1.])*np.reshape(dz,(-1,1,1)),np.repeat((s.R*.24)[:,None],25,1),s.cm,nseg=8,cap=False)
    def set(s,lit,t,dz=0.,spin=5.):
        dz=np.broadcast_to(dz,(s.n,)); V=s.V[None]*s.R[:,None,None]+s.P[:,None]; V[...,2]+=dz[:,None]; s.me.vertices.foreach_set('co',V.astype(np.float32).ravel()); b=.45+.55*np.clip(np.cos(s.az[None]-t*2*math.pi*1.25-np.arange(s.n)[:,None]*1.7),0,1)**2; fattr(s.me,(np.asarray(lit)[:,None]*b).ravel(),'lit'); s.me.update(); s.ring(dz)
def dent(x,y,z,t,u,hp=(0,0),k=1.): d=np.hypot(x-hp[0],y-hp[1]); l=max(t-LND,0); return z+TZ-.24*k*np.exp(-(d/.50)**2)*(t>LND-.02)+k*.15*math.exp(-l*5)*np.sin(d*5-l*26)*np.exp(-d*.7)*(t>LND)
def stage(s,seed=12):
    env('sunset',1.15,rot=1.8,sat=1.55,ex=.10); s.cycles.transmission_bounces=4; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(seed); Palate(n=300); teeth(); cavity(1.1); lips(1.15); tg=Tongue(nx=330,ny=470,pap=1.5,dens=.125); lo=teeth(z=-2.6,sg=-1,name='tl',h=.85); return r,tg
def alarms(r,tg,n=170):
    P=[]
    while len(P)<n:
        q=np.array([r.uniform(-2.3,2.3),r.uniform(-4.6,2.3)])
        if np.hypot(*q)<.62 or any(np.hypot(*(q-p))<.30 for p in P): continue
        P.append(q)
    P=np.array(P); i=cKDTree(np.c_[tg.x.ravel(),tg.y.ravel()]).query(P)[1]; z=tg.z0.ravel()[i]+TZ; return Alarms(np.c_[P,z+.05],r.uniform(.085,.125,n))
def build(s):
    r,tg=stage(s); al=alarms(r,tg); h=Juice(light_=4.); c=cam(20,2.2); ML=light('AREA',(0,6.4,.6),620,(1,.86,.70),1.6,look=(0,-1,-2.2)); KA=light('AREA',(-2.2,-3.4,.2),60,(1,.70,.60),1.4,look=(.2,.6,-2.2)); KB=light('AREA',(2.6,-1.4,.1),70,(.80,.62,1),1.2,look=(-.2,.6,-2.2)); RD=[glow('POINT',(x,y,-.3),0,(1,.05,.015),.9) for x,y in ((-1.4,-1.6),(1.4,.4),(0,2.),(0,-3.4))]
    z0=float(tg.z0.ravel()[np.argmin(np.hypot(tg.x,tg.y).ravel())])+TZ; S0=np.array([0,0,z0]); n=420; a=r.uniform(0,6.283,n); v0=np.stack([np.cos(a)*r.uniform(1.6,6.2,n),np.sin(a)*r.uniform(1.6,6.2,n),r.uniform(1.2,6.0,n)],1); r0=np.exp(r.normal(-3.25,.55,n)).clip(.014,.13); SD=Drops(n,h.m); rad=np.hypot(al.P[:,0],al.P[:,1]); jit=r.uniform(0,.10,al.n); bk=r.uniform(0,6.28,al.n)
    TT=cKDTree(np.c_[tg.x.ravel(),tg.y.ravel()]); zt=lambda x,y: float(tg.z0.ravel()[TT.query([x,y])[1]])+TZ
    def hero(t):
        if t<LND: u=t/LND; return S0+np.array([.5*(1-u),1.9*(1-u),.24+2.0*(1-u)**1.2])
        q=t-LND; return S0+np.array([0,0,.20+.20*abs(math.sin(q*9))*math.exp(-q*4.5)])
    CPS=[]; HPS=[]; TL=light('AREA',(0,1.0,.45),26,(1,.92,.80),1.3,look=(0,4.2,-.9)); TL.data.spread=1.15
    for f in range(-1,N+2):
        t=f/FPS; A=f<B0-1; hp=hero(t if A else 9.)
        if A: q=max(t-LND,0); w=(B0/FPS); az=kf(t,(0,.55),(.7,.12),(w,-.42)); D_=kf(t,(0,2.6),(LND,2.1),(.75,2.5),(w,1.75)); cp=np.array([math.sin(az)*D_,-math.cos(az)*D_,kf(t,(0,-.50),(LND,-.60),(.8,-.38),(w,-.62))]); lk=S0+np.array([0,.35,kf(t,(0,.5),(LND,.15),(w,.22))]); sh=shk(t,.010+.20*math.exp(-q*8)*(t>=LND),13); le=20; rl=kf(t,(0,.30),(.5,-.06),(w,.06))
        else: u=t-B0/FPS; q=max(u-GO,0); az=kf(u,(0,-.30),(2.2,.55)); D_=kf(u,(0,1.7),(GO,1.6),(GO+.35,2.7),(2.2,3.1)); cp=np.array([math.sin(az)*D_,-math.cos(az)*D_+.3,kf(u,(0,-1.0),(GO,-1.0),(GO+.4,.12),(2.2,.30))]); lk=S0+np.array([0,.45,.1]); sh=shk(t,.012+.16*math.exp(-q*5)*(q>0)+.035*(q>0),14); le=kf(u,(0,20),(GO+.3,17),(2.2,18)); rl=kf(u,(0,.05),(2.2,-.16))
        cp[2]=max(cp[2],zt(cp[0],cp[1])+.46); CPS.append(cp.copy()); HPS.append(hp.copy()); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-hp))-.12); keyv(c.data.dof,'aperture_fstop',f,2.4 if A else 3.2); h.put(f,hp,.34,cam=cp)
        q=0 if A else max(t-B0/FPS-GO,0)
        for i,L in enumerate(RD): keyv(L.data,'energy',f,(38*float(ss(.04+.05*i,.2+.05*i,q))*(.86+.14*math.sin(t*2*math.pi*1.25+i*1.6)))*(q>0))
        dk=1-.62*float(ss(0,.3,q)); keyv(TL.data,'energy',f,26*dk); keyv(ML.data,'energy',f,620*(1-.72*float(ss(0,.35,q)))); keyv(KA.data,'energy',f,60*dk); keyv(KB.data,'energy',f,70*dk)
    nearc=cKDTree(np.array(CPS)).query(al.P)[0]
    for i0 in range(int(LND*30)+3,len(CPS),5):      # nothing may stand between the camera and the hero
        if B0-4<i0<B0+3: continue
        a_,b_=CPS[i0],HPS[i0]; d_=b_-a_; u_=np.clip(((al.P-a_)@d_)/(d_@d_),0,1); g_=np.linalg.norm(al.P-(a_+u_[:,None]*d_),axis=1); nearc=np.where((u_>.05)&(u_<.93)&(g_<.33*(.25+.75*u_)),0.,nearc)
    al.R*=np.where(nearc<.42,.02,1.); al.C=al.P[:,None]+(al.C-al.P[:,None])*np.where(nearc<.42,.02,1.)[:,None,None]
    n1=fbm(np.stack([tg.x,tg.y,0*tg.x],-1)*2.,3)
    def upd(f):
        t=f/FPS; A=f<B0; q=0 if A else max(t-B0/FPS-GO,0); tt=t if A else 9.; l=max(tt-LND,0); fl=.75*math.exp(-l*6)*math.cos(l*26)*(tt>=LND)+.16*(tt>=LND); h.shape(t,wob=.08+.10*math.exp(-l*3),sq=.5*(tt<LND),ax=(-.25,-.9,-.95),flat=fl if tt>=LND else 0)
        Rw=q*9.5; front=np.exp(-((np.hypot(tg.x,tg.y)-Rw)/.45)**2)*(q>0)*math.exp(-q*1.2); tg.set(lambda x,y,z:dent(x,y,z,tt,0)+.13*front); mix=np.clip(.55*ss(Rw+.3,Rw-.5,np.hypot(tg.x,tg.y)+.3*n1),0,1)*(q>0); tg.col(mix,(1.,.05,.015))
        dz=-.0*rad+dent(al.P[:,0],al.P[:,1],0*rad,tt,0)-TZ; idle=.16*np.clip(np.sin(t*2.6+bk),0,1)**6
        lit=np.where(rad+jit*3<Rw,1.,0.)*(q>0)+idle*(q<=0); al.set(lit,t,dz+.10*np.exp(-((rad-Rw)/.4)**2)*(q>0)+.05*np.abs(np.sin(t*9+bk))*(rad<Rw)*(q>0)); s.frame_set(f); cp=np.array(c.location)
        P=S0+np.array([0,0,.06])+v0*l-np.array([0,0,9.])*l*l; on=(tt>=LND)&(l<1.3); gz=z0-.5+.0*l; P[:,2]=np.maximum(P[:,2],np.interp(np.hypot(P[:,0],P[:,1]),[0,2.6],[z0+.03,z0-.55])); SD.set(P,r0*on*(np.linalg.norm(P-cp,axis=1)>.45)*np.clip(1.6-l*1.4,0,1)+1e-5,(v0-np.array([0,0,18.])*l)*on*(P[:,2]>z0-.45)[:,None])
    return upd
if __name__=='__main__': run('r3',build)
