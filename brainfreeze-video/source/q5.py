"""Shot 5+6: inside one vessel. Frames 0-54: it slams shut like a fist, ice blue. Frames 60-130: it is blown wide open, a red flood shoots past."""
from net import *
N=134; CUT=60; SH=float(os.environ.get('SHUT','.55')); BL=float(os.environ.get('BLOW','3.75')); HB=(.02,.10,.34); HR=(.30,.012,.02)
RV=2.9; YI=3.2; L0,L1=-9.,30.
def clampr(y,th,c,wide):
    """radius of the wall: c 0..1 closes a ring of muscle at YI, wide opens everything"""
    g=np.exp(-(np.abs(y-YI)/1.9)**2.2); r=RV*(1+.05*np.cos(2*th+.3*y)+.03*np.sin(3*th-.4*y)); ple=np.cos(9*th+.6*np.sin(y*2))*.5+np.cos(5*th+1.)*.22; k=c*g; r=r*(1-.985*k)+k*(1-k)*ple*1.35+.09*ple*k; rib=.10*np.cos(y*5.2+.5*np.sin(th*2))*(1-.6*k); return np.maximum(r+rib*(1-wide*.7)+wide*(1.25+.55*np.exp(-((y-YI)/4.5)**2))+wide*.18*np.sin(y*1.3+th*2),.05)
