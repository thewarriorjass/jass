"""Inside the hottest pepper: the juice drop (you), the pepper, juice splashes and fire that is really simulated (firesim2.py)"""
from ice import *
FD=f'{HERE}/tex/fire2'; FN=dict(wall=96,torch=96,burst=60)
# ---------------------------------------------------------------- fire
def mat_fire(name,img,k=2.2,rep=(1.,1.),off=(0.,0.),dens=.35,tint=((.55,.012,.0),(1.,.10,.004),(1.,.36,.02),(1.,.62,.12)),edge=.9):
    """light that is added to what lies behind it; hot = yellow, cooler = red. alpha attribute 'fa' lets a card fade"""
    m=D.materials.new(name); t=NT(m); uv=t.n('ShaderNodeTexCoord'); mp=t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(*rep,1); mp.inputs['Location'].default_value=(*off,0); t.l(uv.outputs['UV'],mp.inputs['Vector']); im=t.n('ShaderNodeTexImage'); im.image=img; im.extension='REPEAT'; im.interpolation='Linear'; t.l(mp.outputs[0],im.inputs['Vector']); a=t.n('ShaderNodeAttribute',attribute_name='fa').outputs['Fac']; lw=t.n('ShaderNodeLayerWeight',_Blend=.5); eg=t.math('SUBTRACT',1.,t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],3.),edge)); q=t.math('MULTIPLY',t.math('MULTIPLY',im.outputs[0],a),eg); rp=t.ramp(q,[(0,(0,0,0)),(.10,tint[0]),(.34,tint[1]),(.62,tint[2]),(1.,tint[3])]); e=t.n('ShaderNodeEmission'); t.l(rp.outputs[0],e.inputs[0]); t.l(t.math('MULTIPLY',t.math('POWER',q,1.25),k),e.inputs[1]); tr=t.n('ShaderNodeBsdfTransparent'); d=t.math('SUBTRACT',1.,t.math('MULTIPLY',q,dens)); cb=t.n('ShaderNodeCombineColor'); [t.l(d,cb.inputs[i]) for i in range(3)]; t.l(cb.outputs[0],tr.inputs[0]); ad=t.n('ShaderNodeAddShader'); t.l(tr.outputs[0],ad.inputs[0]); t.l(e.outputs[0],ad.inputs[1]); t.l(ad.outputs[0],t.out.inputs[0]); return m
class Fire:
    """one simulated clip, played with its own time offset"""
    def __init__(s,clip='wall',t0=0,**k): off=t0; s.clip,s.off=clip,off; s.img=D.images.load(f'{FD}/{clip}/{off%FN[clip]:03d}.png',check_existing=False); s.img.colorspace_settings.name='Non-Color'; s.m=mat_fire(f'fire{clip}{off}',s.img,**k); s.o=[]
    def at(s,f):
        i=int(f)+s.off; n=FN[s.clip]; i=min(max(i,0),n-1) if s.clip=='burst' else i%n; s.img.filepath=f'{FD}/{s.clip}/{i:03d}.png'; s.img.reload()
    def sheet(s,P,fa=1.,wrap=False,name='fcard'):
        """P (nu,nv,3) grid of points; u runs along the ground, v goes up"""
        nu,nv=P.shape[:2]; i=np.arange(nu*nv).reshape(nu,nv); a,b=i[:-1],i[1:]; F=np.stack([a[:,:-1],b[:,:-1],b[:,1:],a[:,1:]],-1).reshape(-1,4); me=D.meshes.new(name); me.from_pydata(P.reshape(-1,3).tolist(),[],F.tolist()); u=me.uv_layers.new(name='UV'); U,V=np.meshgrid(np.linspace(0,1,nu),np.linspace(.012,.992,nv),indexing='ij'); uv=np.stack([U,V],-1).reshape(-1,2); li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); u.data.foreach_set('uv',uv[li].astype(np.float32).ravel()); me.materials.append(s.m); fattr(me,np.broadcast_to(fa,(nu,nv)).ravel(),'fa'); o=link(D.objects.new(name,me)); s.o.append(o)
        for a_ in ('visible_diffuse','visible_shadow','visible_transmission'): setattr(o,a_,False)
        return o
    def card(s,w=1.,h=1.5,fa=1.,name='fcard'):
        """flat card standing on its lower edge, facing -y"""
        X,Z=np.meshgrid(np.linspace(-.5*w,.5*w,5),np.linspace(0,h,9),indexing='ij'); return s.sheet(np.stack([X,0*X,Z],-1),fa,name=name)
