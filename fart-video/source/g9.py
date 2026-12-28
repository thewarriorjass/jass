"""Last shot: next trip, inside a cavity. A giant tooth with a black hole. The camera dives in... and it was the gut all along (loop)."""
from gut import *
from nose import smin,smax,ell
E_=lambda k,d: float(os.environ.get(k,d)); N=190; DIVE=E_('DIVE','4.6'); HC_=np.array([.42,-1.05,1.62]); HN=nrm(np.array([[.18,-.80,.62]]))[0]
def hole(P): d=P-HC_; h=d@HN; rr=np.linalg.norm(d-h[...,None]*HN,axis=-1); an=np.arctan2(d[...,2],d[...,0]); return rr-(.56+.20*np.clip(h+.3,-1.5,.6)*0+.10*np.sin(an*3+1)+.06*np.sin(an*7))*(1-.22*np.clip(-h-.4,0,2)),h,rr
def tooth(P):
    X=P.copy(); q=np.abs(X/np.array([1.95,1.75,2.1]))**3.; d=(np.sum(q,-1)**(1/3.)-1)*1.75
    for cx,cy in ((-.95,-.80),(.98,-.80),(-.95,.85),(.95,.85),(0,-.95)): d=smin(d,ell(X,(cx,cy,1.72),(.86,.80,.72)),.42)
    fi=np.exp(-(X[...,1]/.26)**2)*ss(1.3,.4,np.abs(X[...,0]))+np.exp(-(X[...,0]/.22)**2)*ss(1.3,.4,np.abs(X[...,1])); d=d+.34*fi*ss(1.,1.9,X[...,2]); h_,h,_r=hole(X); d=smax(d,-np.maximum(h_*.8,-(h+2.1)),.10); k=np.abs(d)<.2; d[k]+=.015*fbm(X[k]*2.,3); return d
