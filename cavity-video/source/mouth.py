"""The inside of a mouth: ridged roof (palate), teeth, tongue, cheeks, lips. x sideways, +y to the lips, z up. 1 unit is about 7 mm."""
from ice import *
PK=np.array([.86,.30,.29])
def arch(a):
    """dental arch: a from -1 to 1, 0 = front middle. returns x,y and outward normal angle"""
    a=np.asarray(a,float); th=a*math.pi*.5*1.05; x=3.05*np.sin(th)*(1+.10*np.abs(a)); y=4.15*np.cos(th)-.2-3.3*np.clip(np.abs(a)-.62,0,1)**1.35*3.0; return x,y
_A=np.linspace(-1.25,1.25,240); _AX,_AY=arch(_A); _T=cKDTree(np.c_[_AX,_AY])
def adist(X,Y):
    d,i=_T.query(np.c_[np.ravel(X),np.ravel(Y)]); d=d.reshape(np.shape(X)); inside=(np.abs(X)<np.interp(Y,_AY[:121],-_AX[:121]))&(Y<4.0); return np.where(inside,d,-d)
def ptwist(X,Y): return .14*noise(np.stack([X*.8,Y*.8,X*0],-1),7)
def pz(X,Y,ridge=1.):
    """height of the roof of the mouth"""
    d=adist(X,Y); v=2.75*(1-np.exp(-np.clip(d,0,9)/.95))+.35*np.minimum(d,0); soft=np.clip(-3.2-Y,0,9); v=v-.10*soft**1.7
    q=Y+.24*np.abs(X)**1.35*np.where(X>0,1.05,.9)+ptwist(X,Y)*1.9; w=ss(.35,1.,d)*ss(-1.1,.3,Y)*ridge; rg=np.abs(np.sin(q*math.pi/.92))**.7; v=v-.36*w*rg*(.72+.28*np.cos(X*1.7+Y*2))*np.clip(np.abs(X)/.28,0,1)**.5
    v=v-.09*np.exp(-(X/.10)**2)*ss(.4,1.,d)*ss(-3.5,-2.,Y)-.16*np.exp(-(X/.24)**2-((Y-3.0)/.38)**2); return v-.05*fbm(np.stack([X,Y,0*X],-1)*1.3,3)-.012*noise(np.stack([X,Y,0*X],-1)*9)
