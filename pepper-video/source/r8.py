"""Shot 8: the head. A frames 0..C1: 3-2-1, the red climbs up the face, steam. B from C1: FIRE, the whole head bursts into flames. C from C2: the same face, no fire at all, one puff of smoke."""
from hot import *
import nose,head2,q1
from brain import backdrop
C1=int(os.environ.get('C1','70')); C2=int(os.environ.get('C2','160')); N=int(os.environ.get('N8','250')); BZ=C1/FPS
FH=np.array([0,.3,4.6]); MO=np.array([0,-.05,-2.60])
def surf(o):
    me=o.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); return V.reshape(-1,3).astype(float)
def head(s,m=None,hair=True,shirt=None):
    """both faces (shut, wide open), neck, shirt, glasses, hair, all under one empty. returns dict"""
    before=set(D.objects); m=m or red_skin(); q1.torso(**(shirt or {})); nk=D.objects['neck']; nk.data.materials.clear(); nk.data.materials.append(m); head2.dress(hair); f1=nose.make(res=.055,cache=f'{HERE}/tex/face0_v4.npz',box=((-5.4,-2.0,-7.6),(5.4,5.6,6.6)),mat=m,hairs=False,name='fA'); f2=nose.make(flare=1.0,open_=2.0,puff=.1,flush=.18,res=.06,box=((-5.4,-2.0,-7.6),(5.4,5.6,6.6)),cache=f'{HERE}/tex/face_scream_v7.npz',mat=m,hairs=False,name='fB')
    mi=inst(ico('mouth',princ('mo',(.20,.012,.02),.4,coat=.5),4)); mi.location=(0,3.2,-2.55); mi.scale=(1.12,.62,1.15); ti=inst(ico('tongue',princ('ton',(.95,.13,.16),.32,coat=.9,sss=.3,bump=.5,bscale=16),5)); ti.location=(0,.30,-3.28); ti.scale=(.70,.85,.34); tt=ico('tooth',princ('teeth',(.95,.92,.85),.18,coat=1),3); tq=[]
    for i in range(-3,4): q=inst(tt); q.location=(i*.225,.02+.035*i*i,-1.80-.02*i*i); q.scale=(.125,.08,.23); tq.append(q)
    for i in range(-3,4): q=inst(tt); q.location=(i*.20,.06+.035*i*i,-3.42+.035*i*i); q.scale=(.11,.08,.17); tq.append(q)
    g=link(D.objects.new('grp',None))
    for o in set(D.objects)-before-{g}:
        if o.parent is None: o.parent=g
    VB=surf(f2); cav=ss(.10,-.02,nose.ell(VB,(0,.35,-2.62),(1.02,1.9,.98)))*ss(-.42,-.18,VB[:,1])*(VB[:,1]<2.6); C_=np.empty(len(VB)*4,np.float32); at=f2.data.attributes['Col'].data; at.foreach_get('color',C_); C_=C_.reshape(-1,4); C_[:,:3]=C_[:,:3]*(1-cav[:,None])+np.array([.16,.008,.016])*cav[:,None]; at.foreach_set('color',C_.ravel()); return dict(g=g,shut=[f1],open=[f2,mi,ti]+tq,f1=f1,f2=f2,neck=nk,tongue=ti,cav=cav,VA=surf(f1),VB=VB,VN=surf(nk))
def redden(H,lv,edge=.55,k=.95,hot=0.):
    """tomato red up to height lv (z), with a wavy edge"""
    for o,V in ((H['f1'],H['VA']),(H['f2'],H['VB']),(H['neck'],H['VN'])):
        n=H.setdefault('n'+o.name,fbm(V*.55,3)); z=V[:,2]+.75*n; r=k*ss(lv+edge,lv-edge,z); c=H['cav'] if o is H['f2'] else 0; fattr(o.data,r*(1-c),'fz'); fattr(o.data,(np.exp(-((z-lv)/.35)**2)*.45*(hot>0)+hot*r)*(1-c),'hot')
