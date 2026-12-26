"""Shot 16: two slushies. One is gulped down in a second and freezes over, the other is sipped slowly."""
import nose
from q8 import *
N=112; GU=float(os.environ.get('GULP','1.05'))
def build(s):
    env('sunrise',1.15,rot=1.0,sat=1.5,ex=.10); s.cycles.transmission_bounces=5; s.cycles.max_bounces=7; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(4)
    A=cup((.010,.24,1.),nm='cA',seed=3,n=3400); B=cup((1.,.05,.30),straw=((.02,.62,.60),(.95,.95,.92)),nm='cB',seed=8,n=3400); XA,XB=-2.25,2.25
    tm=princ('tab',(1.,.42,.03),.22,coat=1,col2=(1.,.60,.06),nscale=.35,bump=.05,bscale=2.); me=ico('tab',tm,6); V=nrm(np.array([v.co for v in me.vertices])); P=np.sign(V)*np.abs(V)**.35*np.array([40,40,.6]); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update(); o=inst(me,'tab'); o.location=(0,8,-.6)
    light('AREA',(-6,-6,9),1100,(1,.86,.62),2.2,look=(0,0,2.5)); light('AREA',(8,-2,6),900,(.75,.85,1),2.2,look=(0,0,2.5)); light('AREA',(0,8,7),1500,(1,.65,.35),3,look=(0,0,3)); IL=glow('POINT',(XA,-2.6,3.4),0,(.30,.75,1),.8); c=cam(30,2.6)
    im=mat_ice('icm',tint=(.65,.92,1),body=.36,mixc=(.35,.78,1.),es=.26,rs=.9,crack=.3); k=420; a=r.uniform(0,6.28,k); z=r.uniform(.1,5.2,k); R=1.36+.62*z/5; rim=r.random(k)<.35; z=np.where(rim,5.1,z); R=np.where(rim,1.93,R); Pn=np.stack([XA+R*np.cos(a),R*np.sin(a),z],1); Dn=np.stack([np.cos(a),np.sin(a),r.normal(.1,.5,k)+rim*1.2],1)+r.normal(0,.25,(k,3)); L=np.exp(r.normal(-.35,.5,k)).clip(.15,2.4)*np.where(rim,1.25,.8); ic=Spikes(Pn,Dn,L,(L*r.uniform(.08,.14,k)).clip(.03,.26),im,'ics')
    ns=420; d=nrm(r.normal(0,1,(ns,3))+[0,-.35,.6]); sv=d*np.exp(r.normal(1.9,.45,ns))[:,None]; sr=np.exp(r.normal(-2.4,.45,ns)).clip(.03,.28); sl=Slush(ns,mat_slush('slb',c=(.10,.50,1.),tint=(.6,.9,1),body=.35,es=.3),'shards',seed=4); w_=r.uniform(3,14,ns)
    cond=1100; z=r.uniform(.1,4.9,cond); a=r.uniform(-3.4,.3,cond); q=1.305+.60*z/5+.01; Cd=np.concatenate([np.stack([x0+q*np.cos(a),q*np.sin(a),z],1) for x0 in (XA,XB)]); points('cond',Cd,np.tile(np.exp(r.normal(-3.6,.45,cond)).clip(.012,.07),2),glassy('cdm',(1,1,1),body=.08,mixc=(1,1,1)))
    lv=lambda t:1-.93*float(ss(.10,GU-.02,t))**1.15; lw=lambda t:1-.10*float(np.clip((t-.1)/3.4,0,1)); q0=lambda t:max(t-GU,0)
    cores=[D.objects[n+'c'] for n in ('cA','cB')]
    for f in range(-1,N+2):
        t=f/FPS; q=q0(t); a=kf(t,(0,-.40),(GU,-.12),(N/FPS,.20)); D_=kf(t,(0,12.6),(GU,13.4),(GU+.12,14.6),(N/FPS,13.0)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,3.4),(N/FPS,4.8))]); sh=shk(t,.02+.06*float(ss(.1,GU,t))*(t<GU)+.45*math.exp(-q*6)*(q>0),12); key(c,f,cp+sh,np.array([0,0,2.85])+sh*.4,roll=kf(t,(0,-.06),(GU,.03),(N/FPS,-.04)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-1.6); keyv(IL.data,'energy',f,1500*math.exp(-q*3)*(q>0)+260*(q>0))
        jA=.05*float(ss(.08,.2,t))*(t<GU); hop=.55*max(0,math.sin(min(q*5.5,math.pi)))*(q>0); key(A[0],f,(XA+jA*math.sin(t*77),jA*math.sin(t*91),hop*.0),eul=(jA*.6*math.sin(t*83),jA*.8*math.sin(t*71),.3),scale=1.); key(B[0],f,(XB,0,.10*max(0,math.sin(t*2*math.pi*1.25))),eul=(0,.03*math.sin(t*2*math.pi*.62),-.35),scale=(1.,1.,1+.02*math.sin(t*2*math.pi*1.25)))
        for co,v in zip(cores,(lv(t),lw(t))): co.location=(0,0,0); co.scale=(1-.12*(1-v),1-.12*(1-v),max(v,.03)); co.keyframe_insert('scale',frame=f)
    def upd(f):
        t=f/FPS; q=q0(t)
        for (e,sl_,st,(P,Sz)),v in ((A,lv(t)),(B,lw(t))): z=P[:,2]*v; sc=(1.30+.12*z)/(1.30+.12*P[:,2]); sl_.set(np.stack([P[:,0]*sc,P[:,1]*sc,np.maximum(z,.12)],1),Sz*np.where(z<.35,.7+.3*v,1)*(.35+.65*min(1,v*2.2)))
        near=np.linalg.norm(Pn-np.array([XA,0,5.]),axis=1); g=np.clip((q*26-near)/1.2,0,1); ic.set(g*(1+.25*np.exp(-q*7)*np.sin(q*36-near))); T=.34*(1-math.exp(-q*7))+.16*q; P=np.array([XA,-.3,4.6])+sv*T*1.6-np.array([0,0,3.5])*q*q; P[:,2]=np.maximum(P[:,2],.05); s.frame_set(f); cp=np.array(c.location); sl.set(P,sr*(q>0)*(np.linalg.norm(P-cp,axis=1)>2.)+1e-5,spin=w_*T*3)
    return upd
if __name__=='__main__': run('q11',build)
