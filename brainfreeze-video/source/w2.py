"""Extra 3D tools for "Inside a pimple": the golden oil drop, a living skin surface, fingertips, goo."""
from w import *
import nose
from nose import smax,ell
from scipy.spatial import cKDTree

def glow(*a,**k):
    """light that never shows up as a white disc in the reflections of the drop"""
    o=light(*a,**k); o.visible_glossy=False; o.visible_transmission=False; return o


def hue(m,h):
    for n in m.node_tree.nodes:
        if n.type=='HUE_SAT': n.inputs['Hue'].default_value=h
    return m


# ------------------------------------------------------------------ hero: a drop of skin oil
def mat_gold(name='gold',es=.34):
    """honey-like oil: deep amber edge, bright caustic crescent, sharp window highlight that follows the camera"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); lw=t.n('ShaderNodeLayerWeight',_Blend=.5); fa=lw.outputs['Facing']
    c=t.ramp(fa,[(0,(1.,.50,.03)),(.50,(1.,.33,.010)),(.80,(.62,.10,.002)),(1,(.30,.03,.0))]).outputs[0]; t.l(c,I['Base Color']); I['Roughness'].default_value=.03; I['Transmission Weight'].default_value=.50; I['IOR'].default_value=1.30; I['Coat Weight'].default_value=1.; I['Coat Roughness'].default_value=.01; I['Coat IOR'].default_value=1.8
    g=t.n('ShaderNodeNewGeometry'); vt=t.n('ShaderNodeVectorTransform',vector_type='NORMAL',convert_from='WORLD',convert_to='CAMERA'); t.l(g.outputs['Normal'],vt.inputs[0]); sx=t.n('ShaderNodeSeparateXYZ'); t.l(vt.outputs[0],sx.inputs[0]); nx,ny=sx.outputs[0],sx.outputs[1]; M=t.math
    along=M('ADD',M('MULTIPLY',nx,.55),M('MULTIPLY',ny,-.83)); rr=M('SQRT',M('ADD',M('MULTIPLY',nx,nx),M('MULTIPLY',ny,ny))); cr=M('MULTIPLY',t.ramp(along,[(.10,(0,0,0)),(.72,(1,1,1))]).outputs[0],t.ramp(rr,[(.35,(0,0,0)),(.70,(1,1,1)),(.86,(.8,.8,.8)),(.99,(0,0,0))]).outputs[0])
    dx,dy=M('DIVIDE',M('ADD',nx,.40),.17),M('DIVIDE',M('ADD',ny,-.50),.12); ds=M('ADD',M('MULTIPLY',dx,dx),M('MULTIPLY',dy,dy)); hi=t.ramp(ds,[(.55,(1,1,1)),(1.,(0,0,0))]).outputs[0]; ex,ey=M('DIVIDE',M('ADD',nx,.63),.055),M('DIVIDE',M('ADD',ny,-.24),.07); h2=t.ramp(M('ADD',M('MULTIPLY',ex,ex),M('MULTIPLY',ey,ey)),[(.5,(.7,.7,.7)),(1.,(0,0,0))]).outputs[0]
    nz=t.n('ShaderNodeTexNoise',_Scale=1.9,_Detail=2.,_Distortion=1.8); t.l(tc.outputs['Object'],nz.inputs['Vector']); sw=t.ramp(nz.outputs[0],[(.38,(.80,.20,.002)),(.62,(1.,.50,.03))]).outputs[0]
    def col(fac,c1,base,amt): mx=t.n('ShaderNodeMix',data_type='RGBA',blend_type='ADD',clamp_result=False); t.l(M('MULTIPLY',fac,amt),mx.inputs[0]); t.l(base,mx.inputs[6]); mx.inputs[7].default_value=(*c1,1); return mx.outputs[2]
    body=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); body.inputs[0].default_value=1; t.l(sw,body.inputs[6]); t.l(t.ramp(fa,[(0,(es*.55,)*3),(.55,(es*.55,)*3),(.9,(es*.10,)*3),(1,(0,0,0))]).outputs[0],body.inputs[7]); e=col(cr,(1.,.62,.10),body.outputs[2],.95); e=col(hi,(1.,.97,.90),e,1.); e=col(h2,(1.,.95,.85),e,1.); t.l(e,I['Emission Color']); I['Emission Strength'].default_value=1.
    lp=t.n('ShaderNodeLightPath'); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(1,.62,.2,1); mx=t.n('ShaderNodeMixShader'); t.l(t.math('MULTIPLY',lp.outputs['Is Shadow Ray'],.55),mx.inputs[0]); t.l(p.outputs[0],mx.inputs[1]); t.l(tr.outputs[0],mx.inputs[2]); t.l(mx.outputs[0],t.out.inputs[0]); return m


class Hero:
    """liquid drop with squash, stretch and wobble. Call put() for every keyframe and shape() before each render."""
    def __init__(s,name='hero',sub=5,mat=None,bub=True):
        s.me=ico(name,mat or mat_gold(name+'_m'),sub); s.V=np.array([v.co for v in s.me.vertices]); s.V/=np.linalg.norm(s.V,axis=1,keepdims=True); s.o=inst(s.me,name); s.o.rotation_mode='QUATERNION'
        if bub:      # tiny air bubbles that hug the front, they sell the scale
            r=np.random.default_rng(3); B=ico(name+'b',glassy(name+'bub',(1,.9,.6),ior=1.05,body=.35,mixc=(1,.86,.45)),2)
            for i in range(9): d=r.normal(0,1,3); d/=np.linalg.norm(d); o=inst(B,'b',s.o); o.location=d*r.uniform(.55,.93); o.scale=(r.uniform(.03,.09),)*3
    def put(s,f,loc,scale): key(s.o,f,loc,scale=scale)
    def shape(s,t,wob=.07,axis=(0,0,1),st=1.,tail=0.,sq=0.,f=5.2):
        """st: length along axis, tail: teardrop pulled out behind, sq: flattened against a wall on the +axis side"""
        V=s.V; a=np.asarray(axis,float); a=a/np.linalg.norm(a); u=V@a; w=2*np.pi*f*t; r=1+wob*(np.sin(w)*(1.5*u*u-.5)+.6*np.sin(w*1.37+1)*V[:,0]*V[:,1]*2+.45*np.sin(w*1.9+2)*(2.5*u**3-1.5*u)+.35*np.sin(w*.8)*V[:,2]*V[:,0]*2)
        P=V*r[:,None]; al=P@a; pe=P-al[:,None]*a; k=1/math.sqrt(max(st,.05)); al=al*st; b=np.clip(-u,0,1)
        if tail: al=al-tail*b**2.2; pe=pe*(1-.62*min(tail,1.3)/1.3*b**1.3)[:,None]
        if sq: lim=1-.75*sq; ex=np.maximum(al-lim,0); al=al-ex*.93; pe=pe*(1+.55*sq*np.exp(-((al-lim)/.5)**2))[:,None]
        s.me.vertices.foreach_set('co',(pe*k+al[:,None]*a).astype(np.float32).ravel()); s.me.update()


def minis(name,mat,n,seed=1): return None


# ------------------------------------------------------------------ skin surface with a pimple on it
class Skin:
    """height field with real skin relief (polygon creases, pores). Parameters of set(): see below"""
    def __init__(s,n=620,ext=7.5,pw=1.75,seed=4,tone=(.74,.37,.235),mat=None,cell=.21,relief=1.,coat=.75):
        u=np.linspace(-1,1,n); u=np.sign(u)*(np.abs(u)**pw)*ext; s.n=n; s.X,s.Y=np.meshgrid(u,u,indexing='ij'); s.R=np.hypot(s.X,s.Y*1.04); s.P=np.stack([s.X,s.Y,0*s.X],-1); r=np.random.default_rng(seed)
        q=s.P[...,:2]+.06*np.stack([noise(s.P*2.2,3),noise(s.P*2.2,5)],-1); g=np.arange(-ext-.5,ext+.5,cell); G=np.stack(np.meshgrid(g,g*.86),-1).reshape(-1,2)+r.normal(0,cell*.26,(len(g)**2,2)); d,ix=cKDTree(G).query(q.reshape(-1,2),k=2); s.edge=(d[:,1]-d[:,0]).reshape(n,n)
        big=np.abs(noise(s.P*np.array([1.1,2.0,1]),4)); s.cre=.022*np.exp(-(s.edge/.035)**2)+.028*np.exp(-(big/.035)**2); s.po=np.zeros((n,n)); pid=r.random(len(G))<.10; pd=np.where(pid[ix[:,0]],d[:,0],9).reshape(n,n); s.po=np.exp(-(pd/.045)**2); s.base=.16*fbm(s.P*.35,3)*np.clip(s.R/2.,0,1)+.010*fbm(s.P*7,2); s.relief=relief; s.big=big
        i=np.arange(n-1)[:,None]; j=np.arange(n-1)[None]; a=i*n+j; F=np.stack([a,a+n,a+n+1,a+1],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); s.me=D.meshes.new('sk'); s.tone=np.array(tone); fast_mesh(s.me,s.pos(),F); s.me.attributes.new('Col','FLOAT_COLOR','POINT'); s.nb=fbm(s.P*1.3,4); s.nc=noise(s.P*4); s.vn=np.abs(fbm(s.P*1.25,3,seed=9)); s.nd=fbm(s.P*9,3,seed=2)
        if mat is None:
            mat=nose.skin('psk',.42); p=[q_ for q_ in mat.node_tree.nodes if q_.type=='BSDF_PRINCIPLED'][0]; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.14
            for q_ in mat.node_tree.nodes:
                if q_.type=='TEX_VORONOI': q_.inputs['Scale'].default_value=11.
                if q_.type=='TEX_NOISE': q_.inputs['Scale'].default_value=22.
        s.mat=mat; s.me.materials.append(mat); s.o=link(D.objects.new('sk',s.me)); s.colour()
    def pos(s,g=.7,head=1.,hr=.62,hh=.36,sq=0.,pit=0.,pr=.35,ripple=0.,rt=0.,dent=0.,wide=1.16,flat=0.):
        """g: size of the red dome, head/hr/hh: the white head, sq: squeezed from both sides (x), pit: crater depth, dent: pressed flat from above"""
        R=s.R; X=s.X; Y=s.Y; dome=.86*g*np.exp(-(R/(wide+.14*g))**3.4)+.22*g*np.exp(-(R/1.9)**2); hd=hh*head*g*np.sqrt(np.clip(1-(R/hr)**2,0,1))**1.3; ten=np.exp(-(R/1.0)**4)*min(1,g*1.3); z=s.base+s.po*-.05*(1-ten)-s.cre*s.relief*(1-.85*ten)+dome+hd-.05*min(g,1.)*np.exp(-((R-1.55)/.30)**2)
        if sq: c=np.exp(-(R/2.6)**2); X=X*(1-.55*sq*c); z=z+sq*(.55*np.exp(-(s.X/.95)**2-(Y/1.25)**2)+.035*np.sin(Y*16+3*s.nc_())*np.exp(-((np.abs(s.X)-1.3)/.5)**2)*np.exp(-(Y/1.4)**2))
        if ripple: z=z+ripple*.10*np.sin(R*7-rt*30)*np.exp(-R*.55)
        if pit: z=z-pit*np.exp(-(R/pr)**4)+.10*pit*np.exp(-((R-pr*1.35)/(.35*pr))**2)
        if dent: z=np.minimum(z,(1-dent)*3+dent*.62+0*z) if dent else z
        return np.stack([X,Y,z],-1).reshape(-1,3)
    def nc_(s): return getattr(s,'nc',0)
    def set(s,**k): s.me.vertices.foreach_set('co',s.pos(**k).astype(np.float32).ravel()); s.me.update()
    def z(s,x,y,**k): # height at a point (coarse)
        P=s.pos(**k); i=np.argmin((s.X.ravel()-x)**2+(s.Y.ravel()-y)**2); return float(P[i,2])
    def colour(s,red=1.,head=1.,hr=.62,yel=(.98,.86,.42),bruise=0.,pale=0.,scar=0.):
        R=s.R; c=s.tone*(1+.10*s.nb)[...,None]*(1+.10*s.nd)[...,None]; c=c*(1-(s.cre/.05*.18+s.po*.45)[...,None]*np.array([.6,1,1])); rd=np.clip(red*(.92*np.exp(-(R/1.55)**2.4)+.25*np.exp(-(R/3.)**2)),0,1.2); c=c*(1-rd[...,None]*np.array([.06,.74,.70])); c*=1-red*(ss(.03,0,s.vn)*np.exp(-((R-1.6)/.9)**2)*.55)[...,None]*np.array([.2,.9,.8])
        if head: yl=head*ss(hr+.09,hr-.12,R+.05*s.nc); c=c*(1-yl[...,None])+np.array(yel)*(1+.10*s.nb)[...,None]*yl[...,None]
        if pale: k=pale*np.exp(-((np.abs(s.X)-1.35)/.55)**2)*np.exp(-(s.Y/1.3)**2); c=c*(1-k[...,None])+np.array([.95,.72,.58])*k[...,None]
        if scar: k=scar*np.exp(-(R/.62)**4); c=c*(1-k[...,None])+np.array([.62,.20,.22])*(1+.2*s.nb)[...,None]*k[...,None]
        s.me.attributes['Col'].data.foreach_set('color',np.c_[np.clip(c,0,1).reshape(-1,3),np.ones(s.n**2)].astype(np.float32).ravel()); s.me.update()
    def fuzz(s,k=300,seed=3,free=1.3,g=.7):
        r=np.random.default_rng(seed); C=[];Q=[]; v=np.linspace(0,1,9); Z=s.pos(g=g)[:,2].reshape(s.n,s.n); ax=s.X[:,0]
        while len(C)<k:
            x,y=r.uniform(-6.5,6.5,2)
            if math.hypot(x,y)<free: continue
            i,j=np.searchsorted(ax,x),np.searchsorted(ax,y); L=r.uniform(.35,1.05); an=r.normal(.6,.35); C.append(np.stack([x+math.cos(an)*L*v**1.3,y+math.sin(an)*L*v**1.3,Z[i,j]-.05+L*.55*np.sin(v*1.9)],1)); Q.append(.012*(1-.9*v))
        return strands('vel',np.array(C),np.array(Q),princ('vel',(.42,.20,.08),.35,coat=.3),nseg=5)


def outside(rot=.35,w=.62,ex=.03,warm=1.,cool=1.,img='garden2.hdr',c1=(1,.78,.52),c2=(1,.50,.36),c3=(.35,.65,1)):
    s=bpy.context.scene; world((1,1,1),w,f'{HERE}/tex/{img}',rot=rot); s.view_settings.exposure=ex; light('AREA',(-5,-4,5),560*warm,c1,1.8,look=(0,0,.5)); light('AREA',(5,3,3.5),600*warm,c2,2.,look=(0,0,.5)); light('AREA',(4,-6,2.5),260*cool,c3,2.,look=(0,0,.5))


# ------------------------------------------------------------------ goo
def mat_pus(name='pus',a=(.95,.80,.34),b=(1.,.93,.62),sss=.45,es=.06):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=1.6,_Detail=3.,_Distortion=1.2); t.l(tc.outputs['Object'],nz.inputs['Vector']); t.l(t.ramp(nz.outputs[0],[(.30,(.86,.56,.10)),(.50,a),(.72,b)]).outputs[0],I['Base Color']); I['Roughness'].default_value=.13; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1.,.75,.25); I['Subsurface Scale'].default_value=.25; I['Emission Color'].default_value=(1,.62,.12,1); I['Emission Strength'].default_value=es
    n2=t.n('ShaderNodeTexNoise',_Scale=6.,_Detail=2.5); t.l(tc.outputs['Object'],n2.inputs['Vector']); b_=t.n('ShaderNodeBump',_Strength=.30,_Distance=.06); t.l(n2.outputs[0],b_.inputs['Height']); t.l(b_.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m


def balls(P,C,R,k,d0=None,cut=2.5):
    """smooth union of many spheres on a grid, only touching nearby cells"""
    d=np.full(P.shape[:-1],9.) if d0 is None else d0; lo=P[0,0,0]; h=P[1,0,0,0]-P[0,0,0,0]; N=np.array(P.shape[:3])
    for c,r in zip(C,R):
        a=np.maximum(((c-r-cut*k-lo)/h).astype(int),0); b=np.minimum(((c+r+cut*k-lo)/h).astype(int)+2,N)
        if (b<=a).any(): continue
        s=tuple(slice(x,y) for x,y in zip(a,b)); q=np.linalg.norm(P[s]-c,axis=-1)-r; d[s]=smin(d[s],q,k)
    return d


# ------------------------------------------------------------------ fingertip (looks along +x towards the pimple; mirrored with sd)
def finger_sdf(P,sd=1,jit=0.,press=0.):
    """tip pad centre near the origin, finger runs away along +x and up"""
    X=P.copy(); X[...,0]*=sd; X=X-np.array([0,0,0]); a=np.array([.95,0,.35]); b=np.array([3.1,0,1.75]); c=np.array([6.4,0,3.3]); X[...,1]=X[...,1]*.93; f=smin(sdf_capsule(X,a,b,.95,1.08),sdf_capsule(X,b,c,1.04,1.22),.3); pad=ell(X,(.62-.05*press,0,.06),(.66,.86+.10*press,.74)); f=smin(f,pad,.30)
    ax=(b-a)/np.linalg.norm(b-a); s=(X-a)@ax; f=f+.05*np.exp(-((s-2.0)/.09)**2)+.035*np.exp(-((s-2.3)/.08)**2)+.03*np.exp(-((s-1.75)/.07)**2); return f
def nail_sdf(P,sd=1):
    X=P.copy(); X[...,0]*=sd; d=np.array([2.15,0,1.40]); d/=np.linalg.norm(d); n=np.array([-d[2],0,d[0]]); q=X-(np.array([.95,0,.35])+.42*d+.955*n); u=q@d; w=q@n; v=q[...,1]; w=w+.50*v*v+.10*np.maximum(0,-u)**2*1.6+.05*np.maximum(0,u-.45); fr=np.maximum(np.abs(v)-.60,np.sqrt(np.maximum(np.abs(u+.02)-.42,0)**2+(v*.72)**2)-.46); return smax(fr,np.abs(w)-.045,.05)
def mat_finger(tone=(.80,.42,.27)):
    m=D.materials.new('fing'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; a=t.n('ShaderNodeAttribute',attribute_name='Col'); t.l(a.outputs['Color'],I['Base Color']); I['Roughness'].default_value=.36; I['Subsurface Weight'].default_value=.35; I['Subsurface Radius'].default_value=(1,.32,.16); I['Subsurface Scale'].default_value=.16; I['Coat Weight'].default_value=.45; I['Coat Roughness'].default_value=.2
    u=t.n('ShaderNodeAttribute',attribute_name='rid'); k=t.n('ShaderNodeAttribute',attribute_name='ridk'); w=t.math('MULTIPLY',t.math('ADD',t.math('SINE',t.math('MULTIPLY',u.outputs['Fac'],104.)),1.),k.outputs['Fac']); tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise',_Scale=11.,_Detail=5.); t.l(tc.outputs['Object'],n.inputs['Vector']); h=t.math('ADD',t.math('MULTIPLY',w,.17),t.math('MULTIPLY',n.outputs[0],.60)); b=t.n('ShaderNodeBump',_Strength=.75,_Distance=.045); t.l(h,b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(b.outputs[0],I['Coat Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
class Finger:
    def __init__(s,sd,mat,res=.055,name='fg'):
        V,F=polygonize(lambda P:finger_sdf(P,sd),(-1.6 if sd>0 else -7.4,-1.6,-1.3),(7.4 if sd>0 else 1.6,1.6,4.9),res); V=np.asarray(V); s.me=D.meshes.new(name); fast_mesh(s.me,V,F); s.me.materials.append(mat); s.o=link(D.objects.new(name,s.me)); X=V*np.array([sd,1,1]); n=fbm(V*1.8,3); n2=fbm(V*7,2)
        col=np.array([.82,.43,.28])*(1+.10*n+.06*n2)[:,None]; tip=np.exp(-(np.linalg.norm((X-np.array([.1,0,-.1]))/np.array([.9,1.1,1.1]),axis=1))**2); col=col*(1-tip[:,None]*np.array([-.05,.34,.30]))
        q=X-np.array([.15,.05,-.05]); q=q+.10*np.stack([noise(V*1.1,k) for k in (1,2,3)],1); rid=np.sqrt((q[:,1]*1.15)**2+(q[:,2]*.80)**2+(q[:,0]*.75)**2)+.05*np.arctan2(q[:,2],q[:,1])/np.pi; k=ss(1.5,.9,X[:,0]-.35*X[:,2]+.35)*ss(.95,.45,X[:,2]); col=col*(1-.07*(k*(.5-.5*np.sin(rid*104)))[:,None]*np.array([.5,1,1]))
        for nm,v in (('rid',rid),('ridk',k)): a=s.me.attributes.new(nm,'FLOAT','POINT'); a.data.foreach_set('value',v.astype(np.float32))
        at=s.me.attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.clip(col,0,1),np.ones(len(V))].astype(np.float32).ravel())
        V2,F2=polygonize(lambda P:nail_sdf(P,sd),(-1.6,-1.2,.2),(1.8,1.2,2.2),.035) if sd>0 else polygonize(lambda P:nail_sdf(P,sd),(-1.8,-1.2,.2),(1.6,1.2,2.2),.035); nm=D.meshes.new('nail'); fast_mesh(nm,V2,F2); nm.materials.append(princ('nailm',(.98,.66,.58),.16,coat=1,sss=.4,sss_s=.12)); no=link(D.objects.new('nail',nm)); no.parent=s.o


# ------------------------------------------------------------------ the see-through white head with the drop inside (same in every outside shot)
class Head:
    def __init__(s,pus=None,hero=True):
        s.dm=ico('dome',glassy('memb',(1.,.96,.80),rough=.10,ior=1.18,body=.12,mixc=(1.,.90,.55)),6); s.dome=inst(s.dm); V=np.array([v.co for v in s.dm.vertices]); n=.05*fbm(V*2.2,3); s.dm.vertices.foreach_set('co',(V*(1+n)[:,None]).astype(np.float32).ravel()); s.pus=pus or mat_pus(); s.fill=inst(ico('fill',s.pus,5,disp=lambda p:1+.03*math.sin(p.x*7)*math.cos(p.y*6))); r=np.random.default_rng(5); P=r.normal(0,1,(70,3)); P/=np.linalg.norm(P,axis=1,keepdims=True); P=P*r.uniform(.2,.95,70)[:,None]**.5; P[:,2]=np.abs(P[:,2])*.6; P=P[(np.linalg.norm(P*[1,1,1.5],axis=1)<.84)&((P[:,1]>.0)|(np.abs(P[:,0])>.45))]; s.cl=points('cl',P*.62,r.uniform(.02,.05,len(P)),s.pus); s.he=Hero() if hero else None; s.L=glow('POINT',(0,0,1.6),5,(1,.55,.08),.15)
    def put(s,f,t,zt,g=1.,tr=0.,sx=1.,sy=1.,up=1.,hp=None,hs=.27):
        """zt: height of the red dome top"""
        key(s.dome,f,(tr,0,zt-.27),scale=(.72*sx*(1+tr),.72*sy,.70*g*up)); key(s.fill,f,(tr,0,zt-.48+.12*(up-1)),scale=(.69*sx,.69*sy,.36*up)); key(s.cl,f,(tr,0,zt-.03+.2*(up-1)),scale=(sx*g,sy*g,up*g))
        if s.he: h=np.array([.10*math.sin(t*5.5)*sx+tr*3,-.12+.06*math.cos(t*4.3),zt+.02+.05*math.sin(t*7.5)+.35*(up-1)]) if hp is None else hp; s.he.put(f,h,hs); key(s.L,f,h+[0,-.1,.1])
def ztop(g): return 1.06*g+.30
