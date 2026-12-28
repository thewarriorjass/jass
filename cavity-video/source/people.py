"""The four suspects in the elevator. Sculpted heads (no cartoon eyes: mirrored sunglasses), each with own hair, glasses, clothes, voice in the body language.
Person(kind).put(frame, loc, eul, scale, smile=, puff=, flush=, green=, state='shut'|'open', blown=)"""
from cells import *
import nose,head2
from q1 import group
SC0=np.array([0,4.3,1.]); SR0=np.array([4.62,4.36,7.35])
def scalp(az,el,k=1.): return SC0+SR0*k*np.stack([np.cos(el)*np.sin(az),-np.cos(el)*np.cos(az),np.sin(el)],-1)
KIND=dict(
 teen=dict(tone=(.80,.41,.26),shirt=((1.,.62,.02),(1.,.30,.02)),lens=((1.,.42,.05),(.95,.12,.18),(.42,.10,.75),(.05,.30,.95)),shape='square',w=1.,j=0.),
 boss=dict(tone=(.36,.165,.085),shirt=((.02,.045,.16),(.03,.06,.2)),lens=((1.,.75,.25),(.85,.45,.10),(.30,.16,.05),(.06,.04,.03)),shape='avi',w=1.05,j=.35),
 curl=dict(tone=(.90,.52,.38),shirt=((.02,.62,.62),(.01,.4,.5)),lens=((1.,.62,.80),(1.,.18,.55),(.60,.05,.55),(.20,.05,.55)),shape='round',w=.97,j=-.1),
 gran=dict(tone=(.86,.50,.40),shirt=((.62,.26,.78),(.45,.15,.62)),lens=((.55,1.,.95),(.10,.80,.85),(.05,.40,.80),(.10,.12,.55)),shape='cat',w=.97,j=-.2))
def outline(shape,n=64):
    a=np.linspace(0,2*np.pi,n,endpoint=False); c,s=np.cos(a),np.sin(a); se=lambda q,e: np.sign(q)*np.abs(q)**e
    if shape=='square': return head2.outline(n)
    if shape=='avi': x=1.98+1.46*se(c,.72); z=2.52+1.12*se(s,.74); z-=.42*np.clip(-s,0,1)*(1-.5*np.abs(c)); x+=np.clip(-s,0,1)*(-.30*c-.10); return x,z
    if shape=='round': return 1.95+1.42*c,2.55+1.42*s
    x=1.98+1.50*se(c,.80); z=2.55+.92*se(s,.80); k=np.clip(c,0,1)**2*np.clip(s+.35,0,1); return x+.62*k,z+.95*k          # cat eyes
def glasses(name,shape,cols,frame):
    m=D.materials.new('lens'+name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; I['Metallic'].default_value=1.; I['Roughness'].default_value=.035; I['Coat Weight'].default_value=1.; I['Coat Roughness'].default_value=.02; g=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(g.outputs['Object'],sx.inputs[0]); u=t.math('ADD',t.math('MULTIPLY',t.math('SUBTRACT',sx.outputs[2],1.4),.40),t.math('MULTIPLY',sx.outputs[0],.03)); t.l(t.ramp(u,list(zip((0.,.35,.70,1.),cols))).outputs[0],I['Base Color']); t.l(p.outputs[0],t.out.inputs[0])
    fm=princ('frame'+name,*frame); V=[];F=[]; x0,z0=outline(shape); k=9; n=len(x0); xc,zc=float(x0.mean()),float(z0.mean())
    for sd in (1,-1):
        b=len(V)
        for j in range(k): r=1-j/k; V+=[(sd*(xc+(x-xc)*r),float(head2.lens_y(xc+(x-xc)*r,zc+(z-zc)*r)),zc+(z-zc)*r) for x,z in zip(x0,z0)]
        V.append((sd*xc,float(head2.lens_y(xc,zc)),zc))
        for j in range(k-1):
            for i in range(n): q=(b+j*n+i,b+j*n+(i+1)%n,b+(j+1)*n+(i+1)%n,b+(j+1)*n+i); F.append(q if sd<0 else q[::-1])
        for i in range(n): q=(b+(k-1)*n+i,b+(k-1)*n+(i+1)%n,b+k*n); F.append(q if sd<0 else q[::-1])
    me=D.meshes.new('lens'+name); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); link(D.objects.new('lens'+name,me)); C=[];R=[]; th=.085 if shape=='avi' else .15 if shape=='cat' else .12
    for sd in (1,-1): x,z=np.r_[x0,x0[:2]],np.r_[z0,z0[:2]]; C.append(np.stack([sd*x,head2.lens_y(x,z)+.02,z],-1)); R.append(np.full(len(x),th))
    strands('rim'+name,np.array(C),np.array(R),fm,nseg=12); u=np.linspace(0,1,14); C=[np.stack([(-.62+1.24*u),-.70-.22*np.sin(np.pi*u),2.85+.10*np.sin(np.pi*u)],-1)]
    for sd in (1,-1): C.append(np.stack([sd*(3.25+1.05*np.minimum(1,u*2.2)**.8),.35+4.1*u,3.0-.75*u-.35*np.maximum(0,u-.8)*5],-1))
    strands('bar'+name,np.array(C),np.full((3,14),.12),fm,nseg=12)
