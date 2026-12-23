import sys; sys.path.insert(0,'.')
from blib import *
A,B=int(sys.argv[1]),int(sys.argv[2]); N=48; P=6.0
reset(); s=setup_render(1080,264,28,threads=2); world((.10,.02,.015),1)
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
cd=D.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=9; cd.sensor_fit='HORIZONTAL'; cam=D.objects.new('c',cd); bpy.context.collection.objects.link(cam); s.camera=cam
aim(cam,(0,-20,0),(0,0,0)); cd.dof.use_dof=False
area((5,-7,5),(0,0,0),3,900,(1,.80,.62)); area((-4,-5,-6),(0,0,0),4,260,(1,.25,.15))
s.cycles.max_bounces=3
m=mat_principled('rbc',(.50,.016,.014),rough=.30,sss=0,spec=.6,noise_scale=2.,col2=(.30,.004,.006),bump=.12,bump_scale=6)
me=rbc_mesh(m); rng=np.random.default_rng(5); obs=[]; pts=[]
tries=0
while len(pts)<105 and tries<20000:
    tries+=1
    r=.86*math.sqrt(rng.random()); a=rng.uniform(0,6.283); x=rng.uniform(0,P); y,z=r*math.cos(a),r*math.sin(a)
    if all((min(abs(x-q[0]),P-abs(x-q[0]))**2+(y-q[1])**2+(z-q[2])**2)>.30**2 for q in pts): pts.append((x,y,z))
for (x,y,z) in pts:
    ax=Vector(rng.normal(size=3)).normalized(); q0=Quaternion(Vector(rng.normal(size=3)).normalized(),rng.uniform(0,6.28)); k=int(rng.integers(-1,2)); sc=rng.uniform(.25,.30); ph=rng.uniform(0,6.28)
    for c in (-1,0,1):
        o=inst(me); o.scale=(sc,)*3; o.rotation_mode='QUATERNION'; obs.append((o,x+c*P-P/2,y,z,ax,q0,k,ph))
# back wall of the opened vessel
V=[];F=[];na=40
for i in range(121):
    for j in range(na+1):
        a=math.pi*j/na; V.append((-6+i*.1,1.02*math.sin(a),1.02*math.cos(a)))
for i in range(120):
    for j in range(na): a=i*(na+1)+j; F.append((a,a+1,a+na+2,a+na+1))
mesh_obj('wall',V,F,mat_principled('wall',(.22,.012,.014),rough=.35,noise_scale=1.5,col2=(.10,.004,.006),bump=.4,bump_scale=4))
def pose(t):
    for o,x,y,z,ax,q0,k,ph in obs:
        u=t/N; w=2*math.pi*u
        o.location=(x+P*u, y+.04*math.sin(w+ph), z+.05*math.cos(w+ph)); o.rotation_quaternion=Quaternion(ax,w*k+.35*math.sin(w+ph))@q0
import os
for f in range(A,B):
    if os.path.exists(f'rbc/{f:03d}.png') and os.path.getsize(f'rbc/{f:03d}.png')>50000: continue
    for t in (f-1,f,f+1):
        pose(t)
        for o,*_ in obs: o.keyframe_insert('location',frame=t+10); o.keyframe_insert('rotation_quaternion',frame=t+10)
    s.frame_set(f+10); s.render.filepath=f'rbc/{f:03d}.png'; bpy.ops.render.render(write_still=True)
    for o,*_ in obs: o.animation_data_clear()
