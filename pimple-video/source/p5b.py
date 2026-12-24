"""Shot 5: the germs wake up, divide again and again, then pounce on the drop."""
from w2 import *
N=90; TK=[.55,.80,1.02,1.22,1.40,1.56,1.70,1.83]; GO=2.0       # division times, attack
r=np.random.default_rng(12); K=len(TK); SEEDS=6
class Germs:
    def __init__(s):
        s.p=[]; d=fib(SEEDS)*[1,1,.9]; q=d*2.15; s.gen=[dict(pos=q,dir=s.rdir(SEEDS),ph=r.uniform(0,6.28,(SEEDS,3)),par=None)]
        for k in range(K):
            g=s.gen[-1]; n=len(g['pos']); par=np.repeat(np.arange(n),2); sg=np.tile([-1,1],n)[:,None]; m=2*n
            if m>560: keep=r.permutation(m)[:560]; par,sg=par[keep],sg[keep]; m=560
            c=g['pos'][par]+sg*g['dir'][par]*.52+r.normal(0,.16+.10*k,(m,3)); rr=np.linalg.norm(c,axis=1,keepdims=True); c=c/rr*np.clip(rr*(1+.07*k*r.uniform(-.2,1,(m,1))),1.55+.02*k,4.6); s.gen.append(dict(pos=c,dir=s.rdir(m),ph=g['ph'][par]+r.normal(0,.6,(m,3)),par=par))
        for g in s.gen: g['tan']=np.cross(g['pos'],r.normal(0,1,g['pos'].shape)); g['tan']/=np.linalg.norm(g['tan'],axis=1,keepdims=True)
    def rdir(s,n): d=r.normal(0,1,(n,3)); return d/np.linalg.norm(d,axis=1,keepdims=True)
    def state(s,t):
        k=int(np.searchsorted(TK,t)); g=s.gen[k]; P=g['pos'].copy(); A=g['dir'].copy()
        if k: u=min(1,(t-TK[k-1])/.24); e=1-(1-u)**3; q=s.gen[k-1]; sg=np.tile([-1,1],len(q['pos']))[:,None]; sg=sg if len(sg)==len(P) else np.sign(((P-q['pos'][g['par']])*q['dir'][g['par']]).sum(1,keepdims=True)+1e-6); P0=q['pos'][g['par']]+sg*q['dir'][g['par']]*.42; P=P0*(1-e)+P*e; A=q['dir'][g['par']]*(1-e)+A*e; A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-6; L=.42+.40*e
        else: L=.82
        if k<K: d=TK[k]-t; sp=float(ss(.20,0,d)) if k else float(ss(.30,0,d))
        else: sp=0.
        if t>GO: # attack: turn towards the drop and land on it
            u=np.clip((t-GO-.10*g['ph'][:,0]/6.28)/.42,0,1)[:,None]**2; dn=P/np.linalg.norm(P,axis=1,keepdims=True); shell=np.where(np.arange(len(P))[:,None]%4==0,1.12,np.where(np.arange(len(P))[:,None]%4==1,1.5+.4*(g['ph'][:,1:2]/6.28),3.2+3*(g['ph'][:,1:2]/6.28))); P=P*(1-u)+dn*shell*u; A=A*(1-u)+(dn*.55+g['tan']*.8)*u; A/=np.linalg.norm(A,axis=1,keepdims=True)
        return P,A,L*(1+.35*sp),sp,g['ph']
