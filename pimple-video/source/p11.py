"""Shot 11: POP. The head bursts and everything flies straight at the lens, the drop first."""
from w2 import *
N=34
r=np.random.default_rng(15); nb=190; TH=r.uniform(0,6.28,nb); CO=np.abs(r.normal(0,.34,nb)); CO[:26]*=.25; SP=r.uniform(5,13.5,nb)*(1-.35*CO); BO=r.uniform(0,.42,nb)**1.2; RR=np.exp(r.normal(-1.95,.42,nb)).clip(.06,.26)
AX=np.array([.05,-.76,.62]); AX/=np.linalg.norm(AX); U1=np.cross(AX,[1,0,0]); U1/=np.linalg.norm(U1); U2=np.cross(AX,U1); O=np.array([0,-.05,1.70])
DIR=AX[None]*np.cos(CO)[:,None]+(U1[None]*np.cos(TH)[:,None]+U2[None]*np.sin(TH)[:,None])*np.sin(CO)[:,None]
def pos(t): q=np.maximum(t-BO,0); L=(1-np.exp(-q*1.5))/1.5; return O+DIR*(SP*L)[:,None]-np.array([0,0,3.2])*(q*q)[:,None]+.06*np.sin(t*20+TH)[:,None]*U1,q
def build(s):
    outside(rot=1.2,w=.55,ex=.03,warm=1.1,cool=1.3); sk=Skin(); sk.colour(red=1.1,head=.55,hr=.5,pale=.7); m=mat_finger(); F=[Finger(sd,m) for sd in (1,-1)]; c=cam(23,None); pm=mat_pus('pus11',(.96,.74,.24),(1.,.92,.56),.4,.10); me=D.meshes.new('goo'); me.materials.append(pm); link(D.objects.new('goo',me)); he=Hero(); g=mat_gold('oil',.36)
    G=np.stack(np.meshgrid(np.arange(-3.2,3.2,.075),np.arange(-5.4,1.4,.075),np.arange(.6,6.0,.075),indexing='ij'),-1); CP=np.array([.25,-4.55,4.35])
    k=900; a=r.uniform(0,6.28,k); co=np.abs(r.normal(0,.50,k)); d=AX[None]*np.cos(co)[:,None]+(U1[None]*np.cos(a)[:,None]+U2[None]*np.sin(a)[:,None])*np.sin(co)[:,None]; v=d*r.uniform(3,17,k)[:,None]; rr=np.exp(r.normal(-3.3,.55,k)).clip(.010,.12); go=r.random(k)<.35; bo=r.uniform(0,.35,k)
    hl=glow('POINT',(0,0,0),30,(1,.55,.1),.3); FL=light('POINT',(0,-.2,2.0),0,(1,.80,.45),.4)
    for f in range(-1,N+2):
        t=f/FPS; q=max(t,0); sh=shk(t+1,.30*math.exp(-q*3.5),14); key(c,f,CP+np.array([.10*t,-.5*q,.3*q])+sh*.8,np.array([0,-.15,1.75])+sh*.4,roll=-.12+.35*q+sh[0]*.3,up=(0,0,1)); L=(1-math.exp(-q*1.7))/1.7; hp=O+AX*(6.6*L)+np.array([.30*math.sin(q*6),.0,.0])+[-.12,.1,.1]; he.put(f,hp,.30+.12*min(1,q*4)); key(hl,f,hp+[0,-.3,.5]); keyv(FL.data,'energy',f,260*math.exp(-q*6))
        for sd,o in zip((1,-1),F): b=.35*(1-math.exp(-q*9)); key(o.o,f,(sd*(1.02+b),-.05,1.02+.05*b),eul=(-.12,sd*(.02+.25*b),0),scale=1.15)
    def upd(f):
        from skimage.measure import marching_cubes
        t=f/FPS+.022; sk.set(g=1.0-.15*float(ss(0,.5,t)),head=.05,hr=.5,sq=1-.35*float(ss(0,.4,t)),pit=.20*float(ss(0,.1,t)),pr=.30,ripple=.9*math.exp(-t*4),rt=t); P,q=pos(t); al=(q>0)&(np.linalg.norm(P-CP,axis=1)>1.9); R=RR*(1+.12*np.sin(t*25+TH)); Pl=P[al]; Rl=R[al]
        base=[O+np.array([0,0,-.25])]; br=[.42]
        for j in range(18): z=j*.20*min(1,t*9); base.append(O+AX*z+.10*np.sin(j*.8+t*30)*U1+.08*np.cos(j*.9+t*26)*U2); br.append((.33-.008*j)*float(ss(1.05,.55,t)))
        d_=balls(G,np.concatenate([base,Pl,Pl-DIR[al]*(Rl*1.0)[:,None],Pl-DIR[al]*(Rl*1.9)[:,None]]),np.r_[br,Rl,Rl*.72,Rl*.45],.26); V,Fc,_,_=marching_cubes(d_.astype(np.float32),0.,spacing=(.075,)*3); fast_mesh(me,V+G[0,0,0],Fc[:,::-1]); velocity(me,((V+G[0,0,0]-O)*1.6)/FPS)
        qq=np.maximum(t-bo,0); L=(1-np.exp(-qq*1.4))/1.4; X=O+v*L[:,None]-np.array([0,0,3.])*(qq*qq)[:,None]; ok=(qq>0)&(np.linalg.norm(X-CP,axis=1)>.9); vel=v*np.exp(-qq*1.4)[:,None]/FPS; points('dr1',X[go],(rr*ok)[go],g,vel=vel[go]); points('dr2',X[~go],(rr*ok)[~go],pm,vel=vel[~go]); he.shape(t,.10+.22*math.exp(-t*3),axis=AX,st=1+.45*math.exp(-t*5),tail=.5*math.exp(-t*3))
    return upd
if __name__=='__main__': run('p11',build)
