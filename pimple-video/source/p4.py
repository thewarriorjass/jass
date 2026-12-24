"""Shot 4: dead skin flakes tumble in and lock the exit. The last one slams, the drop splats against it."""
from w2 import *
from p3 import hair_shaft
N=60; HIT=22
PATH=Path([(0,4,0),(0,-3,0),(0,-9,0),(0,-16,0)])
def rad(S,T): return 2.6+.16*np.cos(2*T+.3*S)+.12*np.sin(3*T-.5*S)+.10*np.abs(np.sin(S*1.2))**.6+.25*ss(12,17,S)
def mat_flake():
    m=D.materials.new('flake'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=3.2,_Detail=5.); t.l(tc.outputs['Object'],nz.inputs['Vector']); vo=t.n('ShaderNodeTexVoronoi',_Scale=5.5,feature='DISTANCE_TO_EDGE'); t.l(tc.outputs['Object'],vo.inputs['Vector']); ed=t.ramp(vo.outputs['Distance'],[(0,(0,0,0)),(.09,(1,1,1))]).outputs[0]; c=t.ramp(nz.outputs[0],[(.3,(.80,.52,.32)),(.55,(.97,.80,.60)),(.75,(1,.93,.80))]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=.28; t.l(c,mx.inputs[6]); t.l(ed,mx.inputs[7]); col=mx.outputs[2]; t.l(col,I['Base Color']); I['Roughness'].default_value=.42; I['Coat Weight'].default_value=.5; I['Coat Roughness'].default_value=.12; bk=t.n('ShaderNodeValue'); bk.name='back'; bk.outputs[0].default_value=0; mc=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mc.inputs[0].default_value=1; t.l(col,mc.inputs[6]); mc.inputs[7].default_value=(.45,.80,1.,1); t.l(mc.outputs[2],I['Emission Color']); t.l(bk.outputs[0],I['Emission Strength'])
    h=t.math('ADD',t.math('MULTIPLY',ed,.6),nz.outputs[0]); b=t.n('ShaderNodeBump',_Strength=.7,_Distance=.05); t.l(h,b.inputs['Height']); t.l(b.outputs[0],I['Normal']); tr=t.n('ShaderNodeBsdfTranslucent'); t.l(col,tr.inputs[0]); t.l(b.outputs[0],tr.inputs['Normal']); mm=t.n('ShaderNodeMixShader'); mm.inputs[0].default_value=.45; t.l(p.outputs[0],mm.inputs[1]); t.l(tr.outputs[0],mm.inputs[2]); t.l(mm.outputs[0],t.out.inputs[0]); return m
def flakes(m,k=5,seed=8):
    """thin, curled, ragged plates; normal along y, radius about 1"""
    out=[]; n=40; th=np.linspace(0,2*np.pi,72,endpoint=False); r=np.linspace(0,1,n)
    for i in range(k):
        q=np.random.default_rng(seed+i); ph=q.uniform(0,6.28,6); ed=1+.13*np.sin(th*2+ph[0])+.10*np.sin(th*3+ph[1])+.07*np.sin(th*5+ph[2])+.05*np.sin(th*9+ph[3])+.035*np.sin(th*17+ph[4]); Rr=r[:,None]*ed[None]; X,Z=Rr*np.cos(th),Rr*np.sin(th); Y=.22*(X*math.cos(ph[5])+Z*math.sin(ph[5]))**2-.10*(X*math.sin(ph[5])-Z*math.cos(ph[5]))**2+.09*fbm(np.stack([X*1.6,Z*1.6,0*X+i*3],-1),3); T=.035*(1-r[:,None]**6)+.004; V=np.concatenate([np.stack([X,Y+T,Z],-1).reshape(-1,3),np.stack([X,Y-T,Z],-1).reshape(-1,3)]); id_=np.arange(n*72).reshape(n,72); a,b=id_[:-1],id_[1:]; F=np.stack([a,np.roll(a,-1,1),np.roll(b,-1,1),b],-1).reshape(-1,4); O=n*72; e=id_[-1]; W=np.stack([e,np.roll(e,-1),np.roll(e,-1)+O,e+O],-1); F=np.concatenate([F,F[:,::-1]+O,W]); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); me=D.meshes.new(f'fk{i}'); fast_mesh(me,V,F); me.materials.append(m); out.append(me)
    return out
