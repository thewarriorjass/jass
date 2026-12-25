"""Shot 15: her spit is still in there, glowing green. White blood cells pounce, a mast cell bursts and sets off the itch nerve.
Frames 0-50 discovery, 56-120 attack."""
from cells import *
from skimage.measure import marching_cubes
N=124; CUT=54; POP=float(os.environ.get('T15','3.00'))
def wbc(name,seed=0,sub=6):
    cm=D.materials.get('wbc')
    if cm is None:
        cm=D.materials.new('wbc'); t=NT(cm); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; lw=t.n('ShaderNodeLayerWeight',_Blend=.35); t.l(t.ramp(lw.outputs['Facing'],[(0,(.62,.74,.92)),(.6,(.84,.92,1)),(1,(1,1,1))]).outputs[0],I['Base Color']); I['Roughness'].default_value=.32; I['Subsurface Weight'].default_value=.5; I['Subsurface Radius'].default_value=(.4,.7,1.); I['Subsurface Scale'].default_value=.25; I['Coat Weight'].default_value=.7; I['Coat Roughness'].default_value=.10; I['Emission Color'].default_value=(.45,.78,1,1); t.l(t.math('ADD',.05,t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],2.4),.55)),I['Emission Strength']); tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=12.,_Detail=4.); t.l(tc.outputs['Object'],nz.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.5,_Distance=.05); t.l(nz.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0])
    im=ico(name,cm,sub); V=np.array([v.co for v in im.vertices]); V=nrm(V); a1=np.maximum(0,1-np.abs(noise(V*3.4,seed+3))/.10)*ss(-.35,.15,noise(V*2,seed+7)); a2=np.maximum(0,1-np.abs(noise(V*6.2,seed+11))/.12); q=1+.13*fbm(V*1.4,2,seed=seed)+.20*a1+.07*a2+.03*noise(V*13,seed); V=V*q[:,None]; im.vertices.foreach_set('co',V.astype(np.float32).ravel()); im.update(); return im,V
