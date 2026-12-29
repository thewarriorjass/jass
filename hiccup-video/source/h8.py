"""Shot 9: hold your breath, 3-2-1, the giant turns purple above a small city. Shot 10 (from C1): the biggest hiccup of all: the whole city jumps. Shot 11 (from C2): everything comes back down."""
import os
from air import *
C1=int(ENV('C1',100)); C2=int(ENV('C2',165)); N=int(ENV('N8',260)); HAT=ENV('H8HAT',1.3); BZ=C1/FPS
GZ=-14.5
def mat_house(name,wall,win=(1.,.62,.16),es=1.9,w=.62,h=.78):
    """walls with rows of lit windows"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; M=t.math; tc=t.n('ShaderNodeTexCoord'); g=t.n('ShaderNodeNewGeometry'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'],sx.inputs[0]); oi=t.n('ShaderNodeObjectInfo').outputs['Random']; sn=t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Normal'],sn.inputs[0]); side=M('GREATER_THAN',M('ABSOLUTE',sn.outputs[0]),.5); u=M('ADD',M('MULTIPLY',sx.outputs[1],side),M('MULTIPLY',sx.outputs[0],M('SUBTRACT',1.,side))); a=M('DIVIDE',M('ADD',u,50.),w); b=M('DIVIDE',M('ADD',sx.outputs[2],50.),h); fa,fb=M('FRACT',a),M('FRACT',b); inb=M('MULTIPLY',M('MULTIPLY',M('GREATER_THAN',fa,.26),M('LESS_THAN',fa,.76)),M('MULTIPLY',M('GREATER_THAN',fb,.24),M('LESS_THAN',fb,.74))); roof=M('LESS_THAN',M('ABSOLUTE',sn.outputs[2]),.5); inb=M('MULTIPLY',inb,roof)
    cv=t.n('ShaderNodeCombineXYZ'); t.l(M('FLOOR',a),cv.inputs[0]); t.l(M('FLOOR',b),cv.inputs[1]); t.l(M('MULTIPLY',oi,97.),cv.inputs[2]); wn=t.n('ShaderNodeTexWhiteNoise',noise_dimensions='3D'); t.l(cv.outputs[0],wn.inputs['Vector']); lit=M('GREATER_THAN',wn.outputs['Value'],.34); mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(inb,mx.inputs[0]); mx.inputs[6].default_value=(*wall,1); mx.inputs[7].default_value=(.03,.03,.07,1); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.4; I['Coat Weight'].default_value=.4; I['Emission Color'].default_value=(*win,1); t.l(M('MULTIPLY',M('MULTIPLY',inb,lit),es),I['Emission Strength']); t.l(p.outputs[0],t.out.inputs[0]); return m
def build(s):
    world((.10,.03,.20),1.); s.view_settings.exposure=.08; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=20; r=np.random.default_rng(21); p=Person(extra=('puffA',),shirt=dict(col=(.0,.75,.80),col2=(1.,.25,.60))); p.g.location=(0,0,0); c=cam(33,3.)
    b1=backdrop(c,cols=((.03,.01,.14),(.16,.02,.32),(.75,.08,.30),(1.,.42,.10)),z=-95,sc=78); b1.location=(0,-26,-95)
    LL=faces3(1.,warm=(1.,.62,.42),cool=(.30,.55,1),back=(1.,.30,.55)); LL.append(light('AREA',(-4,-22,-2),900,(1,.80,.62),4,look=(0,-8,-10))); LL.append(light('AREA',(12,-20,8),1500,(.55,.45,1.),5,look=(0,-8,-12)))
    gm=princ('street',(.035,.03,.07),.35,coat=.6); gd=boxm('ground',gm,(160,120,1.)); gd.location=(0,20,GZ-.5)
    MH=[mat_house(f'hm{i}',w_,win=q) for i,(w_,q) in enumerate((((.80,.16,.20),(1.,.66,.20)),((.10,.30,.75),(1.,.74,.32)),((.95,.45,.08),(1.,.86,.45)),((.45,.12,.62),(.45,.90,1.)),((.05,.55,.52),(1.,.70,.22)),((.85,.80,.78),(1.,.55,.12))))]; rfm=princ('roof',(.12,.10,.16),.5); HO=[]; P0=[]
    for gx in np.arange(-19,19.1,2.75):
        for gy in np.arange(-14.5,-3.4,2.75):
            x=gx+r.normal(0,.18); y=gy+r.normal(0,.18); d=(y+14.5)/11; hh=r.uniform(1.4,3.0)+2.6*d*r.uniform(.5,1.4)+.13*abs(x)*r.uniform(0,1.4); w_=r.uniform(1.6,2.15)
            if abs(x)<3.2: hh=min(hh,2.4+1.8*d)
            o=boxm('hs',MH[r.integers(6)],(w_,w_,hh),.05); q=boxm('rf',rfm,(w_*1.08,w_*1.08,.14)); q.parent=o; q.location=(0,0,hh/2+.05); k=r.integers(3)
            if k==0: a=inst(ico('tank',princ('tankm',(.75,.30,.10),.5),2),'tank'); a.parent=o; a.location=(w_*.2,w_*.1,hh/2+.45); a.scale=(.32,.32,.42)
            if k==1: a=strands('ant',np.array([[(0,0,0),(0,0,.5),(0,0,1.2)]]),np.array([[.05,.04,.02]]),rfm) if 'o_ant' not in D.objects else link(D.objects.new('ant',D.meshes['ant'])); a.parent=o; a.location=(-w_*.2,0,hh/2)
            HO.append((o,hh)); P0.append((x,y,GZ+hh/2))
    P0=np.array(P0); n=len(HO); dist=np.hypot(P0[:,0],P0[:,1]+2)
    # cars with lights
    CA=[]; 
    for i in range(16):
        e=link(D.objects.new('car',None)); cm=princ(f'car{i}',((1,.75,.02),(1,.05,.05),(.05,.75,1),(.95,.95,.95))[i%4],.2,coat=1); b=boxm('cb',cm,(.95,.45,.28),.08); b.parent=e; b.location=(0,0,.25); b=boxm('cc',cm,(.5,.42,.24),.08); b.parent=e; b.location=(-.05,0,.5); q=inst(ico('hl',emit('hlm',(1.,.92,.65),3.),2),'hl'); q.parent=e; q.location=(.48,-.1,.26); q.scale=(.07,.09,.06); q=inst(ico('tl',emit('tlm',(1.,.02,.01),2.),2),'tl'); q.parent=e; q.location=(-.48,-.1,.26); q.scale=(.05,.09,.06); CA.append((e,np.array([r.uniform(-9,9),-13.1+2.75*(i%4)-2.75*(i%4>2)*3,GZ]),r.choice([-1,1])*r.uniform(1.5,3.),r.uniform(3,8),r.uniform(-4,4)))
    # how every house flies: up in a wave, tilting, and down again
    vz=r.uniform(17,30,n)*(1.15-.018*dist).clip(.6,1.1); dly=dist*.006; tw=r.normal(0,1,(n,3)); G_=30.; out=np.c_[P0[:,0]*.16+np.sign(P0[:,0])*2.4*np.exp(-(P0[:,0]/4.)**2),-r.uniform(.2,1.6,n)]
    hat=int(np.argmin(np.abs(P0[:,0]-.3)+np.abs(P0[:,1]+9))); HATV=None
    m=900; aa=r.uniform(0,6.28,m); dr=np.exp(r.normal(-.9,.5,m)).clip(.15,1.2); dm=mat_fog('dust8',(1.,.62,.55),1.,.075,1.4); db=520; dv=np.stack([r.normal(0,7,db),r.normal(-3,4,db),r.uniform(6,28,db)],1); d0=np.stack([r.uniform(-11,11,db),r.uniform(-15,-5,db),0*np.arange(db)+GZ],1); rr=np.exp(r.normal(-2.4,.5,db)).clip(.03,.22); rk=princ('rock',(.55,.42,.52),.6); wn=300; wd=nrm(r.normal(0,1,(wn,3))+[0,-1.4,0]); h=Air(5.); st=230; sp=np.stack([r.uniform(-9,9,st),r.uniform(-12,4,st),r.uniform(-12,9,st)],1); sr=np.exp(r.normal(-3.6,.45,st)).clip(.012,.05); sm=emit('glm',(1.,.70,.35),2.)
    ring=strands('ring',np.zeros((1,140,3))+np.array([0,0,-90.]),np.full((1,140),.1),mat_fog('rgm',(.75,.92,1.),1.2,.5,1.2),nseg=14,cap=False)
    LAND=2*vz/G_
    for f in range(-1,N+2):
        t=f/FPS; A=f<C1-1; C=f>=C2-1; B=not A and not C; q=max(t-BZ,0); u=t-C2/FPS
        if A:
            pq=t/BZ; tr=.012+.06*pq**2; p.face(f,'shut' if t<.10 else 'puffA'); eul=(-.04+.05*pq+tr*math.sin(t*61),tr*math.sin(t*73),.04+tr*math.sin(t*67)); loc=(tr*1.4*math.sin(t*81),0,-.3*pq); sc=(1+.05*math.exp(-((t-.10)*8)**2)+.09*pq,1+.04*pq,1+.03*pq); an=kf(t,(0,.30),(BZ,-.04)); D_=kf(t,(0,23.),(.35,22.),(BZ,17.5)); bp=(t/BZ*3)%1.; cp=np.array([math.sin(an)*D_,-math.cos(an)*D_+.6*math.exp(-bp*7),kf(t,(0,-7.),(BZ,-3.2))]); lk=np.array([0,0,kf(t,(0,-3.6),(BZ,-2.3))]); rl=kf(t,(0,-.10),(BZ,.03)); amp=.02+.05*pq; le=33; fd=D_-1.8
        elif B:
            L,E_,op=jump(q,1.35); p.face(f,'open'); eul=tuple(E_+[-.10,0,0]); loc=tuple(L+[0,0,1.6*math.sin(min(q*2.6,math.pi))]); sc=1.; W_=(C2-C1)/FPS; cp=np.array([kf(q,(0,-1.),(W_,3.2)),kf(q,(0,-14.),(.14,-33.),(W_,-29.)),kf(q,(0,-4.),(.14,-10.),(W_,-8.))]); lk=np.array([0,-3.,kf(q,(0,-1.),(.14,-3.2),(W_,-2.6))]); rl=.10*math.exp(-q*3)+.04*math.sin(q*3); amp=.03+1.1*math.exp(-q*4.); le=kf(q,(0,30),(.12,27),(W_,28)); fd=float(np.linalg.norm(cp-np.array([0,-3.,-1.])))
        else:
            hb=max(u-HAT,0); wh=.35*math.exp(-hb*8)*math.cos(hb*22)*(u>=HAT); p.face(f,'shut'); eul=(.02+.05*wh,.03*math.sin(u*1.8),.08*math.sin(u*1.4)); loc=(0,0,-.8*wh); sc=1.; W_=(N-C2)/FPS; cp=np.array([kf(u,(0,2.6),(W_,.4)),kf(u,(0,-27.),(HAT,-26.),(W_,-22.5)),kf(u,(0,-6.),(W_,-1.))]); lk=np.array([0,0,kf(u,(0,-2.8),(HAT,.6),(W_,1.0))]); rl=.02*math.sin(u); amp=.02+.18*math.exp(-hb*7)*(u>=HAT); le=32; fd=float(np.linalg.norm(cp-np.array([0,-1.,2.])))
        key(p.g,f,loc,eul=eul,scale=sc); sh=shk(t,amp,13); key(c,f,cp+sh,lk+sh*.4,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,le); keyv(c.data.dof,'focus_distance',f,fd)
        for i,((o,hh),x) in enumerate(zip(HO,P0)):
            if A: P=x+np.array([0,0,.04*abs(math.sin(t*31+i))*(t/BZ)**3]); e=(0,0,0)
            else:
                a=max(q-dly[i],0); air=a<LAND[i]; k=min(a,LAND[i]); z=vz[i]*k-.5*G_*k*k; sw=math.sin(math.pi*min(a/LAND[i],1)); b=max(a-LAND[i],0); z=z if air else .5*abs(math.sin(b*11))*math.exp(-b*6); P=x+np.array([out[i,0]*sw*2.2,out[i,1]*sw,z]); e=tuple(tw[i]*.34*sw)
                if i==hat:
                    lt=1.7; tp=9.1+hh/2-.3
                    if B: P=np.array([.3,-7,x[2]+34*q-4*q*q]); e=(q*2.,q*1.,0)
                    else: zz=tp+max(0,(HAT-u))*26; P=np.array([.15,4.2,zz-.8*(.35*math.exp(-max(u-HAT,0)*8)*math.cos(max(u-HAT,0)*22)*(u>=HAT))]); e=(.03,.10*(u>=HAT)+.5*max(0,HAT-u),0)
            key(o,f,P,eul=e)
        for i,(e_,x,v,vv,w) in enumerate(CA):
            if A: P=x+np.array([v*t,0,0]); e=(0,0,0 if v>0 else math.pi)
            else: a=min(q,1.35*1.+.05*i); k=(24+1.3*i); LT=2*k/G_; a=min(q,LT); z=k*a-.5*G_*a*a; P=x+np.array([v*BZ+.0,-vv*.10*a,z]); e=(w*a*(a<LT)*1.2,w*a*(a<LT),0 if v>0 else math.pi)
            key(e_,f,P,eul=e)
        sub=[1,1,1]; keyv(LL[0].data,'energy',f,1500*(1-.45*(t/BZ if A else 0))); hp=onscreen(cp,lk,le,.66+.05*math.sin(t*3),.02+.03*math.sin(t*4),14.) if A else (np.array([float(x) for x in os.environ['HB'].split(',')]) if 'HB' in os.environ else np.array([3.6+5*q,-7-5*q,-3+14*q]) if B else onscreen(cp,lk,le,-.64+.05*math.sin(t*2),.22+.03*math.sin(t*3),16.)); h.put(f,hp,.85,eul=(t,t,0),cam=cp)
    def upd(f):
        t=f/FPS; A=f<C1; C=f>=C2; q=max(t-BZ,0)
        p.red((-9.5+18.5*float(ss(-.02,.95,t/BZ))) if A else (12 if not C else -20),k=.80 if A else .55*math.exp(-q*1.2) if not C else 0.,hot=.0); h.shape(t,wob=.09); h.blow(t); s.frame_set(f); cp=np.array(c.location); on=not A and not C; R=3+34*(1-math.exp(-q*2.6)); P=np.stack([R*(.8+.4*dr/1.2)*np.cos(aa),-6+R*.55*np.sin(aa),GZ+.6+3.*q*np.abs(np.sin(aa*7+dr*9))],1); points('dst',P,dr*(1+2.2*q)*on*max(0,1-q/1.7)*(np.linalg.norm(P-cp,axis=1)>5)+1e-5,dm); P=d0+dv*q-np.array([0,0,15.])*q*q; points('deb',P,rr*(not A)*(P[:,2]>GZ)*(np.linalg.norm(P-cp,axis=1)>5)+1e-5,rk,vel=(dv-np.array([0,0,30.])*q)/FPS*(not A))
        an=np.linspace(0,2*np.pi,140); Rr=1.+44*q; strands('ring',np.stack([Rr*np.cos(an),0*an-3.5-9*q,-2.6+Rr*np.sin(an)],1)[None],np.full((1,140),(.25+2.6*q)*on*(q<.7)+1e-4),D.meshes['ring'].materials[0],nseg=14,cap=False); P=sp+np.stack([.3*np.sin(t+sp[:,1]),0*sp[:,0],.4*np.sin(t*.8+sp[:,0])],1); points('glm',P,sr*(np.linalg.norm(P-cp,axis=1)>8)+1e-5,sm)
    return upd
if __name__=='__main__': run('h8',build)
