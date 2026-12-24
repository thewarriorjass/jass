"""Sculpted lower face with a real, hollow nose. Face looks along -Y, up is +Z, nose is about 2 units wide."""
from w import *
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r): q=(P-np.asarray(c))/np.asarray(r); k0=np.linalg.norm(q,axis=-1); k1=np.linalg.norm(q/np.asarray(r),axis=-1)+1e-9; return k0*(k0-1)/k1
def sdf(P,flare=0.,open_=0.,puff=0.,pinch=0.,solid=False):
    X=P.copy(); X[...,0]=np.abs(X[...,0]); f=1+.16*flare-.30*pinch
    face=ell(P,(0,4.3,1.0),(4.5,4.2,7.2)); d=face
    cheek=ell(X,(2.35,1.35-.35*puff,-.2-.8*puff),(1.55+.2*puff,1.25+.25*puff,1.5)); d=smin(d,cheek,.7)
    muz=ell(P,(0,.55,-1.75),(1.75,1.0,1.25)); d=smin(d,muz,.5)
    br=sdf_capsule(P,(0,.35,3.4),(0,-.86,.50),.62,.60); d=smin(d,br,.75)
    tip=ell(P,(0,-1.02,.12),(.70,.60,.54)); d=smin(d,tip,.40)
    al=ell(X,(.78*f,-.30,-.05),(.44,.70,.54)); d=smin(d,al,.26)
    if flare>.2: d=smin(d,sdf_capsule(X,(.10,-.42,.34),(.74*f,-.16,.20),.46,.40)+.45*(1-min(flare,1.2)/1.2),.24)   # tissue between bridge and wing, so a wide flare never opens a gap
    col=sdf_capsule(P,(0,-1.02,-.24),(0,.02,-.52),.22,.24); d=smin(d,col,.16)
    # philtrum groove
    g=np.exp(-(P[...,0]/.17)**2)*np.clip(1-np.abs(P[...,2]+1.02)/.55,0,1)*np.clip(-P[...,1]+.6,0,1); d=d+.07*g
    # lips
    zc=-1.86+.10*np.cos(np.clip(P[...,0]*3.2,-3.1,3.1)); ul=ell(np.stack([P[...,0],P[...,1],P[...,2]-(zc+1.86)],-1),(0,-.18-.0*open_,-1.80+.10*open_),(1.05,.36,.20)); ll=ell(P,(0,-.13,-2.26-.55*open_),(.92,.38,.25)); d=smin(d,smin(ul,ll,.03),.09)
    seam=ell(P,(0,-.42,-2.02-.25*open_),(1.05,.5,.035+.36*open_)); d=smax(d,-seam,.06)
    # nostrils: slanted oval canals
    if solid: return d
    q=X.copy(); ang=.38; dx,dy=q[...,0]-.415*f,q[...,1]+.50; q0=dx*np.cos(ang)+dy*np.sin(ang); q1=-dx*np.sin(ang)+dy*np.cos(ang); up=np.clip(P[...,2]+.6,0,4); Q=np.stack([q0+.10*up,(q1-.16*up)*.62,P[...,2]],-1)
    ca=sdf_capsule(Q,(0,0,-1.1),(0,0,.80-.95*pinch),(.255*f-.17*pinch),(.13-.10*pinch)); ca=np.maximum(ca,d+.10-4*(ss(.06,-.20,P[...,2]) if flare>.2 else ss(-.22,-.50,P[...,2]))) if (flare>0 or pinch>0) else ca; d=smax(d,-ca,.07)
    crease=np.sqrt((X[...,0]-1.16*f)**2+(P[...,1]-.12)**2+((P[...,2]+.05)*.6)**2); d=d+.05*np.exp(-(crease/.20)**2)
    ch=ell(P,(0,.75,-3.75),(1.45,1.15,1.0)); d=smin(d,ch,.8); nk=sdf_capsule(P,(0,3.6,-4.2),(0,4.2,-9),2.3,2.4); d=smin(d,nk,.6); k=np.abs(d)<.16; Q=P[k]; d[k]+=.012*fbm(Q*3.1,3)+.004*noise(Q*17); return d
def colour(V,N,tone,ds=None,wide=1.):
    X=np.abs(V[:,0]); n=fbm(V*2.2,4); base=np.array(tone)*(1+.10*n[:,None]); rosy=np.exp(-((X-2.2)/1.0)**2-((V[:,2]+.1)/1.1)**2)*.55+np.exp(-(X/.55)**2-((V[:,1]+1.6)/.45)**2)*.55+np.exp(-((X-.85)/.35)**2-((V[:,2]+.1)/.4)**2)*.40
    c=base*(1-rosy[:,None]*np.array([.02,.42,.38])); lip=np.clip(1-np.abs(ell(V,(0,-.15,-2.02),(1.05,.62,.42)))/.07,0,1)*0+ss(.05,-.06,ell(V,(0,-.2,-2.02),(1.08,.52,.44))); c=c*(1-lip[:,None])+np.array([.62,.13,.12])*(.9+.3*n[:,None])*lip[:,None]
    Xn=X/wide; r=np.hypot((Xn-.40),(V[:,1]+.45)*.62)/(1+.35*max(0,wide-1)); ins=ss(.36,.20,r)*ss(-.72,-.30,V[:,2])*ss(1.0,.85,V[:,2])*ss(.02,.10,V[:,1]*0+np.where(np.abs(np.hypot((Xn-.415+.152*np.clip(V[:,2]+.6,0,4))*1.,(V[:,1]+.50-.112*np.clip(V[:,2]+.6,0,4))*.62))<.42,.2,0)); ins=ins if ds is None else np.maximum(ins*ss(-.02,-.09,ds),ss(-.035,-.085,ds)*ss(-.42,-.12,V[:,2])*ss(1.5,1.2,X)*ss(1.1,.7,V[:,1])); c=c*(1-ins[:,None])+np.array([.62,.07,.055])*(1+.3*n[:,None])*ins[:,None]
    bl=fbm(V*np.array([5.,5.,5.]),3,seed=3); c=c*(1+np.array([.03,.16,.15])*(bl*(1-ins)*(1-lip))[:,None]); cap=np.abs(fbm(V*3.3,3,seed=5)); c=c*(1-(ss(.045,.0,cap)*.28*np.exp(-((X-.85)/.5)**2-((V[:,2]+.05)/.55)**2)*(1-ins))[:,None]*np.array([.1,1.,.9])); return np.clip(c,0,1)
