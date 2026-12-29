"""Shots 5 and 6: sucked down the throat, two steel gates slam shut in front of you: that is the HIC. Shot 13 (from B0): the gates open, light, you are free."""
from air import *
GT=ENV('H5GATE',2.4); B0=int(ENV('H5B0',130)); OPN=ENV('H5OPEN',.8); N=int(ENV('H5N',230))
PT=Path([(0,-34,9),(1.5,-26,7.5),(-1.6,-18,3.5),(1.2,-11,1.6),(0,-5,.4),(0,0,0),(0,8,0),(0,20,0)],1200); SG=float(PT.S[np.argmin(np.linalg.norm(PT.P-np.array([0,0,0]),axis=1))]); RG=2.35
def rad(S,T): return 1.95+.35*np.sin(S*.55)*0+.22*np.sin(S*.8+1)+.55*np.exp(-((S-SG)/2.2)**2)
def disp(V,S,T): ring=np.abs(np.sin(S*2.15))**1.6; return .52*ring*(.62+.38*np.cos(T-1.2))+.14*fbm(V*.9,3)
def steel(name,c=(.46,.55,.70),r=.24): return princ(name,c,r,metallic=.35,coat=.6,bump=.16,bscale=5.,col2=(c[0]*.55,c[1]*.55,c[2]*.6),nscale=1.3)
def mat_hazard():
    m=D.materials.new('haz'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'],sx.inputs[0]); u=t.math('FRACT',t.math('MULTIPLY',t.math('ADD',sx.outputs[0],sx.outputs[2]),1.05)); c=t.ramp(u,[(0,(1.,.60,.0)),(.49,(1.,.60,.0)),(.51,(.012,.012,.014)),(1.,(.012,.012,.014))]).outputs[0]; t.l(c,I['Base Color']); I['Roughness'].default_value=.3; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.08; t.l(c,I['Emission Color']); I['Emission Strength'].default_value=.12; t.l(p.outputs[0],t.out.inputs[0]); return m
def plate(name,pts,mat,y0,th,bev=.05):
    """flat plate cut out along an outline (x,z), th thick"""
    n=len(pts); V=[(x,y0,z) for x,z in pts]+[(x,y0+th,z) for x,z in pts]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]; me=D.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(mat); o=link(D.objects.new(name,me)); import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=2; q.limit_method='ANGLE'; return o
def gates():
    """two half discs with big teeth that lock into each other"""
    st=steel('st1'); hz=mat_hazard(); rv=steel('st2',(.75,.78,.82),.18); G=[]; zt=np.linspace(-2.7,2.7,13); tooth=np.where(np.arange(13)%2==0,.28,-.28)
    for sg in (-1,1):
        e=link(D.objects.new('gate',None)); a=np.linspace(-np.pi/2,np.pi/2,40); arc=[(sg*2.7*math.cos(q),2.7*math.sin(q)) for q in a][1:-1]; edge=[(tooth[i]+sg*.012,zt[i]) for i in range(13)]; out=edge[::-1]+arc; pl=plate('pl',out,st,.0,.55); pl.parent=e
        band=[(tooth[i]+sg*.012,zt[i]) for i in range(1,12)]+[(tooth[i]+sg*.62,zt[i]) for i in range(11,0,-1)]; bd=plate('bd',band,hz,-.10,.12,.02); bd.parent=e
        for q in np.linspace(-1.1,1.1,6): r_=inst(ico('rv',rv,3),'rv'); r_.parent=e; r_.location=(sg*2.12*math.cos(q),-.04,2.12*math.sin(q)); r_.scale=(.13,.09,.13)
        bar=boxm('bar',rv,(1.25,.16,.24),.05); bar.parent=e; bar.location=(sg*1.32,-.08,0)
        for z_ in (-.95,.95): b2=boxm('bar',rv,(.75,.13,.15),.04); b2.parent=e; b2.location=(sg*1.25,-.06,z_)
        G.append(e)
    return G