def crown(fire,c=(0,4.3),rx=4.4,ry=4.3,zf=4.9,zb=2.0,h=9.,lean=.25,bend=.0,n=96,nv=28,fa=1.,name='crown',a0=0.):
    """a ring of flames around a head; front lower edge at zf, back at zb"""
    a=np.linspace(0,2*np.pi,n)+a0; v=np.linspace(0,1,nv); A,V=np.meshgrid(a,v,indexing='ij'); k=1+.16*np.sin(V*2.6)-lean*V**1.4; fr=.5+.5*np.cos(A); z0=zb+(zf-zb)*fr**1.2; return fire.sheet(np.stack([c[0]+rx*k*np.sin(A)+bend*V**2+.10*h*V*np.sin(V*5+A*3),c[1]-ry*k*np.cos(A),z0+h*V*(1+.16*np.sin(A*5+1)+.10*np.sin(A*9))],-1),fa*(1-.58*V**1.1),name=name)
def jet(fire,p,d,L=9.,r0=.8,r1=3.2,n=72,nv=30,fa=1.,name='jet',up=.25):
    """a cone of fire that shoots out of a mouth"""
    d=nrm(np.asarray(d,float)[None])[0]; x=nrm(np.cross(d,[0,0,1.])[None])[0]; y=np.cross(x,d); A,V=np.meshgrid(np.linspace(0,2*np.pi,n),np.linspace(0,1,nv),indexing='ij'); R=r0+(r1-r0)*V**.8; P=np.asarray(p)+d*(V*L)[...,None]+x*(R*np.cos(A))[...,None]+y*(R*np.sin(A)*.85)[...,None]; P[...,2]+=up*L*V**2; return fire.sheet(P,fa*(1-.45*V**1.4),name=name)
# ---------------------------------------------------------------- the juice
def mat_juice(name='juice',c=(1.,.17,.0),core=(1.,.58,.03),rim=(.85,.025,.0),body=.80,es=.52,rs=.45,rough=.03):
    """glowing hot pepper juice: glass outside, molten inside"""
    m=D.materials.new(name); t=NT(m); g=t.n('ShaderNodeBsdfGlass',_Roughness=rough,_IOR=1.30); g.inputs[0].default_value=(1,.62,.25,1); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise',_Scale=1.9,_Detail=4.,_Distortion=1.6); t.l(tc.outputs['Object'],n.inputs['Vector']); lw=t.n('ShaderNodeLayerWeight',_Blend=.45); f=t.math('ADD',lw.outputs['Facing'],t.math('MULTIPLY',t.math('SUBTRACT',n.outputs[0],.5),.9)); cr=t.ramp(f,[(.02,core),(.38,c),(.80,(rim[0],rim[1]*1.3,rim[2])),(1.,(1.,.34,.05))]).outputs[0]; dkm=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); dkm.inputs[0].default_value=1; t.l(cr,dkm.inputs[6]); dkm.inputs[7].default_value=(.62,.50,.4,1); t.l(dkm.outputs[2],I['Base Color']); t.l(cr,I['Emission Color']); t.l(t.math('ADD',es,t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],2.4),rs)),I['Emission Strength']); I['Roughness'].default_value=.10; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.02
    mx=t.n('ShaderNodeMixShader'); mx.inputs[0].default_value=body; t.l(g.outputs[0],mx.inputs[1]); t.l(p.outputs[0],mx.inputs[2]); lp=t.n('ShaderNodeLightPath'); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(1,.75,.45,1); m2=t.n('ShaderNodeMixShader'); t.l(lp.outputs['Is Shadow Ray'],m2.inputs[0]); t.l(mx.outputs[0],m2.inputs[1]); t.l(tr.outputs[0],m2.inputs[2]); t.l(m2.outputs[0],t.out.inputs[0]); return m
