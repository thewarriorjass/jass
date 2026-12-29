"""Shot 4: one single heat alarm, very close: a gate in the skin of a nerve. You drop into the lock like a key. CLICK: it opens, the lamps turn red, sparks pour in."""
from mouth import *
from hot import *
from r3 import mat_alarm
from w2 import balls
from brain import backdrop
KEY=float(os.environ.get('R4KEY','1.55')); N=int(os.environ.get('R4N','76'))
def lobe(mat,seed=3):
    r=np.random.default_rng(seed); g=np.arange(-1.15,3.2,.075); gx=np.arange(-.2,2.9,.075); C=[];R=[]
    for i in range(34): z=r.uniform(-1.6,1.25); a=r.uniform(-.62,.62); q=r.uniform(1.22,1.85)-.12*(z<0); C.append([q*math.cos(a),q*math.sin(a),z]); R.append(r.uniform(.24,.46))
    C.append([1.55,0,1.25]); R.append(.52); C=np.array(C); R=np.array(R)
    def f(P): d=balls(P,C,R,.20); q=np.hypot(P[...,0],P[...,1]); sock=np.linalg.norm(P-np.array([0,0,1.15]),axis=-1)-1.02; d=np.maximum(d,-sock); d=np.maximum(d,.46-q); wd=np.abs(P[...,1])-P[...,0]*math.tan(math.radians(41)); return np.maximum(d,wd)
    V,F=polygonize(f,(-.1,-1.9,-2.2),(2.6,1.9,2.2),.055); V=np.asarray(V); me=D.meshes.new('lobe'); fast_mesh(me,V,F); me.materials.append(mat); n=fbm(V*1.5,3); fattr(me,np.clip(.5+.8*n+.28*V[:,2],0,1),'val'); fattr(me,0*n,'lit'); return me,V
