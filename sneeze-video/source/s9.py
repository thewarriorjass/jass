"""Shot 9: CHOO. Shot out of the nose at full speed in a storm of droplets."""
from w import *
N=44; OUT=26
PATH=Path([(0,0,0),(-.9,-9,.8),(1.3,-19,.2),(-.8,-30,1.2),(.4,-41,.3),(0,-52,0),(0,-62,0)])
LEN=52.
def pos_s(t): return 1.5+34*t+26*t*t
def rad(S,T): return (2.75+.30*np.cos(2*T+.12*S)+.22*np.sin(3*T-.3*S)+.16*np.sin(S*.9))*(1-.16*np.exp(-((S-47)/3.5)**2))+.9*np.clip((S-49)/3,0,1)**2
def build(s):
    world((1,1,1),1.15,f'{HERE}/tex/garden2.hdr',rot=.2); s.view_settings.exposure=.05; s.render.motion_blur_shutter=.26; r=np.random.default_rng(12); m=tissue(tint=(1.,.60,.66),sat=1.25,glow=.16,glow_col=(1,.05,.08),veins=.4); tunnel(PATH,rad,m,s1=LEN,ns=620,nt=200,uv=(2,.085),disp=lambda V,S,T:.28*fbm(V*.8,3))
    n=300; sr=r.uniform(4,49,n); th=r.uniform(0,6.28,n); L=r.uniform(1.1,2.2,n); u=np.linspace(0,1,12); C=np.zeros((n,12,3)); sd=r.normal(0,.3,n)
    for i in range(n): R=rad(sr[i],th[i])*1.04; rr=R-L[i]*np.sin(u*1.1)*.42; a=th[i]+sd[i]*u; C[i]=PATH.pos(np.full(12,sr[i])+L[i]*1.25*u**1.3,rr*np.cos(a),rr*np.sin(a))
    strands('hairs',C,(1-u**1.5*.93)[None]*r.uniform(.026,.055,n)[:,None],princ('hair',(.035,.014,.008),.22,coat=.6,rim=(1,.7,.4),rim_s=.5),nseg=6)
    c=cam(13); light('POINT',(0,.3,.2),85,(1,.80,.62),.3,parent=c); light('POINT',(0,.2,-7),420,(1,.93,.75),.6,parent=c); light('POINT',(1.4,-1,-3),90,(.35,1,.3),.4,parent=c)
    k=1500; off=r.uniform(.8,30,k)**1.0; aa=r.uniform(0,6.28,k); qq=np.sqrt(r.uniform(.04,1,k))*2.0; vv=r.uniform(-.28,.22,k); rr_=np.exp(r.normal(-3.3,.55,k)).clip(.012,.16); wa=glassy('water',(.86,.97,1),body=.16,mixc=(.80,.95,1)); sn=princ('sn',(.35,.72,.03),.12,coat=1,emis=(.35,.75,.03),es=.25,col2=(.80,.92,.15)); g=r.random(k)<.24
    # snot strings
    ks=46; so=r.uniform(2,22,ks); sa=r.uniform(0,6.28,ks); sq=r.uniform(.5,1.7,ks); sl=r.uniform(.8,2.6,ks); sv=r.uniform(-.2,.2,ks); ph=r.uniform(0,6.28,(ks,2)); us=np.linspace(0,1,22); po=inst(pollen(mat_pollen()),'pollen'); smo=None
    end=PATH.at(LEN)
    for f in range(-1,N+2):
        t=f/FPS; sc=pos_s(t); x=max(0,sc-LEN+2); sh=shk(t,.10,14); b=1 if sc<LEN else 0; key(c,f,PATH.pos(np.array([min(sc,60)]),.35*math.sin(t*9),.30*math.cos(t*8))[0]+np.array([0,-max(0,sc-60),0])+sh,PATH.at(min(sc+5,61.))+np.array([0,-max(0,sc+5-61.),0]),roll=t*2.7-.4,up=(0,0,1)); hs=sc+2.7; key(po,f,PATH.pos(np.array([min(hs,60)]),.55*math.sin(t*11),-.35+.3*math.cos(t*9))[0]+np.array([0,-max(0,hs-60),0]),eul=(t*11,t*8,t*5),scale=.36)
    def P(ss_,q,a): e=np.maximum(ss_-60,0); return PATH.pos(np.minimum(ss_,60),q*np.cos(a),q*np.sin(a))+np.stack([0*e,-e,0*e],-1)
    def upd(f):
        t=f/FPS; h=1/FPS
        def drops(t_): S_=pos_s(t_)+off+vv*26*(t_-.6); spread=1+.12*np.maximum(S_-LEN,0); return P(np.maximum(S_,.2),qq*np.clip(rad(S_,aa)/2.9,.8,1.)*spread,aa+t_*3.1)
        X=drops(t); W=(drops(t+h/2)-drops(t-h/2)); points('wat',X[~g],rr_[~g],wa,vel=W[~g]); points('sno',X[g],rr_[g]*1.25,sn,vel=W[g]); 
        S_=pos_s(t)+so+sv*20*(t-.6); C=[];R=[]
        for i in range(ks): s1=S_[i]+us*sl[i]; w=.18*np.sin(us*7+ph[i,0]+t*15); C.append(P(np.maximum(s1,.2),np.full(22,sq[i])+w,sa[i]+t*3.1+.25*np.sin(us*5+ph[i,1]+t*12))); R.append(.012+.055*np.abs(np.sin(us*9+ph[i,1]))**3*np.sin(np.pi*us)**.5+.05*np.exp(-((us-.95)/.07)**2)+.05*np.exp(-((us-.05)/.07)**2))
        C=np.array(C); strands('str',C,np.array(R),sn,nseg=8); velocity(D.meshes['str'],np.repeat(((P(np.maximum(S_[:,None]+us[None]*sl[:,None]+34/FPS+52*t/FPS,.2),sq[:,None]*np.ones(22),(sa[:,None]+t*3.1)*np.ones(22))-P(np.maximum(S_[:,None]+us[None]*sl[:,None],.2),sq[:,None]*np.ones(22),(sa[:,None]+t*3.1)*np.ones(22)))).reshape(-1,3),8,0))
    return upd
if __name__=='__main__': run('s9',build)
