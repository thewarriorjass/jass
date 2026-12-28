"""Inside a brain freeze: the ice crystal (you), slush, straw, cup, cherry"""
from cells import *
def rad_fn(planes,p=46.):
    """star-shaped faceted body: planes = list of (normal, distance). Returns r(dir); smaller p = rounder edges"""
    Nn=nrm(np.array([n for n,_ in planes],float)); Dd=np.array([d for _,d in planes],float)
    def f(V,p=p): q=np.clip(V@Nn.T,0,None)/Dd; m=q.max(1); return 1/(m*((q/m[:,None])**p).sum(1)**(1/p))
    return f
def shard_planes(seed=0,L=1.30,w=.60,tilt=.62):
    r=np.random.default_rng(seed); P=[]; a0=r.uniform(0,1)
    for k in range(6): a=a0+k*math.pi/3+r.normal(0,.05); P.append(((math.cos(a),math.sin(a),r.normal(0,.03)),w*r.uniform(.84,1.10)))
    for sg in (1,-1):
        for k in range(6): a=a0+k*math.pi/3+r.normal(0,.10); P.append(((math.cos(a)*tilt,math.sin(a)*tilt,sg*.78),L*.70*r.uniform(.90,1.10)))
        P.append(((r.normal(0,.12),r.normal(0,.12),sg),L*r.uniform(.96,1.05)))
    return P
def mat_ice(name='ice',tint=(.80,.95,1.),body=.10,mixc=(.35,.80,1.),rough=.02,ior=1.29,es=.12,rim=(.45,.90,1.),rs=.7,crack=.5,bump=.18):
    """clear ice: glass with frosty veins inside, a lit rim and a little body colour so that it reads on any background"""
    m=D.materials.new(name); t=NT(m); g=t.n('ShaderNodeBsdfGlass',_Roughness=rough,_IOR=ior); g.inputs[0].default_value=(*tint,1); tc=t.n('ShaderNodeTexCoord'); nb=t.n('ShaderNodeTexNoise',_Scale=4.,_Detail=3.); t.l(tc.outputs['Object'],nb.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=bump,_Distance=.05); t.l(nb.outputs[0],b.inputs['Height']); t.l(b.outputs[0],g.inputs['Normal'])
    p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; I['Base Color'].default_value=(*mixc,1); I['Roughness'].default_value=.15; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03; lw=t.n('ShaderNodeLayerWeight',_Blend=.42); I['Emission Color'].default_value=(*rim,1); t.l(t.math('ADD',es,t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],2.4),rs)),I['Emission Strength'])
    n2=t.n('ShaderNodeTexNoise',_Scale=1.7,_Detail=6.,_Distortion=1.4); t.l(tc.outputs['Object'],n2.inputs['Vector']); v=t.math('ABSOLUTE',t.math('SUBTRACT',n2.outputs[0],.5)); v=t.ramp(v,[(0,(1,)*3),(.018,(.35,)*3),(.05,(0,)*3)]).outputs[0]; f=t.math('ADD',t.math('ADD',body,t.math('MULTIPLY',v,crack)),t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],2.6),.55)); f.node.use_clamp=True
    mx=t.n('ShaderNodeMixShader'); t.l(f,mx.inputs[0]); t.l(g.outputs[0],mx.inputs[1]); t.l(p.outputs[0],mx.inputs[2]); lp=t.n('ShaderNodeLightPath'); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*[.55+.45*c for c in tint],1); m2=t.n('ShaderNodeMixShader'); t.l(lp.outputs['Is Shadow Ray'],m2.inputs[0]); t.l(mx.outputs[0],m2.inputs[1]); t.l(tr.outputs[0],m2.inputs[2]); t.l(m2.outputs[0],t.out.inputs[0]); return m