def mat_prot(name='prot'):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; v=t.n('ShaderNodeAttribute',attribute_name='val').outputs['Fac']; a=t.n('ShaderNodeAttribute',attribute_name='lit').outputs['Fac']; cr=t.ramp(v,[(0,(.0,.10,.22)),(.45,(.0,.42,.52)),(1,(.10,.86,.72))]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(a,mx.inputs[0]); t.l(cr,mx.inputs[6]); mx.inputs[7].default_value=(1.,.12,.01,1); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.25; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.04; I['Subsurface Weight'].default_value=.25; I['Subsurface Radius'].default_value=(.5,1,1); I['Subsurface Scale'].default_value=.15; t.l(mx.outputs[2],I['Emission Color']); t.l(t.math('ADD',.06,t.math('MULTIPLY',a,.45)),I['Emission Strength']); tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise',_Scale=7.,_Detail=3.); t.l(tc.outputs['Object'],n.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.35,_Distance=.06); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def build(s):
    HZ=(.05,.012,.16); world(HZ,1.); s.view_settings.exposure=.10; s.cycles.transmission_bounces=4; s.cycles.max_bounces=5; r=np.random.default_rng(4); pm=mat_prot(); L,LV=lobe(pm); O=[]
    for k in range(4): e=link(D.objects.new(f'piv{k}',None)); e.rotation_euler=(0,0,k*math.pi/2+math.pi/4); o=inst(L,f'lobe{k}'); o.parent=e; O.append((e,o))
    am=mat_alarm('al4'); dm=ico('dome4',am,5); DV=nrm(np.array([v.co for v in dm.vertices])); daz=np.arctan2(DV[:,1],DV[:,0]); fattr(dm,0*daz,'lit'); gm=princ('gld',(.98,.62,.10),.2,coat=1,metallic=.7,emis=(1,.5,.1),es=.04); a=np.linspace(0,2*np.pi,49)
    for i_,(e,o) in enumerate(O): q=inst(dm,'dm'); q.parent=o; q.location=(1.62,0,1.72); q.scale=(.33,.33,.40); rg=strands(f'drg{i_}',np.stack([1.62+.36*np.cos(a),.36*np.sin(a),0*a+1.62],1)[None],np.full((1,49),.085),gm,nseg=10,cap=False); rg.parent=o
    # the skin of the nerve: two layers of round fat heads
    lm=haze(princ('lip',(.42,.10,.95),.18,coat=1,sss=.3,col2=(.80,.16,.85),nscale=.35,emis=(.5,.1,1.),es=.05),HZ,9.,24.); l2=haze(princ('lip2',(.10,.03,.40),.3,coat=.6),HZ,8.,20.); g=.62; X,Y=np.meshgrid(np.arange(-13,13,g),np.arange(-9,18,g*.866),indexing='ij'); X=X+g*.5*(np.arange(X.shape[1])%2)[None]; P=np.stack([X,Y],-1).reshape(-1,2)+r.normal(0,.035,(X.size,2)); q=np.hypot(P[:,0],P[:,1]); P=P[q>2.12]; q=q[q>2.12]; ph=r.uniform(0,6.28,len(P)); R0=r.uniform(.30,.345,len(P)); hgt=lambda t:.20*np.sin(P[:,0]*.5+t*1.6)+.16*np.sin(P[:,1]*.62-t*1.3)+.03*np.sin(t*5+ph)
    h=Juice(light_=9.); c=cam(24,2.4); backdrop(c,cols=((.01,.0,.05),(.035,.008,.14),(.14,.02,.40),(.42,.06,.70)),z=-50,sc=42); light('AREA',(-6,-6,8),900,(1,.70,.45),2.,look=(0,0,0)); light('AREA',(8,-2,6),900,(.30,.70,1),2.2,look=(0,0,0)); light('AREA',(0,9,5),900,(1,.25,.75),2.5,look=(0,0,.5)); G=glow('POINT',(0,0,-1.6),0,(1,.40,.05),.6); GR=[glow('POINT',(2.6*math.cos(b),2.6*math.sin(b),2.6),0,(1,.06,.02),.6) for b in (0.8,2.4,3.9,5.5)]
    k=520; a=r.uniform(0,6.28,k); st=r.uniform(0,1,k); rr=np.sqrt(r.random(k)); ir=r.uniform(.045,.085,k); im=princ('ion',(1.,.50,.02),.2,coat=1,emis=(1.,.55,.03),es=.75); fp=np.stack([r.uniform(-8,8,k),r.uniform(-7,10,k),r.uniform(.6,7,k)],1); n=260; b=r.uniform(0,6.28,n); v0=np.stack([np.cos(b)*r.uniform(1.5,5,n),np.sin(b)*r.uniform(1.5,5,n),r.uniform(1,6,n)],1); r0=np.exp(r.normal(-3.1,.5,n)).clip(.02,.12); SD=Drops(n,h.m)
    def hero(t): u=t/KEY; return np.array([.35*(1-u)*math.sin(t*5),.25*(1-u)*math.cos(t*4),kf(t,(0,5.2),(KEY-.42,2.75),(KEY-.16,2.95),(KEY,1.30))]) if t<KEY else np.array([0,0,1.30-.10*math.exp(-(t-KEY)*7)*math.cos((t-KEY)*30)+.0])
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-KEY,0); hp=hero(t); az=kf(t,(0,-.55),(KEY,.05),(N/FPS,.30)); D_=kf(t,(0,8.8),(KEY,6.6),(KEY+.12,7.0),(N/FPS,6.0)); el=kf(t,(0,.50),(KEY,.62),(N/FPS,.80)); cp=np.array([math.sin(az)*math.cos(el)*D_,-math.cos(az)*math.cos(el)*D_,.8+math.sin(el)*D_]); lk=np.array([0,0,kf(t,(0,2.5),(KEY,1.25),(N/FPS,1.0))]); sh=shk(t,.012+.20*math.exp(-q*8)*(t>=KEY),13); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.14),(KEY,-.04),(N/FPS,.06)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-hp))-.7); h.put(f,hp,.86,cam=cp); op=float(ss(0,.10,q))*(1+.35*math.exp(-q*7)*math.cos(q*28))
        for i,(e,o) in enumerate(O): o.rotation_euler=(0,(.21*op)-.05*float(ss(KEY-.05,KEY,t))*(q<=0),0); o.location=(.20*op,0,0); o.keyframe_insert('rotation_euler',frame=f); o.keyframe_insert('location',frame=f)
        keyv(G.data,'energy',f,150*float(ss(0,.12,q))); [keyv(L_.data,'energy',f,(55*(.8+.2*math.sin(t*2*math.pi*1.25+i*1.57)))*float(ss(0,.08,q))) for i,L_ in enumerate(GR)]
    def upd(f):
        t=f/FPS; q=max(t-KEY,0); on=float(ss(0,.07,q)); fattr(dm,on*(.45+.55*np.clip(np.cos(daz-t*2*math.pi*1.25),0,1)**2)+.05,'lit'); fattr(L,.70*on*np.exp(-(np.hypot(LV[:,0],LV[:,1])/1.25)**2)+.12*on,'lit'); L.update(); dm.update(); h.shape(t,wob=.07+.12*math.exp(-q*4)*(q>0),sq=-.22*math.exp(-q*5)*(q>0)+.25*float(ss(KEY-.14,KEY,t))*(q<=0),ax=(0,0,1))
        z=hgt(t)+.22*np.exp(-((np.hypot(P[:,0],P[:,1])-2-q*13)/.8)**2)*math.exp(-q*1.5)*(q>0); points('l1',np.c_[P,z],R0,lm); points('l2',np.c_[P,z-1.25],R0,l2); s.frame_set(f); cp=np.array(c.location)
        # sparks: float around first, are sucked through the gate after the click
        u=np.clip((q-st*.55)/.42,0,1); A=fp+np.stack([.3*np.sin(t+fp[:,1]),.3*np.cos(t*1.2+fp[:,0]),.2*np.sin(t*1.7+ph[:k] if len(ph)>=k else t)],1); B=np.stack([.98*np.cos(a),.98*np.sin(a),1.9+0*a],1); E=np.stack([.35*np.cos(a),.35*np.sin(a),-3.+0*a],1); w=u[:,None]; W=np.where(w<.6,A+(B-A)*ss(0,.6,w),B+(E-B)*np.clip((w-.6)/.4,0,1)); W=np.where((np.linalg.norm(W-np.array([0,0,1.3]),axis=1)<.95)[:,None],np.array([0,0,1.3])+nrm(W-np.array([0,0,1.3]))*.98,W); points('ions',W,ir*(np.linalg.norm(W-cp,axis=1)>2.4)*(u<.999)+1e-5,im)
        W=np.array([0,0,1.6])+v0*q-np.array([0,0,8.])*q*q; SD.set(W,r0*(q>0)*(W[:,2]>.1)*(np.linalg.norm(W-cp,axis=1)>1.)+1e-5,(v0-np.array([0,0,16.])*q)*(q>0))
    return upd
if __name__=='__main__': run('r4',build)
