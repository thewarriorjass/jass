"""Shot 1: you land on a blue slushy at the beach. Behind it sits a giant thirsty person. The straw slams down."""
from ice import *
import nose,head2
N=150; LND=.27; STAB=float(os.environ.get('STAB','3.60')); RACK=float(os.environ.get('RACK','1.75'))
SX=np.array([1.75,.55])
def zs(x,y): x=np.asarray(x,float); y=np.asarray(y,float); r2=x*x+(y-.4)**2; return -.62-.040*r2+.20*noise(np.stack([x*.55,y*.55,x*0],-1),3)+.10*noise(np.stack([x*1.3,y*1.3,x*0],-1),5)
def group(fn):
    a=set(D.objects); fn(); e=link(D.objects.new('grp',None)); 
    for o in set(D.objects)-a-{e}:
        if o.parent is None: o.parent=e
    return e
NC=(0,4.83); NR=(2.285,2.315)
def torso(col=(1.,.62,.02),col2=(1.,.30,.02)):
    """neck, shoulders and a bright t-shirt under the head"""
    a=np.linspace(0,1,20); ph=np.linspace(0,2*np.pi,72,endpoint=False); z=-7.40-3.4*a; k=(1+.02*a+.35*a**4)[:,None]; NV=np.stack([NR[0]*np.cos(ph)*k,NC[1]+.25*a[:,None]+NR[1]*np.sin(ph)*k,z[:,None]+0*ph],-1).reshape(-1,3); i=np.arange(20*72).reshape(20,72); p_,q_=i[:-1],i[1:]; F=np.stack([p_,q_,np.roll(q_,-1,1),np.roll(p_,-1,1)],-1).reshape(-1,4); me=D.meshes.new('neck'); fast_mesh(me,NV,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); me.materials.append(nose.skin('neckm')); colattr(me,nose.colour(NV,None,(.80,.41,.26))); link(D.objects.new('neck',me)); t=princ('tee',col,.75,bump=.35,bscale=3.); o=ico('tee',t,5); V=nrm(np.array([v.co for v in o.vertices])); P=np.sign(V)*np.abs(V)**.80*np.array([8.6,3.9,6.5]); P[:,2]-=.055*P[:,0]**2*(P[:,2]>0); P=P+(.22*fbm(P*.45,3))[:,None]*V; P+=np.array([0,5.1,-14.7]); o.vertices.foreach_set('co',P.astype(np.float32).ravel()); o.update(); inst(o,'tee'); b=np.linspace(0,2*np.pi,80); strands('collar',np.stack([2.62*np.cos(b),5.05+2.62*np.sin(b),-8.55+.50*np.sin(b)],1)[None],np.full((1,80),.26),princ('col2',col2,.7),nseg=14)
def person(op=0.,flare=0.,**k): return group(lambda:(torso(**k),head2.dress(),nose.make(res=.055,name='fS',open_=op,cache=f'{HERE}/tex/face0_v4.npz' if op==0 else f'{HERE}/tex/face_op{op}_v6.npz',box=((-5.4,-2.0,-7.6),(5.4,5.6,6.6)),hairs=False)))
def open_face(g):
    """the same face with a wide open mouth, hidden until it is needed. Returns its objects"""
    a=set(D.objects); f2=nose.make(flare=1.0,open_=2.0,puff=.1,flush=.18,res=.06,box=((-5.4,-2.0,-7.6),(5.4,5.6,6.6)),cache=f'{HERE}/tex/face_scream_v7.npz',hairs=False,name='fO'); me=f2.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float)
    cav=ss(.10,-.02,nose.ell(V,(0,.35,-2.62),(1.02,1.9,.98)))*ss(-.42,-.18,V[:,1])*(V[:,1]<2.6); C_=np.empty(len(V)*4,np.float32); at=me.attributes['Col'].data; at.foreach_get('color',C_); C_=C_.reshape(-1,4); C_[:,:3]=C_[:,:3]*(1-cav[:,None])+np.array([.16,.008,.016])*cav[:,None]; at.foreach_set('color',C_.ravel())
    mo=inst(ico('mouthO',princ('moO',(.20,.012,.02),.4,coat=.5),4)); mo.location=(0,3.2,-2.55); mo.scale=(1.12,.62,1.15); ti=inst(ico('tongueO',princ('tonO',(.86,.16,.20),.35,coat=.8,sss=.3,bump=.5,bscale=16),4)); ti.location=(0,.30,-3.28); ti.scale=(.70,.85,.34); tt=ico('toothO',princ('teethO',(.95,.92,.85),.18,coat=1),3)
    for i in range(-3,4):
        for P,S in (((i*.225,.02+.035*i*i,-1.80-.02*i*i),(.125,.08,.23)),((i*.20,.06+.035*i*i,-3.42+.035*i*i),(.11,.08,.17))): q=inst(tt); q.location=P; q.scale=S
    new=[o for o in D.objects if o not in a]
    for o in new:
        if o.parent is None: o.parent=g
    return new
