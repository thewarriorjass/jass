"""Shot 12: teaser for the next trip. Racing low over skin towards a pimple that is about to pop."""
from w import *
import nose
N=126; E=N/FPS
def grow(t): b=abs(math.sin(t*2*math.pi*1.15))**8; return .62+.50*float(ss(0,E,t))+.05*b*(1+t*.5)+(.05*math.sin(t*60)*float(ss(E-1.3,E-.1,t)))
def build(s):
    world((1,1,1),.62,f'{HERE}/tex/garden2.hdr',rot=.35); s.view_settings.exposure=.03; n=560; u=np.linspace(-1,1,n); u=np.sign(u)*(np.abs(u)**1.7)*7.5; X,Y=np.meshgrid(u,u,indexing='ij'); R=np.hypot(X,Y*1.04); P2=np.stack([X,Y,0*X],-1); cre=np.abs(noise(P2*np.array([2.6,2.6,1]),4)); cre2=np.abs(noise(P2*np.array([5.2,5.2,1]),7)); z0=.16*fbm(P2*.35,3)-.030*np.exp(-(cre/.055)**2)-.016*np.exp(-(cre2/.06)**2)+.012*fbm(P2*7,2)
    def H(g): dome=.86*g*np.exp(-(R/(1.16+.14*g))**3.4)+.22*g*np.exp(-(R/1.9)**2); head=.36*g*np.sqrt(np.clip(1-(R/.62)**2,0,1))**1.3; d=np.exp(-(R/1.0)**4); return z0*(1-.75*d)+dome+head-.05*np.exp(-((R-1.55)/.30)**2)
    i=np.arange(n-1)[:,None]; j=np.arange(n-1)[None]; a=i*n+j; F=np.stack([a,a+n,a+n+1,a+1],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); me=D.meshes.new('sk'); fast_mesh(me,np.stack([X,Y,H(.7)],-1).reshape(-1,3),F)
    c0=np.array([.84,.47,.32])*(1+.10*fbm(P2*1.3,4))[...,None]; red=.92*np.exp(-(R/1.55)**2.4)+.25*np.exp(-(R/3.)**2); c0=c0*(1-red[...,None]*np.array([.06,.74,.70])); yl=ss(.70,.50,R+.05*noise(P2*4)); c0=c0*(1-yl[...,None])+np.array([.98,.86,.42])*(1+.10*fbm(P2*3,3))[...,None]*yl[...,None]; vn=np.abs(fbm(P2*1.25,3,seed=9)); c0*=1-(ss(.03,0,vn)*np.exp(-((R-1.6)/.9)**2)*.5)[...,None]*np.array([.2,.9,.8]); at=me.attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.clip(c0,0,1).reshape(-1,3),np.ones(n*n)].astype(np.float32).ravel())
    m=nose.skin('psk',.45); p=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; p.inputs['Coat Weight'].default_value=.75; p.inputs['Coat Roughness'].default_value=.12; [setattr(q.inputs['Scale'],'default_value',9.) for q in m.node_tree.nodes if q.type=='TEX_VORONOI']; [setattr(q.inputs['Scale'],'default_value',12.) for q in m.node_tree.nodes if q.type=='TEX_NOISE']; me.materials.append(m); link(D.objects.new('sk',me))
    r=np.random.default_rng(3); C=[];Q=[]; v=np.linspace(0,1,9)
    for k in range(260):
        x,y=r.uniform(-6,6),r.uniform(-7,6)
        if math.hypot(x,y)<1.25: continue
        L=r.uniform(.35,1.0); an=r.normal(.6,.35); hgt=.1*0; C.append(np.stack([x+math.cos(an)*L*v**1.3,y+math.sin(an)*L*v**1.3,-.1+hgt+L*.62*np.sin(v*1.9)],1)); Q.append(.013*(1-.9*v))
    strands('vel',np.array(C),np.array(Q),princ('vel',(.42,.20,.08),.35,coat=.3),nseg=5)
    light('AREA',(-5,-4,5),560,(1,.78,.52),1.8,look=(0,0,.5)); light('AREA',(5,3,3.5),600,(1,.50,.36),2.,look=(0,0,.5)); light('AREA',(4,-6,2.5),260,(.35,.65,1),2.,look=(0,0,.5)); po=inst(pollen(mat_pollen()),'pollen'); c=cam(24,2.2)
    for f in range(-1,N+2):
        t=f/FPS; a=kf(t,(0,-1.7),(1.1,-.55),(E,.85)); D_=kf(t,(0,11.),(.7,5.6),(E*.6,4.2),(E-.35,3.1),(E,1.35)); h=kf(t,(0,.75),(.8,1.35),(E*.6,2.3),(E,1.7)); sh=shk(t,.02+.09*float(ss(E-1.3,E,t)),12); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,h]); lk=np.array([0,0,kf(t,(0,1.1),(E,1.15))]); key(c,f,cp+sh,lk+sh*.6,roll=kf(t,(0,-.45),(.9,.08),(E,-.10))+sh[0]*.3,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,max(.4,float(np.linalg.norm(cp-lk))-.45)); key(po,f,np.array([1.5-t*.35,-.6+t*.25,2.35+.12*math.sin(t*3)]),eul=(t*1.4,t,t*.6),scale=.17)
    def upd(f): me.vertices.foreach_set('co',np.stack([X,Y,H(grow(f/FPS))],-1).astype(np.float32).ravel()); me.update()
    return upd
if __name__=='__main__': run('s12',build)
