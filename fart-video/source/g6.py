"""One unbroken ride: squeezed off, round the bends, into the security check (feelers, scan, PASS). Later sections: the door slams (CL), the door flaps (FL), freedom (FR)."""
from gut import *
E_=lambda k,d: float(os.environ.get(k,d))
GO,CHK,OK=E_('GO','1.30'),E_('CHK','4.60'),E_('OK','8.60'); CL,FL,FR=300,420,540; SLAM=E_('SLAM','1.55'); BST=E_('BST','.25')
N=600; AX=Path([(0,-16,0),(0,-6,0),(0,4,0),(2.4,13,1.2),(9.,22,-2.),(17,30,3.),(18,41,9.5),(10,51,8.),(6,62,2.),(6,74,0.),(6,88,0.),(6,104,0.),(6,122,0.)],1500); RV=3.6; SC_=float(np.interp(80,AX.P[:,1],AX.S)); SD=float(np.interp(99,AX.P[:,1],AX.S))
def sb(t):
    """arc position of the bubble during the ride"""
    s0=15.; a=t-GO
    if a<0: return s0+.35*math.sin(t*2.2)-.9*float(ss(GO-.55,GO,t))
    D_=SC_-2.0-s0; T_=CHK-GO; u=min(1,a/T_); u=u-.0; e=(1.18*u-.18*u**6 if u<1 else 1.); e=u**1.25*(1-.0) if u<1 else 1.; e=1-(1-u)**1.15 if False else e; x=s0-.9*math.exp(-a*9)+D_*e
    if a>=T_: b=a-T_; x+= .9*math.sin(b*15)*math.exp(-b*5.5); x+=5.5*float(ss(OK+.25,OK+1.0,t))**2*2.2
    return x
