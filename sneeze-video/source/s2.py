"""Shot 2: flight through the nose-hair forest. 0..n frames"""
from w import *
N=66
PATH=Path([(0,0,0),(.4,-6,.3),(-1.3,-12,1.2),(.6,-18,2.4),(1.6,-24,2.2),(-.4,-30,3.4),(-1.6,-37,4.),(0,-44,4.6),(0.5,-52,5)])
def rad(S,T): return 2.85+.30*np.cos(2*T+.12*S)+.22*np.sin(3*T-.3*S)+.18*np.sin(S*.9)
def build(s):
    world((.02,.0,.01),1); s.view_settings.exposure=.35
    m=tissue(tint=(1.,.72,.78),sat=1.2,val=1.05,glow=.10,glow_col=(1,.05,.10),veins=.35)
    tunnel(PATH,rad,m,ns=700,nt=220,uv=(2,.085),disp=lambda V,S,T:.30*fbm(V*.8,3)+.05*noise(V*4))
    # hairs: rooted in the wall, curving towards the flight line
    r=np.random.default_rng(5); n=420; sr=r.uniform(3,51,n); th=r.uniform(0,6.28,n); L=r.uniform(1.5,3.0,n); u=np.linspace(0,1,14); C=np.zeros((n,14,3)); lean=r.uniform(.5,1.6,n); side=r.normal(0,.5,n)
    for i in range(n):
        R=rad(sr[i],th[i])*1.04; rr=R-L[i]*np.sin(u*1.35)/np.sin(1.35)*.92; a=th[i]+side[i]*u**1.6*.8; C[i]=PATH.pos(np.full(14,sr[i])+lean[i]*u**1.8,rr*np.cos(a),rr*np.sin(a))
    hm=princ('hair',(.035,.014,.008),rough=.22,coat=.6,rim=(.15,.65,1.),rim_s=.55); strands('hairs',C,(1-u**1.5*.93)[None]*r.uniform(.028,.062,n)[:,None],hm,nseg=7)
    # dew beads on the hairs
    k=r.integers(0,n,260); q=r.integers(4,13,260); points('dew',C[k,q],r.uniform(.03,.10,260),glassy('dew',(.8,1,1),body=.25,mixc=(.5,.95,1)))
    # dust streaming past
    ds=r.uniform(0,52,900); da=r.uniform(0,6.28,900); dr=np.sqrt(r.uniform(0,1,900))*2; points('dust',PATH.pos(ds,dr*np.cos(da),dr*np.sin(da)),r.uniform(.006,.022,900),emit('dust',(1,.85,.5),2.2))
    c=cam(15,None); c.data.dof.use_dof=False; p=inst(pollen(mat_pollen()),'pollen')
    light('POINT',(0,.4,-1.6),30,(1,.70,.55),.25,parent=c); L2=light('POINT',(0,.6,-6.5),330,(.25,.75,1),.4,parent=c); L3=light('POINT',(1.0,-.6,-3.4),95,(1,.25,.45),.3,parent=c)
    prev=None
    for f in range(-1,N+2):
        t=f/FPS; sc=3.5+ (f/N)*36; b=kf(t,(0,0),(.62,0),(.80,-1.15),(1.12,-1.15),(1.34,1.15),(1.75,1.15),(2.0,0)) # dodge left, dodge right
        pos=PATH.pos(sc,b*.42+shk(t,.05,7)[0],.10+shk(t,.05,7,3)[1]); look=PATH.pos(sc+4.2,b*.40,-.05); up=PATH.at(sc,PATH.B); key(c,f,pos,look,roll=-b*.42+.05*math.sin(t*5),up=up)
        pp=PATH.pos(sc+2.3,b*.80+.15*math.sin(t*6),-.32+.15*math.cos(t*5)); key(p,f,pp,eul=(t*5,t*3.4,t*2),scale=.36)
if __name__=='__main__': run('s2',build)
