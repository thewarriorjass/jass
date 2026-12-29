"""Better head for the wider shots: jaw, softer cheeks, ears, hair, mirrored sunglasses. import head2 -> patches nose.sdf"""
from w import *
import nose
from nose import smin,smax,ell
_src=open(nose.__file__).read(); _s=_src[_src.index('def sdf('):_src.index('def colour(')]
for a,b in (("cheek=ell(X,(2.35,1.35-.35*puff,-.2-.8*puff),(1.55+.2*puff,1.25+.25*puff,1.5)); d=smin(d,cheek,.7)",
 "cheek=ell(X,(1.95,1.75-.75*puff,-.1-.9*puff),(1.55+.45*puff,1.25+.45*puff,1.45)); d=smin(d,cheek,1.25); jaw=sdf_capsule(X,(.55,1.35,-3.55),(3.0,4.2,-1.9),.80,.95); d=smin(d,jaw,1.0)"),
 ("ch=ell(P,(0,.75,-3.75),(1.45,1.15,1.0)); d=smin(d,ch,.8)","dj=.85*max(0,open_-1.5); ch=ell(P,(0,.75,-3.62-dj),(1.10+.2*dj,1.0,.85)); d=smin(d,ch,1.0); d=d if dj==0 else smax(d,-ell(P,(0,.35,-2.62),(.98,1.9,.98)),.10)"),
 ("nk=sdf_capsule(P,(0,3.6,-4.2),(0,4.2,-9),2.3,2.4); d=smin(d,nk,.6)","nk=sdf_capsule(P,(0,4.5,-3.6),(0,4.9,-9),2.15,2.3); d=smin(d,nk,.9); E=X-np.array([4.12,4.3,.95]); ca_,sa_=np.cos(.42),np.sin(.42); E=np.stack([E[...,0]*ca_-E[...,1]*sa_,E[...,0]*sa_+E[...,1]*ca_,E[...,2]],-1); ear=ell(E,(0,0,0),(.30,.82,1.30)); ear=smax(ear,-ell(E,(.30,-.10,.12),(.26,.50,.88)),.12); ear=smin(ear,ell(E,(.10,-.12,.2),(.09,.20,.55)),.10); d=smin(d,ear,.22)")):
    assert a in _s,a[:40]; _s=_s.replace(a,b)
exec(_s); nose.sdf=sdf


def lens_y(x,z): return -.62+.115*np.abs(x)**1.75-.10*(z-2.55)


def outline(n=64):
    """soft square lens outline (right side), centre line in x,z"""
    a=np.linspace(0,2*np.pi,n,endpoint=False); e=.62; c,s=np.cos(a),np.sin(a); x=1.92+1.42*np.sign(c)*np.abs(c)**e; z=2.62+1.02*np.sign(s)*np.abs(s)**e*(1+.10*c)-.10*c; return x,z


