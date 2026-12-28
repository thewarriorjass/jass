"""POV from inside Grandma's mouth: you on a tooth, and behind you the dentist rises like a monster. Mask, cap, mirrored glasses, lamp, mirror and drill."""
from house import *
from germ import *
import people
from people import Person,KIND,SC0,SR0,BOX
from lift import box
E_=lambda k,d: float(os.environ.get(k,d)); RISE=E_('RISE','1.0'); SAY=E_('SAY','1.9'); N=140
KIND['dent']=dict(tone=(.80,.44,.30),shirt=((.02,.55,.62),(.01,.42,.50)),lens=((1.,.97,.70),(1.,.55,.12),(.85,.08,.20),(.20,.02,.30)),shape='square',w=1.03,j=.2)
def dentist(res=.09):
    """a person with scrubs, a mask, a cloth cap and a lamp on the forehead"""
    _c=people.clothes; _h=Person.stache
    p=Person.__new__(Person); KIND['dent']['base']='boss'
    # Person knows hair and clothes by kind: borrow the teen's shirt cut, no hair
    src=people.clothes; people.clothes=lambda kind,k: people.torso(kind,*k['shirt'],k['tone'],1.08,bump=.25,bscale=14); H=people.h_teen; D_=dict(teen=None)
    try: Person.__init__(p,'dent',res=res,opened=False,blown=False)
    finally: people.clothes=src
    V=p.fv; from scipy.spatial import cKDTree; f=V[V[:,1]<4.5]; T=cKDTree(f[:,[0,2]]); X,Z,F=grid(90,80,-3.75,3.75,-4.75,-.35); d,i=T.query(np.c_[X.ravel(),Z.ravel()],k=30); Y=np.sort(f[i][...,1],1)[:,:6].mean(1).reshape(X.shape); import cv2; Y=cv2.GaussianBlur(Y.astype(np.float32),(0,0),4).astype(float); puff=.30*np.clip(1-(np.abs(X)/3.6)**3,0,1)*np.clip(1-((Z+2.5)/2.3)**4,0,1); Y=np.minimum(Y,2.9)-.16-puff-.10*np.abs(np.sin((Z+.3)*2.35))**.6*np.clip(1-(np.abs(X)/3.3)**4,0,1); zz=Z+.42*(np.abs(X)/3.75)**2*(-(Z+2.6)/2.2)*-1*-.9+.16*np.exp(-(X/.8)**2)*(Z>-1.)*0
    me=D.meshes.new('mask'); fast_mesh(me,np.stack([X,Y,zz],-1).reshape(-1,3),F); me.materials.append(princ('maskm',(.42,.86,.95),.75,bump=.35,bscale=22,sss=.15)); mk=link(D.objects.new('mask',me)); mk.parent=p.hd; e=[]
    for sx in (-1,1):
        for z0,z1 in ((-.65,1.6),(-4.2,-.3)): u=np.linspace(0,1,16); e.append(np.stack([sx*(3.6+.85*u**.7),2.55+1.9*u,z0+(z1-z0)*u],1))
    strands('loops',np.array(e),np.full((4,16),.055),princ('loopm',(.95,.97,1.),.6),nseg=8).parent=p.hd
    az=np.linspace(-np.pi,np.pi,100); el=np.linspace(.34,1.57,50); A,Eh=np.meshgrid(az,el,indexing='ij'); Eh=Eh+(1.57-Eh)*.10*np.cos(A)*1.; P=people.scalp(A,Eh,(1.05+.05*np.sin((Eh-.34)*2.5))[...,None])+.05*fbm(people.scalp(A,Eh)*.8,3)[...,None]; i=np.arange(99)[:,None]; j=np.arange(49)[None]; a=i*50+j; F=np.stack([a,a+50,a+51,a+1],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); me=D.meshes.new('cap'); fast_mesh(me,P.reshape(-1,3),F); me.materials.append(princ('capm',(.02,.60,.66),.8,bump=.4,bscale=16)); q=link(D.objects.new('cap',me)); q.parent=p.hd
    rm=princ('rimm',(.9,.9,.93),.12,metallic=1.); th=np.linspace(0,2*np.pi,50); lp=link(D.objects.new('lamp',None)); lp.parent=p.hd; lp.location=(0,-.75,5.6); strands('lring',np.stack([1.02*np.cos(th),0*th,1.02*np.sin(th)],1)[None],np.full((1,50),.20),rm,nseg=16).parent=lp; g=inst(ico('lglass',emit('lglm',(1.,.97,.88),7.),4),'lg'); g.parent=lp; g.scale=(.95,.18,.95); strands('band',np.array([np.stack([4.75*np.sin(a_),4.3-4.75*np.cos(a_),5.35+0*a_],1) for a_ in (np.linspace(-1.5,1.5,40),)]),np.full((1,40),.24),princ('bandm',(.03,.03,.04),.5),nseg=10).parent=p.hd
    return p