def h_teen(b=0.,n=3600,seed=4):
    """bowl cut; b=1 blown straight up"""
    r=np.random.default_rng(seed); u=np.linspace(0,1,9); C=[];R=[]; lock=r.normal(0,1,(90,3))
    for i in range(n):
        a=r.uniform(-1.75,1.75); th=r.uniform(.05,.75) if abs(a)<1.0 else r.uniform(.15,1.15); L=lock[int((a+1.75)/3.5*89.9)]; el=np.linspace(1.35-th*.2,(.52 if abs(a)<.95 else -.12-.35*min(1,(abs(a)-.95)/.3))+.10*L[0]+r.normal(0,.05),9); az=a+(.10*L[1]+.16)*u**1.5+r.normal(0,.02); P=scalp(az,el)-SC0; P=SC0+P*(1+.03*np.sin(u*3+L[2])+r.uniform(0,.05)+.05*u*(1+.3*L[2]))[:,None]
        if b: p0=scalp(a*.95,1.25-th*.75); d=nrm(np.array([[p0[0]*.30+L[0]*1.0,.9+L[1]*.6,5.2]]))[0]; ln=r.uniform(2.4,4.4); P=p0+d*(u*ln)[:,None]+np.array([1.,.3,0])*(np.sin(u*5+L[2])*.22*u)[:,None]
        C.append(P); R.append(.026*(1-.75*u**2)*r.uniform(.7,1.2))
    return strands('hteen%d'%bool(b),np.array(C),np.array(R),D.materials.get('hairteen') or princ('hairteen',(.055,.020,.008),.30,coat=.35,spec=.6),nseg=4)
def h_boss(b=0.,n=5200,seed=5):
    r=np.random.default_rng(seed); u=np.linspace(0,1,6); C=[];R=[]
    while len(C)<n:
        a=r.uniform(-3.1,3.1); e=r.uniform(-.2,1.5); lim=.66+.07*math.cos(a*3) if abs(a)<.86 else .66-.80*float(ss(.86,1.05,abs(a)))
        if e<lim: continue
        p=scalp(a,e,1.0); nn=nrm((p-SC0)/SR0[None])[0]; d=nn*.35+np.array([.85,.15,.25]) if e>.55 else nn*.25+np.array([.0,.55,-.55]); L=r.uniform(.5,.95) if e>.55 else r.uniform(.22,.40)
        if b: d=nn*.7+np.array([0,.2,1.1]); L=r.uniform(.9,1.9)
        d=d/np.linalg.norm(d)+r.normal(0,.10,3); C.append(p+d*(u*L)[:,None]+nn*(.12*np.sin(u*3))[:,None]); R.append(.030*(1-.7*u**2)*r.uniform(.7,1.2))
    return strands('hboss%d'%bool(b),np.array(C),np.array(R),D.materials.get('hairboss') or princ('hairboss',(.012,.008,.007),.34,coat=.4,spec=.6),nseg=4)
