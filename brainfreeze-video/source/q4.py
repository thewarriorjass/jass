"""Shot 4: right under the roof of the mouth: a web of tiny blood vessels. The cold creeps in, they turn blue and shiver."""
from net import *
from brain import backdrop
N=120; COLD=float(os.environ.get('COLD','2.0')); HZ=(.16,.006,.05)
def build(s):
    world(HZ,1.); s.view_settings.exposure=.12; mt=haze(mat_tube(),HZ,6.,19.); nt=Net(seed=3,mat=mt); n2=Net(seed=8,box=((-10,4,-9),(10,16,9)),d=2.7,big=(),mat=mt,r0=(.10,.24)); r=np.random.default_rng(4)
    # the pink lining we dive through
    mw=mat_wet('lin',bs=7.,es=.05); X,Y,F=grid(220,220,-9,9,-9,9); me=D.meshes.new('lin'); d0=np.hypot(X,Y-.2); Z0=.30*fbm(np.stack([X,Y,0*X],-1)*.5,3)-.45*np.abs(np.sin(Y*1.2+.3*X))**.7*.5; fast_mesh(me,np.stack([X,Z0-6.4,Y],-1).reshape(-1,3),F); me.materials.append(mw); lin=link(D.objects.new('lin',me)); C0=np.array(PK)*(1+.12*fbm(np.stack([X,Y,0*X],-1),3))[...,None]
    im=mat_ice('icm',tint=(.6,.9,1),body=.40,mixc=(.25,.70,1.),es=.35,rs=.9,crack=.3); q=[]; 
    for i in r.permutation(nt.n)[:nt.n]: 
        for u in r.integers(2,nt.m-2,3): q.append((i,u))
    q=np.array(q); T=np.gradient(nt.C,axis=1)[q[:,0],q[:,1]]; Dn=nrm(np.cross(nrm(T),r.normal(0,1,(len(q),3)))); Pn=nt.C[q[:,0],q[:,1]]+Dn*(nt.R[q[:,0],q[:,1]]*.6)[:,None]; sp=Spikes(np.repeat(Pn,3,0)+r.normal(0,.05,(len(q)*3,3)),np.repeat(Dn,3,0)+r.normal(0,.55,(len(q)*3,3)),r.uniform(.25,.85,len(q)*3),r.uniform(.03,.075,len(q)*3),im)
    k=900; fp=np.stack([r.uniform(-8,8,k),r.uniform(-6,12,k),r.uniform(-7,7,k)],1); fr=np.exp(r.normal(-3.9,.45,k)).clip(.010,.05); mo=emit('mo',(1.,.55,.45),1.6); ff=emit('mf',(.65,.92,1.),2.6)
    bd=bundles(26,HZ) if False else None; c=cam(20,1.8); backdrop(c,cols=((.05,.0,.04),(.16,.004,.06),(.42,.01,.08),(.85,.06,.10)),z=-45,sc=38); light('POINT',(-1.2,.9,.8),130,(1,.72,.50),.4,parent=c); light('POINT',(1.8,-.4,-1.5),70,(1,.25,.30),.5,parent=c); light('AREA',(-6,3,7),1100,(1,.40,.20),2.,look=(0,2,0)); light('AREA',(7,8,3),1200,(.55,.15,1.),2.,look=(0,3,0)); B=light('AREA',(0,-1,-7.5),1,(.10,.45,1.),4.,look=(0,3,0)); B2=light('AREA',(-3,-5,-5),1,(.25,.70,1.),2.,look=(0,2,0))
    def front(t): return kf(t,(COLD-.35,-9.5),(COLD+.35,-1.5),(COLD+1.1,4.5),(COLD+1.8,8.))
    def cold(t): z=front(t); return lambda P:np.clip(ss(1.2,-.6,P[...,2]*.75+.5*np.sin(P[...,0]*.9)+.4*np.sin(P[...,1]*1.1)-z+(P[...,1]-2)*.08),0,1)
    for f in range(-1,N+2):
        t=f/FPS; a=kf(t,(.25,-.10),(COLD,.42),(COLD+1.7,.95)); D_=kf(t,(.20,7.6),(.7,6.6),(COLD,5.2),(COLD+.6,4.6),(N/FPS,4.0)); cp=np.array([math.sin(a)*D_,2.-math.cos(a)*D_,kf(t,(0,-.4),(COLD,.9),(N/FPS,.2))]); y0=kf(t,(0,-10.2),(.40,-5.2)); cp=np.array([cp[0],min(cp[1],9) if t>.40 else min(y0,cp[1]) if t<.40 else cp[1],cp[2]]); cp=lerp(np.array([.1,y0,-.2]),cp,float(ss(.12,.55,t))); lk=np.array([kf(t,(0,0),(COLD,.35)),2.2,kf(t,(0,0),(COLD,.1),(COLD+.5,-.45),(N/FPS,.15))]); sh=shk(t,.02+.05*float(ss(COLD-.1,COLD+.4,t)),12); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.30),(.7,-.10),(COLD,.10),(N/FPS,-.14)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk))-.9); g=float(ss(COLD-.3,COLD+.7,t)); keyv(B.data,'energy',f,2600*g); keyv(B2.data,'energy',f,900*g)
    def upd(f):
        t=f/FPS; cf=cold(t); g=float(ss(COLD-.3,COLD+.6,t)); nt.set(t,cf,shake=.035*g,shrink=.42); n2.set(t,cf,shake=.02*g,shrink=.42); k_=cf(sp.P); sp.set(np.clip(k_*1.4-.4,0,1)*np.clip((t-COLD)*2.2,0,1))
        op=2.6*float(ss(.02,.30,t)); w=op*np.exp(-(d0/1.5)**2)+7*float(ss(.18,.42,t)); ed=.55*op*np.exp(-((d0-op*.55)/.35)**2); Pw=np.stack([X*(1+w/(d0+.4)),Z0-6.4+ed+.6*w*np.exp(-(d0/2)**2),(Y-.2)*(1+w/(d0+.4))+.2],-1); me.vertices.foreach_set('co',Pw.astype(np.float32).ravel()); me.update(); colattr(me,(C0*(1-.4*np.exp(-(d0/.8)**2))[...,None]).reshape(-1,3)); lin.hide_render=t>.5
        P=fp+np.stack([.3*np.sin(t*1.1+fp[:,1]),.3*np.cos(t*.9+fp[:,2]),.25*np.sin(t*1.3+fp[:,0])],1); kk=cf(P); s.frame_set(f); cp=np.array(c.location); nr=np.linalg.norm(P-cp,axis=1)>1.0; points('mot',P,fr*nr*(kk<.5)+1e-5,mo); points('fro',P,fr*nr*(kk>=.5)*1.4+1e-5,ff)
    return upd
if __name__=='__main__': run('q4',build)