class Mound:
    def __init__(s,n=8200,ext=7.5,seed=4,hero=.0):
        r=np.random.default_rng(seed); s.m=mat_slush(); s.sl=Slush(n,s.m,seed=seed); R=ext*np.sqrt(r.random(n))**1.15; a=r.uniform(0,6.283,n); s.x=R*np.cos(a); s.y=.4+R*np.sin(a)*1.1; s.S=np.exp(r.normal(-1.98,.40,n)).clip(.05,.40); s.z=zs(s.x,s.y)+r.uniform(-.12,.12,n); s.ph=r.uniform(0,6.28,n); s.r=r; s.n=n
        X,Y=np.meshgrid(np.linspace(-9,9,120),np.linspace(-9,9,120),indexing='ij'); i=np.arange(119)[:,None]*120+np.arange(119)[None]; F=np.stack([i,i+120,i+121,i+1],-1).reshape(-1,4); me=D.meshes.new('syr'); fast_mesh(me,np.stack([X,Y,zs(X,Y)-.03],-1).reshape(-1,3),np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); me.materials.append(mat_syrup()); s.syr=link(D.objects.new('syr',me))
def ring(r=8.3,z=-2.0,m=None):
    a=np.linspace(0,2*np.pi,200); return strands('cuprim',np.stack([r*np.cos(a),.4+r*1.05*np.sin(a),0*a+z],1)[None],np.full((1,200),.16),m or glassy('cupm',(.96,.98,1),body=.12,mixc=(1,1,1)),nseg=14)
