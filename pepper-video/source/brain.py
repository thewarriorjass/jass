"""A folded brain (front is -y). fz = frozen, hot = glowing spot"""
from net import *
import gyri
AXB=np.array([1.72,2.15,1.50])
def mat_brain(name='brain',pink=((.20,.006,.030),(.70,.09,.13),(.95,.36,.33)),wet=.05):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; A=lambda q:t.n('ShaderNodeAttribute',attribute_name=q).outputs['Fac']; at,va,ho=A('fz'),A('val'),A('hot'); tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=3.5,_Detail=7.); t.l(tc.outputs['Object'],nz.inputs['Vector']); pk=t.ramp(va,[(0,pink[0]),(.50,pink[1]),(1,pink[2])]).outputs[0]; ic=t.ramp(t.math('ADD',t.math('MULTIPLY',va,.7),t.math('MULTIPLY',nz.outputs[0],.4)),[(.10,(.0,.05,.34)),(.55,(.03,.34,.86)),(1.05,(.50,.90,1.))]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(at,mx.inputs[0]); t.l(pk,mx.inputs[6]); t.l(ic,mx.inputs[7]); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.24; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=wet; I['Subsurface Weight'].default_value=.35; I['Subsurface Radius'].default_value=(1,.5,.5); I['Subsurface Scale'].default_value=.12
    n2=t.n('ShaderNodeTexNoise',_Scale=22.,_Detail=6.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.40,_Distance=.03); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); hc=t.ramp(ho,[(0,(.6,.01,.01)),(.35,(1.,.05,.004)),(.70,(1.,.30,.01)),(1.,(1.,.70,.10))]).outputs[0]; m2=t.n('ShaderNodeMix',data_type='RGBA'); t.l(t.math('MINIMUM',t.math('MULTIPLY',ho,4.),1.),m2.inputs[0]); t.l(mx.outputs[2],m2.inputs[6]); t.l(hc,m2.inputs[7]); t.l(m2.outputs[2],I['Emission Color']); t.l(t.math('ADD',t.math('MULTIPLY',at,.16),t.math('MULTIPLY',ho,.95)),I['Emission Strength']); t.l(p.outputs[0],t.out.inputs[0]); return m
class Brain:
    def __init__(s,sub=8,mat=None,veins=18):
        s.m=mat or mat_brain(); me=s.me=ico('brain',s.m,sub); V=s.V=nrm(np.array([v.co for v in me.vertices])); fold=1-np.exp(-(np.abs(gyri.sample(V+.035*np.stack([noise(V*3.,k) for k in (1,2,3)],-1)))/.42)**1.25); fis=np.exp(-((V[:,0]+.012*noise(V*7.))/.075)**2)*ss(-.35,.1,V[:,2]); fold=fold*(1-fis); s.fold=fold; q=1+.135*(fold-.6)-.22*fis; B=V*AXB*q[:,None]; B[:,2]=np.where(B[:,2]<-.55,-.55+(B[:,2]+.55)*.62,B[:,2]); s.B=B; me.vertices.foreach_set('co',B.astype(np.float32).ravel()); me.update(); fattr(me,np.clip(fold,0,1),'val'); fattr(me,0*fold,'fz'); fattr(me,0*fold,'hot'); s.o=inst(me,'brain'); s.n1=fbm(V*3.,3)
        if veins:
            r=np.random.default_rng(77); C=[]
            for k in range(veins):
                d=nrm(r.normal(0,1,3)+[0,-.6,.5]); g=nrm(r.normal(0,1,3)); pts=[]
                for i in range(34): g=nrm(g+r.normal(0,.35,3)); d=nrm(d+g*.045); pts.append(d*AXB*1.045*(1 if d[2]*1.5>-.55 else .8))
                C.append(pts)
            s.VC=np.array(C); s.VR=(np.linspace(.032,.009,34)*np.clip(np.linspace(0,9,34),.0004,1)**.5*np.clip(np.linspace(7,0,34),.0004,1)**.5)[None]*np.ones((veins,1)); s.ve=strands('bves',s.VC,s.VR,princ('bv',(.62,.01,.03),.2,coat=1),nseg=8); s.ve.parent=s.o
    def spot(s,c,r=.35): return np.exp(-(np.linalg.norm(s.B-np.asarray(c),axis=1)/r)**2)
    def set(s,fz=None,hot=None):
        if fz is not None: fattr(s.me,fz,'fz')
        if hot is not None: fattr(s.me,np.clip(hot,0,1),'hot')
        s.me.update()
