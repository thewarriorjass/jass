"""Shot 11: she pees to make room. Golden drops shoot past the lens."""
from cells import *
N=46; GO=float(os.environ.get('T11','.40'))
def build(s):
    env('forest',.95,rot=3.6,sat=1.5,tint=(1.,1.1,.72),ex=-.02); sk=Skin2(n=520,ext=13.,pw=1.7); sk.hairs(k=90,free=1.5); m=Mosq(); B=m.B; B.rotation_euler=(-.16,0,0); m.dirn=nrm(np.array([0,-.30,-1.])); m.mouth(.8); c=cam(27,2.0); r=np.random.default_rng(9); light('AREA',(4,5,4),300,(1,.88,.60),1.2,look=(0,2,1.4)); light('AREA',(-4,4,2.5),260,(1,.80,.42),1.4,look=(0,2,1.4)); light('AREA',(0,-3,5),330,(1,.95,.70),1.6,look=(0,2,1.4)); BL=glow('POINT',(0,1.6,1.5),5,(1,.06,.03),.4)
    gm=glassy('pee',(1.,.90,.38),rough=.0,ior=1.36,body=.10,mixc=(1.,.72,.06)); n=46; b0=GO+np.sort(np.r_[r.uniform(0,1.0,n-4),[.02,.05,.16,.22]]); v0=np.array([0,5.6,1.7]); v=v0+r.normal(0,.50,(n,3)); rr=np.exp(r.normal(-2.45,.38,n)).clip(.035,.19); bm=ico('pd',gm,5); O=[inst(bm,'pd') for _ in range(n)]; k=360; b2=GO+r.uniform(0,1.05,k); v2=v0*r.uniform(.5,1.2,(k,1))+r.normal(0,.9,(k,3)); r2=np.exp(r.normal(-3.9,.45,k)).clip(.007,.05); hang=inst(bm,'hang')
    def tail(t): f=1.12-.10*float(ss(GO,GO+1.1,t)); q=max(t-GO,0); sq=math.exp(-q*6)*math.sin(q*30)*(t>=GO); return f-.05*float(ss(GO-.25,GO,t))*(t<GO)+.05*sq
    rot=Matrix.Rotation(-.16,4,'X'); pos=np.array([0,0,1.86])
    def tw(t): return pos+np.array(rot@Vector(m.bc(np.array(1.),tail(t))))+np.array([0,.20,.02])
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-GO,0); hit=math.exp(-q*7)*(t>=GO); key(B,f,pos+np.array([0,-.06*hit,.03*math.sin(t*12)+.04*hit*math.sin(t*50)])); m.wing(f,.42,.16+.06*math.sin(t*20)+.2*hit); T=tw(t)
        for i,o in enumerate(O): a=t-b0[i]; al=a>0; a=max(a,0); p=tw(b0[i])+v[i]*a+np.array([0,0,-3.6])*a*a; w=.22*math.exp(-a*3)*math.sin(a*30+i); key(o,f,p if al else (0,-20,0),scale=tuple(rr[i]*np.array([1-w*.5,1+w,1-w*.5])*(min(1,a*18) if al else .01)))
        gr=float(ss(.05,GO,t))*(t<GO); key(hang,f,T+np.array([0,.10*gr,-.04*gr]),scale=(.17*gr+.002,.20*gr+.002,.18*gr+.002)); a_=kf(t,(0,.62),(1.6,.30)); D_=kf(t,(0,3.1),(GO,2.5),(1.6,3.7)); cp=T+np.array([math.sin(a_)*D_,math.cos(a_)*D_,kf(t,(0,.55),(1.6,.10))]); lk=T+np.array([-.05,-.55,kf(t,(0,.10),(1.6,.22))]); sh=shk(t,.02+.08*hit,12); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,.14),(1.6,-.10)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-.05-.6*float(ss(GO,GO+.5,t)))
    ft=FEET*[1.05,1.,1]
    def upd(f):
        t=f/FPS; s.frame_set(f); q=max(t-GO,0); m.fill(tail(t),.03*math.exp(-q*4)*math.sin(q*30)*(t>=GO)+.006,t); m.legs(ft); a=np.maximum(t-b2,0); P=tw(GO)+v2*a[:,None]+np.array([0,0,-3.6])*(a*a)[:,None]; points('pd2',np.where((a>0)[:,None],P,[[0,-20,0]]),r2,gm,vel=(v2+np.array([0,0,-7.2])*a[:,None])/FPS*(a>0)[:,None])
    return upd
if __name__=='__main__': run('p11',build)