class Juice:
    """YOU: a fat glowing drop with tiny bubbles inside, always wobbling"""
    def __init__(s,name='you',light_=6.,sub=6,mat=None,glowc=(1.,.42,.06)):
        s.m=mat or mat_juice(name+'m'); s.me=ico(name,s.m,sub); s.V=nrm(np.array([v.co for v in s.me.vertices])); s.o=inst(s.me,name); s.o.rotation_mode='QUATERNION'; r=np.random.default_rng(6); q=nrm(r.normal(0,1,(46,3)))*(r.random(46)**.4*.74)[:,None]; bp=points(name+'bub',q,np.exp(r.normal(-3.6,.45,46)).clip(.012,.06),emit(name+'bm',(1.,.90,.50),2.2)); bp.parent=s.o; s.L=glow('POINT',(0,0,0),light_,glowc,.3) if light_ else None; s.pw=light_; s.shape(0.)
    def put(s,f,loc,scale,eul=None,quat=None,cam=None):
        q=quat if quat is not None else __import__('mathutils').Euler(eul or (0,0,0)).to_quaternion(); key(s.o,f,loc,scale=scale,quat=q)
        if s.L is not None and cam is not None: loc=np.asarray(loc,float); sc=float(np.mean(scale)); d=np.asarray(cam)-loc; key(s.L,f,loc+d/np.linalg.norm(d)*sc*2.2+np.array([0,0,sc*1.2]))
    def shape(s,t,wob=.07,sq=0.,tail=0.,ax=(0,0,1),flat=0.):
        """sq>0 longer along ax; tail pulls a tear-drop tip out along ax; flat squashes a puddle on z"""
        V=s.V; ax=nrm(np.asarray(ax,float)[None])[0]; a=V@ax; w=1+wob*(np.sin(V[:,0]*3+t*17)*np.cos(V[:,2]*2.6-t*13)+.6*np.sin(V[:,1]*4+t*21))*.8; P=V*w[:,None]; P=P+np.outer(a*(sq)+tail*np.clip(a,0,1)**5*1.5,ax); P=P-(V-np.outer(a,ax))*(sq*.38+tail*.22*np.clip(a,0,1))[:,None] if np.ndim(sq) or True else P
        if flat: P=P*np.array([1+.55*flat,1+.55*flat,1-.55*flat])
        s.me.vertices.foreach_set('co',P.astype(np.float32).ravel()); s.me.update()
# ---------------------------------------------------------------- the pepper
def pep_shape(V,seed=3,gn=1.):
    """scorpion-tail super-hot: fat wrinkled shoulders on top, thin crooked tail at the bottom. V on the unit sphere"""
    a=np.arctan2(V[:,1],V[:,0]); u=np.arccos(np.clip(-V[:,2],-1,1))/np.pi      # 0 tail, 1 stem
    z=np.interp(u,[0,.10,.25,.45,.7,.9,1],[-3.35,-2.55,-1.55,-.55,.75,1.45,1.28]); r=np.interp(u,[0,.04,.10,.18,.28,.42,.58,.75,.88,.96,1],[.0,.09,.16,.30,.72,1.22,1.42,1.38,1.02,.50,.0]); from scipy.ndimage import gaussian_filter1d
    lobe=1+.10*gn*np.cos(3*a+.8*np.sin(z*1.3))*ss(-2.2,0,z); P=np.stack([np.cos(a)*r*lobe,np.sin(a)*r*lobe,z],1); n=fbm(P*1.15+7,3,seed); fold=-np.abs(noise(P*np.array([1.5,1.5,.8]),seed+5))**.8; bm=noise(P*3.1,seed+9); bump=np.clip(bm-.02,0,1)**1.1; k=ss(.03,.35,u)*gn; q=1+k*(.16*n+.20*fold+.20*bump); P[:,:2]*=q[:,None]; P[:,2]+=k*(.10*n)
    t=np.clip(-1.2-z,0,9); P[:,0]+=.17*t**1.7*np.sin(1.2+t*.6); P[:,1]+=-.12*t**1.6; dip=np.exp(-(np.hypot(P[:,0],P[:,1])/.42)**2)*(z>.8); P[:,2]-=.30*dip; return P,fold,bump
