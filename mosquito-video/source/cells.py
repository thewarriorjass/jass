"""Red blood cells (you are one of them), blood vessels, spit, plasma"""
from mosq import *
def rbc_geo(nr=30,na=64):
    """real biconcave profile, radius 1, axis z"""
    r=np.sin(np.linspace(0,np.pi/2,nr)); r[0]=2e-3; h=.62*np.sqrt(np.clip(1-r*r,0,1))*(.207+2.003*r**2-1.123*r**4)*1.02+0*r; th=np.linspace(0,2*np.pi,na,endpoint=False); R=np.r_[r,r[-2::-1]]; Z=np.r_[h,-h[-2::-1]]; m=len(R); V=np.stack([R[:,None]*np.cos(th),R[:,None]*np.sin(th),np.repeat(Z[:,None],na,1)],-1).reshape(-1,3); i=np.arange(m*na).reshape(m,na); a,b=i[:-1],i[1:]; F=np.stack([a,b,np.roll(b,-1,1),np.roll(a,-1,1)],-1).reshape(-1,4); return V,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def mat_rbc(name='rbc',c=((.62,.010,.008),(.38,.003,.005),(.12,.0,.002)),es=.10,rim=(1.,.20,.10),rs=.25,sss=.0,coat=.55,cr=.16):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); oi=t.n('ShaderNodeObjectInfo'); lw=t.n('ShaderNodeLayerWeight',_Blend=.45); nz=t.n('ShaderNodeTexNoise',_Scale=2.3,_Detail=5.,_Distortion=.6); t.l(tc.outputs['Object'],nz.inputs['Vector'])
    a=t.ramp(nz.outputs[0],[(.30,c[1]),(.62,c[0])]).outputs[0]; b=t.n('ShaderNodeMix',data_type='RGBA'); t.l(t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],1.6),.75),b.inputs[0]); t.l(a,b.inputs[6]); b.inputs[7].default_value=(*c[2],1); hv=t.n('ShaderNodeHueSaturation'); t.l(t.math('ADD',.72,t.math('MULTIPLY',oi.outputs['Random'],.5)),hv.inputs['Value']); t.l(b.outputs[2],hv.inputs['Color']); t.l(hv.outputs[0],I['Base Color'])
    I['Roughness'].default_value=.30; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=cr; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.12,.06); I['Subsurface Scale'].default_value=.18; n2=t.n('ShaderNodeTexNoise',_Scale=13.,_Detail=4.); t.l(tc.outputs['Object'],n2.inputs['Vector']); bu=t.n('ShaderNodeBump',_Strength=.30,_Distance=.035); t.l(n2.outputs[0],bu.inputs['Height']); t.l(bu.outputs[0],I['Normal'])
    e=t.n('ShaderNodeMix',data_type='RGBA'); t.l(t.math('POWER',lw.outputs['Facing'],3.),e.inputs[0]); e.inputs[6].default_value=(*[es*q for q in c[0]],1); e.inputs[7].default_value=(*[rs*q for q in rim],1); t.l(e.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=1.; t.l(p.outputs[0],t.out.inputs[0]); return m
def rbc_me(mat,name='rbc',nr=16,na=36,seed=0,dent=.05):
    V,F=rbc_geo(nr,na); V=V*(1+dent*noise(V*1.3+seed*7,seed))[:,None]+np.array([0,0,1])*(.10*(V[:,:1]**2-V[:,1:2]**2)*(seed%3-1)); me=D.meshes.new(name); fast_mesh(me,V,F); me.materials.append(mat); return me
HEROC=((.86,.026,.010),(.62,.010,.006),(.26,.001,.004))
class You:
    """the hero cell: brighter, glossier, with a warm light of its own; bends, squashes and wobbles"""
    def __init__(s,name='you',light_=9.):
        s.V,F=rbc_geo(46,110); s.V=s.V*(1+.025*noise(s.V*1.4,3))[:,None]; s.me=D.meshes.new(name); fast_mesh(s.me,s.V,F); s.me.materials.append(mat_rbc(name+'m',HEROC,.14,(1.,.36,.12),.40,.30,1.,.05)); s.o=inst(s.me,name); s.o.rotation_mode='QUATERNION'; s.L=glow('POINT',(0,0,0),light_,(1,.50,.28),.3); s.pw=light_
    def put(s,f,loc,scale,quat=None,eul=None,cam=None):
        q=quat if quat is not None else __import__('mathutils').Euler(eul or (0,0,0)).to_quaternion(); key(s.o,f,loc,scale=scale,quat=q)
        if cam is not None: loc=np.asarray(loc,float); d=np.asarray(cam)-loc; key(s.L,f,loc+d/np.linalg.norm(d)*scale*2.0+np.array([0,0,scale*1.4]))
    def shape(s,t,wob=.06,bend=0.,sq=1.,ax=0,cup=0.,f=4.):
        """bend: folds like a taco, cup: pushed into a bowl, sq: stretch along local x"""
        V=s.V; w=2*np.pi*f*t; r2=V[:,0]**2+V[:,1]**2; z=V[:,2]+wob*(V[:,0]**2-V[:,1]**2)*np.sin(w)*1.3+wob*1.2*V[:,0]*V[:,1]*np.sin(w*1.31+1)+wob*.8*r2*np.sin(w*.77+2)+cup*(r2-.5)*.9+bend*(V[:,1-ax]**2)*.85; P=np.stack([V[:,0]*sq,V[:,1]/math.sqrt(sq),z],1); P[:,1-ax]*=1-.28*abs(bend); s.me.vertices.foreach_set('co',(P*(1+.03*np.sin(w*1.7+V[:,0]*3))[:,None]).astype(np.float32).ravel()); s.me.update()
class Crowd:
    """many cells with keyframed paths. fn(i,t)->position; tumbling is automatic"""
    def __init__(s,n,mat=None,seed=1,size=(.8,1.1),kinds=4,res=(14,34)):
        m=mat or mat_rbc(); s.K=[rbc_me(m,f'rb{k}_{seed}',*res,seed=k,dent=.07) for k in range(kinds)]; r=np.random.default_rng(seed); s.o=[inst(s.K[i%kinds],'rb') for i in range(n)]; s.a=r.uniform(0,6.28,(n,3)); s.w=r.normal(0,1.6,(n,3)); s.s=r.uniform(*size,n); s.n=n
    def put(s,f,t,P,scale=1.,spin=1.,Q=None):
        E=__import__('mathutils').Euler
        for i,o in enumerate(s.o): key(o,f,P[i],scale=float(s.s[i]*(scale if np.isscalar(scale) else scale[i])),quat=E(s.a[i]+s.w[i]*t*spin).to_quaternion() if Q is None else Q[i])
def mat_wall(name='wall',c1=(.55,.045,.05),c2=(.85,.16,.13),glow_=.10,bump=.7,scale=1.3,vein=(.25,.0,.02)):
    """wet vessel lining: long flat cells with raised seams"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; uv=t.n('ShaderNodeTexCoord'); mp=t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale*1.6,scale*.42,1); nz=t.n('ShaderNodeTexNoise',_Scale=2.,_Detail=3.); t.l(uv.outputs['UV'],nz.inputs['Vector']); ad=t.n('ShaderNodeMix',data_type='RGBA'); ad.inputs[0].default_value=.10; t.l(uv.outputs['UV'],ad.inputs[6]); t.l(nz.outputs[1],ad.inputs[7]); t.l(ad.outputs[2],mp.inputs['Vector']); vo=t.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',_Scale=6.); t.l(mp.outputs[0],vo.inputs['Vector']); v2=t.n('ShaderNodeTexVoronoi',_Scale=6.); t.l(mp.outputs[0],v2.inputs['Vector'])
    seam=t.ramp(vo.outputs[0],[(0,(1,1,1)),(.09,(0,0,0))]).outputs[0]; n3=t.n('ShaderNodeTexNoise',_Scale=5.,_Detail=6.); t.l(uv.outputs['UV'],n3.inputs['Vector']); c=t.ramp(n3.outputs[0],[(.32,c1),(.66,c2)]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(t.math('MULTIPLY',seam,.6),mx.inputs[0]); t.l(c,mx.inputs[6]); mx.inputs[7].default_value=(*vein,1); t.l(mx.outputs[2],I['Base Color'])
    nuc=t.ramp(v2.outputs['Distance'],[(0,(1,1,1)),(.32,(0,0,0))]).outputs[0]; h=t.math('ADD',t.math('ADD',t.math('MULTIPLY',nuc,.6),t.math('MULTIPLY',seam,-.5)),t.math('MULTIPLY',n3.outputs[0],.7)); b=t.n('ShaderNodeBump',_Strength=bump,_Distance=.10); t.l(h,b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(b.outputs[0],I['Coat Normal']); I['Roughness'].default_value=.42; I['Coat Weight'].default_value=.45; I['Coat Roughness'].default_value=.22; I['Subsurface Weight'].default_value=0; I['Subsurface Radius'].default_value=(1,.2,.1); I['Subsurface Scale'].default_value=.2; t.l(mx.outputs[2],I['Emission Color']); I['Emission Strength'].default_value=glow_; t.l(p.outputs[0],t.out.inputs[0]); return m
def mat_spit(name='spit',c=(.30,1.,.08),es=.55):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; lw=t.n('ShaderNodeLayerWeight',_Blend=.5); I['Base Color'].default_value=(c[0]*.6,c[1]*.72,c[2]*.6,1); I['Roughness'].default_value=.05; I['Transmission Weight'].default_value=.45; I['IOR'].default_value=1.30; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.02; t.l(t.ramp(lw.outputs['Facing'],[(0,(c[0]*.05,c[1]*.16,c[2]*.05)),(.55,(c[0]*.25,c[1]*.45,c[2]*.2)),(1,(c[0]*1.5+.25,c[1]*1.5,c[2]+.35))]).outputs[0],I['Emission Color']); I['Emission Strength'].default_value=es; t.l(p.outputs[0],t.out.inputs[0]); return m
def mat_needle(name='need',c=(.46,.19,.05),c2=(.80,.42,.12),rough=.16,tr=.35,met=.0):
    m=princ(name,c,rough,coat=1,col2=c2,nscale=2.2,trans=tr,ior=1.5,rim=(1.,.62,.28),rim_s=.45,metallic=met); return m

def mat_fog(name='fog',c=(.55,.88,1.),s_=1.,a=.10,p=2.2):
    """soft-edged puff: put it on a sphere point cloud and it reads as mist"""
    m=D.materials.new(name); t=NT(m); e=t.n('ShaderNodeEmission',_Strength=s_); e.inputs[0].default_value=(*c,1); lw=t.n('ShaderNodeLayerWeight',_Blend=.5); g=t.n('ShaderNodeNewGeometry'); tr=t.n('ShaderNodeBsdfTransparent'); mx=t.n('ShaderNodeMixShader'); f=t.math('MULTIPLY',t.math('MULTIPLY',t.math('POWER',t.math('SUBTRACT',1.,lw.outputs['Facing']),p),a),t.math('SUBTRACT',1.,g.outputs['Backfacing'])); lp=t.n('ShaderNodeLightPath'); f=t.math('MULTIPLY',f,lp.outputs['Is Camera Ray']); t.l(f,mx.inputs[0]); t.l(tr.outputs[0],mx.inputs[1]); t.l(e.outputs[0],mx.inputs[2]); t.l(mx.outputs[0],t.out.inputs[0]); return m
def haze(m,col,d0,d1,mx_=.92,s_=1.):
    """depth haze inside the material: far things fade into col"""
    t=NT.__new__(NT); nt=m.node_tree; out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; l=out.inputs[0].links[0]; src=l.from_socket; nt.links.remove(l); cd=nt.nodes.new('ShaderNodeCameraData'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=d0; mr.inputs['From Max'].default_value=d1; mr.inputs['To Max'].default_value=mx_; nt.links.new(cd.outputs['View Distance'],mr.inputs['Value']); lp=nt.nodes.new('ShaderNodeLightPath'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(mr.outputs[0],mu.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'],mu.inputs[1]); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=s_; mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mu.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); return m
def bundles(name,A,Wd,mat,r,k=8,seg=64,twist=1.6,nseg=6):
    """collagen: every rope is a twisted bundle of fine threads. A list of (n,3) centre lines, Wd radii"""
    C=[];Q=[]; u=np.linspace(0,1,seg)
    for a,w in zip(A,Wd):
        a=np.stack([np.interp(u,np.linspace(0,1,len(a)),a[:,j]) for j in range(3)],1); T=nrm(np.gradient(a,axis=0)); X=nrm(np.cross(T,[.3,.2,1.])); Y=np.cross(T,X); ph=r.uniform(0,6.28); tw=r.choice([-1,1])*twist*r.uniform(.6,1.4)
        for j in range(k+1): q=0 if j==0 else 1; an=ph+6.283*j/k+tw*u*2*np.pi; ro=w*.66*q*(1+.22*np.sin(u*r.uniform(8,22)+j)); C.append(a+(np.cos(an)*ro)[:,None]*X+(np.sin(an)*ro)[:,None]*Y); Q.append(w*(.40 if q else .62)*r.uniform(.75,1.15)*(1+.10*np.sin(u*r.uniform(20,60)+j)))
    return strands(name,np.array(C),np.array(Q),mat,nseg=nseg)
