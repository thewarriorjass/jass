"""Shot 16: the bite swells into a red bump (frames 0-46), then nails come down to scratch and germs jump in (50-130)."""
from cells import *
N=132; CUT=50; S0=float(os.environ.get('T16','.10')); SCR=float(os.environ.get('T16S','2.55'))
def bump(X,Y,b,g,wob=0.): R=np.hypot(X,Y*1.05); return b*(1-.45*g*np.exp(-(R/2.)**4))+1.22*g*np.exp(-(R/(1.62+.10*wob))**3.0)-.10*g*np.exp(-((R-2.3)/.35)**2)-.13*g*np.exp(-(R/.10)**2)+.05*g*np.exp(-((R-.17)/.07)**2)
def redness(sk,g,ice=0.):
    R=np.hypot(sk.X,sk.Y)+.12*noise(sk.P*1.6,3); k=np.clip(g*(.95*np.exp(-(R/1.75)**3)+.30*np.exp(-(R/3.1)**2)),0,1)*(1-ice); m=1-k[...,None]*np.array([-.10,.72,.66]); pale=g*np.exp(-(R/.75)**2)*.25*(1-ice); m=m*(1-pale[...,None])+np.array([1.15,.62,.50])*pale[...,None]; pt=np.exp(-(R/.11)**2)*min(g*3,1); return m*(1-pt[...,None]*np.array([.45,.9,.9]))
def setup_skin(k=130): sk=Skin2(n=620,ext=12.,pw=1.65,sss=.30); return sk
def build(s):
    env('courtyard',.95,rot=.8,sat=1.5,tint=(1.15,.86,.70),ex=.04); sk=setup_skin(); hr=sk.hairs(k=140,free=2.0,L=(.6,1.5)); c=cam(28,2.0); r=np.random.default_rng(13); light('AREA',(-5,-4,4.5),420,(1,.82,.58),1.3,look=(0,0,.6)); light('AREA',(5,1,3),420,(1,.42,.22),1.5,look=(0,0,.6)); light('AREA',(0,6,3.5),520,(1,.66,.40),1.6,look=(0,0,.7)); HL=glow('POINT',(0,-.2,2.2),0,(1,.12,.05),.5)
    fm=mat_finger(); FG=[Finger(1,fm,name=f'fg{k}',res=.07) for k in range(3)]
    gm=mat_pollen(); 
    for n_ in gm.node_tree.nodes:
        if n_.type=='VALTORGB':
            for e,cc in zip(n_.color_ramp.elements,((.02,.22,.01),(.10,.62,.03),(.62,1.,.25))): e.color=(*cc,1)
    pm=[pollen(gm,spikes=k,sub=5,h=.34) for k in (46,70)]; ng=34; GO=[inst(pm[i%2],'germ') for i in range(ng)]; gb=SCR+r.uniform(.0,.50,ng); gx=r.uniform(-.9,1.0,ng); gy=r.normal(-.1,.45,ng); gs=r.uniform(.07,.16,ng); gv=np.stack([r.normal(-.6,.9,ng),r.normal(-.6,.8,ng),r.uniform(2.2,4.6,ng)],1); gw=r.normal(0,6,(ng,3))
    def grow(t): q=max(t-S0,0); return .0 if t<S0 else (1-math.exp(-q*4.2)*math.cos(q*9.5))*(1.+.02*math.sin(t*23))
    def fx(t): q=t-SCR; return kf(t,(CUT/FPS,3.3),(SCR-.55,1.9),(SCR-.03,1.75),(SCR+.20,-1.25),(SCR+.34,1.0),(SCR+.50,-1.05),(SCR+.85,.4),(N/FPS,1.6))
    for f in range(-1,N+2):
        t=f/FPS; g=grow(t); q=max(t-SCR,0); on=t>=SCR
        for k,o in enumerate(FG): y=(-.95,.05,1.08)[k]; press=float(ss(SCR-.28,SCR-.02,t))*float(ss(SCR+1.25,SCR+.62,t)); xx=fx(t)+(-.16,.16,-.02)[k]; hh=1.32*math.exp(-(math.hypot(xx,y)/1.62)**3); zz=lerp(2.75+.25*math.sin(t*3+k),hh+.62,press); key(o.o,f,(xx+.55,y*1.02,zz) if f>=CUT-1 else (0,0,40),eul=(0,.62-.10*press,.03*(k-1)),scale=.80)
        for i,o in enumerate(GO): a=t-gb[i]; al=a>0; a=max(a,0); hz=1.22*math.exp(-(math.hypot(gx[i],gy[i])/1.62)**3)+.05; z=hz+gv[i,2]*a-7.5*a*a; x=gx[i]+gv[i,0]*a*.6; y=gy[i]+gv[i,1]*a*.6; hz2=1.22*math.exp(-(math.hypot(x,y)/1.62)**3); key(o,f,(x,y,max(z,hz2+gs[i]*.6-.10*max(a-.7,0))) if al else (0,0,-3),eul=tuple(gw[i]*min(a,.7)),scale=gs[i]*(1 if al else .01))
        if f<CUT: a=lerp(-.55,.15,float(ss(0,1.6,t))); D_=kf(t,(0,4.2),(S0+.3,5.2),(1.6,4.3)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,1.1),(1.6,1.55))]); lk=np.array([0,0,kf(t,(0,.25),(.5,.80),(1.6,.85))]); rl=kf(t,(0,-.15),(1.6,.08)); fo=D_-1.2; hit=math.exp(-max(t-S0,0)*5)*(t>=S0)
        else: u=t-CUT/FPS; a=lerp(-.72,-.25,float(ss(0,2.6,u))); D_=kf(u,(0,6.0),(1.0,5.2),(2.6,4.2)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(u,(0,1.5),(2.6,1.9))]); lk=np.array([.25,0,kf(u,(0,1.35),(1.0,1.0),(2.6,.85))]); rl=kf(u,(0,.12),(2.6,-.08)); fo=D_-1.0; hit=.6*math.exp(-q*3)*on
        sh=shk(t,.015+.09*hit,13); key(c,f,cp+sh,lk+sh*.5,roll=rl,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,fo); keyv(HL.data,'energy',f,30*g*(.8+.2*math.sin(t*11))*(f<CUT))
    SC_=np.zeros((sk.n,sk.n)); 
    def upd(f):
        t=f/FPS; g=grow(t); sc=np.zeros_like(sk.X); x0=fx(t)
        if t>SCR:
            lo=min(fx(SCR+j*.02) for j in range(int((t-SCR)/.02)+1)) 
            for y in (-.95,.05,1.08): sc=np.maximum(sc,np.exp(-((sk.Y-y*1.0+.05*np.sin(sk.X*7+y))/.075)**2)*ss(lo-.10,lo+.15,sk.X)*ss(1.75,1.35,sk.X))
        press=float(ss(SCR-.10,SCR,t))*float(ss(SCR+1.1,SCR+.6,t)); sk.set(lambda X,Y,b: bump(X,Y,b,g,math.sin(t*23))-.075*sc-press*.20*np.exp(-((X-x0)/.45)**2-(Y/1.5)**2)); m=redness(sk,min(g,1.15)); m=m*(1-sc[...,None]*np.array([.18,.80,.80])); sk.colour(m)
    return upd
if __name__=='__main__': run('p16',build)