def glasses():
    m=D.materials.new('lensm'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; I['Metallic'].default_value=1.; I['Roughness'].default_value=.035; I['Coat Weight'].default_value=1.; I['Coat Roughness'].default_value=.02; g=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(g.outputs['Object'],sx.inputs[0]); u=t.math('ADD',t.math('MULTIPLY',t.math('SUBTRACT',sx.outputs[2],1.6),.42),t.math('MULTIPLY',sx.outputs[0],.03)); t.l(t.ramp(u,[(0.,(1.,.42,.05)),(.35,(.95,.12,.18)),(.70,(.42,.10,.75)),(1.,(.05,.30,.95))]).outputs[0],I['Base Color']); t.l(p.outputs[0],t.out.inputs[0])
    fm=princ('framem',(.012,.012,.014),.16,coat=.8); V=[];F=[]; x0,z0=outline(); k=9; n=len(x0)
    for sd in (1,-1):
        b=len(V); 
        for j in range(k): r=1-j/k; V+= [(sd*(1.92+(x-1.92)*r),float(lens_y(1.92+(x-1.92)*r,2.62+(z-2.62)*r)),2.62+(z-2.62)*r) for x,z in zip(x0,z0)]
        V.append((sd*1.92,float(lens_y(1.92,2.62)),2.62))
        for j in range(k-1):
            for i in range(n): q=(b+j*n+i,b+j*n+(i+1)%n,b+(j+1)*n+(i+1)%n,b+(j+1)*n+i); F.append(q if sd<0 else q[::-1])
        for i in range(n): q=(b+(k-1)*n+i,b+(k-1)*n+(i+1)%n,b+k*n); F.append(q if sd<0 else q[::-1])
    me=D.meshes.new('lens'); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); link(D.objects.new('lens',me))
    C=[];R=[]; nn=len(x0)
    for sd in (1,-1): x,z=np.r_[x0,x0[:2]],np.r_[z0,z0[:2]]; C.append(np.stack([sd*x,lens_y(x,z)+.02,z],-1)); R.append(np.full(len(x),.105))
    strands('rim',np.array(C),np.array(R),fm,nseg=12)
    u=np.linspace(0,1,14); C=[np.stack([(-.62+1.24*u),-.70-.22*np.sin(np.pi*u),2.85+.10*np.sin(np.pi*u)],-1)]
    for sd in (1,-1): C.append(np.stack([sd*(3.25+1.05*np.minimum(1,u*2.2)**.8),.35+4.1*u,3.0-.75*u-.35*np.maximum(0,u-.8)*5],-1))
    strands('bar',np.array(C),np.full((3,14),.12),fm,nseg=12)


def hair(n=5200,seed=4):
    """dark swept hair: fringe over the forehead and locks beside the face"""
    r=np.random.default_rng(seed); u=np.linspace(0,1,9); C=[];R=[]; lock=r.normal(0,1,(90,3))
    for i in range(n):
        a=r.uniform(-1.75,1.75); th=r.uniform(.05,.75) if abs(a)<1.0 else r.uniform(.15,1.15); L=lock[int((a+1.75)/3.5*89.9)]; c=np.array([0,4.3,1.]); rad=np.array([4.62,4.36,7.35]); el=np.linspace(1.35-th*.2,(.52 if abs(a)<.95 else -.12-.35*min(1,(abs(a)-.95)/.3))+.10*L[0]+r.normal(0,.05),9); az=a+(.10*L[1]+.16)*u**1.5+r.normal(0,.02); P=c+rad*np.stack([np.cos(el)*np.sin(az),-np.cos(el)*np.cos(az),np.sin(el)],-1)*(1+.03*np.sin(u*3+L[2])+r.uniform(0,.05)+.05*u[:,None][:,0]*(1+.6*L[2]*.5))[:,None]; C.append(P); R.append(.020*(1-.75*u**2)*r.uniform(.7,1.2))
    return strands('hair',np.array(C),np.array(R),princ('hairm',(.055,.020,.008),.30,coat=.35,spec=.6),nseg=4)


def dress(h=True): glasses(); hair() if h else None


if __name__=='__main__':
    def build(s):
        world((1,1,1),.75,f'{HERE}/tex/garden2.hdr',rot=.55); nose.make(res=.055,cache=f'{HERE}/tex/face0_v4.npz',box=((-5.4,-2.0,-7.6),(5.4,5.6,6.6))); dress(); light('AREA',(-4,-7,4),900,(1,.78,.50),2.5,look=(0,0,0)); c=cam(35,2.2)
        P=[(0,-17,0),(-15,-5,1),(0,-9,-9),(1.25*1.6,-5.1*1.6,-5.3*1.6)]
        def upd(f):
            for g in range(-1,5): key(c,g,np.array(P[min(max(g,0),3)],float),np.array([0,.5,0.]),roll=0,up=np.array([0,0,1.]))
            s.render.use_motion_blur=False
        return upd
    run('head2',build)