def vis(objs,f,on):
    for o in objs: o.hide_render=not on; o.keyframe_insert('hide_render',frame=f)
def fires(g):
    """every flame of the burning head: list of Fire clips + object lists"""
    a=Fire('wall',0,rep=(2.,1.),k=1.15,dens=.75); b=Fire('wall',31,rep=(2.,1.),off=(.37,0),k=1.0,dens=.7); c=Fire('wall',52,rep=(1.,1.),off=(.1,0),k=.8,dens=.6); O=[crown(a,rx=4.35,ry=4.25,zf=4.6,zb=-.5,h=8.5,lean=.22,name='c1'),crown(b,rx=4.9,ry=4.9,zf=5.4,zb=-1.5,h=11.5,lean=.30,name='c2',a0=.7),crown(c,rx=3.2,ry=3.2,zf=6.6,zb=6.,h=12.,lean=.35,name='c3',a0=1.4)]; j1=Fire('wall',12,rep=(2.,.8),k=1.0,dens=.7); j2=Fire('wall',44,rep=(1.,.7),k=.8,dens=.6); JD=(.62,-1,-.34); J=[jet(j1,MO+[0,.3,0],JD,L=9.5,r0=.45,r1=1.7,name='j1',up=.16),jet(j2,MO+[0,.3,0],JD,L=11.,r0=.25,r1=2.5,name='j2',up=.20)]
    for o in O+J: o.parent=g
    w1=Fire('wall',5,rep=(2.6,1.),k=.62,dens=.5); X,Z=np.meshgrid(np.linspace(-26,26,30),np.linspace(-13,13,12),indexing='ij'); O.append(w1.sheet(np.stack([X,13+0*X,Z],-1),1-.55*((Z+13)/26),name='bgf')); w2=Fire('wall',38,rep=(1.8,1.),k=.9,dens=.6); X,Z=np.meshgrid(np.linspace(-13,13,30),np.linspace(-12.6,2.,12),indexing='ij'); O.append(w2.sheet(np.stack([X,6.5+0*X,Z],-1),1-.5*((Z+12.6)/14.6),name='bgg'))
    return [a,b,c,j1,j2,w1,w2],O,J
