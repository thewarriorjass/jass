"""Evicted. The crew stands in the rain with suitcases, the sealed tooth behind them."""
from c8 import *
N=100
def build(s):
    from mosq import env
    env('interior',.16,rot=1.,sat=1.2,ex=.06); s.cycles.max_bounces=5; s.cycles.transmission_bounces=3; m=mat_enamel(); V0,F0=tooth_vf(0.); C=tooth_col(V0); d=np.linalg.norm(V0-HC_,axis=1)*(1+.12*fbm(V0*2,2)); k=ss(.74,.62,d)[:,None]; C=C*(1-k)+np.array([.62,.86,1.])*k; tooth_obj('tw',V0,F0,C,m); mouth_set(m,back=(.05,.16,.42),gum=(.90,.18,.40)); r=np.random.default_rng(2)
    light('AREA',(-6,-9,8),380,(.70,.85,1.),1.4,look=(0,-2,.5)); light('AREA',(6,-9,2),260,(1.,.80,.62),1.8,look=(0,-3,-.5)); light('AREA',(0,5,7),620,(.30,.50,1.),3,look=(0,-1,.8))
    from PIL import Image,ImageDraw,ImageFont
    f_=f'{HERE}/tex/evict8.png'
    if not os.path.exists(f_): im=Image.new('RGB',(900,420),(214,16,26)); d=ImageDraw.Draw(im); d.rectangle((16,16,884,404),outline=(255,255,255),width=14); d.text((450,210),'EVICTED!',font=ImageFont.truetype(f'{ROOT}/Anton.ttf',250),fill=(255,255,255),anchor='mm'); im.save(f_)
    pl=plate('ev','evict8',1.9,.89); pl.location=(-.25,-1.98,.72); pl.rotation_euler=(.0,-.14,0)
    global G
    G=germs(); c=cam(30,2.6); lea=[princ('lea%d'%i,q,.35,coat=.5,bump=.4,bscale=14) for i,q in enumerate(((.45,.20,.07),(.85,.08,.12),(.05,.32,.75),(.95,.62,.05)))]; br=princ('brs',(1.,.72,.25),.18,metallic=1.); CS=[]
    for i,k in enumerate(('you','pink','blue','orange')):
        g=link(D.objects.new('cs'+k,None)); b=box('csb'+k,lea[i],(-.52,-.17,-.36),(.52,.17,.36),.07); b.parent=g; [setattr(box('cst'+k,br,(x-.05,-.185,-.37),(x+.05,.185,.37),.02),'parent',g) for x in (-.3,.3)]; th=np.linspace(0,np.pi,14); strands('csh'+k,np.stack([.17*np.cos(th),0*th,.36+.15*np.sin(th)],1)[None],np.full((1,14),.035),br,nseg=10).parent=g; CS.append(g)
    P=dict(you=(.15,-4.6,.95,.10),pink=(-1.65,-3.9,.80,.35),blue=(1.75,-3.7,.78,-.35),orange=(-.75,-2.9,.70,.15),violet=(1.05,-2.85,.62,-.1),teal=(-2.45,-2.7,.64,.4)); gzz=lambda x,y: -1.35+.42*math.exp(-((abs(((x+1.97)%3.95)-1.97)-1.97)/.8)**2)*math.exp(-(y/1.7)**2)*1.8+.20*float(fbm(np.array([[x,y,0.]])*.6,4)[0])-.045*max(abs(y)-1.2,0)**2
    for f in range(-1,N+2):
        t=f/FPS; a_=kf(t,(0,-.22),(3.,.14)); D_=kl(t,(0,8.0),(.2,6.9),(3.2,5.9)); lk=np.array([.10,-3.6,kf(t,(0,.35),(3.,-.15))]); cp=lk+np.array([math.sin(a_)*D_,-math.cos(a_)*D_,.05]); sh=shk(t,.012,8); key(c,f,cp+sh,lk+sh*.4,roll=.03*math.sin(t*1.5),up=(0,0,1)); keyv(c.data,'lens',f,32); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-[.15,-5.2,-.8])))
        for i,(k,(x,y,sc,rz)) in enumerate(P.items()): z=gzz(x,y)+.10; G[k].put(f,(x,y,z+.86*sc),eul=(0,.05*math.sin(t*2.+i),rz),scale=sc); i<4 and key(CS[i],f,(x+(.98,-.85,.90,-.85)[i]*sc*1.12,y-.25,z+.40*sc),eul=(0,.02*math.sin(t*2+i),rz+.1),scale=sc)
    nr=420; rp=np.stack([r.uniform(-6,6,nr),r.uniform(-8.6,3,nr),r.uniform(0,9,nr)],1); rm=glassy('rainm',(.9,.97,1.),ior=1.2,body=.35,mixc=(.75,.90,1.))
    def upd(f):
        t=f/FPS; s.frame_set(f); cp=np.array(c.location)
        for i,k in enumerate(G): G[k].set(t+i,mo=.06+.10*abs(math.sin(t*3+i)),wide=-.95,sq=.20+.03*math.sin(t*3+i),wob=.6,hands=((-1.15,-.35,-.42),(1.12,-.40,-.10)) if k in ('you','blue') else ((-1.08,-.40,-.10),(1.15,-.35,-.42)))
        z=(rp[:,2]-t*13.)%9.-1.4; P=np.stack([rp[:,0],rp[:,1],z],1); C=P[:,None]+np.linspace(0,1,4)[None,:,None]*np.array([.03,0,.42]); ok=(np.linalg.norm(P-cp,axis=1)>1.3); strands('rain',C,np.array([.004,.018,.022,.002])[None]*ok[:,None]+1e-6,rm,nseg=5)
    return upd
if __name__=='__main__': run('c9',build)