class Ice:
    """YOU: one big clear crystal with a few smaller ones grown onto it. put() for keyframes, melt(u) turns it into a drop"""
    SIDE=[(1,(.34,.10,-.62),(.9,.5,.2),.62),(2,(-.36,-.12,-.55),(-.75,.9,.5),.52),(3,(.05,-.40,-.75),(1.15,-.35,.0),.44),(5,(-.08,.38,-.70),(-1.1,-.2,.9),.40)]
    def __init__(s,name='you',light_=5.,sub=6,mat=None,glowc=(.35,.80,1.)):
        s.m=mat or mat_ice(name+'m'); s.me=ico(name,s.m,sub); s.V=nrm(np.array([v.co for v in s.me.vertices])); s.f=rad_fn(shard_planes(11)); s.o=inst(s.me,name); s.o.rotation_mode='QUATERNION'; s.k=[]; s.n=.022*fbm(s.V*2.4,3)[:,None]
        for sd,lo,eu,sc in s.SIDE:
            me=ico(f'{name}s{sd}',s.m,5); V=nrm(np.array([v.co for v in me.vertices])); P=V*rad_fn(shard_planes(sd,1.15,.42))(V)[:,None]; me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update(); o=inst(me,f'{name}s{sd}',s.o); o.location=lo; o.rotation_euler=eu; o.scale=(sc,)*3; s.k.append((o,sc))
        r=np.random.default_rng(6); bp=points(name+'bub',r.normal(0,.20,(70,3))*[1,1,2.2],np.exp(r.normal(-3.9,.45,70)).clip(.008,.045),emit(name+'bm',(.80,.97,1.),1.5)); bp.parent=s.o; s.b=bp
        s.L=glow('POINT',(0,0,0),light_,glowc,.3) if light_ else None; s.melt(0.)
    def put(s,f,loc,scale,eul=None,quat=None,cam=None):
        q=quat if quat is not None else __import__('mathutils').Euler(eul or (0,0,0)).to_quaternion(); key(s.o,f,loc,scale=scale,quat=q)
        if s.L is not None and cam is not None: loc=np.asarray(loc,float); d=np.asarray(cam)-loc; key(s.L,f,loc+d/np.linalg.norm(d)*scale*2.2+np.array([0,0,scale*1.2]))
    def melt(s,u,t=0.,sag=0.):
        """u 0 = sharp crystal, 1 = round drop"""
        p=46*(1-u)**2.5+2.2; r=s.f(s.V,p); r=r*(1-u)+u*(.86+.05*np.sin(s.V[:,2]*5-t*17)*np.sin(s.V[:,0]*4+t*9)); P=s.V*(r[:,None]+s.n*(1-u)); P[:,2]-=sag*np.clip(-P[:,2],0,2)**1.5; s.me.vertices.foreach_set('co',P.astype(np.float32).ravel()); s.me.update()
        for o,sc in s.k: k=max(.001,sc*(1-u*1.6)); o.scale=(k,)*3
class Slush:
    """thousands of small wet ice grains as one mesh. P positions, S sizes; set() moves them"""
    def __init__(s,n,mat,name='slush',seed=1,sub=1,kinds=5):
        import bmesh
        r=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub+1,radius=1); V=np.array([v.co for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); V=nrm(V); s.K=[]
        for k in range(kinds): pl=[(r.normal(0,1,3),r.uniform(.62,1.)) for _ in range(9)]; pl+=[(-np.array(a),r.uniform(.62,1.)) for a,_ in pl[:6]]; s.K.append(V*rad_fn(pl,30.)(V)[:,None]*np.array([1,r.uniform(.75,1.05),r.uniform(.7,1.1)]))
        s.K=np.array(s.K); s.n=n; s.m=len(V); s.k=r.integers(0,kinds,n); a=r.normal(0,1,(n,4)); s.q=a/np.linalg.norm(a,axis=1,keepdims=True); s.ax=nrm(r.normal(0,1,(n,3))); s.F=(F[None]+s.m*np.arange(n)[:,None,None]).reshape(-1,3); s.me=D.meshes.new(name); s.me.materials.append(mat); s.o=link(D.objects.new(name,s.me)); s.rot0=s.R(s.q); s.first=True
    @staticmethod
    def R(q): w,x,y,z=q.T; return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(-1,3,3)
    def set(s,P,S,spin=None,vel=None):
        M=s.rot0
        if spin is not None: h=np.asarray(spin)/2; q=np.c_[np.cos(h),s.ax*np.sin(h)[:,None]]; M=s.R(q)@M
        V=np.einsum('nij,nmj->nmi',M,s.K[s.k])*np.asarray(S)[:,None,None]+np.asarray(P)[:,None]
        if s.first: fast_mesh(s.me,V.reshape(-1,3),s.F); s.me.polygons.foreach_set('use_smooth',np.zeros(len(s.F),bool)); s.first=False
        else: s.me.vertices.foreach_set('co',V.astype(np.float32).ravel())
        if vel is not None: velocity(s.me,np.repeat(np.asarray(vel),s.m,0))
        s.me.update()
def mat_slush(name='slm',c=(.015,.26,1.),tint=(.30,.68,1.),body=.36,es=.16,rough=.05):
    m=D.materials.new(name); t=NT(m); g=t.n('ShaderNodeBsdfGlass',_Roughness=rough,_IOR=1.28); g.inputs[0].default_value=(*tint,1); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=2.6,_Detail=4.); t.l(tc.outputs['Object'],nz.inputs['Vector']); cr=t.ramp(nz.outputs[0],[(.30,(c[0]*.6,c[1]*.45,c[2]*.75)),(.50,c),(.62,(c[0]+.16,min(1,c[1]*2.0),1.)),(.74,(c[0]+.50,min(1,c[1]*3.0),1.))]).outputs[0]; t.l(cr,I['Base Color']); I['Roughness'].default_value=.12; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03; t.l(cr,I['Emission Color']); I['Emission Strength'].default_value=es
    mx=t.n('ShaderNodeMixShader'); mx.inputs[0].default_value=body; t.l(g.outputs[0],mx.inputs[1]); t.l(p.outputs[0],mx.inputs[2]); lp=t.n('ShaderNodeLightPath'); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*[.45+.5*q for q in tint],1); m2=t.n('ShaderNodeMixShader'); t.l(lp.outputs['Is Shadow Ray'],m2.inputs[0]); t.l(mx.outputs[0],m2.inputs[1]); t.l(tr.outputs[0],m2.inputs[2]); t.l(m2.outputs[0],t.out.inputs[0]); return m
