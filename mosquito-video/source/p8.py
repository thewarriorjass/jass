"""Shot 8: sucked up the straw. Golden walls, cells pulled into bullets."""
from cells import *
N=54
PT=Path([(0,0,0),(.4,7,.6),(-.8,15,2.0),(.9,24,4.2),(1.4,33,7.),(-.6,43,9.6),(-1.6,53,12.6),(0,64,16),(1.4,76,19.4),(.3,90,23),(0,104,26)],1400); RT=1.75
def rad(S,T): return RT+.07*np.sin(2*T+S*.2)-.13*np.exp(-(((S/1.5)%1.-.5)/.12)**2)
def mat_straw():
    m=D.materials.new('straw'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; uv=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(uv.outputs['UV'],sx.inputs[0]); nz=t.n('ShaderNodeTexNoise',_Scale=3.,_Detail=5.,_Distortion=.8); t.l(uv.outputs['UV'],nz.inputs['Vector']); mp=t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9.,.35,1); t.l(uv.outputs['UV'],mp.inputs[0]); st=t.n('ShaderNodeTexNoise',_Scale=4.,_Detail=4.); t.l(mp.outputs[0],st.inputs['Vector'])
    c=t.ramp(t.math('ADD',t.math('MULTIPLY',nz.outputs[0],.5),t.math('MULTIPLY',st.outputs[0],.5)),[(.36,(.12,.018,.001)),(.50,(.48,.115,.004)),(.64,(.95,.40,.03))]).outputs[0]; t.l(c,I['Base Color']); fr=t.math('FRACT',t.math('MULTIPLY',sx.outputs['Y'],1/1.5/.10)); w=t.ramp(t.math('ABSOLUTE',t.math('SUBTRACT',fr,.5)),[(0,(0,0,0)),(.16,(.03,.03,.03)),(.30,(1,1,1))]).outputs[0]; I['Roughness'].default_value=.20; I['Coat Weight'].default_value=.6; I['Coat Roughness'].default_value=.12; mu=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=1; t.l(c,mu.inputs[6]); t.l(w,mu.inputs[7]); t.l(mu.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=.62; b=t.n('ShaderNodeBump',_Strength=.45,_Distance=.07); t.l(st.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
class Bullets:
    """crowd of cells dragged into parachute shapes, all pointing down the tube"""
    def __init__(s,n,seed=3):
        r=np.random.default_rng(seed); m=mat_rbc(); s.K=[]; 
        for k in range(4): V,F=rbc_geo(18,40); z=V[:,2]*(1.1); r2=V[:,0]**2+V[:,1]**2; P=np.stack([V[:,0]*(.80-.10*(k%2)),V[:,1]*.80,z*1.2-(.95+.18*k)*(r2)**1.05+.45],1)*(1+.06*noise(V*1.5,k))[:,None]; me=D.meshes.new(f'bu{k}'); fast_mesh(me,P,F); me.materials.append(m); s.K.append(me)
        s.o=[inst(s.K[i%4],'bu') for i in range(n)]; s.n=n
def build(s):
    world((.10,.030,.002),1.); s.view_settings.exposure=.10; tunnel(PT,rad,mat_straw(),ns=1500,nt=150,uv=(3,.10)); r=np.random.default_rng(5); n=62; bu=Bullets(n); s0=r.uniform(-3,46,n); vr=r.uniform(-3.5,3.5,n); th=r.uniform(0,6.28,n); q=np.sqrt(r.uniform(.30,.62,n))*(RT-.15); he=You(light_=7); c=cam(13.5,None); light('POINT',(0,.5,-.8),11,(1,.86,.62),.25,parent=c); light('POINT',(.3,.8,-6.),75,(1,.62,.22),.4,parent=c); light('POINT',(-.9,-.6,-3.),30,(1,.30,.12),.3,parent=c); k=900; S=r.uniform(0,PT.L-1,k); a=r.uniform(0,6.28,k); qq=np.sqrt(r.uniform(.05,1,k))*(RT-.2); points('pl',PT.pos(S,qq*np.cos(a),qq*np.sin(a)),np.exp(r.normal(-4.1,.4,k)).clip(.006,.035),emit('pl',(1,.80,.42),2.2)); ex=inst(ico('ex',emit('ex',(1.,.10,.06),6.),4)); ex.location=PT.at(PT.L-1.); ex.scale=(2.2,)*3
    X=lambda t: 1.5+16*t+10.5*t*t
    for f in range(-1,N+2):
        t=f/FPS; x=X(t); a=.9+t*2.3+.6*math.sin(t*3); fr=lambda S: [PT.at(np.array(min(S,PT.L-.5)),A) for A in (None,PT.T,PT.N,PT.B)]; p,T,Nn,Bb=fr(x); cr=.62; sh=shk(t,.06,10); pos=p+(Nn*math.cos(a)+Bb*math.sin(a))*cr+sh; hs=x+2.15+.25*math.sin(t*5); P,Th,Nh,Bh=fr(hs); w=a+2.6+.8*math.sin(t*4); hp=P+(Nh*math.cos(w)+Bh*math.sin(w))*.48; lk=lerp(PT.at(np.array(min(x+5.,PT.L-.3))),hp,.5); key(c,f,pos,lk,roll=1.1*t+.45*math.sin(t*3.2),up=Bb); q_=Vector(Th).to_track_quat('Z','Y'); he.put(f,hp,.50,quat=q_@Quaternion((0,0,1),t*5)@Quaternion((1,0,0),.35*math.sin(t*7)),cam=pos)
        for i,o in enumerate(bu.o): si=(s0[i]+vr[i]*t); Si=x+((si+3)%49)-3; P,Ti,Ni,Bi=fr(max(Si,.05)); wi=th[i]+t*1.6; key(o,f,P+(Ni*math.cos(wi)+Bi*math.sin(wi))*q[i],scale=.46,quat=Vector(Ti).to_track_quat('Z','Y')@Quaternion((0,0,1),i+t*3))
    def upd(f): t=f/FPS; he.shape(t,.07,cup=-.85-.15*math.sin(t*11),f=5)
    return upd
if __name__=='__main__': run('p8',build)
