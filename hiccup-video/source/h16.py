"""Shot 16: next trip: a yawn that gets bigger and bigger. Shot 17 (from B0): subscribe, one more yawn, and HIC!"""
from air import *
B0=int(ENV('H16B0',60)); HI=ENV('H16HIC',2.); Y1=ENV('H16Y',.9); N=int(ENV('H16N',130)); WA=(B0-6)/FPS; YW=['shut','yw1','yw2','yw3','yw4']
def build(s):
    world((.10,.03,.22),1.); s.view_settings.exposure=.10; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(6); p=Person(extra=YW[1:],shirt=dict(col=(.45,.12,1.),col2=(1.,.80,.15))); faces3(1.,warm=(1,.70,.62),cool=(.45,.40,1),back=(1.,.45,.85)); c=cam(34,2.6); backdrop(c,cols=((.02,.01,.14),(.07,.03,.34),(.32,.08,.62),(.95,.35,.70)),z=-60,sc=55); h=Air(5.)
    n=170; sp=np.stack([r.uniform(-22,22,n),r.uniform(16,30,n),r.uniform(-20,24,n)],1); sr=np.exp(r.normal(-2.0,.5,n)).clip(.05,.4); points('stars',sp,sr,emit('stm',(1.,.86,.55),1.8)); k=110; fp=np.stack([r.uniform(-7,7,k),r.uniform(-11,3,k),r.uniform(-8,8,k)],1); fr=np.exp(r.normal(-3.7,.4,k)).clip(.012,.05); fm=emit('mo16',(1.,.75,.95),1.7); T0=p.H['tongue']
    def amount(t,A): return float(ss(Y1-.35,Y1+.30,t)) if A else max(float(ss(.10,.75,t)*ss(HI-.10,HI-.35,t)),0.)
    for f in range(-1,N+2):
        A=f<B0-3; t=f/FPS if A else (f-B0)/FPS; y=amount(t,A); q=t-HI if not A else -9; L_,E_,op=jump(q,1.); lvl=min(int(y*4.999),4); p.face(f,'open' if op else YW[lvl]); st=1+.055*y; key(p.g,f,L_+[0,0,.35*y],eul=E_+[-.22*y+.02*math.sin(t*3),.05*math.sin(t*1.8),.07*math.sin(t*1.5)+.04*y],scale=(2-st,1.,st)); e=max(q,0)
        for o in p.open[1:]:
            if 'b' not in o: o['b']=list(o.location); 
            key(o,f,np.array(o['b'])-np.array([0,0,.51*(lvl==4 and o['b'][2]<-2.7 and not op)]))
        if A: an=kf(t,(0,.75),(WA,.12)); D_=kf(t,(0,17.),(Y1,14.5),(WA,11.)); tg=np.array([0,-.6,kf(t,(0,.4),(WA,-1.)) ]); cz=kf(t,(0,1.6),(WA,-.8))
        else: an=kf(t,(0,-.45),(HI,.05),(HI+.6,0)); D_=kf(t,(0,18.),(HI-.06,13.),(HI+.10,16.5),(HI+.6,9.)); tg=np.array([0,-.6,kf(t,(0,.2),(HI-.06,-.5),(HI+.1,0.),(HI+.6,-2.2))]); cz=0.
        cp=tg+np.array([math.sin(an)*D_,-math.cos(an)*D_,cz]); sh=shk(t,.02+.55*math.exp(-e*7)*(q>=0),13); key(c,f,cp+sh,tg+sh*.4,roll=.07*math.sin(t*1.6)+(.10 if A else -.05),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-.6)
        hp=np.array([2.7-1.9*y,-3.2-1.2*(1-y),-1.6+.2*math.sin(t*4)-.8*y]) if A else np.array([-2.8+.2*math.sin(t*3)+1.2*y,-4.2,-1.2+.2*math.sin(t*4)-.6*y])+(np.array([-3*e,-7*e,2*e])); h.put(f,hp,.52,eul=(t*2,t,0),cam=cp)
    def upd(f):
        A=f<B0; t=f/FPS if A else (f-B0)/FPS; y=amount(t,A); p.red(-20); h.shape(t,wob=.09); h.blow(t); s.frame_set(f); cp=np.array(c.location); P=fp+np.stack([.3*np.sin(t*1.1+fp[:,1]),0*fp[:,0],.3*np.sin(t*.9+fp[:,0])],1); M=np.array([0,-.4,-2.6]); d=M-P; dl=np.linalg.norm(d,axis=1); P=P+d*(np.minimum(.85,y*3.2/(dl+.6)))[:,None]; points('mo16',P,fr*(np.linalg.norm(P-cp,axis=1)>2.)*(dl>.8)+1e-5,fm)
    return upd
if __name__=='__main__': run('h16',build)