def h_curl(name,mat,n=1500,seed=6,ln=(1.4,2.9),cr=.27,tw=3.,b=0.,front=.70,rad=.055,side=-.55):
    r=np.random.default_rng(seed); u=np.linspace(0,1,24); C=[];R=[]
    while len(C)<n:
        a=r.uniform(-3.14,3.14); e=math.asin(r.uniform(-.6,1.)); 
        if e<front+(side-front)*float(ss(.72,1.22,abs(a))): continue
        p=scalp(a,e,.985); nn=nrm(((p-SC0)/SR0)[None])[0]; L=r.uniform(*ln)*(1.35 if b else 1); d=nn+r.normal(0,.22,3)+(np.array([0,.4,1.3]) if b else np.array([0,0,-.10])); d/=np.linalg.norm(d); x=np.cross(d,[.3,.9,.2]); x/=np.linalg.norm(x); y=np.cross(d,x); ph=r.uniform(0,6.28); w=6.283*tw*r.uniform(.8,1.25)*(.55 if b else 1); q=cr*np.minimum(1,u*4)*(1+.3*u)*(.7 if b else 1)
        C.append(p+d*(u*L)[:,None]+x*(np.cos(ph+w*u)*q)[:,None]+y*(np.sin(ph+w*u)*q)[:,None]+np.array([0,0,-1.])*(.5*u*u*(0 if b else 1)*(ln[1]/3))[:,None]); R.append(rad*(1-.55*u**3)*r.uniform(.8,1.2))
    return strands(name+str(int(bool(b))),np.array(C),np.array(R),mat,nseg=5)
def tone_nodes(m):
    """red (holding on) and green (smelling it) dials inside the skin material"""
    nt=m.node_tree; p=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; src=p.inputs['Base Color'].links[0].from_socket; O=[]
    for c in ((1.05,.36,.28),(.62,1.05,.40)):
        v=nt.nodes.new('ShaderNodeValue'); v.outputs[0].default_value=0; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; nt.links.new(v.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*c,1); src=mx.outputs[2]; O.append(v)
    nt.links.new(src,p.inputs['Base Color']); return O
BOX=((-5.4,-2.0,-7.6),(5.4,5.6,6.6))
def warp(V,k):
    """same skull, four different people"""
    X=V.copy(); z=X[:,2]; low=ss(-.5,-3.6,z)*ss(-7.0,-5.5,z); X[:,0]*=k['w']*(1+.12*k['j']*low); X[:,2]-=.35*max(k['j'],0)*ss(-2.6,-4.,z)*ss(-7.5,-5.5,z); return X
def torso(name,col,col2,tone,wide=1.,coat=0.,bump=.35,bscale=3.):
    a=np.linspace(0,1,20); ph=np.linspace(0,2*np.pi,72,endpoint=False); z=-6.60-2.9*a; k=(1+.02*a+.10*a**4)[:,None]; NV=np.stack([2.285*np.cos(ph)*k,4.83+.25*a[:,None]+2.315*np.sin(ph)*k,z[:,None]+0*ph],-1).reshape(-1,3); i=np.arange(20*72).reshape(20,72); p_,q_=i[:-1],i[1:]; F=np.stack([p_,q_,np.roll(q_,-1,1),np.roll(p_,-1,1)],-1).reshape(-1,4); me=D.meshes.new('neck'); fast_mesh(me,NV,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); nm=nose.skin('neckm'+name); me.materials.append(nm); colattr(me,nose.colour(NV,None,tone)); link(D.objects.new('neck',me))
    t=princ('tee'+name,col,.75,bump=bump,bscale=bscale,coat=coat); o=ico('tee'+name,t,5); V=nrm(np.array([v.co for v in o.vertices])); P=np.sign(V)*np.abs(V)**.80*np.array([8.6*wide,3.9,9.5]); P[:,2]-=.055*P[:,0]**2*ss(-1.,6.,P[:,2]); P=P+(.07*fbm(P*.45,3))[:,None]*V; P+=np.array([0,5.1,-17.7]); o.vertices.foreach_set('co',P.astype(np.float32).ravel()); o.update(); inst(o,'tee'); u=np.linspace(0,1,14)
    strands('arm'+name,np.stack([np.stack([sd*(6.9*wide+1.5*np.sin(u*1.7)),5.1-1.0*u,-11.7-13*u],-1) for sd in (1,-1)]),np.tile(2.15*np.sqrt(np.clip(1-(1-np.minimum(1,u*5))**2,0.04,1)),(2,1)),t,nseg=26); return nm,t
