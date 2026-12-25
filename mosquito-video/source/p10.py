"""Shot 10: she drinks and drinks. The belly blows up like a red balloon against the blue sky: x1, x2, x3."""
from cells import *
N=70; TX=[float(x) for x in os.environ.get('T10','.30,.86,1.42').split(',')]
def fill_at(t):
    f=.10
    for a,b in zip(TX,(.42,.78,1.22)):
        if t>=a: q=t-a; f=lerp(f,b,1-math.exp(-q*11)*math.cos(q*23))
    return f+.012*math.sin(t*19)
def build(s):
    env('sunrise',.95,rot=1.75,sat=1.55,tint=(.86,.98,1.18),ex=.06); sk=Skin2(n=560,ext=13.,pw=1.7); sk.hairs(k=120,free=1.5,L=(.5,1.3)); m=Mosq(); B=m.B; B.location=(0,.25,1.66); B.rotation_euler=(-.10,0,0); m.dirn=nrm(np.array([0,-.30,-1.])); bpy.context.view_layer.update(); m.mouth(.80); c=cam(23,2.4); light('AREA',(4.5,-3.5,4.5),420,(1,.84,.62),1.3,look=(0,1,1.4)); light('AREA',(5,6,3),520,(1,.66,.38),1.5,look=(0,1.5,1.4)); light('AREA',(-4,2,4),420,(.55,.80,1),1.6,look=(0,1,1.4)); BL=glow('POINT',(0,1.8,1.3),0,(1,.06,.03),.4)
    for f in range(-1,N+2):
        t=f/FPS; k=sum(math.exp(-(t-a)*7) for a in TX if t>=a); u=t/(N/FPS); bob=.035*math.sin(t*12)+.10*k*math.sin(t*40)*.4; key(B,f,(0,.25,1.70+bob+.10*fill_at(t)),eul=(-.10-.10*fill_at(t),.02*math.sin(t*9),0)); m.wing(f,.30+.25*fill_at(t),.10+.05*math.sin(t*20)+.10*k); a=lerp(1.02,1.72,float(ss(0,1,u))); D_=kf(t,(0,5.0),(TX[1],5.7),(2.3,6.1)); lk=np.array([0,kf(t,(0,.45),(1.2,.75),(2.3,.95)),kf(t,(0,1.35),(2.3,1.55))]); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_+1.0,kf(t,(0,1.0),(2.3,.80))]); sh=shk(t,.02+.10*k,12); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,-.10),(2.3,.10)),up=(0,0,1)); r_=.3+.5*fill_at(t); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk))-r_); keyv(BL.data,'energy',f,16*fill_at(t))
    ft=FEET*[1.05,1.,1]+np.array([0,.25,0.])
    for i in range(6): ft[i,2]=sk.Z[np.searchsorted(sk.X[:,0],ft[i,0]),np.searchsorted(sk.Y[0],ft[i,1])]+.01
    def upd(f):
        t=f/FPS; s.frame_set(f); k=sum(math.exp(-(t-a)*5)*math.sin((t-a)*32) for a in TX if t>=a); m.fill(fill_at(t),.045*k+.008,t); m.legs(ft,knee=1.)
    return upd
if __name__=='__main__': run('p10',build)
