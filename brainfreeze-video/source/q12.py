"""Shot 17: back at the beach. A calm, slow sip in the evening sun."""
from q8 import *
N=100
def build(s):
    env('sunset',1.05,rot=4.35,sat=1.6,ex=.08); s.cycles.transmission_bounces=5; s.cycles.max_bounces=7; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(4); g=q1.person(); e,sl_,st,_=cup((1.,.10,.32),straw=((1.,.62,.02),(.97,.95,.90)),nm='cC',seed=8,n=3400); st.hide_render=True; e.parent=g; e.location=(.75,-3.7,-10.9); e.rotation_euler=(.06,-.05,.3); e.scale=(1.18,)*3
    # a bendy straw from the cup to the lips
    u=np.linspace(0,1,70)[:,None]; a=np.array([.72,-3.6,-6.2]); b=np.array([.02,-.42,-2.02]); m1=np.array([.50,-3.0,-2.1]); C=(1-u)**2*a+2*u*(1-u)*m1+u*u*b; o=strands('bend',C[None],np.full((1,70),.20),mat_straw_out('bsm',red=(1.,.62,.02),white=(.97,.95,.90),k=1.5),nseg=30); o.parent=g
    cond=900; z=r.uniform(.1,4.9,cond); a=r.uniform(-3.6,.6,cond); q=1.305+.60*z/5+.01; po=points('cond',np.stack([q*np.cos(a),q*np.sin(a),z],1),np.exp(r.normal(-3.5,.45,cond)).clip(.012,.08),glassy('cdm',(1,1,1),body=.08,mixc=(1,1,1))); po.parent=e
    light('AREA',(-9,-5,5),1600,(1,.72,.36),2.6,look=(0,0,0)); light('AREA',(9,1,5),1500,(1.,.42,.40),3,look=(0,0,0)); light('AREA',(0,-13,-3),420,(1,.80,.62),3,look=(0,0,-2)); light('AREA',(2,10,9),2600,(1,.62,.25),3,look=(0,2,3)); c=cam(36,2.2); k=260; fp=np.stack([r.uniform(-9,9,k),r.uniform(-12,8,k),r.uniform(-10,9,k)],1); fr=np.exp(r.normal(-3.1,.4,k)).clip(.02,.08); mo=emit('mo',(1.,.75,.35),2.)
    for f in range(-1,N+2):
        t=f/FPS; bt=math.sin(t*2*math.pi*1.25); a=kf(t,(0,-.95),(N/FPS,.05)); D_=kf(t,(0,15.),(.45,19.),(N/FPS,22.5)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,-5.),(N/FPS,.6))]); sh=shk(t,.03,6); key(c,f,cp+sh,np.array([0,-.8,kf(t,(0,-3.4),(.6,-2.6),(N/FPS,-2.0))])+sh*.4,roll=kf(t,(0,.14),(N/FPS,-.05)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-2.0); key(g,f,(.10*bt,0,.10*abs(bt)),eul=(.05*abs(bt),.07*bt,.10*math.sin(t*2*math.pi*.62)))
    def upd(f): t=f/FPS; s.frame_set(f); cp=np.array(c.location); P=fp+np.stack([.5*np.sin(t*1.1+fp[:,1]),0*fp[:,0],.35*np.sin(t*.9+fp[:,0])],1); points('mot',P,fr*(np.linalg.norm(P-cp,axis=1)>2.5)+1e-5,mo)
    return upd
if __name__=='__main__': run('q12',build)