def drill_tool(name='dt'):
    """dentist handpiece: steel head with a small spinning bur, handle runs away along +x -z"""
    g=link(D.objects.new(name,None)); st=princ(name+'st',(.82,.84,.88),.14,metallic=1.); bl=princ(name+'bl',(.02,.35,.85),.2,coat=1.); u=np.linspace(0,1,30); C=np.stack([.2+5.5*u,.0*u,.0-.9*u**1.4],1); strands(name+'h',C[None],(.30+.16*np.sin(u*3)+.05*np.sin(u*60)*(u>.35)*(u<.7))[None],st,nseg=24).parent=g; strands(name+'r',C[None,4:7],np.full((1,3),.44),bl,nseg=24).parent=g; strands(name+'k',np.array([[[0,0,-.42],[0,0,-.36],[0,0,.36],[0,0,.42]]]),np.array([[.36,.44,.44,.36]]),st,nseg=28).parent=g; b=link(D.objects.new(name+'b',None)); b.parent=g; bur('%sbur'%name,b,.13,1.0,st); return g,b
def bur(name,par,r,L,mat,nf=6,tw=5.,point=.35):
    """tungsten cutting bur with spiral blades: hangs down from the origin (−z)"""
    n,m=180,96; z=np.linspace(0,1,n); a=np.linspace(0,2*np.pi,m,endpoint=False); Zg,A=np.meshgrid(z,a,indexing='ij'); prof=np.where(Zg<.42,.55,.55+.45*ss(.42,.47,Zg))*np.sqrt(np.clip(1-np.clip((Zg-(1-point))/point,0,1)**2.6,0,1)); fl=np.abs(np.sin((A*nf+Zg*tw*nf*.5)/2)); cut_=ss(.45,.49,Zg); R=r*prof*(1-cut_*(.34*(1-fl**.6))+cut_*.05*np.abs(np.sin(Zg*170))); V=np.stack([R*np.cos(A),R*np.sin(A),-Zg*L],-1).reshape(-1,3); i=np.arange(n*m).reshape(n,m); a_,b_=i[:-1],i[1:]; F=np.stack([a_,np.roll(a_,-1,1),np.roll(b_,-1,1),b_],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); me=D.meshes.new(name); fast_mesh(me,V,F); me.materials.append(mat); o=link(D.objects.new(name,me)); o.parent=par; return o
