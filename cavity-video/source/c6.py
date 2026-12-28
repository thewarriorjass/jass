"""The nerve chamber. Section A (0): the crew tiptoes up to a glowing nerve. Section B (200): one of them just cannot resist... boop."""
from c3 import *
from brain import mat_nerve,sausage,bolts
E_=lambda k,d: float(os.environ.get(k,d)); BOOP=E_('BOOP','2.2'); SEE=E_('SEE','.9')
def build(s):
    world((.05,.004,.02),1.); s.view_settings.exposure=.10; s.cycles.max_bounces=5; r=np.random.default_rng(12)
    # red wet room
    sm=ico('room',mat_wet('roomm',bs=3.,bst=.7,sss=.25,es=.05,vl=.5,spk=((.78,.6,.66),(1,.95,.95))),6); V=nrm(np.array([v.co for v in sm.vertices])); P=V*np.array([9.,14.,8.5])*(1+.14*fbm(V*2.2,4))[:,None]+[0,-3.5,4.2]; P[:,2]=np.where(P[:,2]<.0,.10*P[:,2]+.16*fbm(P*.7,3),P[:,2]); sm.vertices.foreach_set('co',P.astype(np.float32).ravel()); n=fbm(V*3.1,4); am=ss(.9,.0,P[:,2])[:,None]; colattr(sm,np.clip(np.array([.62,.02,.30])*(1+.5*n)[:,None]*(1-am)+np.array([.95,.16,.30])*(1+.4*n)[:,None]*am,0,1)); inst(sm,'room')
    # nerve: trunk of twisted golden fibres, branches fan out, one low twig with a round tip
    nm=mat_nerve('nv8',c1=(1.,.46,.02),c2=(1.,.78,.10),pc=(1.,.82,.22)); m=110; v=np.linspace(0,1,m); C=[];R=[]; nf=16; tr=np.stack([1.25+.35*np.sin(v*3.),1.7+.3*np.cos(v*2.5),-.4+5.2*v],1)
    for i in range(nf):
        a=i/nf*6.283; q=.42*(1-.25*np.sin(np.pi*v))+.0; tw=a+v*4.2; off=np.stack([np.cos(tw)*q,np.sin(tw)*q,0*v],1); fan=ss(.62,1.,v)[:,None]*np.array([math.cos(a)*3.6,math.sin(a)*2.6+.6,1.5+.8*math.sin(i*2.1)]); root=ss(.16,0.,v)[:,None]*np.array([math.cos(a)*1.3,math.sin(a)*1.1,-.25]); C.append(tr+off+fan+root+.05*np.stack([np.sin(v*17+i),np.cos(v*15+i),0*v],1)); R.append(.20*(1-.55*ss(.6,1.,v)))
    TIP=np.array([.02,-.45,1.42]); 
    for k,(e,w) in enumerate(((TIP,.135),(np.array([2.9,-.3,1.9]),.10),(np.array([-1.6,2.8,3.6]),.11),(np.array([3.6,1.6,3.8]),.12))): b0=tr[int(m*(.42,.35,.6,.6)[k])]; c1=b0+(e-b0)*.45+np.array([0,-.2,.9]); C.append(((1-v)**2)[:,None]*b0+(2*v*(1-v))[:,None]*c1+(v**2)[:,None]*e); R.append(w*(1.15-.45*v))
    C=np.array(C); R=np.array(R); S=np.concatenate([np.zeros((len(C),1)),np.cumsum(np.linalg.norm(np.diff(C,axis=1),axis=-1),axis=1)],1); R=R*sausage(S,1.1,r.uniform(0,1,len(C))[:,None]); strands('nerve',C,R,nm,nseg=14); nme=D.meshes['nerve']; tipm=mat_nerve('nvt',c1=(1.,.45,.06),c2=(1.,.80,.25),pc=(1.,.80,.30)); tp=inst(ico('tip',tipm,4),'tip'); tp.location=tuple(TIP); fattr(tp.data,np.full(len(tp.data.vertices),.5),'Glo'); tl=glow('POINT',tuple(TIP+[0,-.45,.25]),6,(1.,.72,.30),.12); nl=glow('POINT',(1.2,.6,2.6),30,(1.,.60,.22),.5); zl=glow('POINT',tuple(TIP+[0,-.6,.4]),0,(.75,.85,1.),.3)
    from PIL import Image,ImageDraw,ImageFont
    f_=f'{HERE}/tex/dnt8.png'
    if not os.path.exists(f_): im=Image.new('RGB',(900,640),(255,214,10)); d=ImageDraw.Draw(im); d.rectangle((16,16,884,624),outline=(20,18,16),width=20); T=lambda y,s_,z,c: d.text((450,y),s_,font=ImageFont.truetype(f'{ROOT}/Anton.ttf',z),fill=c,anchor='mm'); T(170,'DO NOT',190,(20,18,16)); T(370,'TOUCH!',200,(214,10,20)); T(545,"(SERIOUSLY.)",86,(20,18,16)); im.save(f_)
    SG=link(D.objects.new('sg',None)); po=box('spo',princ('wood',(.80,.52,.27),.5,bump=.4,bscale=16),(-.05,-.04,-.8),(.05,.04,2.0),.01); po.parent=SG; pl=plate('dnt','dnt8',1.35,.96,parent=SG); pl.location=(0,-.07,1.72); SG.location=(1.62,.25,.62); SG.rotation_euler=(0,.06,-.25)
    light('AREA',(-5,-7,6),520,(1,.90,.84),1.6,look=(0,0,1)); light('AREA',(6,-4,4),420,(.45,.30,1.),1.8,look=(0,0,1)); light('AREA',(0,5,6.5),420,(1.,.25,.60),3,look=(0,0,1)); kl_=light('AREA',(1.5,-9,2.0),150,(.95,.95,1.),1.2,look=(0,0,1))
    global G
    G=dict(you=Germ('you'),pink=Germ('pink',shape='cat',frame=(.95,.95,.95),hatc=(.95,.95,.97)),blue=Germ('blue',hat=False,shape='square',lens=((1,.9,.2),(1,.5,.1),(1,.1,.2),(.5,0,.4)),nf=300),orange=Germ('orange',shape='avi',two=1.,hatc=(.9,.05,.05),nf=300)); c=cam(30,2.2)
    PA=dict(you=(.0,-1.7,.78,.10),pink=(-1.35,-.9,.72,.55),blue=(-2.3,.6,.66,.7),orange=(1.62,-.8,.60,-.6)); PB=dict(you=(.86,-.95,.66,-.55),blue=(-1.34,-.72,.74,.12),pink=(-2.15,1.25,.66,.55),orange=(1.95,.55,.62,-.7))
    for f in range(-1,130):
        t=f/FPS; a_=kf(t,(0,-.50),(3.5,.22)); D_=kl(t,(0,10.5),(.25,8.6),(SEE,7.6),(SEE+.12,6.6),(3.8,5.4)); lk=np.array([.35,0,kf(t,(0,1.7),(SEE,2.0),(3.8,1.35))]); cp=np.array([math.sin(a_)*D_+.3,-math.cos(a_)*D_,kf(t,(0,1.0),(SEE,1.1),(3.8,1.5))]); sh=shk(t,.012+.05*math.exp(-max(t-SEE,0)*6)*(t>SEE),10); key(c,f,cp+sh,lk+sh*.4,roll=kf(t,(0,.14),(SEE,-.04),(3.8,.05)),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,24),(SEE,28),(3.8,32))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-[.2,-1.,1.2])))
        for i,(k,(x,y,sc,rz)) in enumerate(PA.items()): st=(t*2.2+i*.37); fr=min(1,t/1.5+.15); w=1-fr; hp=.10*abs(math.sin(st*math.pi)); G[k].put(f,(x*(1+.35*w)-1.0*w,y-1.3*w,.10+.86*sc+hp),eul=(0,.14*math.sin(st*math.pi),rz),scale=sc)
        key(tp,f,tuple(TIP),scale=.17+.015*math.sin(t*6.5)); keyv(tl.data,'energy',f,6+3*math.sin(t*6.5)); keyv(nl.data,'energy',f,30+16*math.sin(t*6.5)); keyv(zl.data,'energy',f,0)
    for f in range(199,320):
        t=(f-200)/FPS; q=t-BOOP; fr=max(q,0); a_=kf(t,(0,-.16),(BOOP,.06)); D_=kl(t,(0,5.6),(BOOP-.8,4.8),(BOOP,4.2),(BOOP+.10,3.7),(BOOP+1,3.4)); lk=np.array([-.15,-.4,1.18])*(1-0)+np.array([-.10,0,.12])*float(ss(.4,BOOP,t)); cp=lk+np.array([math.sin(a_)*D_,-math.cos(a_)*D_,.25]); sh=shk(t,.004+.16*(q>0)*math.exp(-fr*2),11); key(c,f,cp+sh,lk+sh*.4,roll=.03*math.sin(t*1.3)+.06*(q>0)*math.sin(t*50),up=(0,0,1)); keyv(c.data,'lens',f,27.5); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-(TIP+[-.05,-.1,0]))))
        for i,(k,(x,y,sc,rz)) in enumerate(PB.items()): j=.035*(q>0)*np.sin(np.array([91,77,83])*t+i); ln=.16*float(ss(.5,BOOP,t))*(k=='blue'); G[k].put(f,(x+ln*.7+j[0],y+j[1],.10+.86*sc+j[2]),eul=(0,.10*(k=='blue')*float(ss(.5,BOOP,t))-.06*(k=='you'),rz),scale=sc)
        key(tp,f,tuple(TIP+.0*fr),scale=(.17+.012*math.sin(t*6.5))*(1+.9*min(1,fr*20)*(q>0))); keyv(tl.data,'energy',f,6+3*math.sin(t*6.5)+120*(q>0)*(1-math.exp(-fr*25))); keyv(nl.data,'energy',f,30+16*math.sin(t*6.5)+420*(q>0)*(1-math.exp(-fr*14))); keyv(zl.data,'energy',f,300*(q>0)*(1-math.exp(-fr*20)))
    zm=emit('zap',(.80,.90,1.),9.)
    def upd(f):
        s.frame_set(f); a=f<199; t=f/FPS if a else (f-200)/FPS; q=-1 if a else t-BOOP; g=.05+.42*np.clip(np.sin(S*2.2-t*7.)*.5+.5,0,1)**3*(1+.4*math.sin(t*6.5)); g=g+(1.7*np.exp(-((S[:,-1:]-S-q*30)*0))*min(1,q*12) if q>0 else 0); fattr(nme,np.repeat(np.clip(g,0,4),14,1),'Glo'); fattr(tp.data,np.full(len(tp.data.vertices),.22+.16*math.sin(t*6.5)+2.*(q>0)),'Glo'); nme.update()
        if a:
            for i,k in enumerate(G): G[k].set(t+i*.7,mo=.10+.25*(t>SEE+.05)*(k!='you')+.45*(t>SEE+.05)*(k=='you')*math.exp(-max(t-SEE-.05,0)*.8),wide=-.2,hands=((-.75,-1.0,.05+.10*math.sin(t*8+i)),(.75,-1.0,.05+.10*math.cos(t*8+i))),sq=-.10-.06*math.sin(t*2.2*2*math.pi+i))
            strands('zapb',np.zeros((8,33,3))+[0,60,0],np.full((8,33),1e-5),zm,nseg=6)
        else:
            u=float(ss(.55,BOOP-.02,t)); u=u**1.0; hes=.05*math.sin(t*9)*math.sin(math.pi*u); pg=np.array(D.objects['GE_blue'].matrix_world.inverted()@Vector(tuple(TIP+[-.14,-.10,-.0]))); rest=np.array([1.22,-.75,.10]); hd=rest*(1-u)+(pg-nrm(pg[None])[0]*.16)*u+np.array([0,0,hes])
            for i,k in enumerate(G):
                sk=q>0; kw=dict(mo=.08+.9*sk+.35*(k=='you')*float(ss(.8,1.6,t)),wide=.5 if k=='blue' and not sk else -.3,sq=-.25*sk+.04*math.sin(t*5+i),wob=1.+4*sk,arms=.105 if k=='blue' else .075); G[k].set(t+i*.7,hands=((-1.0,-.5,-.35),tuple(hd)) if k=='blue' else ((-1.2,-.4,1.0),(1.2,-.4,1.0)) if sk else ((-.95,-.80,.25*float(ss(.8,1.6,t))*(k=='you')-.2),(.95,-.80,.45*float(ss(.8,1.6,t))*(k=='you')-.2)),haz=(.45+.05*math.sin(t*70))*sk,**kw)
            if q>0:
                rr=np.random.default_rng(int(f)); d=nrm(rr.normal(0,1,(10,3))+[-.35,-.45,.2]); B=[TIP+e*rr.uniform(1.,2.9) for e in d]; B[0]=np.array([.98,-1.1,1.4]); B[1]=np.array([-1.25,-1.0,1.3]); B[2]=np.array([-1.7,.8,1.2]); bolts('zapb',[TIP]*10,B,zm,int(f),amp=.30,w=.026)
            else: strands('zapb',np.zeros((10,33,3))+[0,60,0],np.full((10,33),1e-5),zm,nseg=6)
    return upd
if __name__=='__main__': run('c6',build)
