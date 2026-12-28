"""The germs. You are the lime one with the yellow hard hat. A round, fuzzy, see-through-ish blob with a real mouth, two noodle arms and tiny mirrored sunglasses.
Local space: middle at the origin, height about 2, front is -Y, up is +Z.  put() = keyframes (motion blur), set() = shape of this frame."""
from g4 import *
from people import outline
from lift import box
GC=dict(you=(.34,1.,.02),pink=(1.,.05,.42),blue=(.03,.50,1.),orange=(1.,.36,.01),violet=(.52,.10,1.),red=(1.,.06,.05),teal=(.0,.85,.70))
def mat_hat(name='hat',c=(1.,.66,.01)): return D.materials.get(name) or princ(name,c,.16,coat=1.,spec=.6,bump=.03,bscale=5)
_hat={}
def hat_me(name='hat',c=(1.,.66,.01)):
    """hard hat with ridge and brim, radius about 1"""
    if name in _hat: return _hat[name]
    def f(P):
        x,y,z=P[...,0],P[...,1],P[...,2]; sh=ell_(P,(0,0,0),(.98,1.08,.86)); sh=np.maximum(sh,-z); hollow=ell_(P,(0,0,-.05),(.88,.98,.76)); sh=np.maximum(sh,-hollow); rd=np.maximum(ell_(P,(0,0,.03),(1.02,1.14,.95)),np.abs(x)-.13); rd=np.maximum(rd,-z); sh=smin(sh,np.maximum(rd,-hollow),.05)
        for sx in (-1,1): r2=np.maximum(ell_(P,(0,0,.0),(1.0,1.09,.905)),np.abs(x-sx*.42)-.06); sh=smin(sh,np.maximum(np.maximum(r2,-z),-hollow),.04)
        fr=np.clip(-y,0,2); br=np.maximum(np.hypot(x/(1.16+.02*fr),(y+.12)/(1.36))-1,np.abs(z-.0-.05*(1-fr))-.045); br=np.maximum(br,-(hollow)); return smin(sh,br,.06)
    f_=f'{HERE}/tex/hat8.npz'
    if not os.path.exists(f_): V,F=polygonize(f,(-1.4,-1.75,-.25),(1.4,1.5,1.15),.032); np.savez(f'{f_}.{os.getpid()}.npz',V=V,F=F); os.replace(f'{f_}.{os.getpid()}.npz',f_)
    d=np.load(f_); me=D.meshes.new(name); fast_mesh(me,np.asarray(d['V'],float),d['F']); me.materials.append(mat_hat(name,c)); _hat[name]=me; return me
def ell_(P,c,r): q=(P-np.asarray(c))/np.asarray(r); k0=np.linalg.norm(q,axis=-1); k1=np.linalg.norm(q/np.asarray(r),axis=-1)+1e-9; return k0*(k0-1)/k1
def mat_germ(name,c):
    m=mat_bug(name,c); t=NT.__new__(NT); nt=m.node_tree; p=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='mo'
    for sock,to in (('Base Color',(.22,.004,.02,1)),('Emission Color',(.05,.0,.004,1))):
        l=p.inputs[sock].links[0]; src=l.from_socket; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(a.outputs['Fac'],mx.inputs[0]); nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=to; nt.links.new(mx.outputs[2],p.inputs[sock])
    return m
