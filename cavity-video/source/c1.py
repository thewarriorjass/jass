"""Shot 1: a big white tooth in a wet pink mouth, FOR SALE. A lime germ with a hard hat buys it: SOLD! Frames before PRE are the flight in (used for the loop at the very end)."""
from house import *
from germ import *
E_=lambda k,d: float(os.environ.get(k,d)); N=130; SOLD=E_('SOLD','1.35'); PRE=.47
def confetti(n,P0,seed=3,sp=(2.,6.),name='conf'):
    """n small paper bits; returns f(q) that places them q seconds after the bang"""
    r=np.random.default_rng(seed); C=((1,.05,.30),(1.,.80,.02),(.05,.55,1),(.30,1.,.05),(1,.35,.02),(.9,.9,1)); V=nrm(r.normal(0,1,(n,3))+[0,-.25,1.1])*r.uniform(*sp,n)[:,None]; O=[]
    ms=[]
    for i,c in enumerate(C): me=D.meshes.new(name+str(i)); me.from_pydata([(-.5,-.3,0),(.5,-.3,.0),(.5,.3,0),(-.5,.3,0)],[],[(0,1,2,3)]); m=princ(name+str(i),c,.25,coat=1,emis=c,es=.35); me.materials.append(m); ms.append(me)
    for i in range(n): o=link(D.objects.new(name,ms[i%6])); O.append((o,V[i],r.uniform(0,6.28,3),r.normal(0,9,3),r.uniform(.05,.12)))
    def put(f,q):
        for o,v,a,w,s_ in O:
            if q<=0: key(o,f,P0,eul=tuple(a),scale=.0001); continue
            k=1.6; p=np.asarray(P0)+v*(1-math.exp(-k*q))/k+np.array([.12*math.sin(q*5+a[0]),.12*math.cos(q*4+a[1]),-1.1*q*q]); key(o,f,p,eul=tuple(a+w*q),scale=s_*min(1,q*14))
    return put