def front(x,z,wide=1.):
    x=np.asarray(x,float); z1=np.asarray(z,float)+17.7; z=z1
    for _ in range(12): z=z1+.055*x**2*ss(-1.,6.,z)
    return 5.1-3.9*np.clip(1-np.abs(np.asarray(x)/(8.6*wide))**2.5-np.abs(z/9.5)**2.5,.001,1)**.4
def patch(name,mat,L,R,z,lift=.10,wide=1.):
    """a strip of cloth on the chest: left and right edge x for every height z"""
    L,R,z=(np.asarray(q,float) for q in (L,R,z)); zz=np.linspace(z[0],z[-1],40); o=np.argsort(z); l=np.interp(zz,z[o],L[o]); r=np.interp(zz,z[o],R[o]); u=np.linspace(0,1,12); X=l[:,None]*(1-u)+r[:,None]*u; Z=np.repeat(zz[:,None],12,1); Y=front(X,Z,wide)-.05-lift*np.sin(np.pi*np.clip(u*.94+.03,0,1))**.4; i=np.arange(480).reshape(40,12); a,b=i[:-1,:-1],i[1:,:-1]; F=np.stack([a,b,b+1,a+1],-1).reshape(-1,4); me=D.meshes.new(name); fast_mesh(me,np.stack([X,Y,Z],-1).reshape(-1,3),np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); me.materials.append(mat); return link(D.objects.new(name,me))
def clothes(kind,k):
    t=k['tone']
    if kind=='teen': n=torso(kind,*k['shirt'],t); b=np.linspace(0,2*np.pi,80); strands('colteen',np.stack([2.62*np.cos(b),5.05+2.62*np.sin(b),-8.55+.50*np.sin(b)],1)[None],np.full((1,80),.26),princ('col2',k['shirt'][1],.7),nseg=14); pr=princ('print',(.02,.12,.75),.6); [patch('stripe',pr,(-5.6+.0*z_,)*2,(5.6,)*2,(z_,z_-1.0),.06) for z_ in (-14.2,-16.2)]; return n
    if kind=='boss':
        n=torso(kind,*k['shirt'],t,1.10,bump=.15,bscale=22); w=princ('shirtw',(.92,.92,.95),.6); rd=princ('tie',(.86,.01,.02),.35,coat=.3,bump=.2,bscale=30); patch('sh',w,(-2.3,-1.9,-.05),(2.3,1.9,.05),(-9.2,-12.,-19.),.07,1.1); patch('tie',rd,(-.45,-.62,-.95,-1.05,-.05),(.45,.62,.95,1.05,.05),(-9.7,-10.6,-14.,-17.4,-18.8),.24,1.1); la=princ('lapel',(.012,.028,.11),.45); u=np.linspace(0,1,2)
        for sd in (1,-1): A=(2.3,3.6,3.3,.9,.05); B=(3.3,5.2,3.0,2.2,.6); q=(A,B) if sd>0 else ([-x for x in B],[-x for x in A]); patch('lap',la,*q,(-9.0,-11.6,-12.0,-16.8,-19.2),.17,1.1)
        b=np.linspace(0,2*np.pi,80); strands('colboss',np.stack([2.55*np.cos(b),4.95+2.55*np.sin(b),-8.75+.55*np.sin(b)],1)[None],np.full((1,80),.36),w,nseg=14); return n
    if kind=='curl':
        n=torso(kind,*k['shirt'],t,.92,coat=.8,bump=.1); y=princ('dots',(1.,.85,.05),.4); r=np.random.default_rng(3); P=[]; 
        for _ in range(1500):
            x,z=r.uniform(-6.3,6.3),r.uniform(-24,-10.2); 
            if all((x-a)**2+(z-b)**2>2.4 for a,b in P) and front(x,z,.92)<4.2: P.append((x,z))
        d=ico('dot',y,3); [ (lambda o:(setattr(o,'location',(x,float(front(x,z,.92))+.18,z)),setattr(o,'scale',(.52,.30,.52))))(inst(d,'dot')) for x,z in P]; gd=princ('hoop',(1.,.62,.12),.12,metallic=1.); b=np.linspace(0,2*np.pi,60); strands('hoops',np.stack([np.stack([sd*4.75+0*b,4.0+1.25*np.sin(b),-1.75+1.25*np.cos(b)],1) for sd in (1,-1)]),np.full((2,60),.13),gd,nseg=12); return n
    n=torso(kind,*k['shirt'],t,.92,bump=.9,bscale=9.); w=princ('blouse',(.95,.90,.92),.6); patch('bl',w,(-2.0,-1.9,-.7,-.7),(2.0,1.9,.7,.7),(-9.0,-11.5,-15.5,-24.),.06,.92); pe=princ('pearl',(.96,.90,.86),.14,coat=1,sss=.4,rim=(1,.7,.9),rim_s=.3); d=ico('pearl',pe,3); b=np.linspace(0,2*np.pi,34,endpoint=False)
    for q in b: o=inst(d,'pearl'); o.location=(3.05*math.cos(q),4.75+2.75*math.sin(q),-9.05+.75*math.sin(q)-.35*(math.sin(q)<0)*abs(math.sin(q))); o.scale=(.31,)*3
    for z_ in (-12.6,-15.2,-17.8): o=inst(d,'button'); o.location=(1.15,float(front(1.15,z_,.92))-.10,z_); o.scale=(.36,.16,.36)
    return n
