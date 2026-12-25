"""Shot 6: the wall bulges, the needle bursts in, right at you."""
from vessel import *
N=36; B0=.36
def build(s):
    lights(s); ve=Vessel(speed=7,free=1.0); ne=Needle(); he=You(light_=7); c=cam(17,2.0); lit(c); r=ve.r; light('POINT',AXIS.at(40.)+[0,0,0],260,(1,.45,.32),1.2)
    k=420; d=nrm(r.normal(0,1,(k,3))+ND*1.3); sp=r.uniform(2,12,k); rr=np.exp(r.normal(-3.4,.5,k)).clip(.012,.13); dm=princ('dr',(.62,.006,.008),.08,coat=1,emis=(1,.05,.03),es=.12); hl=np.array(ve.hole); flap=mat_wall('vf',(.55,.03,.03),(.80,.12,.09),.2); fl=[inst(ico(f'fl{j}',flap,4,disp=lambda p,j=j:1+.2*math.sin(p.x*5+j)),'fl') for j in range(6)]; IL=glow('POINT',hl+[0,-.3,-.6],0,(1,.70,.35),.4)
    y=lambda t: -3.1+.35*t
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-B0,0); on=t>=B0; hit=math.exp(-q*6)*on; ve.cells(f,t,7*t if not on else 7*B0+2.*q,lambda P:P+nrm(P-(TIP0+[0,.3,0]))*(1.5*(1-math.exp(-q*7))*np.exp(-np.linalg.norm(P-TIP0,axis=1)/1.6))[:,None]); hp=np.array([-.42-.30*(1-math.exp(-q*6)),y(t)+2.35-.25*(1-math.exp(-q*9)),-.55-.22*(1-math.exp(-q*6))+.05*math.sin(t*9)]); cp=np.array([.10,y(t)-.35-.25*q,-.45]); lk=np.array([.16,2.6,.42+.12*(1-math.exp(-q*8))]); sh=shk(t,.02+.05*float(ss(0,B0,t))*(not on)+.34*hit,14); key(c,f,cp+sh,lk+sh*.5,roll=.10-.30*t,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-hp))+.7*1.0*float(ss(B0,B0+.15,t))); he.put(f,hp,.50,eul=(1.2+.5*math.sin(t*4)+1.6*hit*.4,.4*math.sin(t*3)-.8*(1-math.exp(-q*5)),t*1.5),cam=cp); keyv(IL.data,'energy',f,150*hit)
        for j,o in enumerate(fl): a=j*1.047; e=float(ss(B0,B0+.10,t)); key(o,f,hl+np.array([math.cos(a)*.78,math.sin(a)*.85,-.30*e+.05]),scale=(.42*e+.001,.24*e+.001,.10*e+.001),eul=(0,.9*e,a))
    def upd(f):
        t=f/FPS; q=max(t-B0,0); on=t>=B0; b=float(ss(.02,B0,t)); ve.bulge(1.25*b*(1+.10*math.sin(t*50)*b) if not on else .45+.5*math.exp(-q*12)*math.cos(q*40)); ne.put((3.9-1.2*b) if not on else 2.7*math.exp(-q*26)-.12*math.exp(-q*9)*math.sin(q*40),t,.4*b)
        he.shape(t,.07+.10*math.exp(-q*4)*on,cup=.25*math.exp(-q*5)*on); 
        if on: P=hl+[0,-.1,-.15]+d*(sp*(1-np.exp(-q*3))/3)[:,None]; points('dr',P,rr,dm,vel=d*(sp*np.exp(-q*3)/FPS)[:,None])
        else: points('dr',np.tile(hl+[0,0,3.],(k,1)),rr*.01,dm,vel=d*0)
    return upd
if __name__=='__main__': run('p6',build)