def mat_wet(name='wet',sss=.30,coat=1.,rough=.33,bs=16.,bst=.5,es=0.,cr=.06,vl=.42,spk=((.72,.52,.55),(1,.95,.94))):
    """wet pink lining: colour from the vertices"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; a=t.n('ShaderNodeAttribute',attribute_name='Col'); tc=t.n('ShaderNodeTexCoord'); n0=t.n('ShaderNodeTexNoise',_Scale=2.3,_Detail=6.,_Distortion=.8); t.l(tc.outputs['Object'],n0.inputs['Vector']); mu=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=1; t.l(a.outputs['Color'],mu.inputs[6]); t.l(t.ramp(n0.outputs[0],[(.32,spk[0]),(.52,spk[1]),(.70,(1.,1.,1.))]).outputs[0],mu.inputs[7]); col=mu.outputs[2]
    n1=t.n('ShaderNodeTexNoise',_Scale=1.1,_Detail=1.,_Distortion=.7); t.l(tc.outputs['Object'],n1.inputs['Vector']); v=t.math('ABSOLUTE',t.math('SUBTRACT',n1.outputs[0],.5)); v=t.ramp(v,[(0,(.7,)*3),(.012,(.35,)*3),(.034,(0,)*3)]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(t.math('MULTIPLY',v,vl),mx.inputs[0]); t.l(col,mx.inputs[6]); mx.inputs[7].default_value=(.50,.015,.05,1); t.l(mx.outputs[2],I['Base Color'])
    I['Roughness'].default_value=rough; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=cr; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.28,.20); I['Subsurface Scale'].default_value=.18; n2=t.n('ShaderNodeTexNoise',_Scale=bs,_Detail=5.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=bst,_Distance=.05); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); b2=t.n('ShaderNodeBump',_Strength=bst*.6,_Distance=.05); t.l(n2.outputs[0],b2.inputs['Height']); t.l(b2.outputs[0],I['Coat Normal'])
    if es: t.l(mx.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=es
    t.l(p.outputs[0],t.out.inputs[0]); return m
def grid(nx,ny,x0,x1,y0,y1,flip=False):
    u=np.linspace(x0,x1,nx); v=np.linspace(y0,y1,ny); X,Y=np.meshgrid(u,v,indexing='ij'); i=np.arange(nx-1)[:,None]; j=np.arange(ny-1)[None]; a=i*ny+j; F=np.stack([a,a+ny,a+ny+1,a+1],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); return X,Y,(F[:,::-1] if flip else F)
class Palate:
    def __init__(s,n=460,x=3.9,y=(-6.4,4.9),mat=None):
        s.X,s.Y,F=grid(n,int(n*1.3),-x,x,*y,flip=True); s.Z=pz(s.X,s.Y); s.me=D.meshes.new('palate'); fast_mesh(s.me,np.stack([s.X,s.Y,s.Z],-1).reshape(-1,3),F); s.me.materials.append(mat or mat_wet('palm')); s.o=link(D.objects.new('palate',s.me)); s.d=adist(s.X,s.Y); s.n1=fbm(np.stack([s.X,s.Y,0*s.X],-1)*1.6,4); s.col()
    def col(s,mix=None,to=(.45,.75,1.)):
        gum=ss(.75,.1,s.d); C=PK*(1+.14*s.n1)[...,None]; C=C*(1-gum[...,None]*np.array([.06,.22,.12])); C=C*(1-.18*np.exp(-(s.X/.10)**2)[...,None]*np.array([-.3,.3,.3]))
        if mix is not None: C=C*(1-mix[...,None])+np.array(to)*mix[...,None]
        colattr(s.me,C.reshape(-1,3))
    def set(s,dz=0.): s.me.vertices.foreach_set('co',np.stack([s.X,s.Y,s.Z+dz],-1).astype(np.float32).ravel()); s.me.update()
def mat_tooth():
    m=D.materials.new('toothm'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'],sx.inputs[0]); t.l(t.ramp(t.math('ADD',.5,t.math('MULTIPLY',sx.outputs[2],.45)),[(0,(.93,.92,.90)),(.45,(.93,.89,.80)),(1,(.86,.74,.56))]).outputs[0],I['Base Color']); I['Roughness'].default_value=.16; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03; I['Subsurface Weight'].default_value=.45; I['Subsurface Radius'].default_value=(1,.8,.55); I['Subsurface Scale'].default_value=.22; n=t.n('ShaderNodeTexNoise',_Scale=3.,_Detail=4.); t.l(tc.outputs['Object'],n.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.18,_Distance=.05); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def teeth(z=-.35,sg=1,m=None,n=7,name='tt',h=1.):
    """a row of teeth along the arch; sg=1 upper (points down), -1 lower"""
    m=m or mat_tooth(); W=[.60,.48,.52,.52,.52,.72,.70]; A=[]; a=0.; O=[]; s=0
    L=np.r_[0,np.cumsum(np.hypot(np.diff(_AX[120:]),np.diff(_AY[120:])))]
    for k in range(n):
        w=W[k]; c=s+w*.5; s+=w*1.02; x,y=np.interp(c,L,_AX[120:]),np.interp(c,L,_AY[120:]); x2,y2=np.interp(c+.05,L,_AX[120:]),np.interp(c+.05,L,_AY[120:]); an=math.atan2(y2-y,x2-x)
        for sd in (1,-1):
            me=ico(f'{name}{k}{sd}',m,5); V=nrm(np.array([v.co for v in me.vertices])); e=.52; P=np.sign(V)*np.abs(V)**e; P=P/np.maximum(1,np.abs(P).max(1,keepdims=True)); H=(.78,.70,.86,.66,.64,.58,.55)[k]*h; T=(.26,.24,.32,.40,.42,.52,.52)[k]; zz=P[:,2]; tip=np.clip(-zz,0,1)
            if k<3: P[:,1]*=1-.62*tip**1.2; P[:,0]*=(1-.10*np.clip(zz,0,1))*(1-(.55 if k==2 else .05)*tip**2)
            else: P[:,2]+=.20*np.where(zz<0,(np.cos(V[:,0]*5.2)*np.cos(V[:,1]*4.6)*-.5),0)
            P=P*np.array([w*.52,T,H]); P[:,1]+=-.10*np.clip(zz,-1,0)**2*(k<3); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update(); o=inst(me,name); o.location=(sd*x,y,z); o.rotation_euler=(0 if sg>0 else math.pi,0,(an if sd>0 else -an)); O.append(o)
    return O
class Tongue:
    """wet tongue with a groove and thousands of little bumps"""
    def __init__(s,nx=300,ny=420,mat=None,w=2.75,L=(-6.5,3.2),pap=1.,dens=.105,seed=2):
        s.X,s.Y,F=grid(nx,ny,-1,1,0,1); s.w=w; s.L=L; r=np.random.default_rng(seed); s.me=D.meshes.new('tongue'); s.m=mat or mat_wet('tonm',sss=.35,bs=26.,bst=.35,rough=.36,cr=.09); y=L[0]+(L[1]-L[0])*s.Y; wd=w*np.sqrt(np.clip(1-np.clip((s.Y-.62)/.38,0,1)**2.6,0,1))*(.92+.08*np.cos(s.Y*3)); s.wd=wd; x=s.X*wd; s.x,s.y=x,y; g=np.arange(-w-.2,w+.2,dens); G=np.stack(np.meshgrid(g,np.arange(L[0]-.2,L[1]+.2,dens*.95)),-1).reshape(-1,2); G=G+r.normal(0,dens*.22,G.shape); d,ix=cKDTree(G).query(np.stack([x,y],-1).reshape(-1,2)); hh=r.uniform(.5,1.,len(G)); big=r.random(len(G))<.035; hh[big]*=1.9; s.pp=(hh[ix]*np.exp(-(d/(dens*.42))**2.0)).reshape(x.shape)*pap*.030; s.bg=big[ix].reshape(x.shape)*np.exp(-(d.reshape(x.shape)/(dens*.5))**2)
        dome=.95*(1-np.abs(s.X)**2.6)*np.clip(1-((s.Y-.62)/.40).clip(0)**2.4,0,1)-.20*np.exp(-(x/.20)**2)*ss(1.,.82,s.Y)+.22*np.clip(1-s.Y,0,1); s.z0=dome+.07*fbm(np.stack([x,y,0*x],-1)*.9,3); fast_mesh(s.me,s.pos(),F); s.me.materials.append(s.m); s.o=link(D.objects.new('tongue',s.me)); s.col()
    def pos(s,lift=0.): return np.stack([s.x,s.y,s.z0+s.pp+lift],-1).reshape(-1,3)
    def set(s,f=None):
        z=s.z0+s.pp; z=z if f is None else f(s.x,s.y,z); s.me.vertices.foreach_set('co',np.stack([s.x,s.y,z],-1).astype(np.float32).ravel()); s.me.update()
    def col(s,mix=None,to=(.02,.25,.9)):
        n=fbm(np.stack([s.x,s.y,0*s.x],-1)*1.4,4); C=np.array([.88,.27,.28])*(1+.15*n)[...,None]; C=C*(1-.30*np.exp(-(s.x/.16)**2)[...,None]*np.array([.2,1,1])); k=np.clip(s.pp/.028,0,1)[...,None]; C=C*(1-.0*k)+k*np.array([.06,.10,.10])*.9; C=C*(1-s.bg[...,None]*np.array([-.05,.55,.5]))
        if mix is not None: C=C*(1-mix[...,None])+np.array(to)*mix[...,None]
        colattr(s.me,C.reshape(-1,3))
def cavity(open_=1.,col=(.52,.05,.07)):
    """cheeks, throat and lips: a closed bag with a hole at the front"""
    me=ico('cav',mat_wet('cavm',bs=7.,bst=.8),6); V=nrm(np.array([v.co for v in me.vertices])); P=V*np.array([4.5,7.2,4.0]); P=P+V*(.30*fbm(V*2.2,3))[:,None]; P[:,1]-=2.0; hole=(np.abs(P[:,0]/2.65)**2.6+np.abs((P[:,2]+.45)/(1.55*open_))**2.2)<1; hole&=P[:,1]>1.; import bmesh; me.vertices.foreach_set('co',P.astype(np.float32).ravel()); bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(hole)[0]],context='VERTS'); bm.to_mesh(me); bm.free(); n=len(me.vertices); P=np.array([v.co for v in me.vertices]); colattr(me,np.array(col)*(1+.25*fbm(P*.8,3))[:,None]); return inst(me,'cav')
def lips(open_=1.,y=5.25,z=-.45):
    """soft ring around the opening"""
    a=np.linspace(0,2*np.pi,160); e=.80; c,s_=np.cos(a),np.sin(a); x=2.78*np.sign(c)*np.abs(c)**e; zz=z+1.68*open_*np.sign(s_)*np.abs(s_)**1.05; C=np.stack([x,y-.09*x**2,zz],1); R=.40+.22*np.abs(s_)**2; o=strands('lips',C[None],R[None],mat_wet('lipm',bs=9.,bst=.5),nseg=40); me=D.meshes['lips']; colattr(me,np.tile([.82,.24,.22],(len(me.vertices),1))); return o
def lamp(k=1.,fill=1.):
    """sun pouring in through the open mouth, grazing the ridges, plus soft pink-white fill from the tongue"""
    light('AREA',(0,7.2,-1.0),1500*k,(1,.88,.74),2.0,look=(0,-1.5,2.4)); light('AREA',(-2.0,-3.6,-1.2),150*fill,(1,.62,.58),1.6,look=(.4,1.8,1.6)); light('AREA',(2.2,-2.4,-1.4),110*fill,(.85,.80,1),1.4,look=(-.3,3,1.0)); light('POINT',(0,2.2,-1.5),30*fill,(1,.85,.78),.5)
