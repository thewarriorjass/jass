"""Shot: lunch. Section A: the crew eats giant sugar crystals. Section B (from frame 200): you, on a sugar-cube toilet, with a newspaper... plop."""
from house import *
from germ import *
E_=lambda k,d: float(os.environ.get(k,d)); PLOP=E_('PLOP','1.5'); EAT=E_('EAT','.55'); LOW=E_('LOW','2.0')
def cube_me(name,mat,seed=0,n=26,rough=.05):
    """a sugar cube: grainy, rounded box, 1 unit half size"""
    V,F=polygonize(lambda P:np.linalg.norm(np.maximum(np.abs(P)-.80,0),axis=-1)+np.minimum(np.abs(P).max(-1)-.80,0)-.16+rough*fbm(P*3.1+seed*7,3),(-1.2,)*3,(1.2,)*3,.05); V=np.asarray(V); me=D.meshes.new(name); fast_mesh(me,V,F); me.materials.append(mat); return me
def mat_sugar(name,c,es=.12,sc=16.):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); v=t.n('ShaderNodeTexVoronoi',_Scale=sc); t.l(tc.outputs['Object'],v.inputs['Vector']); t.l(t.ramp(v.outputs['Color'],[(.2,tuple(q*.86 for q in c)),(.8,tuple(min(1,q*.6+.42) for q in c))]).outputs[0],I['Base Color']); I['Roughness'].default_value=.12; I['Coat Weight'].default_value=1.; I['Subsurface Weight'].default_value=.4; I['Subsurface Radius'].default_value=(.8,.8,.8); I['Subsurface Scale'].default_value=.25; I['Emission Color'].default_value=(*c,1); I['Emission Strength'].default_value=es; b=t.n('ShaderNodeBump',_Strength=.95,_Distance=.10); t.l(v.outputs['Distance'],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); v2=t.n('ShaderNodeTexVoronoi',feature='F1',_Scale=sc*.9); t.l(tc.outputs['Object'],v2.inputs['Vector']); nm=t.n('ShaderNodeBump',_Strength=.5,_Distance=.2); t.l(v2.outputs['Color'],nm.inputs['Height']); t.l(nm.outputs[0],I['Coat Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def mat_acid(name='acid',c=(.40,1.,.0),es=.42,body=.42): m=glassy(name,(.75,1.,.25),ior=1.30,body=body,mixc=c); [n.inputs['Emission Strength'].__setattr__('default_value',es) for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']; return m
def ground(m,amp=.10,ext=14,n=260,col=(.86,.81,.70),seed=3,z0=0.):
    X,Y,F=grid(n,n,-ext,ext,-ext*.6,ext*1.4); Q=np.stack([X,Y,0*X],-1); Z=z0+amp*3*fbm(Q*.22,3,seed=seed)+amp*.35*fbm(Q*1.4,3); me=D.meshes.new('grd'); fast_mesh(me,np.stack([X,Y,Z],-1).reshape(-1,3),F); me.materials.append(m); colattr(me,(np.array(col)*(1+.06*fbm(Q*.8,4))[...,None]).reshape(-1,3)); return link(D.objects.new('grd',me)),lambda x,y: z0+amp*3*float(fbm(np.array([[x,y,0.]])*.22,3,seed=seed)[0])+amp*.35*float(fbm(np.array([[x,y,0.]])*1.4,3)[0])
def news_tex():
    from PIL import Image,ImageDraw,ImageFont
    f=f'{HERE}/tex/news8.png'
    if os.path.exists(f): return
    AN=f'{ROOT}/Anton.ttf'; im=Image.new('RGB',(900,640),(238,232,214)); d=ImageDraw.Draw(im); T=lambda xy,s,z,c=(24,22,20),a='mm': d.text(xy,s,font=ImageFont.truetype(AN,z),fill=c,anchor=a); T((450,62),'THE DAILY PLAQUE',92); d.rectangle((30,118,870,124),fill=(24,22,20)); d.rectangle((30,130,870,133),fill=(24,22,20)); T((450,196),'GRANDMA BUYS MORE CANDY',76,(190,16,24)); r=np.random.default_rng(1); d.rectangle((40,262,430,600),fill=(120,116,108)); d.ellipse((130,300,340,560),fill=(214,170,150)); d.ellipse((110,270,360,390),fill=(200,196,206)); d.rectangle((150,390,226,428),fill=(20,20,24)); d.rectangle((244,390,320,428),fill=(20,20,24)); d.rectangle((226,402,244,410),fill=(20,20,24)); d.chord((180,440,290,520),0,180,fill=(250,250,245),outline=(180,20,60),width=6)
    for k in range(17):
        y=268+k*20; d.rectangle((460,y,460+r.integers(150,190),y+8),fill=(110,104,96)); d.rectangle((672,y,672+r.integers(150,190),y+8),fill=(110,104,96))
    im.save(f)
def paper():
    """an open newspaper bent in the middle, front page towards -y"""
    m=D.materials.new('news'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); i=t.n('ShaderNodeTexImage'); i.image=D.images.load(f'{HERE}/tex/news8.png',check_existing=True); t.l(i.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.7; t.l(p.outputs[0],t.out.inputs[0]); u,v,F=grid(40,20,0,1,0,1); x=(u-.5)*2.3; y=-.10*np.cos((u-.5)*9)*0+.42*np.abs(u-.5)**1.2*-1.2+.03*np.sin(v*5+u*7); V=np.stack([x*.95,y,(v-.5)*1.55],-1).reshape(-1,3); me=D.meshes.new('news'); fast_mesh(me,V,F); L=me.uv_layers.new(name='UVMap'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); UV=np.stack([u,v],-1).reshape(-1,2)[vi]; L.data.foreach_set('uv',UV.astype(np.float32).ravel()); me.materials.append(m); return link(D.objects.new('news',me))
G=[]; HC=[]
def build(s):
    from mosq import env
    env('interior',.22,rot=2.0,sat=1.3,ex=.05); s.cycles.max_bounces=6; s.cycles.transmission_bounces=4; m=mat_enamel(); gr,gz=ground(m,amp=.13); r=np.random.default_rng(8); CC=((1.,.28,.55),(.98,.96,1.),(1.,.62,.10),(.35,.80,1.)); ms=[cube_me('cu%d'%i,mat_sugar('sug%d'%i,c),i) for i,c in enumerate(CC)]
    X,Y,Fg=grid(100,60,-30,30,-3,26); b=D.meshes.new('back'); fast_mesh(b,np.stack([X,0*X+15-.012*X*X,Y],-1).reshape(-1,3),Fg); b.materials.append(mat_wet('backm',bs=2.,sss=.2,es=.10,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); link(D.objects.new('back',b)); colattr(b,(np.array([.86,.03,.26])*(1+.3*fbm(np.stack([X,Y,0*X],-1)*.3,3))[...,None]).reshape(-1,3))
    light('AREA',(-6,-7,8),430,(1,.93,.82),1.6,look=(0,0,.8)); light('AREA',(7,-4,4),300,(.45,.70,1),2.5,look=(0,0,.8)); light('AREA',(0,8,8),900,(1.,.35,.60),4,look=(0,0,.8)); c=cam(30,2.6)
    A=[]; tag=lambda fn: (lambda a,o:[q for q in D.objects if q not in a])(set(D.objects),fn())
    def secA():
        for i in range(26):
            a=r.uniform(.25,2.9); q=r.uniform(2.6,11.5); x,y=math.cos(a)*q,1.+math.sin(a)*q; o=inst(ms[i%4],'cu'); k=r.uniform(.5,1.1); o.location=(x,y,gz(x,y)+k*.9); o.scale=(k,)*3; o.rotation_euler=(r.normal(0,.12),r.normal(0,.12),r.uniform(0,6.3))
        big=inst(ms[0],'cbig'); big.location=(.1,1.35,1.15); big.scale=(1.25,)*3; big.rotation_euler=(.05,-.04,.4)
    global G,OA,OB,HC
    G=[Germ('you'),Germ('pink',shape='cat',frame=(.95,.95,.95),hatc=(.95,.95,.97),nf=300),Germ('blue',hat=False,shape='square',lens=((1,.9,.2),(1,.5,.1),(1,.1,.2),(.5,0,.4)),nf=300),Germ('orange',shape='avi',two=1.,hatc=(.9,.05,.05),nf=300)]
    OA=tag(secA); news_tex(); P=[((-.15,-1.05),.95,.15),((-2.05,-.1),.80,-.95),((2.15,.05),.80,.95),((1.35,2.7),.75,2.6)]
    CR=[]
    def secB():
        o=inst(ms[1],'seat'); o.location=(0,.15,.72); o.scale=(.82,.82,.74); o.rotation_euler=(0,0,.1)
        for i in range(12): a=r.uniform(.2,2.95); q=r.uniform(3.8,11); x,y=math.cos(a)*q,1+math.sin(a)*q; o=inst(ms[(0,2,3)[i%3]],'cu'); k=r.uniform(.5,1.2); o.location=(x,y,gz(x,y)+k*.9); o.scale=(k,)*3; o.rotation_euler=(0,0,r.uniform(0,6.3))
        wood=princ('wood',(.80,.52,.27),.5); st=box('hold',princ('chr',(.9,.9,.92),.12,metallic=1.),(1.55,.2,.0),(1.65,.3,1.5),.02); rm=princ('rollm',(.97,.96,.94),.8,bump=.3,bscale=30); u=np.linspace(0,1,12); strands('roll',np.array([np.stack([1.30+.62*u,0*u-.02,0*u+1.42],1)]),np.full((1,12),.30),rm,nseg=40); strands('rollh',np.array([np.stack([1.27+.68*u,0*u-.02,0*u+1.42],1)]),np.full((1,12),.10),princ('rollin',(.45,.30,.18),.8),nseg=20); X_,Z_,F_=grid(6,20,1.32,1.90,.72,1.42); me=D.meshes.new('sheet'); fast_mesh(me,np.stack([X_,0*X_-.33-.04*np.sin(Z_*7),Z_],-1).reshape(-1,3),F_); me.materials.append(rm); link(D.objects.new('sheet',me))
    OB=tag(secB); NP=paper(); OB.append(NP); ac=mat_acid(); dm=ico('drop',ac,5); DR=[inst(dm,'dr') for _ in range(9)]; pd=ico('pud',ac,5); PU=inst(pd,'pu'); OB+=DR+[PU]; HC=[inst(ms[(0,2,1,0)[i]],'hc',G[i].g) for i in range(4)]; OA+=HC; ob_=D.objects['back']; o2=link(D.objects.new('back2',ob_.data.copy())); colattr(o2.data,np.array([[q[0]*.02+q[0]*.0,q[0]*.62,q[0]*.80] for q in np.array([d.color[:3] for d in ob_.data.attributes['Col'].data])])); OA.append(ob_); OB.append(o2); al=glow('POINT',(0,-.9,.35),0,(.6,1.,.05),.25)
    n0=220; cp0=nrm(r.normal(0,1,(n0,3))+[0,-.9,.8])*r.uniform(1.4,4.6,n0)[:,None]; cw=r.integers(0,3,n0); ct=r.uniform(0,3.2,n0); cr=r.uniform(.02,.085,n0); crm=mat_sugar('crum',(1.,.55,.72),.2,3.)
    for f in range(-1,140):
        t=f/FPS
        for o in OA+OB: o.hide_render=o in OB; o.keyframe_insert('hide_render',frame=f)
        a=kf(t,(0,-.55),(EAT,-.10),(3.,.35)); D_=kl(t,(0,9.5),(.18,7.),(EAT,6.2),(EAT+.1,5.4),(3.,4.9)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,3.2),(.3,1.25),(3.,.85))]); lk=np.array([0,.2,1.0]); sh=shk(t,.02+.06*math.exp(-max(t-EAT,0)*6)*(t>EAT),11); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.3),(EAT,-.05),(3,.07)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,22),(EAT,27),(3,28))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-[0,-1.6,1.])))
        for i,g in enumerate(G): (x,y),k,rz=P[i]; b_=.16*abs(math.sin(t*(11+i)+i*1.3)); g.put(f,(x,y,gz(x,y)+.86*k+b_),eul=(.12*math.sin(t*(22+2*i)+i),.10*math.sin(t*6+i),rz),scale=k)
        keyv(al.data,'energy',f,0)
    for f in range(199,360):
        t=(f-200)/FPS; q=t-PLOP
        for o in OA+OB: o.hide_render=o in OA; o.keyframe_insert('hide_render',frame=f)
        a=kf(t,(0,.42),(PLOP,.12),(4,-.22)); D_=kl(t,(0,8.4),(.16,6.6),(PLOP-.1,5.3),(PLOP+.1,4.9),(PLOP+.35,5.6),(4,5.0)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,2.6),(PLOP,1.6),(PLOP+.3,1.25),(4,1.5))]); lk=np.array([0,0,kf(t,(0,1.6),(PLOP,1.35),(PLOP+.15,.95),(PLOP+.7,1.45),(4,1.65))]); sh=shk(t,.010+.05*math.exp(-max(q,0)*8)*(q>0),10,3); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,-.12),(PLOP,.02),(4,.05)),up=(0,0,1)); keyv(c.data,'lens',f,30); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-[0,-.6,1.5])))
        G[0].put(f,(0,.12,2.18+.02*math.sin(t*60)*(q<0)*float(ss(PLOP-.7,PLOP,t))-.10*math.exp(-max(q,0)*6)*(q>0)),eul=(-.05,.03*math.sin(t*3),.0),scale=.95)
        for i in (1,2,3): G[i].put(f,(0,-40,0),scale=.001)
        lw=float(ss(LOW-.12,LOW+.10,t)); key(NP,f,(0,-1.05-.12*lw,2.06-.86*lw+.012*math.sin(t*9)),eul=(-.10-.45*lw,.02*math.sin(t*4),0),scale=.78)
        for i,o in enumerate(DR):
            t0=PLOP+(0,.62,.86,1.2,1.5,1.75,2.,2.3,2.6)[i]; u=t-t0; k=(.215,.13,.12,.17,.12,.16,.12,.14,.13)[i]; x=(0,.12,-.14,.06,-.1,.1,-.05,.14,0)[i]; gw=float(ss(-.30,0,u)); z=.95-.10*gw-9.*max(u,0)**2*.9; key(o,f,(x,-.80,z),scale=(k*gw+1e-4,k*gw+1e-4,k*gw*(1.25+.8*min(max(u,0)*4,1))+1e-4) if z>.12 and u>-.3 else 1e-4)
        w=1.15*(1-math.exp(-max(q-.28,0)*2.2)); key(PU,f,(0,-.95,.06),scale=(max(w,1e-4)*1.1,max(w,1e-4)*.8,max(w,1e-4)*.13)); keyv(al.data,'energy',f,30*float(ss(-.3,.3,q)))
    def upd(f):
        t=f/FPS if f<199 else (f-200)/FPS
        if f<199:
            for i,g in enumerate(G): ch=.5+.5*math.sin(t*(21+2*i)+i*1.9); fw=1. ; g.set(t,sq=.18*ch-.05,mo=.15+.75*(1-ch),inf=.10*float(ss(.3,3.,t))*(i==0),hands=((-.42,-1.18,-.50+.10*ch),(.42,-1.18,-.50+.10*ch))); HC[i].location=(0,-1.16+.12*ch,-.52+.12*ch); HC[i].scale=(.30*max(.35,1-.22*t),)*3; HC[i].rotation_euler=(t*2,.3,t*1.4)
            u=(t-ct)%1.1; src_=np.array([[0,-.1,1.2],[-1.3,.2,1.2],[1.4,.3,1.2]])[cw]; p=src_+cp0*(1-np.exp(-2.2*u))[:,None]/2.2; p[:,2]-=3.2*u*u; ok=(t>ct*.2)*(p[:,2]>.05); s.frame_set(f); cpn=np.array(c.location); ok=ok*(np.linalg.norm(p-cpn,axis=1)>1.2); points('crumbs',p,cr*ok+1e-5,crm)
        else:
            q=t-PLOP; st=float(ss(PLOP-.9,PLOP-.05,t))*(q<0); lw=float(ss(LOW-.12,LOW+.10,t)); G[0].set(t,sq=.30*st+.12*math.sin(t*47)*st*.4-.38*math.exp(-max(q,0)*5)*(q>0)*math.cos(q*18),mo=.06+.10*st+(.55*math.exp(-max(q-.05,0)*3) if q>0 else 0)+.30*abs(math.sin(t*13))*(t>LOW+.05)*(t<LOW+1.1),wide=-.5*st+.5*(q>0),inf=.10*st,lean=.0,hands=((-1.0,-1.05-.12*lw,.05-.75*lw),(1.0,-1.05-.12*lw,.05-.75*lw)),gl=.10*lw*0); points('crumbs',np.zeros((n0,3))+[0,60,0],np.full(n0,1e-5),crm)
            pn=ss(0,1,1); 
    return upd
if __name__=='__main__': run('c3',build)
