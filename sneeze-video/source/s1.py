"""Shot 1 (and the loop ending, shot 12): pollen riding the wind, then the dive into the nostril."""
from w import *
import nose,head2
N=98; MODE='dive'
def rig(s,seed=0):
    world((1,1,1),.75,f'{HERE}/tex/garden2.hdr',rot=.55); s.view_settings.exposure=.05; nose.make(res=.055,cache=f'{HERE}/tex/face0_v4.npz',box=((-5.4,-2.0,-7.6),(5.4,5.6,6.6))); head2.dress()
    light('AREA',(-4,-7,4),900,(1,.78,.50),2.5,look=(0,0,0)); light('AREA',(5,-4,-4),300,(.40,.68,1),3,look=(0,0,0)); light('POINT',(.40,-.15,1.0),9,(1,.10,.05),.12); light('POINT',(-.40,-.15,1.0),9,(1,.10,.05),.12)
    pm=pollen(mat_pollen()); po=inst(pm,'hero'); r=np.random.default_rng(2); fl=[]
    for i in range(46): o=inst(pm,'fl'); fl.append((o,np.array([r.uniform(-2.6,2.6),r.uniform(-9.5,-1.8),r.uniform(-4.8,-.4)]),r.uniform(.02,.075),r.uniform(-3,3,3),r.uniform(0,6.28,3)))
    d=r.uniform(-1,1,(500,3))*[3,5,3]+[0,-6,-2.4]; d=d[np.linalg.norm(d[:,None]-np.stack([lerp(a_,b_,k_) for a_,b_ in (((1.25,-5.1,-5.3),(-.35,-5.,-5.1)),((-.35,-5.,-5.1),(-1.35,-3.9,-4.3)),((-1.35,-3.9,-4.3),(-.25,-2.7,-3.6)),((-.25,-2.7,-3.6),(.42,-1.55,-2.65))) for k_ in np.linspace(0,1,6) for a_,b_ in ((np.array(a_),np.array(b_)),)])[None],axis=-1).min(1)>.8]; points('fz',d,r.uniform(.004,.013,len(d)),emit('fz',(1,.85,.45),2.5)); return po,fl
START=dict(cam=np.array([1.25,-5.1,-5.3]),look=np.array([.05,-.9,-1.05]),pol=np.array([1.12,-4.02,-4.55]))
def build(s):
    po,fl=rig(s); c=cam(24,2.2); c.data.dof.use_dof=True; hd=light('POINT',(0,0,0),0,(1,.45,.28),.04,parent=c)
    from scipy.interpolate import CubicSpline
    T=np.array([0,.55,1.15,1.75,2.25,2.62,2.95,3.3]); CP=np.array([START['cam'],[-.35,-5.0,-5.1],[-1.35,-3.9,-4.3],[-.25,-2.7,-3.6],[.42,-1.55,-2.65],[.43,-.62,-1.45],[.37,-.46,-.30],[.27,-.39,.36]]); cs=CubicSpline(T,CP)
    PP=np.array([START['pol'],[-.10,-3.95,-4.25],[-.75,-3.05,-3.60],[.14,-2.05,-2.95],[.44,-.98,-2.0],[.40,-.49,-.82],[.31,-.42,.15],[.23,-.36,.74]]); ps=CubicSpline(T,PP); LK=np.array([START['look'],[.0,-.9,-.9],[.1,-.8,-.7],[.30,-.65,-.45],[.42,-.52,-.4],[.33,-.42,.3],[.20,-.30,1.2],[.12,-.25,1.8]]); ls=CubicSpline(T,LK)
    for f in range(-1,N+2):
        t=max(f/FPS,-.03); cp,pp,lk=cs(t),ps(t),ls(t); sh=shk(t,.02+.03*ss(1.5,2.3,t),7)*np.linalg.norm(lk-cp)*.25; u=ss(2.05,2.75,t); up=np.array([0,0,1.])*(1-u)+np.array([0,-1.,.15])*u; roll=.30*math.sin(t*2.6)*(1-.4*u)+1.2*ss(2.2,3.25,t)
        pp=pp+np.array([math.sin(t*7)*.03,0,math.cos(t*6)*.03])*(1-u); key(c,f,cp+sh,lk+sh,roll=roll,up=up); key(po,f,pp,eul=(t*4.4,t*3.1,t*2.2),scale=.20 if t<1.2 else lerp(.20,.095,float(ss(1.2,2.5,t)))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(lerp(pp,lk,.25*ss(1.2,2.2,t))-cp))); keyv(hd.data,'energy',f,1.2*float(ss(2.4,2.8,t)))
        for o,b,sc,w,ph in fl: key(o,f,b+np.array([.25*math.sin(t*2+ph[0]),t*(.9+w[1]*.2),.25*math.sin(t*2.3+ph[1])+t*.25]),eul=w*t+ph,scale=sc)
if __name__=='__main__': run('s1',build)
