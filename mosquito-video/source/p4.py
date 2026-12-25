"""Shot 4: the two saw needles rip through the skin, chips fly."""
from p3 import *
N=48; CUT0=.10
import p3; p3.TZ,p3.TN,p3.TH_=.40,17,.17
def build(s):
    env('sunrise',.55,rot=1.1,sat=1.6,tint=(1.35,.80,.42),ex=.05); M_=mats(); sk=Skin2(n=620,ext=4.6,pw=1.7,tone=(.78,.46,.32),amp=.05); sk.o.scale=(2.3,)*3; hr=sk.hairs(k=26,free=1.3,L=(.4,.9),lim=4.2); hr.parent=sk.o; c=cam(30,1.7); r=np.random.default_rng(8); H=[]
    light('AREA',(-4.5,-3.5,3.4),360,(1,.72,.36),1.1,look=(0,0,.4)); light('AREA',(4,-1,3),260,(1,.45,.22),1.2,look=(0,0,.4)); light('AREA',(.5,5,2.6),800,(1,.62,.25),1.5,look=(0,0,.5)); gl=glow('POINT',(0,0,-.35),0,(1,.12,.04),.2)
    for k,(x,kd) in enumerate(((-.26,4),(.26,4),(0,0),(.0,2))): P,F=sty(kd); me=D.meshes.new(f'q{k}'); fast_mesh(me,P*1.65*[1 if k!=0 else -1,1,1],F if k else F[:,::-1]); me.materials.append(M_[kd]); o=inst(me,f'q{k}'); H.append((o,x,k))
    nc=150; cm=princ('chip',(.86,.50,.34),.5,coat=.3,sss=.4,sss_s=.08,col2=(.95,.72,.52),nscale=4,bump=.8,bscale=9); cme=[ico(f'chip{j}',cm,3,disp=lambda p,j=j:1+.45*math.sin(p.x*3.1+j)*math.cos(p.y*2.7+2*j)) for j in range(4)]; CH=[inst(cme[i%4],'chip') for i in range(nc)]; b0=r.uniform(CUT0,N/FPS-.1,nc); an=r.uniform(0,6.28,nc); sp=r.uniform(1.6,5.5,nc); vz_=r.uniform(3.,8.5,nc); sz=np.exp(r.normal(-3.0,.5,nc)).clip(.018,.13); rot=r.normal(0,9,(nc,3))
    st=lambda t: float(ss(CUT0,1.3,t)); saw=lambda t,k: .34*math.sin(t*2*math.pi*7.5+k*math.pi)
    for f in range(-1,N+2):
        t=f/FPS; d=st(t); on=float(ss(CUT0-.06,CUT0+.03,t))
        for o,x,k in H: key(o,f,(x*(1+.5*d),-.05*k if k<2 else .12+.05*k,8.55+1.35-2.55*d*(1 if k<2 else .72)+(.30 if k>1 else 0)+(saw(t,k)*on if k<2 else 0)),eul=(.10+.03*math.sin(t*40+k),x*.30,0))
        for i,o in enumerate(CH): q=t-b0[i]; al=q>0; q=max(q,0); p=np.array([(-.4 if i%2 else .4)*(1+.5*d)+math.cos(an[i])*sp[i]*q,-.15+math.sin(an[i])*sp[i]*q-1.2*q,.05+vz_[i]*q-13*q*q]); key(o,f,p if al else (0,0,-3),scale=tuple(sz[i]*np.array([1,1,.45])*(1 if al else .01)),eul=tuple(rot[i]*q))
        a=kf(t,(0,-.62),(1.6,.30)); D_=kf(t,(0,4.9),(1.6,3.7)); lk=np.array([.0,0,kf(t,(0,1.05),(1.6,.40))]); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,.95),(1.6,1.05))]); sh=shk(t,.02+.06*on,15); key(c,f,cp+sh,lk+sh*.6,roll=kf(t,(0,-.20),(1.6,.14)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-.25); keyv(gl.data,'energy',f,34*d)
    lz=lambda X,Y,w,L: np.exp(-(X/w)**2)*np.clip(1-(np.abs(Y)/L)**2,0,1)**.7
    def upd(f):
        t=f/FPS; d=st(t); on=float(ss(CUT0-.06,CUT0+.03,t)); w=.055+.10*d; L=.10+.62*d
        def shp(X,Y,b): x=np.abs(X)-.13*(1+.5*d); g=lz(x,Y+.02,w,L); return b-1.05*d**.5*g+.13*on*np.exp(-((np.abs(x)-w*1.5)/.055)**2)*np.clip(1-(np.abs(Y)/(L*1.25))**2,0,1)*(1+.5*np.sin(Y*30+t*47))+.03*on*math.sin(t*94)*np.exp(-np.hypot(X,Y)*2)
        sk.set(shp); x=np.abs(sk.X)-.13*(1+.5*d); g=np.clip(lz(x,sk.Y+.02,w*1.5,L*1.15)*1.5,0,1)*on; red=np.exp(-np.hypot(sk.X,sk.Y*.8)*1.6)*.55*d; m=1-(g[...,None]*np.array([.45,.97,.96])); m=m*(1-red[...,None]*np.array([.05,.62,.60])); sk.colour(m)
    return upd
if __name__=='__main__': run('p4',build)
