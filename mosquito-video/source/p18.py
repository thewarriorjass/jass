"""Shot 18: the next trip. A brain freezes over, blue lightning, then frost closes over the lens."""
from cells import *
import gyri
N=110; FRZ=float(os.environ.get('T18','.25'))
def build(s):
    env('night',1.15,rot=.6,sat=1.5,tint=(.35,.75,1.65),ex=.10); r=np.random.default_rng(77)
    m=D.materials.new('brain'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; at=t.n('ShaderNodeAttribute',attribute_name='fz'); va=t.n('ShaderNodeAttribute',attribute_name='val'); tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=3.5,_Detail=7.); t.l(tc.outputs['Object'],nz.inputs['Vector']); pk=t.ramp(va.outputs['Fac'],[(0,(.20,.006,.030)),(.50,(.66,.10,.13)),(1,(.90,.36,.32))]).outputs[0]; ic=t.ramp(t.math('ADD',t.math('MULTIPLY',va.outputs['Fac'],.7),t.math('MULTIPLY',nz.outputs[0],.4)),[(.10,(.0,.05,.34)),(.55,(.03,.34,.86)),(1.05,(.50,.90,1.))]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(at.outputs['Fac'],mx.inputs[0]); t.l(pk,mx.inputs[6]); t.l(ic,mx.inputs[7]); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.24; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.05; I['Subsurface Weight'].default_value=.35; I['Subsurface Radius'].default_value=(1,.5,.5); I['Subsurface Scale'].default_value=.12; n2=t.n('ShaderNodeTexNoise',_Scale=22.,_Detail=6.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.40,_Distance=.03); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(mx.outputs[2],I['Emission Color']); t.l(t.math('MULTIPLY',at.outputs['Fac'],.16),I['Emission Strength']); t.l(p.outputs[0],t.out.inputs[0])
    me=ico('brain',m,8); V=nrm(np.array([v.co for v in me.vertices])); fold=1-np.exp(-(np.abs(gyri.sample(V+.035*np.stack([noise(V*3.,k) for k in (1,2,3)],-1)))/.42)**1.25); fis=np.exp(-((V[:,0]+.012*noise(V*7.))/.075)**2)*ss(-.35,.1,V[:,2]); fold=fold*(1-fis); q=1+.135*(fold-.6)-.22*fis; B=V*np.array([1.72,2.15,1.50])*q[:,None]; B[:,2]=np.where(B[:,2]<-.55,-.55+(B[:,2]+.55)*.62,B[:,2]); me.vertices.foreach_set('co',B.astype(np.float32).ravel()); me.update(); fattr(me,np.clip(fold,0,1),'val'); br=inst(me,'brain'); src=np.array([-.4,-2.0,-.7]); ds=np.linalg.norm(B-src,axis=1)+.55*fbm(V*3.,3)
    vm=princ('bv',(.62,.01,.03),.2,coat=1); C=[]
    for k in range(18):
        d=nrm(r.normal(0,1,3)+[0,-.6,.5]); g=nrm(r.normal(0,1,3)); pts=[]
        for i in range(34): g=nrm(g+r.normal(0,.35,3)); d=nrm(d+g*.045); pts.append(d*np.array([1.72,2.15,1.5])*1.045*(1 if d[2]*1.5>-.55 else .8))
        C.append(pts)
    VC=np.array(C); VR=np.linspace(.032,.009,34)[None]*np.ones((18,1)); VD=np.linalg.norm(VC-src,axis=-1)
    # ice crystals that shoot out of the frozen surface
    k=1300; idx=r.choice(np.where((B[:,1]<1.2)&(fold>.6))[0],k); P0=B[idx]; dn=ds[idx]; ax=nrm(P0*[1/1.72**2,1/2.15**2,1/1.5**2]+r.normal(0,.10,(k,3))); Ln=np.exp(r.normal(-2.0,.60,k)).clip(.05,.75); Wd=Ln*r.uniform(.055,.105,k); im=glassy('icx',(.72,.93,1.),rough=.03,ior=1.28,body=.30,mixc=(.45,.85,1.)); v=np.array([0,.55,.80,1.]); vr=np.array([.9,1.,.72,.02])
    lm=emit('zap',(.45,.80,1.),9.); ZL=glow('POINT',(0,-3,1.5),0,(.35,.70,1),.6); sn=900; S0=np.stack([r.uniform(-5,5,sn),r.uniform(-7,5,sn),r.uniform(-5,5,sn)],1); sr=np.exp(r.normal(-4.4,.40,sn)).clip(.005,.026); sm=emit('snow',(.80,.94,1.),2.2); fog=mat_fog('cold',(.35,.72,1.),.6,.10); fp=np.stack([r.uniform(-5,5,60),r.uniform(-3,6,60),r.uniform(-4.5,-.8,60)],1); s.cycles.transparent_max_bounces=20
    c=cam(29,2.4); light('AREA',(-4.5,-4,4),620,(1,.62,.55),1.4,look=(0,0,.2)); light('AREA',(5,-1,2.5),760,(.25,.62,1),1.6,look=(0,0,.2)); light('AREA',(0,5,4),900,(.45,.80,1),2.,look=(0,0,.5)); light('AREA',(0,-3,-5),200,(.2,.4,1),2.5,look=(0,0,0)); E=N/FPS
    bm=D.materials.new('sky'); t=NT(bm); tc=t.n('ShaderNodeTexCoord'); gr=t.n('ShaderNodeTexGradient',gradient_type='SPHERICAL'); t.l(tc.outputs['Object'],gr.inputs['Vector']); em=t.n('ShaderNodeEmission'); rp=t.ramp(gr.outputs['Fac'],[(0,(.022,.0,.10)),(.30,(.030,.010,.24)),(.62,(.010,.07,.50)),(1.,(.02,.42,.92))]); rp.color_ramp.interpolation='B_SPLINE'; t.l(rp.outputs[0],em.inputs['Color']); em.inputs['Strength'].default_value=1.; t.l(em.outputs[0],t.out.inputs[0])
    pm=D.meshes.new('sky'); pm.from_pydata([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[],[(0,1,2,3)]); pm.materials.append(bm); po=link(D.objects.new('sky',pm)); po.parent=c; po.location=(0,0,-40); po.scale=(34,34,1)
    for a_ in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'): setattr(po,a_,False)
    fr=lambda t: 5.6*float(ss(FRZ,FRZ+1.75,t))
    for f in range(-1,N+2):
        t=f/FPS; a=lerp(float(os.environ.get('A0','-.75')),float(os.environ.get('A1','.10')),float(ss(0,E,t))); D_=kf(t,(0,6.7),(1.4,5.9),(E-.55,5.2),(E,3.2)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,4.9),(E,3.4))]); sh=shk(t,.02+.05*float(ss(E-1.,E,t)),11); key(c,f,cp+sh,np.array([0,0,kf(t,(0,.30),(E,.22))])+sh*.5,roll=kf(t,(0,.16),(E,-.08)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-1.75); key(br,f,(0,0,.06*math.sin(t*2.4)),eul=(0,0,.16*t),scale=1+.018*math.sin(t*9)*(1-float(ss(FRZ,FRZ+1.5,t)))); keyv(ZL.data,'energy',f,170*(max(0,math.sin(t*4.1)*math.sin(t*6.7+1)))**2)
    def upd(f):
        t=f/FPS; F=fr(t); strands('bves',VC@np.array(Matrix.Rotation(.16*t,3,'Z')).T,np.maximum(VR*(1-ss(F+.1,F-.3,VD)),1e-4),vm,nseg=8); fattr(me,ss(F+.12,F-.35,ds),'fz'); me.update(); g=ss(F-.10,F-.75,dn); g=g*(1+.25*np.exp(-np.clip(F-dn-.5,0,9)*3)*np.sin(np.clip(F-dn-.4,0,9)*9)); q=Matrix.Rotation(.16*t,3,'Z'); M=np.array(q); Q0=P0@M.T; X=ax@M.T; strands('icx',Q0[:,None]-X[:,None]*.04+X[:,None]*(Ln*g)[:,None,None]*v[None,:,None],np.maximum((Wd*np.sqrt(np.clip(g,0,1)))[:,None]*vr[None],1e-4),im,nseg=6); 
        for p in D.meshes['icx'].polygons[:1]: pass
        D.meshes['icx'].polygons.foreach_set('use_smooth',np.zeros(len(D.meshes['icx'].polygons),bool)); points('snow',S0+np.array([.5*math.sin(t*1.3),.3*t,-1.1*t]),sr,sm,vel=np.tile([.02,.01,-1.1/FPS],(sn,1))); points('fogp',fp+[0.6*math.sin(t),0,.15*t],np.full(60,1.5)*float(.55+.65*ss(0,1.2,t)),fog)
        rz=np.random.default_rng(f//3); nzp=3 if t>FRZ else 1; C=[]
        for j in range(nzp):
            i0=rz.choice(np.where((V[:,1]<-.2)&(ds<F+1.2 if F>.5 else ds<9))[0]); a0=B[i0]*1.05; d=nrm(rz.normal(0,1,3)); w=np.linspace(0,1,22); d1=nrm(V[i0]); L=rz.uniform(1.,2.2); pts=[]
            for u in w: dd=nrm(d1+d*u*L*.7); pts.append(dd*np.array([1.72,2.15,1.5])*1.09+rz.normal(0,.045,3))
            C.append(np.array(pts)@M.T)
        strands('zap',np.array(C) if nzp==3 else np.array(C*3),np.full((3,22),.0135)*(1 if (f%7)<5 else .01),lm,nseg=5)
    return upd
if __name__=='__main__': run('p18',build)
