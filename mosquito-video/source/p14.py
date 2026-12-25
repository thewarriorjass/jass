"""Shot 14: slow motion. You float through golden light with ruby drops and a tumbling wing."""
from cells import *
N=60
def build(s):
    env('sunrise',1.1,rot=2.55,sat=1.6,tint=(1.12,.95,.80),ex=.12); r=np.random.default_rng(31); c=cam(30,1.5); he=You(light_=10); light('AREA',(-4,-4,3),380,(1,.84,.60),1.3,look=(0,0,0)); light('AREA',(3.5,4,2.5),900,(1,.70,.35),1.3,look=(0,0,0)); light('AREA',(0,2,-5),200,(1,.45,.35),2.,look=(0,0,0)); n=34; cr=Crowd(n,seed=5,size=(.30,.55),res=(22,54)); P0=np.stack([r.uniform(-3.6,3.6,n),r.uniform(-1.5,9,n),r.uniform(-4.5,5,n)],1); P0=np.where((np.linalg.norm(P0-[0,0,0],axis=1)<1.7)[:,None],P0*2.2,P0); vv=r.normal(0,.35,(n,3))+[0,0,.5]
    dm=princ('dr',(.70,.004,.006),.02,coat=1,trans=.35,ior=1.35,emis=(1,.10,.03),es=.14); k=60; dme=ico('drb',dm,5); O=[inst(dme,'drb') for _ in range(k)]; D0=np.stack([r.uniform(-3,3,k),r.uniform(-2.8,5,k),r.uniform(-4,4.5,k)],1); D0=np.where((np.linalg.norm(D0,axis=1)<1.25)[:,None],D0*2.6,D0); rd=np.exp(r.normal(-2.2,.55,k)).clip(.03,.34); vd=r.normal(0,.4,(k,3))+[0,0,.45]; q2=900; E0=np.stack([r.uniform(-4,4,q2),r.uniform(-3,7,q2),r.uniform(-5,6,q2)],1); er=np.exp(r.normal(-4.4,.5,q2)).clip(.004,.03); m=Mosq(fur=.3,scales=.3); m.B.location=(0,0,-60); W=[e for e,_ in m.W]
    for e in W: e.parent=None
    for f in range(-1,N+2):
        t=f/FPS; z_=math.exp(-max(t,0)*5.5); e_=1-z_; x=t*.9+.9*e_; hp=np.array([.10*math.sin(t*1.7)+1.3*z_,8.5*z_,.05*math.sin(t*2.2)-2.6*z_]); he.put(f,hp,1.0,eul=(1.05+.75*t-5.2*z_,.35*math.sin(t*1.6)+.2+2.4*z_,.5*t),cam=(0,-4,0)); cr.put(f,t,P0*(1-.62*z_)+np.array([.5,4.5,-1.2])*z_+vv*x+np.array([0,0,-.9*x]),1.,spin=.8)
        for i,o in enumerate(O): w=.12*math.sin(t*9+i); key(o,f,D0[i]*(1-.75*z_)+np.array([.5,4.,-1.])*z_+vd[i]*x*1.3+np.array([0,0,-1.1*x]),scale=tuple(rd[i]*np.array([1+w,1-w,1+w*.5])))
        key(W[0],f,(1.9-1.0*x,2.6,2.0-1.1*x),eul=(.9+x*1.3,.5+x*.9,1.2-x)); key(W[1],f,(-2.6+.5*x,4.4,-1.6+.2*x),eul=(-.5+x,.9*x,2.+x*.7)); a=lerp(-.62,.50,float(ss(-.4,N/FPS,t))); D_=5.0-.42*t-.5*z_; cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,-.35+.35*t]); key(c,f,cp+shk(t,.02,2),(0,0,.12),roll=.42-.42*t,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-.75)
    def upd(f): t=f/FPS; x=t*.9; he.shape(t,.07,cup=.18*math.sin(t*3),f=1.4); points('dust',E0+np.array([.2,0,-.7])*x,er,emit('dust',(1,.82,.50),2.6) if 'dust' not in D.materials else D.materials['dust'])
    return upd
if __name__=='__main__': run('p14',build)
