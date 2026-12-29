"""Shot 15: the doctor: a big chrome stethoscope comes right at you."""
from air import *
DC=ENV('H14DOC',1.1); N=int(ENV('H14N',70)); DH=ENV('H14HIC',1.9)
def build(s):
    world((.02,.20,.24),1.); s.view_settings.exposure=.08; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; r=np.random.default_rng(3); p=Person(shirt=dict(col=(.92,.95,.97),col2=(.10,.75,.80))); faces3(1.,warm=(1,.88,.75),cool=(.35,.80,1),back=(.5,1.,.9)); c=cam(32,2.6); backdrop(c,cols=((.0,.05,.12),(.0,.16,.26),(.02,.45,.52),(.35,.95,.85)),z=-60,sc=55); light('AREA',(-5,-19,5),620,(1,.95,.9),3,look=(0,-8,-3)); light('AREA',(6,-18,-1),420,(.4,.8,1.),3,look=(0,-8,-3))
    ch=princ('chr',(.92,.94,.97),.06,metallic=1.,coat=1); rb=princ('rub',(.95,.04,.10),.25,coat=1); dk=princ('drk',(.03,.03,.04),.3,coat=.8); e=link(D.objects.new('steth',None)); R_=[0,1.35,1.42,1.50,1.60,1.66,1.60,1.35,.8,.55,.55,0]; Z_=[-.02,.0,.02,-.10,-.10,.10,.36,.50,.62,.85,1.15,1.2]; d,V=lathe('disc',R_,Z_,ch,n=120); mb=inst(ico('memb',princ('mem',(.93,.97,1.),.16,coat=1),5),'memb'); mb.scale=(1.37,1.37,.075); a=np.linspace(0,2*np.pi,120); rg=strands('rg',np.stack([1.58*np.cos(a),1.58*np.sin(a),0*a-.03],1)[None],np.full((1,120),.13),dk,nseg=12,cap=False)
    for o in (d,mb,rg): o.parent=e; o.rotation_euler=(-math.pi/2,0,0)      # flat side looks at the camera (-y)
    mr=lathe('mir',[0,.6,1.1,1.18,1.12,.5,0],[.10,.13,.24,.22,.10,-.02,-.05],ch,n=80)[0]; mr.parent=p.g; mr.location=(0,-.75,5.0); mr.rotation_euler=(math.pi/2+.15,0,0); hb=strands('hb',np.stack([4.45*np.sin(a),4.3-4.55*np.cos(a),0*a+5.0+.25*np.cos(a)*0],1)[None],np.full((1,120),.16),dk,nseg=10,cap=False); hb.parent=p.g; h=Air(4.)
    def pos(t): u=float(ss(DC-.28,DC,t)); q=max(t-DC,0); return np.array([lerp(2.3,-2.9,u)+.1*math.sin(t*3),lerp(-5.,-13.6,u)+.7*math.exp(-q*7)*(q>0)*0,lerp(-6.8,-2.3,u)+.12*math.sin(t*4)])+np.array([4.6,1.5,-6.5])*(1-math.exp(-max(t-DH,0)*9)),1.+.0*u
    from w import Path
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-DC,0); P,k=pos(t); key(e,f,P,eul=(.10*math.sin(t*3)+.25*(1-float(ss(DC-.28,DC,t))),0,.15*math.sin(t*2)+.10*math.exp(-q*6)*math.sin(q*40)),scale=1.15); L1,E1,op=jump(t-DH,1.); p.face(f,'open' if op else 'shut'); key(p.g,f,L1,eul=E1+np.array((.10*math.sin(t*5)*(t>.2),.10*math.sin(t*1.7)+.05,.06*math.sin(t*2.2)))); an=kf(t,(0,.72),(DC-.15,-.26),(DH,-.16),(N/FPS,.10)); D_=kf(t,(0,25.),(DC-.15,18.2),(DC+.1,20.),(DH,19.),(DH+.1,20.5),(N/FPS,18.8)); cp=np.array([math.sin(an)*D_,-math.cos(an)*D_,kf(t,(0,-4.2),(DC,-1.2),(N/FPS,-1.4))]); sh=shk(t,.02+.25*math.exp(-q*8)*(t>=DC)+.45*math.exp(-max(t-DH,0)*7)*(t>=DH),12); lk=np.array([0,0,-1.6]); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,-.07),(DC,.03),(N/FPS,.06)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,lerp(19.,20-14.2,float(ss(DC-.2,DC+.02,t)-ss(DH,DH+.12,t)))); h.put(f,onscreen(cp,lk,32,-.70+.04*math.sin(t*3),.13+.03*math.sin(t*4),6.),.40,eul=(t,t,0),cam=cp)
    u=np.linspace(0,1,60)
    def upd(f):
        t=f/FPS; p.red(-20); h.shape(t,wob=.09); h.blow(t); P,_=pos(t); A=P+np.array([0,1.45,0]); C=[]
        for sg in (-1,1): B=np.array([sg*4.5,3.2,-.4]); M1=np.array([sg*3.6,-3.5,-7.8]); K=np.array([0,-4.,-9.2+.3*math.sin(t*4)]); C.append((1-u)[:,None]**3*A+3*(u*(1-u)**2)[:,None]*(A+np.array([0,2.5,-4.5]))+3*(u*u*(1-u))[:,None]*M1+u[:,None]**3*B)
        strands('tub',np.array(C),np.full((2,60),.20),rb,nseg=12); s.frame_set(f)
    return upd
if __name__=='__main__': run('h14',build)