class Person:
    def __init__(s,kind,res=.07,opened=True,blown=True,q=1.):
        k=KIND[kind]; s.kind=kind; pre=set(D.objects); s.g=link(D.objects.new('P_'+kind,None)); s.hd=link(D.objects.new('H_'+kind,None)); s.hd.parent=s.g; s.gl=link(D.objects.new('G_'+kind,None)); s.gl.parent=s.hd
        def tag(fn,par):
            a=set(D.objects); fn(); n=[o for o in D.objects if o not in a]
            for o in n:
                if o.parent is None: o.parent=par
            return n
        s.bd=link(D.objects.new('B_'+kind,None)); s.bd.parent=s.g; s.bd.location=(0,.2,1.7); s.body=tag(lambda:setattr(s,'cl',clothes(kind,k)),s.bd)
        def fc():
            o=nose.make(tone=k['tone'],res=res,name='f'+kind,cache=f'{HERE}/tex/p_shut_{res}.npz',box=BOX,hairs=False); me=o.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=warp(V.reshape(-1,3).astype(float),k); fr=ss(3.2,1.4,V[:,1]); x,y,z=V.T; ax=np.abs(x); sx=np.sign(x)
            if kind=='gran': V[:,1]+=fr*(.050*np.sin(z*9+2.*np.sin(ax*1.3))*np.exp(-((ax-2.3)/1.0)**2-((z+.8)/1.6)**2)+.045*np.sin(z*10)*ss(3.5,4.2,z)*ss(5.6,4.8,z)); V[:,1]+=.10*np.exp(-((ax-1.25-.22*(z+1.6)*-1)/.10)**2)*ss(-.3,-.9,z)*ss(-3.0,-2.4,z)*fr
            me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update(); o.shape_key_add(name='Basis')
            def key_(n,dV): kb=o.shape_key_add(name=n); kb.data.foreach_set('co',(V+dV).astype(np.float32).ravel()); return kb
            c=np.exp(-((ax-.98)/.50)**2-((z+2.0)/.42)**2)*fr; ck=np.exp(-((ax-1.95)/.75)**2-((z+.75)/.75)**2)*fr; s.sm=key_('smile',np.stack([sx*(.34*c+.10*ck),.16*c-.24*ck,.52*c+.20*ck],1)); s.fw=key_('frown',np.stack([-sx*.05*c,-.02*c,-.34*c],1)); pc=np.exp(-(np.abs((ax-2.05)/1.35)**2.4)-(np.abs((z+1.75)/1.55)**2.4))*fr; lp=np.exp(-(x/.85)**2-((z+2.02)/.60)**2)*fr; s.pf=key_('puff',np.stack([sx*.85*pc-.26*x*lp,-.80*pc*(1-.5*lp)-.20*lp,.0*pc],1)); s.fv=V.copy(); s.red,s.grn=tone_nodes(me.materials[0]); s.nred,s.ngrn=tone_nodes(s.cl[0])
        s.shut=tag(fc,s.hd); s.opn=[]
        if opened: s.opn=tag(lambda:s.open_(k,res),s.hd)
        fr=dict(square=((.012,.012,.014),.16,.8),avi=((.95,.68,.22),.14,.0),round=((.98,.94,.90),.2,1.),cat=((.90,.02,.14),.12,1.))[k['shape']]; tag(lambda:glasses(kind,k['shape'],k['lens'],fr),s.gl)
        if k['shape']=='avi': D.materials['frame'+kind].node_tree.nodes['Principled BSDF' if 'Principled BSDF' in D.materials['frame'+kind].node_tree.nodes else [n.name for n in D.materials['frame'+kind].node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]].inputs['Metallic'].default_value=1.
        H=dict(teen=lambda b:h_teen(b,int(3600*q)),boss=lambda b:h_boss(b,int(5200*q)),curl=lambda b:h_curl('hcurl',D.materials.get('haircurl') or princ('haircurl',(.62,.085,.012),.36,coat=.35,spec=.6),int(3600*q),b=b,front=.50,rad=.075,ln=(1.3,2.7)),gran=lambda b:h_curl('hgran',D.materials.get('hairgran') or princ('hairgran',(.80,.76,.86),.42,coat=.25,spec=.5,sss=.2),int(4200*q),7,(.55,1.15),.24,2.2,b,.56,.062,-.38),dent=lambda b:h_teen(b,40))[kind]
        s.h0=tag(lambda:H(0),s.hd); s.h1=tag(lambda:H(1),s.hd) if blown else []
        if kind=='boss': s.shut+=tag(lambda:s.stache(s.shut[0],'st0'),s.hd); s.opn+=tag(lambda:s.stache(s.opn[0],'st1'),s.hd) if s.opn else []
        s.sw=tag(s.sweat,s.hd); s.all=[o for o in D.objects if o not in pre]
    def sweat(s,n=26):
        m=D.materials.get('sweat') or glassy('sweat',(.9,.97,1.),body=.10,mixc=(.75,.92,1.)); d=D.meshes.get('sweatd') or ico('sweatd',m,3); r=np.random.default_rng(len(s.kind)*7+ord(s.kind[0])); V=s.fv; s.swp=[]
        for i in range(n):
            x=r.uniform(-3.4,3.4); z=r.uniform(4.0,5.0) if i%3 else r.uniform(-2.6,.6); x=x if z>1 else math.copysign(r.uniform(2.3,3.5),x); k=(np.abs(V[:,0]-x)<.14)&(np.abs(V[:,2]-z)<.14)
            if not k.any(): continue
            y=V[k,1].min(); o=inst(d,'sweat'); q=r.uniform(.07,.19); o.location=(x,y-.02,z); o.scale=(q*.8,q*.7,q*1.25)
    def stache(s,face,name,n=2600):
        """a proud handlebar moustache: two thick swooshes with curled tips, always outside the cheeks (also when they are puffed)"""
        me=face.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float)
        if name=='st0': d=np.empty(len(V)*3,np.float32); s.pf.data.foreach_get('co',d); d=d.reshape(-1,3); V=np.concatenate([V,d])
        from scipy.spatial import cKDTree
        f=V[(V[:,1]<2.6)&(np.abs(V[:,0])<3.6)&(V[:,2]<.4)&(V[:,2]>-2.6)]; T=cKDTree(f[:,[0,2]]); r=np.random.default_rng(2); u=np.linspace(0,1,22); X=.05+2.55*u; Z=-1.28-.62*np.sin(u*2.6)**1.0*(1-.25*u)+.95*ss(.55,1.,u)**1.3; dd,i=T.query(np.c_[X,Z],k=14); Y=f[i][...,1].min(1)-.20; Y=np.minimum(Y,np.convolve(np.pad(Y,3,'edge'),np.ones(7)/7,'valid')); W=.30*np.sin(np.pi*np.clip(u*.86+.12,0,1))**.7*(1-.55*u); C=[]
        for k in range(n):
            sd=(-1)**k; a=r.uniform(0,6.28); q=math.sqrt(r.random()); u0=r.uniform(0,.55); L=r.uniform(.30,.55); w=np.clip(np.linspace(u0,min(1,u0+L),9),0,1); I_=lambda A: np.interp(w,u,A); wd=I_(W); C.append(np.stack([sd*(I_(X)+.03*r.normal()),I_(Y)-.5*wd*np.clip(np.cos(a)*q+.3,-.2,1.3),I_(Z)+wd*np.sin(a)*q],1))
        strands('mou'+name,np.array(C),.030*(1-.6*np.linspace(0,1,9)**2)*np.ones((len(C),1)),D.materials.get('hairboss') or princ('hairboss',(.012,.008,.007),.34,coat=.4,spec=.6),nseg=4)
    def open_(s,k,res):
        kd=s.kind; f2=nose.make(tone=k['tone'],flare=1.0,open_=2.0,puff=.1,flush=.10,res=res,box=BOX,cache=f'{HERE}/tex/p_open_{res}.npz',hairs=False,name='fO'+kd); me=f2.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); cav=ss(.10,-.02,nose.ell(V,(0,.35,-2.62),(1.02,1.9,.98)))*ss(-.42,-.18,V[:,1])*(V[:,1]<2.6); C_=np.empty(len(V)*4,np.float32); at=me.attributes['Col'].data; at.foreach_get('color',C_); C_=C_.reshape(-1,4); C_[:,:3]=C_[:,:3]*(1-cav[:,None])+np.array([.16,.008,.016])*cav[:,None]; at.foreach_set('color',C_.ravel()); me.vertices.foreach_set('co',warp(V,k).astype(np.float32).ravel()); me.update(); s.red2,s.grn2=tone_nodes(me.materials[0])
        mo=inst(ico('mouthO'+kd,princ('moO'+kd,(.20,.012,.02),.4,coat=.5),4)); mo.location=(0,3.2,-2.55); mo.scale=(1.12,.62,1.15); ti=inst(ico('tongueO'+kd,princ('tonO'+kd,(.86,.16,.20),.35,coat=.8,sss=.3,bump=.5,bscale=16),4)); ti.location=(0,.30,-3.28); ti.scale=(.70,.85,.34); tt=ico('toothO'+kd,princ('teethO'+kd,(.95,.92,.85),.18,coat=1),3)
        for i in range(-3,4):
            for P,S in (((i*.225,.02+.035*i*i,-1.80-.02*i*i),(.125,.08,.23)),((i*.20,.06+.035*i*i,-3.42+.035*i*i),(.11,.08,.17))): q=inst(tt); q.location=P; q.scale=S
    def put(s,f,loc=(0,0,0),eul=(0,0,0),scale=1.,head=(0,0,0),smile=0.,puff=0.,frown=0.,flush=0.,green=0.,state='shut',blown=False,sweat=False,gl=(0,0,0),glo=(0,0,0)):
        """head turns around the neck; gl/glo: glasses knocked sideways"""
        key(s.g,f,loc,eul=eul,scale=scale); E=__import__('mathutils').Euler(head); pv=Vector((0,4.8,-6.5)); key(s.hd,f,tuple(pv-E.to_matrix()@pv),eul=head); key(s.gl,f,glo,eul=gl)
        for kb,v in ((s.sm,smile),(s.pf,puff),(s.fw,frown)): kb.value=float(v); kb.keyframe_insert('value',frame=f)
        for n,v in ((s.red,flush),(s.grn,green),(s.nred,flush*.7),(s.ngrn,green*.7))+(((s.red2,flush),(s.grn2,green)) if s.opn else ()): n.outputs[0].default_value=float(v); n.outputs[0].keyframe_insert('default_value',frame=f)
        op=state=='open' and bool(s.opn)
        for L,on in ((s.shut,not op),(s.opn,op),(s.h0,not blown),(s.h1,bool(blown)),(s.sw,bool(sweat))):
            for o in L: o.hide_render=not on; o.keyframe_insert('hide_render',frame=f)
if __name__=='__main__':
    def build(s):
        world((1,1,1),.8,f'{HERE}/tex/garden2.hdr',rot=.55); K=['teen','boss','curl','gran']; P=[Person(k) for k in K]; light('AREA',(-14,-24,14),5200,(1,.80,.58),6,look=(0,0,0)); light('AREA',(22,-12,8),3200,(.55,.72,1),6,look=(0,0,0)); c=cam(50,None)
        for i,p in enumerate(P):
            for f in range(-1,6): p.put(f,((i%2-.5)*19,0,11-26*(i//2)),state='open' if f==1 else 'shut',blown=f==1,green=.6*(f==1),smile=1.*(f==2),puff=1.*(f==3),flush=.8*(f==3),gl=(0,.25*(f==1),0),head=(0,0,.5*(f==2)))
        def upd(f):
            for g in range(-1,6): key(c,g,(0,-62,-3),look=(0,0,-3))
            s.render.use_motion_blur=False
        return upd
    run('people',build)