def build(s):
    world((0,0,0),1.); s.view_settings.exposure=.14; ny,nt_=380,220; y=np.linspace(L0,L1,ny); y=y+.0; th=np.linspace(0,2*np.pi,nt_,endpoint=False); Y,T=np.meshgrid(y,th,indexing='ij'); i=np.arange(ny*nt_).reshape(ny,nt_); a,b=i[:-1],i[1:]; F=np.stack([a,b,np.roll(b,-1,1),np.roll(a,-1,1)],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); P0=np.stack([np.cos(T)*2.,Y,np.sin(T)*2.],-1); n1=fbm(P0*.7,4); n2=noise(P0*4.); mw=mat_wet('vwm',sss=.25,bs=6.,bst=.55,rough=.30,es=.16); hz=haze(mw,HB,7.,24.); me=D.meshes.new('ves'); fast_mesh(me,P0.reshape(-1,3),F); me.materials.append(mw); link(D.objects.new('ves',me))
    hcol=[n for n in mw.node_tree.nodes if n.type=='EMISSION']; rm=haze(mat_rbc(),HB,7.,24.); hcol+=[n for n in rm.node_tree.nodes if n.type=='EMISSION']; r=np.random.default_rng(5); n=230; cr=Crowd(n,rm,seed=4,size=(.38,.55),res=(16,40)); y0=r.uniform(0,30,n); an=r.uniform(0,6.28,n); q=np.sqrt(r.uniform(.05,.86,n)); c=cam(15,2.0)
    im=mat_ice('icv',tint=(.6,.9,1),body=.35,mixc=(.25,.70,1.),es=.40,rs=.9,crack=.3); m=520; sy=r.uniform(-7,11,m); sa=r.uniform(0,6.28,m); sL=r.uniform(.25,1.0,m); sp=Spikes(np.zeros((m,3)),np.stack([-np.cos(sa),r.normal(0,.35,m),-np.sin(sa)],1),sL,sL*r.uniform(.07,.14,m),im)
    K1=light('POINT',(-1.1,1.0,.6),60,(1,.80,.72),.35,parent=c); K2=light('POINT',(1.4,.5,-2.),80,(.30,.60,1.),.5,parent=c); K3=glow('POINT',(0,YI-2.2,1.5),60,(.35,.70,1.),.5); K4=glow('POINT',(0,16.,0),0,(1,.35,.12),1.5); K5=glow('POINT',(-1.,8.,-1.),40,(1,.12,.10),.6)
    k=620; sv=np.stack([r.normal(0,1.,k),-r.uniform(4,17,k),r.normal(0,1.,k)],1); sr=np.exp(r.normal(-2.9,.5,k)).clip(.02,.2); bd=princ('bld',(.75,.005,.02),.08,coat=1,emis=(1,.02,.02),es=.35)
    def cl(t):                                              # how tightly it is shut
        if t<CUT/FPS: q_=max(t-SH,0); return 0. if t<SH-.10 else float(ss(SH-.10,SH+.06,t))*(1-.13*math.exp(-q_*8)*abs(math.sin(q_*22)))
        return 1-.03*(1+math.sin(t*47))*.5*float(ss(CUT/FPS,BL,t))-float(ss(BL-.02,BL+.07,t))*.97
    def wd(t): q_=max(t-BL,0); return (1-math.exp(-q_*11)*math.cos(q_*24)) if q_>0 else -.10*float(ss(BL-.5,BL,t))*0
    def flow(t):                                              # distance the blood has run
        if t<CUT/FPS: return 7.5*min(t,SH)+.4*(1-math.exp(-max(t-SH,0)*9))
        q_=max(t-BL,0); return 7.5*SH+.4+.0*t-(19.*q_-3.*q_*q_ if q_>0 else 0)
    for f in range(-1,N+2):
        t=f/FPS; q_=max(t-SH,0); qb=max(t-BL,0)
        if f<CUT: cp=np.array([.25*math.sin(t*2),kf(t,(0,-8.2),(SH,-3.9),(CUT/FPS,-2.6)),.2*math.cos(t*1.7)]); lk=np.array([0,YI+1.,0]); rl=kf(t,(0,-.5),(SH,.05),(2.,.22)); hit=.30*math.exp(-q_*7)*(t>=SH-.03); le=kf(t,(0,12.5),(SH,17),(2.,19))
        else: u=t-CUT/FPS; cp=np.array([-.25+.3*u*.5,kf(t,(CUT/FPS,-.6),(BL-.05,-1.1),(BL+.14,-6.2),(N/FPS,-7.6)),-.30]); lk=np.array([0,YI+1.,.05]); rl=kf(t,(CUT/FPS,-.12),(BL,.06),(N/FPS,.45)); hit=.05*float(ss(CUT/FPS,BL,t))*(t<BL)+.45*math.exp(-qb*4.5)*(t>=BL); le=kf(t,(CUT/FPS,21),(BL,25),(BL+.12,11.5),(N/FPS,13.5))
        sh=shk(t,.015+hit,13); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,max(YI-cp[1]-1.4,1.2) if t<BL else 6.); cold=.40+.60*float(ss(0,SH+.10,t)) if f<CUT else 1-float(ss(BL-.75,BL,t)); 
        for w,kc in ((K3,300*cold),(K2,70+60*cold),(K1,60*(1-.5*cold)+60*(t>BL)),(K5,60*(1-cold)+320*float(ss(BL-.02,BL+.1,t))),(K4,2600*float(ss(BL-.02,BL+.12,t))*(f>=CUT)+130*float(ss(BL-.7,BL-.05,t))*(f>=CUT))): keyv(w.data,'energy',f,kc)
        w_=lerp(np.array(HR),np.array(HB),cold)*(1.+1.2*float(ss(BL,BL+.1,t)))
        for h_ in hcol: h_.inputs[0].default_value=(*w_,1); h_.inputs[0].keyframe_insert('default_value',frame=f)
        def cells(t,f=f):
            Yc=(y0+flow(t))%30-8.; lim=YI-1.6-(q*1.1)-((y0*7.3)%1.)*2.2
            if t<CUT/FPS:
                sh_=float(ss(SH-.05,SH+.1,t)); Yp=(y0+7.5*(SH-.0))%30-8.; pile=(Yp<YI+.5)&(Yp>YI-7.); Yc=np.where(pile,np.minimum(Yc+sh_*2.4*np.exp(-np.abs(YI-Yp)/6),lim),Yc)
            elif t<BL: Yc=np.where(Yc<YI+1.,np.where((y0*3.1)%1.<.35,YI-2.1-q*1.0-((y0*7.3)%1.)*1.2,Yc-60),YI+3.4+(y0%7)); 
            else: Yc=np.where((y0*3.1)%1.<.35,YI-2.1-q*1.0-((y0*7.3)%1.)*1.2,YI+3.4+(y0*2.3)%24)-(t-BL)*19.+3.*(t-BL)**2; Yc=(Yc+8)%30-8.
            c_=cl(t); w2=wd(t)*(t>BL); R_=clampr(Yc,an,c_,w2)-.45; g=an+.3*t; j=.05*np.sin(t*61+y0*5)*(t>CUT/FPS)*(t<BL); return np.stack([np.cos(g)*np.maximum(R_,.0)*q+j,Yc,np.sin(g)*np.maximum(R_,0)*q+j],1),R_
        P,R_=cells(t); vis=(np.linalg.norm(P-cp,axis=1)>1.15)&(R_>.12); P=np.where(vis[:,None],P,np.array([0,-60.,0])); cr.put(f,t,P,1.)
    def upd(f):
        t=f/FPS; c_=cl(t); w2=wd(t)*(t>BL); R=clampr(Y,T,c_,w2)+.07*n1+.03*n2; V=np.stack([R*np.cos(T),Y,R*np.sin(T)],-1); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update()
        cold=.42+.58*float(ss(0,SH+.15,t)) if f<CUT else 1-float(ss(BL-.75,BL,t)); fr=np.clip(ss(.15,-.25,np.abs(Y-YI)/9.-cold*1.35+.25+.22*n1),0,1)*(cold>0); red=np.array([.92,.035,.05])*(1+.25*n1)[...,None]; blu=np.array([.10,.42,1.])*(1+.30*n1)[...,None]+np.array([.35,.40,.1])*np.clip(n2+.1,0,1)[...,None]; C=red*(1-fr[...,None])+blu*fr[...,None]; hot=float(ss(BL-.05,BL+.1,t))*(f>=CUT); C=C+hot*np.array([.12,.09,.0])*np.clip(np.sin(Y*2.2+t*30)*.5+.5,0,1)[...,None]; colattr(me,C.reshape(-1,3))
        Rs=clampr(sy,sa,c_,w2); g_=np.clip(ss(.12,-.25,np.abs(sy-YI)/9.-cold*1.35+.25),0,1)*(cold>0)*(t<BL+.02); sp.P=np.stack([Rs*np.cos(sa),sy,Rs*np.sin(sa)],1); sp.set(np.minimum(g_*np.clip((t-SH+.60)*3,0,1),np.clip(Rs*1.1,0,1)))
        s.frame_set(f); cp=np.array(c.location); q_=max(t-BL,0); P=np.array([0,YI+1.,0])+sv*[1,1,1]*q_; P[:,[0,2]]*=1+q_*4.; nr=np.linalg.norm(P-cp,axis=1)>.8; points('spl',P,sr*nr*(q_>0)*(f>=CUT)+1e-5,bd,vel=sv/FPS*(q_>0))
    return upd
if __name__=='__main__': run('q5',build)