def build(s):
    from mosq import env
    env('interior',.85,rot=float(os.environ.get('ROT','2.6')),sat=.9,ex=.05,tint=(.45,1.05,1.25)); s.cycles.max_bounces=5; p=dentist(); m=mat_enamel(); V,F=tooth_vf(0.,.045); C=tooth_col(V); c=cam(30,2.2)
    TS=.62; Z0=-3.15; ty=-19.5
    for i,x in enumerate((-5.2,-2.62,0.,2.6,5.2)): o=tooth_obj('lo%d'%i,V*([1,1,1] if i%2 else [-1,1,1]),F if i%2 else F[:,::-1],C,m,(x,ty+.10*x*x*-.5,Z0-.10*(i%2)),TS*(1,.97,1.04,.98,1)[i],.3+i*.1); u=tooth_obj('up%d'%i,V*([1,1,1] if i%2 else [-1,1,1]),F if i%2 else F[:,::-1],C,m,(x*1.02+.3,ty-.4+.10*x*x*-.5,5.35+.12*(i%2)),TS*(1.02,.98,1,1.03,.97)[i],0); u.rotation_euler=(math.pi,0,.2*i)
    gm=mat_wet('gumm',bs=6.,bst=.5,sss=.35,es=.05,vl=.2,spk=((.88,.78,.80),(1,.97,.97))); u=np.linspace(-9,9,80)
    for z_,sg in ((Z0-1.35,1),(6.75,-1)): o=strands('gm%d'%(sg>0),np.stack([u,ty-.05*u*u+.1,z_+.16*np.cos(u*2.42)*sg],1)[None],np.full((1,80),1.05),gm,nseg=26); colattr(o.data,np.tile([.98,.17,.30],(len(o.data.vertices),1))); lpz=strands('lp%d'%(sg>0),np.stack([u,ty+3.2-.03*u*u,z_-1.0*sg+.035*u*u*sg],1)[None],np.full((1,80),1.25),princ('lpm%d'%(sg>0),(.86,.04,.17),.25,coat=1.,sss=.3,bump=.25,bscale=3),nseg=26)
    G=Germ('you'); PK_=Germ('pink',shape='cat',frame=(.95,.95,.95),hatc=(.95,.95,.97)); L1=light('AREA',(-9,-24,10),900,(1,.92,.82),4,look=(0,ty,0)); L2=light('AREA',(9,-24,-3),500,(.50,.70,1.),4,look=(0,ty,0)); light('AREA',(-14,-16,12),2600,(1.,.90,.75),6,look=(0,0,0)); light('AREA',(16,-10,2),2200,(.40,.70,1.),6,look=(0,0,0)); light('AREA',(0,14,14),2600,(.3,1.,.95),5,look=(0,0,2))
    lampL=light('SPOT',(0,-3.5,6.),0,(1.,.97,.88),.6,look=(0,ty,-1.5),spot=60); g,b=drill_tool('dt'); mi=link(D.objects.new('mir',None)); st=D.materials['dtst']; mr=inst(ico('mirg',princ('mirm',(.95,.97,1.),.02,metallic=1.),4),'mg'); mr.parent=mi; mr.scale=(.75,.06,.75); th=np.linspace(0,2*np.pi,50); strands('mrim',np.stack([.78*np.cos(th),0*th,.78*np.sin(th)],1)[None],np.full((1,50),.07),st,nseg=10).parent=mi; u=np.linspace(0,1,14); strands('mh',np.stack([-.75-5.*u,.1+0*u,-.4-2.8*u],1)[None],np.full((1,14),.11),st,nseg=12).parent=mi
    topz=Z0+TS*2.18; sc=.50
    for f in range(-1,N+2):
        t=f/FPS; up=float(ss(RISE-.25,RISE+.45,t)); q=t-SAY; tk=.5+.5*math.sin(max(q,0)*20)*(q>0)*(q<1.3); p.put(f,(0,2.5,-15.5+18.2*up),head=(.10*(1-up)+.05*tk,.05*math.sin(t*2.1),.05*math.sin(t*1.7)),scale=1.)
        j=.03*math.sin(t*70)*(t>RISE+.2); trn=float(ss(RISE+.05,RISE+.30,t)); hop=.35*abs(math.sin((t-RISE)*9))*math.exp(-max(t-RISE,0)*3)*(t>RISE); G.put(f,(.25+j,ty-.35,topz+.86*sc+hop-.04),eul=(0,0,.12+math.pi*.86*trn),scale=sc); PK_.put(f,(-2.55-j,ty-.45,topz-.05+.83*sc+hop*.8),eul=(0,0,-.2-math.pi*.80*trn),scale=sc*.92)
        dz=float(ss(SAY-.15,SAY+.35,t)); key(g,f,(3.9-1.9*dz+.04*math.sin(t*50),ty+5.2-.8*dz,-4.8+4.4*dz),eul=(.1,-.15+.2*math.sin(t*1.7)*.3,0),scale=1.); key(b,f,(0,0,-.40),eul=(0,0,-t*19.)); key(mi,f,(-3.0+.9*dz,ty+5.6,-5.2+4.7*dz+.06*math.sin(t*3)),eul=(.25,.25,.5+.1*math.sin(t*2.4)),scale=1.)
        D_=kl(t,(0,5.4),(.2,4.7),(RISE,4.4),(RISE+.14,5.6),(SAY,7.5),(N/FPS,6.9)); cp=np.array([kf(t,(0,-.8),(N/FPS,.35)),ty-D_,kf(t,(0,-.9),(SAY,-.25))]); lk=np.array([0,0,kf(t,(0,-1.0),(RISE,-.6),(SAY,.75))]); lk[1]=ty; sh=shk(t,.010+.09*math.exp(-max(t-RISE,0)*5)*(t>RISE),10); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,-.08),(SAY,.03)),up=(0,0,1)); keyv(c.data,'lens',f,30); a=float(ss(RISE+.35,SAY,t)); keyv(c.data.dof,'focus_distance',f,float(D_-.3+a*17.5)); keyv(c.data.dof,'aperture_fstop',f,2.2+1.2*a); keyv(lampL.data,'energy',f,2600*up)
    def upd(f):
        t=f/FPS; sk=t>RISE+.05; G.set(t,mo=.15+.6*sk+.25*abs(math.sin(t*11))*(t<RISE),wide=.4-.6*sk,wob=1+3*sk,haz=.25*math.exp(-max(t-RISE,0)*4)*sk,hands=((-1.2,-.4,.9),(1.2,-.4,.9)) if sk else None); PK_.set(t+2,mo=.2+.6*sk,wob=1+3*sk,hands=((-1.2,-.4,.9),(1.2,-.4,.9)) if sk else None)
    return upd
if __name__=='__main__': run('c7',build)