def build(s):
    world((.30,.62,.95),.55); s.view_settings.exposure=.12; m=tissue(tint=(1.,.58,.58),sat=1.25,glow=.05,veins=.3,bump=.8); tunnel(PATH,rad,m,ns=300,nt=240,uv=(2,.10),disp=lambda V,S,T:.18*fbm(V*.9,3)+.05*noise(V*4)); hair_shaft(PATH,0,PATH.L,.42,420,hc=lambda S:(1.25+.12*np.sin(S*.4),.75+.1*np.cos(S*.5)))
    fm=mat_flake(); FK=flakes(fm); r=np.random.default_rng(6); it=[]
    for i in range(46):
        ring=i%23; rr=[0,1.05,2.1][0 if ring<2 else 1 if ring<9 else 2]; a=(ring*2.399)+r.uniform(-.2,.2); lay=i//23; tg=np.array([rr*math.cos(a),-6.6-.5*lay-r.uniform(0,.35),rr*math.sin(a)]); a0=a+r.uniform(-.5,.5); st=np.array([2.7*math.cos(a0),-r.uniform(1.8,8.5),2.7*math.sin(a0)]); t1=r.uniform(-.34,-.05)-(.12 if rr>1.5 else 0); it.append((inst(FK[i%5]),st,tg,t1-r.uniform(.22,.42),t1,r.uniform(-1,1,3)*1.5,r.uniform(-.28,.28,3)+[0,r.uniform(0,6.28),0],r.uniform(.85,1.2)))
    big=[(inst(FK[1]),np.array([-2.2,-3.4,2.4]),np.array([-.25,-5.75,.15]),-.34,0.,np.array([2.4,1.,-2.]),np.array([.10,.4,-.08]),1.75),(inst(FK[3]),np.array([2.4,-2.6,-2.4]),np.array([.55,-5.95,-.75]),-.30,-.05,np.array([-2.,1.,2.]),np.array([-.12,2.4,.10]),1.45)]
    # loose crumbs
    k=420; cp0=np.stack([r.normal(0,1.2,k),r.uniform(-7,-1,k),r.normal(0,1.2,k)],1); cv=np.stack([r.normal(0,2.2,k),r.uniform(1,9,k),r.normal(0,2.2,k)],1); cr=np.exp(r.normal(-3.6,.5,k)).clip(.01,.10)
    sky=inst(ico('sky',emit('sky',(.42,.80,1.),3.2),5)); sky.location=(0,-19,0); sky.scale=(9,3,9); BK=[n for n in fm.node_tree.nodes if n.name=='back'][0].outputs[0]; he=Hero(); c=cam(17); SK=light('AREA',(0,-13,0),2600,(.50,.84,1),5.,look=(0,0,0)); light('POINT',(.6,.9,.2),330,(1,.62,.42),.3,parent=c); RL=light('POINT',(-1.5,-2.4,-1.2),0,(1,.16,.05),.5); hl=glow('POINT',(0,0,0),14,(1,.55,.1),.2)
    for f in range(-1,N+2):
        t=(f-HIT)/FPS; h=max(t,0); sh=shk(t+3,.03+.30*math.exp(-h*6)*(t>=0),12); key(c,f,np.array([.35*math.sin(t*2.2),kf(t,(-.75,3.4),(0,-1.7),(.10,-1.2),(1.3,-1.9)),-.25])+sh,look=(sh[0]*.3,-6,.0),roll=kf(t,(-.75,-.55),(0,0),(1.3,.20))+sh[2]*.3,up=(0,0,1))
        for o,st,tg,t0,t1,w,e,sc in it+big: u=float(np.clip((t-t0)/(t1-t0),0,1)); u=u**1.7; p=st*(1-u)+tg*u+np.array([0,1.2*math.sin(math.pi*u),0]); p=p+np.array([0,.10*math.exp(-h*9)*math.sin(h*50)*(t>=0)+.05*math.sin(t*31+st[0]*5)*(t>.45)*0,0]); key(o,f,p,eul=e+w*(1-u)*2.2,scale=sc*float(ss(-.9,-.5,(t-t0)*3)) if t<t0+.1 else sc)
        hp=np.array([.0,kf(t,(-.75,1.2),(-.2,-1.6),(.03,-4.95),(.20,-4.75),(.55,-4.2),(1.3,-4.)),-.10]); hp=np.array([.35*math.sin(t*6)*math.exp(-h*2),(1.2+(t+.75)/.78*-6.15) if t<.03 else kf(t,(.03,-4.95),(.18,-4.9),(.60,-4.3),(1.3,-4.2)),-.15-.25*h]); he.put(f,hp,.52); key(hl,f,hp+[0,1.0,.2]); keyv(SK.data,'energy',f,kf(t,(-.7,3200),(-.02,1500),(.03,260),(1.3,120))); BK.default_value=kf(t,(-.7,.75),(-.15,.55),(.03,.10),(.5,.03)); BK.keyframe_insert('default_value',frame=f); keyv(RL.data,'energy',f,260*float(ss(0,.35,t))*(.8+.2*math.sin(t*9)))
    def upd(f):
        t=(f-HIT)/FPS; h=max(t,0); sq=kf(t,(.0,0),(.05,1.),(.16,.75),(.40,0)); he.shape(t+2,.08+.20*math.exp(-h*2.5)*(t>.1),axis=(0,-1,0),st=1.25 if t<0 else 1.,tail=.5 if t<0 else 0,sq=sq)
        if t>0: L=(1-math.exp(-h*2.6))/2.6; P=np.array([0,-5.4,0])+(cp0-[0,-4,0])*.35+cv*L-np.array([0,0,1.2])*h*h; points('crumb',P,cr,fm,vel=cv*math.exp(-h*2.6)/FPS)
        else: points('crumb',cp0,cr*.6,fm,vel=np.tile([0,-.15,0],(k,1)))
    return upd
if __name__=='__main__': run('p4',build)