class Germ:
    def __init__(s,kind='you',sub=6,nf=420,hat=True,hatc=(1.,.66,.01),shape='round',lens=((1.,.62,.05),(1.,.20,.15),(.55,.05,.60),(.10,.10,.75)),frame=(.015,.015,.02),glasses=True,seed=0,two=.0):
        s.k=kind; c=GC[kind]; s.g=link(D.objects.new('GE_'+kind,None)); s.g.rotation_mode='QUATERNION'; s.me=ico('gb_'+kind,mat_germ('gm_'+kind,c),sub); s.V=nrm(np.array([v.co for v in s.me.vertices])); s.o=inst(s.me,'gb_'+kind,s.g); at=s.me.attributes.new('mo','FLOAT','POINT'); r=np.random.default_rng(seed+len(kind)); F=fib(nf)+r.normal(0,.05,(nf,3)); s.F=nrm(F); s.fl=r.uniform(.10,.24,nf); s.fp=r.uniform(0,6.28,nf); s.ph=r.uniform(0,6.28); s.two=two
        s.fm=princ('gf_'+kind,tuple(min(1,q*.55+.45) for q in c),.3,coat=.6,emis=c,es=.45); s.am=mat_bug('ga_'+kind,c); s.hat=None; s.gl=None
        if hat: s.hat=inst(hat_me('hat' if hatc==(1.,.66,.01) else 'hat'+kind,hatc),'hat_'+kind,s.g)
        if glasses:
            s.gl=link(D.objects.new('gg_'+kind,None)); s.gl.parent=s.g; from people import glasses as mk; s.gsh=shape
            x0,z0=outline(shape); xc=float(x0.mean()); zc=float(z0.mean()); k=.27; X,Z=(x0-xc)*k,(z0-zc)*k; sx=.40; lm=D.materials.new('gl_'+kind); t=NT(lm); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; I['Metallic'].default_value=1.; I['Roughness'].default_value=.04; I['Coat Weight'].default_value=1.; g=t.n('ShaderNodeTexCoord'); q=t.n('ShaderNodeSeparateXYZ'); t.l(g.outputs['Object'],q.inputs[0]); t.l(t.ramp(t.math('ADD',.5,t.math('MULTIPLY',q.outputs[2],1.3)),list(zip((0.,.35,.7,1.),lens))).outputs[0],I['Base Color']); t.l(p.outputs[0],t.out.inputs[0]); n=len(X); VV=[];FF=[]; yy=lambda x: .10*np.abs(x)**1.8*2.2
            for sd in (1,-1):
                b=len(VV)
                for j in range(6): r_=1-j/6; VV+=[(sd*(sx+a*r_),float(yy(sx+a*r_))-.05*(1-r_*r_),e*r_) for a,e in zip(X,Z)]
                VV.append((sd*sx,float(yy(sx))-.05,0.))
                for j in range(5):
                    for i in range(n): q_=(b+j*n+i,b+j*n+(i+1)%n,b+(j+1)*n+(i+1)%n,b+(j+1)*n+i); FF.append(q_ if sd<0 else q_[::-1])
                for i in range(n): q_=(b+5*n+i,b+5*n+(i+1)%n,b+6*n); FF.append(q_ if sd<0 else q_[::-1])
            me=D.meshes.new('gl_'+kind); me.from_pydata([tuple(map(float,v)) for v in VV],[],FF); me.materials.append(lm); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=link(D.objects.new('gl_'+kind,me)); o.parent=s.gl; fm=princ('gr_'+kind,frame,.15,coat=1.); C=[]
            for sd in (1,-1): x,z=np.r_[X,X[:2]]+sx,np.r_[Z,Z[:2]]; C.append(np.stack([sd*x,yy(x),z],-1))
            strands('gr_'+kind,np.array(C),np.full((2,n+2),.036),fm,nseg=10).parent=s.gl; u=np.linspace(0,1,10); C=[np.stack([(-.5+u)*.16,0*u-.02-.03*np.sin(np.pi*u),.05+.03*np.sin(np.pi*u)],-1)]
            for sd in (1,-1): C.append(np.stack([sd*(sx+.36+.22*u**.6),yy(sx+.36)+.75*u,.05-.03*u],-1))
            strands('gt_'+kind,np.array(C),np.full((3,10),.032),fm,nseg=8).parent=s.gl
    def body(s,V,t,sq=0.,mo=0.,inf=0.,lean=0.,wob=1.,wide=0.):
        """sq + flat / - tall; mo mouth 0..1; inf swelling; lean: tip the top sideways; wide: grin"""
        x,y,z=V.T; r=1+.03*wob*np.sin(x*3.1+t*6.1+s.ph)*np.sin(z*3.7-t*5.3+s.ph)+.025*wob*np.sin(y*5+t*7.7); P=V*r[:,None]*np.array([.90,.84,1.]); P[:,:2]*=(1-.16*s.two*np.exp(-(z/.28)**2))[:,None]*(1+.10*np.clip(-z,0,1))[:,None]; P[:,2]=np.where(P[:,2]<-.80,-.80+(P[:,2]+.80)*.35,P[:,2]); P[:,:2]*=1+.24*sq; P[:,2]=(P[:,2]+.87)*(1-.30*sq)-.87; P*=1+inf
        wx=.24+.10*wide; dz=(z+.34+.05*mo-.55*wide*x*x)/(.055+.26*mo); e=np.sqrt((x/wx)**2+dz**2); k=ss(1.12,.72,e)*(y<0); P[:,1]+=k*(.10+.42*min(1,mo*1.6)); lp=np.exp(-((e-1.18)/.20)**2)*(y<0); P[:,1]-=.055*lp; P[:,0]+=lean*(P[:,2]+.87)*.6; s._k=k; return P
    def put(s,f,loc,quat=None,eul=None,scale=1.):
        from mathutils import Euler,Quaternion
        q=quat if quat is not None else Euler(eul or (0,0,0)).to_quaternion(); key(s.g,f,loc,quat=q,scale=scale)
    def set(s,t,sq=0.,mo=0.,inf=0.,lean=0.,wob=1.,wide=0.,hands=None,hat=(0,0,0),haz=0.,gl=0.,hatr=None,arms=.075):
        """hands: two local target points (left = -x). hat: offset of the hat, haz: height of the hat above the head (blown off), gl: glasses slip"""
        P=s.body(s.V,t,sq,mo,inf,lean,wob,wide); s.me.vertices.foreach_set('co',P.astype(np.float32).ravel()); s.me.attributes['mo'].data.foreach_set('value',s._k.astype(np.float32)); s.me.update(); T=.10*lean
        B=s.body(s.F,t,sq,mo,inf,lean,wob,wide); keep=s._k<.15; u=np.linspace(0,1,5); n=nrm(s.F*[1,1,.9]); w=np.stack([np.sin(t*8+s.fp),np.cos(t*7+s.fp*2),np.sin(t*6+s.fp*3)],1)*.30; C=B[:,None]+(n[:,None]*u[None,:,None]+w[:,None]*u[None,:,None]**2+np.array([0,0,-.25])*u[None,:,None]**2)*(s.fl*keep)[:,None,None]; hz=(B[:,2]>.52*(1-.3*sq)) if s.hat and haz<.25 else np.zeros(len(B),bool); ge=(np.abs(B[:,2]-.22*(1-.3*sq))<.36)&(B[:,1]<-.3)&(np.abs(B[:,0])<.85) if s.gl else np.zeros(len(B),bool); R=.017*(1-.65*u)[None]*np.ones((len(C),1)); R[hz|ge|~keep]=1e-5; o=strands('gf_'+s.k,C,R,s.fm,nseg=4); o.parent=s.g
        top=s.body(np.array([[0,0,1.],[0,-1.,.15],[.98,-.05,-.02],[-.98,-.05,-.02]]),t,sq,0,inf,lean,wob,wide); A=[]; hands=hands if hands is not None else ((-1.35,-.35,-.30+.10*math.sin(t*7+s.ph)),(1.35,-.35,-.30+.10*math.sin(t*7+s.ph+2)))
        if s.hat: s.hat.location=tuple(top[0]+np.array([0,.03,-.35*(1-.3*sq)*(1+inf)+haz])+np.asarray(hat,float)); s.hat.scale=(.86*(1+.22*sq)*(1+inf*.6),)*2+(.86*(1+inf*.6),); s.hat.rotation_euler=hatr or (.10,lean*.5,0)
        if s.gl: s.gl.location=tuple(top[1]+np.array([0,-.055,-.02-gl])); s.gl.rotation_euler=(-.10+gl*.6,lean*.5,0); s.gl.scale=(.92+.8*inf+.12*sq,)*3
        v=np.linspace(0,1,14)
        for j,h in enumerate(hands): a=top[3-j]*.93; h=np.asarray(h,float); mid=(a+h)/2+np.array([(-1,1)[j]*.30,.05,-.22+.04*math.sin(t*9+j)]); A.append((1-v)[:,None]**2*a+2*(v*(1-v))[:,None]*mid+v[:,None]**2*h)
        s.A=A; o=strands('garm_'+s.k,np.array(A),arms*(1.15-.45*v)[None]*np.ones((2,1)),s.am,nseg=12,carry=True); o.parent=s.g; H=[]
        for j,a in enumerate(A):
            d=nrm((a[-1]-a[-3])[None])[0]; x=nrm(np.cross(d,[.2,1,.3])[None])[0]
            for k in (-1,0,1): e=nrm((d+x*k*.75)[None])[0]; H.append(a[-1]+e*np.linspace(-.02,.20,5)[:,None])
        o=strands('gha_'+s.k,np.array(H),arms*np.array([.78,.80,.78,.72,.45])[None]*np.ones((6,1)),s.am,nseg=10,carry=True); o.parent=s.g