def build(s):
    from mosq import env
    env('interior',.22,rot=1.0,sat=1.2,ex=.06); s.cycles.max_bounces=5; m=mat_enamel(); V,F=tooth_vf(0.); T0=tooth_obj('tooth',V,F,tooth_col(V),m); mouth_set(m); saliva(12,seed=7); mouth_light(.48,2.4); hl=light('AREA',(-3.5,-6.5,5.2),240,(1,.92,.80),.55,look=(0,0,2.6)); light('AREA',(4.5,1.5,4.8),260,(1,.55,.75),1.5,look=(0,0,2.5)); sign_tex(); wood=princ('wood',(.80,.52,.27),.5,bump=.5,bscale=18,col2=(.62,.36,.16),nscale=7)
    SX=np.array([-.62,-.35,0.]); SP=link(D.objects.new('signr',None)); po=box('post',wood,(-.06,-.05,1.9),(.06,.05,4.55),.015); po.parent=SP; ar=box('arm',wood,(-1.02,-.05,4.42),(1.02,.05,4.55),.015); ar.parent=SP; bd=plate('sale','sale8',1.86,1.32,parent=SP); bd.location=(0,-.08,3.72); sd=plate('sold','sold8',1.78,.64)
    G=Germ('you'); gx=np.array([.80,-.80,2.74]); cs=confetti(150,(-.3,-.8,3.6)); c=cam(30,2.6); gl=glow('POINT',tuple(gx+[.2,-1.4,.6]),26,(.8,1.,.5),.4)
    def hop(t): 
        q=t-SOLD; 
        if q<0: return .0,.10*math.sin(t*7)
        u=(q*2.1)%1.; return .62*4*u*(1-u)*math.exp(-q*.35),(.45*math.exp(-u*9)-.35*math.sin(math.pi*u))
    for f in range(-1,N+2):
        t=f/FPS-PRE; q=t-SOLD; z,sq=hop(max(t,-1)); land=float(ss(-.12,.0,t)); G.put(f,gx+np.array([.06*math.sin(t*3),0,z+(1-land)*2.2]),eul=(0,.12*math.sin(t*5)*(q>0),-.28+.15*math.sin(t*2.6)),scale=.66)
        w=.10*math.exp(-max(q,0)*5)*math.sin(q*30)*(q>0); key(SP,f,SX,eul=(0,w,.13)); 
        u=min(1,max(0,(q+.10)/.10)); key(sd,f,SX+np.array([.02+w*.8,-.13-3.2*(1-u)**1.5,3.60+.5*(1-u)]),eul=(.0,-.20+w+.9*(1-u),.13),scale=1. if q>-.10 else .0001); cs(f,q)
        a=kf(t,(-PRE,.34),(0,.16),(SOLD,-.12),(3.8,.20)); D_=kl(t,(-PRE,24.),(-.22,13.),(0,8.6),(.35,7.7),(SOLD,6.7),(SOLD+.12,5.7),(SOLD+.5,6.2),(3.8,7.0)); lk=np.array([.05,0,kf(t,(-PRE,1.0),(0,2.75),(SOLD,3.15),(3.8,3.0))]); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(-PRE,2.2),(0,2.7),(SOLD,3.15),(3.8,3.6))]); sh=shk(t,.012+.13*math.exp(-max(q,0)*7)*(q>0),11); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(-PRE,-.5),(0,-.06),(SOLD,.04),(3.8,-.05)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(-PRE,20),(0,27),(SOLD,30),(3.8,29))); keyv(c.data.dof,'focus_distance',f,float(max(np.linalg.norm(cp-(gx+SX)/2-[0,0,2.6])-.3,.5)))
    # section B (frame 200): he slides down the front of his new tooth, straight at the camera
    zz=np.linspace(2.35,-1.15,60); YY=np.linspace(-2.6,.4,300); PP=np.stack([np.full((60,300),.35),np.repeat(YY[None],60,0),np.repeat(zz[:,None],300,1)],-1); yf=YY[np.argmax(body(PP)<0,1)]; yf[zz>2.0]=np.minimum(yf[zz>2.0],-1.2); yf=np.convolve(np.pad(yf,4,'edge'),np.ones(9)/9,'valid')
    global sl; sl=lambda t: kl(t,(0,2.30),(.22,2.0),(.55,.9),(.95,-.55),(1.25,-.95),(2.5,-1.0))
    for f in range(199,292):
        t=(f-200)/FPS; z=sl(t); y=float(np.interp(z,zz[::-1],yf[::-1])); up=float(ss(.05,.25,t)); G.put(f,(.35+.12*math.sin(t*9)*(t<1.2),y-.42,z+.30),eul=(-1.0*up*(1-.6*float(ss(.95,1.2,t))),.10*math.sin(t*11),.12),scale=.62); key(SP,f,SX,eul=(0,0,.13)); key(sd,f,SX+np.array([.02,-.13,3.60]),eul=(0,-.20,.13),scale=1.); cs(f,9.)
        D_=kl(t,(0,5.1),(.95,4.9),(1.25,4.5),(2.2,4.2)); a=kf(t,(0,-.40),(1.3,.12)); cp=np.array([.3+math.sin(a)*D_,-1.6-math.cos(a)*D_*.92,kf(t,(0,-.75),(1.3,-.35))]); lk=np.array([.25,-.8,kf(t,(0,2.0),(.55,1.35),(1.2,-.10),(2.2,-.25))]); sh=shk(t,.02+.10*math.exp(-abs(t-1.0)*9),11); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.16),(1.2,-.05)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,17),(1.2,23))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-[.35,y-.9,z+.3])))
    def upd(f):
        if f>=199: t=(f-200)/FPS; e=float(ss(.0,.2,t)); return G.set(t+3,mo=.75+.2*math.sin(t*19),wide=.8,sq=-.12+.40*math.exp(-abs(t-1.05)*8),haz=.22*float(ss(.1,.4,t))*float(ss(1.2,1.0,t)),hands=((-1.2,-.35,1.0+.12*math.sin(t*15)),(1.2,-.35,1.0-.12*math.sin(t*15))))
        t=f/FPS-PRE; q=t-SOLD; z,sq=hop(max(t,-1)); e=min(1,max(0,q*9)); j=.12*math.sin(t*13); G.set(t,sq=sq,mo=.25+.6*e*(.6+.4*math.sin(t*16)) if q>0 else .10+.18*abs(math.sin(t*6)),wide=.8,haz=.30*z,hands=((-1.0-.25*e,-.45,-.2+1.35*e+j),(1.05+.2*e,-.45,-.2+1.35*e-j)))
    return upd
if __name__=='__main__': run('c1',build)
