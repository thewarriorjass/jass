"""A close-up mosquito (Aedes, female) built from thousands of real scales, hex-packed eye lenses, veined film wings and a belly that fills with blood.
Head points to -y, up is +z, the origin sits in the thorax. 1 unit is about 1.5 mm."""
from w2 import *
from scipy.interpolate import CubicSpline
HC=np.array([0,-.72,-.10]); HR=np.array([.235,.215,.235])           # head centre and radii
def curve(pts,n=40):
    pts=np.asarray(pts,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; return CubicSpline(u,pts)(np.linspace(0,u[-1],n))
def nrm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def colattr(me,C,name='Col'):
    a=me.attributes.get(name) or me.attributes.new(name,'FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.clip(C,0,1),np.ones(len(C))].astype(np.float32).ravel())
def fattr(me,v,name):
    a=me.attributes.get(name) or me.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32).ravel())
_sv=np.array([0,.30,.68,1.]); _sw=np.array([.35,.92,1.,.42])
def scale_geo(P,Nn,T,L,W,lift=.35,curl=.45):
    """leaf-shaped scales: root P, surface normal Nn, growing direction T, length L, width W -> vertices (n*8,3)"""
    T=nrm(T-(T*Nn).sum(-1,keepdims=True)*Nn); S=np.cross(Nn,T); L=np.broadcast_to(np.asarray(L),(len(P),)); W=np.broadcast_to(np.asarray(W),(len(P),)); lift=np.broadcast_to(np.asarray(lift),(len(P),))
    c=P[:,None]+T[:,None]*(L[:,None]*_sv)[...,None]+Nn[:,None]*(L[:,None]*(lift[:,None]*_sv-curl*lift[:,None]*_sv**2+.03))[...,None]; w=S[:,None]*(W[:,None]*_sw*.5)[...,None]; return np.stack([c-w,c+w],2).reshape(-1,3)
def scale_faces(n): q=np.array([[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,7],[4,7,6]]); return (q[None]+8*np.arange(n)[:,None,None]).reshape(-1,3)
def mat_scale(name='scm',film=430.,fw=.7):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; a=t.n('ShaderNodeAttribute',attribute_name='Col'); t.l(a.outputs['Color'],I['Base Color']); I['Roughness'].default_value=.36; I['Specular IOR Level'].default_value=.65; I['Sheen Weight'].default_value=.25; I['Sheen Roughness'].default_value=.4; I['Thin Film Thickness'].default_value=film*fw; I['Thin Film IOR'].default_value=1.5; t.l(p.outputs[0],t.out.inputs[0]); return m
def mat_chitin(name='chi',c1=(.022,.012,.009),c2=(.10,.042,.018)):
    m=princ(name,c1,.24,coat=.9,col2=c2,nscale=5,bump=.55,bscale=30); p=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; p.inputs['Subsurface Weight'].default_value=.12; p.inputs['Subsurface Scale'].default_value=.03; return m
