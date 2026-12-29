"""Inside a hiccup: the breath of air (you), the person who hiccups, soda, steel gates, a small city"""
from hot import *
import hot as _h, r8, nose, head2, q1, inspect
from brain import backdrop,bolts,mat_nerve,sausage
from r11 import glass,lathe
B_=((-5.4,-2.0,-7.6),(5.4,5.6,6.6)); ENV=lambda k,d:float(os.environ.get(k,str(d)))
_s=inspect.getsource(_h.mat_juice).replace('def mat_juice','def mat_air').replace("(1,.62,.25,1)","(.72,.95,1,1)").replace("(1.,(1.,.34,.05))","(1.,(.30,.92,1.))").replace("(.62,.50,.4,1)","(.45,.62,.75,1)").replace("(1,.75,.45,1)","(.7,.9,1,1)"); exec(_s)
class Air(Juice):
    """YOU: a wobbling ball of glowing air with little gusts running around it"""
    def __init__(s,light_=5.,sub=6,gust=1.):
        super().__init__('you',light_,sub,mat_air('airm',c=(.03,.60,1.),core=(.62,.96,1.),rim=(.0,.16,.95),body=.78,es=.50,rs=.55),glowc=(.25,.75,1.))
        for n in D.materials['youbm'].node_tree.nodes:
            if n.type=='EMISSION': n.inputs[0].default_value=(.85,.98,1.,1)
        s.gm=emit('gust',(.70,.95,1.),1.25); s.g=gust; s.r=np.random.default_rng(4); k=11; s.ax=nrm(s.r.normal(0,1,(k,3))); s.p0=s.r.uniform(0,6.28,k); s.R=s.r.uniform(1.12,1.55,k); s.w=s.r.uniform(5,9,k)*s.r.choice([-1,1],k); s.blow(0.)
    def blow(s,t,tail=0.,d=(0,0,1)):
        """gusts; tail stretches them behind the ball in direction d (local)"""
        C=[];Q=[]; u=np.linspace(0,1,26)
        for i in range(len(s.ax)):
            a=s.ax[i]; x=nrm(np.cross(a,[.3,.2,1.])[None])[0]; y=np.cross(a,x); an=s.p0[i]+s.w[i]*t+u*1.25*np.sign(s.w[i]); r=s.R[i]*(1+.05*np.sin(an*3)); P=(x[None]*np.cos(an)[:,None]+y[None]*np.sin(an)[:,None])*r[None].T+a*(.55*np.sin(s.p0[i]*3)+.2*np.sin(an))[:,None]; P=P+np.asarray(d)*(tail*(1-u)**1.5)[:,None]; C.append(P); Q.append(.036*s.g*np.sin(np.pi*u)**1.3+1e-4)
        o=strands('gusts',np.array(C),np.array(Q),s.gm,nseg=6); o.parent=s.o
    def shape(s,t,**k): super().shape(t,**k)
# ---------------------------------------------------------------- the person
def cavity(f,VB,op=2.0):
    dj=.85*max(0,op-1.5); cav=ss(.10,-.02,nose.ell(VB,(0,.35,-2.62),(1.02,1.9,.98)))*ss(-.42,-.18,VB[:,1])*(VB[:,1]<2.6); C_=np.empty(len(VB)*4,np.float32); at=f.data.attributes['Col'].data; at.foreach_get('color',C_); C_=C_.reshape(-1,4); C_[:,:3]=C_[:,:3]*(1-cav[:,None])+np.array([.16,.008,.016])*cav[:,None]; at.foreach_set('color',C_.ravel()); return cav
class Person:
    def __init__(s,extra=(),hair=True,shirt=None,skin=None):
        """extra: names of more faces from mkfaces.py"""
        s.m=skin or red_skin(); s.H=r8.head(bpy.context.scene,s.m,hair,shirt); s.g=s.H['g']; s.shut=s.H['shut']; s.open=s.H['open']; s.F=dict(shut=s.shut,open=s.open); s.S=[(s.H['f1'],s.H['VA'],0),(s.H['f2'],s.H['VB'],s.H['cav']),(s.H['neck'],s.H['VN'],0)]
        import mkf
        for k in extra:
            o=nose.make(box=mkf.BX.get(k,B_),cache=f'{HERE}/tex/{k}.npz',mat=s.m,hairs=False,name=k,**mkf.J[k]); o.parent=s.g; V=r8.surf(o); c=cavity(o,V) if k in('yw3','yw4') else 0; s.F[k]=[o]+(s.open[1:] if k in('yw3','yw4') else []); s.S.append((o,V,c))
        s.all=list({o.name:o for q in s.F.values() for o in q}.values()); s.N=[fbm(V*.55,3) for _,V,_ in s.S]; s.red(-20)
    def face(s,f,k):
        on={o.name for o in s.F[k]}
        for o in s.all: o.hide_render=o.name not in on; o.keyframe_insert('hide_render',frame=f)
    def red(s,lv,k=.95,edge=.55,hot=0.,col=None):
        for (o,V,c),n in zip(s.S,s.N): r=k*ss(lv+edge,lv-edge,V[:,2]+.75*n); fattr(o.data,r*(1-c),'fz'); fattr(o.data,0*r+hot*r,'hot')
def jump(q,am=1.):
    """the hiccup itself: q seconds after it. returns (loc, eul, mouth open)"""
    e=max(q,0); an=float(ss(-.30,-.04,q))*(q<0); jm=(q>=0)*(math.exp(-e*5.5)*math.cos(e*13))*am
    return np.array([0,.25*an,-.40*an+1.35*am*(q>=0)*math.exp(-e*5)*min(1,e/.05+.35)]),np.array([.10*an-.30*jm,.10*jm,.14*jm]),0<=q<.24+.06*am
def faces3(c=1.,warm=(1,.80,.55),cool=(.45,.60,1),back=(1,.55,.35)):
    return [light('AREA',(-7,-9,7),1500*c,warm,3,look=(0,0,1)),light('AREA',(9,2,6),1500*c,cool,3,look=(0,0,2)),light('AREA',(0,9,10),1500*c,back,3,look=(0,2,3))]
def mat_soda(name='soda',c=(.16,.95,.02),em=.10): return princ(name,c,.06,coat=1,trans=.35,ior=1.2,emis=(.25,1.,.02),es=em)
def boxm(name,mat,sz=(1,1,1),bev=.0):
    me=D.meshes.new(name); x,y,z=[q/2 for q in sz]; me.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(mat); o=link(D.objects.new(name,me))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def onscreen(cp,tg,lens,u,v,dist):
    """the point that is seen at u,v (-1..1 across and up the picture), dist in front of the camera"""
    cp,tg=np.array(cp,float),np.array(tg,float); F=tg-cp; F/=np.linalg.norm(F); R=np.cross(F,[0,0,1.]); R/=np.linalg.norm(R); U=np.cross(R,F); k=18./lens*dist; return cp+F*dist+R*u*k*9/16+U*v*k
