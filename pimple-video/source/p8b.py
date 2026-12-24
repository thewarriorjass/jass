"""Shot 8b: days in one second. The skin swells while the light sweeps over it."""
from w2 import *
N=39; E=N/FPS
def grow(t): return .20+.86*float(ss(0,E*.95,t))+.045*abs(math.sin(t*2*math.pi*1.9))**5
def build(s):
    world((1,1,1),.42,f'{HERE}/tex/garden2.hdr',rot=.35); s.view_settings.exposure=.02; sk=Skin(); sk.fuzz(g=.4); c=cam(22,2.6); H=Head(); W=bpy.context.scene.world.node_tree; mp=[n for n in W.nodes if n.type=='MAPPING'][0]; en=[n for n in W.nodes if n.type=='TEX_ENVIRONMENT'][0]; bn=[n for n in W.nodes if n.type=='BACKGROUND'][0]; mxx=W.nodes.new('ShaderNodeMix'); mxx.data_type='RGBA'; mxx.blend_type='MULTIPLY'; mxx.inputs[0].default_value=1; W.links.new(en.outputs[0],mxx.inputs[6]); W.links.new(mxx.outputs[2],bn.inputs[0]); TI=mxx.inputs[7]; L=[light('AREA',(-6,-3,4),900,(1,.62,.30),1.2,look=(0,0,.4)),light('AREA',(5,3,3),420,(.75,.20,1),2.,look=(0,0,.4)),light('AREA',(4,-6,2),320,(.30,.45,1),2.,look=(0,0,.4))]
    for f in range(-1,N+2):
        t=f/FPS; g=grow(t); u=t/E; a=kf(t,(0,1.05),(E,.10)); D_=kf(t,(0,5.6),(E,3.55)); sh=shk(t,.02+.05*u,12); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,.95),(E,1.55))]); lk=np.array([0,0,.35+.95*g]); key(c,f,cp+sh,lk+sh*.6,roll=kf(t,(0,.16),(E,-.08)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk))-.4); zt=ztop(g); H.put(f,t,zt,max(g,.1),.01*math.sin(t*60)*u,sx=float(ss(.1,.9,g)),sy=float(ss(.1,.9,g)),hs=.27*float(ss(.3,1.,g))); mp.inputs['Rotation'].default_value[2]=.35+1.5*u; bgn=[n for n in W.nodes if n.type=='BACKGROUND'][0].inputs[1]; bgn.default_value=.42+.34*math.sin(u*9.4+.4); bgn.keyframe_insert('default_value',frame=f); TI.default_value=(1.+.45*math.sin(u*9.4-1.),.75+.25*math.sin(u*9.4),1.+.35*math.cos(u*9.4),1); TI.keyframe_insert('default_value',frame=f); mp.inputs['Rotation'].keyframe_insert('default_value',frame=f)
        th=-1.1+3.3*u*2%6.28; th=-1.2+2.4*((u*1.5)%1.); key(L[0],f,np.array([6*math.sin(th),-4.2,1.2+4.8*math.cos(th)]),look=(0,0,.4)); keyv(L[0].data,'energy',f,950*max(0,math.cos(th))**.7+40)
    def upd(f):
        t=f/FPS; g=grow(t); sk.set(g=g,head=.25,hr=.72); sk.colour(red=.25+.8*float(ss(0,E*.8,t)),head=.9*float(ss(.45,.9,g)),hr=.66); H.he.shape(t,.12,axis=(math.sin(t*4),0,1))
    return upd
if __name__=='__main__': run('p8b',build)
