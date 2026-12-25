"""Shot 7: a sticky net holds you, then green spit gushes out of the needle and melts it."""
from vessel import *
from skimage.measure import marching_cubes
N=78; SQ=float(os.environ.get('T7Q','.55')); SK=float(os.environ.get('T7','2.06'))      # SK: she starts to suck, you and the camera fly into the needle
CL=np.array([.05,.35,-.50])                                            # middle of the clump
def build(s):
    lights(s); s.view_settings.exposure=.12; ve=Vessel(wall=mat_wall('vw',(.13,.003,.040),(.32,.010,.075),.08,bump=.9,vein=(.05,0,.03)),speed=4,n=70,free=1.5,size=(.40,.50),ymin=1.6); ne=Needle(); ne.put(0,0); he=You(light_=6); c=cam(19,2.0); lit(c,.85); r=np.random.default_rng(12); light('POINT',AXIS.at(40.),240,(1,.30,.45),1.2)
    K=9; m=ve.cr.K[0].materials[0]; ck=[inst(rbc_me(m,f'c{k}',26,60,seed=k,dent=.07),'ck') for k in range(K)]; cp0=CL+np.stack([r.normal(0,.95,K),r.normal(.55,.45,K),r.normal(.0,.62,K)],1); cp0[np.linalg.norm(cp0-CL,axis=1)<.7]*=1.35; ca=r.uniform(0,6.28,(K,3))
    fm=princ('fib',(.92,.70,.42),.25,coat=.9,emis=(1,.70,.35),es=.14,col2=(1.,.90,.70),nscale=6); u=np.linspace(0,1,26); C=[];R=[]; AN=np.concatenate([cp0,CL+nrm(r.normal(0,1,(70,3)))*np.array([.95,.55,.75])*r.uniform(.8,1.9,(70,1))])
    for i in range(420):
        a=AN[r.integers(len(AN))]; o_=AN[np.argsort(np.linalg.norm(AN-a,axis=1))]; b=o_[r.integers(1,9)]; mm=(a+b)/2+nrm((a+b)/2-CL-[0,.12,0])*r.uniform(.05,.30)+r.normal(0,.10,3)+[0,-.10,0]; C.append(((1-u)**2)[:,None]*a+2*(u*(1-u))[:,None]*mm+(u**2)[:,None]*b); R.append(np.exp(r.normal(-4.65,.42))*(1+.8*np.abs(u*2-1)**5)*(1+.10*np.sin(u*40+i)))
    C,R=np.array(C),np.array(R); melt0=np.linalg.norm(C-CL,axis=-1)
    gm=mat_spit('spit',(.20,1.,.05),.50); me=D.meshes.new('goo'); me.materials.append(gm); link(D.objects.new('goo',me)); IN_=glow('POINT',TIP0-ND*1.1,0,(1,.62,.20),.25); GL=glow('POINT',TIP0+[0,-.3,-.4],0,(.35,1,.12),.4); GL2=glow('POINT',CL+[0,-.9,.5],0,(.35,1,.12),.5); n=95; b0=SQ+np.sort(r.uniform(0,.80,n))**1.25; dv=nrm(CL+[0,-.25,.1]-TIP0); sp=r.uniform(5.,8.5,n); dv=nrm(dv+r.normal(0,.20,(n,3))+np.array([0,-.10,.06])); rad=np.exp(r.normal(-1.95,.36,n)).clip(.06,.34)
    k2=300; v2=nrm(r.normal(0,1,(k2,3))+dv.mean(0)*1.5)*r.uniform(2,10,(k2,1)); b2=SQ+r.uniform(.04,.8,k2); r2=np.exp(r.normal(-3.5,.45,k2)).clip(.01,.09); hs=.62
    G=np.stack(np.meshgrid(np.arange(-2.3,2.4,.075),np.arange(-2.2,2.7,.075),np.arange(-2.2,1.6,.075),indexing='ij'),-1).astype(np.float32)
    free=lambda t: float(ss(SQ+.38,SQ+1.1,t))
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-SQ,0); on=t>=SQ; hit=math.exp(-q*5)*on; ve.cells(f,t,4*t); fr=free(t); strain=.05*math.sin(t*34)*(1-fr)*float(ss(0,.3,t)); hp=CL+np.array([strain+.10*fr*math.sin(t*4),-.25-.55*fr,.05-.12*fr-.10*hit]); a=kf(t,(0,-.42),(2.1,.34)); D_=kf(t,(0,3.3),(SQ,3.7),(2.1,3.1)); cp=CL+np.array([math.sin(a)*D_,-math.cos(a)*D_,-.40+.25*t]); lk=np.array([.12,.4,-.02-.10*fr]); w=max(t-SK,0); u=float(np.clip(w/.34,0,1)); uh=min(1.,u*1.55)**2.2; uc=u**2.4; hp=hp*(1-uh)+(TIP0-ND*1.6)*uh; cp=cp*(1-uc)+(TIP0-ND*.10)*uc; lk=lk*(1-ss(0,.45,u))+(TIP0-ND*2.5)*ss(0,.45,u); sh=shk(t,.02+.10*hit+.10*u,12); key(c,f,cp+sh*(1-.8*uc),lk+sh*.5,roll=kf(t,(0,.14),(2.1,-.14))+.9*uc,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,max(.35,float(np.linalg.norm(cp-hp))-.2)); he.put(f,hp,hs*(1-.55*uh),eul=(1.25+.25*math.sin(t*3),.35*math.sin(t*2.2)+1.2*fr*0,.8*t),cam=cp)
        for k,o in enumerate(ck): d=cp0[k]-CL; uk=float(np.clip(w/.34*1.2-.10*(k%3),0,1))**2; key(o,f,(cp0[k]+nrm(d)*(1.3*fr+.25*hit)+np.array([strain*.7,1.5*fr*t*.3,0]))*(1-uk)+(TIP0-ND*1.8)*uk,scale=.50*(1-.6*uk),eul=tuple(ca[k]+np.array([.3,.5,.2])*t*(.4+2*fr)))
        keyv(IN_.data,'energy',f,34*uh); keyv(GL.data,'energy',f,46*on*float(ss(2.2,1.2,t))); keyv(GL2.data,'energy',f,34*float(ss(SQ+.05,SQ+.4,t)))
    def upd(f):
        t=f/FPS; q=max(t-SQ,0); on=t>=SQ; he.shape(t,.06+.10*on*math.exp(-q*2),cup=.15*math.sin(t*8)*(1-free(t)))
        front=(q*3.6); k=ss(front-.1,front+.35,melt0) if on else 1.; Q=R*k*(1+.12*np.sin(t*30+melt0*9)); CC=C+np.array([.05*math.sin(t*34),0,0])*(np.exp(-(melt0/1.2)**2))[...,None]+(0 if not on else np.array([0,0,-.25])*((1-k)*np.exp(-q*2))[...,None]); strands('fib',CC,np.maximum(Q,1e-4),fm,nseg=8)
        if on:
            a=np.maximum(t-b0,0); L=(1-np.exp(-a*3.4))/3.4; P=TIP0+ND*.05+dv*(sp*L)[:,None]+np.array([0,0,-.7])*(a**2)[:,None]; d=P-(CL+[0,-.25,0]); dn=np.linalg.norm(d,axis=1); P=np.where((dn<.70)[:,None],CL+[0,-.25,0]+d/np.maximum(dn,1e-3)[:,None]*.70,P); al=a>0; col=[TIP0+ND*(-.25+.13*j)+dv.mean(0)*0+np.array([.03*math.sin(j+t*30),0,0]) for j in range(4)]; run_=min(1.,q*9)*float(ss(1.45,1.0,q)); st=[TIP0+dv.mean(0)*(.16*j)*run_+.04*np.array([math.sin(j*1.3+t*33),0,math.cos(j*1.1+t*29)])*j*.3 for j in range(13)]
            Dd=balls(G,np.concatenate([col,st,P[al]]),np.r_[[.20]*4,[max(.20*run_*(1-.02*j),.01) for j in range(13)],(rad*np.minimum(1,a*9))[al]*(1+.10*np.sin(t*19+rad[al]*70))],.17).astype(np.float32); V,F,_,_=marching_cubes(Dd,0.,spacing=(.075,)*3); fast_mesh(me,V+G[0,0,0],F[:,::-1])
            a=np.maximum(t-b2,0); L=(1-np.exp(-a*2.6))/2.6; points('gd',TIP0+v2*L[:,None]+dv.mean(0)*.4,r2*(a>0),gm,vel=v2*np.exp(-a*2.6)[:,None]/FPS*(a>0)[:,None])
        else: points('gd',np.tile([0,30.,0],(k2,1)),r2*.01,gm,vel=v2*0)
    return upd
if __name__=='__main__': run('p7',build)
