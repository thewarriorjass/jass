"""Shot 11a: a pinched nose holding a sneeze in. Cheeks balloon, everything trembles."""
from w import *
import nose,head2
from nose import smin,ell
N=66
def fingers(P,press,jit):
    d=9.
    for sd in (1,-1):
        X=P.copy(); X[...,0]*=sd; X=X-jit; e=.10*(1-press); a,b,c=(.80+e,-.62,-.12),(1.42+e,-1.55,-.95),(1.30,-3.1,-2.3); f=smin(sdf_capsule(X,a,b,.33,.37),sdf_capsule(X,b,c,.38,.44),.10); f=smin(f,ell(X,(.74+e,-.66,-.10),(.26,.36,.36)),.10)
        ax=np.array(b)-np.array(a); ax/=np.linalg.norm(ax); s=(X-np.array(a))@ax; f=f+.018*np.exp(-((s-1.02)/.035)**2)+.014*np.exp(-((s-1.14)/.03)**2)+.012*np.exp(-((s-.93)/.03)**2); d=np.minimum(d,f)
    return d
def build(s):
    world((1,1,1),.50,f'{HERE}/tex/garden2.hdr',rot=1.5); s.view_settings.exposure=.04; light('AREA',(5,-6,4),800,(1,.74,.48),2.2,look=(0,0,0)); light('AREA',(-5,-3,-3),420,(.40,.62,1),3,look=(0,0,0)); light('AREA',(-3,2,4),500,(1,.35,.25),2,look=(0,0,0)); c=cam(38,3.); sk=nose.skin(); head2.dress(False); fm=D.meshes.new('fing'); fm.materials.append(sk); fo=link(D.objects.new('fing',fm))
    for f in range(-1,N+2):
        t=f/FPS; g=float(ss(0,2.,t)); sh=shk(t,.02+.07*g,13); a=kf(t,(0,.80),(2.2,.30)); D_=kf(t,(0,6.6),(2.2,5.0)); lk=np.array([0,-.55,-.45]); key(c,f,np.array([math.sin(a)*D_,-math.cos(a)*D_,.1])+sh,lk+sh*.7,roll=.06*math.sin(t*5)+sh[0]*.5); keyv(c.data.dof,'focus_distance',f,D_-.9)
    def upd(f):
        t=f/FPS; g=float(ss(0,2.,t)); tr=.05*g*math.sin(t*63); 
        for o in [o for o in D.objects if o.name.startswith('face')]: D.objects.remove(o)
        for me in [m for m in D.meshes if m.users==0]: D.meshes.remove(me)
        nose.make(pinch=.95*float(ss(-.1,.22,t))+tr*.3,puff=.35+1.0*g+tr*2.5,flush=.08+.62*g,res=.065,box=((-4.7,-2.0,-4.6),(4.7,3.2,4.4)),mat=sk,hairs=False)
        j=np.array([tr*.5,.3*tr,tr*.4]); pr=float(ss(-.05,.25,t)); V,F=polygonize(lambda P:fingers(P,pr,j),(-2.2,-3.9,-3.1),(2.2,.2,.6),.05); V=np.asarray(V); fast_mesh(fm,V,F); X=np.stack([np.abs(V[:,0]),V[:,1],V[:,2]],1); n=fbm(V*2.5,3); col=np.array([.82,.43,.28])*(1+.10*n[:,None]); tip=np.exp(-(np.linalg.norm(X-np.array([.8,-.62,-.12]),axis=1)/.55)**2); col=col*(1-tip[:,None]*np.array([-.04,.30,.26])); nl=ss(.05,-.03,ell(X,(1.12,-.80,-.02),(.22,.30,.24))); col=col*(1-nl[:,None])+np.array([.95,.62,.55])*nl[:,None]; at=fm.attributes.get('Col') or fm.attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.clip(col,0,1),np.ones(len(V))].astype(np.float32).ravel())
    return upd
if __name__=='__main__': run('s11',build)
