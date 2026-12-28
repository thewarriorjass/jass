"""The elevator: brushed steel, a warm light panel, a floor display, a warning sign, sliding doors. Suspects stand 2 x 2 and face the doors (camera, -Y)."""
from people import *
from mosq import env
XW,YD,YB,ZF,ZC=18.,-10.,27.,-46.,22.5
def steel(name,c=(.60,.62,.66),rough=.26,vert=True,tint2=None):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); mp=t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(14,14,.12) if vert else (.12,.12,14); n=t.n('ShaderNodeTexNoise',_Scale=3.,_Detail=5.); t.l(tc.outputs['Object'],mp.inputs['Vector']); t.l(mp.outputs[0],n.inputs['Vector']); t.l(t.ramp(n.outputs[0],[(.3,tuple(q*.72 for q in c)),(.7,c)]).outputs[0],I['Base Color']); I['Metallic'].default_value=1.; t.l(t.math('ADD',rough,t.math('MULTIPLY',n.outputs[0],.16)),I['Roughness']); b=t.n('ShaderNodeBump',_Strength=.10,_Distance=.05); t.l(n.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def box(name,mat,lo,hi,bev=0.):
    lo,hi=np.array(lo,float),np.array(hi,float); V=[[(lo,hi)[i>>k&1][k] for k in range(3)] for i in range(8)]; F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]; me=D.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.materials.append(mat); o=link(D.objects.new(name,me))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def picture(name,img,c,w,h,es=0.,rough=.3,flip=False):
    """flat printed plate facing the camera (-Y)"""
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); i=t.n('ShaderNodeTexImage'); i.image=D.images.load(f'{HERE}/tex/{img}.png',check_existing=True); I=p.inputs; I['Roughness'].default_value=rough; I['Coat Weight'].default_value=.6
    if es: I['Base Color'].default_value=(.01,.01,.01,1); t.l(i.outputs[0],I['Emission Color']); I['Emission Strength'].default_value=es
    else: t.l(i.outputs[0],I['Base Color'])
    t.l(p.outputs[0],t.out.inputs[0]); x,y,z=c; me=D.meshes.new(name); me.from_pydata([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[],[(0,1,2,3)]); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); me.materials.append(m); return link(D.objects.new(name,me))
class Lift:
    def __init__(s,doors=True):
        env('interior',.55,rot=2.2,sat=1.3); st=steel('steel'); dk=steel('dark',(.20,.22,.26),.3); te=princ('teal',(.0,.30,.34),.22,coat=1.,bump=.05,bscale=2.); br=princ('brass',(1.,.66,.22),.18,metallic=1.); s.st=st
        for k in range(4): a=-XW+k*XW/2; box('bw%d'%k,te if k%2 else st,(a+.12,YB,ZF),(a+XW/2-.12,YB+1,ZC),.15)
        box('gap',dk,(-XW,YB+.9,ZF),(XW,YB+1.5,ZC))
        for sd in (-1,1):
            for k in range(3): a=YD+1+k*12.; box('sw',(te,st)[k%2],(sd*XW-.5+.5*sd,a+.12,ZF),(sd*XW+.5+.5*sd,a+12.-.12,ZC),.15)
            le=emit('ledm%d'%sd,((1.,.10,.45),(.05,.65,1.))[sd>0],3.2); strands('ledst%d'%sd,np.stack([0*np.linspace(0,1,8)+sd*(XW-.45),0*np.linspace(0,1,8)+YB-.45,np.linspace(ZF,ZC,8)],1)[None],np.full((1,8),.22),le,nseg=10)
        u=np.linspace(0,1,30); strands('rail',np.stack([-XW+1.2+u*(2*XW-2.4),0*u+YB-1.8,0*u-16.],1)[None],np.full((1,30),.42),br,nseg=16); box('floor',princ('fl',(.10,.09,.12),.3,coat=.6),(-XW,YD,ZF-1),(XW,YB,ZF)); cp=box('ceil',dk,(-XW,YD,ZC),(XW,YB,ZC+1)); pl=emit('lamp',(1.,.90,.74),5.5)
        for x in (-7.6,7.6): box('lampp',pl,(x-4.8,3,ZC-.35),(x+4.8,21,ZC-.05),.2)
        s.sign=picture('sign','sign',(-.8,YB-.12,16.0),6.3,6.3*1.28); s.lb=light('AREA',(0,9,ZC-1),4200,(1.,.88,.72),17,look=(0,8,-20)); s.lf=light('AREA',(-16,-40,18),7000,(1.,.86,.72),14,look=(0,4,0)); s.lr=light('AREA',(26,-34,2),3800,(.60,.78,1.),12,look=(0,4,0)); light('AREA',(0,-46,-26),2600,(1.,.92,.84),16,look=(0,0,-12)); s.lm=glow('POINT',(-14,20,4),1500,(1.,.15,.55),2.); s.lc=glow('POINT',(14,20,4),1500,(.1,.6,1.),2.)
        s.dr=[]
        if doors:
            for sd in (-1,1): d=box('door',st,(min(0,sd*17.2),YD-1.4,ZF),(max(0,sd*17.2),YD-.7,ZC+1),.12); e=box('dseam',dk,(sd*.02-.05,YD-1.5,ZF),(sd*.02+.05,YD-.6,ZC+1)); e.parent=d; s.dr.append((sd,d))
            red=princ('wallr',(.80,.05,.035),.5,bump=.12,bscale=1.5); box('wl',red,(-60,YD-4,ZF),(-XW+.6,YD-1.6,60)); box('wr',red,(XW-.6,YD-4,ZF),(60,YD-1.6,60)); box('wt',red,(-XW,YD-4,ZC-1.),(XW,YD-1.6,60)); fr=br
            for sd in (-1,1): box('jamb',fr,(sd*(XW-.6)-.5,YD-4.3,ZF),(sd*(XW-.6)+.5,YD-3.9,ZC-.6),.15)
            box('lint',fr,(-XW+.1,YD-4.3,ZC-1.4),(XW-.1,YD-3.9,ZC-.6),.15); s.led=[picture('led'+n,'led_'+n,(0,YD-4.5,ZC+2.2),11.,3.67,es=2.6) for n in ('3','4')]; box('ledb',dk,(-5.9,YD-4.4,ZC+.1),(5.9,YD-4.1,ZC+4.3),.2)
    def doors(s,f,o):
        """o 0 shut .. 1 open"""
        for sd,d in s.dr: key(d,f,(sd*17.*o,0,0))
SPOT=dict(teen=((-7.7,-1.,-7.5),1.),gran=((7.9,-.5,-10.8),.94),boss=((-8.2,12.,8.8),1.06),curl=((8.1,12.5,7.4),1.))
ORDER=('teen','boss','curl','gran')
def crew(res=.07,**k): return {n:Person(n,res,**k) for n in ORDER}
if __name__=='__main__':
    def build(s):
        L=Lift(); C=crew(res=.085); c=cam(37,None)
        for f in range(-1,6):
            L.doors(f,(0.,.35,1.,1.,1.)[min(max(f,0),4)])
            for n,p in C.items(): l,sc=SPOT[n]; p.put(f,l,scale=sc,head=(0,0,.1*l[0]/8),state='open' if f==3 else 'shut',blown=f==3,puff=1.*(f==4),flush=.8*(f==4),smile=.8*(n=='gran')*(f==2))
        def upd(f):
            for g in range(-1,6): key(c,g,(0,-64,3.),look=(0,0,-.5))
            s.render.use_motion_blur=False
        return upd
    run('lift',build)