def mat_pepper(name='pepm',a=((.30,.0,.0),(.80,.004,.003),(1.,.055,.006)),rough=.20,es=.05):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; v=t.n('ShaderNodeAttribute',attribute_name='val').outputs['Fac']; tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise',_Scale=2.2,_Detail=5.); t.l(tc.outputs['Object'],n.inputs['Vector']); cr=t.ramp(t.math('ADD',v,t.math('MULTIPLY',t.math('SUBTRACT',n.outputs[0],.5),.7)),[(0,a[0]),(.45,a[1]),(1,a[2])]).outputs[0]; t.l(cr,I['Base Color']); I['Roughness'].default_value=rough; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03; I['Subsurface Weight'].default_value=.18; I['Subsurface Radius'].default_value=(1,.10,.05); I['Subsurface Scale'].default_value=.16; I['Emission Color'].default_value=(1,.02,.0,1); I['Emission Strength'].default_value=es; n2=t.n('ShaderNodeTexNoise',_Scale=16.,_Detail=3.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.16,_Distance=.05); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(b.outputs[0],I['Coat Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def pepper(name='pep',mat=None,seed=3,sub=7,stem=True):
    """returns an object about 5 long, stem up, origin in the fat part"""
    mat=mat or mat_pepper(name+'m'); me=ico(name,mat,sub); V=nrm(np.array([v.co for v in me.vertices])); P,fo,bu=pep_shape(V,seed); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update(); fattr(me,np.clip(.62+.75*fo+.55*bu,0,1),'val'); o=inst(me,name)
    if stem:
        gm=princ(name+'g',(.10,.34,.02),.30,coat=.6,sss=.2,col2=(.26,.50,.05),nscale=3.,bump=.3,bscale=9); u=np.linspace(0,1,40); C=np.stack([.35*u**2,-.25*u**2+.1*np.sin(u*3),1.12+2.1*u],1); st=strands(name+'st',C[None],(.15+.18*np.exp(-u*7)+.07*np.exp(-((1-u)/.06)**2))[None],gm,nseg=16); st.parent=o; r=np.random.default_rng(seed); A=[];R=[]; v=np.linspace(0,1,22)
        for k in range(6): a=k*1.047+r.normal(0,.12); L=r.uniform(.70,1.0); rr=.10+L*v; A.append(np.stack([np.cos(a)*rr,np.sin(a)*rr,1.28+.16*np.sin(v*2.2)-.32*v**2.2],1)); R.append(.20*(1-v**2.2)+.02)
        cx=strands(name+'cx',np.array(A),np.array(R),gm,nseg=12); cx.parent=o
    o['V0']=0; o.data['nm']=name; return o,P
def splash(name='spl',k=600,mat=None): return mat or mat_juice(name+'m',body=.7,es=.45,rs=.6)
def red_skin(name='sked'):
    """skin that can turn tomato red (attribute fz) and glow (attribute hot)"""
    import nose
    m=nose.skin(name); nt=m.node_tree; I=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs; N_=nt.nodes.new; L=nt.links.new; a=N_('ShaderNodeAttribute'); a.attribute_name='fz'; h=N_('ShaderNodeAttribute'); h.attribute_name='hot'; src=I['Base Color'].links[0].from_socket
    mu=N_('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L(src,mu.inputs[6]); mu.inputs[7].default_value=(1.15,.10,.06,1); mx=N_('ShaderNodeMix'); mx.data_type='RGBA'; L(a.outputs['Fac'],mx.inputs[0]); L(src,mx.inputs[6]); L(mu.outputs[2],mx.inputs[7]); L(mx.outputs[2],I['Base Color']); I['Emission Color'].default_value=(1.,.07,.01,1); f=N_('ShaderNodeMath'); f.operation='MULTIPLY_ADD'; f.inputs[1].default_value=1.3; L(h.outputs['Fac'],f.inputs[0]); k=N_('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=.05; L(a.outputs['Fac'],k.inputs[0]); L(k.outputs[0],f.inputs[2]); L(f.outputs[0],I['Emission Strength']); return m

class Drops:
    """flying liquid: every drop is pulled long along its own speed, neighbours melt together at the start"""
    def __init__(s,n,mat,name='drops',sub=2,seed=1):
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub+1,radius=1); s.V=nrm(np.array([v.co for v in bm.verts])); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); s.n=n; s.m=len(s.V); r=np.random.default_rng(seed); s.w=1+.16*np.sin(s.V@r.normal(0,2.2,(3,n))+r.uniform(0,6.28,n)); s.w=s.w.T[...,None]; s.me=D.meshes.new(name); fast_mesh(s.me,np.zeros((n*s.m,3)),(F[None]+s.m*np.arange(n)[:,None,None]).reshape(-1,3)); s.me.materials.append(mat); s.o=link(D.objects.new(name,s.me))
    def set(s,P,R,vel,k=.075,mx=2.6):
        P,R,vel=np.asarray(P,float),np.asarray(R,float),np.asarray(vel,float); sp=np.linalg.norm(vel,axis=1); d=vel/(sp[:,None]+1e-6); st=np.minimum(sp*k,mx); V=s.V[None]*s.w; a=np.einsum('nmi,ni->nm',V,d); q=1/np.sqrt(1+st); W=V*q[:,None,None]+d[:,None]*(a*(1+st-q[:,None].T[0]).T[...,None] if False else (a*((1+st)-q)[:,None])[...,None]); W=W-d[:,None]*(np.clip(-a,0,1)**2*(st*.55)[:,None])[...,None]; W=W*R[:,None,None]+P[:,None]; s.me.vertices.foreach_set('co',W.astype(np.float32).ravel()); velocity(s.me,np.repeat(vel/FPS,s.m,0)); s.me.update()
