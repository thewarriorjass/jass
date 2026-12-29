"""Shot 2: a huge glass of neon green soda goes down way too fast."""
from air import *
N=int(ENV('H2N',90)); FAST=ENV('H2FAST',1.1)
def build(s):
    env('sunrise',1.05,rot=2.4,sat=1.6,ex=.05); s.cycles.transmission_bounces=6; s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(5); p=Person(shirt=dict(col=(1.,.03,.22),col2=(1.,.62,.05))); h=Air(4.); faces3(); c=cam(34,3.); so=mat_soda(); e,l,LV=glass('gS',so,lv=.93); HH=5.6; e.scale=(1.0,)*3; ds_=inst(ico('dsk',emit('dskm',(.30,1.,.10),.55),3),'dsk'); ds_.parent=e; ds_.location=(0,0,.22); ds_.scale=(.98,.98,.05); RO=lambda z:1.12+.42*z/HH-.11
    light('AREA',(-9,-8,-3),500,(.6,1.,.55),2.5,look=(0,-4,-1)); M0=np.array([0,-1.05,-2.0]); n=260; q0=np.stack([r.uniform(-1,1,n),r.uniform(-1,1,n),r.uniform(.4,5.3,n)],1); br=np.exp(r.normal(-2.9,.4,n)).clip(.02,.12); bm=emit('sbub',(.75,1.,.45),1.1); m=300; sv=np.stack([r.normal(0,2.6,m),-r.uniform(.5,5,m),r.uniform(-.5,4.8,m)],1); st=r.uniform(FAST-.2,N/FPS,m); sr=np.exp(r.normal(-3.1,.5,m)).clip(.015,.14); SD=Drops(m,so,'sd'); from mathutils import Euler
    phi=lambda t:kf(t,(0,-.75),(FAST-.15,-.10),(FAST+.25,.42),(N/FPS,.72))
    def level(t): return kf(t,(0,1.),(FAST-.2,.92),(FAST+.35,.55),(N/FPS,.05))
    for f in range(-1,N+2):
        t=f/FPS; gl=math.sin(t*2*math.pi*3.4)*float(ss(FAST-.1,FAST+.1,t)); p.face(f,'open'); ph=phi(t); hd=np.array([-.12-.34*float(ss(0,FAST+.4,t))+.035*gl,0,.02*gl]); key(p.g,f,(0,0,.08*gl),eul=hd); Rh=np.array(Euler(hd).to_matrix()); MO=Rh@(M0+[0,0,-.35])+[0,0,.08*gl]; a=-(math.pi/2+ph); key(e,f,MO-np.array([0,-math.sin(a),math.cos(a)])*HH*.985,eul=(a,0,0))
        an=kf(t,(0,-1.25),(FAST,-.72),(N/FPS,-.30)); D_=kf(t,(0,13.5),(FAST-.1,15.5),(FAST+.2,13.),(N/FPS,11.)); tg=np.array([0,-2.6,kf(t,(0,-2.6),(N/FPS,-1.2))]); cp=tg+np.array([math.sin(an)*D_,-math.cos(an)*D_,kf(t,(0,-2.),(FAST,.6),(N/FPS,2.4))]); q=max(t-FAST,0); sh=shk(t,.03+.05*(t>FAST),11); key(c,f,cp+sh,tg+sh*.4,roll=kf(t,(0,.16),(FAST,-.06),(N/FPS,.10)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-1.); hp=np.array([-1.0+.3*math.sin(t*2.4),-8.2+.3*math.sin(t*3),3.6+.35*math.sin(t*3.3)-.9*float(ss(FAST,N/FPS,t))]); h.put(f,onscreen(cp,tg,34,0.6+.05*math.sin(t*3),0.3+.03*math.sin(t*4),6.2),.62,eul=(0,t,t),cam=cp)
    V0=LV.copy()
    def upd(f):
        t=f/FPS; h.shape(t,wob=.09); h.blow(t); s.frame_set(f); a=-(math.pi/2+phi(t)); nn=np.array([0,math.sin(a),math.cos(a)]); lo,hi=(V0@nn).min(),(V0@nn).max(); L=lerp(lo,hi,level(t))+.05*math.sin(t*17); ex=np.maximum(V0@nn-L+.05*np.sin(V0[:,0]*4+t*15),0); V=V0-nn*ex[:,None]; V[:,2]=np.clip(V[:,2],.31,HH*.985); rr=np.hypot(V[:,0],V[:,1]); k=np.minimum(1,RO(V[:,2])/(rr+1e-6)); V[:,:2]*=k[:,None]; l.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); l.data.update()
        P=q0+nn*((t*3.1+q0[:,:1]*2)%1.6-.8); P[:,2]=np.clip(P[:,2],.35,HH*.97); rr=np.hypot(P[:,0],P[:,1]); P[:,:2]*=np.minimum(1,(RO(P[:,2])-.0)/(rr+1e-6))[:,None]; o=points('sbu',P,br*((P@nn)<L)+1e-5,bm); o.parent=e; w=t-st; on=(w>0)&(w<.9); Q=np.array([0,-1.2,-1.6])+sv*np.maximum(w,0)[:,None]-np.array([0,0,9.])*(np.maximum(w,0)**2)[:,None]; SD.set(Q,sr*on+1e-5,(sv-np.array([0,0,18.])*np.maximum(w,0)[:,None])*on[:,None])
    return upd
if __name__=='__main__': run('h2',build)
