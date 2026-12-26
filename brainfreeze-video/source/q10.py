"""Shot 14+15: a giant warm tongue rises and presses you against the roof (0-70). Then you melt, in slow motion, and fall (78-160)."""
from mouth import *
N=172; CUT=78; UP=float(os.environ.get('UP','1.30')); DR=float(os.environ.get('DROP','3.95'))
HP=np.array([.35,.55]); HZ_=float(pz(np.array([HP[0]]),np.array([HP[1]]))[0]); H0=np.array([HP[0],HP[1],HZ_-.42])
def wisp(name='stm',col=(1,.86,.72)):
    m=D.materials.new(name); t=NT(m); lw=t.n('ShaderNodeLayerWeight',_Blend=.5); e=t.n('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=.8; tr=t.n('ShaderNodeBsdfTransparent'); mx=t.n('ShaderNodeMixShader'); t.l(t.math('MULTIPLY',t.math('POWER',t.math('SUBTRACT',1.,lw.outputs['Facing']),2.5),.10),mx.inputs[0]); t.l(tr.outputs[0],mx.inputs[1]); t.l(e.outputs[0],mx.inputs[2]); t.l(mx.outputs[0],t.out.inputs[0]); return m
def build(s):
    env('sunset',1.2,rot=2.0,sat=1.5,ex=.14); s.cycles.transmission_bounces=5; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=16; r=np.random.default_rng(5); p=Palate(n=380); teeth(); cavity(); lips(); tg=Tongue(nx=260,ny=360); teeth(z=-2.1,sg=-1,name='tl',h=.8); lamp(.55,.50); W1=light('AREA',(-1.5,-3.2,.2),170,(1,.58,.22),1.2,look=(.4,.8,2.)); W2=light('AREA',(2.6,1.5,-.4),200,(1,.40,.25),1.2,look=(.3,.5,2.)); h=Ice(light_=5.,mat=mat_ice('youm',tint=(.62,.88,1.),body=.26,mixc=(.10,.55,1.),es=.20,rs=.9,crack=.6)); c=cam(26,2.2)
    sm=mat_slush('sl2',body=.5,es=.2); n=420; a=r.uniform(0,6.283,n); q=.45+np.abs(r.normal(0,.55,n)); sx,sy=HP[0]+q*np.cos(a),HP[1]+q*np.sin(a); sz=np.exp(r.normal(-2.7,.4,n)).clip(.03,.14); sl=Slush(n,sm,seed=7); fr0=fbm(np.stack([p.X,p.Y,0*p.X],-1)*2.6,4); sd=q+.25*r.normal(0,1,n)
    k=300; bv=nrm(r.normal(0,1,(k,3))*[1,1,.25])*r.uniform(1.,6,k)[:,None]; bv[:,2]=-.3-np.abs(bv[:,2])*.4; br_=np.exp(r.normal(-3.4,.45,k)).clip(.012,.08); dm=glassy('dw',(.80,.95,1),body=.10,mixc=(.6,.85,1)); bt=18; bx=np.stack([HP[0]+r.normal(0,.5,bt),HP[1]+r.normal(0,.5,bt)],1); 
    bub=glassy('bub',(.95,.97,1),body=.06,ior=1.2)
    mq=lambda t: float(np.clip((t-CUT/FPS-.10)/(DR-CUT/FPS+.05),0,1))
    def hero(t):
        if t<CUT/FPS: q_=max(t-UP,0); return H0+np.array([0,0,.13*float(ss(UP-.05,UP+.06,t))+.02*math.sin(t*37)*math.exp(-q_*3)])
        q_=max(t-DR,0); sag=.30*float(ss(CUT/FPS+.3,DR,t))**2; return H0+np.array([0,0,.10-sag-.35*q_-4.1*q_*q_])
    crk=[n.inputs[1] for n in h.m.node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.5)<1e-6 and n.inputs[0].is_linked]
    for f in range(-1,N+2):
        for c_ in crk: c_.default_value=.5 if f<CUT else .5*(1-min(1,mq(f/FPS)*1.5)); c_.keyframe_insert('default_value',frame=f)
        t=f/FPS; hp=hero(t); q_=max(t-UP,0)
        if f<CUT: a=kf(t,(0,-3.05),(UP,-2.52),(2.6,-2.1)); D_=kf(t,(0,2.5),(UP,3.0),(UP+.12,2.75),(2.6,2.5)); cp=np.array([HP[0]+math.sin(a)*D_,HP[1]+math.cos(a)*D_,kf(t,(0,.55),(UP,.95),(2.6,1.25))]); lk=H0+np.array([0,0,kf(t,(0,-.20),(UP,-.24))]); hit=.22*math.exp(-q_*7)*(t>=UP); rl=kf(t,(0,-.16),(UP,.05),(2.6,.12)); le=27
        else: u=t-CUT/FPS; q2=max(t-DR,0); a=kf(u,(0,-.9),(3.2,-.25)); D_=kf(t,(CUT/FPS,1.85),(DR,1.45),(N/FPS,1.75)); fz=hp[2]-H0[2]; e=float(ss(DR-.12,DR+.28,t)); D_=lerp(D_,.46,e); fz_=lerp(H0[2]-.42+fz*.80,H0[2]-1.62,e); cp=np.array([HP[0]+math.sin(a)*D_,HP[1]-math.cos(a)*D_,fz_]); lk=np.array([HP[0],HP[1],H0[2]-.06+fz*.96]); hit=0; rl=kf(u,(0,.10),(3.,-.08)); le=30
        sh=shk(t,.010+hit,12); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-hp))-.2); keyv(c.data.dof,'aperture_fstop',f,2.6 if f<CUT else 2.); m_=mq(t) if f>=CUT else 0.; h.put(f,hp,.50*(1-.18*float(ss(UP,2.6,t)) if f<CUT else .92-.16*m_),eul=(2.9+.25*math.sin(t*1.1)*(f<CUT),.2,.5+.25*t),cam=cp)
        wm=1. if f>=CUT else float(ss(UP-.7,UP+.2,t)); keyv(W1.data,'energy',f,70+260*wm*(1.25 if f>=CUT else 1)); keyv(W2.data,'energy',f,60+170*wm)
    def upd(f):
        t=f/FPS; q_=max(t-UP,0); melt=float(ss(UP,2.7,t)); fr=.94*ss(1.0,.55,np.hypot(p.X-HP[0],p.Y-HP[1])/(1.75*(1-.62*melt)+.01)+.42*fr0)*(1-.80*float(ss(CUT/FPS,DR,t))); p.set(.10*np.exp(-(np.hypot(p.X-HP[0],p.Y-HP[1])/.8)**2)*float(ss(UP-.03,UP+.1,t))); p.col(fr,(.55,.85,1.))
        if f<CUT: u=min(max(t/UP,0),1); u=.55*u+.45*u*u*u; top=lerp(-1.9,HZ_-.92,u)+.05*math.sin(q_*22)*math.exp(-q_*5)-.02*math.sin(t*5)
        else: top=lerp(-.9,-1.35,float(ss(CUT/FPS,N/FPS,t)))
        def lift(x,y,z): d=np.hypot((x-HP[0])/1.75,(y-HP[1])/2.1); g=np.exp(-d**2.4); base=max(-2.45,top-2.4) if f<CUT else -2.45; Z=z-.92+base*(1-g)+top*g; Z=Z-.16*np.exp(-(np.hypot(x-HP[0],y-HP[1])/.42)**2)*float(ss(UP-.02,UP+.05,t))*(f<CUT); w=.10*math.sin(t*9)*np.sin(y*1.7+t*8)*(1-g); return np.minimum(Z+w,pz(x,y)-.06)
        tg.set(lift); zc=pz(sx,sy)-.04; keep=np.clip((1.9-1.5*melt-sd)*4,0,1) if f<CUT else np.clip((.55-.6*float(ss(CUT/FPS,DR,t))-sd)*4,0,1); keep=keep*(np.hypot(sx-HP[0],sy-HP[1])>.55); sl.set(np.stack([sx,sy,zc-.0*melt],1),sz*keep+1e-4)
        h.melt(mq(t)**.85 if f>=CUT else .10*melt,t,sag=.35*mq(t)*(t<DR) if f>=CUT else 0)
        s.frame_set(f); cp=np.array(c.location); P=H0+np.array([0,0,-.15])+bv*q_*.55-np.array([0,0,3.])*q_*q_; ok=(q_>0)&(q_<.7)&(np.linalg.norm(P-cp,axis=1)>.5); points('sp',P,br_*ok+1e-5,dm,vel=bv*.55/FPS*(q_>0))
        # little drops that let go one after the other
        T0=CUT/FPS+.1+np.arange(bt)*.17; a=np.maximum(t-T0,0); zz=pz(bx[:,0],bx[:,1])-.06-.8*np.maximum(a-.5,0)**2; rr=.055*np.clip(a*2,0,1)*(.6+.5*((np.arange(bt)*.37)%1)); P=np.stack([bx[:,0],bx[:,1],zz],1); ok=(f>=CUT)*(np.linalg.norm(P-cp,axis=1)>.55); points('drp',P,rr*ok+1e-5,dm,vel=np.stack([0*a,0*a,-1.6*np.maximum(a-.5,0)/FPS],1))
    return upd
if __name__=='__main__': run('q10',build)
