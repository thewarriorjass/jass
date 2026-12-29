"""Shots 3 and 4: the stomach blows up like a balloon and bumps into the breathing muscle. ZAP: a nerve fires and the muscle yanks down."""
from air import *
BU=ENV('H3BUMP',2.2); Z0=int(ENV('H3Z0',110)); ZP=ENV('H3ZAP',.25); YK=ENV('H3YANK',1.3); N=int(ENV('H3N',210)); ZT=Z0/FPS+ZP; YT=Z0/FPS+YK
RD=5.2
def dome_mesh(nr=70,na=260):
    r=np.linspace(0,1,nr)**.85; a=np.linspace(0,2*np.pi,na,endpoint=False); R,A=np.meshgrid(r,a,indexing='ij'); i=np.arange(nr*na).reshape(nr,na); p,q=i[:-1],i[1:]; F=np.stack([p,q,np.roll(q,-1,1),np.roll(p,-1,1)],-1).reshape(-1,4); return R,A,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def build(s):
    world((.03,.004,.07),1.); s.view_settings.exposure=.08; s.cycles.transparent_max_bounces=16; r=np.random.default_rng(3); c=cam(30,1.6); backdrop(c,cols=((.010,.004,.07),(.012,.03,.22),(.02,.16,.48),(.05,.50,.75)),z=-60,sc=55)
    # the muscle: fibres run from the rim to a pale tendon in the middle
    R,A,F=dome_mesh(); fib=np.sin(A*90+2.2*np.sin(R*5))*ss(.28,.45,R); n1=fbm(np.stack([np.cos(A)*3,np.sin(A)*3,R*2],-1),3); mm=princ('dia',(.8,.06,.04),.26,coat=1,sss=.25,sss_s=.12); t_=NT; me=D.meshes.new('dome'); F=F[(((R*np.sin(A)*RD).ravel()[F]).min(1)>-1.35)]; fast_mesh(me,np.zeros((R.size,3)),F); me.materials.append(mm); do=link(D.objects.new('dome',me)); so_=do.modifiers.new('s','SOLIDIFY'); so_.thickness=.34; so_.offset=-1; at=me.attributes.new('Col','FLOAT_COLOR','POINT'); mid=ss(.42,.20,R+.05*n1)[...,None]; col=np.array([.80,.045,.030])*(1+.35*fib+.25*n1)[...,None]*(1-mid)+np.array([1.,.55,.42])*mid; at.data.foreach_set('color',np.c_[np.clip(col,0,1).reshape(-1,3),np.ones(R.size)].astype(np.float32).ravel()); nt=mm.node_tree; an=nt.nodes.new('ShaderNodeAttribute'); an.attribute_name='Col'; pb=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0]; nt.links.new(an.outputs['Color'],pb.inputs['Base Color']); nt.links.new(an.outputs['Color'],pb.inputs['Emission Color']); pb.inputs['Emission Strength'].default_value=.06
    def dome(x,y,t):
        """height of the muscle over x,y"""
        q=np.clip((x*x+y*y)/RD**2,0,1); b=t-BU; z=t-ZT; y_=t-YT; H=3.0-(2.5*float(ss(-.03,.09,y_)) if y_>-.03 else 0)+(.35*math.exp(-max(y_,0)*5)*math.cos(max(y_,0)*24)*(y_>.09)); tw=.10*float(ss(0,.1,z))*float(ss(.1,0,y_))*np.sin(t*70+x*2.2); return H*(1-q)**.72+(.75*math.exp(-max(b,0)*5)*math.cos(max(b,0)*22)*(b>=0)+.30*float(ss(0,.1,b))*(y_<0))*np.exp(-(x-.6)**2/3-(y+1)**2/4)+tw*(1-q)
    # stomach: a bag with a pipe into it and one out of it
    def sd(P):
        d=ell_(P,(.55,0,-.15),(1.55,1.25,1.75)); d=smin(d,ell_(P,(-.55,0,-1.35),(1.35,1.0,.85)),.7); d=smin(d,sdf_capsule(P,(-.25,.3,1.2),(-.55,.6,4.8),.36,.30),.45); d=smin(d,sdf_capsule(P,(-1.6,0,-1.3),(-2.9,.2,-.8),.40,.30),.4); return smin(d,sdf_capsule(P,(-2.9,.2,-.8),(-3.4,.4,-2.8),.32,.32),.25)
    ell_=nose.ell; V,Fs=polygonize(sd,(-4.2,-1.8,-3.4),(2.6,1.9,4.6),.075); V=np.asarray(V); sm=princ('sto',(1.,.10,.34),.14,coat=1,sss=.35,sss_r=(1,.3,.4),sss_s=.2,col2=(1.,.30,.42),nscale=.9,rim=(1.,.25,.45),rim_s=.55,bump=.12,bscale=4.); sme=D.meshes.new('stom'); fast_mesh(sme,V,Fs); sme.materials.append(sm); link(D.objects.new('stom',sme)); body=ss(1.7,.6,V[:,2])*ss(-2.4,-1.4,V[:,0]); C0=np.array([.2,0,-.55]); n2=fbm(V*1.1,3)
    vm=princ('vn',(.75,.0,.09),.2,coat=1); vd=nrm(r.normal(0,1,(16,3))+[0,-1.2,0]); VC=[]
    from scipy.spatial import cKDTree
    T_=cKDTree(V); 
    for d in vd:
        p=C0+d*1.6; g=nrm(r.normal(0,1,3)); L=[]
        for i in range(26): g=nrm(g+r.normal(0,.35,3)); p=p+g*.13; p=V[T_.query(p)[1]]; L.append(p)
        L=np.array(L); L=np.stack([np.convolve(np.pad(L[:,k],2,'edge'),np.ones(5)/5,'valid') for k in range(3)],1); VC.append(L)
    VC=np.array(VC)
    # green soda bubbles seen through... fizz that rises around the bag
    nb=240; bp=np.stack([r.uniform(-6,6,nb),r.uniform(-5,4,nb),r.uniform(-7,1,nb)],1); br=np.exp(r.normal(-3.1,.5,nb)).clip(.015,.13); bm=emit('fz',(.45,1.,.15),1.3); GL=glow('POINT',(.3,-3.,-2.),0,(.35,1.,.10),1.)
    # lungs
    def sl(P): X=P.copy(); d=ell_(X,(2.15,.4,5.3),(1.75,1.7,3.1)); return smin(d,ell_(X,(2.4,.2,3.5),(1.95,1.8,1.6)),.6)
    LV,LF=polygonize(sl,(.2,-1.9,1.6),(4.6,2.5,8.8),.10); LV=np.asarray(LV); lm=princ('lun',(1.,.34,.50),.32,coat=.8,sss=.4,sss_s=.2,col2=(.95,.16,.36),nscale=2.6,rim=(.6,.30,1.),rim_s=.5,bump=.5,bscale=9); LO=[]
    for sg in (1,-1): m_=D.meshes.new('lung'); fast_mesh(m_,LV*np.array([sg,1,1]),LF if sg>0 else LF[:,::-1]); m_.materials.append(lm); LO.append(link(D.objects.new('lung',m_)))
    # ribs behind everything, pale
    rm=princ('rib',(.85,.78,.70),.4,coat=.4); a=np.linspace(-1.9,1.9,40); RC=[np.stack([6.3*np.sin(a)*k,.6+5.0*np.cos(a)*k,z-1.3*np.cos(a)*0+1.1*np.cos(a)],1) for z,k in ((8.3,.75),(6.6,.88),(4.9,.97),(3.2,1.03),(1.5,1.06),(-.2,1.04))]; strands('ribs',np.array(RC),np.tile(.30*np.sin(np.linspace(.0001,np.pi-.0001,40))**.35,(6,1)),rm,nseg=12)
    # the nerve: down between the lungs, onto the muscle
    nm=mat_nerve('nv3'); nk=9; un=np.linspace(-.35,1,120); NC=[]
    for i in range(nk): a_=i/nk*6.28; tp=np.array([.15*math.cos(a_),-1.8+.15*math.sin(a_),11.]); en=np.array([2.6*math.cos(a_)*.8,-1.6+1.3*math.sin(a_),0]); NC.append((tp,en,r.uniform(0,6.28)))
    nr=np.tile(.105*(1-.35*un),(nk,1)); st0=strands('nerv',np.zeros((nk,120,3))+np.stack([un*0,un*0,un*5],1),nr,nm,nseg=8); lmz=emit('zp3',(1.,.92,.45),11.); ZL=glow('POINT',(0,-3.5,3.8),0,(1.,.75,.20),1.)
    KL=[light('AREA',(-7,-10,5),1500,(1,.74,.55),3,look=(0,0,1)),light('AREA',(9,-6,1),1500,(.35,.50,1),3,look=(0,0,0)),light('AREA',(0,7,12),2200,(.55,.30,1),4,look=(0,0,3)),light('AREA',(-2,-7,-9),500,(.6,1,.5),3,look=(0,0,-1))]; h=Air(3.)
    def grow(t): b=t-BU; return kf(t,(0,.72),(BU*.33,1.02),(BU*.36,.98),(BU*.66,1.36),(BU*.69,1.31),(BU,2.05))+.07*math.exp(-max(b,0)*4)*math.cos(max(b,0)*20)*(b>0)
    def hero(t): 
        y_=max(t-YT,0); return np.array([-3.2+.4*math.sin(t*2),-3.6+.3*math.sin(t*2.7),2.6+.35*math.sin(t*3.2)]) if t<YT else np.array([-3.2+2.2*(1-math.exp(-y_*3)),-3.6,2.6-.6*y_+2.*y_*0+1.5*math.exp(-y_*4)*0])
    for f in range(-1,N+2):
        t=f/FPS; B=f>=Z0-1; b=max(t-BU,0); u=t-Z0/FPS; z=t-ZT; y_=t-YT; hp=hero(t)
        if not B: an=kf(t,(0,-.65),(BU,-.05),(Z0/FPS,.18)); D_=kf(t,(0,7.),(BU-.05,11.5),(BU+.12,14.5),(Z0/FPS,13.5)); tg=np.array([.1,0,kf(t,(0,-1.6),(BU*.7,-1.1),(BU+.15,.6),(Z0/FPS,.6))]); cp=tg+np.array([math.sin(an)*D_,-math.cos(an)*D_,kf(t,(0,-2.6),(BU,-.8),(Z0/FPS,.2))]); amp=.02+.45*math.exp(-b*6)*(t>=BU); rl=kf(t,(0,.20),(BU,-.05),(BU+.3,.08))
        else: an=kf(u,(0,.55),(YK,.18),(YK+1.,-.30)); D_=kf(u,(0,15.),(YK-.05,12.6),(YK+.10,18.5),(YK+1.,17.)); tg=np.array([0,0,kf(u,(0,3.4),(YK,2.6),(YK+.1,2.2))]); cp=tg+np.array([math.sin(an)*D_,-math.cos(an)*D_,kf(u,(0,3.2),(YK,1.4),(YK+.3,-.6))]); amp=.03+.25*math.exp(-max(z,0)*5)*(z>=0)+.65*math.exp(-max(y_,0)*5)*(y_>=0); rl=kf(u,(0,-.12),(YK,.06),(YK+.2,-.07))
        sh=shk(t,amp,13); key(c,f,cp+sh,tg+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-2.2); keyv(c.data,'lens',f,29); h.put(f,hp,.55,eul=(t,t,0),cam=cp); keyv(ZL.data,'energy',f,1500*float(ss(-.02,.05,z))*(.80+.2*math.sin(t*16))*float(ss(.5,.1,y_))); keyv(GL.data,'energy',f,40+160*float(ss(0,BU,t)))
        g=1.+.24*float(ss(-.02,.14,y_))+.05*math.exp(-max(y_,0)*4)*math.cos(max(y_,0)*20)*(y_>0)+.015*math.sin(t*4)
        for o in LO: key(o,f,(0,.8,5.4*(1-g)-1.0*float(ss(-.02,.14,y_))+1.05),scale=(g,g,g*1.03))
    def upd(f):
        t=f/FPS; X,Y=R*np.cos(A)*RD,R*np.sin(A)*RD; Z=dome(X,Y,t)+.05*fib*ss(.3,.5,R)-.9*ss(.92,1.,R); me.vertices.foreach_set('co',np.stack([X,Y+.5,Z],-1).astype(np.float32).ravel()); me.update()
        k=grow(t); y_=t-YT; dn=.9*float(ss(-.02,.1,y_)); 
        def mv(P,w,n=0): Q=P+(P-C0)*((k-1)*w)[:,None]; Q=Q+(P-C0)*(w*.03*np.sin(t*11+P[:,2]*3+P[:,0]*2))[:,None]; top=dome(Q[:,0]*.7,Q[:,1]*.35-.2,t)-.36; Q[:,2]=Q[:,2]-1.9-dn*w*.9; return np.where((w>.2)[:,None],np.c_[Q[:,:2],np.minimum(Q[:,2],top)],np.c_[Q[:,:2],Q[:,2]])
        sme.vertices.foreach_set('co',mv(V,body).astype(np.float32).ravel()); sme.update(); q=mv(VC.reshape(-1,3),ss(1.7,.6,VC.reshape(-1,3)[:,2])*ss(-2.4,-1.4,VC.reshape(-1,3)[:,0])).reshape(VC.shape); strands('veins',q+nrm(q-(C0-[0,0,1.9]))*.02,np.tile(.045*(1-.7*np.linspace(0,1,26)),(len(q),1)),vm,nseg=6)
        C=[]
        for tp,en,ph in NC: ez=float(dome(np.array([en[0]]),np.array([en[1]-.5]),t)[0])+.05; e_=np.array([en[0],en[1],ez]); m_=np.array([.1*math.cos(ph),-2.2,4.6]); P=(1-un)[:,None]**2*tp+2*(un*(1-un))[:,None]*m_+un[:,None]**2*e_; P[:,0]+=.10*np.sin(un*14+ph)*un; C.append(P)
        strands('nerv',np.array(C),nr,nm,nseg=8); z=t-ZT; gl=np.zeros((nk,120)); 
        if z>-.15: gl=gl+1.3*np.exp(-((un[None]-(z+.15)*5.)/.16)**2)+.75*float(ss(0,.1,z))*(.75+.25*np.sin(un[None]*40-t*40))*float(ss(.7,.2,y_))
        fattr(D.meshes['nerv'],np.repeat(np.clip(gl,.04,1.6),8,1),'Glo'); on=z>0 and y_<.35; rz=np.random.default_rng(f//2); aa=rz.uniform(0,6.28,9); rr=rz.uniform(.5,4.6,9); a_=np.stack([rr*np.cos(aa),rr*np.sin(aa)-.6,0*aa],1); a_[:,2]=dome(a_[:,0],a_[:,1]-.5,t)+.15; b_=a_+rz.normal(0,1.3,(9,3)); b_[:,2]=dome(b_[:,0],b_[:,1]-.5,t)+.5+rz.uniform(0,.9,9); bolts('b3',a_,b_,lmz,f//2,w=.035 if on else 1e-4)
        h.shape(t,wob=.09,tail=.6*(y_>0)*math.exp(-max(y_,0)*2),ax=(0,0,1)); h.blow(t); s.frame_set(f); cp=np.array(c.location); P=bp.copy(); P[:,2]=(bp[:,2]+t*2.2+6)%7-6.5; ok=(P[:,2]<dome(P[:,0],P[:,1]-.5,t)-.2); points('fz',P,br*ok*(np.linalg.norm(P-cp,axis=1)>2.5)+1e-5,bm)
    return upd
if __name__=='__main__': run('h3',build)
