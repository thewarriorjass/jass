"""Shot 10: the body believes it. Three quick beats on the same red face: SWEAT, TEARS, SNOT."""
from hot import *
import r8
S2=float(os.environ.get('R10TEARS','1.7')); S3=float(os.environ.get('R10SNOT','2.4')); N=int(os.environ.get('R10N','110'))
def snot(name='snotm'):
    m=glassy(name,(.72,1.,.22),body=.62,ior=1.33,mixc=(.42,.80,.05)); return m
def build(s):
    env('sunset',1.0,rot=4.7,sat=1.5,ex=.05); s.cycles.transmission_bounces=5; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(10); H=r8.head(s); g=H['g']; r8.redden(H,20,k=.80); r8.vis(H['open'],0,False); V=H['VA']; K_=V[(V[:,1]<3.2)]; T=cKDTree(K_[:,[0,2]])
    def fy(x,z): d,i=T.query(np.stack([np.ravel(x),np.ravel(z)],1),k=6); return np.where(d[:,0]<.6,K_[i,1].mean(1),99.).reshape(np.shape(x))
    light('AREA',(-7,-9,7),1500,(1,.80,.55),3,look=(0,0,1)); light('AREA',(9,2,6),1500,(.45,.72,1),3,look=(0,0,2)); light('AREA',(0,9,10),1500,(1,.55,.35),3,look=(0,2,3)); light('AREA',(0,-14,-4),240,(1,.85,.75),3,look=(0,0,0)); c=cam(38,2.4); wm=glassy('sweat',(.80,.94,1.),body=.16,ior=1.33,mixc=(.45,.80,1.)); tm=glassy('tear',(.62,.88,1.),body=.34,ior=1.33,mixc=(.16,.62,1.))
    # sweat: beads that grow and run down
    n=520; x=r.uniform(-3.6,3.6,n); z=np.where(r.random(n)<.45,r.uniform(3.6,6.0,n),r.uniform(-5.2,1.4,n)); ok=(np.hypot(x/1.3,(z+2.6)/1.2)>1.)&~((np.abs(z-2.5)<1.25)); x,z=x[ok],z[ok]; n=len(x); R=np.exp(r.normal(-2.15,.42,n)).clip(.05,.30); st=r.uniform(-.3,1.6,n); run_=r.random(n)<.35
    # tears: two fountains and wet streams under the glasses
    m=1500; sg=np.where(np.arange(m)%2==0,1.,-1.); tl=r.uniform(0,N/FPS+1,m); tv=np.stack([sg*(3.4+r.normal(0,.55,m)),-2.3+r.normal(0,.5,m),5.4+r.normal(0,.6,m)],1); tr=np.exp(r.normal(-2.35,.40,m)).clip(.04,.17); TD=Drops(m,tm,'tears'); fl=princ('fl',(1,1,1),.5)
    sm=snot(); wb=ico('bubble',glassy('bubm',(.86,1.,.55),body=.10,ior=1.12,mixc=(.6,1.,.2)),5); bo=inst(wb,'bub'); bo.parent=g
    for f in range(-1,N+2):
        t=f/FPS; B=2 if t>=S3-1e-6 else 1 if t>=S2-1e-6 else 0; u=t-(0,S2,S3)[B]; key(g,f,(.03*math.sin(t*50),0,0),eul=(.03+.02*math.sin(t*41),.03*math.sin(t*3),.06*math.sin(t*2.4)))
        if B==0: cp=np.array([kf(u,(0,-5.6),(1.7,-3.8)),kf(u,(0,-11.5),(.16,-9.2),(1.7,-8.2)),kf(u,(0,4.2),(1.7,2.6))]); lk=np.array([-.2,0,kf(u,(0,3.2),(1.7,2.2))]); rl=.10
        elif B==1: cp=np.array([.3,kf(u,(0,-15.),(.14,-18.5),(1.2,-17.2)),.6]); lk=np.array([0,0,1.7]); rl=-.05
        else: cp=np.array([kf(u,(0,2.2),(1.3,.9)),kf(u,(0,-7.2),(.14,-8.8),(1.3,-8.0)),-3.0]); lk=np.array([.1,0,-2.3]); rl=.06
        sh=shk(t,.03+.22*math.exp(-u*9),12); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-np.array([lk[0],-1.1,lk[2]])))); keyv(c.data.dof,'aperture_fstop',f,3.2)
    def upd(f):
        t=f/FPS; s.frame_set(f); M=np.array(g.matrix_world); W=lambda P:P@M[:3,:3].T+M[:3,3]; B=2 if t>=S3-1e-6 else 1 if t>=S2-1e-6 else 0
        a=np.maximum(t-st,0)*1.5+.25*(B>0); gr=np.clip(a*3.,0,1); zz=z-np.where(run_,np.maximum(a-.35,0)**1.4*2.6,0); y=fy(x,zz); P=np.stack([x,y+R*.12,zz],1); vs=(y<50)&~((np.abs(zz-2.5)<1.25)&(np.abs(x)<3.6))&(np.hypot(x/1.25,(zz+2.6)/.9)>1.); points('swt',W(P),R*gr*vs+1e-5,wm)
        q=t-S2; a=(t-tl); on=(q>=0)&(a>=0)&(tl>=S2-.02); e=np.where(on,a,0); P=np.stack([sg*2.55,0*e-1.15,0*e+1.75],1)+tv*e[:,None]-np.array([0,0,8.8])*(e*e)[:,None]; TD.set(W(P),tr*on*(e<1.6)*(1+.5*e)+1e-5,(tv-np.array([0,0,17.6])*e[:,None])*on[:,None],k=.055,mx=1.4)
        zt=np.linspace(1.5,-6.2,60); S=[];RR=[]
        for k_,(x0,w0,sp) in enumerate(((1.35,.17,9),(2.35,.24,11),(2.9,.13,7),(-1.45,.20,10),(-2.3,.25,8),(-2.95,.12,12))):
            L=float(np.clip(q*sp/7.7,0,1)); xx=x0+.18*np.sin(zt*1.2+k_)+.10*np.sign(x0)*(1.5-zt)*.5; yy=fy(xx,zt); yy=np.where(yy>50,2.,yy); from scipy.ndimage import gaussian_filter1d as gf; yy=gf(yy,1.5); S.append(np.stack([xx,yy-.03,zt],1)); RR.append(w0*np.clip((L-(1.5-zt)/7.7)*12,0,1)*(1+.22*np.sin(zt*3.+t*16+k_))+1e-4)
        strands('strm',np.stack([W(p) for p in S]),np.array(RR)*(q>=0)+1e-5,tm,nseg=12)
        q=t-S3; L1=2.9*(1-math.exp(-max(q,0)*2.6))*(1+.10*math.sin(q*9)); L2=1.7*(1-math.exp(-max(q,0)*3.4)); u=np.linspace(0,1,50); C=[];RR=[]
        for x0,L,k_ in ((.48,L1,0.),(-.46,L2,2.)): sw=.16*np.sin(t*5+k_-u*2.4)*u**1.5; C.append(np.stack([x0+sw+.08*u,-1.02-.55*u*(1-u)-.18*u,-.72-L*u],1)); RR.append((.17-.115*np.sin(np.clip(u*1.12,0,1)*np.pi)**.6+.17*np.exp(-((u-.93)/.075)**2))*np.sqrt(np.clip((1-u)/.05,0,1)))
        strands('snt',np.stack([W(p) for p in C]),np.array(RR)*(q>=0)+1e-5,sm,nseg=16); b=float(np.clip((q-.12)/.62,0,1)); pop=q>.86; bo.location=(-.62,-1.22-.55*b,-.72-.1*b); bo.scale=(max(.72*b**.7*(1+.05*math.sin(t*30)),.001),)*3 if (q>.12 and not pop) else (.001,)*3
    return upd
if __name__=='__main__': run('r10',build)
