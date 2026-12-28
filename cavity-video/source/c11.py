"""The toothbrush: a forest of bristles and a tsunami of foam, the crew runs for its life."""
from c8 import *
N=130; HITB=E_('HITB','1.6')
def build(s):
    from mosq import env
    env('interior',.30,rot=2.0,sat=1.3,ex=.05); s.cycles.max_bounces=5; m=mat_enamel(); r=np.random.default_rng(5); gr,gz=ground(m,amp=.10,ext=16); X,Y,Fg=grid(100,90,-34,34,-6,70); b=D.meshes.new('back'); fast_mesh(b,np.stack([X,0*X+19-.012*X*X,Y],-1).reshape(-1,3),Fg); b.materials.append(mat_wet('backm',bs=2.,sss=.2,es=.12,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); link(D.objects.new('back',b)); colattr(b,(np.array([1.,.16,.34])*(1+.3*fbm(np.stack([X,Y,0*X],-1)*.3,3))[...,None]).reshape(-1,3))
    light('AREA',(-6,-7,9),520,(1,.95,.86),1.6,look=(0,0,.8)); light('AREA',(8,-4,5),420,(.35,.80,1.),2.5,look=(0,0,.8)); light('AREA',(0,14,12),1500,(1.,.85,.60),4,look=(0,2,1.5)); light('AREA',(0,-10,4.5),420,(1.,.86,.80),3.,look=(0,-3.5,0))
    # brush head: plate and tufts of bristles, hanging down, sweeping sideways
    BH=link(D.objects.new('BH',None)); pl=princ('plm',(.0,.55,.95),.18,coat=1.); b=box('bplate',pl,(-9,-2.4,5.4),(9,7.,7.2),.5); b.parent=BH; cols=((.98,.99,1.),(.02,.75,1.),(.98,.99,1.),(1.,.18,.45)); BM=[princ('bri%d'%i,q,.28,coat=.7,sss=.2) for i,q in enumerate(cols)]; tuft=[]; 
    for iy in range(5):
        for ix in range(12): tuft.append((-8.2+ix*1.5+.35*(iy%2),-1.7+iy*1.75,(ix+iy)%4))
    nb=34; TB_=[[],[],[],[]]
    for x,y,k in tuft: a=r.uniform(0,6.283,nb); q=.50*np.sqrt(r.random(nb)); TB_[k]+=[(x+q[i]*math.cos(a[i]),y+q[i]*math.sin(a[i]),r.uniform(-.15,.15)) for i in range(nb)]
    TB_=[np.array(q) for q in TB_]; vv=np.linspace(0,1,8)
    fm=D.materials.new('foam'); t=NT(fm); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; I['Base Color'].default_value=(.90,.98,1.,1); I['Roughness'].default_value=.16; I['Coat Weight'].default_value=1.; I['Subsurface Weight'].default_value=.4; I['Subsurface Radius'].default_value=(.6,.9,1.); I['Subsurface Scale'].default_value=.2; I['Emission Color'].default_value=(.75,.95,1.,1); I['Emission Strength'].default_value=.10; t.l(p.outputs[0],t.out.inputs[0]); nf=13000; fx=r.uniform(-9,9,nf); fu=r.random(nf); fh=r.random(nf); fr=np.exp(r.normal(-2.25,.60,nf)).clip(.035,.52); fp=r.uniform(0,6.28,nf); big=[inst(ico('bgb',glassy('bgm',(.95,1.,1.),rough=.0,ior=1.08,body=.10,mixc=(.8,.95,1.)),4) if i==0 else D.meshes['bgb'],'bg') for i in range(46)]; bp=np.stack([r.uniform(-4.5,4.5,46),r.uniform(-2,6,46),r.uniform(.5,5.5,46)],1); bs=r.uniform(.12,.60,46)
    RP=dict(you=(.35,-1.7,.95),pink=(-1.35,-.6,.84),blue=(1.75,-.1,.82),orange=(-.60,1.2,.80),violet=(1.1,2.2,.76),teal=(-2.2,2.0,.76)); global G
    G=germs(); c=cam(26,2.4); front=lambda t: kl(t,(0,7.2),(HITB,1.6),(HITB+.45,-2.6),(HITB+1.2,-6.0))
    for f in range(-1,N+2):
        t=f/FPS; sw=1.5*math.sin(t*2*math.pi*2.3); key(BH,f,(sw,front(t)+1.6+.9*(t<HITB),.0),eul=(0,.05*math.sin(t*14.4+1),0)); q=t-HITB
        for i,(k,(x,y,sc)) in enumerate(RP.items()):
            y1=y-.45*t; ca=max(0,(y1-front(t))+.6); lift_=min(ca,3.)*.55; runner(G,k,f,t,x*(1+.05*t)+.5*sw*min(ca,1),y1-ca*.9,gz(x,y)+lift_,sc,i,-.12*x+ca*2.2*(1 if i%2 else -1))
        cp=np.array([kf(t,(0,1.2),(3.,-.8)),-7.6-.3*t,kf(t,(0,.70),(HITB,.95),(3.5,1.9))]); lk=np.array([.1,0,kf(t,(0,2.5),(HITB,2.7),(3.5,2.5))]); sh=shk(t,.05+.06*math.sin(min(t,1.5)),11); key(c,f,cp+sh,lk+sh*.5,roll=.09*math.sin(t*3.1+1),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,23),(HITB,26))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-[.3,-1.8-.4*t,1.])))
        for i,o in enumerate(big): u=(bp[i,2]/6+t*.22)%1.; P=np.array([bp[i,0]+.4*math.sin(t*2+i),min(front(t)+bp[i,1]+.5,13),.4+u*6.5]); key(o,f,P,scale=float(bs[i]*(np.linalg.norm(P-cp)>1.6)+1e-4))
    def upd(f):
        t=f/FPS; F_=front(t); s.frame_set(f); cp=np.array(c.location); sv=2*math.pi*2.3*1.5*math.cos(t*2*math.pi*2.3)
        for i,k in enumerate(G): runpose(G,k,t,i)
        for j in range(4): B=TB_[j]; bend=-.055*sv; C=np.stack([B[:,0][:,None]+bend*vv[None]**2*1.2,B[:,1][:,None]+0*vv[None]+.25*vv[None]**2,5.45*(1-vv[None])+(.30+B[:,2])[:,None]*vv[None]],-1); o=strands('br%d'%j,C,np.full((len(B),8),.052),BM[j],nseg=5); o.parent=D.objects['BH']
        d=fu**1.5*8.; H=(3.9+.9*np.sin(fx*.9+t*2.)+.5*np.sin(fx*2.1-t*3))*np.clip(d/1.7,0,1)**.55*np.exp(-d*.05)*(1+.25*math.sin(t*6)); y=F_+d-1.1*np.sin(np.clip(d/1.7,0,1)*math.pi)*(fh>.55)+.22*np.sin(fx*2.7+t*4); z=H*(fh**.45)+.06+.12*np.sin(t*7+fp); P=np.stack([fx+.25*np.sin(t*5+fp)+.35*D.objects['BH'].location.x*(d<4),y,z],1); ok=(np.linalg.norm(P-cp,axis=1)>1.0+fr)*(y<18); points('foam',P,fr*(1+.15*np.sin(t*9+fp))*ok+1e-5,fm)
    return upd
if __name__=='__main__': run('c11',build)
