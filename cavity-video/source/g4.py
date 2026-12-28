"""Shot 4: gut bugs eat the beans, one of them swells up and BURPS a green bubble: that is you."""
from beans import *
E_=lambda k,d: float(os.environ.get(k,d)); N=170; BURP=E_('BURP','2.0')
BC=((1.,.06,.42),(.05,.62,1.),(1.,.62,.02),(.55,.12,1.),(.10,.95,.55),(1.,.25,.08))
def mat_bug(name,c):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; lw=t.n('ShaderNodeLayerWeight',_Blend=.45); tc=t.n('ShaderNodeTexCoord'); v=t.n('ShaderNodeTexVoronoi',_Scale=7.); t.l(tc.outputs['Object'],v.inputs['Vector']); dk=tuple(q*.42 for q in c); lt=tuple(min(1,q*.55+.45) for q in c); t.l(t.ramp(v.outputs['Distance'],[(0.,lt),(.22,c),(.6,dk)]).outputs[0],I['Base Color']); I['Roughness'].default_value=.18; I['Coat Weight'].default_value=1.; I['Coat Roughness'].default_value=.03; I['Subsurface Weight'].default_value=.35; I['Subsurface Radius'].default_value=(.6,.6,.6); I['Subsurface Scale'].default_value=.2; t.l(t.ramp(lw.outputs['Facing'],[(0,tuple(q*.10 for q in c)),(.7,tuple(q*.35 for q in c)),(1,lt)]).outputs[0],I['Emission Color']); I['Emission Strength'].default_value=.55; n=t.n('ShaderNodeTexNoise',_Scale=12.,_Detail=4.); t.l(tc.outputs['Object'],n.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.25,_Distance=.05); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
class Bug:
    """a rod-shaped bacterium: soft body that bends, fuzz all over, whipping tails"""
    def __init__(s,i,c,L=1.0,R=.42,q=5,nf=150,seed=0):
        s.m=mat_bug('bug%d'%i,c); s.i=i; s.L,s.R=L,R; s.me=ico('bug%d'%i,s.m,q); s.V=nrm(np.array([v.co for v in s.me.vertices])); s.o=inst(s.me,'bug%d'%i); r=np.random.default_rng(seed+i); F=nrm(r.normal(0,1,(nf,3))); s.F=F; s.fl=r.uniform(.14,.30,nf); s.fp=r.uniform(0,6.28,nf); s.fm=princ('fz%d'%i,tuple(min(1,q_*.5+.5) for q_ in c),.3,coat=.6,emis=c,es=.35); s.nt=5; s.ta=r.uniform(0,6.28,s.nt); s.tl=r.uniform(1.5,2.3,s.nt)
    def body(s,V,t,sq,inf,mo):
        """sq: chewing squash, inf: swelling, mo: opening at the front tip"""
        P=V*s.R*(1+inf); P[:,0]=V[:,0]*s.R*(1+.6*inf)+np.sign(V[:,0])*s.L*np.minimum(1,np.abs(V[:,0])*3.2)*(1+.12*inf); P[:,1:]*=1+.16*sq+.05*np.sin(P[:,0:1]*5+t*9+s.i); P[:,0]*=1-.13*sq; x=P[:,0]; P[:,2]+=.13*np.sin(x*1.5+t*5+s.i*2)*np.abs(x); P[:,1]+=.10*np.sin(x*1.9+t*4.3+s.i)*x
        if mo: d=np.hypot(V[:,1],V[:,2]); k=np.exp(-(d/.30)**2)*(V[:,0]>0); P[:,0]-=mo*.55*k; e=np.exp(-((d-.42)/.16)**2)*(V[:,0]>0); P[:,0]+=mo*.16*e
        return P
    def set(s,t,M,loc,sc,sq=0.,inf=0.,mo=0.):
        """M 3x3 orientation"""
        s.me.vertices.foreach_set('co',((s.body(s.V.copy(),t,sq,inf,mo)*sc)@M.T+loc).astype(np.float32).ravel()); s.me.update(); B=s.body(s.F.copy(),t,sq,inf,mo); u=np.linspace(0,1,5); n=nrm(s.F*[.5,1,1]); w=np.stack([np.sin(t*8+s.fp),np.cos(t*7+s.fp*2),np.sin(t*6+s.fp*3)],1)*.35; C=B[:,None]+(n[:,None]*u[None,:,None]+w[:,None]*u[None,:,None]**2)*s.fl[:,None,None]; T=np.linspace(0,1,26); tl=[]
        for j in range(s.nt): x=-s.L-s.R*.8-T*s.tl[j]; a=.10+.30*T; tl.append(np.stack([x,.10*math.cos(s.ta[j])+a*np.sin(T*9-t*22+s.ta[j]),.10*math.sin(s.ta[j])+a*np.cos(T*8-t*20+s.ta[j]*2)],1))
        strands('fz%d'%s.i,(C*sc)@M.T+loc,.016*sc*(1-.6*u)[None]*np.ones((len(C),1)),s.fm,nseg=4); strands('tl%d'%s.i,(np.array(tl)*sc)@M.T+loc,.030*sc*(1-.7*T)[None]*np.ones((s.nt,1)),s.fm,nseg=6)