def mat_eye():
    m=D.materials.new('eye'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; g=t.n('ShaderNodeNewGeometry'); vt=t.n('ShaderNodeVectorTransform',vector_type='POINT',convert_from='WORLD',convert_to='OBJECT'); t.l(g.outputs['Position'],vt.inputs[0]); wv=t.n('ShaderNodeTexWave',_Scale=1.05,_Distortion=1.6,_Detail=1.5); t.l(vt.outputs[0],wv.inputs['Vector']); c=t.ramp(wv.outputs['Fac'],[(0,(.0,.075,.085)),(.40,(.0,.24,.13)),(.68,(.09,.27,.02)),(.86,(.32,.17,.01)),(1,(.26,.035,.05))]).outputs[0]; t.l(c,I['Base Color']); I['Metallic'].default_value=.55; I['Roughness'].default_value=.20; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03; t.l(c,I['Emission Color']); I['Emission Strength'].default_value=.22; t.l(p.outputs[0],t.out.inputs[0]); return m
def mat_belly():
    """thin stretched skin over fresh blood; attribute pl = hard plate, fl = how full"""
    m=D.materials.new('belly'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; pl=t.n('ShaderNodeAttribute',attribute_name='pl'); fl=t.n('ShaderNodeAttribute',attribute_name='fl'); lw=t.n('ShaderNodeLayerWeight',_Blend=.42); tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=4.,_Detail=4.,_Distortion=1.); t.l(tc.outputs['Object'],nz.inputs['Vector'])
    red=t.ramp(lw.outputs['Facing'],[(0,(.78,.012,.008)),(.40,(.52,.004,.006)),(.80,(.20,.001,.003)),(1,(.42,.02,.02))]).outputs[0]; mu=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=.55; t.l(red,mu.inputs[6]); t.l(t.ramp(nz.outputs[0],[(.3,(.5,.3,.3)),(.65,(1,1,1))]).outputs[0],mu.inputs[7])
    pale=t.ramp(nz.outputs[0],[(.3,(.16,.09,.05)),(.7,(.34,.22,.13))]).outputs[0]; a=t.n('ShaderNodeMix',data_type='RGBA'); t.l(fl.outputs['Fac'],a.inputs[0]); t.l(pale,a.inputs[6]); t.l(mu.outputs[2],a.inputs[7]); b=t.n('ShaderNodeMix',data_type='RGBA'); t.l(pl.outputs['Fac'],b.inputs[0]); t.l(a.outputs[2],b.inputs[6]); b.inputs[7].default_value=(.030,.016,.012,1); t.l(b.outputs[2],I['Base Color'])
    I['Roughness'].default_value=.20; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.05; I['Subsurface Weight'].default_value=.25; I['Subsurface Radius'].default_value=(1,.2,.1); I['Subsurface Scale'].default_value=.12; t.l(mu.outputs[2],I['Emission Color']); t.l(t.math('MULTIPLY',t.math('MULTIPLY',fl.outputs['Fac'],t.math('SUBTRACT',1.,pl.outputs['Fac'])),.34),I['Emission Strength']); n2=t.n('ShaderNodeTexNoise',_Scale=26.,_Detail=3.); t.l(tc.outputs['Object'],n2.inputs['Vector']); bu=t.n('ShaderNodeBump',_Strength=.28,_Distance=.02); t.l(n2.outputs[0],bu.inputs['Height']); t.l(bu.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def mat_wing():
    m=D.materials.new('wing'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=1.1,_Detail=1.5,_Distortion=.6); t.l(tc.outputs['Object'],nz.inputs['Vector']); I['Base Color'].default_value=(.05,.045,.04,1); I['Roughness'].default_value=.09; I['Specular IOR Level'].default_value=1.; I['IOR'].default_value=1.7; t.l(t.math('ADD',240.,t.math('MULTIPLY',nz.outputs[0],520.)),I['Thin Film Thickness']); I['Thin Film IOR'].default_value=1.33
    n2=t.n('ShaderNodeTexNoise',_Scale=9.,_Detail=2.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.18,_Distance=.05); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal'])
    lw=t.n('ShaderNodeLayerWeight',_Blend=.5); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.91,.88,1); mx=t.n('ShaderNodeMixShader'); t.l(t.math('MINIMUM',.92,t.math('ADD',.24,t.math('MULTIPLY',lw.outputs['Facing'],.62))),mx.inputs[0]); t.l(tr.outputs[0],mx.inputs[1]); t.l(p.outputs[0],mx.inputs[2]); t.l(mx.outputs[0],t.out.inputs[0]); return m
DARK=np.array([.040,.026,.020]); BROWN=np.array([.15,.085,.045]); WHITE=np.array([.72,.70,.65]); GOLD=np.array([.62,.40,.16])
def wing_w(u): return .43*np.sin(np.pi*np.clip(u*.93+.045,0,1)**.86)**.62*(.42+.58*ss(0,.55,u))
def wing_pt(u,v,sd):
    """u 0..1 along, v -1 (front edge) .. 1 (back edge)"""
    w=wing_w(u); return np.stack([sd*(v*w+.16*u*u-.02),u*2.85,.010*np.sin(u*15+v*4)*(.3+.7*u)+.05*v*v*u-.08*u*u],-1)


class Mosq:
    def __init__(s,B=None,scales=1.,fur=1.,wings=True,eye=4,seed=5,needles=True):
        if B is None: B=D.objects.new('B',None); link(B)
        s.B=B; r=s.r=np.random.default_rng(seed); s.ch=mat_chitin(); s.sm=mat_scale(); s.sh=mat_scale('sch',520,.9); s.hair=princ('mhair',(.035,.020,.014),.32,coat=.4); s.nsc=scales
        # ---- thorax (humped) and head
        s.th=ico('thx',s.ch,6); V=np.array([v.co for v in s.th.vertices]); W=s.thorax(V); s.th.vertices.foreach_set('co',W.astype(np.float32).ravel()); s.th.update(); inst(s.th,'thx',B)
        hd=ico('hd',s.ch,5); h=inst(hd,'hd',B); h.location=HC; h.scale=HR; nk=strands('neck',curve([(0,-.36,.02),(0,-.50,-.05),(0,-.62,-.08)],12)[None],np.linspace(.17,.12,12)[None],s.ch,nseg=16); nk.parent=B
        # ---- scales on the thorax
        n=int(6500*scales); d=nrm(r.normal(0,1,(n*2,3))); d=d[d[:,2]>-.55][:n]; n=len(d); P=s.thorax(d); e=1e-3; t1=nrm(np.cross(d,[0,1,.01])); t2=np.cross(d,t1); Nn=nrm(np.cross(s.thorax(nrm(d+e*t1))-P,s.thorax(nrm(d+e*t2))-P)); Nn*=np.sign((Nn*d).sum(-1,keepdims=True)); x,y,z=P[:,0],P[:,1],P[:,2]; up=Nn[:,2]
        ax=np.abs(x); mid=np.exp(-(ax/.022)**4)*(up>.5); lyre=np.exp(-((ax-(.17+.10*np.sin(np.clip((y+.45)/.75,0,1)*np.pi)))/.026)**4)*(z>.02)*(y<.36); q2=np.exp(-((ax-.085)/.012)**4)*(y>-.1)*(up>.5); side=(noise(P*5.5,3)>.16)*(z<.08)*(ax>.18); wh=np.clip(mid+lyre+q2+side,0,1)>.5; C=np.where(wh[:,None],WHITE,DARK*(1+.5*r.random((n,1)))+BROWN*(r.random((n,1))<.22)*.7); L=np.where(wh,.085,.075)*r.uniform(.8,1.25,n); s._scales('sTh',P,Nn,np.array([0,1.,-.12])+r.normal(0,.22,(n,3)),L,L*np.where(wh,.52,.34),r.uniform(.18,.42,n),C)
        # ---- head scales, a pale stripe in the middle
        n=int(1500*scales); d=nrm(r.normal(0,1,(n*3,3))); d=d[(d[:,1]>-.35)&(d[:,2]>-.35)][:n]; n=len(d); P=HC+d*HR*1.02; wh=(np.abs(d[:,0])<.16)|(np.abs(np.abs(d[:,0])-.72)<.10)|(d[:,2]<-.1); C=np.where(wh[:,None],WHITE,DARK*(1+r.random((n,1)))); L=.062*r.uniform(.8,1.2,n); s._scales('sHd',P,d,np.array([0,-1.,.5])+r.normal(0,.2,(n,3)),L,L*.6,r.uniform(.2,.5,n),C)
        # ---- eyes: every lens is a real little sphere, hexagonally packed
        em=mat_eye(); iv=ico('tmp',em,eye); d=np.array([v.co for v in iv.vertices]); d=nrm(d); D.meshes.remove(iv); s.eyes=[]
        for sd in (1,-1):
            c=np.array([sd*.115,-.765,-.085]); rr=np.array([.150,.185,.205]); k=(d[:,0]*sd>-.42)&(d[:,1]<.62); o=points(f'ey{sd}',d[k]*rr,np.full(k.sum(),{3:.030,4:.0155,5:.0078}[eye]),em); o.parent=B; o.location=c; core=inst(ico('eyc',princ('eyk',(.004,.012,.010),.4),4),'eyc',B); core.location=c; core.scale=rr*.985; s.eyes.append(o)
        s._mouth(needles); s._antennae(); s.wingm=mat_wing(); s.W=[]
        if wings: s._wings()
        s._belly(); s.fill(0.); s._bristles(fur); s.lm=mat_scale('legm',460,.6); s.L=None
    def thorax(s,d):
        d=np.asarray(d); P=d*np.array([.385,.56,.46]); hump=np.exp(-((P[...,1]+.12)/.34)**2)*np.clip(d[...,2],0,1); P=P+np.stack([0*hump,0*hump,.13*hump],-1); k=1-.10*np.exp(-((P[...,1]-.33)/.05)**2)*np.clip(d[...,2]+.4,0,1); return P*k[...,None]*(1+.02*np.sin(P[...,1:2]*21)*(np.abs(d[...,0:1])>.6))
    def _scales(s,name,P,Nn,T,L,W,lift,C,mat=None):
        me=D.meshes.new(name); fast_mesh(me,scale_geo(P,Nn,T,L,W,lift),scale_faces(len(P))); me.materials.append(mat or s.sm); g=np.repeat(C,8,0)*np.tile(np.repeat([.42,.88,1.08,1.2],2),len(P))[:,None]; colattr(me,g); o=inst(me,name,s.B); return o
    # ------------------------------------------------ mouth: soft sheath, two lip lobes, the needle bundle inside
    def _mouth(s,needles):
        s.p0=np.array([0,-.915,-.215]); s.dirn=nrm(np.array([0,-.62,-.78])); s.plen=1.62; s.sheath=None; n=int(1400*max(s.nsc,.6)); r=s.r; s.su=np.sort(r.uniform(.01,.965,n)); s.sth=r.uniform(0,6.283,n); s.sL=.060*r.uniform(.8,1.2,n); s.slift=r.uniform(.12,.34,n); wh=(np.abs(s.su-.52)<.11); s.sC=np.where(wh[:,None],GOLD*1.25,DARK*(1+r.random((n,1)))); s.sme=D.meshes.new('sSh'); fast_mesh(s.sme,np.zeros((n*8,3)),scale_faces(n)); s.sme.materials.append(s.sm); colattr(s.sme,np.repeat(s.sC,8,0)); inst(s.sme,'sSh',s.B); s.lob=ico('lob',princ('lobm',(.20,.10,.05),.35,coat=.6,sss=.3,sss_s=.03,bump=.4,bscale=20),4); s.lo=[inst(s.lob,'lob',s.B) for _ in (0,1)]; s.nm=princ('ndm',(.30,.10,.03),.10,coat=1,trans=.35,ior=1.45,col2=(.62,.26,.07),nscale=3,rim=(1,.55,.25),rim_s=.35)
        for sd in (1,-1): q=strands(f'palp{sd}',curve([(sd*.055,-.90,-.20),(sd*.085,-1.06,-.30),(sd*.095,-1.20,-.42)],14)[None],np.r_[np.linspace(.030,.034,9),np.linspace(.034,.014,5)][None],s.ch,nseg=10); q.parent=s.B
        s.mouth(0.)
    def mouth(s,b,sink=0.,needle=True):
        """b 0..1: the sheath buckles backwards while the needle goes in straight; sink = how deep"""
        a=s.p0; d=s.dirn; L=s.plen; bk=np.array([0,.80,-.60]); bk=nrm(bk-(bk@d)*d); w=np.linspace(0,1,40); tip=a+d*L*(1-.55*b); m=a+d*L*(.5-.2*b)+bk*.80*b**.7
        C=(1-w)[:,None]**2*a+2*((1-w)*w)[:,None]*(2*m-.5*(a+tip))+w[:,None]**2*tip if b>1e-3 else a+d*(w*L)[:,None]; R=np.interp(w,[0,.06,.5,.9,1],[.058,.043,.037,.036,.030]); T=nrm(np.gradient(C,axis=0)); X=np.array([1.,0,0]); Y=np.cross(T,X)
        o=strands('sheath',C[None],R[None],s.ch,nseg=14); o.parent=s.B; f=lambda A,u: np.stack([np.interp(u,w,A[:,k]) for k in range(3)],-1); c,t,y=f(C,s.su),nrm(f(T,s.su)),nrm(f(Y,s.su)); N=np.cos(s.sth)[:,None]*X+np.sin(s.sth)[:,None]*y; s.sme.vertices.foreach_set('co',scale_geo(c+N*np.interp(s.su,w,R)[:,None]*.98,N,t,s.sL,s.sL*.46,s.slift).astype(np.float32).ravel()); s.sme.update()
        q=Vector(T[-1]).to_track_quat('Z','X')
        for sd,l in zip((1,-1),s.lo): l.rotation_mode='QUATERNION'; l.location=C[-1]+T[-1]*.028+X*sd*(.021+.03*b); l.scale=(.026,.030,.066); l.rotation_quaternion=q
        if needle: e=a+d*(L*(1+.03)*(1 if b<1e-3 else 1)); n=strands('fasc',np.linspace(a,e,30)[None],np.interp(np.linspace(0,1,30),[0,.9,1],[.018,.015,.002])[None],s.nm,nseg=10); n.parent=s.B
        s.tip=a+d*L
    def _antennae(s):
        r=s.r; C=[];Q=[]; v=np.linspace(0,1,9); S=[];SR=[]
        for sd in (1,-1):
            pd=inst(ico('ped',s.ch,4),'ped',s.B); pd.location=(sd*.085,-.915,.0); pd.scale=(.052,.045,.052); a=curve([(sd*.09,-.93,.01),(sd*.22,-1.18,.24),(sd*.44,-1.50,.36),(sd*.74,-1.86,.30)],14*6); S.append(a); u=np.linspace(0,1,len(a)); SR.append((.0155-.008*u)*(1-.28*np.exp(-(((u*13)%1.)/.10)**2)))
            for j in range(1,14):
                b0=a[min(j*6,len(a)-1)]; t=nrm(a[min(j*6+1,83)]-a[j*6-1]); x=nrm(np.cross(t,[0,0,1.])); y=np.cross(t,x)
                for k in range(11): an=6.283*k/11+j; L=.23*(1-j/20)*r.uniform(.75,1.15); d=(np.cos(an)*x+np.sin(an)*y)*.86+t*.55; C.append(b0+(d*L)[None]*v[:,None]+t*(.10*L*v[:,None]**2)*2); Q.append(.0036*(1-.75*v))
                for k in range(10): an=r.uniform(0,6.283); b1=a[min(max(j*6-r.integers(0,6),0),83)]; d=(np.cos(an)*x+np.sin(an)*y)*.7+t*.7; C.append(b1+(d*r.uniform(.02,.05))[None]*v[:,None]); Q.append(.0020*(1-.7*v))
        o=strands('ant',np.array(S),np.array(SR),s.ch,nseg=10); o.parent=s.B; o=strands('anh',np.array(C),np.array(Q),s.hair,nseg=4); o.parent=s.B
    def _wings(s):
        r=s.r; q=lambda us,vs,sd: wing_pt(np.asarray(us,float),np.asarray(vs,float),sd)
        VE=[([0,.3,.7,1],[-.96,-1,-1,-.75]),([.0,.25,.6,.97],[-.7,-.86,-.80,-.55]),([.02,.3,.55],[-.5,-.45,-.42]),([.55,.75,.985],[-.42,-.62,-.32]),([.55,.75,.99],[-.42,-.30,-.08]),([.02,.4,.6],[.0,.05,.06]),([.6,.8,.98],[.06,-.02,.14]),([.6,.8,.955],[.06,.26,.42]),([.03,.3,.45],[.3,.42,.46]),([.45,.65,.88],[.46,.52,.72]),([.45,.6,.76],[.46,.72,.90]),([.04,.25,.5],[.5,.85,1.]),([0,.3,.7,1],[.6,1,1,.75]),([.40,.41],[-.44,.05]),([.62,.63],[-.80,-.52]),([.60,.61],[-.40,.06])]
        for sd in (1,-1):
            e=D.objects.new('we',None); link(e); e.parent=s.B; e.location=(sd*.20,-.04,.36); s.W.append((e,sd)); nn,mm=70,22; U,Vv=np.meshgrid(np.linspace(0,1,nn),np.linspace(-1,1,mm),indexing='ij'); P=wing_pt(U,Vv,sd).reshape(-1,3); id_=np.arange(nn*mm).reshape(nn,mm); a,b=id_[:-1,:-1],id_[1:,:-1]; F=np.stack([a,b,b+1,a+1],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); me=D.meshes.new('wg'); fast_mesh(me,P,F); me.materials.append(s.wingm); inst(me,'wg',e); C=[];Q=[];SP=[];ST=[]
            for us,vs in VE:
                k=np.linspace(0,1,26); uu=np.interp(k,np.linspace(0,1,len(us)),us); vv=CubicSpline(np.linspace(0,1,len(us)),vs)(k) if len(us)>2 else np.interp(k,[0,1],vs); c=q(uu,np.clip(vv,-1,1),sd); C.append(c); Q.append(.0105*(1-.35*uu)); ln=np.linalg.norm(np.diff(c,axis=0),axis=1).sum(); m=int(ln*42); j=r.uniform(0,24.9,m); i=j.astype(int); SP.append(c[i]+(c[i+1]-c[i])*(j-i)[:,None]); ST.append(c[i+1]-c[i])
            vo=strands(f'wv{sd}',np.array(C),np.array(Q),s.ch,nseg=6); vo.parent=e; P=np.concatenate(SP); T=nrm(np.concatenate(ST)); m=len(P); sg=r.choice([-1,1],m); T=T+np.stack([r.normal(0,.35,m),0*sg,0*sg],-1); Nn=np.tile([0,0,1.],(m,1))*sg[:,None]; ln=.085*r.uniform(.7,1.2,m); me=D.meshes.new('wsc'); fast_mesh(me,scale_geo(P,Nn,T,ln,ln*.26,.10),scale_faces(m)); me.materials.append(s.sm); colattr(me,np.repeat(DARK*1.4*(1+r.random((m,1))),8,0)); inst(me,'wsc',e)
            u=r.uniform(.10,1,560); vb=np.ones_like(u); P=q(u,vb,sd); T=np.stack([sd*np.ones_like(u),.55+0*u,0*u],-1)+r.normal(0,.08,(560,3)); ln=.10*r.uniform(.6,1.15,560); me=D.meshes.new('wfr'); fast_mesh(me,scale_geo(P,np.tile([0,0,1.],(560,1)),T,ln,ln*.16,.05),scale_faces(560)); me.materials.append(s.sm); colattr(me,np.repeat(BROWN*1.3*(1+.5*r.random((560,1))),8,0)); inst(me,'wfr',e)
    def wing(s,f,open_=0.,flap=0.,tilt=0.):
        """open_ 0 folded over the back, 1 spread; flap = up/down angle"""
        for e,sd in s.W: key(e,f,eul=(.05+.10*open_+tilt,-sd*flap,sd*lerp(.10,-1.30,open_)))
    # ------------------------------------------------ belly
    def surf(s,u,th,f):
        """point on the belly: u 0..1 front to back, th angle (0 = top)"""
        L=1+.30*f; c=s.bc(u*1.,f); T=nrm(s.bc(np.clip(u+.004,0,1.02),f)-s.bc(np.clip(u-.004,-.02,1),f)); X=np.zeros_like(T); X[...,0]=1; Y=np.cross(X,T); sl=.215*np.sin(np.pi*np.clip(u*.90+.075,0,1))**.42*(1-.42*u**2); fat=.80*np.sin(np.pi*np.clip(u*.94+.05,0,1)**.92)**.62; R=sl*(1-f)+fat*f; seg=(u*7.5)%1.; R=R*(1-.055*np.exp(-(np.minimum(seg,1-seg)/.07)**2)*(1-.55*f)); fl=1-.10*(1-f); return c+(np.sin(th)*R)[...,None]*X-(np.cos(th)*R*fl)[...,None]*Y*-1.,R
    def bc(s,u,f): u=np.asarray(u,float); return np.stack([0*u,.36+u*(2.35+.35*f),.02+.18*u-.75*u**2*(1-.25*f)-.42*f*np.sin(np.pi*np.clip(u,0,1))],-1)
    def _belly(s):
        r=s.r; s.bn,s.bt=150,72; s.U,s.TH=np.meshgrid(np.linspace(0,1,s.bn),np.linspace(0,2*np.pi,s.bt,endpoint=False),indexing='ij'); id_=np.arange(s.bn*s.bt).reshape(s.bn,s.bt); a,b=id_[:-1],id_[1:]; F=np.stack([a,b,np.roll(b,-1,1),np.roll(a,-1,1)],-1).reshape(-1,4); s.bF=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); s.bme=D.meshes.new('abd'); fast_mesh(s.bme,np.zeros((s.bn*s.bt,3)),s.bF); s.bme.materials.append(mat_belly()); inst(s.bme,'abd',s.B)
        n=int(6500*s.nsc); s.au=r.uniform(.02,.985,n); s.av=r.uniform(-1,1,n); s.top=r.random(n)<.62; s.aL=.070*r.uniform(.8,1.2,n); s.al=r.uniform(.12,.34,n); seg=(s.au*7.5)%1.; wh=(seg<.24)&(np.abs(s.av)<.95)|(~s.top&(seg<.55)); s.aC=np.where(wh[:,None],WHITE,DARK*(1+r.random((n,1)))); s.ajit=r.normal(0,.12,(n,3)); s.ame=D.meshes.new('sAb'); fast_mesh(s.ame,np.zeros((n*8,3)),scale_faces(n)); s.ame.materials.append(s.sm); colattr(s.ame,np.repeat(s.aC,8,0)); inst(s.ame,'sAb',s.B)
        ce=strands('cerci',np.stack([curve([(sd*.03,0,0),(sd*.045,.12,-.02),(sd*.04,.22,-.05)],8) for sd in (1,-1)]),np.tile(np.linspace(.035,.012,8),(2,1)),s.ch,nseg=8); ce.parent=s.B; s.cerci=ce
    def fill(s,f,wob=0.,t=0.):
        """f 0 empty .. 1 full balloon"""
        V,R=s.surf(s.U,s.TH,f)
        if wob: V=V+(V-s.bc(s.U,f))*(wob*np.sin(t*23+s.U*5+2*np.cos(s.TH)))[...,None]
        ta=np.abs((s.TH+np.pi)%(2*np.pi)-np.pi); _,R0=s.surf(s.U,s.TH,0.); k=R0/np.maximum(R,1e-3); wt,wb=1.55*k**.80,1.05*k**.80; seg=(s.U*7.5)%1.; gap=ss(.0,.05,seg)*ss(1.,1-.16-.24*f,seg)*.999; pl=np.maximum(ss(wt+.10,wt-.06,ta),ss(np.pi-wb-.10,np.pi-wb+.06,ta))*np.clip(gap+(1-f)*.9,0,1); s.bme.vertices.foreach_set('co',V.astype(np.float32).ravel()); fattr(s.bme,pl,'pl'); fattr(s.bme,np.full(pl.size,f**.5 if f>0 else 0),'fl'); s.bme.update()
        R0=s.surf(s.au,0*s.au,0.)[1]; R=s.surf(s.au,0*s.au,f)[1]; k=(R0/np.maximum(R,1e-3))**.80; seg0=np.floor(s.au*7.5); se=(s.au*7.5)%1.; u=np.clip((seg0+se*(1-.24*f))/7.5,0,.99); th=np.where(s.top,s.av*1.55*k,np.pi+s.av*1.05*k); P,_=s.surf(u,th,f); Nn=nrm(P-s.bc(u,f)); T=nrm(s.bc(np.minimum(u+.01,1),f)-s.bc(u,f))+s.ajit; s.ame.vertices.foreach_set('co',scale_geo(P,Nn,T,s.aL,s.aL*.46,s.al).astype(np.float32).ravel()); s.ame.update(); s.tail=s.bc(np.array(1.),f); s.cerci.location=s.tail+np.array([0,-.02,.0]); s.f=f
    def _bristles(s,fur):
        r=s.r; C=[];Q=[]; v=np.linspace(0,1,9)
        for i in range(int(230*fur)):
            hd=i%4==0; d=nrm(np.array([r.normal(0,.8),r.normal(-.1,1),abs(r.normal(0,1))+.1]));
            if hd: d=nrm(d*[1,.5,1]-[0,.25,0]); b0=HC+d*HR; L=r.uniform(.10,.20); g=np.array([0,-.9,.0])
            else: b0=s.thorax(d[None])[0]; L=r.uniform(.16,.38); g=np.array([0,.9,-.1])
            C.append(b0+(d*L*.75)[None]*v[:,None]+g*L*.55*v[:,None]**2); Q.append(.0058*(1-.85*v))
        o=strands('bris',np.array(C),np.array(Q),s.hair,nseg=5); o.parent=s.B
    # ------------------------------------------------ legs: joints in world space, rebuilt every frame
    def legs(s,feet,M=None,knee=1.,fuzz=26):
        """feet: 6 world points (front/mid/hind, right then left of each pair)"""
        M=M or s.B.matrix_world; sc=M.to_scale()[0]; hips=[(-.20,-.34),(.06,-.38),(.30,-.36)]; n=70; u=np.linspace(0,1,n); C=[];R=[];CL=[]; H=[];HR_=[]; up=np.array(M.to_3x3()@Vector((0,0,1)))/sc; r=np.random.default_rng(3); v=np.linspace(0,1,4)
        for i,ft in enumerate(feet):
            k=i//2; sd=1 if i%2==0 else -1; hy,hz=hips[k]; h=np.array(M@Vector((sd*.17,hy,hz))); ft=np.asarray(ft,float); kn=lerp(h,ft,(.36,.34,.33)[k])+up*sc*knee*(.95,1.10,1.15)[k]; an=lerp(h,ft,.74)+up*sc*knee*(.34,.36,.42)[k]; P=[]
            for a,b,m in ((h,kn,20),(kn,an,24),(an,ft,26)): P.append(a+(b-a)*np.linspace(0,1,m)[:,None])
            P=np.concatenate(P)
            for _ in range(2): P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]
            rr=np.interp(u,[0,.05,.15,.27,.30,.45,.60,.64,.8,1],[.055,.070,.062,.040,.048,.036,.034,.030,.022,.015])*sc; C.append(P); R.append(rr); wh=np.zeros(n)
            for c,w in ((.285,.012),(.61,.012),(.69,.022),(.765,.022),(.835,.020),(.90,.018),(.96,.016)): wh=np.maximum(wh,np.abs(u-c)<w)
            CL.append(np.where(wh[:,None]>0,WHITE,DARK*1.2)); T=nrm(np.gradient(P,axis=0))
            for j in range(fuzz*3): q=r.integers(2,n-1); d=nrm(np.cross(T[q],r.normal(0,1,3))); L=r.uniform(.05,.13)*sc*(1.2 if q<48 else .7); H.append(P[q]+((d+T[q]*.9)*L)[None]*v[:,None]); HR_.append(.0042*sc*(1-.8*v))
        o=strands('legs',np.array(C),np.array(R),s.lm,nseg=12); colattr(o.data,np.repeat(np.array(CL).reshape(-1,3),12,0))
        if fuzz: strands('legh',np.array(H),np.array(HR_),s.hair,nseg=4)
