"""Shot 5: air rushes in and thousands of air sacs balloon at once."""
from w import *
N=42
PATH=Path([(0,0,0),(.6,-7,.8),(-.8,-14,.3),(.3,-22,1.2),(0,-32,1.5)])
def build(s):
    world((.10,.01,.05),1); s.view_settings.exposure=.05; r=np.random.default_rng(6); m=D.materials.new('alv'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); oi=t.n('ShaderNodeObjectInfo'); mp=t.n('ShaderNodeVectorMath',operation='ADD'); t.l(tc.outputs['Object'],mp.inputs[0]); t.l(oi.outputs['Location'],mp.inputs[1]); nz=t.n('ShaderNodeTexNoise',_Scale=2.3,_Detail=2.); t.l(mp.outputs[0],nz.inputs['Vector']); wm=t.n('ShaderNodeMix',data_type='RGBA'); wm.inputs[0].default_value=.22; t.l(mp.outputs[0],wm.inputs[6]); t.l(nz.outputs['Color'],wm.inputs[7]); v=t.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',_Scale=2.9); t.l(wm.outputs[2],v.inputs['Vector']); web=t.ramp(v.outputs['Distance'],[(0,(1,1,1)),(.045,(.8,.8,.8)),(.10,(0,0,0))]).outputs[0]
    bc=t.ramp(oi.outputs['Random'],[(0,(1,.40,.36)),(.5,(1,.55,.50)),(1,(.98,.34,.42))]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(web,mx.inputs[0]); t.l(bc,mx.inputs[6]); mx.inputs[7].default_value=(.62,.008,.03,1); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.2; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.04; I['Subsurface Weight'].default_value=0.; I['Subsurface Radius'].default_value=(1,.35,.3); I['Subsurface Scale'].default_value=.25; lw=t.n('ShaderNodeLayerWeight',_Blend=.3); I['Emission Color'].default_value=(1,.12,.14,1); t.l(t.math('MULTIPLY',lw.outputs['Facing'],.5),I['Emission Strength']); t.l(p.outputs[0],t.out.inputs[0])
    me=ico('alv',m,4); obs=[]; pts=[]
    for i in range(5200):
        sc=r.uniform(1,31.5); a=r.uniform(0,6.28); R0=r.uniform(2.3,4.6); q=PATH.pos(np.array([sc]),R0*np.cos(a),R0*np.sin(a))[0]; rr=r.uniform(.55,1.05)
        if all(np.linalg.norm(q-x)>.78*(rr+y) for x,y in pts[-900:]): pts.append((q,rr)); o=inst(me); o.rotation_euler=r.uniform(0,6,3); obs.append((o,q,rr,sc,a,R0,r.uniform(0,.12)))
    print('alveoli',len(obs)); c=cam(15); light('POINT',(0,.2,.1),110,(1,.86,.78),.4,parent=c); L2=light('POINT',(0,.3,-7),420,(.30,.80,1),.6,parent=c); light('POINT',(1.4,-1,-3.4),120,(1,.25,.65),.4,parent=c)
    n=1000; ds=r.uniform(-6,34,n); da=r.uniform(0,6.28,n); dr=np.sqrt(r.uniform(.22,1,n))*1.8; air=emit('air',(.45,.88,1),5.); wind=[]
    C=[];R=[]; u=np.linspace(0,1,8)
    for i in range(n): L=r.uniform(.5,2.2); C.append(np.stack([dr[i]*np.cos(da[i]+u*.5),-(ds[i]+u*L),dr[i]*np.sin(da[i]+u*.5)],1)); R.append(.0015*np.sin(np.pi*np.clip(u,.02,.98)))
    wo=strands('wind',np.array(C),np.array(R),air,nseg=4); wo.hide_render=True
    for f in range(-1,N+2):
        t=f/FPS; sc=1.5+t*4.8+t*t*1.2; sh=shk(t,.05,8); key(c,f,PATH.pos(np.array([sc]),sh[0],sh[1])[0],PATH.at(sc+4),roll=t*.55-.3,up=(0,0,1)); key(wo,f,(0,-t*30,0))
        for o,q,rr,s0,a,R0,dl in obs:
            x=t-.10-dl-max(0,(s0-sc))*.012; g=1-math.exp(-max(x,0)*6)*math.cos(max(x,0)*15) if x>0 else 0; k=.80+.36*g; pp=PATH.at(s0); key(o,f,pp+(q-pp)*(1.03-.09*g),scale=rr*k)
if __name__=='__main__': run('s5',build)
