"""Shot 16: teaser. A mosquito drops onto the skin and lowers her needle towards the drop, and the lens."""
from w2 import *
N=int(os.environ.get("N16","107")); E=N/FPS; LAND=.42
def tube(pts,n=40):
    from scipy.interpolate import CubicSpline
    pts=np.asarray(pts,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; return CubicSpline(u,pts)(np.linspace(0,u[-1],n))
def body(B):
    r=np.random.default_rng(5); dk=princ('chit',(.030,.018,.014),.28,coat=.8,col2=(.12,.055,.025),nscale=4,bump=.5,bscale=18,rim=(.50,.45,1.),rim_s=.25); wh=princ('scale',(.92,.90,.84),.5)
    th=ico('thx',dk,5,disp=lambda p:1+.05*math.sin(p.x*9)*math.cos(p.y*8)); o=inst(th,'thx',B); o.scale=(.40,.56,.50); hd=inst(th,'hd',B); hd.location=(0,-.74,-.18); hd.scale=(.21,.20,.21)
    em=D.materials.new('eye'); t=NT(em); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; I['Base Color'].default_value=(.02,.16,.13,1); I['Roughness'].default_value=.18; I['Coat Weight'].default_value=1; tc=t.n('ShaderNodeTexCoord'); vo=t.n('ShaderNodeTexVoronoi',_Scale=13.); t.l(tc.outputs['Object'],vo.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=1.,_Distance=.05); t.l(t.math('SUBTRACT',1.,vo.outputs['Distance']),b.inputs['Height']); t.l(b.outputs[0],I['Normal']); lw=t.n('ShaderNodeLayerWeight',_Blend=.4); t.l(t.ramp(lw.outputs['Facing'],[(0,(.01,.06,.05)),(1,(.10,.60,.42))]).outputs[0],I['Emission Color']); I['Emission Strength'].default_value=.3; t.l(p.outputs[0],t.out.inputs[0]); ey=ico('ey',em,5)
    for sd in (1,-1): q=inst(ey,'ey',B); q.location=(sd*.155,-.80,-.16); q.scale=(.135,.17,.19)
    # abdomen with bands and a warm red belly
    am=D.materials.new('abd'); t=NT(am); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; at=t.n('ShaderNodeAttribute',attribute_name='u'); be=t.n('ShaderNodeAttribute',attribute_name='be'); w=t.math('FRACT',t.math('MULTIPLY',at.outputs['Fac'],7.)); band=t.ramp(w,[(0,(.95,.92,.85)),(.16,(.95,.92,.85)),(.22,(.035,.02,.016)),(1,(.10,.045,.025))]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(be.outputs['Fac'],mx.inputs[0]); t.l(band,mx.inputs[6]); mx.inputs[7].default_value=(.75,.01,.01,1); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.25; I['Coat Weight'].default_value=.9; t.l(mx.outputs[2],I['Emission Color']); t.l(t.math('MULTIPLY',be.outputs['Fac'],.9),I['Emission Strength']); t.l(p.outputs[0],t.out.inputs[0])
    n=140; nt=40; u=np.linspace(0,1,n); C=tube([(0,.40,.05),(0,1.2,.10),(0,2.1,-.12),(0,2.9,-.55)],n); R=.29*np.sin(np.pi*np.clip(u*.88+.10,0,1))**.55*(1-.28*u)*(1+.07*np.abs(np.sin(u*7*np.pi))**.5); ao=strands('abd',C[None],R[None],am,nseg=nt); ao.parent=B; a=ao.data.attributes.new('u','FLOAT','POINT'); a.data.foreach_set('value',np.repeat(u,nt).astype(np.float32)); V=np.array([v.co for v in ao.data.vertices]); dz=(V[:,2]-np.repeat(C[:,2],nt))/np.repeat(R,nt); a=ao.data.attributes.new('be','FLOAT','POINT'); a.data.foreach_set('value',(ss(.05,-.55,dz)*np.repeat(ss(.05,.2,u)*ss(.95,.75,u),nt)).astype(np.float32))
    # needle, palps, feathery antennae
    pr=tube([(0,-.90,-.24),(0,-1.45,-.52),(0,-2.15,-.95)],30); nd=strands('ndl',np.stack([pr]),np.stack([np.interp(np.linspace(0,1,30),[0,.08,.8,.93,1],[.060,.045,.036,.034,.004])]),princ('ndm',(.10,.04,.02),.2,coat=1,col2=(.40,.15,.04),nscale=5,rim=(1,.55,.3),rim_s=.4),nseg=14); nd.parent=B
    C=[];Q=[];v=np.linspace(0,1,14)
    for sd in (1,-1):
        an=tube([(sd*.07,-.90,-.06),(sd*.42,-1.35,.16),(sd*.85,-1.85,.05)],14); C.append(an); Q.append(.016*(1-.7*v)); C.append(tube([(sd*.07,-.90,-.26),(sd*.15,-1.15,-.40),(sd*.17,-1.35,-.44)],14)); Q.append(.026*(1-.2*v))
        for j in range(1,13):
            for k in range(9): b0=an[j]; d=r.normal(0,1,3)*[1,.5,1]; d/=np.linalg.norm(d); L=.20*(1-j/17); C.append(b0+(d*L)[None]*v[:,None]+np.array([0,-.10,0])*v[:,None]**2); Q.append(.0035*(1-.7*v))
    for i in range(900):   # fur of scales on the back and head
        d=r.normal(0,1,3); d[2]=abs(d[2])*.9; d/=np.linalg.norm(d); hd_=i%6==0; c0=np.array([0,-.74,-.18]) if hd_ else np.zeros(3); s_=np.array([.21,.20,.21]) if hd_ else np.array([.40,.56,.50]); b0=c0+d*s_; L=r.uniform(.05,.14)*(.6 if hd_ else 1); C.append(b0+(d*L+np.array([0,L*.9,0])*1.)[None]*v[:,None]); Q.append(.0055*(1-.6*v))
    f_=strands('fur',np.array(C),np.array(Q),princ('fur',(.30,.17,.08),.4,coat=.3,col2=(.95,.86,.70),nscale=6),nseg=4); f_.parent=B
    # wings
    wm=D.materials.new('wing'); t=NT(wm); g=t.n('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.12; lw=t.n('ShaderNodeLayerWeight',_Blend=.5); tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=1.3); t.l(tc.outputs['Object'],nz.inputs['Vector']); t.l(t.ramp(nz.outputs[0],[(.3,(.35,.9,1)),(.5,(1,.55,.9)),(.7,(1,.9,.4))]).outputs[0],g.inputs[0]); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.94,.93,.92,1); mx=t.n('ShaderNodeMixShader'); t.l(t.math('ADD',.10,t.math('MULTIPLY',lw.outputs['Fresnel'],.55)),mx.inputs[0]); t.l(tr.outputs[0],mx.inputs[1]); t.l(g.outputs[0],mx.inputs[2]); t.l(mx.outputs[0],t.out.inputs[0]); W=[]
    for sd in (1,-1):
        e=D.objects.new('we',None); link(e); e.parent=B; e.location=(sd*.16,.02,.42); W.append((e,sd)); nn,mm=40,14; U,Vv=np.meshgrid(np.linspace(0,1,nn),np.linspace(-1,1,mm),indexing='ij'); wd=.40*np.sin(np.pi*np.clip(U*.95+.03,0,1))**.7*(.55+.45*U); P=np.stack([sd*(Vv*wd+.10*U),U*2.75,.03*np.sin(U*14+Vv*3)+.05*Vv*Vv],-1).reshape(-1,3); id_=np.arange(nn*mm).reshape(nn,mm); a,b=id_[:-1,:-1],id_[1:,:-1]; F=np.stack([a,b,b+1,a+1],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); me=D.meshes.new('wg'); fast_mesh(me,P,F); me.materials.append(wm); w=inst(me,'wg',e); C=[];Q=[]
        for q in (-1,-.6,-.25,.1,.45,.8,1): uu=np.linspace(.02,.985,14); wd=.40*np.sin(np.pi*np.clip(uu*.95+.03,0,1))**.7*(.55+.45*uu); C.append(np.stack([sd*(q*wd+.10*uu),uu*2.75,.03*np.sin(uu*14+q*3)+.05*q*q],1)); Q.append(np.full(14,.010))
        vo=strands(f'wv{sd}',np.array(C),np.array(Q),dk,nseg=5); vo.parent=e
    return W,dk,wh
HIP=[(-.12,-.28),(.12,-.30),(.34,-.30)]; FOOT=[(1.75,-1.75),(2.55,.55),(1.85,3.25)]
def legs(B,q,dk,wh):
    """six jointed legs from the body matrix to fixed feet"""
    C=[];R=[];W=[];WR=[]; n=60; u=np.linspace(0,1,n)
    for k,((hy,hz),(fx,fy)) in enumerate(zip(HIP,FOOT)):
        for sd in (1,-1):
            h=np.array(B@Vector((sd*.24,hy,hz))); ft=np.array([sd*fx,fy,.03]); 
            if q>0: ft=ft*(1-q)+(h+np.array([sd*(.9+.3*k),(-1.0,.4,1.7)[k],-1.75]))*q
            kn=lerp(h,ft,.34); kn[2]=max(h[2],ft[2])+(.85,1.05,1.0)[k]; an=lerp(h,ft,.74); an[2]=lerp(kn[2],ft[2],.86)+.10; P=[]
            for a,b,m in ((h,kn,16),(kn,an,22),(an,ft,22)): P.append(a+(b-a)*np.linspace(0,1,m)[:,None])
            P=np.concatenate(P); K=np.array([.25,.5,.25]); 
            for _ in range(3): P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]
            rr=np.interp(u,[0,.10,.25,.5,.75,1],[.040,.060,.036,.030,.022,.016]); C.append(P); R.append(rr)
            for z in (.27,.45,.62,.74,.84,.93): i=int(z*n); W.append(P[i-2:i+3]); WR.append(rr[i-2:i+3]*1.12)
    strands('legs',np.array(C),np.array(R),dk,nseg=9); strands('legw',np.array(W),np.array(WR),wh,nseg=9)
def pose(t):
    bob=.05*math.sin(t*9)*math.exp(-max(t-LAND,0)*.8); z=kf(t,(0,4.6),(LAND,1.28)) if t<LAND else 1.32-.30*math.exp(-(t-LAND)*7)*math.cos((t-LAND)*24)*1.; st=float(ss(E-.62,E+.02,t)); y=kf(t,(0,2.2),(LAND,.35)); pit=kf(t,(0,-.35),(LAND,.05),(2.3,.10),(2.75,-.04)); return np.array([.03*math.sin(t*5),y-2.35*st**1.6,z+bob-.02*st]),np.array([pit+.16*float(ss(E-1.3,E-.75,t))*(1-st)-.30*st,.04*math.sin(t*3),.05*math.sin(t*2)])
def build(s):
    world((1,1,1),.55,f'{HERE}/tex/garden2.hdr',rot=.9); W=bpy.context.scene.world.node_tree; bg=[n for n in W.nodes if n.type=='BACKGROUND'][0]; e=[n for n in W.nodes if n.type=='TEX_ENVIRONMENT'][0]; mx=W.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(1.5,.55,.95,1); W.links.new(e.outputs[0],mx.inputs[6]); W.links.new(mx.outputs[2],bg.inputs[0]); s.view_settings.exposure=.05
    sk=Skin(tone=(.70,.34,.24),n=560); sk.set(g=.02,head=0); sk.colour(red=.12,head=0); sk.fuzz(free=.6,g=.02,k=260); light('AREA',(-5,-5,4),620,(1,.62,.34),1.8,look=(0,0,1)); light('AREA',(5,3,4),800,(1,.30,.62),2.,look=(0,0,1)); light('AREA',(4,-6,2.),340,(.35,.55,1),2.,look=(0,0,1)); light('AREA',(0,6,3),500,(1,.45,.25),2.,look=(0,0,1)); B=D.objects.new('B',None); link(B); Wg,dk,wh=body(B); he=Hero(); c=cam(24,3.2); hz=np.array([.05,-2.45,.30])
    for f in range(-1,N+2):
        t=f/FPS; p,e_=pose(t); key(B,f,p,eul=e_); fl=max(float(ss(LAND+.35,LAND,t)),float(ss(E-.6,E-.3,t))); 
        for w,sd in Wg: key(w,f,eul=(.10+.25*fl*math.sin(f*2.4),0,sd*lerp(.13,-1.15,fl)+0) if True else None)
        th=float(ss(2.75,E-.05,t)); a=kf(t,(0,-1.0),(LAND,-.75),(2.4,.42),(E,.06)); D_=kf(t,(0,6.6),(LAND,5.3),(1.6,4.2),(2.75,4.0),(E-.5,4.1),(E,3.3)); h=kf(t,(0,2.5),(LAND,1.5),(2.4,1.15),(E,1.22)); ctr=np.array([0,-.35-.75*th,0]); cp=ctr+np.array([math.sin(a)*D_,-math.cos(a)*D_,h]); lk=np.array([0,-.5-.9*th,kf(t,(0,2.4),(LAND,1.0),(2.4,1.05),(E,1.18))]); sh=shk(t,.02+.12*math.exp(-max(t-LAND,0)*7)*(t>=LAND)+.05*th,12); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,-.25),(LAND,.08),(2.4,-.10),(E,.05)),up=(0,0,1)); tip=np.array(Matrix.Translation(p)@__import__('mathutils').Euler(e_).to_matrix().to_4x4()@Vector((0,-1.3,-.4))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-tip))); j=.05*th*math.sin(t*50); he.put(f,hz+np.array([.30*float(ss(2.6,3.4,t))+j+.75*float(ss(E-1.1,E-.3,t)),-.0,.0]),.31)
    def upd(f):
        t=f/FPS; s.frame_set(f); legs(B.matrix_world.copy(),max(float(ss(LAND,LAND-.22,t)),.8*float(ss(E-.45,E,t))),dk,wh); he.shape(t,.06+.10*float(ss(2.4,3.6,t)),st=.92+.05*math.sin(t*12))
    return upd
if __name__=='__main__': run('p16',build)
