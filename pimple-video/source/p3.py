"""Shot 3: surfing up the hair, straight for daylight."""
from w2 import *
N=64
PATH=Path([(0,0,0),(.5,-6,.3),(-1.0,-13,1.0),(.8,-21,2.0),(1.2,-29,2.2),(-.5,-37,3.2),(-.4,-46,4.),(0,-56,4.6),(0,-66,5)])
def rad(S,T): return 2.55+.22*np.cos(2*T+.12*S)+.16*np.sin(3*T-.3*S)+.16*np.abs(np.sin(S*1.15))**.6-.3*ss(50,58,S)
def hairc(S): return .55*np.sin(S*.16),.35*np.cos(S*.13)
def hair_shaft(path,s0,s1,rr=.50,n=700,nt=72,hc=hairc,name='shaft'):
    """hair with overlapping cuticle scales"""
    S=np.linspace(s0,s1,n); th=np.linspace(0,2*np.pi,nt,endpoint=False); a,b=hc(S); SS,TT=np.meshgrid(S,th,indexing='ij'); w=.35*noise(np.stack([np.cos(TT)*1.6,np.sin(TT)*1.6,SS*.9],-1),4)+.12*noise(np.stack([np.cos(TT)*5,np.sin(TT)*5,SS*2],-1),6); u=(SS/.62+w*1.6)%1.; R=rr*(1+.13*(1-u)**1.0-.02*u+.02*np.sin(TT*3)); R=R*(1-.10*np.exp(-(u/.08)**2)); V=path.pos(SS,a[:,None]+R*np.cos(TT),b[:,None]+R*np.sin(TT)); idx=np.arange(n*nt).reshape(n,nt); p,q=idx[:-1],idx[1:]; F=np.stack([p,np.roll(p,-1,1),np.roll(q,-1,1),q],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); me=D.meshes.new(name); fast_mesh(me,V.reshape(-1,3),F); me.materials.append(princ(name+'m',(.050,.016,.007),.22,coat=.9,rim=(1.,.42,.12),rim_s=.30,col2=(.13,.04,.012),nscale=2.5,bump=.25,bscale=16)); return link(D.objects.new(name,me))
def build(s):
    world((.02,.0,.01),1); s.view_settings.exposure=.25
    m=hue(tissue(tint=(1.,.62,1.),sat=1.2,val=1.1,glow=.12,glow_col=(1,.08,.35),veins=.25,bump=.8),.44); tunnel(PATH,rad,m,ns=800,nt=240,uv=(2,.10),disp=lambda V,S,T:.20*fbm(V*.9,3)+.06*noise(V*4)); hair_shaft(PATH,0,PATH.L,.50,1500)
    g=mat_gold('oil',.30); r=np.random.default_rng(5)
    # oil film streaks sliding along the hair and beads on the walls
    k=150; s0=r.uniform(1,62,k); u=np.linspace(0,1,16); th=r.uniform(0,6.28,k); L=r.uniform(1.0,4.,k); C=np.zeros((k,16,3))
    for i in range(k): S=s0[i]+u*L[i]; a,b=hairc(S); an=th[i]+.25*np.sin(u*4+i); C[i]=PATH.pos(S,a+.53*np.cos(an),b+.53*np.sin(an))
    strands('film',C,(np.sin(np.pi*np.clip(u,.02,.98))**.5)[None]*r.uniform(.03,.085,k)[:,None],g,nseg=8)
    k=340; S=r.uniform(1,62,k); th=r.uniform(0,6.28,k); points('beads',PATH.pos(S,(rad(S,th)-.12)*np.cos(th),(rad(S,th)-.12)*np.sin(th)),np.exp(r.normal(-2.3,.45,k)).clip(.04,.26),g)
    k=700; S=r.uniform(0,62,k); th=r.uniform(0,6.28,k); q=np.sqrt(r.uniform(.12,1,k))*2.1; points('dust',PATH.pos(S,q*np.cos(th),q*np.sin(th)),r.uniform(.008,.026,k),emit('dust',(1,.72,.30),2.4))
    # friends: other drops racing along
    fr=[Hero(f'fr{i}',4,g,False) for i in range(5)]; he=Hero(); c=cam(14); ex=inst(ico('exit',emit('exit',(.55,.88,1),7.),5)); ex.location=PATH.at(64.); ex.scale=(2.6,)*3
    light('POINT',(0,.5,-1.2),34,(1,.72,.55),.25,parent=c); light('POINT',(.3,.9,-6.5),300,(.35,.80,1),.4,parent=c); light('POINT',(-1.0,-.6,-3.4),90,(1,.25,.50),.3,parent=c); hl=glow('POINT',(0,0,0),14,(1,.55,.10),.2); light('POINT',PATH.at(58.),2600,(.45,.85,1),1.)
    st=lambda t:2.5+22*t+4.2*t*t
    for f in range(-1,N+2):
        t=f/FPS; sc=st(t); a,b=hairc(np.array([sc])); ca=1.15+t*1.5+.5*math.sin(t*2.5); cr=1.45; sh=shk(t,.05,8); pos=PATH.pos(np.array([sc]),a+cr*np.cos(ca)*1.0,b+cr*np.sin(ca)*.95)[0]+sh; hs=sc+2.55; ha,hb=hairc(np.array([hs])); an=ca+.55*math.sin(t*6.2)-.35; up=PATH.at(sc,PATH.B); hp=PATH.pos(np.array([hs]),ha+(.92+.10*math.sin(t*13))*np.cos(an),hb+(.92+.10*math.sin(t*13))*np.sin(an))[0]; lk=lerp(PATH.at(sc+5.5),hp,.45); key(c,f,pos,lk,roll=.55*math.sin(t*2.7)+.3*t,up=up); he.put(f,hp,.36); key(hl,f,hp+(pos-hp)*.35)
        for i,o in enumerate(fr): q_=sc+4.5+i*2.6+1.2*math.sin(t*2+i); A,B=hairc(np.array([q_])); w=i*2.1+t*(2.2+.4*i); o.put(f,PATH.pos(np.array([q_]),A+.80*np.cos(w),B+.80*np.sin(w))[0],.16+.03*(i%3))
    def upd(f):
        t=f/FPS; ax=PATH.at(st(t)+2.5,PATH.T); he.shape(t,.09,axis=ax,st=1.12+.10*math.sin(t*13),tail=.55); [o.shape(t+i,.08,axis=ax,st=1.25,tail=.8) for i,o in enumerate(fr)]
    return upd
if __name__=='__main__': run('p3',build)
