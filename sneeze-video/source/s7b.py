"""Shot 7b: the face, winding up. frames 0-29 'aah', 30-59 'aaah' closer, 60-99 'AAAH' nostril macro."""
from w import *
import nose,head2
N=100
def st(f):
    if f<30: return 0,f/30
    if f<60: return 1,(f-30)/30
    return 2,(f-60)/40
def build(s):
    world((1,1,1),.55,f'{HERE}/tex/garden2.hdr',rot=.55); s.view_settings.exposure=.05; light('AREA',(-4,-7,3),900,(1,.74,.48),2.2,look=(0,0,0)); light('AREA',(5,-4,-4),420,(.40,.62,1),3,look=(0,0,0)); r1=light('POINT',(.42,-.15,1.),14,(1,.08,.04),.12); r2=light('POINT',(-.42,-.15,1.),14,(1,.08,.04),.12); c=cam(28,3.); sk=nose.skin(); head2.dress(); r=np.random.default_rng(3); C=[];R=[]; u=np.linspace(0,1,7)
    for i in range(2): sd=1 if i%2 else -1; p0=np.array([sd*.42+r.normal(0,.55),-3.9+r.uniform(-1,1),-3.4+r.uniform(-.7,.7)]); C.append(p0+(np.array([sd*.42,-.55,-.6])-p0)*u[:,None]*r.uniform(.25,.7)); R.append(.0001*np.sin(np.pi*np.clip(u,.04,.96)))
    wo=strands('w',np.array(C),np.array(R),emit('w',(.75,.95,1),3.),nseg=4); st_={}
    for f in range(-1,N+2):
        k,x=st(min(max(f,0),N-1)); t=f/FPS; g=[.25,.55,1.][k]; sh=shk(t,.02+.08*g*x,12)
        cp,lk=[(np.array([-1.35,-3.9,-4.1]),np.array([0,-.55,-.75])),(np.array([1.35,-3.1,-3.35]),np.array([.1,-.55,-.55])),(np.array([-.35,-2.55,-2.6]),np.array([.03,-.6,-.35]))][k]; cp=lk+(cp-lk)*(1-.30*x); key(c,f,cp+sh,lk+sh*.6,roll=[-.16,.22,-.10][k]*(1-.7*x)+sh[0]*.5); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk))*.96); key(wo,f,np.array([0,1.,.85])*((x*2.2)%1.)*1.6)
    for a in D.actions:
        pass
    def upd(f):
        s.render.use_motion_blur=f not in (0,30,60,29,59); k,x=st(f); t=f/FPS; g=[.35,.75,1.15][k]*(.25+.75*float(ss(0,.8,x))); tr=.10*k*math.sin(t*70)*x
        for o in [o for o in D.objects if o.name.startswith('face')]: D.objects.remove(o)
        for me in [m for m in D.meshes if m.users==0]: D.meshes.remove(me)
        o=nose.make(flare=g*2.1+tr,open_=[.12,.5,1.0][k]*(.3+.7*x),res=.07 if k<2 else .042,box=((-5.3,-2.0,-6.4),(5.3,5.2,5.6)) if k<2 else ((-2.3,-2.,-2.9),(2.3,1.7,2.2)),mat=sk,flush=.25*k*x)
    return upd
if __name__=='__main__': run('s7b',build)
