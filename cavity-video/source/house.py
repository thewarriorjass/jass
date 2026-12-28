"""The house: a big white molar in a wet pink mouth. Used by the opening, the acid, the drill, the filling and the brush. z up, the tooth is about 4 wide, camera looks along +y."""
from gut import *
from nose import smin,smax,ell
HC_=np.array([.42,-1.05,1.62]); HN=nrm(np.array([[.18,-.80,.62]]))[0]
def hole(P,k=1.):
    """k 0 no hole .. 1 the full brown cave"""
    d=P-HC_; h=d@HN; rr=np.linalg.norm(d-h[...,None]*HN,axis=-1); an=np.arctan2(d[...,2],d[...,0]); return rr-k*(.56+.10*np.sin(an*3+1)+.06*np.sin(an*7))*(1-.22*np.clip(-h-.4,0,2)),h,rr
def body(P):
    X=P.copy(); q=np.abs(X/np.array([1.95,1.75,2.1]))**3.; d=(np.sum(q,-1)**(1/3.)-1)*1.75
    for cx,cy in ((-.95,-.80),(.98,-.80),(-.95,.85),(.95,.85),(0,-.95)): d=smin(d,ell(X,(cx,cy,1.72),(.86,.80,.72)),.42)
    fi=np.exp(-(X[...,1]/.26)**2)*ss(1.3,.4,np.abs(X[...,0]))+np.exp(-(X[...,0]/.22)**2)*ss(1.3,.4,np.abs(X[...,1])); return d+.34*fi*ss(1.,1.9,X[...,2])
def tooth(P,k=0.):
    d=body(P)
    if k>0: h_,h,_=hole(P,k); d=smax(d,-np.maximum(h_*.8,-(h+2.1*k)),.10)
    m=np.abs(d)<.2; d[m]+=.012*fbm(P[m]*2.,3); return d
def tooth_vf(k=0.,res=.030):
    f_=f'{HERE}/tex/house_{int(k*100):03d}_{int(res*1000):03d}.npz'
    if not os.path.exists(f_): V,F=polygonize(lambda P:tooth(P,k),(-2.6,-2.6,-2.6),(2.6,2.6,3.0),res); np.savez(f'{f_}.{os.getpid()}.npz',V=V,F=F); os.replace(f'{f_}.{os.getpid()}.npz',f_)
    d=np.load(f_); return np.asarray(d['V'],float),d['F']
def tooth_col(V,k=0.,rot_=0.,ring=.62):
    n=fbm(V*2.5,4); C=np.array([.955,.93,.86])*(1+.04*n)[:,None]; C=C*(1-ss(-.2,-1.6,V[:,2])[:,None]*np.array([.03,.10,.24]))
    if k>0:
        h_,h,rr=hole(V,k); gr=np.clip(ss(ring*k,.02,h_+.18*n),0,1)[:,None]*rot_; C=C*(1-gr)+np.array([.42,.17,.025])*gr; ins=(ss(.02,-.06,h_)*(h<.35))[:,None]; dp=ss(-.1,-1.5,h)[:,None]; C=C*(1-ins)+(np.array([.34,.13,.025])*(1-dp)+np.array([.03,.008,.003])*dp)*ins
    return np.clip(C,0,1)
def mat_enamel(name='toothm',es=.0):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; a=t.n('ShaderNodeAttribute',attribute_name='Col'); tc=t.n('ShaderNodeTexCoord'); t.l(a.outputs['Color'],I['Base Color']); I['Roughness'].default_value=.22; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.02; I['Subsurface Weight'].default_value=.22; I['Subsurface Radius'].default_value=(1,.82,.62); I['Subsurface Scale'].default_value=.20; n=t.n('ShaderNodeTexNoise',_Scale=2.2,_Detail=3.); t.l(tc.outputs['Object'],n.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.05,_Distance=.06); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Coat Normal'])
    if es: t.l(a.outputs['Color'],I['Emission Color']); I['Emission Strength'].default_value=es
    t.l(p.outputs[0],t.out.inputs[0]); return m
