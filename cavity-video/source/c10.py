"""Tooth city at night: every tooth is an apartment block with lit windows. Low flight down the main street."""
from c8 import *
N=130
def mat_city(name,seed,hue):
    m=mat_enamel(name); t=NT.__new__(NT); nt=m.node_tree; n=nt.nodes; L=nt.links.new; p=[q for q in n if q.type=='BSDF_PRINCIPLED'][0]
    def M(op,a,b=None):
        q=n.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L(v,q.inputs[i])
        return q.outputs[0]
    tc=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sx.inputs[0]); oi=n.new('ShaderNodeObjectInfo'); x=M('MULTIPLY',M('ADD',sx.outputs[0],10.),1.75); z=M('MULTIPLY',M('ADD',sx.outputs[2],10.05),1.75); fx,fz=M('FRACT',x),M('FRACT',z); inx=M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',fx,.5)),.27),M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',fz,.5)),.30)); mul=M('MULTIPLY',M('GREATER_THAN',M('ABSOLUTE',M('SUBTRACT',fx,.5)),.025),M('GREATER_THAN',M('ABSOLUTE',M('SUBTRACT',fz,.52)),.025)); fr=M('LESS_THAN',sx.outputs[1],-.55); zok=M('MULTIPLY',M('GREATER_THAN',sx.outputs[2],-1.05),M('LESS_THAN',sx.outputs[2],1.45)); xok=M('LESS_THAN',M('ABSOLUTE',sx.outputs[0]),1.55); cb=n.new('ShaderNodeCombineXYZ'); L(M('FLOOR',x),cb.inputs[0]); L(M('FLOOR',z),cb.inputs[1]); L(M('MULTIPLY',oi.outputs['Random'],97.),cb.inputs[2]); wn=n.new('ShaderNodeTexWhiteNoise'); L(cb.outputs[0],wn.inputs['Vector']); on=M('GREATER_THAN',wn.outputs['Value'],.34); mask=M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',inx,mul),M('MULTIPLY',fr,zok)),M('MULTIPLY',xok,on)); cr=n.new('ShaderNodeValToRGB'); e=cr.color_ramp; e.interpolation='CONSTANT'; cols=((1.,.62,.12),(1.,.78,.32),(.10,.80,1.),(1.,.50,.08),(1.,.10,.50),(.45,1.,.10)); e.elements[0].color=(*cols[0],1); e.elements[1].position=.30; e.elements[1].color=(*cols[1],1)
    for q,c in zip((.52,.64,.84,.93),cols[2:]): el=e.elements.new(q); el.color=(*c,1)
    sp=n.new('ShaderNodeSeparateColor'); L(wn.outputs['Color'],sp.inputs[0]); L(sp.outputs[1],cr.inputs[0]); L(cr.outputs[0],p.inputs['Emission Color']); L(M('MULTIPLY',mask,2.0),p.inputs['Emission Strength']); return m