def build(s):
    world((.10,.012,.03),1.); s.view_settings.exposure=.10; r=np.random.default_rng(5); tm=tissue('thr',tint=(1.25,.62,.98),sat=1.05,val=1.15,rough=.26,bump=.55,veins=.55,glow=.30,glow_col=(1,.12,.42)); tunnel(PT,rad,tm,ns=560,nt=220,uv=(3,.16),disp=disp); G=gates(); h=Air(7.,gust=1.2)
    a=np.linspace(0,2*np.pi,90); rg=strands('frame',np.stack([2.62*np.cos(a),0*a+.1,2.62*np.sin(a)],1)[None],np.full((1,90),.30),steel('st3',(.30,.33,.38),.3),nseg=14,cap=False); bl=[]
    for k in range(8): q=k*math.pi/4+.39; o=inst(ico('lamp',emit('lm',(1.,.10,.02),2.),3),'lamp'); o.location=(2.45*math.cos(q),-.22,2.45*math.sin(q)); o.scale=(.13,)*3; bl.append(o)
    c=cam(15,2.4,clip=.02); HL=glow('POINT',(0,0,0),0,(1.,.72,.62),.5); RL=glow('POINT',(0,-1.6,0),0,(1.,.10,.03),.6); KL=light('AREA',(-1.1,-3.4,1.2),0,(.80,.90,1.),.9,look=(0,0,0)); BL=light('AREA',(0,9,0),0,(1.,.86,.45),4.,look=(0,-3,0)); bk=boxm('sun',emit('sunm',(1.,.56,.08),1.1),(120,.1,120)); bk.location=(0,52,0); SKY=[bk]
    for x_,z_,k_ in ((-6,4,.8),(6,-4,.9),(6.5,8,.7),(-6,-7,.9),(1,-12,1.),(0,10.5,.7),(-7,14,1.),(7,-15,1.),(-12,-1,1.),(12,2,1.)):      # clouds outside
        for j in range(11): q=inst(ico('cl',emit('clm',(1.,.97,.93),1.25),4),'cl'); q.location=(x_+r.normal(0,2.4)*k_,42+r.uniform(-1,1),z_+r.normal(0,.7)*k_); q.scale=(r.uniform(.7,2.)*k_,)*3; SKY.append(q)
    HS=np.array([q for q in np.arange(1.2,PT.L-.6,1.45) if abs(q-SG)>1.5]); ha=np.linspace(-2.35,2.35,70)      # the stiff rings that keep a windpipe open
    for o_ in (0,1): hs=HS[o_::2]; Hq=np.repeat(hs[:,None],70,1); Rr=rad(Hq,0)-.30; hp_=PT.pos(Hq,Rr*np.sin(ha)[None],Rr*np.cos(ha)[None]); strands(f'hoop{o_}',hp_,.17*np.cos(ha/2.35*1.45)[None]**.5*np.ones((len(hs),1)),princ(f'hoopm{o_}',((1.,.80,.62),(1.,.36,.66))[o_],.25,coat=1,emis=((1.,.72,.50),(1.,.16,.48))[o_],es=.22),nseg=12,cap=True)
    SA=SG-.72; S0=2.
    def head(t): return lerp(S0,SA-.0,min(1,max(0,t/GT))**1.55) if t<GT else SA-.0-.55*(1-math.exp(-(t-GT)*5))*1.0
    kg=900; gp=r.uniform(0,SG-.4,kg); ga=r.uniform(0,6.28,kg); gq=r.uniform(.3,1.6,kg); gr=np.exp(r.normal(-3.9,.45,kg)).clip(.007,.045); mo=emit('mo5',(.75,.94,1.),1.6); dn=360; dv=nrm(r.normal(0,1,(dn,3))*[1,.25,1]+[0,-.5,0])*r.uniform(1.,7.,dn)[:,None]; dr=np.exp(r.normal(-3.5,.5,dn)).clip(.01,.07); dm=mat_fog('dust',(1.,.82,.74),1.,.10,1.4)
    for f in range(-1,N+2):
        t=f/FPS; B=f>=B0-1; u=t-B0/FPS; q=max(t-GT,0); o=max(u-OPN,0)
        if not B:
            S=head(t); hp,T,Nn,Bb=PT.frame(S); hp=hp+(Nn*math.cos(t*4)+Bb*math.sin(t*5))*.35*float(ss(GT,GT-.6,t))*float(ss(0,.4,t)); dist=kf(t,(0,1.7),(GT*.5,3.),(GT-.1,3.0),(GT+.10,4.0),(GT+1.2,3.3)); cs=max(S-dist,.3); cp,CT,Cn,Cb=PT.frame(cs); cp=cp+np.array([0,0,.40])+(Cn*math.cos(t*2.6)+Cb*math.sin(t*2.6))*.45*float(ss(GT,GT-.5,t)); lk=PT.at(S+.6); g=kl(t,(GT-.13,1.),(GT,0.)) if t<GT else 0.; vib=.05*math.exp(-q*7)*math.sin(q*70)*(q>0); amp=.02+.03*t/GT+.55*math.exp(-q*6.5)*(t>=GT); rl=kf(t,(0,-.7),(GT*.55,.6),(GT-.1,-.05),(GT+.1,.10),(GT+1,.0)); le=kf(t,(0,11),(GT-.2,15),(GT+.1,22),(GT+1.2,25)); sc=.52
        else:
            E1=max(.6,(N-6-B0)/FPS-OPN); w_=min(o/E1,1.15); cy_=29.*w_**1.5; esc=cy_+2.4*min(1,o*3)+1.6*w_; hp=np.array([.12*math.sin(t*3)*(o==0),-1.25+.10*math.sin(t*4)-.35*float(ss(-.25,0,u-OPN))+esc,-.35*float(ss(.3,0,u))+.08*math.sin(t*5)]); cp=np.array([kf(u,(0,-.9),(OPN,.35),(OPN+1,.0)),-4.6+.8*u*0+.4*float(ss(0,OPN,u))+cy_,kf(u,(0,.9),(OPN,.35),(OPN+1,.1))]); lk=np.array([0,1.+cy_*1.3,0]); g=1.02*float(ss(0,.16,u-OPN))**.7; vib=.02*math.sin(t*60)*float(ss(OPN-.25,OPN,u))*(u<OPN); amp=.015+.10*math.exp(-o*5)*(o>0); rl=kf(u,(0,.10),(OPN,-.04),(OPN+1,.12)); le=kf(u,(0,17),(OPN+1,15)); sc=.52
        for sg,e in zip((-1,1),G): key(e,f,(sg*2.9*g+vib,0,0))
        sh=shk(t,amp,14); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,max(float(np.linalg.norm(cp-hp))-.2,.5)); keyv(c.data.dof,'aperture_fstop',f,2.8); h.put(f,hp,sc,eul=(0,0,0),cam=cp); key(HL,f,cp+(lk-cp)*.10+np.array([0,0,.3])); keyv(HL.data,'energy',f,60 if not B else 26); fl=.72+.28*math.sin(t*2*math.pi*1.6); keyv(RL.data,'energy',f,(110*float(ss(0,.06,q))*fl if not B else 70*fl*float(ss(.05,0,u-OPN)))); keyv(KL.data,'energy',f,240*float(ss(GT-.4,GT,t)) if not B else 240); keyv(BL.data,'energy',f,330*float(ss(0,.2,u-OPN)) if B else 0)
    def upd(f):
        t=f/FPS; B=f>=B0; q=max(t-GT,0); u=t-B0/FPS; [setattr(k_,'hide_render',not B) for k_ in SKY]; sq=0.
        if not B: h.shape(t,wob=.08,tail=.9*float(ss(.1,.5,t))*(t<GT),ax=(0,-1,.1),flat=0) if t<GT else h.shape(t,wob=.08+.25*math.exp(-q*4))
        else: h.shape(t,wob=.09,tail=.9*(u>OPN),ax=(0,-1,0))
        P=h.V; fl=(.62*math.exp(-q*7)*math.cos(q*20) if t>=GT and not B else 0)
        if fl:   # flattened against the steel for a moment
            n=len(h.me.vertices); C=np.empty(n*3,np.float32); h.me.vertices.foreach_get('co',C); C=C.reshape(-1,3); Rm=np.array(h.o.matrix_world.to_3x3().normalized()); W=C@Rm.T; W[:,1]*=1-fl*.9; W[:,[0,2]]*=1+.55*fl; h.me.vertices.foreach_set('co',(W@Rm).astype(np.float32).ravel()); h.me.update()
        h.blow(t); s.frame_set(f); cp=np.array(c.location); mv=(gp+t*26)%(SG-.4); P=PT.pos(mv,gq*np.cos(ga+t),gq*np.sin(ga+t)); T=PT.at(mv,PT.T); points('mo5',P,gr*(np.linalg.norm(P-cp,axis=1)>.6)*(t<GT)+1e-5,mo,vel=T*26/FPS); Q=np.array([0,-.1,0])+dv*(1-math.exp(-q*3.2))/3.2*1.5; Q=np.where((np.arange(dn)%2==0)[:,None],Q+np.c_[0*Q[:,:2],0*Q[:,2]],Q); points('dust',Q,dr*(1+7*q)*(q>0)*(not B)*max(0,1-q/.9)*(np.linalg.norm(Q-cp,axis=1)>1.2)+1e-5,dm)
    return upd
if __name__=='__main__': run('h5',build)
