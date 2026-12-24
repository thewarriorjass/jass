"""Shot 10: the burst, then time almost stops inside a cloud of sunlit droplets."""
from w import *
import nose,head2
N=104
def tau(t): # explosive start, then slow motion that never fully freezes
    return .62*(1-math.exp(-t*9))+.115*t
def build(s):
    world((1,1,1),.80,f'{HERE}/tex/garden2.hdr',rot=.55); s.view_settings.exposure=.06; s.cycles.transmission_bounces=5; s.cycles.max_bounces=6; head2.dress(); o=nose.make(flare=1.1,open_=.85,puff=.2,flush=.18,res=.06,box=((-5.4,-2.0,-7.6),(5.4,5.6,6.6)),cache=f'{HERE}/tex/face_open_v4.npz')
    mo=ico('mouth',princ('mo',(.20,.012,.02),.4,coat=.5),4); mi=inst(mo); mi.location=(0,.55,-2.2); mi.scale=(.95,.6,.7); tn=ico('tongue',princ('ton',(.80,.18,.18),.35,coat=.8,sss=.3,bump=.5,bscale=16),4); ti=inst(tn); ti.location=(0,.18,-2.72); ti.scale=(.62,.55,.26)
    tm=princ('teeth',(.95,.90,.80),.18,coat=1); tt=ico('tooth',tm,3)
    for i in range(-3,4): q=inst(tt); q.location=(i*.205,.10+.022*i*i,-1.80+.015*i*i); q.scale=(.115,.07,.16)
    light('AREA',(-4,-6,4),700,(1,.78,.50),2.2,look=(0,0,0)); light('AREA',(5,2,3),900,(1,.92,.70),2.5,look=(0,-4,-2)); light('AREA',(4,-6,-5),260,(.40,.68,1),3,look=(0,-2,-1))
    r=np.random.default_rng(21); n=3400; src=np.where(r.random(n)[:,None]<.72,np.stack([r.normal(0,.22,n),np.full(n,-.35),-2.15+r.normal(0,.12,n)],1),np.stack([np.sign(r.normal(size=n))*.42,np.full(n,-.55),np.full(n,-.75)],1)); d=np.stack([r.normal(0,.24,n),-np.ones(n),r.normal(-.10,.22,n)],1); v=12.5*np.exp(r.normal(-.55,.55,n)); vel=d*v[:,None]; R=np.exp(r.normal(-3.75,.62,n)).clip(.007,.15)*(.75+.5*(v<7)); g=r.random(n)<.13
    wa=glassy('water',(.93,.985,1),body=.045,mixc=(.75,.92,1)); sn=glassy('snotg',(.72,.95,.25),body=.42,mixc=(.52,.80,.08)); mist=emit('mist',(.92,.97,1),1.4); k=7000; md=np.stack([r.normal(0,.30,k),-np.ones(k),r.normal(-.12,.27,k)],1)*(12*r.uniform(.05,1,k)**.8)[:,None]; mr=r.uniform(.0022,.0075,k)
    # ligaments: stretched strings of fluid with beads
    ks=64; lv=np.stack([r.normal(0,.20,ks),-np.ones(ks),r.normal(-.08,.18,ks)],1)*(r.uniform(2.5,9,ks))[:,None]; ld=r.normal(0,1,(ks,3)); ld[:,1]*=1.6; ld/=np.linalg.norm(ld,axis=1,keepdims=True); ll=r.uniform(.3,1.1,ks); ph=r.uniform(0,6.28,(ks,3)); u=np.linspace(0,1,26); gl=np.arange(ks)%3==0
    po=inst(pollen(mat_pollen()),'pollen'); c=cam(40,1.3)
    G=np.array([0,0,-.10])
    def X(sr_,ve,tq): return sr_+ve*tq+G*tq*tq*3
    for f in range(-1,N+2):
        t=max(f,0)/FPS; T=tau(t); a=kf(t,(0,-.10),(.35,.18),(3.6,.70)); D_=kf(t,(0,4.3),(.30,8.2),(3.6,6.7)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_-.6,kf(t,(0,-3.6),(.3,-4.2),(3.6,-3.0))]); sh=shk(t,.012+.20*math.exp(-t*6),12); key(c,f,cp+sh,np.array([-.35*min(t*1.2,1.),-1.9,-2.0])+sh*.6,roll=kf(t,(0,.25),(.35,-.10),(3.6,.12)))
        pp=np.array([.45,-.4,-1.5])+np.array([.10,-1,.02])*6.3*T; key(po,f,pp,eul=(T*9+t*.8,T*7,t*.5),scale=.24); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(pp-cp)))
    def upd(f):
        t=f/FPS; T=tau(t); dT=(tau(t+.5/FPS)-tau(max(t-.5/FPS,0))); p_=X(src,vel,T); w=.006*np.sin(t*9+np.arange(n))[:,None]
        cp=np.array(D.objects['cam'].location); s.frame_set(f); cp=np.array(D.objects['cam'].location); far=np.linalg.norm(p_-cp,axis=1)>1.05; rr=R*far*(1+.10*np.sin(t*14+np.arange(n))); points('wat',p_[~g],rr[~g],wa,vel=(vel*dT)[~g]); points('sno',p_[g],rr[g]*1.2,sn,vel=(vel*dT)[g]); mp=np.array([0,-.35,-2.05])+md*T; points('mis',mp,mr*(np.linalg.norm(mp-cp,axis=1)>.9),mist,vel=md*dT)
        C=[];Q=[];
        for i in range(ks): e=min(1,T*2.2); base=np.array([0,-.35,-2.0])+lv[i]*T+G*T*T*3; off=np.stack([np.sin(u*6+ph[i,0]+t*1.7),np.sin(u*5+ph[i,1]+t*1.3),np.cos(u*7+ph[i,2]+t*1.5)],1)*.085*ll[i]; C.append(base+ld[i]*((u-.5)*ll[i]*e)[:,None]+off*e); ok=np.linalg.norm(base-cp)>1.6; Q.append(ok*(.007+.030*np.abs(np.sin(u*10+ph[i,1]))**4+.060*np.exp(-((u-.96)/.055)**2)+.050*np.exp(-((u-.04)/.055)**2)))
        C,Q=np.array(C),np.array(Q); strands('l1',C[~gl],Q[~gl],wa,nseg=9); strands('l2',C[gl],Q[gl],sn,nseg=9); velocity(D.meshes['l1'],np.repeat((lv*dT)[~gl],26*9,0)); velocity(D.meshes['l2'],np.repeat((lv*dT)[gl],26*9,0))
    return upd
if __name__=='__main__': run('s10',build)