FEET=np.array([(1.55,-1.95,0),(-1.62,-1.80,0),(2.45,.35,0),(-2.38,.55,0),(1.75,2.95,0),(-1.85,2.75,0)],float)


T3=2.5
class Skin2:
    """photoreal skin: real relief in the mesh near the middle, fine relief as bump, mottled colour, soft light under the surface, fine hairs. 1 tile = 3 units"""
    def __init__(s,n=640,ext=11.,pw=1.9,amp=.058,tone=(.80,.66,.56),sss=.22,seed=4,c=(0,0)):
        import cv2
        hm=cv2.imread(f'{HERE}/tex/skin_h.png',-1).astype(np.float32)/65535; s.hm=cv2.GaussianBlur(hm,(0,0),3.5,borderType=cv2.BORDER_REFLECT); u=np.linspace(-1,1,n); u=np.sign(u)*(np.abs(u)**pw*.9+np.abs(u)*.1)*ext; s.n=n; s.X,s.Y=np.meshgrid(u+c[0],u+c[1],indexing='ij'); s.ext=ext; s.amp=amp; s.P=np.stack([s.X,s.Y,0*s.X],-1); s.base=.10*fbm(s.P*.42,3)+s.relief(s.X,s.Y)
        i=np.arange(n-1)[:,None]; j=np.arange(n-1)[None]; a=i*n+j; F=np.stack([a,a+n,a+n+1,a+1],-1).reshape(-1,4); s.me=D.meshes.new('sk'); fast_mesh(s.me,s.P.reshape(-1,3),np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); m=D.materials.new('sk2'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; at=t.n('ShaderNodeAttribute',attribute_name='Rest'); mp=t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/T3,-1/T3,1); t.l(at.outputs['Vector'],mp.inputs['Vector']); ti=lambda f,nc: (lambda q:(setattr(q,'image',D.images.load(f'{HERE}/tex/{f}',check_existing=True)),setattr(q.image.colorspace_settings,'name','Non-Color') if nc else None,t.l(mp.outputs[0],q.inputs[0]),q)[-1])(t.n('ShaderNodeTexImage'))
        ci,hi=ti('skin_c.png',0),ti('skin_h.png',1); a=t.n('ShaderNodeAttribute',attribute_name='Col'); m0=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m0.inputs[0].default_value=1; t.l(ci.outputs[0],m0.inputs[6]); t.l(t.ramp(hi.outputs[0],[(.05,(.64,.38,.32)),(.36,(.90,.80,.76)),(.70,(1,1,1))]).outputs[0],m0.inputs[7]); mu=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=1; t.l(m0.outputs[2],mu.inputs[6]); t.l(a.outputs['Color'],mu.inputs[7]); t.l(mu.outputs[2],I['Base Color']); ro=t.ramp(hi.outputs[0],[(.15,(.62,)*3),(.75,(.36,)*3)]).outputs[0]; t.l(ro,I['Roughness']); I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.30,.14); I['Subsurface Scale'].default_value=.07; I['Coat Weight'].default_value=.30; I['Coat Roughness'].default_value=.30; b=t.n('ShaderNodeBump',_Strength=.75,_Distance=.05); t.l(hi.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(b.outputs[0],I['Coat Normal']); t.l(p.outputs[0],t.out.inputs[0]); s.mat=m; s.p=p; s.me.materials.append(m); s.o=link(D.objects.new('sk',s.me)); s.tone=np.array(tone); s.set(); s.colour(); a=s.me.attributes.new('Rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',s.P.astype(np.float32).ravel())
    def relief(s,x,y): N=s.hm.shape[0]; import cv2; q=lambda v:((v/T3)%1.)*N; return s.amp*(cv2.remap(np.pad(s.hm,2,mode='wrap'),(q(x)+1.5).astype(np.float32),(q(y)+1.5).astype(np.float32),cv2.INTER_LINEAR)-.6)
    def height(s,x,y,z0): return z0
    def set(s,f=None,xy=None):
        """f(X,Y,z)->z extra shape (bumps, dents); xy optional sideways push"""
        z=s.base if f is None else f(s.X,s.Y,s.base); X,Y=(s.X,s.Y) if xy is None else xy; s.Z=z; s.me.vertices.foreach_set('co',np.stack([X,Y,z],-1).astype(np.float32).ravel()); s.me.update()
    def colour(s,mul=None): C=np.broadcast_to(s.tone,s.P.shape).copy(); C=C if mul is None else C*mul; colattr(s.me,C.reshape(-1,3))
    def hairs(s,k=170,free=.9,seed=3,L=(.5,1.25),c=(.42,.24,.11),lim=7.5,ymin=-99):
        r=np.random.default_rng(seed); po=np.load(f'{HERE}/tex/pores.npy'); T=np.arange(-6,7)*T3; A=np.concatenate([po*T3/3+[a,b] for a in T for b in T]); A=A[(np.abs(A-[0,0]).max(1)<lim)&(np.hypot(A[:,0],A[:,1])>free)&(A[:,1]>ymin)]; A=A[r.permutation(len(A))[:k]]; v=np.linspace(0,1,12); C=[];Q=[]; ax,ay=s.X[:,0],s.Y[0]
        for x,y in A: z=s.Z[min(np.searchsorted(ax,x),s.n-1),min(np.searchsorted(ay,y),s.n-1)]; l=r.uniform(*L); an=r.normal(.9,.30); C.append(np.stack([x+math.cos(an)*l*.75*v**1.25,y+math.sin(an)*l*.75*v**1.25,z-.03+l*.50*np.sin(v*2.1)],1)); Q.append(.0125*(1-.9*v**1.3))
        m=princ('vel',c,.30,coat=.3,col2=tuple(min(1,q*1.8) for q in c),nscale=2); p=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; p.inputs['Transmission Weight'].default_value=.35; return strands('vel',np.array(C),np.array(Q),m,nseg=6)
def env(name,w=1.,rot=0.,tint=None,ex=0.,sat=None):
    """photographed surroundings (CC0, Poly Haven) as light and blurred background"""
    s=bpy.context.scene; world((1,1,1),w,f'{HERE}/tex/envb_{name}.hdr',rot=rot); nt=s.world.node_tree; bg=[n for n in nt.nodes if n.type=='BACKGROUND'][0]; e=[n for n in nt.nodes if n.type=='TEX_ENVIRONMENT'][0]; o=e.outputs[0]
    if sat: h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; nt.links.new(o,h.inputs['Color']); o=h.outputs[0]
    if tint: mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*tint,1); nt.links.new(o,mx.inputs[6]); o=mx.outputs[2]
    nt.links.new(o,bg.inputs[0]); s.view_settings.exposure=ex