def build(s):
    r=np.random.default_rng(9); env('sunset',1.0,rot=4.7,sat=1.5,ex=.04); s.cycles.transparent_max_bounces=24; H=head(s); g=H['g']; F,O,J=fires(g); c=cam(38,2.2)
    K=light('AREA',(-7,-9,7),1500,(1,.80,.55),3,look=(0,0,1)); K2=light('AREA',(9,2,6),1500,(.45,.60,1),3,look=(0,0,2)); K3=light('AREA',(0,9,10),1500,(1,.55,.35),3,look=(0,2,3)); FL=glow('POINT',(0,-3.,7.5),0,(1,.42,.06),1.2); FM=glow('POINT',(.8,-4.5,-3.2),0,(1,.38,.05),1.); FB=light('POINT',(0,5.,12),0,(1,.30,.04),2.)
    # flames that only show up as a reflection in the sunglasses
    rf=Fire('wall',20,rep=(4.,1.),k=2.6); X,Z=np.meshgrid(np.linspace(-44,44,9),np.linspace(-9,24,9),indexing='ij'); ro=rf.sheet(np.stack([X,0*X-17.,Z],-1)[::-1],name='refl'); ro.visible_camera=False
    # embers, sparks and steam
    k=1500; ep=np.stack([r.normal(0,3.4,k),r.uniform(-5,6,k),r.uniform(-7,12,k)],1); er=np.exp(r.normal(-3.75,.45,k)).clip(.010,.06); em=emit('emb',(1.,.22,.008),1.5); wv=r.uniform(4,13,k); ph=r.uniform(0,6.28,k); m_=1300; sd=nrm(r.normal(0,1,(m_,3))+[0,-.6,.5])*np.exp(r.normal(2.6,.55,m_))[:,None]; sr=np.exp(r.normal(-3.7,.5,m_)).clip(.012,.07)
    fog=mat_fog('stm',(1.,.93,.88),1.1,.055,1.5); ns=700; sa=r.random(ns); sj=r.normal(0,1,(ns,3)); sk_=mat_fog('smk',(.86,.88,.94),1.,.05,1.5); bg=backdrop(c,cols=((.012,.0,.0),(.05,.002,.0),(.22,.012,.0),(.75,.10,.0)),z=-60,sc=70)
    for f in range(-1,N+2):
        t=f/FPS; A=f<C1-1; B=C1-1<=f<C2-1; C=f>=C2-1; on=B and t>=BZ-1e-6; q=max(t-BZ,0); vis(H['shut'],f,A); vis(H['open'],f,not A)
        if A:
            p=t/BZ; tr=.014+.05*p**2; eul=(.03+.06*p+tr*math.sin(t*61),tr*math.sin(t*73),-.05+tr*math.sin(t*67)); loc=(tr*1.5*math.sin(t*81),0,0); D_=kf(t,(0,13.8),(BZ,9.6)); a=kf(t,(0,-.42),(BZ,-.06)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,-1.6),(BZ,1.6))]); 
            bp=min((t/BZ*3)%1.,1); cp[1]+=.55*math.exp(-bp*7); lk=np.array([0,0,kf(t,(0,.0),(BZ,1.5))]); le=36; rl=kf(t,(0,.12),(BZ,-.03)); sh=shk(t,.02+.05*p,9); fd=float(np.linalg.norm(cp-np.array([0,-1.0,1.])))
        elif B:
            sk=.055*float(ss(BZ,BZ+.1,t)); eul=(-.10*float(ss(BZ,BZ+.12,t))+sk*math.sin(t*83),sk*math.sin(t*97),sk*1.4*math.sin(t*71)); loc=(sk*1.3*math.sin(t*89),0,0); cp=np.array([kf(t,(BZ,.2),(BZ+.35,-4.6),(C2/FPS,-1.4)),kf(t,(BZ-.1,-9.6),(BZ,-9.4),(BZ+.16,-15.6),(BZ+1.0,-14.4),(C2/FPS,-11.6)),kf(t,(BZ,1.2),(BZ+.2,-1.6),(C2/FPS,.2))]); lk=np.array([0,0,kf(t,(BZ,1.5),(BZ+.16,2.6),(C2/FPS,1.6))]); le=kf(t,(BZ,36),(BZ+.10,24),(C2/FPS,29)); rl=.10*math.sin(q*3.)+(.12*math.exp(-q*3)); sh=shk(t,.03+(.75*math.exp(-q*3.2)+.09)*(t>=BZ),14); fd=float(np.linalg.norm(cp-np.array([0,-1.2,2.])))
        else:
            u=t-C2/FPS; eul=(.02+.02*math.sin(u*2.),.03*math.sin(u*2.4),.07*math.sin(u*1.7)); loc=(0,0,0); w=(N-C2)/FPS; cp=np.array([kf(u,(0,1.8),(w,.35)),kf(u,(0,-15.),(w*.55,-10.5),(w,-7.2)),kf(u,(0,.4),(w,-2.1))]); lk=np.array([0,0,kf(u,(0,.6),(w*.5,-.6),(w,-2.35))]); le=36; rl=.03*math.sin(u); sh=shk(t,.02,6); fd=float(np.linalg.norm(cp-np.array([0,-.6,-1.6])))
        key(g,f,loc,eul=eul); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,fd); keyv(c.data.dof,'aperture_fstop',f,2.6 if A else 3.4 if B else 2.6); fk=1+.22*math.sin(t*39)+.16*math.sin(t*61+1)
        rise=float(ss(0,BZ,t))*A; keyv(FL.data,'energy',f,(1500*fk*(1+1.0*math.exp(-q*4)))*on); keyv(FM.data,'energy',f,(420*fk)*on+rise*120); keyv(FB.data,'energy',f,2600*fk*on); dk=1-.72*on-.45*rise; keyv(K.data,'energy',f,1500*dk); keyv(K2.data,'energy',f,1500*(1-.55*on)*(1-.6*rise)); keyv(K3.data,'energy',f,1500*(1-.5*on)); key(FM,f,(.8*(not C),-4.5,-3.2))
    def upd(f):
        t=f/FPS; A=f<C1; B=C1<=f<C2; C=f>=C2; q=max(t-BZ,0); on=B; bg.hide_render=not on; [x.at(f) for x in F]; rf.at(f); ro.hide_render=C; p=t/BZ
        redden(H,(-9.5+18.5*float(ss(-.05,.96,p))) if A else 9. if B else -20.,k=.97 if not C else 0.,hot=.02 if A else .05 if B else 0.)
        gr=min(1.,q/.16)**.6 if on else 0.
        for o in O: o.hide_render=not on; o.scale=(1,1,.25+.75*gr*(1+.05*math.sin(t*27)))
        for o in J: o.hide_render=not on; z=.15+.85*gr; o.scale=(1,1,1)
        ro.location=(0,0,(-12+16*float(ss(.1,1.,p))) if A else 3.)
        H['tongue'].location=(0,.30-(.55 if C else 0),-3.28+(.10 if C else 0)); H['tongue'].scale=(.70,.85+(.55 if C else 0),.34)
        s.frame_set(f); cp=np.array(c.location); P=ep.copy(); P[:,2]=(ep[:,2]+wv*t)%19-7; P[:,0]+=.6*np.sin(P[:,2]*.7+ph)+.03*np.maximum(P[:,2],0)**1.3*np.sign(ep[:,0]); points('emb',P,er*on*(np.linalg.norm(P-cp,axis=1)>3.)*np.clip((P[:,2]+7)/2,0,1)+1e-5,em,vel=np.c_[0*wv,0*wv,wv]/FPS)
        T_=.42*(1-math.exp(-q*6.5))+.10*q; P=np.array([0,-1.,1.5])+sd*T_-np.array([0,0,1.6])*q*q; points('spa',P,sr*on*(np.linalg.norm(P-cp,axis=1)>2.5)*max(0.,1.-1.15*max(q-.25,0))+1e-5,em,vel=sd*(6.5*.42*math.exp(-q*6.5)+.10)/FPS*on)
        # steam out of both ears and nostrils (A), a last puff of smoke from the mouth (C)
        if A: a=(sa+t*2.6)%1.; sg=np.where(np.arange(ns)%2==0,1.,-1.); no=np.arange(ns)%5==0; P=np.where(no[:,None],np.stack([sg*(.42+.5*a),-1.05-2.2*a,-.55-1.6*a],1),np.stack([sg*(4.7+4.6*a),3.9+0*a,1.0+2.2*a**1.6],1))+sj*(.10+.55*a)[:,None]*np.where(no,.4,1.)[:,None]; points('fogA',P,(.16+.75*a)*np.where(no,.45,1.)*float(ss(.42,.62,p))*np.clip((1-a)*3,0,1)+1e-5,fog,vel=np.stack([sg*11/FPS,0*a,0*a],1)*0); points('fogC',sj*0-90,0*a+1e-5,sk_)
        else:
            u=t-C2/FPS; a=(sa*1.6+u*.55); a=np.where(a>1.6,9,a); P=np.stack([.5+.9*a+.3*np.sin(a*4+1),-1.2-1.9*a,-2.5+2.9*a**1.3],1)+sj*(.10+.40*np.minimum(a,2))[:,None]; points('fogC',P,(.14+.55*np.minimum(a,2))*C*np.clip(1.5-a,0,1)*(np.arange(ns)<420)*np.clip(1-u/1.4,0,1)+1e-5,sk_); points('fogA',sj*0-90,0*a+1e-5,fog)
    return upd
if __name__=='__main__': run('r8',build)
