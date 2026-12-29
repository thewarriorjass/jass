"""Shot 13: the true story. A contest champion behind a hill of super-hot peppers; then the thunderclap: lightning hits the head."""
from hot import *
import r8
from brain import backdrop,bolts
TH_=float(os.environ.get('R13THUN','3.3')); CU=int(os.environ.get('R13CUT','78')); N=int(os.environ.get('R13N','150'))
def build(s):
    world((.02,.03,.10),1.); s.view_settings.exposure=.10; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(13); H=r8.head(s,hair=False,shirt=dict(col=(.02,.20,1.),col2=(1.,.75,.05))); g=H['g']; a=np.linspace(0,2*np.pi,120)
    cm1=princ('capm',(1.,.02,.03),.55,bump=.35,bscale=6.,coat=.15); cm2=princ('capb',(1.,.72,.02),.5,bump=.3,bscale=6.); cp_=ico('cap',cm1,6); V=nrm(np.array([v.co for v in cp_.vertices])); Z=np.where(V[:,2]<0,V[:,2]*.10,V[:,2]); P=np.stack([V[:,0]*4.28,V[:,1]*4.62,Z*4.25],1)*(1-.018*np.exp(-(np.sin(np.arctan2(V[:,1],V[:,0])*3)/.10)**2)*(V[:,2]>0))[:,None]; cp_.vertices.foreach_set('co',P.astype(np.float32).ravel()); cp_.update(); hb=inst(cp_,'cap'); hb.location=(0,4.45,4.55); hb.rotation_euler=(-.06,0,0)
    br_=ico('brim',cm2,5); V=nrm(np.array([v.co for v in br_.vertices])); P=V*np.array([3.35,3.5,.17]); P[:,2]-=.055*P[:,0]**2; br_.vertices.foreach_set('co',P.astype(np.float32).ravel()); br_.update(); b2_=inst(br_,'brim'); b2_.parent=hb; b2_.location=(0,-4.3,.42); b2_.rotation_euler=(.10,0,0); bt=inst(ico('btn',cm2,3),'btn'); bt.parent=hb; bt.location=(0,0,4.25); bt.scale=(.32,.32,.2); hb.parent=g
    pe,PV=pepper(); pe.location=(0,-99,0); K=[]; hill=[]
    for lay,(ny_,rad) in enumerate(((13,5.4),(10,4.0),(7,2.6),(3,1.1),(1,0.))):
        for k in range(ny_): b=k/ny_*6.283+lay*.5+r.normal(0,.1); hill.append((rad*math.cos(b),-9.6+rad*.62*math.sin(b),-9.6+lay*1.05))
    for p in hill:
        q=inst(pe.data,'hp'); q.location=np.array(p)+r.normal(0,.12,3); q.rotation_euler=(r.uniform(.9,2.2),r.uniform(-.5,.5),r.uniform(0,6.28)); q.scale=(r.uniform(.62,.80),)*3; K.append(q)
    top=K[-1]; top.rotation_euler=(.1,0,.4); top.scale=(.95,)*3; top.location=(0,-9.8,-3.9)
    for o in D.objects:
        if o.name.startswith(('pepst','pepcx')): o.hide_render=True
    st=[o for o in D.objects if 'pepst' in o.name or 'pepcx' in o.name]
    for o in st: q=o.copy(); bpy.context.collection.objects.link(q); q.parent=top; q.hide_render=False
    pl=ico('plate',princ('plm',(.96,.94,.90),.15,coat=1),6); V=nrm(np.array([v.co for v in pl.vertices])); pl.vertices.foreach_set('co',(V*np.array([7.4,5.0,.55])).astype(np.float32).ravel()); pl.update(); po=inst(pl,'plate'); po.location=(0,-9.6,-10.4); gl=strands('prim',np.stack([7.35*np.cos(a),-9.6+4.95*np.sin(a),0*a-10.25],1)[None],np.full((1,120),.16),princ('gold',(1.,.62,.08),.18,metallic=.9,coat=1),nseg=12,cap=False)
    b1=backdrop(cam(33,2.8),cols=((.01,.01,.06),(.015,.03,.20),(.03,.12,.62),(.20,.45,1.)),z=-60,sc=50); c=D.objects['cam']; b2=backdrop(c,cols=((.012,.004,.05),(.05,.012,.18),(.20,.05,.55),(.55,.30,1.)),z=-58,sc=50)
    # two soft spotlight beams
    fm=mat_fog('beam',(.75,.88,1.),.9,.16,1.2)
    for sx in (-1,1):
        me=ico(f'bm{sx}',fm,4); o=inst(me,'beam'); o.location=(sx*8,16,10); o.scale=(2.2,2.2,22); o.rotation_euler=(0,sx*.42,0)
    A1=light('AREA',(-8,-14,9),1500,(1,.86,.66),3,look=(0,-2,-1)); A2=light('AREA',(9,-8,5),1100,(.40,.60,1),3,look=(0,-2,0)); A3=light('AREA',(0,10,10),1700,(1,.75,.35),3,look=(0,2,3)); A4=light('AREA',(0,-16,-2),260,(1,.8,.7),3,look=(0,-6,-5)); BL=glow('POINT',(0,-2.,10.5),0,(.72,.62,1.),1.); lm=emit('zap13',(.80,.72,1.),11.)
    n=420; cp0=np.stack([r.uniform(-9,9,n),r.uniform(-13,8,n),r.uniform(-11,14,n)],1); cv=r.uniform(3,7,n); cc=[princ(f'cf{i}',q,.4,coat=.5,emis=q,es=.25) for i,q in enumerate(((1.,.05,.08),(1.,.72,.02),(.02,.75,1.),(1.,.20,.75)))]; CF=[Slush(n//4,m,f'cfm{i}',seed=20+i,sub=0) for i,m in enumerate(cc)]
    for q in CF: q.K=q.K*np.array([1,.75,.08])
    for f in range(-1,N+2):
        t=f/FPS; B=f>=CU-1; q=max(t-TH_,0); on=B and t>=TH_-1e-6; r8.vis(H['shut'],f,not on); r8.vis(H['open'],f,on); ch=math.sin(t*2*math.pi*2.6)
        if not B: key(g,f,(0,0,0),eul=(.05+.05*abs(ch),.03*ch,.08*math.sin(t*1.8))); w=CU/FPS; cp=np.array([kf(t,(0,4.6),(w,-2.2)),kf(t,(0,-19.),(.35,-22.),(w,-24.)),kf(t,(0,-6.2),(w,-1.6))]); lk=np.array([0,-3.,kf(t,(0,-5.2),(w*.6,-3.2),(w,-2.6))]); rl=kf(t,(0,.14),(w,-.03)); sh=shk(t,.02,8); fd=float(np.linalg.norm(cp-np.array([0,-9.,-4.]))) if t<w*.4 else lerp(float(np.linalg.norm(cp-np.array([0,-9.,-4.]))),-cp[1]-1.,float(ss(w*.4,w*.65,t)))
        else:
            sk=.05*on*math.exp(-q*1.2); wob=.02*float(ss(CU/FPS+.2,TH_,t)); key(g,f,((sk+wob)*1.4*math.sin(t*89),0,-.35*math.exp(-q*6)*on),eul=(-.12*on+(sk+wob)*math.sin(t*83),(sk+wob)*math.sin(t*97),.10*(1-on)+sk*math.sin(t*71))); cp=np.array([kf(t,(CU/FPS,2.4),(TH_,.8),(N/FPS,-1.6)),kf(t,(CU/FPS,-14.),(TH_-.02,-12.4),(TH_+.14,-20.),(N/FPS,-17.)),kf(t,(CU/FPS,1.4),(TH_,1.8),(TH_+.14,.2),(N/FPS,.8))]); lk=np.array([0,0,kf(t,(CU/FPS,1.0),(TH_,1.4),(TH_+.14,3.2),(N/FPS,2.6))]); rl=.05*math.sin(t*2)+.10*math.exp(-q*4)*on; sh=shk(t,.02+.6*math.exp(-q*4)*on,13); fd=-cp[1]-1.
        for o in K+[po,gl]+[x for x in D.objects if x.parent is top]: o.hide_render=B; o.keyframe_insert('hide_render',frame=f)
        b1.hide_render=B; b2.hide_render=not B; [x.keyframe_insert('hide_render',frame=f) for x in (b1,b2)]
        key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,fd); dk=.42 if B else 1.; keyv(A1.data,'energy',f,1500*dk); keyv(A2.data,'energy',f,1100*(1.2 if B else 1)); keyv(A3.data,'energy',f,1700*dk); keyv(BL.data,'energy',f,(2600*math.exp(-q*2.2)+500)*on)
    ear=np.array([0,3.9,8.9])
    def upd(f):
        t=f/FPS; B=f>=CU; q=max(t-TH_,0); on=B and t>=TH_-1e-6; r8.redden(H,(-9+12*float(ss(CU/FPS,TH_,t))) if (B and not on) else (20 if on else -20),k=.85 if B else 0.,hot=.02 if B else 0.); s.frame_set(f); cp=np.array(c.location)
        P=cp0.copy(); P[:,2]=(cp0[:,2]-cv*t)%25-11; P[:,0]+=.6*np.sin(t*2.6+cp0[:,1]); ok=(not B)*(np.linalg.norm(P-cp,axis=1)>4.5)
        for i,qf in enumerate(CF): sl=slice(i*(n//4),(i+1)*(n//4)); qf.set(P[sl],.20*ok[sl]+1e-5,spin=t*cv[sl]*1.7)
        rz=np.random.default_rng(f//3); k=7; en=np.stack([rz.normal(0,1.7,k),rz.normal(1.8,1.4,k),0*np.arange(k)+8.0],1); en[0]=ear; st_=np.stack([rz.normal(0,5.5,k),rz.uniform(2,8,k),0*np.arange(k)+22.],1); st_[0]=[1.5,4,23]; bolts('b13',st_,en,lm,f//3+40,w=(.16*math.exp(-q*.9)+.03) if on else 1e-4,amp=.20); a2=rz.uniform(0,6.28,8); p2=np.stack([4.7*np.sin(a2),4.2-4.4*np.cos(a2),rz.uniform(1,7,8)],1); bolts('b13b',p2,p2+rz.normal(0,1.7,(8,3)),lm,f//2+9,w=.05 if on else 1e-4)
    return upd
if __name__=='__main__': run('r13',build)
