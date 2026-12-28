"""The house from the inside: the tooth cut open like a dollhouse. Bedroom, acid pool, disco, and far below the red nerve chamber. Section B (frame 300): you with a jackhammer in the tooth wall."""
from c3 import *
from house import body as body1
BED,POOL,DISCO,WIDE,DOWN=[E_(k,d) for k,d in (('BED','0.'),('POOL','.8'),('DISCO','1.6'),('WIDE','2.9'),('DOWN','4.0'))]
K_=2.; RM=dict(bed=(-1.80,1.75,1.28,.86),pool=(1.80,1.62,1.28,.82),disco=(0.,-.72,2.35,1.05)); YB=1.9
def rbox(P,c,h,r): q=np.abs(P-np.asarray(c))-np.asarray(h)+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def rooms(P):
    d=np.full(P.shape[:-1],9.); n=.07*fbm(P*1.7,3); W=P.copy(); W[...,1]=np.minimum(P[...,1],YB)*1.
    for k,(x,z,w,h) in RM.items(): d=np.minimum(d,rbox(P,(x,0,z),(w,YB,h),.30))
    for a,b,r in (((.35,.6,5.2),(.10,.7,3.1),.55),((.10,.7,3.1),(-.9,.7,2.0),.42),((.10,.7,3.1),(.9,.7,1.9),.42),((-1.2,.7,1.2),(-.9,.7,-.1),.36),((1.4,.7,1.1),(1.2,.7,-.1),.36),((.0,.7,-1.6),(.05,.7,-2.9),.36)): d=smin(d,sdf_capsule(P,np.array(a),np.array(b),r,r),.12)
    ch=ell(P,(0,0,-3.10),(1.45,1.3,.66)); d=np.minimum(d,ch)
    for sx in (-1,1): d=smin(d,sdf_capsule(P,np.array([sx*.9,.0,-3.0]),np.array([sx*1.45,.0,-2.45]),.26,.08),.2); d=smin(d,sdf_capsule(P,np.array([sx*.95,.0,-3.3]),np.array([sx*2.0,.0,-7.9]),.34,.10),.25)
    return d+n
def solid(P):
    d=body1(P/K_)*K_; X=P.copy(); X[...,0]=np.abs(X[...,0]); return smin(d,sdf_capsule(X,np.array([1.45,.6,-3.2]),np.array([2.05,.3,-8.2]),1.35,.42),.6)
def cut(P): d=np.maximum(solid(P),-P[...,1]-.0); return smax(d,-rooms(P),.09)
def gpic():
    """framed photo of Grandma from a real render of the scene, if there is one"""
    from PIL import Image
    f=f'{HERE}/tex/gpic8.png'
    if not os.path.exists(f): im=Image.open(f'{HERE}/tex/gpic_src.png').convert('RGB'); w,h=im.size; k=int(w*.62); x0=int(w*.5-k/2); y0=int(h*.20); im.crop((x0,y0,x0+k,y0+int(k*1.2))).resize((600,720)).save(f)
    return 'gpic8'