def mat_syrup(name='syr',c=(.0,.10,.75),es=.10):
    m=princ(name,c,.05,coat=1,emis=(.0,.22,1.),es=es,bump=.25,bscale=6.); return m
def mat_straw_out(name='strw',turns=1.,red=(.90,.012,.03),white=(.95,.93,.90),axis='Z',k=1.6,trans=.0,es=.0):
    """glossy straw with candy stripes that wind around it. Object coordinates, straw along local z"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'],sx.inputs[0]); an=t.math('ARCTAN2',sx.outputs[1],sx.outputs[0]); u=t.math('FRACT',t.math('ADD',t.math('MULTIPLY',an,turns*3/(2*math.pi)),t.math('MULTIPLY',sx.outputs[2],k))); st=t.ramp(u,[(0,(1,)*3),(.015,(0,)*3),(.485,(0,)*3),(.515,(1,)*3)]).outputs[0]
    mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(st,mx.inputs[0]); mx.inputs[6].default_value=(*red,1); mx.inputs[7].default_value=(*white,1); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.18; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.04; I['Subsurface Weight'].default_value=.25; I['Subsurface Radius'].default_value=(1,.5,.4); I['Subsurface Scale'].default_value=.1; t.l(mx.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=es; t.l(p.outputs[0],t.out.inputs[0]); return m
def tube(name,mat,r=.62,wall=.07,L=14.,nz=90,na=96,cut=0.):
    """hollow straw along +z, its open mouth at z=0 (cut = slanted end)"""
    z=np.linspace(0,1,nz)**1.0*L; th=np.linspace(0,2*np.pi,na,endpoint=False); prof=[(r,q) for q in z]; prof=[(r-wall,q) for q in z[::-1]]+[(r-wall*.9,.0),(r-wall*.5,-wall*.35),(r-wall*.1,.0)]+prof; R=np.array([a for a,_ in prof]); Z=np.array([b for _,b in prof]); V=np.stack([R[:,None]*np.cos(th),R[:,None]*np.sin(th),Z[:,None]+cut*(np.cos(th)*R[:,None])*np.clip(1-Z[:,None]/2.,0,1)],-1).reshape(-1,3); m=len(R); i=np.arange(m*na).reshape(m,na); a,b=i[:-1],i[1:]; F=np.stack([a,b,np.roll(b,-1,1),np.roll(a,-1,1)],-1).reshape(-1,4); me=D.meshes.new(name); fast_mesh(me,V,np.concatenate([F[:,[0,2,1]],F[:,[0,3,2]]])); me.materials.append(mat); return link(D.objects.new(name,me))
def cherry(name='cher'):
    """glossy cherry with a stem, radius about 1, stem up"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=2.2,_Detail=5.); t.l(tc.outputs['Object'],nz.inputs['Vector']); t.l(t.ramp(nz.outputs[0],[(.32,(.32,.002,.006)),(.60,(.72,.006,.012)),(.78,(.95,.05,.02))]).outputs[0],I['Base Color']); I['Roughness'].default_value=.10; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.015; I['Subsurface Weight'].default_value=.35; I['Subsurface Radius'].default_value=(1,.10,.05); I['Subsurface Scale'].default_value=.3; I['Emission Color'].default_value=(1,.02,.02,1); I['Emission Strength'].default_value=.05; t.l(p.outputs[0],t.out.inputs[0])
    me=ico(name,m,6); V=nrm(np.array([v.co for v in me.vertices])); rr=np.hypot(V[:,0],V[:,1]); P=V*np.array([1.04,.98,.95]); P[:,2]-=np.where(V[:,2]>0,.34*np.exp(-(rr/.26)**2),0); P[:,2]+=.03*np.where(V[:,2]<0,np.exp(-(rr/.2)**2),0); P*=(1-.02*np.exp(-(V[:,0]/.08)**2)*(V[:,1]<0))[:,None]; me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update(); o=inst(me,name); u=np.linspace(0,1,24); C=np.stack([.55*u**2.2,.18*u**2,.60+1.75*u],1); st=strands(name+'st',C[None],(.055+.055*np.exp(-u*9)+.05*np.exp(-((1-u)/.05)**2))[None],princ(name+'sm',(.10,.20,.02),.35,coat=.4,col2=(.30,.16,.04)),nseg=12); st.parent=o; return o