def rot(z,y=0.,x=0.): from mathutils import Euler; return np.array(Euler((x,y,z)).to_matrix())
def build(s):
    world((.06,.01,.05),1.); s.view_settings.exposure=.14; s.cycles.transmission_bounces=5; s.cycles.max_bounces=7; s.cycles.transparent_max_bounces=12; r=np.random.default_rng(7); X,Y,F=grid(300,360,-13,13,-7,20); Z=.35*fbm(np.stack([X*.35,Y*.35,0*X],-1),4)-1.6+.028*(X**2+np.clip(Y-3,0,99)**2); me=D.meshes.new('floor'); fast_mesh(me,np.stack([X,Y,Z],-1).reshape(-1,3),F); me.materials.append(mat_wet('floor',bs=9.,bst=.6,sss=.3,es=.10,vl=.12,spk=((.88,.75,.82),(1,.97,.97)))); link(D.objects.new('floor',me)); colattr(me,(np.array([.95,.10,.32])*(1+.5*fbm(np.stack([X,Y,0*X],-1)*.5,4))[...,None]).reshape(-1,3))
    bm=mat_bean('bm',(.36,.012,.014),(.62,.05,.035)); in_=princ('flesh',(.98,.80,.52),.45,sss=.3); bites=[((.95,-.35,.35),.34),((.55,-.62,.30),.30),((-.50,-.60,.35),.36),((-1.05,-.2,.30),.30),((.05,-.70,-.05),.24)]
    big=inst(bean_me('big',bm,1,6,bites),'big'); big.scale=(3.1,)*3; big.location=(.1,2.2,-.55); big.rotation_euler=(.1,-.08,.12); inn=inst(bean_me('inn',in_,1,5),'inn'); inn.scale=(2.93,)*3; inn.location=big.location; inn.rotation_euler=big.rotation_euler
    for k in range(9): o=inst(bean_me('fb%d'%k,bm,k+3,4),'fb'); a=r.uniform(.4,2.7); q=r.uniform(6,11); o.location=(math.cos(a)*q,1+math.sin(a)*q,-.6); o.scale=(r.uniform(1.2,1.9),)*3; o.rotation_euler=tuple(r.uniform(0,6,3))
    G=[Bug(i,c,q=5 if i else 6,nf=170 if i else 260) for i,c in enumerate(BC)]
    PL=[((-.15,-1.0,.62),rot(-.95,-.25),1.05),((-2.55,-.1,1.05),rot(-.35,.35),.95),((2.45,-.05,1.15),rot(math.pi+.45,.40),.95),((1.2,1.0,2.2),rot(math.pi+1.1,.75),.85),((-1.35,1.2,2.15),rot(-1.3,.75),.85),((2.35,-1.5,-.75),rot(math.pi-.55,-.12),.80)]
    c=cam(26,2.2); glow('AREA',(-5,-6,7),900,(1,.84,.62),3,look=(0,1,0)); glow('AREA',(6,-3,3),600,(.45,.65,1),3,look=(0,1,0)); glow('AREA',(0,9,6),900,(1,.30,.65),3,look=(0,1,0)); Y_=Bubble(light_=80.); K1=light('POINT',(-1.2,1.2,.2),60,(1,.85,.7),.3,parent=c)
    cn=240; ct=r.uniform(-.3,BURP-.1,cn); cs=r.integers(0,6,cn); cv=nrm(r.normal(0,1,(cn,3))+[0,-1.2,1.])*r.uniform(1.4,3.6,cn)[:,None]; cr=r.uniform(.03,.10,cn); crm=princ('crumb',(1.,.72,.38),.5); k2=70; gv=nrm(r.normal(0,.55,(k2,3))+[.1,-1.2,.35])*r.uniform(1.5,7.,k2)[:,None]; gr=np.exp(r.normal(-2.5,.45,k2)).clip(.03,.2); gm=mat_gas('gb',c=(.7,1.,.1),film=500,body=.2)
    tip=lambda i,ex=0.: np.array(PL[i][0])+PL[i][1]@np.array([(1.42+ex)*PL[i][2],0,0])
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-BURP,0); D_=kf(t,(0,9.5),(.5,7.6),(BURP-.4,6.4),(BURP,5.9),(BURP+.25,7.8),(BURP+1.4,7.2),(N/FPS,6.2)); a=kf(t,(0,-.55),(BURP,.12),(N/FPS,.30)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,3.6),(.6,2.1),(BURP,1.4),(N/FPS,1.1))]); lk=np.array([.0,.6,.55]); sh=shk(t,.02+.30*math.exp(-q*6)*(q>0)+.04*float(ss(BURP-.6,BURP,t))*(q==0),12); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.30),(BURP,-.06),(N/FPS,.10)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,20),(BURP-.3,27),(BURP,31),(BURP+.2,20),(N/FPS,23)))
        T0=tip(0,.45); e=1-math.exp(-q*3.2); d=nrm(np.array([cp-T0]))[0]; R=.02+1.12*(1-math.exp(-q*5.))+.07*q; p=T0+d*(.45+1.25*e)+np.array([.0,0,.22*math.sin(q*3)]); Y_.put(f,p,R if q>0 else .001,cam=cp); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-(p if q>.05 else T0))-(R if q>.05 else 0)))
    def upd(f):
        t=f/FPS; q=max(t-BURP,0)
        for i,b in enumerate(G):
            l,M,sc=PL[i]; ch=.5+.5*math.sin(t*(19+2*i)+i*1.9); l=np.array(l)+M@np.array([.16*ch-.05,0,0])
            if i==0: up=float(ss(BURP-.75,BURP-.03,t)); inf=.75*up*(q==0)+ (0 if q==0 else .75*math.exp(-q*9)-.10*math.exp(-q*3)*math.sin(q*30)); b.set(t,M,l+np.array([.05*math.sin(t*55)*up*(q==0),0,0])-M@np.array([.5*math.exp(-q*5)*(q>0),0,0]),sc,sq=ch*(1-up)*(q==0),inf=inf,mo=1.*math.exp(-q*2.5)*(q>0))
            else: j=float(ss(0,.12,q)); hop=math.exp(-q*4)*abs(math.sin(q*9))*(q>0); b.set(t,M,l*1.+np.array([math.copysign(.5,l[0])*(1-math.exp(-q*6))*(q>0),0,.5*hop]),sc,sq=ch*(1-.6*j))
        P=np.zeros((cn,3))+[0,-99,0]
        for i in range(6): k=cs==i; a=t-ct[k]; P[k]=np.where(((a>0)&(a<.7))[:,None],tip(i)+cv[k]*a[:,None]-np.array([0,0,5.])*(a*a)[:,None],[0,-99,0])
        points('crumbs',P,cr,crm); T0=tip(0,.4); P=T0+gv*(1-math.exp(-q*2.4))/2.4 if q>0 else np.zeros((k2,3))+[0,-99,0]; points('gburst',P,gr*min(1,q*9)*(q>0)+1e-5,gm,vel=gv*math.exp(-q*2.4)/FPS*(q>0)); Y_.wob(t,1.+2.5*math.exp(-q*3)*(q>0))
    return upd
if __name__=='__main__': run('g4',build)
