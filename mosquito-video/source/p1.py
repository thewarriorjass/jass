"""Shot 1: a mosquito stands on your skin, right above the vessel you live in. She stabs, we dive after the needle."""
from cut import *
LND=.34
N=84; STAB=float(os.environ.get('STAB','1.62')); YC=-1.12; SC=1.32; BY=YC-.035+.915*SC
YW=math.radians(float(os.environ.get('YAWT','0'))); vy_=-.95-BY; OX,OY=(math.sin(YW)*vy_,-.95-math.cos(YW)*vy_-BY) if YW else (0.,0.)      # thumbnail pose: turned sideways, full of blood
def build(s):
    env('forest',.85,rot=.95,sat=1.45,ex=.06); cu=Cut(yc=YC); cu.sk.hairs(k=80,free=1.6,L=(.4,.9),ymin=YC+.15); m=Mosq(); m.dirn=np.array([0,0,-1.]); B=m.B; B.scale=(SC,)*3
    light('AREA',(-4,-6,5),380,(1,.84,.62),1.4,look=(0,-1,1.4)); light('AREA',(5,-1,4),420,(.72,.88,1),1.6,look=(0,-.5,1)); light('AREA',(.5,5,3.4),420,(1,.74,.45),1.6,look=(0,0,1.4)); light('AREA',(0,-7,-3.4),55,(1,.50,.38),2.5,look=(0,-1,-1.6)); c=cam(float(os.environ.get('LN','20.5')),2.0); r=np.random.default_rng(2); n=70; cr=Crowd(n,seed=3,size=(.27,.33)); x0=r.uniform(-7,7,n); a=r.uniform(0,6.28,n); q=np.sqrt(r.random(n)); he=You(light_=1.6); V0=2.3
    for o in (): pass
    glow('POINT',(-2.2,YC-.15,-1.55),9,(1,.16,.08),.3); glow('POINT',(2.2,YC-.15,-1.6),9,(1,.16,.08),.3)
    k=160; pr=np.stack([r.uniform(-6,6,k),r.uniform(-.2,.5,k)+YC,r.uniform(-.5,.5,k)],1); pm=princ('plt',(.95,.72,.42),.3,coat=.6,sss=.3)
    for f in range(-1,N+2):
        t=f/FPS; st=float(ss(STAB,STAB+.10,t)); air=max(0.,1-t/LND)**1.15; ql=max(t-LND,0); sq=-.17*math.exp(-ql*8)*math.cos(ql*24)*(t>=LND)*(1-st); tap=.13*max(0.,math.sin((t-.72)*13.5))*float(ss(.70,.76,t))*float(ss(STAB-.36,STAB-.42,t)); an=.03*math.sin(t*7)*(1-st)+tap+sq+.56*air+.20*float(ss(STAB-.30,STAB-.04,t))*(1-st); z=2.46+an-1.16*st; j=1-st; key(B,f,(.38*air+OX,BY+OY+.35*air+.03*math.sin(t*5)*j,z),eul=(j*(.02+.05*math.sin(t*4))-.28*air+.5*tap,j*.02*math.sin(t*3)+.22*air,j*.05*math.sin(t*2.3)+YW)); fl=float(ss(LND+.26,LND-.02,t)); m.wing(f,.15+.75*fl,(.9*math.sin(f*2.4)*fl))
        kick=math.exp(-max(t-STAB,0)*5)*(t>=STAB); hp=np.array([-.62+.42*t*.6+.05*math.sin(t*8)+.10*kick*math.sin(t*40),YC-.02,vz(-.3)+.06*math.sin(t*6)-.16*st]); hs=.40
        P=np.stack([(x0+V0*t+7)%14-7,YC+.42-.55*q*0+.42*q*np.sin(a)*.9,np.zeros(n)],1); P[:,2]=vz(P[:,0])+.50*q*np.cos(a)+.03*np.sin(t*5+a); P[:,1]=np.maximum(P[:,1],YC+.18); d=P-hp; L=np.linalg.norm(d*[1,.8,1],axis=1); P+=d/L[:,None]*np.clip(.66-L,0,1)[:,None]; P[:,2]=vz(P[:,0])+np.clip(P[:,2]-vz(P[:,0]),-.46,.46); jump=np.abs((x0+V0*t+7)%14-(x0+V0*(t-1/FPS)+7)%14)>7; cr.put(f,t,P,1.); 
        g=float(ss(STAB-.02,N/FPS-.12,t)); u0=float(ss(0,STAB,t)); tp=math.exp(-ql*7)*(t>=LND); cp=np.array([2.1-2.2*u0,-5.85+.50*u0,1.15-.28*u0]); lk=np.array([.04,-1.,float(os.environ.get('LZ','.98'))+.14*u0]); c2=hp+np.array([.30,-1.95,-.10]); cp=lerp(cp,c2,g); lk=lerp(lk,hp+[.10,0,.18],g); sh=shk(t,.012+.12*kick+.07*tp,11); key(c,f,cp+sh,lk+sh*.4,roll=-.15+.19*u0-.12*g,up=(0,0,1)); face=np.array([0,-1.05,z-.1]); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lerp(face+[0,-.25,-.8],hp,g)))); keyv(c.data.dof,'aperture_fstop',f,lerp(3.4,2.2,g)); he.put(f,hp,hs,eul=(1.10+.30*math.sin(t*2.6),.35*math.sin(t*3),.6*t),cam=cp)
    ft=FEET*[1.15,1.1,1]+np.array([0,.0,0]); ft[0]=(1.72,-.98,0); ft[1]=(-1.66,-.95,0); sk=cu.sk
    if YW: d_=ft[:,:2]-[0,-.95]; ft[:,:2]=np.array([0,-.95])+np.stack([d_[:,0]*math.cos(YW)-d_[:,1]*math.sin(YW),d_[:,0]*math.sin(YW)+d_[:,1]*math.cos(YW)],1); ft[:,1]=np.maximum(ft[:,1],YC+.16); m.fill(1.)
    for i in range(6): ft[i,2]=sk.Z[np.searchsorted(sk.X[:,0],ft[i,0]),np.searchsorted(sk.Y[0],ft[i,1])]+.01
    def upd(f):
        t=f/FPS; s.frame_set(f); st=float(ss(STAB,STAB+.10,t)); m.mouth(1.0*st+.05*float(ss(STAB-.3,STAB,t))*(1-st)); air=max(0.,1-t/LND)**1.15; fe=ft.copy(); fe[:,:2]=ft[:,:2]*(1-.34*air)+np.array([.38,.35])*air; fe[:,2]+=.72*air; m.legs(fe,knee=1-.12*st); he.shape(t,.05+.08*st,cup=.10*math.sin(t*5)); dn=float(ss(STAB,STAB+.08,t)); tip=np.array([0,-.95]); x=(t-STAB)
        cu.flat((lambda X,Y,b:b-(.16*dn*np.exp(-np.hypot(X,Y-tip[1])/.34)+.05*math.exp(-max(x,0)*6)*np.sin(np.hypot(X,Y-tip[1])*6-x*38)*np.exp(-np.hypot(X,Y+1)*.5))) if x>0 else (lambda X,Y,b:b+.045*math.exp(-(t-LND)*7)*np.sin(np.hypot(X,Y+.4)*6-(t-LND)*34)*np.exp(-np.hypot(X,Y+.4)*.45)) if t>=LND else None)
        if x>0: Z=cu.top(cu.x)[:,None]-cu.Dp+cu.adj; V=cu.V0.copy(); V[...,2]+=(Z-cu.Z)*np.exp(-cu.Dp*1.2); cu.me.vertices.foreach_set('co',V.astype(np.float32).ravel()); cu.me.update()
    return upd
if __name__=='__main__': run('p1',build)
