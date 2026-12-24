"""Shot 7: under the closed vocal cords. Pressure swells the windpipe, everything shakes."""
from w import *
import s6
N=60
def build(s):
    world((.05,.0,.01),1); s.view_settings.exposure=.05; path=Path([(0,.6,0),(0,-3,0),(.05,-8,.0),(.3,-16,.4)]); ns,nt=330,150; m=tissue('tr',tint=(1,.62,.58),sat=1.25,glow=.05,veins=.6)
    S=np.linspace(0,path.L,ns); th=np.linspace(0,2*np.pi,nt+1); SS,TT=np.meshgrid(S,th,indexing='ij'); c_,s_=np.cos(TT),np.sin(TT); N_,B_=path.at(SS,path.N),path.at(SS,path.B); P0=path.at(SS); dirv=N_*c_[...,None]+B_*s_[...,None]; ns_=.09*fbm((P0+dirv*1.6)*1.4,3)
    def rad(t): sw=.42*ss(0,1.8,t)+(.02+.05*ss(.4,1.8,t))*np.sin(t*52+SS*1.6)*ss(.1,1.,t); ring=np.abs(np.cos(SS*3.4))**.6; return 1.62+sw*(1-.55*ring)-.20*ring+ns_
    o=tunnel(path,lambda S_,T_:rad(0),m,ns=ns,nt=nt,uv=(2,.14)); V,F=polygonize(lambda P:s6.sdf(P*np.array([1,-1,1]),0.,0.),(-2.3,-2.4,-2.3),(2.3,1.,2.3),.06); V=np.asarray(V); F=np.asarray(F); rr=np.hypot(V[:,0],V[:,2]); mv=ss(-.10,-.60,V[:,1])*ss(.85,-.75,V[:,2]); nr=rr+mv*np.maximum(2.5-rr,0); V[:,0]*=nr/(rr+1e-6); V[:,2]*=nr/(rr+1e-6); me=D.meshes.new('cb'); fast_mesh(me,V,F[:,::-1]); cm=tissue('cm',tint=(1,.66,.62),glow=.05,veins=.5); pm=princ('cordp',(.82,.10,.11),.22,coat=1,sss=.3,sss_s=.12,col2=(1,.50,.42),nscale=2.4,bump=.5,bscale=11); me.materials.append(pm); co=link(D.objects.new('cb',me))
    slit=[];R=[]; z=np.linspace(-1.1,1.2,30); lm=emit('leak',(1,.75,.35),0.); lk=strands('leak',np.array([np.stack([np.zeros(30),np.full(30,.02),z],1)]),np.array([(.05)*np.sin(np.pi*np.linspace(.03,.97,30))]),lm,nseg=6); E=[n for n in lm.node_tree.nodes if n.type=='EMISSION'][0].inputs[1]
    c=cam(15); light('POINT',(.5,.5,.2),26,(1,.70,.55),.3,parent=c); RL=light('POINT',(0,-1.1,0),60,(1,.10,.03),.4); BL=light('POINT',(0,-7.5,.5),130,(.20,.45,1),.6)
    r=np.random.default_rng(8); n=900; a=r.uniform(0,6.28,n); q=np.sqrt(r.uniform(0,1,n))*1.4; y0=r.uniform(-8,-.4,n); pr=r.uniform(.004,.018,n); pmx=emit('pp',(1,.55,.20),2.6)
    for f in range(-1,N+2):
        t=f/FPS; g=float(ss(0,1.9,t)); sh=shk(t,.015+.16*g**1.5,13); key(c,f,np.array([.25*math.sin(t*2),-4.6+2.0*g,-.1])+sh,look=(sh[0]*.5,0,.05+sh[2]*.4),roll=.5*math.sin(t*1.7)+sh[1]*.8,up=(0,0,1)); key(co,f,(0,.10*g+.05*g*math.sin(t*60),0),scale=(1+.06*g*math.sin(t*47),1+.35*g,1)); E.default_value=(3+60*g)*(.75+.25*math.sin(t*70)); E.keyframe_insert('default_value',frame=f); keyv(RL.data,'energy',f,(24+92*g)*(.72+.28*math.sin(t*(14+16*g)*2)))
    def upd(f):
        t=f/FPS; g=float(ss(0,1.9,t)); V=P0+rad(t)[...,None]*dirv; o.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); o.data.update(); aa=a+t*(2+7*g)*(1.6-q*.6); jit=.10*g*np.random.default_rng(f).normal(0,1,(n,3)); yy=((y0+t*(3+5*g)+8.2)%7.8)-8.2; points('pp',np.stack([q*np.cos(aa),yy,q*np.sin(aa)],1)+jit,pr*(yy>-4.6+2.0*g+.9),pmx,vel=np.stack([-q*np.sin(aa),np.full(n,1.),q*np.cos(aa)],1)*(2+7*g)/FPS)
    return upd
if __name__=='__main__': run('s7',build)
