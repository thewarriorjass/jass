"""Shot 5: inside you. A hundred little gas balls: 99 friendly ones, and one that is pure evil (the stinky sulphur gas)."""
from gut import *
from net import *
E_=lambda k,d: float(os.environ.get(k,d)); N=170; EV_=E_('EVIL','2.3')
CO=((.25,1.,.12),(.10,.75,1.),(1.,.82,.10),(1.,.30,.62),(.62,.42,1.),(.95,.95,1.))
def build(s):
    world((.02,.10,.03),1.); s.view_settings.exposure=.12; s.cycles.transmission_bounces=4; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=10; r=np.random.default_rng(21)
    # shell of the big bubble seen from inside
    sm_=D.materials.new('shellm'); ts=NT(sm_); se=ts.n('ShaderNodeEmission'); tc_=ts.n('ShaderNodeTexCoord'); nz_=ts.n('ShaderNodeTexNoise',_Scale=.13,_Detail=1.,_Distortion=.35); ts.l(tc_.outputs['Object'],nz_.inputs['Vector']); nm_=ts.n('ShaderNodeMapping'); ga=ts.ramp(nz_.outputs[0],[(.30,(.02,.42,.10)),(.52,(.14,.80,.06)),(.72,(.62,1.,.16))]).outputs[0]; gb=ts.ramp(nz_.outputs[0],[(.30,(.020,.0,.035)),(.55,(.16,.0,.10)),(.75,(.55,.03,.02))]).outputs[0]; mx_=ts.n('ShaderNodeMix',data_type='RGBA'); mv=ts.n('ShaderNodeValue'); ts.l(mv.outputs[0],mx_.inputs[0]); ts.l(ga,mx_.inputs[6]); ts.l(gb,mx_.inputs[7]); ts.l(mx_.outputs[2],se.inputs[0]); se.inputs[1].default_value=.85; ts.l(se.outputs[0],ts.out.inputs[0]); sh_=ico('shell',sm_,6); V=nrm(np.array([v.co for v in sh_.vertices])); sh_.vertices.foreach_set('co',(V*13.*(1+.05*fbm(V*1.6,3))[:,None]).astype(np.float32).ravel()); sh_.update(); inst(sh_,'shell')
    MB=[princ('g%d'%i,c,.10,coat=1,sss=.25,sss_r=(.6,.6,.6),emis=c,es=.22) for i,c in enumerate(CO)]; ms=[ico('gb%d'%i,m,4) for i,m in enumerate(MB)]; P=[]; R=[]; EP=np.array([.15,1.6,.1])
    while len(P)<99:
        p=nrm(r.normal(0,1,(1,3)))[0]*r.uniform(2.6,9.5); q=r.uniform(.38,.95)
        if np.linalg.norm(p-EP)>2.7 and abs(p[1])<9 and all(np.linalg.norm(p-a)>q+b+.12 for a,b in zip(P,R)): P.append(p); R.append(q)
    P=np.array(P); R=np.array(R); O=[inst(ms[i%6],'gas') for i in range(99)]; ph=r.uniform(0,6.28,(99,3))
    # the evil one: black, cracked, spiky, red inside
    em=D.materials.new('evil'); t=NT(em); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); v=t.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',_Scale=2.6); t.l(tc.outputs['Object'],v.inputs['Vector']); I['Base Color'].default_value=(.012,.006,.010,1); I['Roughness'].default_value=.18; I['Coat Weight'].default_value=1.; cr=t.ramp(v.outputs['Distance'],[(0.,(1.,.30,.02)),(.030,(1.,.03,.0)),(.075,(0,0,0))]).outputs[0]; t.l(cr,I['Emission Color']); es=t.n('ShaderNodeValue'); es.outputs[0].default_value=5.; t.l(es.outputs[0],I['Emission Strength']); b=t.n('ShaderNodeBump',_Strength=.8,_Distance=.10); t.l(v.outputs['Distance'],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0])
    E=ico('evil',em,6); W=nrm(np.array([v_.co for v_ in E.vertices])); eo=inst(E,'evil'); eo.location=tuple(EP); ns=64; sd=fib(ns); sL=r.uniform(.55,1.25,ns); sm=princ('spk',(.02,.004,.012),.16,coat=1,rim=(1.,.06,.02),rim_s=1.4); sp=Spikes(sd*.82+EP,sd,sL,np.full(ns,.17),sm); el=glow('POINT',tuple(EP),0,(1.,.08,.02),1.2); el2=glow('POINT',tuple(EP+[0,-3,1]),0,(.75,.10,1.),.8)
    c=cam(24,2.); glow('AREA',(-7,-8,8),1500,(1,.95,.70),4,look=(0,0,0)); glow('AREA',(8,-5,-3),800,(.4,.8,1),4,look=(0,0,0)); light('AREA',(0,10,4),1200,(.5,1.,.35),5,look=(0,0,0))
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-EV_,0); u=float(ss(EV_-.10,EV_+.16,t)); a=kf(t,(0,-.75),(EV_,.10),(N/FPS,.35)); dA=kf(t,(0,11.5),(EV_-.12,9.2),(EV_+.14,4.6),(N/FPS,3.7)); cp=EP*u+np.array([math.sin(a)*dA,-math.cos(a)*dA,kf(t,(0,2.8),(EV_-.1,.8),(EV_+.2,.3),(N/FPS,-.2))]); lk=np.array([0,.6,0])*(1-u)+EP*u; sh=shk(t,.02+.42*math.exp(-q*6)*(q>0)+.05*(q>0),13); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.35),(EV_,-.08),(EV_+.2,.12),(N/FPS,-.10)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,19),(EV_-.1,26),(EV_+.15,24),(N/FPS,27))); keyv(c.data.dof,'focus_distance',f,float(lerp(np.linalg.norm(cp)-3.6,np.linalg.norm(cp-EP)-1.1,u))); keyv(el.data,'energy',f,900*u*(1+.12*math.sin(t*9))+20); keyv(el2.data,'energy',f,260*u); mv.outputs[0].default_value=u; mv.outputs[0].keyframe_insert('default_value',frame=f); es.outputs[0].default_value=.8+1.5*u*(1+.14*math.sin(t*9)); es.outputs[0].keyframe_insert('default_value',frame=f)
        for i,o in enumerate(O):
            w=P[i]+.14*np.array([math.sin(t*2.1+ph[i,0]),math.sin(t*1.8+ph[i,1]),math.cos(t*2.3+ph[i,2])]); d=w-EP; l=np.linalg.norm(d); w=w+d/l*(2.9*math.exp(-l/6.))*(1-math.exp(-q*7))+(.05*np.sin(np.array([61,53,47])*t+ph[i]) if q>0 else 0)*math.exp(-q*1.2); near=np.linalg.norm(w-cp)<R[i]+1.0; key(o,f,w,scale=float(.001 if near else R[i]*(1+.04*math.sin(t*7+i))))
    def upd(f):
        t=f/FPS; q=max(t-EV_,0); g=1+.55*(1-math.exp(-q*11))*(1+.35*math.exp(-q*6)*math.sin(q*34)) if q>0 else .55; la=.12*max(0,math.sin((q-.55)*24))*(q>.55)*math.exp(-max(q-.55,0)*1.3); Q=W*(1+.10*fbm(W*2.2+t*.3,3)+la)[:,None]*.86*g; E.vertices.foreach_set('co',Q.astype(np.float32).ravel()); E.update(); sp.P=sd*.78*g*(1+la)+EP; sp.set(np.full(ns,(.25+.85*(1-math.exp(-q*14))+la*1.5) if q>0 else .25))
    return upd
if __name__=='__main__': run('g5',build)