def build(s):
    world((.012,.006,.055),1.); s.view_settings.exposure=.12; s.cycles.max_bounces=4; r=np.random.default_rng(9); V,F=tooth_vf(0.,.045); C=np.clip(tooth_col(V)*np.array([.80,.86,1.]),0,1); m=mat_city('city',1,0); ME=D.meshes.new('ct'); fast_mesh(ME,V,F); ME.materials.append(m); colattr(ME,C); T=[]
    for row in range(13):
        for sx in (-1,1):
            for col in range(1 if row<10 else 4):
                y=2.0+row*5.2; x=sx*(3.35+col*4.6+.35*r.random()); o=link(D.objects.new('ct',ME)); k=r.uniform(.92,1.28)*(1+.18*(col>0)); o.location=(x,y,2.1*k-.65); o.scale=(k*.98,k,k*r.uniform(1.,1.35)); o.rotation_euler=(0,0,sx*-.62+r.uniform(-.1,.1)); T.append(o)
                if col==0:
                    for e_ in range(1,4): o=link(D.objects.new('ct',ME)); k=r.uniform(1.,1.6); o.location=(x+sx*(3.9*e_),y+2.+r.uniform(-1,1),2.1*k-.6); o.scale=(k,k,k*r.uniform(1.1,1.7)); o.rotation_euler=(0,0,sx*-.45)
    X,Y,Fg=grid(200,360,-26,26,-9,80); q=np.stack([X,Y,0*X],-1); g=D.meshes.new('gum'); fast_mesh(g,np.stack([X,Y,-.55+.55*ss(1.2,2.6,np.abs(X))+.20*fbm(q*.6,3)],-1).reshape(-1,3),Fg); g.materials.append(mat_wet('gumm',bs=6.,bst=.5,sss=.2,es=.05,vl=.2,spk=((.88,.78,.80),(1,.97,.97)),rough=.18)); colattr(g,(np.array([.62,.05,.36])*(1+.3*fbm(q*.5,4))[...,None]).reshape(-1,3)); link(D.objects.new('gum',g))
    # sky: stars, a grinning moon
    ns=700; a=r.uniform(-1.1,1.1,ns); e=r.uniform(.0,1.1,ns); points('stars',np.stack([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)],1)*150,np.exp(r.normal(-1.6,.5,ns)).clip(.07,.6),emit('starm',(.85,.9,1.),2.4)); mm=emit('moonm',(1.,.93,.66),1.5); Vm,Fm=polygonize(lambda P: np.maximum(np.maximum(np.linalg.norm(P*np.array([1,1,1]),axis=-1)-1.,.98-np.linalg.norm(P-np.array([0,0,.62]),axis=-1)),np.abs(P[...,1])-.12),(-1.1,-.2,-1.1),(1.1,.2,1.1),.03); me=D.meshes.new('moon'); fast_mesh(me,np.asarray(Vm),Fm); me.materials.append(mm); mo=link(D.objects.new('moon',me)); mo.location=(6.5,120,49); mo.scale=(13,13,13); mo.rotation_euler=(0,.28,0)
    light('AREA',(12,60,40),26000,(.35,.45,1.),18,look=(0,20,0)); light('AREA',(-10,-14,14),1500,(.50,.40,1.),5,look=(0,8,1)); light('AREA',(0,-6,5),240,(1.,.55,.75),2.,look=(0,4,0))
    sign_tex(); wd=princ('wood',(.80,.52,.27),.5)
    for i in range(9): sx=-1 if i%2 else 1; g=link(D.objects.new('sg',None)); b=box('sgp%d'%i,wd,(-.04,-.03,0),(.04,.03,1.9)); b.parent=g; p=plate('sgl%d'%i,'sale8',1.25,.89,parent=g,es=0.); p.location=(0,-.06,1.55); g.location=(sx*(1.55+.15*(i%3)),1.2+i*4.6,-.35); g.rotation_euler=(0,0,sx*-.22)
    lp=emit('lampm',(1.,.80,.45),7.); pm=princ('pole',(.04,.04,.07),.3,metallic=.6)
    for i in range(12): sx=1 if i%2 else -1; y=3.4+i*4.6; strands('pl%d'%i,np.array([[[sx*1.75,y,-.4],[sx*1.75,y,1.5],[sx*1.70,y,2.4],[sx*1.35,y,2.7]]]),np.full((1,4),.05),pm,nseg=8); o=inst(ico('lb',lp,3) if i==0 else D.meshes['lb'],'lb'); o.location=(sx*1.32,y,2.62); o.scale=(.17,)*3; i<6 and glow('POINT',(sx*1.25,y-.1,2.3),46,(1.,.66,.32),.12)
    global G
    G=germs(200); c=cam(24,3.2); c.data.shift_y=-.075; WK=[('pink',-.75,7.0,.55,1.),('blue',.7,10.5,.55,-1.),('orange',-.3,14.5,.55,1.),('violet',.8,19.,.55,-1),('teal',-.8,24.,.55,1.)]
    for f in range(-1,N+2):
        t=f/FPS; y=-6.0+kl(t,(0,0),(.25,2.2),(3.5,14.5),(4.5,18.)); z=kf(t,(0,1.0),(1.6,2.1),(4.,5.2)); cp=np.array([.55*math.sin(t*1.5),y,z]); lk=np.array([.3*math.sin(t*1.5+.8),y+9.,kf(t,(0,3.4),(1.6,3.0),(4.,3.2))]); sh=shk(t,.02,9); key(c,f,cp+sh,lk+sh*.4,roll=.10*math.sin(t*1.5+.5),up=(0,0,1)); keyv(c.data,'lens',f,24); keyv(c.data.dof,'focus_distance',f,10.)
        G['you'].put(f,(.25+.3*math.sin(t*2),y+4.6,-.45+.86*.6+.22*abs(math.sin(t*9))),eul=(-.1,.12*math.sin(t*9),2.7+.5*math.sin(t*1.7)),scale=.60)
        for i,(k,x,yy,sc,dr) in enumerate(WK): G[k].put(f,(x,yy+dr*.8*t,-.45+.86*sc+.15*abs(math.sin(t*7+i))),eul=(0,.12*math.sin(t*7+i),0 if dr<0 else math.pi),scale=sc)
    def upd(f):
        t=f/FPS
        for i,k in enumerate(G): G[k].set(t+i,mo=.4+.3*math.sin(t*10+i),wide=.7,hands=((-1.2,-.3,.7+.3*math.sin(t*8)),(1.2,-.3,.4)) if k=='you' else None)
    return upd
if __name__=='__main__': run('c10',build)
