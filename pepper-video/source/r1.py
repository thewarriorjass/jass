"""Shot 1: you are a glowing drop on the hottest pepper. Behind it: a giant with mirror sunglasses. The mouth opens, the pepper goes in.
Part 2 (frames from P0): the same giant looks at the pepper, shakes the head and puts it away."""
from hot import *
import r8,nose,head2,q1
from w2 import Finger,mat_finger
OP=float(os.environ.get('R1OPEN','1.95')); IN=float(os.environ.get('R1IN','2.75')); E1=int(os.environ.get('R1END','100')); P0=int(os.environ.get('R1P0','130')); N=int(os.environ.get('R1N','230')); SCL=.60
def build(s):
    env('sunset',1.05,rot=4.7,sat=1.6,ex=.05); s.cycles.transmission_bounces=4; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(4); H=r8.head(s); g=H['g']; H['tongue'].scale=(.74,.95,.36); r8.redden(H,-20,k=0.)
    pe,PV=pepper(); hd=link(D.objects.new('hold',None)); pe.parent=hd; pe.scale=(SCL,)*3; h=Juice(light_=1.6); i=np.argmin(np.linalg.norm(PV-np.array([.42,-1.5,.12]),axis=1)); HL=PV[i]*SCL+np.array([.03,-.10,.03])
    fm=mat_finger(); fg=[Finger(1,fm,.06,'fgA'),Finger(-1,fm,.06,'fgB')]
    for q,(lo,eu,sc) in zip(fg,(((.10,-.30,1.92),(.35,-.95,-.30),.62),((-.14,.38,1.75),(-.30,1.25,.15),.66))): q.o.parent=hd; q.o.location=lo; q.o.rotation_euler=eu; q.o.scale=(sc,)*3
    # juice running down from a small crack, tiny beads around it
    bn=26; ba=r.normal(0,1,(bn,3))*[.42,.0,.55]+PV[i]; bi=[int(np.argmin(np.linalg.norm(PV-np.array([a[0],-1.6,a[2]]),axis=1))) for a in ba]; bd=points('bead',PV[bi]*SCL+np.array([0,-.015,0]),np.exp(r.normal(-3.1,.4,bn)).clip(.02,.075),h.m); bd.parent=hd
    light('AREA',(-6,-15,6),760,(1,.84,.62),2.2,look=(0,-9,-2)); light('AREA',(7,-11,2),520,(.55,.72,1),2.,look=(0,-9,-2)); light('AREA',(-9,-7,8),1500,(1,.76,.50),3,look=(0,0,0)); light('AREA',(10,2,7),1500,(.50,.70,1),3,look=(0,0,0)); light('AREA',(0,9,10),1500,(1,.55,.35),3,look=(0,2,3)); c=cam(34,2.2)
    k=260; fp=np.stack([r.uniform(-7,7,k),r.uniform(-16,4,k),r.uniform(-9,8,k)],1); fr=np.exp(r.normal(-3.6,.4,k)).clip(.012,.05); mo=emit('mo',(1.,.72,.35),2.2)
    def hold(t):      # where the pepper is
        if t<E1/FPS+.5: return np.array([kf(t,(0,.35),(OP,.12),(IN,.0)),kf(t,(0,-9.6),(.6,-9.0),(OP,-7.6),(IN,-2.6),(E1/FPS,-.2)),kf(t,(0,-1.3),(OP,-1.55),(IN,-1.75),(E1/FPS,-1.9))+.05*math.sin(t*5)]),(kf(t,(0,.05),(OP,.30),(IN,.95)),.06*math.sin(t*2.2),kf(t,(0,-.35),(.5,.10),(OP,.0),(IN,.0)))
        u=t-P0/FPS; return np.array([kf(u,(0,1.0),(.9,1.3),(1.5,3.4),(2.4,9.5)),kf(u,(0,-4.6),(1.5,-5.6),(2.4,-6.4)),kf(u,(0,-1.9),(.9,-2.1),(1.5,-3.2),(2.4,-6.5))]),(.25+.05*math.sin(u*3),.1+.12*u,.2)
    for f in range(-1,N+2):
        t=f/FPS; A=f<P0-1; hp,he=hold(t); key(hd,f,hp,eul=he); s.frame_set(f); 
        if A:
            op=t>=OP; r8.vis(H['shut'],f,not op); r8.vis(H['open'],f,op); so=1+.07*math.exp(-max(t-OP,0)*9)*math.cos(max(t-OP,0)*26)*op; g.scale=(2-so,2-so,so); g.keyframe_insert('scale',frame=f); key(g,f,(0,0,0),eul=(kf(t,(0,-.04),(OP-.25,.12),(OP+.02,-.10),(OP+.35,.04),(IN,.02)),.05*math.sin(t*1.9),.10*math.sin(t*1.3)-.06))
            cp=np.array([kf(t,(0,1.35),(.45,1.55),(.45+(OP-.45)*.62,-1.55),(OP,-.95),(IN,-.10)),kf(t,(0,-12.1),(.45,-13.2),(OP,-13.0),(IN,-6.7),(E1/FPS,-3.6)),kf(t,(0,-.70),(.45,-.75),(.45+(OP-.45)*.62,-2.5),(OP,-2.0),(IN,-1.55),(E1/FPS,-1.9))]); lk=lerp(hp+np.array([.0,0,kf(t,(0,.0),(OP,.55))]),np.array([0,0,-2.0]),float(ss(OP-.1,IN,t))); rk=float(ss(1.0,1.35,t)*ss(IN-.2,OP+.3,t)); fd=lerp(float(np.linalg.norm(cp-hp))-.8,-cp[1]-1.2,rk); rl=kf(t,(0,.26),(.45,-.09),(.45+(OP-.45)*.62,.10),(OP,.05),(IN,-.04)); le=kf(t,(0,33),(.45,34),(OP,35),(IN,27)); ap=3.2; sh=shk(t,.012+.03*float(ss(OP,IN,t)),8)
        else:
            u=t-P0/FPS; r8.vis(H['shut'],f,True); r8.vis(H['open'],f,False); no=float(ss(.55,.75,u)*ss(2.6,2.3,u)); key(g,f,(0,0,0),eul=(.05,.03*math.sin(u*4)*no,.30*math.sin((u-.55)*2*math.pi*1.7)*no)); g.scale=(1,1,1); g.keyframe_insert('scale',frame=f); cp=np.array([kf(u,(0,-1.6),(2.6,.9)),kf(u,(0,-15.5),(2.6,-13.6)),-.6]); lk=np.array([.1,0,.4]); fd=-cp[1]-1.4; rl=.04; le=36; ap=3.; sh=shk(t,.02,6)
        key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,max(fd,.8)); keyv(c.data.dof,'aperture_fstop',f,ap); M=np.array(hd.matrix_world); wp=M[:3,:3]@HL+M[:3,3]; h.put(f,wp,.215*(1+.05*math.sin(t*9)),cam=cp)
    bpy.context.view_layer.update()
    def upd(f): t=f/FPS; h.shape(t,wob=.10); s.frame_set(f); cp=np.array(c.location); P=fp+np.stack([.3*np.sin(t*1.1+fp[:,1]),0*fp[:,0],.3*np.sin(t*.9+fp[:,0])],1); points('mot',P,fr*(np.linalg.norm(P-cp,axis=1)>2.)+1e-5,mo)
    return upd
if __name__=='__main__': run('r1',build)