def build(s):
    from mosq import env
    env('interior',.10,rot=1.,sat=1.2,ex=.10); s.cycles.max_bounces=5; f_=f'{HERE}/tex/cut9_{os.environ.get("CRES","45")}.npz'; rs=float(os.environ.get('CRES','45'))/1000
    if not os.path.exists(f_): V,F=polygonize(cut,(-4.7,-.25,-9.),(4.7,4.4,5.2),rs); np.savez(f'{f_}.{os.getpid()}.npz',V=V,F=F); os.replace(f'{f_}.{os.getpid()}.npz',f_)
    d=np.load(f_); V,F=np.asarray(d['V'],float),d['F']; so=solid(V); n=fbm(V*1.4,4); n2=fbm(V*np.array([7.,7,1.5]),3); en=ss(-.62-.10*n,-.50-.10*n,so)*ss(-3.2,-2.2,V[:,2]); C=np.array([.95,.50,.10])*(1+.22*n+.16*n2)[:,None]; dp=ss(-.4,-2.4,V[:,2])[:,None]; C=C*(1-dp)+np.array([.88,.26,.05])*(1+.2*n)[:,None]*dp; C=C*(1-en[:,None])+np.array([.90,.88,.82])*en[:,None]; rm_=rooms(V); wa=ss(.10,.03,rm_)*(V[:,1]>.10); rnk=lambda k: ((np.abs(V[:,0]-RM[k][0])<RM[k][2]+.15)&(np.abs(V[:,2]-RM[k][1])<RM[k][3]+.15)).astype(float)
    for k,c_ in (('bed',(.95,.42,.62)),('pool',(.10,.62,.72)),('disco',(.20,.05,.42))): w=(wa*rnk(k))[:,None]*.72; st=(.86+.14*np.sign(np.sin(V[:,0]*14+(k=='pool')*V[:,2]*14)))[:,None]; C=C*(1-w)+np.array(c_)*st*w
    nz=np.maximum(ss(.12,.02,ell(V,(0,0,-3.10),(1.45,1.3,.66))),wa*(V[:,2]<-3.2))*(V[:,1]>.05); C=C*(1-nz[:,None])+np.array([.85,.02,.10])*nz[:,None]; m=mat_enamel('cutm'); t=NT(m) if False else None; tooth_obj('cut',V,F,np.clip(C,0,1),m)
    X,Y,Fg=grid(200,60,-16,16,-3,9); gm=D.meshes.new('gum'); q=np.stack([X,Y,0*X],-1); fast_mesh(gm,np.stack([X,Y+4.2,-3.2+.35*fbm(q*.4,3)+.9*np.exp(-((np.abs(X)-4.2)/.9)**2)],-1).reshape(-1,3),Fg); gm.materials.append(mat_wet('gumm',bs=6.,bst=.5,sss=.35,es=.06,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); colattr(gm,(np.array([.98,.15,.30])*(1+.25*fbm(q*.5,4))[...,None]).reshape(-1,3)); link(D.objects.new('gum',gm)); XG,ZG,FG=grid(260,150,-16,16,-16,-2.6); gf=D.meshes.new('gumf'); qg=np.stack([XG,ZG,0*XG],-1); top=-3.35+.55*np.exp(-((np.abs(XG)-4.1)/.8)**2)+.10*fbm(qg*.7,3); ZG2=np.minimum(ZG,top); fast_mesh(gf,np.stack([XG,.12+0*XG+.10*fbm(qg*.8,3)+1.2*ss(.5,0,top-ZG2)**2,ZG2],-1).reshape(-1,3),FG); gf.materials.append(gm.materials[0]); bone=ss(-5.0,-6.0,ZG+.4*fbm(qg*.5,3))[...,None]; colattr(gf,np.clip(np.array([.98,.15,.30])*(1+.3*fbm(qg*.6,4))[...,None]*(1-bone)+np.array([.98,.62,.40])*(1+.35*fbm(qg*1.8,4))[...,None]*bone,0,1).reshape(-1,3)); link(D.objects.new('gumf',gf))
    tv,tf=tooth_vf(0.,.045)
    for sx in (-1,1): tooth_obj('nx%d'%sx,tv*K_,tf,tooth_col(tv),mat_enamel('nxm%d'%sx),(sx*8.1,2.2,-.2),1.,.1*sx)
    X,Y,Fg=grid(80,80,-40,40,-30,30); b=D.meshes.new('back'); fast_mesh(b,np.stack([X,0*X+16,Y],-1).reshape(-1,3),Fg); b.materials.append(mat_wet('backm',bs=2.,sss=.2,es=.12,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); link(D.objects.new('back',b)); colattr(b,(np.array([.42,.02,.30])*(1+.3*fbm(np.stack([X,Y,0*X],-1)*.2,3))[...,None]).reshape(-1,3))
    # --- bedroom
    bx,bz,bw,bh=RM['bed']; fl=bz-bh; wd=princ('wood',(.62,.30,.10),.3,coat=.6,bump=.2,bscale=18,col2=(.40,.17,.05),nscale=5); wh=princ('matt',(.97,.96,.95),.7,bump=.2,bscale=8); bl=princ('blan',(.10,.30,.98),.75,bump=.6,bscale=5,col2=(.05,.18,.80),nscale=2)
    x0,x1=bx-.95,bx+.55; box('bf',wd,(x0,.35,fl+.10),(x1,1.25,fl+.24),.03); box('bh',wd,(x0-.08,.32,fl),(x0+.02,1.28,fl+.85),.03); box('be',wd,(x1-.02,.32,fl),(x1+.08,1.28,fl+.42),.03); box('bm',wh,(x0+.02,.38,fl+.24),(x1-.02,1.22,fl+.42),.06); box('bk',bl,(x0+.52,.33,fl+.30),(x1-.01,1.27,fl+.49),.08); pi=inst(ico('pil',wh,4),'pil'); pi.location=(x0+.27,.80,fl+.52); pi.scale=(.22,.38,.12)
    box('nt',wd,(x1+.18,.75,fl),(x1+.52,1.15,fl+.34),.03); sh_=emit('shade',(1.,.62,.22),4.5); lo=inst(ico('shd',sh_,3),'lamp'); lo.location=(x1+.35,.95,fl+.72); lo.scale=(.16,.16,.15); box('lst',princ('brs',(1.,.7,.25),.2,metallic=1.),(x1+.33,.93,fl+.34),(x1+.37,.97,fl+.62)); glow('POINT',(x1+.30,.55,fl+.9),14,(1.,.66,.34),.12); glow('POINT',(bx,-.7,bz+.4),20,(1.,.85,.80),.3)
    pc=plate('gph',gpic(),.62,.74,parent=None,edge=(.9,.62,.2)); pc.location=(bx-.12,YB-.16,bz+.32); fr=princ('gfr',(1.,.66,.2),.2,metallic=1.)
    for a,b_ in (((-.36,-.02,-.42),(-.29,.03,.42)),((.29,-.02,-.42),(.36,.03,.42)),((-.36,-.02,.36),(.36,.03,.43)),((-.36,-.02,-.43),(.36,.03,-.36))): o=box('gf',fr,a,b_,.01); o.parent=pc
    # --- pool
    px,pz,pw,ph=RM['pool']; pf=pz-ph; ac=mat_acid(es=.30,body=.40); X,Y,Fp=grid(90,70,px-pw+.02,px+pw-.02,.10,YB-.05); wt=D.meshes.new('wat'); fast_mesh(wt,np.stack([X,Y,0*X+pf+.42],-1).reshape(-1,3),Fp); wt.materials.append(ac); link(D.objects.new('wat',wt)); X2,Z2,F2=grid(90,20,px-pw+.02,px+pw-.02,pf+.02,pf+.42); wf=D.meshes.new('watf'); fast_mesh(wf,np.stack([X2,0*X2+.10,Z2],-1).reshape(-1,3),F2); wf.materials.append(ac); link(D.objects.new('watf',wf)); glow('POINT',(px,.55,pf+.10),26,(.45,1.,.05),.25); glow('POINT',(px,-.8,pz+.5),20,(.85,.95,1.),.3)
    ch=princ('chr',(.92,.92,.95),.08,metallic=1.); u=np.linspace(0,1,20); L_=[]
    for dx in (0,.26): L_.append(np.stack([0*u+px+pw-.32,.45+dx+0*u,pf+.12+.95*u],1))
    strands('lad',np.array(L_),np.full((2,20),.028),ch,nseg=10); strands('rung',np.array([np.stack([0*u+px+pw-.32,.45+.26*u,0*u+z],1) for z in (pf+.5,pf+.68,pf+.86)]),np.full((3,20),.022),ch,nseg=8)
    tg=np.linspace(0,2*np.pi,60); RG=link(D.objects.new('ring',None)); rg=strands('rng',np.stack([.40*np.cos(tg),.40*np.sin(tg),0*tg],1)[None],np.full((1,60),.15),princ('rngm',(1.,.10,.42),.12,coat=1.,sss=.2),nseg=24); rg.parent=RG
    mt=rg.data.materials[0]
    # --- disco
    dx,dz,dw,dh=RM['disco']; df=dz-dh; BL=inst(ico('mb',princ('mbm',(.95,.95,1.),.03,metallic=1.),5),'mirror'); bmm=BL.data; bmm.polygons.foreach_set('use_smooth',[False]*len(bmm.polygons)); VB=nrm(np.array([v.co for v in bmm.vertices])); la=np.round(np.arcsin(VB[:,2])*9)/9; lo_=np.round(np.arctan2(VB[:,1],VB[:,0])*9)/9; bmm.vertices.foreach_set('co',np.stack([np.cos(la)*np.cos(lo_),np.cos(la)*np.sin(lo_),np.sin(la)],1).astype(np.float32).ravel()); BL.scale=(.30,)*3; BL.location=(dx,.75,dz+dh-.38); strands('mbs',np.array([[[dx,.75,dz+dh+.05],[dx,.75,dz+dh-.1],[dx,.75,dz+dh-.2]]]),np.full((1,3),.012),ch,nseg=6)
    TC=((1.,.03,.35),(.05,.45,1.),(1.,.60,.02),(.45,.05,1.),(.10,1.,.35)); TM=[emit('til%d'%i,c,1.5) for i,c in enumerate(TC)]; EM=[[n for n in m_.node_tree.nodes if n.type=='EMISSION'][0] for m_ in TM]; nx,ny=9,4
    for i in range(nx):
        for j in range(ny): w=(2*dw-.35)/nx; box('t',TM[(i*2+j*3)%5],(dx-dw+.18+i*w+.02,.12+j*.42+.02,df-.02),(dx-dw+.18+(i+1)*w-.02,.12+(j+1)*.42-.02,df+.05),.01)
    SP=[light('SPOT',(dx+x_,.35,dz+dh-.15),130,c_,.03,look=(dx+x_*.4,.9,df),spot=34) for x_,c_ in ((-1.8,(1.,.05,.5)),(-.7,(.1,.5,1.)),(.7,(1.,.7,.05)),(1.8,(.4,.1,1.)))]; glow('POINT',(dx,-.9,dz+.3),46,(1.,.72,.95),.4); sb=princ('spkb',(.03,.03,.04),.3,coat=.6); [ (box('spk',sb,(dx+sx*(dw-.30)-.22,.9,df+.05),(dx+sx*(dw-.30)+.22,1.35,df+1.05),.03),[ (lambda o:(setattr(o,'location',(dx+sx*(dw-.30),.88,df+z)),setattr(o,'scale',(r_,.05,r_))))(inst(D.meshes.get('cone') or ico('cone',princ('conem',(.95,.80,.10),.3,coat=1.),4),'cn')) for z,r_ in ((.36,.17),(.76,.11))]) for sx in (-1,1)]
    light('AREA',(-7,-15,9),1500,(1,.95,.88),4,look=(0,0,2.)); light('AREA',(9,-12,1),700,(1.,.55,.80),4,look=(0,0,-1))
    # --- nerve chamber glow
    NL=glow('POINT',(0,-.35,-3.0),40,(1.,.16,.12),.3); from brain import mat_nerve,sausage; nm=mat_nerve('nv5',c1=(1.,.42,.03),c2=(1.,.78,.12),pc=(1.,.72,.20)); r=np.random.default_rng(3); nv=[]; nr=[]; v=np.linspace(0,1,60)
    for i in range(22):
        sx=-1 if i%2 else 1; o_=r.normal(0,.07,2); en_=np.array([sx*r.uniform(.05,1.25),.35+r.uniform(-.2,.3),-2.62-.1*r.random()]); k1=np.array([sx*2.0+o_[0]*.3,.22,-8.2]); k2=np.array([sx*1.0+o_[0],.30+o_[1],-3.7]); w1=np.clip(v/.62,0,1)[:,None]; w2=ss(.55,1.,v)[:,None]; nv.append((k1*(1-w1)+k2*w1)*(1-w2)+en_*w2+np.stack([.05*np.sin(v*13+i),.04*np.cos(v*11+i),0*v],1)); nr.append(.062*(1-.45*w2[:,0]))
    nv=np.array(nv); SN=np.concatenate([np.zeros((22,1)),np.cumsum(np.linalg.norm(np.diff(nv,axis=1),axis=-1),axis=1)],1); strands('nvs',nv,np.array(nr),nm,nseg=8); nme=D.meshes['nvs']
    # --- section B: the wall and the jackhammer, far to the right
    OX=60.; XW_,ZW_,FW=grid(260,260,-6,6,-5,7); QW=np.stack([XW_,ZW_,0*XW_],-1); wl=D.meshes.new('wall'); hol=np.exp(-((XW_-.55)**2+(ZW_-.55)**2)/1.3); fast_mesh(wl,np.stack([XW_+OX,.55+.35*fbm(QW*.5,4)+.10*fbm(QW*3,3)+1.9*hol*(1+.35*fbm(QW*1.6,3)),ZW_],-1).reshape(-1,3),FW); wl.materials.append(mat_enamel('wallm')); tb=ss(.25,.12,np.linalg.norm(((QW[...,:2]*3.2+.25*fbm(QW*2,2)[...,None])%1.)-.5,axis=-1)); colattr(wl,np.clip(np.array([1.,.52,.10])*(1+.25*fbm(QW*.9,4))[...,None]*(1-.55*tb)[...,None]*(1-.55*hol)[...,None],0,1).reshape(-1,3)); link(D.objects.new('wall',wl)); XF,YF,FF=grid(90,90,-7,7,-8,3); fb=D.meshes.new('flo'); fast_mesh(fb,np.stack([XF+OX,YF,-.95+.12*fbm(np.stack([XF,YF,0*XF],-1),3)],-1).reshape(-1,3),FF); fb.materials.append(wl.materials[0]); colattr(fb,(np.array([.95,.55,.16])*(1+.3*fbm(np.stack([XF,YF,0*XF],-1)*1.3,4))[...,None]).reshape(-1,3)); link(D.objects.new('flo',fb))
    light('AREA',(OX-4,-5,5),330,(1,.90,.72),1.5,look=(OX,0,.5)); light('AREA',(OX+5,-3,2),200,(.40,.55,1.),1.5,look=(OX,0,.5)); glow('POINT',(OX+.6,1.2,.7),40,(1.,.42,.05),.3)
    JH=link(D.objects.new('jh',None)); yl=princ('jhy',(1.,.12,.02),.2,coat=1); st=princ('jhs',(.75,.76,.80),.18,metallic=1.); [setattr(o,'parent',JH) for o in (strands('jb',np.array([[[0,-.55,0],[0,-.5,0],[0,.35,0],[0,.4,0]]]),np.array([[.20,.27,.27,.18]]),yl,nseg=24),strands('jc',np.array([[[0,.3,0],[0,1.0,0],[0,1.35,0],[0,1.6,0]]]),np.array([[.09,.09,.08,.005]]),st,nseg=14),strands('jr',np.array([[[0,y-.04,0],[0,y,0],[0,y+.04,0]] for y in (-.3,0,.3)]),np.full((3,3),.29),st,nseg=24),strands('jg',np.array([np.stack([np.linspace(-.62,.62,12),0*u[:12]-.62,0*u[:12]],1)]),np.full((1,12),.075),princ('jgr',(.03,.03,.04),.5),nseg=12))]
    nd=170; dv=nrm(r.normal(0,1,(nd,3))+[-.05,-1.5,.35])*r.uniform(2.,7.5,nd)[:,None]; dt=r.uniform(0,.5,nd); cm=[ico('chp%d'%i,mat_enamel('chm%d'%i),1,disp=lambda p:1+.4*math.sin(p.x*8+p.y*9)) for i in range(2)]; [colattr(me,np.tile([(1.,.58,.14),(.95,.90,.80)][i],(len(me.vertices),1))) for i,me in enumerate(cm)]; CH=[(inst(cm[i%2],'chip'),r.uniform(.03,.14)*(1.6 if i%9==0 else 1),r.normal(0,9,3)) for i in range(nd)]
    global G
    LK=dict(pink=dict(shape='cat',frame=(.95,.95,.95),hatc=(.95,.95,.97)),blue=dict(hat=False,shape='square',lens=((1,.9,.2),(1,.5,.1),(1,.1,.2),(.5,0,.4))),orange=dict(shape='avi',two=1.,hatc=(.9,.05,.05)),violet=dict(hat=False,shape='round'),teal=dict(shape='cat',hatc=(1.,.3,.02),frame=(1.,.8,.1)))
    G={k:Germ(k,nf=260,sub=5 if k!='you' else 6,**LK.get(k,{})) for k in ('you','pink','blue','orange','violet','teal')}; S0=.40; c=cam(35,2.8)
    def seq(t): return kf(t,(POOL-.13,0),(POOL+.05,1))+kf(t,(DISCO-.13,0),(DISCO+.05,1))+kf(t,(WIDE-.05,0),(WIDE+.55,1))+kf(t,(DOWN,0),(DOWN+1.2,1))
    CP=[np.array([bx+.05,-5.0,bz+.30]),np.array([px-.05,-5.0,pz+.25]),np.array([dx,-6.6,dz+.35]),np.array([0,-18.5,-.3]),np.array([0,-3.9,-2.95])]; LKK=[np.array([bx,0,bz+.02]),np.array([px,0,pz]),np.array([dx,0,dz+.05]),np.array([0,0,-.9]),np.array([0,0,-3.05])]
    for f in range(-1,230):
        t=f/FPS; u=seq(t); i=min(int(u),3); w=u-i; push=1-.10*min(1,(t-(BED,POOL,DISCO,WIDE,DOWN)[min(int(round(u)),4)])/1.3); cp=lerp(CP[i],CP[i+1],w); lk=lerp(LKK[i],LKK[i+1],w); cp=lk+(cp-lk)*push+np.array([.35*math.sin(t*1.7+1),0,.12*math.sin(t*1.3)]); sh=shk(t,.012,11); key(c,f,cp+sh,lk+sh*.4,roll=.05*math.sin(t*2.2)+.10*math.sin(math.pi*w)*(i<2),up=(0,0,1)); keyv(c.data,'lens',f,35); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk)+.5)); keyv(c.data.dof,'aperture_fstop',f,2.8)
        hp=lambda k,a,fq,ph_=0.: a*abs(math.sin(t*fq+ph_))
        J=hp('o',.42,8.2); G['orange'].put(f,(bx-.05,.80,fl+.49+S0*.87+J),eul=(.0,.35*math.sin(t*8.2),.2),scale=S0); G['you'].put(f,(px-.12,.72,pf+.47+S0*.80+.03*math.sin(t*4)),eul=(-.30,.06*math.sin(t*3),.15+.35*math.sin(t*1.3)),scale=S0); key(RG,f,(px-.12,.72,pf+.50+.03*math.sin(t*4)),eul=(.05*math.sin(t*3),.06*math.cos(t*3.4),0),scale=1.)
        q=((t-POOL+.05)/.95); e=min(max(q,0),1); G['blue'].put(f,(px+pw-.35-.95*e,.62,pf+1.25+.45*math.sin(math.pi*min(e*1.0,1))-1.35*e**2.2) if q>=0 else (px+pw-.35,.62,pf+1.25),eul=(6.28*e*.8,0,-.4),scale=S0*.9 if e<.93 else .001)
        bt=t*math.pi*2.1
        for k_,(x_,y_,sz) in dict(pink=(-1.15,.75,.46),violet=(-.38,1.15,.40),teal=(.45,.70,.46)).items(): p_=dict(pink=0,violet=1.2,teal=2.2)[k_]; G[k_].put(f,(dx+x_+.10*math.sin(bt+p_),y_,df+.05+.87*sz+.26*abs(math.sin(bt+p_))),eul=(0,.28*math.sin(bt+p_),.6*math.sin(bt*.5+p_)),scale=sz)
        key(BL,f,(dx,.75,dz+dh-.38),eul=(0,0,t*1.5),scale=.30)
        for i_,L in enumerate(SP): a=t*1.9+i_*1.6; x_=(-1.8,-.7,.7,1.8)[i_]; key(L,f,(dx+x_,.35,dz+dh-.15),look=(dx+x_*.5+.9*math.sin(a),.9+.3*math.cos(a),df))
        for i_,e_ in enumerate(EM): keyv(e_.inputs['Strength'],'default_value',f,.7+.55*math.sin(t*4.2+i_*1.26))
        keyv(NL.data,'energy',f,46+24*math.sin(t*6.5))
        key(JH,f,(OX,40,0)); 
        for o,_,_ in CH: key(o,f,(OX,40,0),scale=1e-4)
    for f in range(299,360):
        t=(f-300)/FPS; vb=.05*math.sin(t*2*math.pi*13.7); a_=kf(t,(0,-.35),(1.6,.10)); D_=kf(t,(0,6.4),(.18,5.0),(1.6,4.4)); lk=np.array([OX+.22,-.75,.18]); cp=lk+np.array([math.sin(a_)*D_,-math.cos(a_)*D_,.10]); sh=shk(t,.05,14); key(c,f,cp+sh,lk+sh*.3,roll=kf(t,(0,.20),(1.6,-.06)),up=(0,0,1)); keyv(c.data,'lens',f,33); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-[OX-.1,-1.,.2]))); keyv(c.data.dof,'aperture_fstop',f,2.4)
        for k in G: G[k].put(f,(OX,60,0),scale=.001)
        G['you'].put(f,(OX-.22,-.70,-.10+.8*vb),eul=(0,.05*math.sin(t*60),.22),scale=.95); key(JH,f,(OX+.86,-1.15,.34+vb),eul=(-math.pi/2,-.10,-.15),scale=.82)
        for i,(o,k,w) in enumerate(CH):
            u_=((t+dt[i]*1.2)%.6); p=np.array([OX+.80,-1.2,-.85])+dv[i]*[.75,.55,1.]*u_+np.array([0,0,3.2])*u_+np.array([0,0,-7.5])*u_*u_; key(o,f,p,eul=tuple(w*u_),scale=k if .02<u_<.58 and np.linalg.norm(p-cp)>.9 else 1e-4)
    def upd(f):
        if f<299:
            fattr(nme,np.repeat(.10+.8*np.clip(np.sin(SN*2.-f/FPS*9.)*.5+.5,0,1)**4,8,1),'Glo'); nme.update(); t=f/FPS; zz=lambda p_: math.sin(t*math.pi*2.1*1+p_)
            G['orange'].set(t,mo=.7,wide=.6,sq=-.2+.5*float(ss(.35,.0,abs(math.sin(t*8.2)))),hands=((-1.2,-.3,.9),(1.2,-.3,.9))); G['you'].set(t,mo=.12,wide=.9,hands=((-1.25,-.2,.35),(1.25,-.4,.55+.1*math.sin(t*5)))); G['blue'].set(t,mo=1.,sq=-.1,hands=((-1.0,-.6,.9),(1.0,-.6,.9)))
            for k,p_ in dict(pink=0,violet=1.2,teal=2.2).items(): h_=.55*zz(p_); G[k].set(t,mo=.45+.35*zz(p_*2),wide=.7,sq=.22*math.cos((t*math.pi*2.1+p_)*2),lean=.25*zz(p_),hands=((-1.15,-.35,.55+h_),(1.15,-.35,.55-h_)))
            q=t-POOL-.85; w_=.018*np.sin(X*9+t*6)*np.cos(Y*7-t*5); rr=np.hypot(X-(px+pw-1.3),Y-.62); w_=w_+(.13*np.sin(rr*16-q*20)*np.exp(-rr*1.6-q*2.2) if q>0 else 0); wt.vertices.foreach_set('co',np.stack([X,Y,pf+.42+w_],-1).astype(np.float32).ravel()); wt.update()
        else: t=(f-300)/FPS; G['you'].set(t,mo=.5+.3*math.sin(t*31),wide=.3,wob=2.,sq=.07*math.sin(t*88),haz=.06*abs(math.sin(t*45)),hands=((.62,-.95,.93),(1.62,-.42,.93)))
    return upd
if __name__=='__main__': run('c5',build)
