"""Shot 6: the alarm. A shock wave of light races through the honeycomb of skin cells, blood vessels swell behind it."""
from w2 import *
N=46; T0=.10
def build(s):
    world((.02,.0,.004),1); s.view_settings.exposure=.1; r=np.random.default_rng(4)
    # honeycomb sheet of skin cells on the inside of a big bowl
    n=680; g=[]; h=1.0
    for i in range(-26,27):
        for j in range(-30,31): g.append(((i+.5*(j%2))*h*1.05,j*h*.91))
    G=np.array(g)+r.normal(0,.10,(len(g),2)); u=np.sign(np.linspace(-1,1,n))*np.abs(np.linspace(-1,1,n))**1.25*21; X,Z=np.meshgrid(u*.85,u*1.15,indexing='ij'); d,ix=cKDTree(G).query(np.stack([X,Z],-1).reshape(-1,2),k=2); e=((d[:,1]-d[:,0])).reshape(n,n); id_=ix[:,0].reshape(n,n); rnd=r.random(len(G))[id_]; pil=ss(0,.40,e)**.6; bowl=.020*(X**2+Z**2); R=np.hypot(X,Z); cd=np.linalg.norm(G,axis=1)[id_]; fine=.05*fbm(np.stack([X*2,Z*2,0*X],-1),3)
    nuc=np.exp(-(d[:,0].reshape(n,n)/.17)**2)
    i=np.arange(n-1)[:,None]; j=np.arange(n-1)[None]; a=i*n+j; F=np.stack([a,a+n,a+n+1,a+1],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
    m=D.materials.new('cells'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; a1=t.n('ShaderNodeAttribute',attribute_name='Col'); a2=t.n('ShaderNodeAttribute',attribute_name='Glow'); t.l(a1.outputs['Color'],I['Base Color']); t.l(a2.outputs['Color'],I['Emission Color']); I['Emission Strength'].default_value=1.; I['Roughness'].default_value=.2; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.05; I['Subsurface Weight'].default_value=.25; I['Subsurface Radius'].default_value=(1,.3,.2); I['Subsurface Scale'].default_value=.2; tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=6.,_Detail=4.); t.l(tc.outputs['Object'],nz.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.4,_Distance=.06); t.l(nz.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0])
    def pos(t): w=np.exp(-((cd-wave(t))/1.3)**2); return np.stack([X,bowl+.0*X-(.42+.65*w+.25*float(ss(T0,1.2,t)))*pil-fine,Z],-1).reshape(-1,3)
    wave=lambda t:-2+(t-T0)*15 if t<T0+1.1 else 99.
    me=D.meshes.new('cells'); fast_mesh(me,pos(0),F); me.materials.append(m); link(D.objects.new('cells',me)); c0=(np.array([.46,.05,.10])*(1-rnd[...,None])+np.array([.80,.14,.13])*rnd[...,None])*(.35+.65*pil[...,None]); c0=c0*(1-.55*nuc[...,None])+np.array([.22,.02,.20])*.55*nuc[...,None]; me.attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[c0.reshape(-1,3),np.ones(n*n)].astype(np.float32).ravel()); gl=me.attributes.new('Glow','FLOAT_COLOR','POINT')
    # vessels between the cells
    C=[];Q=[]; v=np.linspace(0,1,40)
    for k in range(26): an=k/26*6.283*3+.2; L=16; w=r.uniform(-1,1,4); x=np.cos(an)*v*L+.7*np.sin(v*7+w[0]*3)*v; z=np.sin(an)*v*L*1.3+.7*np.cos(v*6+w[1]*3)*v; C.append(np.stack([x,.020*(x*x+z*z)-.34-.12*np.sin(v*9+k)-.10*np.sin(v*17),z],1)); Q.append((.13+.03*np.sin(v*20+k))*ss(.10,.34,v)*(1 if k%3 else 1.6))
    C,Q=np.array(C)[:,5:],np.array(Q)[:,5:]; vm=princ('ves',(.80,.01,.02),.12,coat=1,emis=(1,.03,.01),es=.35,col2=(.45,.0,.03),nscale=2.5)
    he=Hero(); c=cam(19); hl=glow('POINT',(0,-2.2,0),55,(1,.5,.1),.3); light('AREA',(-6,-7,6),900,(1,.55,.25),2.5,look=(0,0,0)); light('AREA',(6,-6,-6),620,(.75,.15,.9),2.5,look=(0,0,0)); WL=light('POINT',(0,-2.,0),0,(1,.25,.03),1.); k=420; P=np.stack([r.uniform(-7,7,k),r.uniform(-7,-.8,k),r.uniform(-9,9,k)],1); points('mote',P,r.uniform(.01,.035,k),emit('mote',(1,.5,.15),2.5))
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-T0,0); sh=shk(t,.04+.16*math.exp(-q*4)*(t>=T0),12); a=kf(t,(0,-.35),(1.5,.45)); D_=kf(t,(0,4.3),(.12,3.9),(.5,6.0),(1.5,7.2)); key(c,f,np.array([math.sin(a)*D_,-math.cos(a)*D_,-.9+t*1.4])+sh,np.array([0,0,0])+sh*.5,roll=kf(t,(0,-.35),(1.5,.35)),up=(0,0,1)); he.put(f,np.array([.0+.05*math.sin(t*30)*math.exp(-q*3),-1.75-.25*math.sin(t*5)*.4+.5*math.exp(-q*7)*(t>=T0)*-1,0]),.80); keyv(WL.data,'energy',f,1500*math.exp(-q*3.2)*(t>=T0))
    def upd(f):
        t=f/FPS; me.vertices.foreach_set('co',pos(t).astype(np.float32).ravel()); me.update(); w=np.exp(-((cd-wave(t))/1.1)**2); aft=ss(0,3,wave(t)-cd)*(1 if t>T0 else 0); g_=(w[...,None]*np.array([1.9,.62,.05])*(.35+.65*pil[...,None])+aft[...,None]*np.array([.55,.035,.01])*(.15+.85*pil[...,None])*(.75+.25*rnd[...,None])); gl_=me.attributes['Glow']; gl_.data.foreach_set('color',np.c_[g_.reshape(-1,3),np.ones(n*n)].astype(np.float32).ravel()); sw=1+1.0*float(ss(T0+.1,1.1,t))+.08*math.sin(t*14); strands('ves',C,Q*sw,vm,nseg=12); he.shape(t,.07+.22*math.exp(-max(t-T0,0)*3)*(t>T0),axis=(0,0,1))
    return upd
if __name__=='__main__': run('p6',build)