def backdrop(c,cols=((.022,.0,.10),(.030,.010,.24),(.16,.02,.42),(.50,.06,.62)),z=-40,sc=34):
    bm=D.materials.new('sky'); t=NT(bm); tc=t.n('ShaderNodeTexCoord'); gr=t.n('ShaderNodeTexGradient',gradient_type='SPHERICAL'); t.l(tc.outputs['Object'],gr.inputs['Vector']); em=t.n('ShaderNodeEmission'); rp=t.ramp(gr.outputs['Fac'],[(0,cols[0]),(.30,cols[1]),(.62,cols[2]),(1.,cols[3])]); rp.color_ramp.interpolation='B_SPLINE'; t.l(rp.outputs[0],em.inputs['Color']); t.l(em.outputs[0],t.out.inputs[0]); pm=D.meshes.new('sky'); pm.from_pydata([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[],[(0,1,2,3)]); pm.materials.append(bm); po=link(D.objects.new('sky',pm)); po.parent=c; po.location=(0,0,z); po.scale=(sc,sc,1)
    for a_ in ('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'): setattr(po,a_,False)
    return po
def mat_nerve(name='nvm',c1=(1.,.42,.02),c2=(1.,.72,.12),pc=(1.,.62,.07)):
    """golden nerve fibre: warm wet body, light runs through it (vertex attribute Glo)"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise',_Scale=1.4,_Detail=5.); t.l(tc.outputs['Object'],n.inputs['Vector']); col=t.ramp(n.outputs[0],[(.34,c1),(.64,c2)]).outputs[0]; t.l(col,I['Base Color']); I['Roughness'].default_value=.25; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.05; I['Subsurface Weight'].default_value=.4; I['Subsurface Radius'].default_value=(1,.45,.12); I['Subsurface Scale'].default_value=.15; g=t.n('ShaderNodeAttribute',attribute_name='Glo').outputs['Fac']; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(t.math('MINIMUM',g,1.),mx.inputs[0]); t.l(col,mx.inputs[6]); mx.inputs[7].default_value=(*pc,1); t.l(mx.outputs[2],I['Emission Color']); lw=t.n('ShaderNodeLayerWeight',_Blend=.35); t.l(t.math('ADD',t.math('MULTIPLY',g,1.05),t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],2.),.5)),I['Emission Strength']); b=t.n('ShaderNodeBump',_Strength=.3,_Distance=.05); n2=t.n('ShaderNodeTexNoise',_Scale=9.,_Detail=4.); t.l(tc.outputs['Object'],n2.inputs['Vector']); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def sausage(S,seg=2.4,ph=0.):
    """myelin: the fibre is wrapped in segments with a pinch between them"""
    u=((S+ph)/seg)%1.; return 1-.42*np.exp(-(np.minimum(u,1-u)/.045)**2)+.05*np.cos(u*2*np.pi)
def bolts(name,A,B,mat,seed,n=20,amp=.22,w=.02):
    """jagged lightning between point pairs"""
    r=np.random.default_rng(seed); n=33; u=np.linspace(0,1,n); C=[]
    for a,b in zip(A,B):       # halving the zigzag again and again gives the look of a real spark
        a=np.asarray(a,float); b=np.asarray(b,float); L=np.linalg.norm(b-a); D_=np.zeros((n,3)); k=4; g=amp*1.0
        while k<n: x=r.normal(0,1,(k+1,3)); x[0]=x[-1]=0; D_+=np.stack([np.interp(u,np.linspace(0,1,k+1),x[:,c]) for c in range(3)],1)*g*L*.5; g*=.52; k*=2
        ax=(b-a)/(L+1e-9); D_-=(D_@ax)[:,None]*ax; C.append(a*(1-u)[:,None]+b*u[:,None]+D_)
    return strands(name,np.array(C),np.tile(w*(1-.75*u**2),(len(C),1)),mat,nseg=6)