def build(s):
    HZ=(.004,.085,.125); world(HZ,1.); s.view_settings.exposure=.12; r=np.random.default_rng(16); u=np.linspace(0,1,50); C=[];R=[]; n=0
    while len(C)<120 and n<9000:
        n+=1; c0=np.array([r.uniform(-8,8),r.uniform(-3,14),r.uniform(-7,7)]); d=nrm(np.array([r.normal(0,1),r.normal(0,.40),r.normal(0,.6)])); w=np.exp(r.normal(-1.65,.40)); pts=c0+d*((u-.5)*26)[:,None]+np.stack([.45*np.sin(u*r.uniform(12,30)+n),.4*np.sin(u*r.uniform(12,30)+2*n),.45*np.cos(u*r.uniform(12,30)+3*n)],1); dc=np.linalg.norm(pts/[1.,1.,1.],axis=1).min()
        if dc>2.1+w and (pts[:,1][np.hypot(pts[:,0],pts[:,2])<3.4]>1.6).all(): C.append(pts); R.append(w)
    co=haze(princ('col',(.10,.36,.42),.30,coat=.8,sss=.35,sss_s=.10,col2=(.55,.82,.80),nscale=1.2,bump=.55,bscale=14),HZ,6.,19.); bundles('col',C,R,co,r)
    # the itch nerve: one bright branching cable behind the blob
    nm=princ('nerve',(.95,.62,.16),.22,coat=1,bump=.5,bscale=12); np_=[q for q in nm.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; np_.inputs['Emission Color'].default_value=(1,.16,.05,1); C=[];R=[]; root=np.array([5.5,3.2,6.]); 
    for k in range(9): e=np.array([r.uniform(-4.5,3),r.uniform(.8,2.8),r.uniform(-3.,1.5)]); m1=lerp(root,e,.45)+r.normal(0,.7,3); w=np.linspace(0,1,40)[:,None]; p=(1-w)**2*root+2*w*(1-w)*m1+w**2*e; p+=.12*np.sin(w*[17,23,19]+k); C.append(p); R.append(np.interp(np.linspace(0,1,40),[0,.6,.97,1],[.20,.10,.07,.12]))
    strands('nerve',np.array(C),np.array(R),nm,nseg=10); NL=glow('POINT',(1.8,1.,2.6),0,(1,.16,.05),.6)
    gm=mat_spit('spit',(.22,1.,.04),.62); me=D.meshes.new('goo'); me.materials.append(gm); link(D.objects.new('goo',me)); nb=30; q0=nrm(r.normal(0,1,(nb,3)))*r.uniform(.15,1.15,(nb,1)); rb=r.uniform(.22,.60,nb); GL=glow('POINT',(0,-1.5,.6),60,(.35,1,.12),.6); G=np.stack(np.meshgrid(*[np.arange(-2.1,2.15,.07)]*3,indexing='ij'),-1).astype(np.float32); bubs=points('bub',nrm(r.normal(0,1,(60,3)))*r.uniform(.2,1.3,(60,1)),r.uniform(.03,.10,60),glassy('bub',(.8,1,.7),ior=1.1,body=.3,mixc=(.7,1,.4)))
    WM=[wbc(f'w{k}',k) for k in range(4)]; nw=13; W=[]
    for i in range(nw): a=6.283*i/nw+r.uniform(-.2,.2); d=nrm(np.array([math.cos(a),r.uniform(-.75,.35),math.sin(a)*1.1])); W.append((inst(WM[i%4][0],'wb'),d,1.50+r.uniform(0,.22)+(i>8)*1.45,r.uniform(.62,.95),1.92+.10*i*.6,r.uniform(0,6,3)))
    # mast cell, full of grains, in the front
    mm=haze(princ('mast',(.52,.12,.80),.26,coat=1,sss=.4,sss_s=.2,col2=(.80,.30,1.),nscale=3,bump=.8,bscale=9,rim=(.9,.5,1),rim_s=.5),HZ,9,30); MC=np.array([1.35,-1.55,-1.35]); mk=ico('mast',mm,6); MV=np.array([v.co for v in mk.vertices]); MV=nrm(MV); sp_=nrm(r.normal(0,1,(160,3))); bmp=np.exp(-((1-(MV@sp_.T).max(1))/.006)); mk.vertices.foreach_set('co',(MV*(1+.13*bmp+.06*fbm(MV*1.5,2))[:,None]).astype(np.float32).ravel()); mo=inst(mk,'mast'); k=750; hd=nrm(r.normal(0,1,(k,3))+[-.15,-.25,.35]); hs=np.exp(r.normal(1.65,.5,k)).clip(1,14); hr=np.exp(r.normal(-3.1,.45,k)).clip(.015,.12); hm=princ('hist',(.90,.03,.36),.10,coat=1,sss=.3,sss_s=.1,emis=(1,.05,.42),es=.22); PL=glow('POINT',MC,0,(1,.2,.7),.4)
    c=cam(21,1.9); light('POINT',(-1.8,1.4,.8),80,(1,.95,.88),.4,parent=c); light('POINT',(2.2,.4,-1.8),110,(.35,.80,1),.5,parent=c); light('AREA',(-3,5,5),500,(.35,.9,1),2.,look=(0,0,0))
    for f in range(-1,N+2):
        t=f/FPS; qp=max(t-POP,0); on=t>=POP
        for o,d,ds,sc,t0,w in W: q=max(t-t0,0); far=5.6-1.1*t; L=ds if q>.30 else lerp(far,ds,float(ss(0,.30,q))); L=L-.16*math.exp(-max(q-.30,0)*6)*math.sin(max(q-.30,0)*26)*(q>.30); st_=1+.35*math.exp(-((q-.15)/.10)**2)*(q>0); tq=Vector(-d).to_track_quat('Z','Y'); key(o,f,d*L+np.array([0,0,.05*math.sin(t*5+w[0])]),quat=tq@Quaternion((0,0,1),w[0]+.4*t),scale=(sc/math.sqrt(st_),sc/math.sqrt(st_),sc*st_*(.80 if q>.3 else 1.)))
        key(mo,f,MC+np.array([.02*math.sin(t*70),0,.02*math.cos(t*63)])*float(ss(POP-.6,POP,t))*(not on),scale=(.62*(1+.14*float(ss(POP-.5,POP,t)))) if not on else .62*max(1.2*math.exp(-qp*9),.02),eul=(.3*t,.2*t,0)); keyv(PL.data,'energy',f,95*math.exp(-qp*4)*on); e=float(ss(.10,.30,qp))*on; keyv(np_.inputs['Emission Strength'] if False else NL.data,'energy',f,300*e*(.7+.3*math.sin(t*37))); np_.inputs['Emission Strength'].default_value=.10+3.2*e*(.75+.25*math.sin(t*37)); np_.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
        if f<CUT: a=lerp(.95,.05,float(ss(0,1.6,t))); D_=kf(t,(0,3.0),(1.7,4.6)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,1.1),(1.7,.1))]); lk=np.array([0,0,.05]); rl=kf(t,(0,.30),(1.7,-.05)); fo=D_-1.
        else: q=t-CUT/FPS; a=lerp(-.55,.30,float(ss(0,2.2,q))); D_=kf(q,(0,6.8),(1.,5.4),(2.2,6.0)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,-.4+.35*q]); lk=np.array([.12,0,.05]); rl=kf(q,(0,-.16),(2.2,.12)); fo=D_-1.6
        hit=sum(.35*math.exp(-(t-w[4]-.30)*9) for w in W if t>=w[4]+.30); sh=shk(t,.02+.05*hit+.20*math.exp(-qp*5)*on,12); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,fo)
    def upd(f):
        t=f/FPS; sq=1-.22*float(ss(2.0,3.0,t)); P=q0*sq*(1+.10*np.sin(t*3+np.arange(nb)))[:,None]+.08*np.stack([np.sin(t*4+np.arange(nb)*k) for k in (1.3,2.1,1.7)],1); V,F,_,_=marching_cubes(balls(G,P,rb*sq,.22).astype(np.float32),0.,spacing=(.07,)*3); fast_mesh(me,V+G[0,0,0],F[:,::-1]); q=max(t-POP,0); on=t>=POP; L=(1-math.exp(-q*2.2))/2.2; points('hist',MC+hd*(hs*L)[:,None] if on else hd*0+[0,-40,0],hr,hm,vel=hd*(hs*math.exp(-q*2.2)/FPS*on)[:,None])
    return upd
if __name__=='__main__': run('p15',build)
