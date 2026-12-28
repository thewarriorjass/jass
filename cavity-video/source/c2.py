"""All shots of Grandma in her armchair. Sections: reveal 0, candy 100, feel 200, scream 300, gold 400, snore 500."""
from gran8 import *
from mosq import env
from lift import box
from c1 import confetti
E_=lambda k,d: float(os.environ.get(k,d)); BITE=E_('BITE','.95'); TING=E_('TING','.9'); SCR=E_('SCR','.10'); DIVE2=E_('DIVE2','2.6'); FRES=float(os.environ.get('FRES','.07'))
SEC=dict(reveal=(0,80),candy=(100,175),feel=(200,290),scream=(300,385),gold=(400,490),snore=(500,665))
def mat_swirl(name='swirl',cols=((1.,.03,.10),(1.,.97,.95),(1.,.62,.02),(1.,.97,.95)),arms=3.):
    """spiral of a lollipop around the local y axis"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'],sx.inputs[0]); M=t.math; x,z=sx.outputs[0],sx.outputs[2]; r=M('SQRT',M('ADD',M('MULTIPLY',x,x),M('MULTIPLY',z,z))); a=M('MULTIPLY',M('ARCTAN2',z,x),arms/6.28319); u=M('FRACT',M('ADD',a,M('MULTIPLY',r,1.35))); n=len(cols); st=[]
    for i,c in enumerate(cols): st+=[(i/n+.012,c),((i+1)/n-.012,c)]
    t.l(t.ramp(u,st).outputs[0],I['Base Color']); I['Roughness'].default_value=.10; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.02; I['Subsurface Weight'].default_value=.2; I['Subsurface Scale'].default_value=.2; t.l(p.outputs[0],t.out.inputs[0]); return m
def lolly():
    m=mat_swirl(); O=[]
    def sd(P,bite):
        x,y,z=P[...,0],P[...,1],P[...,2]; r=np.hypot(x,z); q=np.stack([np.maximum(r-1.75,0),np.maximum(np.abs(y)-.16,0)],-1); d=np.linalg.norm(q,axis=-1)-.30+.03*np.cos(3*np.arctan2(z,x)+r*8.5)
        if bite:
            for c,k in (((-.55,0,1.75),.62),((.25,0,1.95),.60),((-1.15,0,1.25),.45),((.95,0,1.75),.42)): d=np.maximum(d,k-np.linalg.norm(P-np.array(c),axis=-1)+.05*noise(P*4))
        return d
    g=link(D.objects.new('lol',None)); st=princ('stick',(.98,.97,.95),.35,coat=.6)
    for b in (0,1): V,F=polygonize(lambda P:sd(P,b),(-2.2,-.6,-2.2),(2.2,.6,2.2),.05); me=D.meshes.new('lol%d'%b); fast_mesh(me,np.asarray(V),F); me.materials.append(m); o=link(D.objects.new('lol%d'%b,me)); o.parent=g; O.append(o)
    s_=strands('lst',np.array([[[0,0,-1.6],[0,0,-6],[0,0,-14.]]]),np.full((1,3),.17),st,nseg=14); s_.parent=g; return g,O
def shards(n,name='shd',seed=2):
    r=np.random.default_rng(seed); ms=[princ('shm%d'%i,c,.08,coat=1,emis=c,es=.15) for i,c in enumerate(((1.,.03,.10),(1.,.95,.93),(1.,.62,.02)))]; me=[ico('sh%d'%i,m,1,disp=lambda p:1+.5*math.sin(p.x*9+p.y*7)) for i,m in enumerate(ms)]; O=[(inst(me[i%3],name),r.uniform(.08,.34),r.uniform(.4,1.,3),r.normal(0,8,3)) for i in range(n)]; v=nrm(r.normal(0,1,(n,3))+[0,-1.0,.35])*r.uniform(4,17,n)[:,None]
    def put(f,q,P0):
        for (o,k,e,w),u in zip(O,v):
            if q<=0: key(o,f,P0,eul=(0,0,0),scale=1e-4); continue
            key(o,f,np.asarray(P0)+u*q+np.array([0,0,-13.])*q*q,eul=tuple(w*q),scale=tuple(k*e))
    return put
def chair():
    m=D.materials.new('velvet'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise',_Scale=.8,_Detail=5.); t.l(tc.outputs['Object'],n.inputs['Vector']); t.l(t.ramp(n.outputs[0],[(.3,(.0,.16,.17)),(.7,(.0,.36,.34))]).outputs[0],I['Base Color']); I['Roughness'].default_value=.6; I['Sheen Weight'].default_value=1.; I['Sheen Tint'].default_value=(.3,1.,.9,1); t.l(p.outputs[0],t.out.inputs[0]); B=[(x*3.4+(1.7 if j%2 else 0),j*3.3-9) for j in range(8) for x in range(-3,4)]
    def sd(P):
        x,y,z=P[...,0],P[...,1],P[...,2]; w=9.6+1.4*np.exp(-((z-6)/7.)**2); q=np.stack([np.maximum(np.abs(x)-w,0),np.maximum(np.abs(y-13.)-1.4,0),np.maximum(np.abs(z+4.)-(17.5-.045*x*x),0)],-1); d=np.linalg.norm(q,axis=-1)-1.0
        for sx in (-1,1): u=np.stack([np.maximum(np.abs(x-sx*(12.2-.10*(y-9)))-.6,0),np.maximum(np.abs(y-8.)-5.2,0),np.maximum(np.abs(z-1.)-(9.5-.25*np.maximum(8-y,0)**1.3),0)],-1); d=smin(d,np.linalg.norm(u,axis=-1)-1.1,.8)
        for bx,bz in B: d=d+.75*np.exp(-((x-bx)**2+(z-bz)**2)/.7)*(np.abs(x)<9.8)*np.exp(-np.maximum(y-11.6,0)**2)
        return d
    f_=f'{HERE}/tex/chair8.npz'
    if not os.path.exists(f_): V,F=polygonize(sd,(-15.5,1.,-24),(15.5,16.5,16.5),.24); np.savez(f'{f_}.{os.getpid()}.npz',V=V,F=F); os.replace(f'{f_}.{os.getpid()}.npz',f_)
    d=np.load(f_); me=D.meshes.new('chair'); fast_mesh(me,np.asarray(d['V'],float),d['F']); me.materials.append(m); link(D.objects.new('chair',me)); g=princ('gbtn',(1.,.66,.20),.2,metallic=1.); k=ico('gbt',g,3); [(lambda o:(setattr(o,'location',(x,11.05,z)),setattr(o,'scale',(.42,.25,.42))))(inst(k,'gbt')) for x,z in B if abs(x)<9.4 and abs(z+4)<14]
def nightcap():
    u=np.linspace(0,1,40); th=np.linspace(0,2*np.pi,48,endpoint=False); c=np.stack([.0+7.2*u**1.9,4.2+.5*u,5.0+5.8*np.sin(np.pi*np.clip(u*.80,0,1))**1.0-5.4*np.clip(u-.55,0,1)**1.3*3.4],1); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.cross(T,[0,1.,0]); N/=np.linalg.norm(N,axis=1,keepdims=True); R=4.95*(1-u)**.62+.35; V=c[:,None]+N[:,None]*(R[:,None]*np.cos(th))[...,None]+np.array([0,1.,0])*(R[:,None]*1.02*np.sin(th))[...,None]; V+=.10*fbm(V*.5,3)[...,None]; n,m=V.shape[:2]; i=np.arange(n*m).reshape(n,m); a,b=i[:-1],i[1:]; F=np.stack([a,np.roll(a,-1,1),np.roll(b,-1,1),b],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); me=D.meshes.new('ncap'); fast_mesh(me,V.reshape(-1,3),F); mt=princ('ncapm',(1,1,1),.8,bump=.5,bscale=14,sss=.1); t=mt.node_tree; at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'; p=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED'][0]; t.links.new(at.outputs['Color'],p.inputs['Base Color']); me.materials.append(mt); k=np.repeat((np.sin(u*44)>0)[:,None],m,1); colattr(me,np.where(k[...,None],np.array([.10,.22,.95]),np.array([.95,.95,1.])).reshape(-1,3)); o=link(D.objects.new('ncap',me)); fl=princ('pomm',(.98,.98,1.),.8,sss=.2); r=np.random.default_rng(3); d=nrm(r.normal(0,1,(900,3))); w=np.linspace(0,1,4); e=c[-1]; ps=strands('pom',e+d[:,None]*(1.25*w)[None,:,None]*r.uniform(.8,1.1,900)[:,None,None],.05*(1-.5*w)[None]*np.ones((900,1)),fl,nseg=4); th2=np.linspace(0,2*np.pi,60); cu=strands('cuff',np.stack([5.15*np.cos(th2),4.2+5.15*np.sin(th2),5.0+0*th2-.55*np.sin(th2)*-1],1)[None],np.full((1,60),.75),fl,nseg=16); return [o,ps,cu]
def build(s):
    env('interior',.55,rot=2.2,sat=1.35,ex=.06); s.cycles.max_bounces=5; g=Gran8(res=FRES); g.make_scream(FRES); nk=inst(ico('neckp',D.materials['fgran'] if 'fgran' in D.materials else [m_ for m_ in D.materials if m_.name.startswith('fgrin')][0],4),'neckp'); nk.location=(0,4.9,-10.2); nk.scale=(2.25,2.25,2.6); nk.parent=g.bd; colattr(nk.data,np.tile([.80,.44,.34],(len(nk.data.vertices),1))); chair(); lg,LO=lolly(); sh=shards(90); L1=light('AREA',(-14,-22,12),5200,(1,.86,.66),6,look=(0,0,-1)); L2=light('AREA',(18,-14,4),3400,(.50,.70,1),6,look=(0,0,-1)); L3=light('AREA',(10,18,16),4200,(1,.45,.60),5,look=(0,0,0)); LR=light('POINT',(0,-9,-2),0,(1,.03,.03),1.5); c=cam(50,2.6); cap=nightcap()
    for o in cap: o.parent=g.hd
    gold=princ('gold',(1.,.62,.10),.12,metallic=1.,coat=1.); gt=g.teeth[(-1,1)]; g2=link(D.objects.new('goldt',gt.data.copy())); g2.data.materials.clear(); g2.data.materials.append(gold); g2.parent=gt.parent; g2.location=gt.location; g2.scale=[q*1.03 for q in gt.scale]; g2.rotation_euler=gt.rotation_euler
    ms=np.array([0,-.9,-2.3]); hid=(0,60,-60)
    def vis(o,f,on): o.hide_render=not on; o.keyframe_insert('hide_render',frame=f)
    def camk(f,cp,lk,ln,roll=0.,foc=None,sh_=0.,seed=5): t=f/FPS; h=shk(t,sh_,10,seed); key(c,f,np.asarray(cp)+h,np.asarray(lk)+h*.5,roll=roll,up=(0,0,1)); keyv(c.data,'lens',f,ln); keyv(c.data.dof,'focus_distance',f,float(foc if foc else np.linalg.norm(np.asarray(cp)-ms)))
    for name,(a,b) in SEC.items():
        for f in range(a-1,b+1):
            t=(f-a)/FPS; nt=name=='snore'; kw={}; lol=(hid,(0,0,0),1.); bit=0; q=0; red=0.
            if name=='reveal':
                u=1-math.exp(-t*3.4) if t>0 else 0; D_=5.2+41*u**1.25; cp=np.array([-1.3*(1-u)+5*u*.6-3*min(t,1.5)*u*.6,-D_,-2.5+1.6*u]); camk(f,cp,(-.45*(1-u),0,-2.15*(1-u)-1.6*u),kf(t,(0,34),(.9,46)),roll=-.45*(1-u)+.05*math.sin(t*2),sh_=.05*u); st='grin'; kw=dict(head=(.04*math.sin(t*6),.10*math.sin(t*3.2),.16*math.sin(t*2.1)),glo=(0,-.02,.10*abs(math.sin(t*6))))
            elif name=='candy':
                k=t-BITE; q=k; e=float(ss(0,BITE-.18,t)); op=(t<BITE-.03)*(t>.16); st='open' if op else 'grin'; mu=.5+.5*math.sin(max(k,0)*24); kw=dict(head=(-.10*op+.10*math.exp(-max(k,0)*7)*(k>0)*math.cos(k*30)+.05*mu*(k>.25),0,.05*math.sin(t*4)),smile=0,flush=.25)
                x=lerp(np.array([7.5,-8,-11.]),np.array([.25,-2.9,-4.05]),e); 
                if k>0: x=np.array([.25+3.2*min(1,k*2.2)**2,-2.9-1.5*min(1,k*2.2),-4.05-2.2*min(1,k*2.2)**2])
                lol=(x,(-.12,.55*(1-e)+.10*math.sin(t*9)+.35*max(k,0),.25*(1-e)),1.); bit=k>0; D_=kl(t,(0,30),(BITE-.15,17),(BITE,13.5),(BITE+.12,15.5),(2.5,14.)); a_=kf(t,(0,-.34),(BITE,.12),(2.5,.25)); camk(f,(math.sin(a_)*D_,-math.cos(a_)*D_,-3.3),(.1,0,-1.9),kf(t,(0,40),(BITE,48),(2.5,46)),roll=kf(t,(0,.12),(BITE,-.05)),sh_=.06+.55*math.exp(-max(k,0)*6)*(k>0))
            elif name=='feel':
                mu=.5+.5*math.sin(t*15); st='shut'; kw=dict(puff=.42+.28*mu,smile=.75,head=(.03*math.sin(t*15),.13*math.sin(t*4.6),.10*math.sin(t*2.3)),flush=.35,glo=(0,-.02,.06*mu)); lol=(np.array([1.35,-3.25,-4.8+.12*mu]),(-.35,.42+.03*mu,-.3),.86); bit=1; D_=kf(t,(0,31),(.5,27),(3,22)); a_=kf(t,(0,.30),(3,-.12)); camk(f,(math.sin(a_)*D_,-math.cos(a_)*D_,-1.4),(0,0,-1.9),46,roll=.05*math.sin(t*2.3),sh_=.05)
            elif name=='scream':
                k=t-SCR; st='scream' if k>0 else 'shut'; e=1-math.exp(-max(k,0)*8); w=.05*(k>0)*math.exp(-max(k,0)*.8); kw=dict(blown=k>0,flush=.9*e,head=(-.24*e+w*math.sin(t*71),w*math.sin(t*63),w*1.3*math.sin(t*57)),gl=(0,.16*e+.05*math.sin(t*50)*(k>0),0),glo=(0,-1.4*e,1.3*e),sweat=k>0,puff=0); D_=kl(t,(0,24),(SCR,22),(SCR+.14,13.),(SCR+.7,11.4),(3.,8.2)); camk(f,(1.0*math.sin(t*2),-D_,-4.2),(0,0,-1.6),kl(t,(0,40),(SCR,40),(SCR+.14,27),(3,26)),roll=.10*math.sin(t*9)*(k>0),sh_=.05+.50*(k>0)*math.exp(-max(k,0)*1.1)); red=2600*e
                lol=(np.array([4+12*max(k,0),-6-6*max(k,0),-7+13*max(k,0)-11*max(k,0)**2]),(2*k,5*k,3*k),.8); bit=1
            elif name=='gold':
                st='grin'; kw=dict(head=(.03*math.sin(t*7),.16+.08*math.sin(t*3),-.10+.12*math.sin(t*2)),smile=0,flush=.15); lol=(np.array([4.6+.3*math.sin(t*4),-3.2,-3.6+2.6*(float(ss(-.1,.35,t))-1)*3+.3*math.sin(t*8)]),(-.10,.30+.12*math.sin(t*8),-.25),1.12); D_=kl(t,(0,36),(.22,29),(TING,25),(TING+.10,17.5),(3.,14.5)); u=float(ss(TING-.05,TING+.12,t)); camk(f,(kf(t,(0,-4),(3,3)),-D_,-2.2),(.35*(1-u),0,-1.3*(1-u)-2.0*u),50,roll=.04*math.sin(t*2),sh_=.05+.2*math.exp(-max(t-TING,0)*8)*(t>TING))
            else:
                br=.5-.5*math.cos(t*2*math.pi/1.6); st='scream'; kw=dict(head=(-.16-.07*br,.24,.10),flush=.05,gl=(.10,.10,0),glo=(.15,-.12,-.55)); u=float(ss(DIVE2,DIVE2+.62,t))**1.5; cp0=np.array([kf(t,(0,-7),(DIVE2,-1.0)),-kf(t,(0,34),(DIVE2,17)),kf(t,(0,1.5),(DIVE2,-3.4))]); E=__import__('mathutils').Euler(kw['head']); pv=Vector((0,4.8,-6.5)); mo=np.array(pv-E.to_matrix()@pv+E.to_matrix()@Vector((0,-.2,-2.62))); inn=np.array(pv-E.to_matrix()@pv+E.to_matrix()@Vector((0,2.9,-2.62))); cp=cp0*(1-u)+(mo*.35+inn*.65)*u; lk=np.array([0,0,-1.2])*(1-min(1,t/DIVE2))+mo*min(1,t/DIVE2); lk=lk*(1-u)+(inn+(inn-mo)*2)*u; camk(f,cp,lk,kf(t,(0,42),(DIVE2,40),(DIVE2+.5,15)),roll=kf(t,(0,-.10),(DIVE2,.05),(DIVE2+.62,-.5)),sh_=.04,foc=max(float(np.linalg.norm(cp-mo)),.6))
            g.put(f,state=st,**kw); key(lg,f,lol[0],eul=lol[1],scale=lol[2]); vis(LO[0],f,not bit); vis(LO[1],f,bool(bit)); sh(f,q if name=='candy' else 0,(.2,-2.2,-2.6))
            for o in cap: vis(o,f,nt)
            if nt:
                for o in g.h0+g.h1: vis(o,f,False)
            gg=name=='gold'; vis(g2,f,gg); vis(gt,f,st=='grin' and not gg)
            for L_,d_,n_,cd,cn in ((L1,5200,1500,(1,.86,.66),(.35,.50,1.)),(L2,3400,4200,(.5,.7,1),(1.,.55,.20)),(L3,4200,2600,(1,.45,.6),(.4,.3,1.))): keyv(L_.data,'energy',f,n_ if nt else d_); L_.data.color=cn if nt else cd; L_.data.keyframe_insert('color',frame=f)
            keyv(LR.data,'energy',f,red)
    bg=[n for n in s.world.node_tree.nodes if n.type=='BACKGROUND'][0].inputs[1]
    def upd(f): bg.default_value=.14 if f>=499 else .55
    return upd
if __name__=='__main__': run('c2',build)
