"""Inside the blood vessel: shared by the shots where the needle breaks in, spits and starts to suck"""
from cells import *
HZ=(.085,.002,.045)
AXIS=Path([(0,-14,.5),(.3,-7,.1),(0,0,0),(.2,6,.35),(-.6,13,1.0),(-1.9,21,2.2),(-3.6,30,4.0)],900); RV=2.9
HIT=np.array([.75,3.1]); TIP0=np.array([.62,1.55,.95])                 # where the needle comes through (x,y) and where its tip stops
def srf(y): return float(np.interp(y,AXIS.P[:,1],AXIS.S))
def rv(S,T): return RV+.16*np.cos(2*T+.2*S)+.10*np.sin(3*T-.33*S)
class Vessel:
    def __init__(s,wall=None,ns=360,nt=200,n=110,seed=2,speed=6.,size=(.40,.52),free=1.1,ymin=-8.,hz=(5.,22.)):
        s.ymin=ymin
        s.m=wall or mat_wall('vw',(.22,.004,.022),(.46,.018,.040),.09,bump=.9,vein=(.07,0,.02)); haze(s.m,HZ,*hz); s.o=tunnel(AXIS,rv,s.m,ns=ns,nt=nt,uv=(3,.16),disp=lambda V,S,T:.12*fbm(V*.8,3)+.03*noise(V*3.5)); s.V=np.empty(len(s.o.data.vertices)*3,np.float32); s.o.data.vertices.foreach_get('co',s.V); s.V=s.V.reshape(-1,3); r=s.r=np.random.default_rng(seed); rm=haze(mat_rbc(),HZ,*hz); s.cr=Crowd(n,rm,seed=seed,size=size,res=(16,40)); s.y0=r.uniform(0,34,n); s.a=r.uniform(0,6.28,n); s.q=np.sqrt(r.uniform((free/RV)**2,.80,n))*(RV-.35); s.sp=speed; s.n=n; s.hole=np.array([HIT[0],HIT[1],0.]); z=s.V[(np.hypot(s.V[:,0]-HIT[0],s.V[:,1]-HIT[1])<.25)&(s.V[:,2]>0)]; s.hole[2]=z[:,2].mean()
    def bulge(s,a,r=1.15,d=(-.05,-.35,-1.)):
        w=np.exp(-(np.linalg.norm(s.V-s.hole,axis=1)/r)**2)*a; s.o.data.vertices.foreach_set('co',(s.V+w[:,None]*nrm(np.array(d))).astype(np.float32).ravel()); s.o.data.update()
    def cells(s,f,t,x,push=None):
        """x = travelled distance; push(P)->P extra motion"""
        y=(s.y0+x)%34+s.ymin; S=np.interp(y,AXIS.P[:,1],AXIS.S); w=s.a+.25*t; P=AXIS.pos(S,s.q*np.cos(w),s.q*np.sin(w)); P=push(P) if push else P; s.cr.put(f,t,P)
def needle_geo(tip,d,L=7.,r=.62,n=110,m=30,wob=0.,t=0.):
    """hollow slanted drinking needle that ends in tip and comes from tip - d*L; returns V,F (outer and inner wall)"""
    d=nrm(np.asarray(d,float)); X=nrm(np.cross(d,[0,1,.2])); Y=np.cross(d,X); u=np.linspace(0,1,n); th=np.linspace(0,2*np.pi,m,endpoint=False); U,T=np.meshgrid(u,th,indexing='ij'); W=[]
    for rr,k in ((1.,1),(.74,0)): R=r*rr*(1+.03*np.sin(U*L*5)); z=(U-1)*L; ax=z+ss(.86,1.,U)*(np.cos(T)*.95-.95)*r*1.25; c=tip+ax[...,None]*d+(np.cos(T)*R)[...,None]*X+(np.sin(T)*R)[...,None]*Y; c=c+(wob*np.sin(t*21+U*4)*(1-U)*.3)[...,None]*X; W.append(c)
    V=np.stack(W,0).reshape(-1,3); i=np.arange(2*n*m).reshape(2,n,m); F=[]
    for k in (0,1): a,b=i[k,:-1],i[k,1:]; q=np.stack([a,np.roll(a,-1,1),np.roll(b,-1,1),b],-1).reshape(-1,4); F.append(q if k==0 else q[:,::-1])
    a,b=i[0,-1],i[1,-1]; F.append(np.stack([a,np.roll(a,-1),np.roll(b,-1),b],-1)); F=np.concatenate(F); return V,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
ND=nrm(np.array([-.02,-.62,-.80]))
class Needle:
    def __init__(s): s.m=mat_needle('ndv',(.62,.24,.03),(1.,.56,.12),.10,.22); s.me=D.meshes.new('ndv'); s.me.materials.append(s.m); s.o=link(D.objects.new('ndv',s.me)); s.m2=mat_needle('nsv',(.30,.28,.30),(.70,.68,.70),.18,0,.9); s.sd=[inst(D.meshes.new(f'nsd{k}'),f'nsd{k}') for k in range(2)]; [o.data.materials.append(s.m2) for o in s.sd]
    def put(s,back,t=0.,wob=0.,r=.62):
        """back = how far the tip is still behind its final place"""
        V,F=needle_geo(TIP0-ND*back,ND,r=r,wob=wob,t=t); fast_mesh(s.me,V,F)
        for k,o in enumerate(s.sd): X=nrm(np.cross(ND,[0,1,.2])); V,F=needle_geo(TIP0-ND*(back+.9+.2*k)+X*(.78 if k else -.78),ND,r=.17,m=12,wob=wob,t=t); fast_mesh(o.data,V,F)
def lights(s,key_=1.):
    world(HZ,1.); s.view_settings.exposure=.15
def lit(c,k=1.):
    light('POINT',(-1.3,1.0,.7),62*k,(1,.80,.66),.35,parent=c); light('POINT',(1.7,.6,-2.2),88*k,(1,.34,.22),.5,parent=c); light('POINT',(-.6,1.1,-5.5),120*k,(.75,.22,.85),.6,parent=c)