def build(s):
    env('sunset',1.0,rot=4.7,sat=1.55,ex=.06); s.cycles.transmission_bounces=4; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=12
    M=Mound(); h=Ice(light_=7.); ring(); ch=cherry(); ch.location=(-3.1,3.6,.05); ch.scale=(1.45,)*3; ch.rotation_euler=(.25,-.35,.4); st=tube('st',mat_straw_out(k=.75,es=.05),r=1.12,wall=.10,L=26,cut=.0); r=np.random.default_rng(8)
    n0=set(D.objects); g=person(); g.location=(1.2,23,4.2); shut=[o for o in D.objects if o not in n0 and o.name.startswith('fS')]; assert len(shut)==1; opn=open_face(g); OPN=STAB-.86
    light('AREA',(-5,-4,5),620,(1,.84,.64),1.6,look=(0,0,0)); light('AREA',(6,3,3.5),700,(.45,.78,1),1.6,look=(0,0,0)); light('AREA',(0,6,5),500,(1,.60,.45),2.,look=(0,0,0)); light('AREA',(-14,6,16),5200,(1,.74,.50),5,look=(1,22,5)); light('AREA',(18,14,12),4200,(.50,.70,1),5,look=(1,22,5)); c=cam(34,2.0)
    ne=170; ea=r.uniform(0,6.283,ne); ev=np.stack([np.cos(ea)*r.uniform(.8,3.4,ne),np.sin(ea)*r.uniform(.5,2.6,ne),r.uniform(2.4,6.8,ne)],1); es_=np.exp(r.normal(-2.35,.45,ne)).clip(.03,.24); ej=Slush(ne,M.m,'ej',seed=9); et=np.where(np.arange(ne)<50,LND,STAB); e0=np.where((np.arange(ne)<50)[:,None],np.array([0,0,-.3]),np.array([SX[0],SX[1],-.5])); ev[:50]*=.72; ew=r.uniform(4,16,ne)
    dr=[np.stack([np.cos(ea)*r.uniform(.3,1.1,ne)*1.1,np.sin(ea)*r.uniform(.3,1.,ne)*1.1,r.uniform(.5,1.3,ne)],1)*r.uniform(2,6.5,ne)[:,None],np.exp(r.normal(-3.2,.4,ne)).clip(.015,.09)]; dm=glassy('dw',(.55,.85,1),body=.15,mixc=(.15,.55,1))
    def pos(t):
        q=max(t-STAB,0); u=min(t/LND,1); p=np.array([-.55*(1-u),-.25*(1-u),.18+1.05*(1-u*u)]); b=.26*abs(math.sin((t-LND)*8.5))*math.exp(-(t-LND)*5) if t>LND else 0; p[2]+=b+.02*math.sin(t*5)*(t>LND)
        if q>0: p=p+np.array([-1.5*(1-math.exp(-q*3.5)),-.5*(1-math.exp(-q*3)),max(3.6*q-6.0*q*q,-.05)])
        return p
    for f in range(-1,N+2):
        t=f/FPS; p=pos(t); q=max(t-STAB,0); la=max(0,1-t/LND); w=(.20-1.3*la+.10*math.sin(t*2.1)-5.*(1-math.exp(-q*2)),.42+.9*la+.10*math.sin(t*1.7)-3.*(1-math.exp(-q*2)),.55*t+.8*la+.3)
        sz=kf(t,(STAB-.30,11.),(STAB,-.95)) if t<STAB else -.95+.10*math.exp(-q*9)*math.cos(q*40); sz=11-(11.95)*min(1,max(0,(t-STAB+.26)/.26))**1.4 if t<STAB else sz; key(st,f,(SX[0]-.17*sz*0,SX[1],sz),eul=(-.05,.16+.02*math.exp(-q*8)*math.sin(q*50),t*.05))
        rk=float(ss(RACK,RACK+.28,t)*ss(STAB-.12,STAB-.40,t)); a=kf(t,(0,-.62),(RACK,-.10),(STAB,.16),(N/FPS,.30)); D_=kf(t,(0,3.6),(.35,5.4),(RACK,4.9),(STAB-.3,5.0),(STAB+.4,5.8),(N/FPS,5.2)); lk=np.array([.05,0,.35])+np.array([.25,0,1.15])*float(ss(RACK-.2,RACK+.35,t))+np.array([.1,0,.0])*float(ss(STAB-.3,STAB,t)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,1.7),(RACK,.85),(RACK+.5,.42),(STAB,.55),(N/FPS,1.0))]); sh=shk(t,.010+.13*math.exp(-q*6)*(t>=STAB)+.07*math.exp(-max(t-LND,0)*9)*(t>=LND),11); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.20),(.5,-.05),(RACK+.4,.06),(STAB,-.03),(N/FPS,.12)),up=(0,0,1))
        gy=kf(t,(0,30.),(RACK,24.),(OPN-.22,21.5),(OPN+.30,14.2),(STAB,12.6),(N/FPS,12.2)); wo=t>=OPN; so=1+.07*math.exp(-max(t-OPN,0)*9)*math.cos(max(t-OPN,0)*26)*wo
        for o_ in shut+opn: o_.hide_render=(o_ in shut)==wo; o_.keyframe_insert('hide_render',frame=f)
        g.scale=(2-so,2-so,so); g.keyframe_insert('scale',frame=f); key(g,f,(1.3+.25*math.sin(t*1.3),gy,kf(t,(0,3.6),(OPN-.22,4.3),(OPN+.30,4.5),(STAB,4.5),(N/FPS,4.2))),eul=(kf(t,(0,-.05),(OPN-.22,.14),(OPN+.02,-.10),(OPN+.35,.10),(STAB,.14),(N/FPS,.22)),.05*math.sin(t*1.9)+.06,.12*math.sin(t*1.1)-.05)); keyv(c.data.dof,'focus_distance',f,lerp(float(np.linalg.norm(cp-p))-.4,gy-cp[1]-2.0,rk)); keyv(c.data.dof,'aperture_fstop',f,lerp(2.4,3.0,rk)); h.put(f,p,.80,eul=w,cam=cp)
    def upd(f):
        t=f/FPS; q=max(t-STAB,0); l=max(t-LND,0); d=np.hypot(M.x,M.y); dz=-.20*np.exp(-(d/.62)**2)*float(ss(LND-.03,LND+.05,t))*(1-.85*float(ss(STAB+.05,STAB+.3,t)))+.10*math.exp(-l*5)*np.sin(d*4-l*24)*np.exp(-d*.6)*(t>LND); ds=np.hypot(M.x-SX[0],M.y-SX[1]); dz=dz+(.42*np.exp(-((ds-1.35)/.42)**2)-.9*(ds<1.0))*float(ss(0,.07,q))+.20*math.exp(-q*5)*np.sin(ds*4-q*26)*np.exp(-ds*.45)*(q>0); M.sl.set(np.stack([M.x,M.y,M.z+dz],1),M.S*np.where((d<.42)&(t>LND-.05),.6,1))
        a=np.maximum(t-et,0); on=a>0; P=e0+ev*a[:,None]-np.array([0,0,9.5])*(a*a)[:,None]; gz=zs(P[:,0],P[:,1])+.05; P[:,2]=np.maximum(P[:,2],gz); ej.set(P,es_*on+1e-4,spin=ew*np.minimum(a,1.1)); A=np.array([SX[0],SX[1],-.4])+dr[0]*q-np.array([0,0,9.5])*q*q; A2=np.array([0,0,-.2])+dr[0]*.6*l-np.array([0,0,9.5])*l*l; W=np.where((np.arange(ne)<60)[:,None],A2,A); on=np.where(np.arange(ne)<60,(l>0)&(l<.8),(q>0)&(W[:,2]>-1.2)); points('drops',W,dr[1]*on+1e-5,dm,vel=((dr[0]*np.where(np.arange(ne)<60,.6,1)[:,None]-np.array([0,0,19.])*np.where(np.arange(ne)<60,l,q)[:,None])/FPS)*on[:,None])
    return upd
if __name__=='__main__': run('q1',build)