if __name__=='__main__':
    def build(s):
        env('forest',.8,rot=1.0,sat=1.4); light('AREA',(-4,-5,5),300,(1,.86,.66),1.4,look=(0,0,.5)); light('AREA',(5,2,4),300,(.70,.85,1),1.6,look=(0,0,.8)); light('AREA',(1,6,3),420,(1,.72,.45),1.6,look=(0,0,1)); sk=Skin2(); sk.hairs(); v=os.environ.get('V','0'); m=Mosq(); m.B.location=(0,.35,1.55); m.B.rotation_euler=(.14,0,0); bpy.context.view_layer.update(); m.fill(float(os.environ.get('FILL','0'))); m.mouth(float(os.environ.get('BEND','0'))); c=cam(38 if v=='0' else 52,float(os.environ.get('FS','2.2')))
        cp,lk={'0':((3.4,-5.2,2.3),(0,-.1,1.1)),'1':((.9,-4.6,1.35),(0,-1.0,1.25)),'2':((3.9,3.6,4.4),(0,.7,1.3))}[v]
        for f in range(-1,3): key(c,f,cp,lk,up=(0,0,1)); m.wing(f,0,0)
        c.data.dof.focus_distance=float(np.linalg.norm(np.array(cp)-np.array(m.B.matrix_world@Vector((0,-.95,-.05) if v!='2' else (.2,.6,.1)))))
        def upd(f): m.legs(FEET+[0,.35,0.])
        return upd
    run('mosq',build)
