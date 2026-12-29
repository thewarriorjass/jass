"""Shot 7: the worst moment number one: a house of cards. Shot 8 (from B0): the worst moment number two: a birthday cake."""
from air import *
HI=ENV('H7HIC',.7); B0=int(ENV('H7B0',50)); CK=ENV('H7CAKE',.6); N=int(ENV('H7N',90))
def mat_card(name,red=True):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'],sx.inputs[0]); M=t.math; x,z=M('ABSOLUTE',sx.outputs[0]),M('ABSOLUTE',sx.outputs[2]); bd=M('MAXIMUM',M('SUBTRACT',x,.78),M('SUBTRACT',z,1.18)); ins=t.ramp(bd,[(0,(1,1,1)),(.001,(0,0,0))]).outputs[0]; d=M('ADD',M('FRACT',M('MULTIPLY',M('ADD',x,z),3.)),M('MULTIPLY',M('FRACT',M('MULTIPLY',M('SUBTRACT',x,z),3.)),1.)); k=t.ramp(d,[(.0,(1.,.78,.70)),(.45,(1.,.78,.70)),(.52,(.85,.0,.04)),(1.,(.85,.0,.04))]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(ins,mx.inputs[0]); mx.inputs[6].default_value=(.98,.96,.92,1); t.l(k,mx.inputs[7]); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.25; I['Coat Weight'].default_value=.8; t.l(p.outputs[0],t.out.inputs[0]); return m
def build(s):
    env('interior',1.0,rot=1.2,sat=1.5,ex=.10); s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=14; r=np.random.default_rng(7); p=Person(shirt=dict(col=(1.,.42,.02),col2=(.05,.35,1.))); faces3(1.); c=cam(32,2.8); FL=light('AREA',(-3,-16,3),700,(1,.86,.72),2.5,look=(0,-5,-4))
    tb=boxm('tab',princ('tabm',(.02,.20,.75),.22,coat=1,col2=(.03,.32,1.),nscale=.6),(60,22,.8),.2); tb.location=(0,-10.,-10.); ZT=-9.6
    # house of cards: tents and floors
    cm=mat_card('cardm'); cards=[]; W_,H_,=1.9,2.7; tl=.36; hx=H_*math.sin(tl); hz=H_*math.cos(tl); Y=-7.2
    for lv in range(3):
        n=3-lv
        for k in range(n):
            xc=(k-(n-1)/2)*2*hx*1.02; z0=ZT+lv*(hz+.10)
            for sg in (-1,1): cards.append((np.array([xc+sg*hx/2,Y,z0+hz/2]),(0,-sg*tl,0),0))
            if k<n-1: cards.append((np.array([xc+hx*1.02,Y,z0+hz+.05]),(0,math.pi/2,0),1))
    CO=[]
    for i,(q,e,fl) in enumerate(cards): o=boxm(f'c{i}',cm,(W_,.035,H_),.0); o.data.transform(__import__('mathutils').Matrix.Rotation(math.pi/2,4,'Z')) if 0 else None; CO.append(o)
    from mathutils import Euler,Quaternion as Q_
    BQ=[(Euler((0,e[1],0)).to_quaternion()@Euler((0,0,math.pi/2)).to_quaternion()) for _,e,_ in cards]; cv=np.stack([r.normal(0,4.2,len(cards)),-r.uniform(4,13,len(cards)),r.uniform(2.5,10,len(cards))],1); cax=nrm(r.normal(0,1,(len(cards),3))); cw=r.uniform(5,14,len(cards))
    # the cake
    icg=princ('ice1',(1.,.30,.52),.25,coat=.6,sss=.4,sss_r=(1,.6,.6),sss_s=.3,bump=.12,bscale=3); crm=princ('crm',(1.,.94,.84),.24,coat=.5,sss=.5,sss_r=(1,.85,.65),sss_s=.25,emis=(1,.95,.88),es=.10,bump=.2,bscale=3); cho=princ('cho',(.20,.05,.02),.25,coat=1); ck=link(D.objects.new('cake',None)); 
    def cyl(nm,R0,z0,z1,m): z=np.linspace(0,1,12); o,_=lathe(nm,[0]+[R0*(1-.02)]+[R0]*10+[R0*.97,R0*.9,0],[z0]+[z0]+list(np.linspace(z0+.05,z1-.12,10))+[z1-.03,z1,z1],m); o.parent=ck; return o
    cyl('k1',3.9,0,2.3,icg); cyl('k2',2.7,2.3,4.1,crm); a=np.linspace(0,2*np.pi,200); zd=lambda a,b:.35+.45*np.abs(np.sin(a*b))
    def drip(nm,R0,z,m,b):
        u=np.linspace(0,1,8); A,U=np.meshgrid(np.linspace(0,2*np.pi,240),u,indexing='ij'); L=.30+.65*np.abs(np.sin(A*b))**2.5*(.7+.3*np.sin(A*3)); V=np.stack([(R0+.10*np.sin(np.pi*np.clip(U*1.1,0,1))**.5)*np.cos(A),(R0+.10*np.sin(np.pi*np.clip(U*1.1,0,1))**.5)*np.sin(A),z-L*U],-1).reshape(-1,3); i=np.arange(240*8).reshape(240,8); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); me=D.meshes.new(nm); fast_mesh(me,V,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])); me.materials.append(m); o=link(D.objects.new(nm,me)); o.parent=ck
    drip('d1',3.9,2.32,crm,5.5); drip('d2',2.7,4.12,cho,4.5); bl_=ico('blob',crm,3)
    for k in range(18): a_=k/18*6.283; q=inst(bl_,'blob'); q.parent=ck; q.location=(3.55*math.cos(a_),3.55*math.sin(a_),2.42); q.scale=(.36,.36,.32)
    for i,cc in enumerate(((1,.75,.0),(.0,.65,1.),(.35,1.,.1),(1.,.05,.1))): n=60; a_=r.uniform(0,6.28,n); z_=r.uniform(.15,1.4,n); o=points(f'spr{i}',np.stack([3.93*np.cos(a_),3.93*np.sin(a_),z_],1),np.full(n,.075),princ(f'sprm{i}',cc,.3,coat=1)); o.parent=ck
    fm=[]; 
    for k in range(7):
        a_=k/7*6.283+.2; x_,y_=1.9*math.cos(a_),1.9*math.sin(a_); o=strands(f'cd{k}',np.stack([0*np.arange(8.)+x_,0*np.arange(8.)+y_,np.linspace(4.05,5.5,8)],1)[None],np.full((1,8),.11),princ(f'cdm{k}',((1,.8,.0),(.0,.7,1.),(1.,.05,.3))[k%3],.3,coat=1),nseg=12); o.parent=ck; q=inst(ico('flm',emit('flmm',(1.,.46,.06),2.2),3),'flm'); q.parent=ck; q.location=(x_,y_,5.85); q.scale=(.13,.13,.34); fm.append(q)
    cks=[o for o in D.objects if o.parent is ck]; CB=glow('POINT',(0,-7,-3.),0,(1.,.55,.15),1.); ck.location=(0,-7.4,ZT)
    m=620; a_=r.uniform(0,6.28,m); sv=np.stack([np.cos(a_)*r.uniform(1,7.5,m),-r.uniform(-2.,11,m),r.uniform(1.,11.,m)],1); sr=np.exp(r.normal(-2.45,.6,m)).clip(.03,.42); SD=Drops(m,crm,'cs'); SE=Drops(200,icg,'cs2',seed=3); FV=p.S[1][1]; k_=(FV[:,1]<.7)&(FV[:,2]<2.)&(FV[:,2]>-4.4)&(np.abs(FV[:,0])<3); FV=FV[k_]; fi=r.integers(0,len(FV),150); fb=points('fcr',FV[fi]+[0,-.05,0],np.exp(r.normal(-1.35,.45,150)).clip(.10,.55)*np.where((np.abs(FV[fi][:,0])<.95)&(np.abs(FV[fi][:,2]+2.6)<.9),.0,1),crm); fb.parent=p.g; h=Air(4.)
    for f in range(-1,N+2):
        B=f>=B0-1; t=f/FPS if not B else (f-B0)/FPS; hh=CK if B else HI; q=t-hh; e=max(q,0); L,E_,op=jump(q,.9)
        if not B:
            p.face(f,'open' if op else 'shut'); key(p.g,f,L,eul=E_+[.16*float(ss(0,.3,t))*float(ss(.02,-.1,q))+.05,0,.05*math.sin(t*3)]); an=kf(t,(0,-.45),(HI,-.12),(HI+.8,.25)); D_=kf(t,(0,17.),(HI-.05,14.),(HI+.12,18.),(HI+.8,17.)); tg=np.array([0,-4.,kf(t,(0,-5.4),(HI-.05,-4.6),(HI+.15,-3.6))]); cp=tg+np.array([math.sin(an)*D_,-math.cos(an)*D_,kf(t,(0,.8),(HI,1.8),(HI+.8,2.6))]); hp=np.array([2.9+.2*math.sin(t*3),-9.5,-2.2+.2*math.sin(t*4)]) if q<0 else np.array([2.9+3*e,-9.5-4*e,-2.2+4*e]); fd=D_-3.2 if q<.1 else D_-1.5
        else:
            dn=float(ss(-.03,.09,q)); up=float(ss(.16,.42,q)); key(p.g,f,(0,-1.2*dn-3.2*dn*(1-up),-.4*float(ss(-.3,-.03,q))*-1-3.9*dn*(1-up)-.3*up),eul=(.05-.20*float(ss(-.3,-.04,q))*(q<0)+.62*dn*(1-up)-.10*up,0,.10*math.sin(t*3)*(q<0)+.10*math.exp(-e*3)*math.sin(e*18))); p.face(f,'open' if q>-.02 else 'puffA'if 0 else('open' if q>-.02 else 'shut')); an=kf(t,(0,.42),(CK,.12),(CK+.8,-.22)); D_=kf(t,(0,18.5),(CK-.05,15.5),(CK+.14,17.),(CK+.8,14.5)); tg=np.array([0,-3.,kf(t,(0,-3.8),(CK,-3.4),(CK+.3,-2.6),(CK+.8,-1.8))]); cp=tg+np.array([math.sin(an)*D_,-math.cos(an)*D_,kf(t,(0,3.2),(CK,2.4),(CK+.8,1.2))]); hp=np.array([-3.5+.2*math.sin(t*3),-9.5,-1.4+.2*math.sin(t*4)]) if q<0 else np.array([-3.5-3*e,-9.5-3*e,-1.4+4*e]); fd=D_-3.
        am=.02+.55*math.exp(-e*6)*(q>=0); sh=shk(t,am,13); key(c,f,cp+sh,tg+sh*.4,roll=kf(q,(-.6,.10 if not B else -.12),(0,-.04),(.8,.10)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,fd); h.put(f,hp,.62,eul=(t,t,0),cam=cp)
        for o,(q0,_,_),bq,v,ax,w in zip(CO,cards,BQ,cv,cax,cw):
            if B: key(o,f,(0,0,-60)); continue
            tr=float(ss(-.45,-.02,q))*.03*math.sin(t*50+q0[0]*3); P=q0+v*e-np.array([0,0,15.])*e*e*.5+np.array([tr,0,0]); P[2]=max(P[2],ZT+.05+.1*(q0[2]-ZT)*0); key(o,f,P,quat=Q_(tuple(ax),w*e)@bq)
        key(ck,f,(0,-7.4,ZT if B else -70),scale=(1+.10*float(ss(0,.08,q)),1+.10*float(ss(0,.08,q)),1-.34*float(ss(0,.08,q))) if B else 1.); keyv(CB.data,'energy',f,300*(q<0)*B)
    def upd(f):
        B=f>=B0; t=f/FPS if not B else (f-B0)/FPS; q=t-(CK if B else HI); e=max(q,0); fb.hide_render=not(B and q>.05)
        for i,o in enumerate(fm): o.hide_render=q>-.02 and B; o.scale=(.13+.02*math.sin(t*31+i),.13,.34+.07*math.sin(t*23+i*2))
        h.shape(t,wob=.09); h.blow(t); s.frame_set(f); cp=np.array(c.location); on=B and q>0; P=np.array([0,-7.6,-5.2])+sv*e-np.array([0,0,11.])*e*e; SD.set(P,sr*on*(np.linalg.norm(P-cp,axis=1)>2.6)*(P[:,2]>ZT-.2)+1e-5,(sv-np.array([0,0,22.])*e)*on,k=.06,mx=1.8); w=sv[:200]*[-1,.8,.8]; P=np.array([0,-7.6,-7.])+w*e-np.array([0,0,11.])*e*e; SE.set(P,sr[200:400]*on*(np.linalg.norm(P-cp,axis=1)>2.6)*(P[:,2]>ZT-.2)+1e-5,(w-np.array([0,0,22.])*e)*on,k=.06,mx=1.8)
    return upd
if __name__=='__main__': run('h7',build)