def build(s):
    world((.10,.012,.03),1.); s.view_settings.exposure=.05; s.cycles.transmission_bounces=6; s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(6)
    G=Gut(AX,2.,AX.L-1,760,200,col=((1.,.10,.38),(1.,.13,.30),(1.,.30,.16),(.70,.06,.78),(.95,.09,.46),(1.,.12,.34)),cs=(0,26,42,60,SC_,SD)); G.color(G.C); B=Bubble(body=.19); M=Minis(30); c=cam(19,2.6); K1=light('POINT',(-1.5,1.2,.3),105,(1,.80,.62),.4,parent=c); K2=light('POINT',(1.6,-.8,-.5),60,(1,.45,.55),.4,parent=c); Gl=[glow('POINT',tuple(AX.pos(np.array(x),np.array(1.),np.array(1.2))),e,cc,1.) for x,e,cc in ((26,300,(1.,.5,.55)),(38,360,(1.,.55,.15)),(50,360,(1.,.75,.2)),(62,380,(.8,.25,1.)),(74,300,(1.,.3,.7)))]
    # the checkpoint: a ring of golden nerve feelers
    nf=40; fa=np.linspace(0,2*np.pi,nf,endpoint=False)+r.normal(0,.05,nf); fs=SC_-1.2+r.normal(0,.8,nf); fl=r.uniform(2.1,2.9,nf); fp=r.uniform(0,6.28,nf); fm=princ('feel',(1.,.50,.04),.22,coat=1,emis=(1,.45,.02),es=.30,rim=(1.,.75,.2),rim_s=.6); tp=princ('feelt',(1.,.80,.25),.2,coat=1,emis=(1,.72,.2),es=1.5); u=np.linspace(0,1,16); Kc=glow('POINT',tuple(AX.at(SC_+2.)),0,(1.,.62,.2),.6); Kr=glow('POINT',tuple(AX.at(SC_-1.)),0,(1,.05,.03),.8); Kg=glow('POINT',tuple(AX.at(SC_-1.)),0,(.2,1,.15),.8); Ko=glow('POINT',tuple(AX.at(SD+7.)),0,(1.,.86,.55),1.4); Kb=glow('POINT',tuple(AX.at(SD-7.)+np.array([0,0,2.4])),0,(1.,.40,.55),.8)
    sun=emit('sunm',(1.,.80,.30),0.); sd_=ico('sun',sun,4); so=inst(sd_,'sun'); so.location=tuple(AX.at(SD+13.)); so.scale=(7,1.5,7); sn=[n for n in sun.node_tree.nodes if n.type=='EMISSION'][0]
    ps=r.uniform(-7,16,M.n)
    def cl(t,f):
        """the door: 0 open 1 shut"""
        if f<FL: q=max(t-SLAM,0); return .12*math.sin(t*3)*0+(0. if t<SLAM-.10 else float(ss(SLAM-.10,SLAM+.05,t))*(1-.12*math.exp(-q*8)*abs(math.sin(q*22))-.012*(1+math.sin(t*49))*(q>.2)))
        if f<FR: return .80
        return float(ss(BST+.05,BST-.02,t))
    def sec(f): return (f/FPS,0) if f<CL else ((f-CL)/FPS,1) if f<FL else ((f-FL)/FPS,2) if f<FR else ((f-FR)/FPS,3)
    def bub(t,k):
        """arc position, sideways offset, radius, flatness"""
        if k==0: w=float(ss(CHK,CHK+.3,t)); return sb(t),(.35*math.sin(t*3.1)*(1-w),.25*math.cos(t*2.6)*(1-w)),1.45,0.
        if k==1: x=SD-15.+13.4*min(1,(t/SLAM))**1.7; q=max(t-SLAM,0); x=x if q<=0 else SD-1.6-1.5*(1-math.exp(-q*7))-.0; return x,(0,0),1.75,(.34*math.exp(-q*3.4)*abs(math.cos(q*15))+.10*math.sin(t*51)*.35) if q>0 else -.10*min(1,t/SLAM)
        if k==2: return SD-40.,(0,0),.01,0.
        q=t-BST; return (SD-3.0+.25*math.sin(t*60) if q<0 else SD-3.0+44*q),(0,0),1.75,(.12 if q<0 else -.30)
    for f in range(-1,N+2):
        t,k=sec(f); x,(oa,ob),R,fl_=bub(t,k); p=AX.pos(np.array(x),np.array(oa),np.array(ob)); T_=AX.at(x,AX.T); a=t-GO
        if k==0:
            sp=(sb(t+.03)-sb(t-.03))/.06; dc=kf(t,(0,5.6),(GO-.1,5.0),(GO+.35,7.0),(CHK-.4,6.2),(CHK+.35,7.2),(OK,6.4),(OK+1.2,8.)); w=float(ss(CHK-.3,CHK+.6,t)); xo,zo=.7*math.sin(t*1.9)*(1-w)+1.05*w*math.cos((t-CHK)*.5),.9*(1-w)+.75*w; cp=AX.pos(np.array(max(x-dc,3.5)),np.array(xo),np.array(zo)); lk=AX.pos(np.array(x+1.5),np.array(.0),np.array(.0)); cu=float(np.dot(AX.at(x+3,AX.T)-AX.at(x-3,AX.T),AX.at(x,AX.N))); rl=-1.0*cu+.12*math.sin(t*2)-.18*(1-min(t,1)); q=max(a,0); hit=.22*math.exp(-q*5)*(a>=0)+.030*min(1,sp/18)+.20*math.exp(-max(t-CHK,0)*6)*(t>=CHK); le=kf(t,(0,19),(GO,20),(GO+.25,13.5),(CHK-.5,14.5),(CHK+.1,20),(OK,22),(OK+1.2,16)); fo=max(np.linalg.norm(cp-p)-R*.8,1.)
        elif k==1: q=max(t-SLAM,0); cp=AX.pos(np.array(SD-kf(t,(0,21.),(SLAM,9.4),(SLAM+.35,10.4),(4.,8.2))),np.array(.9*math.sin(t*1.1+.5)),np.array(.55)); lk=AX.at(SD-.5); rl=.18-.13*t; hit=.40*math.exp(-q*5.5)*(t>=SLAM)+.018*(q>.2); le=kf(t,(0,14),(SLAM,19),(4,22)); fo=max(np.linalg.norm(cp-p)-R*.8,1.)
        elif k==2: cp=AX.pos(np.array(SD-kf(t,(0,4.6),(4,6.2))),np.array(.5*math.sin(t*.9)),np.array(.3)); lk=AX.at(SD+.3); rl=-.2+.12*t; hit=.045; le=22; fo=np.linalg.norm(cp-lk)-.6
        else: q=max(t-BST,0); cp=AX.pos(np.array(SD-9.5+15*q*q*3),np.array(.3),np.array(.2)); lk=AX.at(SD+2.); rl=.1-.6*q; hit=.05+.5*math.exp(-q*4)*(q>0); le=kf(t,(0,22),(BST,24),(BST+.3,12)); fo=6.
        sh=shk(t,.012+hit,13,k); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,float(fo)); B.put(f,p,R,cam=cp,quat=Vector((0,1,0)).rotation_difference(Vector(T_)))
        cw=float(ss(CHK-.9,CHK,t)) if k==0 else 0.; ok=float(ss(OK-.04,OK+.10,t)) if k==0 else 0.; sc=.55+.45*math.sin((t-CHK)*5.2); keyv(Kc.data,'energy',f,420*cw); keyv(Kr.data,'energy',f,420*cw*(1-ok)*sc*(t>CHK)); keyv(Kg.data,'energy',f,1100*ok)
        op=1-cl(t,f) if k else 0.; keyv(Ko.data,'energy',f,{0:0,1:1500*op+30,2:900,3:1500*op}[k]); sn.inputs[1].default_value={0:0.,1:3.*op,2:1.8,3:3.4*op+.0}[k]; sn.inputs[1].keyframe_insert('default_value',frame=f); keyv(Kb.data,'energy',f,0 if k==0 else 260); keyv(K1.data,'energy',f,105 if k!=2 else 60); keyv(K2.data,'energy',f,60)
        q=(ps-(0 if k else 0))+x; q=np.where(q<4,q+23,q); lag=(np.sin(np.arange(M.n)*1.7)*1.6+ .8)*(np.clip(a,0,1) if k==0 else .5); xx=q-lag; pq=M.q*2.2; aa=M.a+t*.7*np.sign(M.w); P=AX.pos(np.clip(xx,2.5,AX.L-2),np.cos(aa)*pq,np.sin(aa)*pq); ok_=(np.linalg.norm(P-p,axis=1)>R+M.r)&(np.linalg.norm(P-cp,axis=1)>1.5)&((xx<SD-3)|(k==3)); M.put(f,P,M.r*np.where(ok_&(k!=2),1,.001))
    def upd(f):
        t,k=sec(f); x,o_,R,fl_=bub(t,k); a=t-GO; q=np.abs(G.S-x); Rr=RV*folds(G.S,G.T,t*(1. if k<2 else .3),1.75,.36 if k<2 else .18)+.18*G.n1+.04*G.n2
        if k==0: wv=x-3.4-1.2*max(0,1-abs(a)*2) if a>-.7 else x-9; am=float(ss(-.75,-.02,a))*(1-.25*float(ss(0,.4,a)))*float(ss(CHK+.2,CHK-.5,t)); near=np.exp(-((G.S-wv)/1.25)**2)*am; Rr=Rr*(1-.62*near*(G.S>wv-.8)-.10*near)
        if k: fa_,ad=door(G.S,G.T,SD,cl(t,f),1.1*(k==3)*(1-math.exp(-max(t-BST,0)*14)),1. if k==2 else 0.,t); Rr=Rr*fa_+ad*(1 if k!=2 else 1.); 
        if k in (0,1): R2=R*1.10; Rr=Rr+np.clip(R2-Rr,0,9)*np.exp(-(q/(R*.95+.3))**4)*(1 if k==0 else (G.S<SD-1.4))
        G.set(np.maximum(Rr,.045)); B.wob(t,1.+1.2*(k==1)+.6*(k==0)*(t>CHK),flat=fl_ if k else (.30*math.exp(-max(t-CHK,0)*5)*math.cos((t-CHK)*17)*(t>CHK)-.22*float(ss(0,.3,a))*(t<=CHK)),ax=np.array([0,1.,0]),spike=float(k==1 and t>SLAM))
        if k==0 and t>CHK-2.2:
            g=float(ss(CHK-.25,CHK+.05,t))*(1-float(ss(OK,OK+.35,t))); pk=np.maximum(0,np.sin(t*7.+fp*1.0))**6*(t>CHK)*(t<OK); L=fl*(1.-.35*(1-g))+pk*.8*(fp>3.); ax_=.3+.15*np.sin(t*2.2+fp); C=[]
            for i in range(nf): ln=np.minimum(L[i],RV*.96)*u; rad=RV*.98-ln*(1-.25*(1-g)); an=fa[i]+(.10*np.sin(t*3+fp[i])+.30*g*np.sin(fp[i]*3))*u**2; C.append(AX.pos(fs[i]-(.9*pk[i]+.7*g)*u**2*1.2+1.6*(1-g)*u**1.5,np.cos(an)*rad,np.sin(an)*rad))
            C=np.array(C); strands('feel',C,.165*(1-.62*u)[None]*np.ones((nf,1)),fm,nseg=9); points('feeltip',C[:,-1],np.full(nf,.105),tp)
        elif D.meshes.get('feel') is None: strands('feel',np.zeros((nf,16,3))+np.array([0,-200.,0])+u[:,None],np.full((nf,16),.01),fm,nseg=9); points('feeltip',np.zeros((nf,3))+np.array([0,-200.,0]),np.full(nf,.01),tp)
        elif k: strands('feel',np.zeros((nf,16,3))+np.array([0,-200.,0])+u[:,None],np.full((nf,16),.01),fm,nseg=9); points('feeltip',np.zeros((nf,3))+np.array([0,-200.,0]),np.full(nf,.01),tp)
    return upd
if __name__=='__main__': run('g6',build)
