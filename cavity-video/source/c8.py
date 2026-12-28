"""The drill. Section A (0): a skyscraper of a steel bur comes down behind the running crew. B (200) DRILLED: it eats the hole. C (300) FILLED: white paste. D (400) SEALED: blue light."""
from c3 import *
from c7 import bur
from house import HC_,HN
E_=lambda k,d: float(os.environ.get(k,d)); TOUCH=E_('TOUCH','.45'); B1=E_('B1','.12'); B2=E_('B2','.12'); B3=E_('B3','.12')
def germs(nf=280): return dict(you=Germ('you'),pink=Germ('pink',shape='cat',frame=(.95,.95,.95),hatc=(.95,.95,.97),nf=nf),blue=Germ('blue',hat=False,shape='square',lens=((1,.9,.2),(1,.5,.1),(1,.1,.2),(.5,0,.4)),nf=nf),orange=Germ('orange',shape='avi',two=1.,hatc=(.9,.05,.05),nf=nf),violet=Germ('violet',hat=False,nf=nf,sub=5),teal=Germ('teal',shape='cat',hatc=(1.,.3,.02),frame=(1.,.8,.1),nf=nf,sub=5))
def runner(G,k,f,t,x,y,z,sc,i,rz=0.,hop=.34): st=t*4.6+i*.37; h=abs(math.sin(st*math.pi)); G[k].put(f,(x+.12*math.sin(st*math.pi),y,z+.86*sc+hop*sc*h),eul=(-.18,.20*math.sin(st*math.pi),rz+.15*math.sin(st*math.pi)),scale=sc)
def runpose(G,k,t,i,mo=.95): st=t*4.6+i*.37; h=abs(math.sin(st*math.pi)); G[k].set(t+i,mo=mo*(.75+.25*math.sin(t*23+i)),wide=.1,sq=.26*(1-h)-.16*h,wob=2.5,haz=.24*h,hands=((-1.15,-.25+.3*math.sin(t*21+i),.95+.25*math.sin(t*25+i)),(1.15,-.25-.3*math.sin(t*21+i),.95-.25*math.sin(t*25+i))))
def build(s):
    from mosq import env
    env('interior',.20,rot=2.0,sat=1.3,ex=.05); s.cycles.max_bounces=5; s.cycles.transmission_bounces=3; m=mat_enamel(); r=np.random.default_rng(5); OA=[];OB=[]
    def tag(L,fn): a=set(D.objects); fn(); L.extend(o for o in D.objects if o not in a)
    st=princ('steel',(.80,.82,.87),.13,metallic=1.); 
    def A():
        global gz; gr,gz=ground(m,amp=.10,ext=16); X,Y,Fg=grid(100,90,-34,34,-6,70); b=D.meshes.new('back'); fast_mesh(b,np.stack([X,0*X+17-.012*X*X,Y],-1).reshape(-1,3),Fg); b.materials.append(mat_wet('backm',bs=2.,sss=.2,es=.10,vl=.2,spk=((.88,.78,.80),(1,.97,.97)))); link(D.objects.new('back',b)); colattr(b,(np.array([.86,.03,.07])*(1+.3*fbm(np.stack([X,Y,0*X],-1)*.3,3))[...,None]).reshape(-1,3))
        light('AREA',(-6,-7,8),430,(1,.93,.82),1.6,look=(0,0,.8)); light('AREA',(7,-4,4),340,(.30,.75,1.),2.5,look=(0,0,.8)); light('AREA',(0,9,10),1300,(.55,.85,1.),4,look=(0,2,1.5)); light('AREA',(0,-10,4.5),420,(1.,.80,.70),3.,look=(0,-3.5,0))
    tag(OA,A); BR=link(D.objects.new('BR',None)); BS=link(D.objects.new('BS',None)); BS.parent=BR
    prz=lambda z: np.interp(z,[0,.25,1.0,2.6,3.2,12.],[1.45,1.9,2.2,3.5,3.7,3.9])
    def BU(): bur('big',BS,2.35,14.4,st,nf=6,tw=4.6,point=.14); z=np.linspace(0,12.,60); strands('col',np.stack([0*z,0*z,z],1)[None],prz(z)[None],st,nseg=60).parent=BR; bl=princ('bluer',(.02,.30,.95),.18,coat=1.); z=np.linspace(2.75,3.5,10); strands('colr',np.stack([0*z,0*z,z],1)[None],(prz(z)*np.r_[.9,1.03,1.07,1.07,1.07,1.07,1.07,1.07,1.03,.9])[None],bl,nseg=60).parent=BR
    tag(OA,BU); wm=glassy('watm',(.80,.95,1.),ior=1.2,body=.30,mixc=(.75,.93,1.)); nw=1500; wa=r.uniform(0,6.283,nw); wt=r.uniform(0,.55,nw); wv=np.stack([np.cos(wa),np.sin(wa),r.uniform(.15,1.25,nw)],1)*r.uniform(4,13,nw)[:,None]; wr=np.exp(r.normal(-2.75,.6,nw)).clip(.02,.24); nc=150; cv=nrm(r.normal(0,1,(nc,3))*[1,1,.6]+[0,-.7,.9])*r.uniform(4,12.,nc)[:,None]; ct=r.uniform(0,.6,nc); cm=ico('chp',m,1,disp=lambda p:1+.4*math.sin(p.x*8+p.y*9)); colattr(cm,np.tile([.95,.90,.78],(len(cm.vertices),1))); CH=[(inst(cm,'chip'),r.uniform(.06,.32),r.normal(0,9,3)) for _ in range(nc)]; OA+=[o for o,_,_ in CH]; jets=[(1.9,-.2,6.4),(-1.9,.2,6.4)]
    RP=dict(you=(.35,-1.7,.95),pink=(-1.35,-.6,.84),blue=(1.75,-.1,.82),orange=(-.60,1.2,.80),violet=(1.1,2.2,.76),teal=(-2.2,2.0,.76)); global G
    G=germs(); c=cam(28,2.2); BP=np.array([.35,6.6]); SL=glow('POINT',(BP[0],BP[1]-2.2,.8),0,(.6,.85,1.),.6)
    for f in range(-1,150):
        t=f/FPS; q=t-TOUCH; zt=kf(t,(0,5.2),(TOUCH,-.12)) if q<0 else -.12-.25*min(q,1.5); vb=.03*math.sin(t*97)*(q>0)
        for o in OA: o.hide_render=False; o.keyframe_insert('hide_render',frame=f)
        key(BR,f,(BP[0]+vb,BP[1]-.45*max(q,0),zt+14.2),eul=(.02*math.sin(t*3),.02,0)); key(BS,f,(0,0,0),eul=(0,0,-f*.46)); fw=3.2*t
        for i,(k,(x,y,sc)) in enumerate(RP.items()): runner(G,k,f,t,x*(1+.05*t),y-.55*t+.25*math.sin(t*2+i*2),gz(x,y),sc,i,-.12*x)
        cp=np.array([kf(t,(0,-1.3),(2.,.9),(4.,-.3)),-7.4-.35*t,kf(t,(0,.75),(TOUCH,.55),(4.,.9))]); lk=np.array([.1,0,kf(t,(0,3.5),(TOUCH,2.95),(4.,2.6))]); sh=shk(t,.05+.20*(q>0)*math.exp(-max(q,0)*2.)+.05*(q>0),13); key(c,f,cp+sh,lk+sh*.5,roll=.09*math.sin(t*3.1),up=(0,0,1)); keyv(c.data,'lens',f,kf(t,(0,21),(TOUCH,23),(4,25))); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-[.3,-1.8-.5*t,1.]))); keyv(SL.data,'energy',f,260*(q>0))
        for i,(o,k,w) in enumerate(CH): u=(t+ct[i])%.6; p=np.array([BP[0],BP[1]-.45*max(q,0)-1.2,.1])+cv[i]*u*1.25+np.array([0,0,-9.])*u*u; key(o,f,p,eul=tuple(w*u),scale=k if q>u and np.linalg.norm(p-cp)>1.2 else 1e-4)
    # ------------------------------------------------ the tooth itself
    OF=np.array([0,60.,0]); HCw=HC_+OF
    def Bset():
        global TB,TC,TW_; V,F=tooth_vf(1.); TB=tooth_obj('tb',V,F,tooth_col(V,1.,1.),m,OF); C=tooth_col(V,1.,0.); h_,h,rr=hole(V,1.); ins=(ss(.02,-.06,h_)*(h<.35))[:,None]; C=C*(1-ins)+np.array([.95,.86,.66])*ins; TC=tooth_obj('tc',V,F,C,m,OF); V0,F0=tooth_vf(0.); C=tooth_col(V0); d=np.linalg.norm(V0-HC_,axis=1)*(1+.12*fbm(V0*2,2)); k=ss(.74,.62,d)[:,None]; C=C*(1-k)+np.array([.90,.97,1.])*k; TW_=tooth_obj('tw',V0,F0,C,m,OF)
        a=set(D.objects); mouth_set(m,back=(.03,.30,.62)); 
        for o in D.objects:
            if o not in a and o.parent is None: o.location=Vector(o.location)+Vector(tuple(OF))
        light('AREA',tuple(OF+[-6,-8,8]),430,(1,.95,.88),1.4,look=tuple(OF+[0,0,.8])); light('AREA',tuple(OF+[7,-5,4]),340,(.35,.65,1.),2.5,look=tuple(OF+[0,0,.8])); light('AREA',tuple(OF+[0,6,7]),600,(1.,.35,.70),3,look=tuple(OF+[0,0,.8]))
    tag(OB,Bset); CR=glow('POINT',tuple(HCw-HN*.7),0,(1.,.75,.45),.2); BL=light('POINT',tuple(HCw+HN*1.3),0,(.05,.25,1.),.25); BU2=link(D.objects.new('BU2',None)); BS2=link(D.objects.new('BS2',None)); BS2.parent=BU2
    tag(OB,lambda:(bur('sb',BS2,.50,2.6,st,nf=5,tw=3.4),setattr(strands('sc_',np.array([[[0,0,0],[0,0,.3],[0,0,.5],[0,0,2.],[0,0,6.]]]),np.array([[.36,.42,.60,.66,.66]]),st,nseg=50),'parent',BU2)))
    quat=Vector(tuple(HN)).to_track_quat('Z','Y'); fm=princ('fillm',(.93,.97,1.),.22,coat=1.,sss=.35,bump=.25,bscale=3.); FB=inst(ico('fil',fm,5,disp=lambda p:1+.05*math.sin(p.x*5+p.y*4)),'fil'); NZ=link(D.objects.new('NZ',None)); nzm=princ('nzm',(.03,.03,.05),.25,coat=1.); orm=princ('orm',(1.,.35,.02),.25,coat=1.); WD=link(D.objects.new('WD',None)); bem=D.materials.new('beam'); t_=NT(bem); e_=t_.n('ShaderNodeEmission'); e_.inputs[0].default_value=(.06,.32,1.,1); e_.inputs[1].default_value=1.5; lw=t_.n('ShaderNodeLayerWeight',_Blend=.5); tr=t_.n('ShaderNodeBsdfTransparent'); mx=t_.n('ShaderNodeMixShader'); t_.l(t_.ramp(lw.outputs['Facing'],[(0,(.75,)*3),(1,(0,0,0))]).outputs[0],mx.inputs[0]); t_.l(tr.outputs[0],mx.inputs[1]); t_.l(e_.outputs[0],mx.inputs[2]); t_.l(mx.outputs[0],t_.out.inputs[0])
    def props():
        strands('nz',np.array([[[0,0,0],[0,0,.7],[0,0,1.3],[0,0,1.4],[0,0,5.]]]),np.array([[.17,.22,.34,.62,.66]]),nzm,nseg=40).parent=NZ; strands('nzr',np.array([[[0,0,1.5],[0,0,1.55],[0,0,2.2],[0,0,2.25]]]),np.array([[.6,.72,.72,.6]]),orm,nseg=40).parent=NZ
        strands('wd',np.array([[[0,0,1.5],[0,0,1.6],[0,0,3.],[0,0,8.]]]),np.array([[.45,.52,.6,.75]]),princ('wdm',(.90,.93,.98),.15,coat=1.),nseg=40).parent=WD; gl=inst(ico('wg',emit('wgm',(.10,.40,1.),5.),4),'wg'); gl.parent=WD; gl.location=(0,0,1.5); gl.scale=(.44,.44,.10); strands('bm',np.array([[[0,0,-.1],[0,0,.7],[0,0,1.45]]]),np.array([[.80,.62,.42]]),bem,nseg=40).parent=WD
    tag(OB,props); OB+=[FB]; dn=620; dv=nrm(r.normal(0,1,(dn,3))+HN*1.3+[0,0,.3])*r.uniform(2.,8.,dn)[:,None]; dt=r.uniform(0,.5,dn); dr=np.exp(r.normal(-3.9,.55,dn)).clip(.010,.07); dm=princ('dust',(.62,.34,.10),.5,coat=.4)
    vis=lambda o,f,on: (setattr(o,'hide_render',not on),o.keyframe_insert('hide_render',frame=f)); away=(0,-200,0)
    for sec,(a,b) in dict(B=(200,250),C=(300,350),D_=(400,450)).items():
        for f in range(a-1,b+1):
            t=(f-a)/FPS; h={'B':B1,'C':B2,'D_':B3}[sec]; q=t-h
            for o in OA: vis(o,f,False)
            for o in OB: vis(o,f,True)
            for i,k in enumerate(G): G[k].put(f,(0,-200,0),scale=.001)
            vis(TB,f,sec=='B' and q<.30); vis(TC,f,(sec=='B' and q>=.30) or sec=='C'); vis(TW_,f,sec=='D_'); g_=0; keyv(SL.data,'energy',f,0)
            ang=dict(B=(-.35,7.6,.55),C=(.75,7.0,.35),D_=(-.55,7.2,-.10))[sec]; D__=ang[1]*(1-.10*float(ss(0,1.4,t)))-1.1*math.exp(-max(q,0)*6)*(q>0); a_=ang[0]+.12*t; lk=HCw+np.array([-.15,0,-.05]); cp=lk+np.array([math.sin(a_)*D__,-math.cos(a_)*D__,ang[2]+1.6]); sh=shk(t,.02+(.13 if sec=='B' else .05)*math.exp(-max(q,0)*2.4)*(q>0),12); key(c,f,cp+sh,lk+sh*.4,roll=(.12 if sec=='C' else -.10)*(1-.5*t),up=(0,0,1)); keyv(c.data,'lens',f,33); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-HCw)-.2))
            dep=kf(t,(0,3.4),(h,1.75),(h+.12,.95),(h+.55,.80),(h+.80,4.5)) if sec=='B' else 90; vb=.02*math.sin(t*97); key(BU2,f,HCw+HN*(dep+.0)+np.array([vb,0,0]),quat=quat); key(BS2,f,(0,0,0),eul=(0,0,-f*.46)); vis_=sec=='B'
            fz=float(ss(-.02,.42,q)) if sec=='C' else 0; key(NZ,f,HCw+HN*(kf(t,(0,1.7),(h,.05),(h+.45,.55),(h+.8,2.2)) if sec=='C' else 90),quat=quat); key(FB,f,HCw-HN*(.62-.50*fz) if sec=='C' else away,quat=quat,scale=(.72*fz+1e-4,.72*fz+1e-4,.62*fz+1e-4))
            key(WD,f,HCw+HN*(kf(t,(0,1.6),(h,.12)) if sec=='D_' else 90),quat=quat,scale=1. if sec=='D_' else 1e-4); keyv(BL.data,'energy',f,330*float(ss(-.03,.03,q)) if sec=='D_' else 0); keyv(CR.data,'energy',f,0)
    def upd(f):
        s.frame_set(f); cp=np.array(c.location)
        if f<199:
            t=f/FPS; q=t-TOUCH
            for i,k in enumerate(G): runpose(G,k,t,i)
            u=(t+wt)%.55; p=np.array([BP[0],BP[1]-.45*max(q,0)-.0,.15])+wv*u[:,None]+np.array([0,0,-11.])*(u*u)[:,None]+np.stack([np.cos(wa),np.sin(wa),0*wa],1)*2.0; ok=(q>u)*(p[:,2]>.0)*(np.linalg.norm(p-cp,axis=1)>1.4); points('spray',p,wr*ok+1e-5,wm,vel=(wv+np.array([0,0,-22.])*u[:,None])/FPS); points('dust',np.zeros((dn,3))+[0,-200,0],np.full(dn,1e-5),dm)
            v=np.linspace(0,1,60); J=[np.stack([BP[0]+x*(1-v)+.9*np.sign(x)*v,BP[1]-.45*max(q,0)+y*(1-v)-.6*v,z*(1-v)*1.+(D.objects['BR'].location[2]-14.2+.3)*v],1) for x,y,z in ((2.9,-1.2,9.),(-2.9,-1.2,9.),(.6,-3.0,9.))]; strands('jets',np.array(J),1e-5*np.ones((3,60)),wm,nseg=10)
        elif f<299:
            t=(f-200)/FPS; q=t-B1; u=(t+dt)%.5; p=HCw+HN*.15+dv*u[:,None]+np.array([0,0,-6.])*(u*u)[:,None]; ok=(q>u)*(q-u<.55); points('dust',p,dr*ok+1e-5,dm,vel=dv/FPS); points('spray',np.zeros((nw,3))+[0,-200,0],np.full(nw,1e-5),wm); strands('jets',np.zeros((3,60,3))+[0,-200,0],np.full((3,60),1e-5),wm,nseg=10)
        else: points('dust',np.zeros((dn,3))+[0,-200,0],np.full(dn,1e-5),dm); points('spray',np.zeros((nw,3))+[0,-200,0],np.full(nw,1e-5),wm); strands('jets',np.zeros((3,60,3))+[0,-200,0],np.full((3,60),1e-5),wm,nseg=10)
    return upd
if __name__=='__main__': run('c8',build)
