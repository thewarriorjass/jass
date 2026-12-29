"""Shot 14: the true story. A farmer who hiccuped from 1922 to 1990: every hiccup is a jump, and the brown hair and beard turn white."""
from air import *
PER=ENV('H13PER',.42); T1=ENV('H13T1',.35); N=int(ENV('H13N',110)); W_=N/FPS
def hairmat(m):
    """hair colour can be moved from brown to white by an animated value node"""
    nt=m.node_tree; p=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; v=nt.nodes.new('ShaderNodeValue'); v.name='AGE'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(v.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(.22,.075,.02,1); mx.inputs[7].default_value=(.95,.93,.90,1); nt.links.new(mx.outputs[2],p.inputs['Base Color']); return v.outputs[0]
def pig(name='pig'):
    e=nose.ell; X=lambda P:np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
    def sd(P):
        Q=X(P); d=e(P,(0,2.6,0),(1.55,2.3,1.5)); d=smin(d,e(P,(0,.1,.55),(1.22,1.05,1.12)),.35); d=smin(d,sdf_capsule(P,(0,-.6,.35),(0,-1.25,.32),.50,.52),.14); ea=Q-np.array([.80,.15,1.55]); d=smin(d,e(np.stack([ea[...,0]*.8+ea[...,2]*.55,ea[...,1]+.25*ea[...,2],-ea[...,0]*.55+ea[...,2]*.8],-1),(0,0,0),(.42,.14,.55)),.12)
        for y in (1.3,3.9): d=smin(d,sdf_capsule(Q,(.85,y,-.9),(.90,y-.1,-2.1),.42,.33),.22)
        no=e(Q,(.19,-1.80,.34),(.11,.22,.16)); return nose.smax(d,-no,.05)
    V,F=polygonize(sd,(-2,-2.2,-2.7),(2,5.2,2.6),.07); m=princ('pigm',(1.,.38,.40),.34,coat=.5,sss=.45,sss_s=.15,col2=(1.,.50,.48),nscale=1.2,bump=.25,bscale=20); me=D.meshes.new(name); fast_mesh(me,V,F); me.materials.append(m); o=link(D.objects.new(name,me)); g=princ('gog',(.02,.02,.03),.05,coat=1,metallic=.6)
    for sg in (-1,1): q=inst(ico('gl',g,4),'gl'); q.parent=o; q.location=(sg*.46,-.86,.98); q.scale=(.42,.10,.33); q.rotation_euler=(-.22,0,sg*.30)
    b=inst(ico('gl',g,4),'gl'); b.parent=o; b.location=(0,-1.0,1.05); b.scale=(.25,.05,.06); return o
def build(s):
    env('sunset',1.1,rot=1.6,sat=1.7,ex=.06); s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; r=np.random.default_rng(13); p=Person(shirt=dict(col=(.02,.16,.85),col2=(1.,.10,.06))); AG=[hairmat(D.materials['hairm'])]; faces3(1.,warm=(1,.82,.55)); light('AREA',(-3,-18,-3),520,(1,.8,.6),3,look=(0,-6,-6)); c=cam(33,3.)
    # beard: short thick strands on the chin and the jaw, and a moustache
    V=p.H['VA']; X=np.abs(V[:,0]); k=(V[:,2]<-2.75+.35*ss(1.2,3.,X)*3.2)&(V[:,2]>-5.2)&(V[:,1]<3.6)&(X<4.2)&~((X<1.1)&(V[:,2]>-2.75)); mo=(V[:,2]<-1.12)&(V[:,2]>-1.62)&(X<1.7)&(V[:,1]<.7); B=V[k]; B=B[r.integers(0,len(B),3600)]; M_=V[mo]; M_=M_[r.integers(0,len(M_),1000)]; u=np.linspace(0,1,8); C=[]; Q=[]
    for q in B: d=nrm(np.array([[q[0]*.22,-.75,-.9]])+r.normal(0,.16,(1,3)))[0]; L=r.uniform(1.1,2.1)*(1-.12*abs(q[0])); C.append(q+d*(L*u)[:,None]+np.array([0,.25,-.9])*(u**2)[:,None]*L*.5+r.normal(0,.05,3)*np.sin(u*6)[:,None]); Q.append(.042*(1-.8*u**2))
    for q in M_: d=nrm(np.array([[np.sign(q[0]+1e-3)*.9,-.45,-.55]])+r.normal(0,.13,(1,3)))[0]; L=r.uniform(.6,1.1); C.append(q+d*(L*u)[:,None]+np.array([0,0,-.15])*(u**2)[:,None]); Q.append(.036*(1-.8*u**2))
    bm=princ('beardm',(.2,.1,.05),.35,coat=.3); AG.append(hairmat(bm)); bo=strands('beard',np.array(C),np.array(Q),bm,nseg=5); bo.parent=p.g
    sm=princ('straw',(1.,.66,.16),.5,bump=.9,bscale=26.,col2=(.82,.42,.06),nscale=9.); a=np.linspace(0,2*np.pi,160); R_=np.r_[0,1.,2.,3.0,3.7,4.05,4.25,4.4,4.7,5.6,6.6,7.6,8.3,8.35,8.2,7.4,6.4,5.4,4.6,4.3]; Z_=np.r_[3.9,3.88,3.75,3.5,3.0,2.2,1.2,.5,.1,-.12,-.18,-.05,.25,.18,.08,-.22,-.36,-.30,-.15,.2]; hat,HV=lathe('hat',R_,Z_,sm,n=160); hat.data.vertices.foreach_set('co',(HV*[1.,1.02,1.]+np.c_[0*HV[:,0],0*HV[:,0],.10*np.sin(np.arctan2(HV[:,1],HV[:,0])*3)*(np.hypot(HV[:,0],HV[:,1])/8)**2*3]).astype(np.float32).ravel()); hat.data.update(); rb=strands('band',np.stack([4.42*np.cos(a),4.5*np.sin(a),0*a+.75],1)[None],np.full((1,160),.42),princ('bandm',(.85,.02,.04),.5),nseg=10,cap=False); rb.parent=hat; hat.parent=p.g
    # barn and fence far behind, a wooden scale plate for the hog
    ba=princ('barn',(.75,.03,.02),.6,bump=.3,bscale=4); wh=princ('barw',(.95,.93,.88),.5); b=boxm('barn',ba,(20,10,15)); b.location=(-17,34,-9); rf=plate_(((-11,0),(0,8),(11,0)),ba); rf.location=(-17,29.5,-1.7); q=boxm('door',wh,(8,.3,9)); q.location=(-17,28.8,-12)
    for x_ in np.arange(-26,30,4.2): q=boxm('post',wh,(.9,.4,6.5),.1); q.location=(x_,17,-10)
    for z_ in (-8.6,-11.4): q=boxm('rail',wh,(60,.3,.8)); q.location=(0,16.7,z_)
    g_=boxm('gnd',princ('grass',(.10,.42,.03),.8,bump=1.,bscale=2,col2=(.28,.60,.05)),(140,90,1)); g_.location=(0,30,-14.5); pg=pig(); pg.scale=(1.05,)*3; h=Air(4.); TT=[T1+PER*i for i in range(int((W_-T1)/PER)+1)]
    n=260; hv=np.stack([r.normal(0,4,n),-r.uniform(0,6,n),r.uniform(2,9,n)],1); hs=np.exp(r.normal(-2.6,.4,n)).clip(.03,.14); hm=sm
    def last(t): L=[x for x in TT if x<=t]; return (L[-1],len(L)) if L else (-9,0)
    for f in range(-1,N+2):
        t=f/FPS; h0,i=last(t); q=t-h0; nx=TT[min(i,len(TT)-1)]; qq=q if i else t-TT[0]; L_,E_,op=jump(qq if qq<PER-.12 or i>=len(TT) else t-nx,.80); op=op and q<.20; sg=(-1)**i; p.face(f,'open' if op else 'shut'); key(p.g,f,L_,eul=E_*[1,sg,sg]+[.02,0,.04*math.sin(t*2)]); hj=max(0,math.sin(min(q/.34,1)*math.pi))*1.7*(i>0); key(hat,f,(0,4.4,5.55+hj),eul=(-.10-.22*hj*.3,.12*sg*hj*.5,0)); pj=max(0,math.sin(min(max(q-.05,0)/.30,1)*math.pi))*1.5*(i>0); key(pg,f,(2.8,-9.,-5.3+pj),eul=(-.05+.12*pj,0,-.34+.08*sg*pj))
        for v in AG: v.default_value=float(ss(T1,TT[-1]+.1,t)); v.keyframe_insert('default_value',frame=f)
        an=kf(t,(0,-.42),(W_,.22)); D_=kf(t,(0,24.),(W_,19.5))-.5*math.exp(-q*7); tg=np.array([.5,-1.,kf(t,(0,-1.),(W_,-.2))]); cp=tg+np.array([math.sin(an)*D_,-math.cos(an)*D_,kf(t,(0,-3.),(W_,-.5))]); sh=shk(t,.02+.30*math.exp(-q*9)*(i>0),12); key(c,f,cp+sh,tg+sh*.4,roll=kf(t,(0,.08),(W_,-.05))+.03*sg*math.exp(-q*8),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-1.6); h.put(f,onscreen(cp,tg,33,-0.6+.05*math.sin(t*3),0.12+.03*math.sin(t*4),10),.62,eul=(t,t,0),cam=cp)
    def upd(f):
        t=f/FPS; h0,i=last(t); q=max(t-h0,0); p.red(-20); h.shape(t,wob=.09); h.blow(t); s.frame_set(f); P=np.array([0,-1.,8.])+hv*[1.4,1,.5]*q-np.array([0,0,9.])*q*q; points('strawb',P,hs*(i>0)+1e-5,hm)
    return upd
def plate_(pts,mat):
    from h5 import plate
    return plate('gable',list(pts),mat,0,9)
if __name__=='__main__': run('h13',build)