def build(s):
    env_=None; from mosq import env; env('studio' if False else 'interior',.40,rot=1.0,sat=1.2,ex=.12); s.cycles.max_bounces=5; f_=f'{HERE}/tex/tooth_v1.npz'
    if not os.path.exists(f_): V,F=polygonize(tooth,(-2.6,-2.6,-2.6),(2.6,2.6,3.0),.030); np.savez(f'{f_}.{os.getpid()}.npz',V=V,F=F); os.replace(f'{f_}.{os.getpid()}.npz',f_)
    d=np.load(f_); V,F=np.asarray(d['V'],float),d['F']; h_,h,rr=hole(V); n=fbm(V*2.5,4); C=np.array([.97,.92,.80])*(1+.05*n)[:,None]; C=C*(1-ss(.0,-1.6,V[:,2])[:,None]*np.array([.03,.12,.30])); gr=np.clip(ss(.62,.02,h_+.18*n),0,1)[:,None]; C=C*(1-gr)+np.array([.30,.10,.012])*gr; ins=ss(.02,-.06,h_)*(h<.35); dp=ss(-.1,-1.5,h); ins=ins[:,None]; C=C*(1-ins)+(np.array([.10,.028,.006])*(1-dp)[:,None]+np.array([.004,.001,.001])*dp[:,None])*ins; fs=ss(.18,.0,np.abs(V[:,1])*.5+np.abs(V[:,0])*.0)*ss(2.0,1.6,V[:,2])*0
    me=D.meshes.new('tooth'); fast_mesh(me,V,F); m=mat_wet('toothm',sss=.25,bs=9.,bst=.18,rough=.22,cr=.03,vl=.0,spk=((.97,.96,.95),(1,1,1))); me.materials.append(m); colattr(me,np.clip(C,0,1)); T0=link(D.objects.new('tooth',me))
    for x,sc,a in ((-3.95,.97,.2),(3.95,1.0,-.15),(-7.7,.92,.4),(7.7,.95,-.4)): 
        q=D.objects.new('t2',me.copy()); link(q); c2=np.clip(np.array([.97,.92,.80])*(1+.05*n)[:,None]*(1-ss(.0,-1.6,V[:,2])[:,None]*np.array([.03,.12,.30])),0,1); W=V.copy(); W=W if x>0 else W*[-1,1,1]; q.location=(x,abs(x)*.10,-.1); q.scale=(sc,)*3; q.rotation_euler=(0,0,a); me2=q.data; c3=c2*(1-ins)+np.array([.60,.42,.18])*ins; colattr(me2,np.clip(c3*(1-gr*.55*(1-ins))+gr*.45*np.array([.9,.8,.55])*(1-ins),0,1))
    X,Y,Fg=grid(320,240,-13,13,-7,8); n1=fbm(np.stack([X,Y,0*X],-1)*.6,4); Z=-1.35+.42*np.exp(-((np.abs(((X+1.97)%3.95)-1.97)-1.97)/.8)**2)*np.exp(-(Y/1.7)**2)*1.8+.20*n1-.045*np.clip(np.abs(Y)-1.2,0,9)**2; mg=D.meshes.new('gum'); fast_mesh(mg,np.stack([X,Y,Z],-1).reshape(-1,3),Fg); mg.materials.append(mat_wet('gumm',bs=8.,bst=.5,sss=.35,es=.05,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); link(D.objects.new('gum',mg)); colattr(mg,(np.array([.98,.17,.26])*(1+.25*n1)[...,None]).reshape(-1,3))
    X,Y,Fg=grid(120,120,-22,22,-16,16); b=D.meshes.new('back'); fast_mesh(b,np.stack([X,0*X+11-.02*X*X,Y],-1).reshape(-1,3),Fg); b.materials.append(mat_wet('backm',bs=2.,sss=.2,es=.06,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); link(D.objects.new('back',b)); colattr(b,(np.array([.62,.03,.10])*(1+.3*fbm(np.stack([X,Y,0*X],-1)*.3,3))[...,None]).reshape(-1,3))
    light('AREA',(-6,-8,8),820,(1,.92,.80),3,look=(0,0,.5)); light('AREA',(8,-5,3),480,(.45,.72,1.),3,look=(0,0,.5)); light('AREA',(0,6,7),420,(1.,.35,.60),3,look=(0,0,.5)); hl=glow('POINT',tuple(HC_-HN*1.3),0,(1.,.12,.35),.25); c=cam(28,2.4)
    gm=mat_gas('puff',c=(.45,1.,.08),film=450,body=.2); r=np.random.default_rng(5); k=26; gu=r.uniform(0,3.5,k); ga=r.normal(0,.16,(k,2)); gr_=r.uniform(.05,.17,k); gX=nrm(np.cross(HN,[0,0,1.])[None])[0]; gY=np.cross(HN,gX)
    for f in range(-1,N+2):
        t=f/FPS; u=float(ss(DIVE,DIVE+.85,t))**1.6; a=kf(t,(0,-.85),(DIVE,.18)); D_=kf(t,(0,12.5),(.5,9.2),(DIVE,6.4)); w=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,3.8),(DIVE,2.9))]); cp=w*(1-u)+(HC_-HN*(1.35*u-.2))*u; lk=(np.array([0,0,.9])*(1-min(1,t/DIVE))+(HC_-HN*.3)*min(1,t/DIVE))*(1-u)+(HC_-HN*3.)*u; sh=shk(t,.012+.10*u,11); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,-.22),(DIVE,.06),(DIVE+.9,.9)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,27),(DIVE,31),(DIVE+.7,14))); keyv(c.data.dof,'focus_distance',f,float(max(np.linalg.norm(cp-HC_)-.1,.35))); keyv(hl.data,'energy',f,26+14*math.sin(t*3.))
    def upd(f):
        t=f/FPS; a=(t-gu)%3.5; P=HC_-HN*.4+HN*(a*1.0)[:,None]+(ga[:,:1]*gX+ga[:,1:]*gY)*(1+a*1.2)[:,None]+np.array([0,0,.10])*(a*a)[:,None]; s.frame_set(f); cp=np.array(c.location); points('puffs',P,gr_*np.clip(a*3,0,1)*np.clip((3.3-a)*2,0,1)*(np.linalg.norm(P-cp,axis=1)>.8)+1e-5,gm)
    return upd
if __name__=='__main__': run('g9',build)
