"""Shot 2: she flies along the glowing trail of your breath, banks past the lens and slams down on the skin."""
from cells import *
N=60; LAND=1.30
FL=np.array([(.75,-1.35,-1.25),(-.75,-1.30,-1.30),(1.55,.15,-1.55),(-1.55,.25,-1.50),(1.35,2.15,.35),(-1.40,2.10,.45)],float)
def pose(t):
    u=float(ss(LAND-.45,LAND,t)); w=1-u; p=np.array([.55*math.sin(t*5.2)*w,.30*math.sin(t*3.1+1)*w,.35*math.sin(t*6.4+.5)*w-.25*math.exp(-max(t-LAND,0)*9)*math.cos(max(t-LAND,0)*26)*(t>=LAND)*1.]); return p,(.10*w+.16*math.sin(t*6)*w+.12*u,-.40*math.cos(t*5.2)*w,-.22*math.cos(t*5.2)*w)
def gz(t): return -1.72 if t>=LAND else -1.72-34*(LAND-t)**1.55*(.55)
def build(s):
    env('sunrise',.95,rot=2.75,sat=1.55,tint=(.62,.86,1.25),ex=.12); W=bpy.context.scene.world.node_tree; mp=[n for n in W.nodes if n.type=='MAPPING'][0]; sk=Skin2(n=520,ext=15.,pw=1.7); hr=sk.hairs(k=110,free=1.6); hr.parent=sk.o; m=Mosq(); B=m.B; c=cam(30,1.8); r=np.random.default_rng(4)
    light('AREA',(-4,-4,4),420,(.70,.90,1),1.5,look=(0,-.4,0)); light('AREA',(5,1.5,3),620,(1,.72,.40),1.5,look=(0,0,0)); light('AREA',(-2,5,2),460,(.45,.75,1),1.6,look=(0,0,0)); light('AREA',(0,-5,-3),130,(.5,.8,1),2.,look=(0,0,0))
    # the scent trail: glowing wavy ribbons and mist that streams towards her
    fog=mat_fog(a=.115,s_=.95,c=(.50,.84,1.)); nf=90; fp=np.stack([r.normal(0,1.6,nf),r.uniform(-9,9,nf),r.normal(-.2,1.5,nf)],1); fr=r.uniform(.45,1.25,nf); bpy.context.scene.cycles.transparent_max_bounces=24
    ne=700; ep=np.stack([r.normal(0,1.5,ne),r.uniform(-11,11,ne),r.normal(-.2,1.4,ne)],1); em=emit('mist',(.62,.93,1),3.2); er=np.exp(r.normal(-4.6,.45,ne)).clip(.004,.026); V0=17.
    for f in range(-1,N+2):
        t=f/FPS; p,e_=pose(t); key(B,f,p,eul=e_); fl=float(ss(LAND+.34,LAND+.05,t)); m.wing(f,.12+.85*fl,.95*math.sin(f*2.4)*fl+.10*fl); key(sk.o,f,(0,((t*V0)%5.) if t<LAND else (LAND*V0)%5.,gz(t))); q=max(t-LAND,0); hit=math.exp(-q*7)*(t>=LAND); u_=float(ss(LAND-.35,LAND+.15,t)); a=lerp(-.55+.75*t,.50,u_); D_=lerp(4.3-1.1*math.sin(t*3),4.2,u_)-.8*float(ss(LAND+.1,N/FPS,t)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,lerp(-.10+.45*math.sin(t*4+.6),-.55,u_)]); lk=np.array([.05,-.35,-.05-.35*u_]); sh=shk(t,.045+.22*hit,13); key(c,f,cp+sh,lk+sh*.5,roll=.35*math.sin(t*4.2+.4)*(1-u_)-.10*u_,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-(p+[0,-.95,0])))); mp.inputs['Rotation'].default_value[2]=2.75-.55*min(t,LAND); mp.inputs['Rotation'].keyframe_insert('default_value',index=2,frame=f)
    def upd(f):
        t=f/FPS; s.frame_set(f); M=B.matrix_world.copy(); d=float(ss(LAND-.16,LAND,t)); L=np.array([M@Vector(FL[i]+[.06*math.sin(t*31+i),.05*math.cos(t*27+i*2),.06*math.sin(t*23+i)]) for i in range(6)]); G=FEET*[1,.95,1]+np.array([0,.15,-1.72+.02]); m.legs(L*(1-d)+G*d,M,knee=.45+.55*d); m.mouth(0.); go=float(ss(LAND+.1,LAND-.25,t))
        P=fp.copy(); P[:,1]=(P[:,1]+t*V0*.8+9)%18-9; sw=P[:,1]*.45+t*3; x,z=P[:,0].copy(),P[:,2].copy(); P[:,0]=x*np.cos(sw)-z*np.sin(sw)*.9; P[:,2]=x*np.sin(sw)*.9+z*np.cos(sw)-.1; points('fogp',P,fr*(.25+.75*go)*ss(9,6,np.abs(P[:,1])),fog,vel=np.tile([0,V0*.8/FPS*go,0],(nf,1)))
        P=ep.copy(); P[:,1]=(P[:,1]+t*V0+11)%22-11; P[:,0]+=.25*np.sin(P[:,1]*.9+ep[:,2]*3); P[:,2]+=.25*np.cos(P[:,1]*.8+ep[:,0]*2); points('mist',P,er*(.2+.8*go),em,vel=np.tile([0,V0/FPS*(1 if t<LAND else .05),0],(ne,1)))
    return upd
if __name__=='__main__': run('p2',build)
