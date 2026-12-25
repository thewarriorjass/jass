"""Shot 13: SPLAT. The hand slams down, everything bursts, you fly out."""
from cells import *
from hand import hand
N=40; SL=.15
def build(s):
    env('sunrise',1.05,rot=2.3,sat=1.6,tint=(1.15,.92,.72),ex=.10); sk=Skin2(n=560,ext=13.,pw=1.7); sk.hairs(k=110,free=2.); h=hand(scale=1.35); HX,HY,HZR=[float(x) for x in os.environ.get('H13','2.4,1.6,-1.05').split(',')]; c=cam(20,None); r=np.random.default_rng(21); light('AREA',(-5,-5,4),380,(1,.82,.55),1.4,look=(0,0,1)); light('AREA',(5,1,4),430,(1,.60,.30),1.5,look=(0,0,1)); light('AREA',(0,-6,-0.0),160,(1,.7,.5),2.,look=(0,0,1.5)); he=You(light_=12)
    n=90; cr=Crowd(n,seed=8,size=(.16,.30),res=(18,42)); d=nrm(np.stack([r.normal(0,1,n),r.normal(-.55,.8,n),np.abs(r.normal(.35,.5,n))+.05],1)); sp=r.uniform(3.5,15,n); k=2600; d2=nrm(np.stack([r.normal(0,1,k),r.normal(-.35,.9,k),np.abs(r.normal(.30,.45,k))+.02],1)); s2=np.exp(r.normal(1.95,.55,k)).clip(1.5,22); r2=np.exp(r.normal(-3.35,.55,k)).clip(.01,.17); dm=princ('drs',(.42,.002,.004),.05,coat=1,emis=(1,.03,.01),es=.05); gd=points('gold',np.zeros((2,3)),np.zeros(2),dm); D.objects.remove(gd)
    m=Mosq(fur=.8,scales=.8,wings=True); BP=np.array([0,-.35,1.58]); m.dirn=nrm(np.array([0,-.32,-1.])); m.mouth(.75); m.fill(1.0); m.wing(0,.16,.10); W=[e for e,_ in m.W]; W0=[(np.array(e.location),tuple(e.rotation_euler)) for e in W]; ft=FEET+np.array([0,-.35,0.]); D.objects['lgx'] if False else None
    for e in W: e.parent=None
    org=np.array([0,-.6,.25]); LG=[]; ch=m.ch
    for i in range(6): a=r.uniform(0,6.28); q=np.linspace(0,1,26); kn=.8; pts=np.stack([q*2.2-1.1,.0*q,.55*np.minimum(q/.4,(1-q)/.6)],1); o=strands(f'lg{i}',pts[None],np.interp(q,[0,.4,1],[.05,.035,.012])[None],ch,nseg=8); LG.append(o)
    ld=nrm(np.stack([r.normal(0,1,8),r.normal(-.5,.5,8),r.uniform(.4,1.,8)],1)); ls=r.uniform(4,8.5,8); lr=r.normal(0,7,(8,3))
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-SL,0); on=t>=SL; dr=(1-math.exp(-q*2.4))/2.4; hz=lerp(9.5,.62,float(np.clip(t/SL,0,1))**1.6) if not on else .62+(.05*math.sin(q*60)*math.exp(-q*12))+7.5*float(ss(.13,.52,q)); key(h,f,(HX,HY,hz),eul=(.12*(1-on)+.35*float(ss(.13,.5,q)),0,HZR),scale=1.35)
        P=org+d*(sp*dr)[:,None]*1.25+np.array([0,0,-2.6])*q*q; P[:,2]=np.maximum(P[:,2],.1); cr.put(f,t,P if on else P*0-[0,0,6],1.,spin=2.2); hp=org+np.array([-.10,-3.1,1.15])*(1-math.exp(-q*2.2))*1.0 if on else np.array([0,0,-5.]); he.put(f,hp,.12+.40*float(ss(0,.5,q)),eul=(1.1+q*5,q*3,q*2),cam=(0,-6.6,1.2))
        zs=float(np.clip((hz-.35)/2.3,.2,1)); key(m.B,f,tuple(BP*[1,1,zs]) if not on else (0,0,-30),eul=(.10,0,.25),scale=(1,1,zs))
        for i,e in enumerate(W+LG):
            if i<len(W) and not on: key(e,f,tuple((BP+W0[i][0])*[1,1,zs]),eul=W0[i][1]); continue
            p=org+ld[i]*ls[i]*dr*1.3+np.array([0,0,-1.6*q*q]); key(e,f,p if on else (0,0,-9),eul=tuple(lr[i]*dr*1.6+i))
        hit=math.exp(-q*5)*on; cp=np.array([.35-.5*t,-6.4-.5*dr,.95+.25*dr]); lk=np.array([0,-.2,1.05+.9*dr]); sh=shk(t,.02+.55*hit,14); key(c,f,cp+sh,lk+sh*.5,roll=-.05+.10*t,up=(0,0,1))
    def upd(f):
        t=f/FPS; q=max(t-SL,0); on=t>=SL; dr=(1-math.exp(-q*2.4))/2.4
        if f<=7: s.frame_set(f); m.legs(ft if not on else ft-[0,0,40])
        he.shape(t,.16*math.exp(-q)+.05,cup=.3*math.sin(t*9)); w=np.exp(-((sk.Y+.3)/1.8)**2-(sk.X/3.4)**2); R=np.hypot(sk.X,sk.Y+.4); sk.set((lambda X,Y,b:b-.28*w*math.exp(-q*4)*math.cos(q*16)+.34*np.exp(-((R-13*q)/.7)**2)*math.exp(-q*3.5)) if on else None); red=np.exp(-(R/(.5+2.2*dr))**2)*(on)*.85*(.6+.4*np.clip(noise(sk.P*2.2,4)*2+.5,0,1)); sk.colour(1-red[...,None]*np.array([.20,.96,.95])) if f%2==0 or f<8 else None
        P=org+d2*(s2*dr)[:,None]*1.35+np.array([0,0,-3.2])*q*q; vv=d2*(s2*math.exp(-q*2.4))[:,None]*1.35+np.array([0,0,-6.4])*q; points('drs',P if on else P*0-[0,0,9],r2*(1+.6*math.exp(-q*3)),dm,vel=vv/FPS*on)
    return upd
if __name__=='__main__': run('p13',build)