if __name__=='__main__':
    def build(s):
        from mosq import env
        env('interior',.6,rot=1.,sat=1.2); K=['you','pink','blue','orange']; G=[Germ('you'),Germ('pink',shape='cat',frame=(.95,.95,.95),hatc=(.95,.95,.97)),Germ('blue',hat=False,shape='square',lens=((1,.9,.2),(1,.5,.1),(1,.1,.2),(.5,0,.4))),Germ('orange',shape='avi',two=1.,hatc=(.9,.05,.05))]; light('AREA',(-4,-6,5),420,(1,.95,.86),2,look=(0,0,0)); light('AREA',(5,-3,2),260,(.5,.7,1),2,look=(0,0,0)); light('AREA',(0,6,5),420,(1,.4,.6),2,look=(0,0,0)); fl=box('fl',princ('flm',(.95,.92,.86),.25,coat=1),(-20,-20,-1),(20,20,-.86)); c=cam(45,2.8)
        for i,g in enumerate(G):
            for f in range(-1,4): g.put(f,((i%2-.5)*2.9,(i//2)*2.6,(i//2)*.9),eul=(0,0,(i%2-.5)*-.4))
        for f in range(-1,4): key(c,f,(0,-9.5,1.6),look=(0,0,.25)); keyv(c.data.dof,'focus_distance',f,8.6)
        def upd(f):
            t=f/30+.3; G[0].set(t,mo=(.0,.8)[f%2],wide=.6*(f==0),hands=((-1.2,-.6,.8),(1.25,-.5,.9)) if f==1 else None,haz=.5*(f==1)); G[1].set(t,sq=.5*f,mo=.5); G[2].set(t,mo=1.,sq=-.6*f); G[3].set(t,lean=.3,wide=.8)
            s.render.use_motion_blur=False
        return upd
    run('germ',build)
