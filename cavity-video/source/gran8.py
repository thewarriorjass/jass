"""Grandma for episode 8: a wide grin with real teeth (one of them is the house), a gold tooth, sunglasses, candy. State 'grin' next to 'shut' and 'open'."""
from people import *
from mouth import mat_wet, colattr, mat_tooth
W_=1.86
zc=lambda x: -2.34+.205*x*x
hh=lambda x: .56*np.clip(1-(np.abs(x)/W_)**2.2,0,1)**.62
zu=lambda x: zc(x)+.62*hh(x)
zl=lambda x: zc(x)-1.18*hh(x)
_base=nose.sdf
def front_y(x,z):
    """front surface of the closed face at x,z (ray along +y)"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); Y=np.linspace(-1.6,2.6,170); P=np.stack([np.repeat(x.ravel()[:,None],170,1),np.repeat(Y[None],x.size,0),np.repeat(z.ravel()[:,None],170,1)],-1); d=_base(P); i=np.argmax(d<0,1); return Y[i].reshape(x.shape)
_xs=np.linspace(-W_,W_,41); _LIP=None
def lips():
    global _LIP
    if _LIP is None:
        O=[]
        for zf,r0 in ((zu,.165),(zl,.215)): z=zf(_xs); y=front_y(_xs,z+(.12 if zf is zu else -.12)); y=np.convolve(np.pad(y,4,'edge'),np.ones(9)/9,'valid'); O.append((np.stack([_xs,y+.05,z],1),r0*(.55+.45*np.clip(1-(np.abs(_xs)/W_)**3,0,1))))
        _LIP=O
    return _LIP
def tube(P,C,R):
    from scipy.spatial import cKDTree
    u=np.linspace(0,1,len(C)); v=np.linspace(0,1,500); Q=np.stack([np.interp(v,u,C[:,k]) for k in range(3)],1); q=np.interp(v,u,R); d,i=cKDTree(Q).query(P.reshape(-1,3)); return (d-q[i]).reshape(P.shape[:-1])
def grin(P,flare=0.,open_=0.,puff=0.,pinch=0.,solid=False):
    d=_base(P,0.,0.,0.,0.,solid)
    X=P.copy(); X[...,0]=np.abs(X[...,0]); k=np.abs(P[...,1])<6
    d=smin(d,ell(X,(2.50,1.05,-.55),(1.05,.95,.80)),.55); x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x)
    fold=np.abs(ax-(1.15+.62*np.clip((-.35-z)/1.6,0,1)**.8+.35*np.clip((-.35-z)/1.6,0,1)**3)); d=d+.13*np.exp(-(fold/.13)**2)*ss(-.15,-.5,z)*ss(-2.5,-2.0,z)*ss(2.4,1.2,y)
    if solid: return d
    (Cu,ru),(Cl,rl)=lips(); m=(ax<2.4)&(z<-.9)&(z>-3.9)&(y<2.9)&(y>-1.6)
    Q=P[m]; dq=d[m]; dq=smin(dq,np.minimum(tube(Q,Cu,ru),tube(Q,Cl,rl)),.10); s=np.maximum(Q[...,2]-zu(Q[...,0]),zl(Q[...,0])-Q[...,2])*.8; s=np.maximum(np.maximum(s,(np.abs(Q[...,0])-W_)*.8),Q[...,1]-2.7); dq=smax(dq,-(s+.02),.07); d[m]=dq; return d
def tooth_me(name,mat,sub=5,seed=0,gum=.16):
    """one front tooth, 1 x .55 x 1 big, slightly irregular"""
    r=np.random.default_rng(seed); me=ico(name,mat,sub); V=nrm(np.array([v.co for v in me.vertices])); P=np.sign(V)*np.abs(V)**.58; P=P/np.maximum(1,(np.abs(P)**5).sum(1)**(1/5.))[:,None]; x,y,z=P.T; t=(z+1)/2; w=1-.20*t**1.6-.05*(1-t)**4; x=x*w; y=y*(.62+.38*t)*(1-.0*z)-.10*(1-x*x); z=z-.10*(1-np.abs(x))*0+.05*np.abs(x)**3*(z<0); z=z+(.09*np.sin(x*7+seed)*(np.exp(-((V[:,2]+1)/.25)**2)))*.35; V=np.stack([x*.5,y*.30,z*.5],1); V+=.006*fbm(V*7+seed*3,3)[:,None]*np.array([.5,1,.5]); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update(); return me
# ------------------------------------------------------------------ the giant scream mouth: the jaw drops, everything inside is real
SW,ST_,SB,SJ=1.72,-1.50,-5.35,2.1
def jaw(P):
    """pull the chin down: evaluate the closed face at a squeezed height"""
    Q=P.copy(); z=P[...,2]; h=ss(-1.7,-4.9,z); Q[...,2]=z+SJ*h; Q[...,0]=P[...,0]*(1+.10*h*(1-ss(-6.,-8.,z))); return Q
def _sb(P,solid=False):
    d=_base(jaw(P),.55,0.,0.,0.,solid); X=P.copy(); X[...,0]=np.abs(X[...,0]); fold=np.abs(X[...,0]-(1.25+.80*np.clip((-.35-P[...,2])/3.,0,1)**.8)); return d+.12*np.exp(-(fold/.15)**2)*ss(-.15,-.5,P[...,2])*ss(-4.6,-3.4,P[...,2])*ss(2.4,1.2,P[...,1])
def sfront(x,z):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); Y=np.linspace(-1.6,3.2,220); P=np.stack([np.repeat(x.ravel()[:,None],220,1),np.repeat(Y[None],x.size,0),np.repeat(z.ravel()[:,None],220,1)],-1); d=_sb(P); i=np.argmax(d<0,1); return Y[i].reshape(x.shape)
_sl=None
def slip():
    """closed lip line around the hole"""
    global _sl
    if _sl is None:
        a=np.linspace(0,2*np.pi,121); zc_=(ST_+SB)/2; h=(ST_-SB)/2; x=SW*np.sign(np.cos(a))*np.abs(np.cos(a))**.85*(1-.10*np.sin(a)); z=zc_+h*np.sign(np.sin(a))*np.abs(np.sin(a))**.80; y=sfront(x*1.06,z+.12*np.sin(a)); y=np.convolve(np.r_[y[-8:-1],y,y[1:8]],np.ones(15)/15,'valid'); y=np.r_[y,y[:1]][:121] if len(y)<121 else y[:121]; _sl=(np.stack([x,y+.02,z],1),.20+.06*np.clip(-np.sin(a),0,1))
    return _sl
def hole2(P):
    zc_=(ST_+SB)/2; h=(ST_-SB)/2; v=(P[...,2]-zc_)/h; w=np.abs(P[...,0])/(SW*(1-.10*v)); return ((w**2.35+np.abs(v)**2.5)**(1/2.42)-1)*1.5
def scream(P,flare=0.,open_=0.,puff=0.,pinch=0.,solid=False):
    d=_sb(P,solid)
    if solid: return d
    C,r=slip(); m=(np.abs(P[...,0])<2.5)&(P[...,2]<-.8)&(P[...,2]>-6.2)&(P[...,1]<3.6)&(P[...,1]>-1.8); Q=P[m]; dq=smin(d[m],tube(Q,C,r),.10); s_=np.maximum(hole2(Q),Q[...,1]-3.3); d[m]=smax(dq,-(s_+.02),.07); return d
TW=(.52,.45,.47,.46,.50)      # widths from the middle outwards
class Gran8(Person):
    def __init__(s,res=.07,house=3,q=1.,opened=True):
        super().__init__('gran',res=res,opened=opened,blown=True,q=q); s.grin=[]
        def tag(fn):
            a=set(D.objects); fn(); n=[o for o in D.objects if o not in a]
            for o in n:
                if o.parent is None: o.parent=s.hd
            return n
        def fc():
            k=KIND['gran']; nose.sdf=grin
            try: o=nose.make(tone=k['tone'],res=res,name='fgrin',cache=f'{HERE}/tex/p_grin3_{res}.npz',box=BOX,hairs=False)
            finally: nose.sdf=_base
            me=o.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); C=np.empty(len(V)*4,np.float32); at=me.attributes['Col'].data; at.foreach_get('color',C); C=C.reshape(-1,4)
            m=(np.abs(V[:,0])<2.4)&(V[:,2]<-.9)&(V[:,2]>-3.9)&(V[:,1]<2.9); n=fbm(V*2.2,3); base=np.array(k['tone'])*(1+.10*n[:,None]); old=ss(.30,.0,ell(V,(0,-.2,-2.02),(1.1,.6,.6))); C[:,:3]=C[:,:3]*(1-old[:,None])+base*old[:,None]
            (Cu,ru),(Cl,rl)=lips(); dl=np.full(len(V),9.); dl[m]=np.minimum(tube(V[m],Cu,ru),tube(V[m],Cl,rl)); L=ss(.055,-.01,dl)[:,None]; C[:,:3]=C[:,:3]*(1-L)+np.array([.80,.035,.16])*(1+.18*n[:,None])*L; ins=(np.maximum(V[:,2]-zu(V[:,0]),zl(V[:,0])-V[:,2])<-.02)&(np.abs(V[:,0])<W_)&(V[:,1]>front_y(np.clip(V[:,0],-1.8,1.8),np.full(len(V),-2.2))+.16) if False else (m&(V[:,1]>.55)&(np.abs(V[:,0])<W_-.05)&(np.maximum(V[:,2]-zu(V[:,0]),zl(V[:,0])-V[:,2])<.05)); C[ins,:3]=(.20,.01,.02); at.foreach_set('color',C.ravel())
            fr=ss(3.2,1.4,V[:,1]); x,y,z=V.T; ax=np.abs(x); V[:,1]+=fr*(.050*np.sin(z*9+2.*np.sin(ax*1.3))*np.exp(-((ax-2.6)/1.0)**2-((z+.6)/1.4)**2)+.045*np.sin(z*10)*ss(3.5,4.2,z)*ss(5.6,4.8,z)); V=warp(V,k); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update(); s.redg,s.grng=tone_nodes(me.materials[0])
        s.grin+=tag(fc); (Cu,ru),(Cl,rl)=lips(); yl=lambda x: np.interp(x,_xs,Cu[:,1]); s.tm=mat_tooth(); p=[n for n in s.tm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; s.teeth={}
        Y0=float(yl(0.)); arc=lambda q: (1.70*math.sin(q/1.70),Y0+.36+1.45*(1-math.cos(q/1.70)),q/1.70*.95)
        def tt():
            for sd in (1,-1):
                x=0.
                for i,w in enumerate(TW):
                    c=x+w/2; x+=w*.985
                    for up in (1,0):
                        cx,cy,a=arc(c if up else c*.965); h=(.98,.90,.96,.90,.84)[i] if up else .80; ww=w if up else w*.955; o=link(D.objects.new('gt%d%d%d'%(sd>0,i,up),tooth_me('gtm%d%d%d'%(sd>0,i,up),s.tm,4,i*3+sd+up+5))); bite=.5*(float(zu(0))+float(zl(0)))-.05+.17*(cx/1.7)**2+(.015,.05,-.02,.03,.05)[i]; zz=bite+h/2 if up else bite-h/2+.10; ys=np.linspace(-1,1,5)[:,None]*ww*.5*math.cos(a)+cx; zs=zz+np.linspace(-.5,.5,5)[None]*h; ff=front_y(np.broadcast_to(ys,(5,5)),np.broadcast_to(zs,(5,5))); ins=(np.broadcast_to(np.abs(ys),(5,5))>W_-.12)|(zs>zu(ys)+.02)|(zs<zl(ys)-.02); cy=max(cy+(0 if up else .13),float((ff+.36)[ins].max()) if ins.any() else -9); o.location=(sd*cx,cy,zz); o.scale=(ww*1.05,1.,h); o.rotation_euler=(0,0 if up else math.pi,sd*a); s.teeth[(sd*(i+1),up)]=o
        s.grin+=tag(tt); gm=mat_wet('gumg',bs=9.,bst=.4,sss=.35,vl=.15,spk=((.88,.78,.80),(1,.97,.97)))
        def gums():
            for k_,dz in ((1,.46),(0,-.62)): q=np.linspace(-2.3,2.3,70); A=np.array([arc(v) for v in q]); zb=.5*(float(zu(0))+float(zl(0)))-.05+.17*(A[:,0]/1.7)**2; yy=np.maximum(A[:,1]+.10,front_y(A[:,0],zb+dz*1.42)+(.52 if k_ else .85)); o=strands('gumt%d'%k_,np.stack([A[:,0],yy,zb+dz*1.42+.035*np.cos(q*14)*(1 if k_ else -1)],1)[None],np.full((1,70),.27),gm,nseg=12); colattr(o.data,np.tile([.92,.22,.28],(len(o.data.vertices),1)))
            mo=inst(ico('mcav',princ('mcavm',(.10,.006,.012),.5),4)); mo.location=(0,2.5,-2.35); mo.scale=(1.9,.9,.95); ti=inst(ico('gtong',princ('gtongm',(.86,.16,.20),.3,coat=.9,sss=.3,bump=.5,bscale=16),4)); ti.location=(0,1.35,-2.95); ti.scale=(1.0,.9,.32)
        s.grin+=tag(gums); s.hx=s.teeth[(house,1)]
    def make_scream(s,res=.07):
        """call once after init when the scene needs state='scream'"""
        s.scr=[]
        def tag(fn):
            a=set(D.objects); fn(); n=[o for o in D.objects if o not in a]
            for o in n:
                if o.parent is None: o.parent=s.hd
            s.scr.extend(n)
        k=KIND['gran']; BX=((BOX[0][0],BOX[0][1],BOX[0][2]-1.6),BOX[1])
        def fc():
            nose.sdf=scream
            try: o=nose.make(tone=k['tone'],res=res,name='fscr',cache=f'{HERE}/tex/p_scr1_{res}.npz',box=BX,hairs=False)
            finally: nose.sdf=_base
            me=o.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); C=np.empty(len(V)*4,np.float32); at=me.attributes['Col'].data; at.foreach_get('color',C); C=C.reshape(-1,4); n=fbm(V*2.2,3); base=np.array(k['tone'])*(1+.10*n[:,None]); old=ss(.45,.0,ell(V,(0,-.2,-2.02),(1.1,.6,.6))); C[:,:3]=C[:,:3]*(1-old[:,None])+base*old[:,None]; Cl,rl=slip(); m=(np.abs(V[:,0])<2.6)&(V[:,2]<-.8)&(V[:,2]>-6.3)&(V[:,1]<3.4); dl=np.full(len(V),9.); dl[m]=tube(V[m],Cl,rl); L=ss(.055,-.01,dl)[:,None]; C[:,:3]=C[:,:3]*(1-L)+np.array([.80,.035,.16])*(1+.18*n[:,None])*L; ins=ss(.02,-.10,hole2(V))*ss(.30,.70,V[:,1]-np.interp(V[:,2],np.linspace(SB,ST_,30),sfront(np.zeros(30),np.linspace(SB,ST_,30)))+.0)*m; dp=ss(.6,3.2,V[:,1]); ci=np.array([.80,.07,.10])*(1-dp)[:,None]+np.array([.13,.004,.012])*dp[:,None]; C[:,:3]=C[:,:3]*(1-ins[:,None])+ci*ins[:,None]; at.foreach_set('color',C.ravel()); V=warp(V,k); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update(); s.reds,s.grns=tone_nodes(me.materials[0])
        tag(fc); Y0=float(sfront(0.,ST_+.1)); Y1=float(sfront(0.,SB-.1)); arc=lambda q,W: (W*math.sin(q/W),1.55*(1-math.cos(q/W)),q/W*.95)
        def tt():
            for sd in (1,-1):
                x=0.
                for i,w in enumerate((.54,.47,.49,.48,.50,.52)):
                    c=x+w/2; x+=w*.985
                    for up in (1,0):
                        cx,cy,a=arc(c if up else c*.93,1.52 if up else 1.40); h=(.98,.90,.98,.88,.80,.74)[i] if up else .78-.02*i; rise=(cx/1.5)**2; zz=(ST_+.16-.32*rise-h/2) if up else (SB+.05+.55*rise+h/2); y=(Y0+.42 if up else Y1+.46)+cy; ff=float(sfront(min(cx,1.6),zz)); o=link(D.objects.new('st%d%d%d'%(sd>0,i,up),tooth_me('stm%d%d%d'%(sd>0,i,up),s.tm,4,i*3+sd+up+5))); o.location=(sd*cx,max(y,ff+.40),zz); o.scale=((w if up else w*.94)*1.05,1.15,h); o.rotation_euler=(0,0 if up else math.pi,sd*a); s.teeth[('s',sd*(i+1),up)]=o
        tag(tt); gm=D.materials['gumg']
        def rest():
            for up in (1,0):
                q=np.linspace(-2.6,2.6,70); A=np.array([arc(v,1.52 if up else 1.40) for v in q]); rise=(A[:,0]/1.5)**2; z=(ST_+.22-.32*rise) if up else (SB-.02+.55*rise); y=(Y0+.55 if up else Y1+.60)+A[:,1]; o=strands('gums%d'%up,np.stack([A[:,0],y,z],1)[None],np.full((1,70),.26),gm,nseg=12); colattr(o.data,np.tile([.92,.22,.28],(len(o.data.vertices),1)))
            tm=mat_wet('tongm',bs=16.,bst=.7,sss=.35,vl=.12,spk=((.85,.70,.74),(1,.96,.96))); T=ico('stong',tm,5); V=nrm(np.array([v.co for v in T.vertices])); V[:,2]-=.22*np.exp(-(V[:,0]/.16)**2)*(V[:,2]>0); T.vertices.foreach_set('co',V.astype(np.float32).ravel()); colattr(T,np.tile([.95,.20,.26],(len(V),1))*(1+.15*fbm(V*3,3))[:,None]); ti=inst(T,'stong'); ti.location=(0,Y1+2.0,SB+.75); ti.scale=(1.02,1.65,.52); ti.rotation_euler=(-.30,0,0); s.tong=ti
            u=np.linspace(0,1,14); uv=strands('uvu',np.stack([0*u,0*u+2.75,ST_-.10-.95*u],1)[None],(.20*(1-.55*u)+.16*np.exp(-((u-.88)/.13)**2))[None],gm,nseg=16); colattr(uv.data,np.tile([.95,.16,.22],(len(uv.data.vertices),1))); mo=inst(ico('scav',princ('scavm',(.05,.002,.006),.6),4)); mo.location=(0,4.3,-3.3); mo.scale=(1.9,1.1,2.1)
        tag(rest)
    def put(s,f,*a,state='shut',**k):
        g=state=='grin'; sc=state=='scream'; super().put(f,*a,state='shut' if g or sc else state,**k)
        for o in s.grin: o.hide_render=not g; o.keyframe_insert('hide_render',frame=f)
        for o in getattr(s,'scr',[]): o.hide_render=not sc; o.keyframe_insert('hide_render',frame=f)
        if sc: s.reds.outputs[0].default_value=float(k.get('flush',0)); s.reds.outputs[0].keyframe_insert('default_value',frame=f)
        if g or sc:
            for o in s.shut: o.hide_render=True; o.keyframe_insert('hide_render',frame=f)
        s.redg.outputs[0].default_value=float(k.get('flush',0)); s.redg.outputs[0].keyframe_insert('default_value',frame=f)
if __name__=='__main__':
    def build(s):
        from mosq import env
        env('interior',.8,rot=2.2,sat=1.25); g=Gran8(res=float(os.environ.get('FRES','.07'))); g.make_scream(); SV=os.environ.get('SV');  c=cam(50,2.8); light('AREA',(-12,-20,10),3800,(1,.84,.62),6,look=(0,0,-1)); light('AREA',(16,-12,4),2600,(.50,.70,1),6,look=(0,0,-1)); light('AREA',(8,16,12),3000,(1,.55,.45),5,look=(0,0,0))
        P=[(0,-40,-1),(-3.2,-13,-2.0),(1.2,-7.5,-2.6),(9,-36,2)]
        for f in range(-1,6): g.put(f,state='scream' if SV else 'grin',blown=bool(SV))
        def upd(f):
            for q in range(-1,6): j=min(max(q,0),3); key(c,q,P[j],look=((0,0,-1.),(0,0,-2.1),(.9,0,-2.2),(0,0,-1))[j]); keyv(c.data,'lens',q,(50,50,45,60)[j]); keyv(c.data.dof,'focus_distance',q,float(np.linalg.norm(np.array(P[j])-[0,-.4,-2])))
            s.render.use_motion_blur=False
        return upd
    run('gran8',build)