def skin(name='skin',sss=.35):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); a=t.n('ShaderNodeAttribute',attribute_name='Col'); tc=t.n('ShaderNodeTexCoord'); t.l(a.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.38; p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(1,.32,.16); p.inputs['Subsurface Scale'].default_value=.10; p.inputs['Coat Weight'].default_value=.22; p.inputs['Coat Roughness'].default_value=.28
    v=t.n('ShaderNodeTexVoronoi',_Scale=26.); t.l(tc.outputs['Object'],v.inputs['Vector']); pore=t.ramp(v.outputs['Distance'],[(0,(0,0,0)),(.22,(1,1,1))]).outputs[0]; n=t.n('ShaderNodeTexNoise',_Scale=34.,_Detail=5.); t.l(tc.outputs['Object'],n.inputs['Vector']); h=t.math('ADD',t.math('MULTIPLY',pore,.55),t.math('MULTIPLY',n.outputs[0],.8)); b=t.n('ShaderNodeBump',_Strength=.7,_Distance=.03); t.l(h,b.inputs['Height']); t.l(b.outputs[0],p.inputs['Normal']); t.l(b.outputs[0],p.inputs['Coat Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def make(tone=(.80,.41,.26),flare=0.,open_=0.,puff=0.,pinch=0.,flush=0.,box=None,cache=None,res=.045,name='face',mat=None,hairs=True,seed=1):
    V,F=polygonize(lambda P:sdf(P,flare,open_,puff,pinch),*(box or ((-4.7,-2.0,-7.6),(4.7,4.4,6.2))),res) if cache is None or not os.path.exists(cache) else (np.load(cache)['V'],np.load(cache)['F']); V=np.asarray(V)
    if cache and not os.path.exists(cache): np.savez(f'{cache}.{os.getpid()}.npz',V=V,F=F); os.replace(f'{cache}.{os.getpid()}.npz',cache)
    me=D.meshes.new(name); fast_mesh(me,V,F); me.materials.append(mat or skin(name+'_skin')); c=colour(V,None,tone,sdf(V,flare,open_,puff,pinch,solid=True),1+.16*flare); c=c*(1-flush*np.array([.0,.45,.42])); at=me.attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel()); o=link(D.objects.new(name,me))
    if hairs:
        r=np.random.default_rng(seed); n=150; C=[]; R=[]
        for i in range(n):
            sd=-1 if i%2 else 1; a=r.uniform(0,6.28); z0=r.uniform(-.42,.35); ang=.38; q0,q1=.255*np.cos(a),.255*np.sin(a)/.62; up=max(z0+.6,0); q0-=.10*up; q1+=.16*up; x=q0*np.cos(ang)-q1*np.sin(ang)+.415*(1+.16*flare); y=q0*np.sin(ang)+q1*np.cos(ang)-.50; cx,cy=.415*(1+.16*flare)-.152*up,-.50+.112*up; u=np.linspace(0,1,8); L=r.uniform(.14,.34); dx,dy=cx-x,cy-y; dn=np.hypot(dx,dy)+1e-6
            C.append(np.stack([sd*(x+dx/dn*L*u*.8),y+dy/dn*L*u*.8,z0-L*u**1.7*.75],-1)); R.append(.0085*(1-.85*u**1.4))
        ho=strands(name+'_h',np.array(C),np.array(R),princ(name+'_hair',(.03,.014,.008),.3,coat=.4),nseg=5); ho.parent=o
    return o
if __name__=='__main__':
    def build(s):
        world((1,1,1),.55,f'{HERE}/tex/garden.hdr',rot=0); v=int(os.environ.get('V','0')); make(open_=.0 if v<2 else .6,flare=0 if v<2 else 1)
        light('AREA',(-4,-6,4),700,(1,.80,.56),2.5,look=(0,0,0)); light('AREA',(5,-3,-3),260,(.45,.70,1),3,look=(0,0,0)); light('POINT',(.42,-.2,.9),6,(1,.10,.06),.1); light('POINT',(-.42,-.2,.9),6,(1,.10,.06),.1)
        c=cam([30,26,30][v],None); key(c,0,[(0,-7.2,-3.4),(.5,-2.6,-2.7),(2.6,-6,-2.6)][v],look=[(0,0,-.35),(.42,-.5,-.3),(0,-.3,-.7)][v])
    run('nose',build)