def build(s):
    world((.02,.004,.05),1.); s.view_settings.exposure=.15; G=Germs(); m=D.materials.new('germ'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=2.4,_Detail=3.); t.l(tc.outputs['Object'],nz.inputs['Vector']); t.l(t.ramp(nz.outputs[0],[(.32,(.03,.30,.05)),(.55,(.16,.72,.06)),(.75,(.62,.98,.14))]).outputs[0],I['Base Color']); I['Roughness'].default_value=.22; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.05; I['Subsurface Weight'].default_value=.3; I['Subsurface Radius'].default_value=(.4,1,.2); I['Subsurface Scale'].default_value=.12
    lw=t.n('ShaderNodeLayerWeight',_Blend=.3); wk=t.n('ShaderNodeValue'); wk.outputs[0].default_value=0; I['Emission Color'].default_value=(.35,1.,.06,1); t.l(t.math('MULTIPLY',t.math('ADD',t.math('POWER',lw.outputs['Facing'],2.),.10),wk.outputs[0]),I['Emission Strength']); n2=t.n('ShaderNodeTexNoise',_Scale=16.,_Detail=3.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.5,_Distance=.03); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0])
    wm=tissue('wall5',tint=(.55,.22,.95),sat=1.2,val=.9,glow=.10,glow_col=(.45,.10,1.),veins=.6,bump=.9); W=Path([(0,-12,-1),(0,0,-.5),(0,12,-1)]); tunnel(W,lambda S,T:(6.6+.5*np.sin(3*T+S*.5)+.4*np.cos(S*.9))*np.sqrt(np.clip(1-((S-W.L/2)/(W.L/2))**8,.0001,1)),wm,ns=160,nt=220,uv=(4,.09),disp=lambda V,S,T:.7*fbm(V*.4,3)+.08*noise(V*2.5))
    # smaller germs asleep on the walls in the distance
    k=360; S=r.uniform(1,23,k); T_=r.uniform(0,6.28,k); C=np.zeros((k,15,3)); u=np.sin(np.linspace(-np.pi/2,np.pi/2,15))
    for i in range(k): c0=W.pos(np.array([S[i]]),5.7*np.cos(T_[i]),5.7*np.sin(T_[i]))[0]; a=G.rdir(1)[0]; C[i]=c0+a*u[:,None]*.42
    strands('far',C,np.sqrt(np.clip(1-(np.clip(np.abs(u)-.5,0,1)/.5)**2,0,1))[None]*r.uniform(.12,.18,k)[:,None],m,nseg=10)
    k=500; points('mote',np.stack([r.uniform(-5,5,k),r.uniform(-9,6,k),r.uniform(-5,5,k)],1),r.uniform(.008,.03,k),emit('mote',(1,.62,.2),2.2)); he=Hero(); hl=glow('POINT',(0,0,0),70,(1,.52,.10),.5); c=cam(20); light('AREA',(-4,-6,5),420,(.72,1,.45),2.,look=(0,0,0)); light('AREA',(5,1,-4),620,(.45,.20,1),2.,look=(0,0,0)); light('AREA',(3,5,4),460,(.20,.75,1),2.,look=(0,0,0))
    M=23; v=np.sin(np.linspace(-np.pi/2,np.pi/2,M)); prof=np.sqrt(np.clip(1-(np.clip(np.abs(v)-.52,0,1)/.48)**2,0,1))
    def curves(t):
        P,A,L,sp,ph=G.state(t); wv=float(ss(.18,.5,t)); n=len(P); si=np.cross(A,[.3,.5,.8]); si/=np.linalg.norm(si,axis=1,keepdims=True)+1e-6; w=(.10+.05*np.sin(t*17*wv+ph[:,0]))[:,None]; bend=w*(1-v**2)[None]+.05*wv*np.sin(v[None]*4+t*21+ph[:,1:2]); jig=.05*wv*np.stack([np.sin(t*11+ph[:,0]),np.cos(t*13+ph[:,1]),np.sin(t*9+ph[:,2])],1); C=(P+jig)[:,None]+A[:,None]*(v*L)[None,:,None]*.62+si[:,None]*bend[...,None]; pin=1-.80*sp*np.exp(-(v/.16)**2); fr=np.ones(n)
        if 1.2<t<=GO+.4: dn=P/np.linalg.norm(P,axis=1,keepdims=True); a=kf(t,(0,-.9),(1.9,.55),(3,1.0)); e_=kf(t,(0,-1.2),(1.8,1.5),(3,.2))/9.; w_=np.array([math.sin(a),-math.cos(a),e_]); w_/=np.linalg.norm(w_); fr=1-ss(.84,.92,dn@w_)*float(ss(1.2,1.6,t))*(np.arange(n)%9!=0)*(P@w_>1.)
        if t>GO: f0=fr; dn=P/np.linalg.norm(P,axis=1,keepdims=True); a=kf(t,(0,-.9),(1.9,.55),(3,1.0)); cd=dn@np.array([math.sin(a),-math.cos(a),0]); fr=np.where((cd>.45)&(np.arange(n)%7!=0),1-float(ss(GO+.05,GO+.35,t)),1.); fr=np.minimum(fr,f0)
        return C,(.235*prof*pin)[None]*fr[:,None]
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-GO,0); sh=shk(t,.02+.10*float(ss(GO,GO+.5,t)),10); a=kf(t,(0,-.9),(1.9,.55),(3,1.0)); D_=kf(t,(0,4.6),(.5,5.4),(1.85,9.2),(GO+.05,9.0),(2.75,4.6),(3.,4.3)); key(c,f,np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,-1.2),(1.8,1.5),(3,.2))])+sh,np.array([0,0,.25])+sh*.5,roll=kf(t,(0,.5),(1.8,-.15),(3,.25)),up=(0,0,1)); keyv(hl.data,'energy',f,70+160*float(ss(GO,GO+.5,t))); he.put(f,np.array([.04*math.sin(t*37)*float(ss(.4,1.2,t)),0,.08*math.sin(t*4)]),1.0); v_=wk.outputs[0]; v_.default_value=kf(t,(0,.0),(.18,.0),(.45,1.1),(1.8,.9),(2.6,1.3)); v_.keyframe_insert('default_value',frame=f)
    def upd(f):
        t=f/FPS; C,R=curves(t); o=strands('germs',C,R,m,nseg=14); C2,_=curves(t+.012)
        if C2.shape==C.shape: velocity(o.data,np.repeat(((C2-C)/.012/FPS).reshape(-1,3),14,0))
        else: velocity(o.data,np.zeros((C.size//3*14,3)))
        he.shape(t,.05+.10*float(ss(.5,2.2,t)),axis=(math.sin(t*3),0,1),st=1+.07*math.sin(t*16))
    return upd
if __name__=='__main__': run('p5b',build)