def tooth_obj(name,V,F,C,m,loc=(0,0,0),sc=1.,a=0.): me=D.meshes.new(name); fast_mesh(me,V,F); me.materials.append(m); colattr(me,C); o=link(D.objects.new(name,me)); o.location=loc; o.scale=(sc,)*3; o.rotation_euler=(0,0,a); return o
def mouth_set(m,back=(.62,.03,.12),gum=(.98,.17,.28),wide=True,res=.045,yback=11.,upper=True,uz=8.0):
    V,F=tooth_vf(0.,res); C=tooth_col(V); O=[]
    for i,(x,sc,a) in enumerate(((-3.95,.97,.2),(3.95,1.0,-.15),(-7.7,.92,.4),(7.7,.95,-.4))): O.append(tooth_obj('nb%d'%i,V*([1,1,1] if x>0 else [-1,1,1]),F if x>0 else F[:,::-1],C,m,(x,abs(x)*.10,-.1),sc,a))
    if upper:
        for i,x in enumerate((-7.75,-3.9,0.,3.95,7.8)): o=tooth_obj('ub%d'%i,V*([1,1,1] if i%2 else [-1,1,1]),F if i%2 else F[:,::-1],C,m,(x+.7,.5+abs(x)*.08,uz+(.12,-.1,.05,-.06,.1)[i]),(.95,1.02,.98,1.03,.95)[i],0); o.rotation_euler=(math.pi,0,(.1,-.1,.05,.12,-.1)[i])
    X,Y,Fg=grid(320,240,-13,13,-7,8); n1=fbm(np.stack([X,Y,0*X],-1)*.6,4); Z=-1.35+.42*np.exp(-((np.abs(((X+1.97)%3.95)-1.97)-1.97)/.8)**2)*np.exp(-(Y/1.7)**2)*1.8+.20*n1-.045*np.clip(np.abs(Y)-1.2,0,9)**2; mg=D.meshes.new('gum'); fast_mesh(mg,np.stack([X,Y,Z],-1).reshape(-1,3),Fg); mg.materials.append(mat_wet('gumm',bs=8.,bst=.5,sss=.35,es=.05,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); link(D.objects.new('gum',mg)); colattr(mg,(np.array(gum)*(1+.25*n1)[...,None]).reshape(-1,3))
    if upper: g2=link(D.objects.new('gumu',mg)); g2.location=(.7,.5,uz+.05); g2.rotation_euler=(math.pi,0,0)
    X,Y,Fg=grid(120,120,-34,34,-26,30); b=D.meshes.new('back'); fast_mesh(b,np.stack([X,0*X+yback-.012*X*X,Y],-1).reshape(-1,3),Fg); b.materials.append(mat_wet('backm',bs=2.,sss=.2,es=.06,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); link(D.objects.new('back',b)); colattr(b,(np.array(back)*(1+.3*fbm(np.stack([X,Y,0*X],-1)*.3,3))[...,None]).reshape(-1,3)); return O
def saliva(n=160,seed=4,mat=None):
    """small water drops that sit on the tooth"""
    V,F=tooth_vf(0.,.045); r=np.random.default_rng(seed); k=r.choice(len(V),n*3); P=V[k]; P=P[(P[:,1]<.4)&(P[:,2]>-1.)][:n]; return points('sal',P*1.004,np.exp(r.normal(-3.2,.5,len(P))).clip(.015,.12),mat or glassy('salm',(.95,.98,1.),body=.05,mixc=(1,1,1)))
def mouth_light(k=1.,pink=1.): light('AREA',(-6,-8,8),820*k,(1,.95,.86),3,look=(0,0,.5)); light('AREA',(8,-5,3),480*k,(.45,.72,1.),3,look=(0,0,.5)); light('AREA',(0,6,7),420*k*pink,(1.,.35,.60),3,look=(0,0,.5))
def sign_tex():
    """printed signs, drawn once with Pillow -> tex/"""
    from PIL import Image,ImageDraw,ImageFont
    AN=f'{ROOT}/Anton.ttf'
    def save(n,im): f=f'{HERE}/tex/{n}.png'; (not os.path.exists(f)) and im.save(f)
    def txt(d,xy,s,z,c): d.text(xy,s,font=ImageFont.truetype(AN,z),fill=c,anchor='mm')
    im=Image.new('RGB',(900,640),(250,250,246)); d=ImageDraw.Draw(im); d.rectangle((0,0,900,170),fill=(222,16,30)); txt(d,(450,84),'FOR SALE',150,(255,255,255)); txt(d,(450,300),'COZY TOOTH',150,(16,24,60)); txt(d,(450,445),'1 GRANDMA. NO DENTIST NEARBY.',56,(16,24,60)); d.rectangle((0,530,900,640),fill=(16,40,140)); txt(d,(450,582),'CALL 1-800-DECAY',78,(255,220,40)); save('sale8',im)
    im=Image.new('RGB',(900,320),(255,214,10)); d=ImageDraw.Draw(im); d.rectangle((14,14,886,306),outline=(200,10,20),width=14); txt(d,(450,160),'SOLD!',250,(214,10,24)); save('sold8',im)
def plate(name,img,w,h,th=.06,parent=None,es=.0,edge=(.93,.92,.90)):
    """printed board with thickness, faces -y, centre at the origin"""
    import lift; o=lift.box(name+'b',D.materials.get('edge') or princ('edge',edge,.4),(-w/2,.002,-h/2),(w/2,th,h/2),.02); p=lift.picture(name,img,(0,0,0),w,h,es=es,rough=.35); p.parent=o
    if parent: o.parent=parent
    return o
