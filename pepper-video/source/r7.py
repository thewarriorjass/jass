"""Shot 7: race along the nerve on top of the signal, straight into the brain. The brain is fooled and goes up in flames."""
from brain import *
from hot import Fire,crown
N=int(os.environ.get('R7N','150')); ARR=float(os.environ.get('R7ARR','1.1')); WR=float(os.environ.get('R7FIRE','2.6')); HZ=(.020,.002,.085)
SC=6.4; BC=np.array([0,0,0.])
TR=Path([(-14,-70,-40),(-9,-58,-37),(-2,-47,-30),(4,-37,-27),(4.5,-28,-22),(1.5,-20,-17),(-.6,-13,-12.5),(-.3,-8.2,-9.2),(0,-5.6,-6.8),(0,-4.4,-4.2),(0,-4.0,-2.0)],1400)
SPOT1=np.array([.80,-1.72,-.08]); SPOT2=np.array([-.52,-1.62,.80])
def build(s):
    world(HZ,1.); s.view_settings.exposure=.10; r=np.random.default_rng(3); nm=mat_nerve('nvr',c1=(1.,.36,.02),c2=(1.,.66,.10)); L=TR.L; nf=34; sp=np.linspace(0,L,520); C=[];S=[];W=[]; ph=r.uniform(0,2.6,nf); an=r.uniform(0,6.28,nf); qq=np.sqrt(r.random(nf))*.95; tw=r.uniform(.10,.17,nf)
    for i in range(nf): C.append(TR.pos(sp,qq[i]*np.cos(an[i]+sp*tw[i]),qq[i]*np.sin(an[i]+sp*tw[i]))); W.append(r.uniform(.15,.24)*sausage(sp,2.6,ph[i]))
    strands('nerve',np.array(C),np.array(W),nm,nseg=10); nme=D.meshes['nerve']
    nc=16; C2=[]; 
    for i in range(nc): a=i/nc*6.283+r.normal(0,.2); o=np.array([math.cos(a),0,math.sin(a)])*r.uniform(4.5,12); C2.append(TR.at(np.linspace(0,L*.86,90))+o[None]*(1-.35*np.linspace(0,1,90)[:,None])+np.stack([1.4*np.sin(np.linspace(0,9,90)+i),0*np.arange(90.),1.4*np.cos(np.linspace(0,8,90)+i)],1))
    s2=np.linspace(0,L*.86,90); W2=np.stack([r.uniform(.22,.6)*sausage(s2,5.,i) for i in range(nc)]); strands('oth',np.array(C2),W2,mat_nerve('nvo',c1=(.30,.02,.75),c2=(.75,.05,.90),pc=(1,.45,1.)),nseg=10); ome=D.meshes['oth']
    br=Brain(mat=mat_brain('brn',pink=((.20,.006,.060),(.78,.09,.22),(1.,.38,.45)))); br.o.scale=(SC,)*3; br.o.location=BC; c=cam(16,2.0); po=backdrop(c,z=-120,sc=100); pr=backdrop(c,cols=((.02,.0,.02),(.10,.0,.03),(.36,.01,.03),(.85,.09,.01)),z=-118,sc=100); lm=emit('zap',(1.,.88,.50),13.); lm2=emit('zp2',(.75,.55,1.),9.)
    LL=[light('AREA',(-30,-34,26),26000,(1,.55,.62),9,look=tuple(BC)),light('AREA',(32,-14,14),30000,(.45,.30,1),10,look=tuple(BC)),light('AREA',(0,34,30),36000,(1,.25,.80),12,look=tuple(BC)),light('AREA',(0,-30,-26),4200,(1.,.62,.20),9,look=tuple(BC))]; LE=[l.data.energy for l in LL]; HL=glow('POINT',(0,0,0),0,(1,.78,.35),.5); H1=glow('POINT',tuple(BC+SPOT1*SC*1.28),0,(1,.75,.25),.8); H2=glow('POINT',tuple(BC+SPOT2*SC*1.28),0,(1,.07,.02),.8)
    F1=Fire('wall',0,rep=(2.,1.),k=1.1,dens=.7); F2=Fire('wall',37,rep=(3.,1.),off=(.3,0),k=.95,dens=.6); s.cycles.transparent_max_bounces=20; FO=[crown(F1,c=(0,.5),rx=11.8,ry=14.2,zf=-1.5,zb=-7.,h=25.,lean=.25,name='b1'),crown(F2,c=(0,.5),rx=13.8,ry=16.4,zf=-14.,zb=-9.,h=30.,lean=.18,name='b2',a0=1.)]; FF=glow('POINT',(0,-16.,-3),0,(1,.32,.04),3.)
    k=1500; kp=r.uniform(0,L,k); ka=r.uniform(0,6.28,k); kq=r.uniform(1.5,8,k); kP=TR.pos(kp,kq*np.cos(ka),kq*np.sin(ka)); kr=np.exp(r.normal(-3.3,.5,k)).clip(.012,.10); mo=emit('mo',(1.,.62,.95),2.); VE=L/(ARR+.05)
    def head(t): return min(L,3.+(L-3.)*min(1,max(0,t)/ARR)**1.12)
    def camrace(t): x=max(head(t)-6.2,.5); p,T,N_,B=TR.frame(x); a=1.2+2.6*t; return p+(N_*math.cos(a)+B*math.sin(a))*1.75, TR.at(min(x+9.,L))
    A1=ARR+.08
    for f in range(-1,N+2):
        t=f/FPS; g=float(ss(ARR-.42,ARR+.22,t)); cr,lr=camrace(t); th=kf(t,(ARR-.3,-.10),(WR-.35,.12),(WR+.45,-.24),(N/FPS,-.36)); D_=kf(t,(ARR,24.),(ARR+.35,30.),(WR-.35,24.),(WR,25.),(WR+.14,40.),(N/FPS,33.)); cb=np.array([math.sin(th)*D_,-math.cos(th)*D_,kf(t,(ARR,5.),(WR,8.),(WR+.14,3.),(N/FPS,2.))]); cp=lerp(cr,cb,g); lk=lerp(lr,np.array([0,0,.2])+SPOT1*SC*.30*float(ss(ARR+.3,WR-.5,t))*float(ss(WR+.05,WR-.35,t))+np.array([0,0,5.2])*float(ss(WR-.03,WR+.16,t)),float(ss(ARR-.6,ARR,t))); q=max(t-ARR,0); q2=max(t-WR,0); sh=shk(t,.05*(1-g)+1.1*math.exp(-q*6)*(t>=ARR)+.9*math.exp(-q2*6)*(t>=WR)+.06,12); key(c,f,cp+sh,lk+sh*.3,roll=kf(t,(0,-.6),(ARR*.6,.5),(ARR,.05),(WR,-.08),(N/FPS,.08)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,13),(ARR,16),(ARR+.4,23),(N/FPS,25))); hp=TR.at(head(t)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lerp(TR.at(max(head(t)-2.5,0)),np.array([0,-SC*1.9,1.]),g)))); keyv(c.data.dof,'aperture_fstop',f,lerp(2.2,.55,g)); key(HL,f,hp+np.array([0,0,1.4])); keyv(HL.data,'energy',f,900 if t<ARR+.03 else 0); keyv(H1.data,'energy',f,1700*float(ss(ARR,ARR+.05,t))*float(ss(WR+.05,WR-.08,t))*(.8+.2*math.sin(t*20))); [keyv(l.data,'energy',f,e*(1-.80*float(ss(WR-.03,WR+.06,t)))) for l,e in zip(LL,LE)]; keyv(FF.data,'energy',f,5200*float(ss(WR-.02,WR+.12,t))*(1+.18*math.sin(t*37)+.12*math.sin(t*59))); keyv(H2.data,'energy',f,0*float(ss(WR-.02,WR+.05,t))*(.85+.15*math.sin(t*14)))
    d1=br.spot(SPOT1,.40); d2=br.spot(SPOT2,.46)
    oth=D.objects['o_oth']
    def upd(f):
        t=f/FPS; gw=float(np.clip((t-WR)/.35,0,1))**.7; F1.at(f); F2.at(f)
        pr.hide_render=t<WR; po.hide_render=t>=WR
        for o in FO: o.hide_render=t<WR; o.scale=(1,1,.12+.88*gw*(1+.04*math.sin(t*25))); o.location=(0,0,-7.*(1-(.12+.88*gw)))
        h=head(t); oth.hide_render=t>ARR-.28; q=max(t-ARR,0); G=np.zeros((nf,520)); 
        for d_,a in ((0,1.5),(9.,.8),(18,.8),(27,.8)): x=h-d_+(q*VE*.8 if t>ARR else 0); G+=a*np.exp(-np.abs(sp[None]-x-ph[:,None]*.6)/np.where(sp[None]<x,1.7,.35))
        fattr(nme,np.repeat(np.clip(G+.05,0,1.6),10,1),'Glo'); G2=np.exp(-((s2[None]-((t*70+np.arange(nc)*11)%(L*1.1))[:,None])/2.)**2)*.7; fattr(ome,np.repeat(G2,10,1),'Glo')
        a1=float(ss(ARR,ARR+.05,t))*(1-float(ss(WR-.10,WR,t))); a2=float(ss(WR-.02,WR+.05,t)); hot=d1*a1*(.85+.15*math.sin(t*22))+a2*np.clip(1.15-(np.linalg.norm(br.B-SPOT1,axis=1)-(t-WR)*7.)/.6,0,1)*br.fold*(.42+.05*math.sin(t*15)); wv=np.exp(-((np.linalg.norm(br.B-np.array([0,-.4,-.75]),axis=1)-q*5.)/.28)**2)*.55*math.exp(-q*1.6)*(q>0)*br.fold; wa=float(ss(WR-.42,WR,t))*(t<WR); u=lerp(SPOT1,SPOT2,wa); hot=hot+br.spot(u/np.linalg.norm(u/AXB)*1.0,.30)*(wa>0)*1.; br.set(hot=hot+wv)
        rz=np.random.default_rng(f//2); on=t<ARR-.40; a=np.array([TR.at(max(h-rz.uniform(-1.5,1.),0.1)) for _ in range(7)]); b=a+rz.normal(0,1,(7,3))*1.5; bolts('bol',a,b,lm,f//2,w=.013 if on else 1e-4)
        on=t>ARR; i0=rz.choice(len(br.V),7); i0=np.where(br.V[i0,1]<.2,i0,i0); a=br.B[i0]*1.06*SC; b=nrm(br.V[i0]+rz.normal(0,.35,(7,3)))*AXB*1.14*SC; bolts('bo2',a,b,lm2,f//2+5,w=.036 if on else 1e-4)
        s.frame_set(f); cp=np.array(c.location); points('mot',kP,kr*(np.linalg.norm(kP-cp,axis=1)>1.)*(t<ARR+.2)+1e-5,mo)
    return upd
if __name__=='__main__': run('r7',build)
