"""Shot 4a: spike tickles a nerve ending, electricity races along the nerve with the camera chasing it."""
from w import *
N=86; T0=.90
PATH=Path([(0,0,0),(.8,-6,.5),(-1.6,-13,1.9),(.8,-20,3.1),(2.4,-27,3.2),(0,-34,5.),(-2.2,-42,6.),(0,-51,8),(1,-60,9)])
def sp(t): return 1.2 if t<T0 else 1.2+ (t-T0)*8+ (t-T0)**2*11
def build(s):
    world((.012,.004,.035),1); s.view_settings.exposure=.2; r=np.random.default_rng(3); q=r
    # main nerve = bundle of twisting fibres, plus side branches
    S=np.linspace(0,PATH.L,260); C=[];R=[]
    for k in range(9): a=k*2*np.pi/8+S*.35; rr=.27 if k else 0; w=.05*np.sin(S*1.3+k); C.append(PATH.pos(S,(rr+w)*np.cos(a),(rr+w)*np.sin(a))); R.append(np.full(260,.155+.02*np.sin(k*3))+.03*np.sin(S*2.2+k))
    m=D.materials.new('nerve'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; I['Roughness'].default_value=.28; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.06; I['Subsurface Weight'].default_value=.4; I['Subsurface Radius'].default_value=(1,.4,.3); I['Subsurface Scale'].default_value=.12
    ge=t.n('ShaderNodeNewGeometry'); at=t.n('ShaderNodeAttribute',attribute_name='sarc'); nz=t.n('ShaderNodeTexNoise',_Scale=3.,_Detail=4.); t.l(t.ramp(nz.outputs[0],[(.3,(.72,.22,.30)),(.6,(1.,.62,.45)),(.8,(1,.84,.62))]).outputs[0],I['Base Color']); b=t.n('ShaderNodeBump',_Strength=.4,_Distance=.05); t.l(nz.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal'])
    head=t.n('ShaderNodeValue'); head.name='head'; head.outputs[0].default_value=-5; d=t.math('SUBTRACT',head.outputs[0],at.outputs['Fac']); front=t.math('MULTIPLY',t.math('GREATER_THAN',d,-.25),t.math('EXPONENT',t.math('MULTIPLY',t.math('MAXIMUM',d,0.),-.85))); n2=t.n('ShaderNodeTexNoise',_Scale=7.,_Detail=3.); fl=t.ramp(n2.outputs[0],[(.38,(.12,.12,.12)),(.60,(1,1,1))]).outputs[0]
    t.l(t.ramp(front,[(0,(.10,.12,1)),(.35,(.10,.62,1)),(.85,(.35,.80,1)),(1,(.8,.95,1))]).outputs[0],I['Emission Color']); t.l(t.math('MULTIPLY',t.math('MULTIPLY',front,fl),7.),I['Emission Strength']); t.l(p.outputs[0],t.out.inputs[0])
    def tube(name,C,R,arc,seg=12):
        o=strands(name,C,R,m,nseg=seg); me=o.data; a=me.attributes.new('sarc','FLOAT','POINT'); a.data.foreach_set('value',np.repeat(np.asarray(arc).reshape(-1),seg).astype(np.float32)); return o
    tube('nv',np.array(C),np.array(R),np.repeat(S[None],9,0))
    nb=90; bs=r.uniform(1,PATH.L-2,nb); u=np.linspace(0,1,26); C=[];R=[];Ar=[]
    for i in range(nb):
        a=r.uniform(0,6.28); L=r.uniform(3,8); ph=r.uniform(0,6.28,3); base=PATH.pos(np.array([bs[i]]),.2*np.cos(a),.2*np.sin(a))[0]; pp,tt,nn,bb=PATH.frame(bs[i]); d=nn*np.cos(a)+bb*np.sin(a); x=base+d*(L*u[:,None])+tt*(L*.7*u[:,None]**1.4)+(nn*np.sin(u*5+ph[0])[:,None]+bb*np.sin(u*7+ph[1])[:,None])*.35*u[:,None]; C.append(x); R.append(r.uniform(.05,.12)*(1-.8*u)); Ar.append(bs[i]+L*u*.8)
    for k in range(22): a=r.uniform(0,6.28); L=r.uniform(.5,1.25); e=np.stack([(.18+.5*u)*np.cos(a)*L+.05*np.sin(u*9+a),.05+u*L*.95,(.18+.5*u)*np.sin(a)*L+.05*np.cos(u*8)],1); C.append(e); R.append(.055*(1-.75*u)); Ar.append(-u*.6)
    tube('br',np.array(C),np.array(R),np.array(Ar),8)
    cells=ico('cell',princ('cell',(.42,.05,.16),.25,coat=1,sss=.3,sss_s=.2,rim=(1,.15,.55),rim_s=.55,col2=(.75,.12,.10),bump=.3),4)
    for i in range(170):
        sc=r.uniform(0,PATH.L); a=r.uniform(0,6.28); R0=r.uniform(3.0,6.5); o=inst(cells); o.location=PATH.pos(np.array([sc]),R0*np.cos(a),R0*np.sin(a))[0]; o.scale=r.uniform(.5,1.7,3); o.rotation_euler=r.uniform(0,6,3)
    n=900; ds=r.uniform(0,PATH.L,n); da=r.uniform(0,6.28,n); dr=r.uniform(.7,4,n); points('mote',PATH.pos(ds,dr*np.cos(da),dr*np.sin(da)),r.uniform(.008,.03,n),emit('mote',(.35,.65,1),2.))
    po=inst(pollen(mat_pollen()),'pollen'); c=cam(17); L=light('POINT',(0,0,0),0,(.25,.65,1),.25); light('AREA',(-3,4,4),260,(1,.55,.35),2,look=(0,-2,0)); light('AREA',(3,2,-3),180,(.55,.25,1),2,look=(0,-2,0)); hl=light('POINT',(.8,.8,0),45,(1,.35,.55),.4,parent=c)
    for f in range(-1,N+2):
        t_=f/FPS; h=sp(t_); b=max(0,h-kf(t_,(0,3.2),(T0,3.2),(1.0,4.6),(2,5.2))); a=2.2+t_*1.5; Rr=kf(t_,(0,1.55),(T0,1.45),(1.,1.35),(2,1.2)); sh=shk(t_,.05 if t_<T0 else .10,9)
        if t_<T0+.12: cp=np.array([2.9,1.75,1.25])*(1-.22*t_/T0)+sh; lk=np.array([.0,.62,.20]); u=ss(T0-.02,T0+.12,t_); cp=cp*(1-u)+(PATH.pos(b,Rr*np.cos(a),Rr*np.sin(a))+sh)*u; lk=lk*(1-u)+PATH.at(h+1.5)*u
        else: cp=PATH.pos(b,Rr*np.cos(a),Rr*np.sin(a))+sh; lk=PATH.at(h+1.5)
        key(c,f,cp,lk,roll=.35*math.sin(t_*3.2)); lp=PATH.pos(np.array([max(h-.3,0)]),.7*math.cos(a),.7*math.sin(a))[0]; key(L,f,lp); keyv(L.data,'energy',f,0 if t_<T0 else 420*(.75+.25*math.sin(f*2.4)))
        v=head.outputs[0]; v.default_value=h if t_>=T0 else -5; v.keyframe_insert('default_value',frame=f)
        tick=.10*math.sin(t_*55)*ss(.08,.16,t_)*ss(T0+.1,T0,t_); key(po,f,(.05+tick,kf(t_,(0,3.0),(.12,1.22),(T0,1.05),(T0+.2,1.9)),.25),eul=(t_*4+tick*3,t_*3,0),scale=.85)
if __name__=='__main__': run('s4',build)
