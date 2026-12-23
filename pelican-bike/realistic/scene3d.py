"""Realistic 3D version of Snack Run, built and rendered entirely in Blender (bpy).

    python scene3d.py --out frames                  # all 120 frames (resumable)
    python scene3d.py --out test --frames 0,60 --scale 50 --samples 16
"""
import argparse, math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix

ap = argparse.ArgumentParser()
ap.add_argument('--out', default='frames')
ap.add_argument('--frames', default='')
ap.add_argument('--scale', type=int, default=100)
ap.add_argument('--samples', type=int, default=24)
ap.add_argument('--device', choices=['cpu', 'optix'], default='cpu', help='optix = NVIDIA RTX GPU')
args = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])

FPS, DUR = 30, 4.0
TAU = math.tau
WR = .34                                   # wheel radius (m)
WHEEL_HZ, CRANK_HZ, BOB_HZ = 2, 1.25, 2.5  # whole cycles per loop
SPEED = TAU * WR * WHEEL_HZ
P = SPEED * DUR / 2                        # ground repeats twice per loop
T_LAUNCH, T_CATCH = 1.05, 2.12
rng = np.random.default_rng(3)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection

# ------------------------------------------------------------------ helpers
def V(*a): return np.array(a, float)
def clamp(x): return min(1.0, max(0.0, x))
def seg(t, a, b):
    u = clamp((t - a) / (b - a)); return u * u * (3 - 2 * u)
def pulse(t, a, b, c, d): return seg(t, a, b) * (1 - seg(t, c, d))
def lerp(a, b, u): return a + (b - a) * u
def norm(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)

def mat(name, color, rough=.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in kw.items():
        b.inputs[k.replace('_', ' ')].default_value = v
    return m

def noisy(m, c1, c2, scale, bump=0.0, period=None, stretch=(1, 1, 1), detail=6):
    """Two-tone noise colour (and bump). With `period`, the pattern tiles along object X."""
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new
    b = nt.nodes['Principled BSDF']
    tc = N('ShaderNodeTexCoord')
    vec = tc.outputs['Object']
    def math_(op, a, c=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    if period:
        sep = N('ShaderNodeSeparateXYZ'); L(vec, sep.inputs[0])
        ang = math_('MULTIPLY', sep.outputs['X'], TAU / period)
        r = period / TAU
        com = N('ShaderNodeCombineXYZ')
        L(math_('MULTIPLY', math_('COSINE', ang), r), com.inputs['X'])
        L(sep.outputs['Y'], com.inputs['Y'])
        L(math_('MULTIPLY', math_('SINE', ang), r), com.inputs['Z'])
        vec = com.outputs[0]
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L(vec, mp.inputs['Vector'])
    nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    L(mp.outputs[0], nz.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .38, .64
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*c1, 1), (*c2, 1)
    L(nz.outputs['Fac'], ramp.inputs['Fac']); L(ramp.outputs['Color'], b.inputs['Base Color'])
    if bump:
        bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = bump; bp.inputs['Strength'].default_value = 1
        L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def mesh_obj(name, verts, faces, material, smooth=True, parent=None, face_mats=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(verts).tolist(), [], faces)
    mats = material if isinstance(material, list) else [material]
    for m in mats: me.materials.append(m)
    if face_mats is not None: me.polygons.foreach_set('material_index', np.asarray(face_mats, np.int32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.update()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.parent = parent
    return o

def set_verts(o, verts):
    assert np.size(verts) == len(o.data.vertices) * 3, (o.name, np.size(verts) // 3, len(o.data.vertices))
    o.data.vertices.foreach_set('co', np.asarray(verts, np.float32).ravel())
    o.data.update()

def spline(ctrl, n):
    """Catmull-Rom through rows of ctrl; returns n samples."""
    c = np.asarray(ctrl, float)
    c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]])
    k = len(c) - 3
    u = np.linspace(0, k, n); i = np.minimum(u.astype(int), k - 1); f = (u - i)[:, None]
    p0, p1, p2, p3 = c[i], c[i + 1], c[i + 2], c[i + 3]
    return .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)

def frames_along(path, side_hint=(0, 1, 0)):
    t = norm(np.gradient(path, axis=0))
    h = np.asarray(side_hint, float)
    side = h - t * (t @ h)[:, None]
    bad = np.linalg.norm(side, axis=1) < .2
    if bad.any(): side[bad] = V(1, 0, 0) - t[bad] * t[bad][:, :1]
    side = norm(side)
    return t, side, np.cross(t, side)

def loft_verts(path, ry, rz, m, side_hint=(0, 1, 0)):
    _, side, up = frames_along(path, side_hint)
    a = np.linspace(0, TAU, m, endpoint=False)
    ry = np.broadcast_to(ry, len(path)); rz = np.broadcast_to(rz, len(path))
    return (path[:, None, :] + side[:, None, :] * (ry[:, None] * np.cos(a))[..., None]
            + up[:, None, :] * (rz[:, None] * np.sin(a))[..., None]).reshape(-1, 3)

def loft_faces(n, m, caps=True):
    f = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)]
    if caps: f += [[j for j in range(m)][::-1], [(n - 1) * m + j for j in range(m)]]
    return f

def tube(name, pts, r, material, m=12, n=None, parent=None, curved=False):
    pts = np.asarray(pts, float)
    if curved: path = spline(pts, n or len(pts) * 8)
    else:
        path = np.vstack([lerp(a, b, np.linspace(0, 1, n or 3)[:, None]) for a, b in zip(pts[:-1], pts[1:])])
        path = path[np.r_[True, np.linalg.norm(np.diff(path, axis=0), axis=1) > 1e-6]]
    radius = spline(np.atleast_1d(r)[:, None], len(path))[:, 0] if np.ndim(r) else r
    return mesh_obj(name, loft_verts(path, radius, radius, m), loft_faces(len(path), m), material, parent=parent)

def sphere(name, c, r, material, parent=None, scale=(1, 1, 1), seg_=24):
    th = np.linspace(.001, math.pi - .001, seg_ // 2 + 1)
    path = np.stack([np.zeros_like(th), np.zeros_like(th), -np.cos(th) * r], 1)
    rr = np.sin(th) * r
    o = mesh_obj(name, loft_verts(path, rr, rr, seg_) * V(*scale), loft_faces(len(th), seg_), material, parent=parent)
    o.location = c
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); col.objects.link(o); o.location = loc; o.parent = parent
    return o

def instance(src, loc, rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    o = bpy.data.objects.new(src.name + 'i', src.data); col.objects.link(o)
    o.location, o.rotation_euler, o.scale, o.parent = loc, rot, scale, parent
    return o

# ------------------------------------------------------------------ materials
white = mat('down', (.80, .77, .72), .65, Sheen_Weight=.3)
feathers = [mat(f'feather{i}', c, .55, Sheen_Weight=.25) for i, c in enumerate([(.86, .83, .78), (.78, .76, .73), (.90, .85, .74)])]
black = [mat('flight', (.012, .011, .013), .42), mat('flight2', (.03, .026, .028), .5)]
bill = noisy(mat('bill', (.8, .35, .03), .38), (.72, .24, .015), (.86, .45, .045), 14, .0015, stretch=(1, 3, 3))
pouch = noisy(mat('pouch', (.85, .36, .05), .46, Subsurface_Weight=.5, Subsurface_Scale=.02), (.70, .22, .03), (.88, .42, .07), 9, .004, stretch=(1, 2.5, 2.5))
nail = mat('nail', (.35, .07, .015), .3)
mouth_m = mat('mouth', (.45, .09, .09), .4)
skin = noisy(mat('leg', (.85, .28, .02), .5, Subsurface_Weight=.2, Subsurface_Scale=.01), (.65, .17, .01), (.90, .34, .03), 60, .004)
face = noisy(mat('facepatch', (.85, .5, .08), .5), (.80, .40, .05), (.90, .58, .12), 40, .002)
eye_white = mat('iris', (.55, .28, .03), .08)
eye_black = mat('pupil', (.003, .003, .003), .03)
paint = mat('paint', (.004, .19, .17), .25, .55, Coat_Weight=1.0, Coat_Roughness=.05)
chrome = mat('chrome', (.72, .73, .76), .16, 1.0)
steel = mat('steel', (.22, .22, .24), .4, 1.0)
rubber = noisy(mat('rubber', (.012, .012, .012), .75), (.008, .008, .008), (.018, .017, .016), 220, .001)
wall = mat('sidewall', (.62, .43, .22), .7)
leather = noisy(mat('leather', (.16, .06, .025), .45), (.10, .035, .015), (.22, .09, .035), 45, .002)
brass = mat('brass', (.85, .55, .16), .2, 1.0)
wicker = noisy(mat('wicker', (.35, .18, .06), .6), (.22, .10, .03), (.46, .27, .10), 50, .002)
red = noisy(mat('scarf', (.42, .012, .012), .85, Sheen_Weight=.5), (.34, .008, .01), (.48, .02, .016), 130, .0015)
glass = mat('lamp', (1, .92, .7), .05, 0, Emission_Color=(1, .8, .45, 1), Emission_Strength=1.5)
amber = mat('reflector', (.9, .35, .01), .15, .3)
scales = noisy(mat('fishside', (.55, .60, .62), .22, .85), (.42, .48, .52), (.75, .76, .74), 90, .002)
fishback = noisy(mat('fishback', (.05, .11, .12), .3, .6), (.02, .06, .07), (.10, .17, .16), 60, .001)
fin = mat('fin', (.10, .12, .11), .35, .5, Alpha=.8)

# ------------------------------------------------------------------ bicycle
REAR, FRONT, BB = V(-.56, 0, WR), V(.56, 0, WR), V(-.10, 0, .29)
SEAT, HT, HB = V(-.24, 0, .80), V(.35, 0, .82), V(.39, 0, .66)
GRIP, BELL = V(.33, .235, 1.02), V(.385, -.14, 1.065)
BASKET = V(.68, 0, .80)

def torus(name, R, r, material, parent, m=10, n=96):
    a = np.linspace(0, TAU, n, endpoint=False)
    path = np.stack([np.cos(a) * R, np.zeros(n), np.sin(a) * R], 1)
    t = np.stack([-np.sin(a), np.zeros(n), np.cos(a)], 1); side = np.tile(V(0, 1, 0), (n, 1)); up = np.cross(t, side)
    b = np.linspace(0, TAU, m, endpoint=False)
    v = (path[:, None] + r * (side[:, None] * np.cos(b)[None, :, None] + up[:, None] * np.sin(b)[None, :, None])).reshape(-1, 3)
    f = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]
    return mesh_obj(name, v, f, material, parent=parent)

def make_wheel(c):
    e = empty('wheel', c)
    torus('tyre', WR - .022, .023, rubber, e, 14)
    for s in (-1, 1): torus('sidewall', WR - .04, .006, wall, e).location = (0, s * .016, 0)
    torus('rim', WR - .05, .013, chrome, e)
    for i in range(32):
        a = i / 32 * TAU; s = 1 if i % 2 else -1
        tube('spoke', [(math.cos(a + .5 * s) * .022, s * .032, math.sin(a + .5 * s) * .022),
                       (math.cos(a) * (WR - .056), 0, math.sin(a) * (WR - .056))], .0013, chrome, 5, parent=e)
    tube('hub', [(0, -.055, 0), (0, .055, 0)], .022, chrome, parent=e)
    r = sphere('reflector', (WR - .11, 0, 0), .022, amber, e, (1.4, .5, .6))
    return e

wheels = [make_wheel(REAR), make_wheel(FRONT)]

def ft(a, b, r=.016, y=0): tube('frame', [a + V(0, y, 0), b + V(0, y, 0)], r, paint)
for y in (-.05, .05):
    tube('stay', [REAR + V(0, y, 0), BB + V(0, y * .5, 0)], .010, paint)
    tube('stay', [REAR + V(0, y, 0), SEAT + V(0, y * .3, -.02)], .009, paint)
    tube('fork', [HB + V(0, y * .5, 0), V(.47, y, .52), FRONT + V(0, y, 0)], .012, paint, curved=True)
ft(BB, SEAT, .018); ft(SEAT + V(.01, 0, -.04), HT, .016); ft(BB, HB, .021); ft(HB - V(.008, 0, .04), HT + V(.006, 0, .03), .025)
tube('seatpost', [SEAT, V(-.255, 0, .875)], .012, chrome)
tube('saddle', [(-.38, 0, .885), (-.30, 0, .897), (-.20, 0, .895), (-.08, 0, .888)], [.055, .05, .022, .012], leather, 16, curved=True)
tube('stem', [HT, (.335, 0, .93), (.37, 0, .99)], .012, chrome)
for s in (-1, 1):
    tube('bar', [(.37, 0, .99), (.43, s * .10, 1.02), (.40, s * .19, 1.035), GRIP * V(1, s, 1)], .011, chrome, curved=True)
    tube('grip', [GRIP * V(1, s, 1) + V(.03, -s * .02, 0), GRIP * V(1, s, 1) + V(-.05, s * .012, -.006)], .017, leather)

def fender(c, a0, a1):
    a = np.linspace(a0, a1, 48); R = WR + .022
    path = np.stack([c[0] + np.cos(a) * R, np.zeros_like(a), c[2] + np.sin(a) * R], 1)
    mesh_obj('fender', loft_verts(path, .038, .007, 16), loft_faces(48, 16), paint)
fender(REAR, .30, 3.05); fender(FRONT, .55, 2.55)

# basket: woven stakes and rings
def basket_ring(z, hx, hy, r):
    a = np.linspace(0, TAU, 73)
    wob = 1 + .018 * np.sin(a * 24 + z * 260)
    pts = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5 * hx * wob,
                    np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .5 * hy * wob, np.full_like(a, z)], 1) + BASKET
    tube('weave', pts, r, wicker, 6, n=2)
for i, z in enumerate(np.linspace(-.085, .075, 13)):
    k = i / 12; basket_ring(z, .095 + .025 * k, .12 + .03 * k, .0065)
basket_ring(.09, .125, .156, .013)
for a in np.linspace(0, TAU, 36, endpoint=False):
    d = V(np.sign(math.cos(a)) * abs(math.cos(a)) ** .5, np.sign(math.sin(a)) * abs(math.sin(a)) ** .5, 0)
    tube('stake', [BASKET + d * V(.095, .12, 0) + V(0, 0, -.09), BASKET + d * V(.12, .15, 0) + V(0, 0, .085)], .0045, wicker, 6)
mesh_obj('basketfloor', [BASKET + V(x, y, -.085) for x, y in [(-.09, -.115), (.09, -.115), (.09, .115), (-.09, .115)]], [[0, 1, 2, 3]], wicker)
tube('rack', [BASKET + V(0, 0, -.095), (.45, 0, .74)], .008, chrome)
tube('rack', [BASKET + V(0, 0, -.095), FRONT + V(0, .06, 0)], .006, chrome)
tube('lampbody', [(.50, 0, .655), (.555, 0, .655)], [.02, .036], chrome, 20, n=6)
sphere('lens', (.556, 0, .655), .032, glass, scale=(.35, 1, 1))
# bell
tube('bellpost', [BELL * V(1, 1, 0) + V(0, 0, 1.025), BELL], .006, chrome)
bell_o = sphere('bell', BELL, .034, brass, scale=(1, 1, .7))

# drivetrain
ring_e, cog_e = empty('chainring', BB), empty('cog', REAR)
def sprocket(e, R, teeth, y):
    torus('ring', R, .006, steel, e).location = (0, y, 0)
    for i in range(teeth):
        a = i / teeth * TAU
        tube('tooth', [(math.cos(a) * R, y, math.sin(a) * R), (math.cos(a) * (R + .012), y, math.sin(a) * (R + .012))], .0038, steel, 6, parent=e)
sprocket(ring_e, .095, 44, -.052); sprocket(cog_e, .042, 18, -.052)
for i in range(5):
    a = i / 5 * TAU
    tube('spider', [(0, -.052, 0), (math.cos(a) * .093, -.052, math.sin(a) * .093)], .008, chrome, parent=ring_e)

def chain_path():
    r1, r2 = .097, .044
    pts = [BB + V(math.cos(a) * r1, 0, math.sin(a) * r1) for a in np.linspace(math.pi / 2, -math.pi / 2, 30)]
    pts += [REAR + V(math.cos(a) * r2, 0, math.sin(a) * r2) for a in np.linspace(-math.pi / 2, -math.pi * 1.5, 16)]
    pts.append(pts[0]); pts = np.array(pts) + V(0, -.052, 0)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return pts, d
CP, CD = chain_path()
link = tube('link', [(-.006, 0, 0), (.006, 0, 0)], .0062, steel, 8)
NL = int(CD[-1] / .0165)
links = [link] + [instance(link, (0, 0, 0)) for _ in range(NL - 1)]

cranks, pedals = [], []
for s in (-1, 1):
    cranks.append(tube('crank', [(0, s * .075, 0), (.17, s * .085, 0)], .012, chrome, parent=empty('cr', BB)))
    p = empty('pedal')
    mesh = [V(x, y, z) for z in (-.012, .012) for x, y in [(-.05, -.045), (.05, -.045), (.05, .045), (-.05, .045)]]
    o = mesh_obj('pedalblock', mesh, [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], steel, False, p)
    mo = o.modifiers.new('bevel', 'BEVEL'); mo.width = .006; mo.segments = 2
    pedals.append(p)

# ------------------------------------------------------------------ pelican
def pose(t):
    bob = math.sin(TAU * BOB_HZ * t) * .012 * (1 - pulse(t, 1.9, 2.1, 2.3, 2.6))
    look = pulse(t, 1.12, 1.42, 2.3, 2.62)
    gulp = pulse(t, 2.3, 2.55, 2.72, 3.0)
    squash = pulse(t, 2.1, 2.16, 2.18, 2.34)
    nod = pulse(t, 3.02, 3.12, 3.48, 3.72)
    head = V(.235 + look * .01 - gulp * .055 + nod * .02,
             -nod * .02, 1.60 + bob * 1.3 + look * .035 + gulp * .06 - squash * .045 - nod * .01)
    pitch = -.20 + math.sin(TAU * BOB_HZ * t - .9) * .025 + look * .50 + gulp * .55 - nod * .03 - pulse(t, 1.05, 1.2, 1.35, 1.5) * .2
    yaw = -.10 - nod * .45
    opening = pulse(t, 1.55, 1.95, T_CATCH + .02, T_CATCH + .11)
    return dict(bob=bob, head=head, pitch=pitch, yaw=yaw, open=opening, look=look, gulp=gulp)

def head_matrix(p):
    return (Matrix.Translation(Vector(p['head'])) @ Matrix.Rotation(p['yaw'], 4, 'Z')
            @ Matrix.Rotation(-p['pitch'], 4, 'Y'))

def apply(M, pts):
    m = np.array(M); return np.asarray(pts) @ m[:3, :3].T + m[:3, 3]

# One continuous skin from tail to forehead.  columns: x, y, z, half-width, half-height
NS, MS = 120, 40
def skin_path(t):
    p = pose(t); b = p['bob']; H = p['head']
    hm = head_matrix(p)
    back = apply(hm, [[-.055, 0, -.01]])[0]
    mid = apply(hm, [[.005, 0, .004]])[0]
    fore = apply(hm, [[.058, 0, .006]])[0]
    body = [[-.60, 0, 1.135 + b, .012, .008], [-.50, 0, 1.11 + b, .075, .045], [-.38, 0, 1.085 + b, .145, .115],
            [-.22, 0, 1.075 + b, .185, .170], [-.06, 0, 1.11 + b, .170, .168], [.055, 0, 1.19 + b, .112, .125]]
    n1 = [.085 - p['gulp'] * .03, 0, 1.30 + b, .064, .066]
    n2 = [back[0] - .10 + p['look'] * .02, back[1], back[2] - .165, .047, .049]
    n3 = [back[0] - .055, back[1], back[2] - .058, .048, .050]
    ctrl = np.array(body + [n1, n2, n3, [*back, .058, .062], [*mid, .068, .070], [*fore, .046, .047]])
    s = spline(ctrl, NS)
    path, ry, rz = s[:, :3], np.maximum(s[:, 3], .004), np.maximum(s[:, 4], .004)
    u = np.linspace(0, 1, NS)
    amp = pulse(t, 2.5, 2.6, 2.95, 3.08)
    at = lerp(.80, .42, clamp((t - 2.52) / .52))
    bulge = amp * .04 * np.exp(-(((u - at) / .045) ** 2))
    return path, ry + bulge, rz + bulge

skin_o = mesh_obj('skin', loft_verts(*skin_path(0), MS), loft_faces(NS, MS), white)

class Plumage:
    """Feathers pinned to (ring, angle) coordinates of a lofted surface, so they ride its deformation."""
    COLS = np.array([0, .45, 1.0])
    def __init__(self, name, n, s_range, length, width, mats, lift=.16, th=None, seed=0, avoid_face=False):
        g = np.random.default_rng(seed)
        self.s = g.uniform(*s_range, n)
        self.th = g.uniform(0, TAU, n) if th is None else g.uniform(*th, n)
        if avoid_face:
            keep = ~((self.s > .945) & (np.abs(np.cos(self.th)) > .45)); self.s, self.th = self.s[keep], self.th[keep]
        n = len(self.s); self.n = n
        self.len = length(self.s) * g.uniform(.75, 1.25, n)
        self.wid = width(self.s) * g.uniform(.8, 1.2, n)
        self.lift = lift * g.uniform(.5, 1.5, n)
        self.roll = g.uniform(-.18, .18, n)
        faces = []
        for k in range(n):
            o = k * 9
            faces += [[o + r * 3 + c, o + r * 3 + c + 1, o + (r + 1) * 3 + c + 1, o + (r + 1) * 3 + c] for r in range(2) for c in range(2)]
        self.o = mesh_obj(name, np.zeros((n * 9, 3)), faces, mats, face_mats=np.repeat(g.integers(0, len(mats), n), 4))

    def update(self, path, ry, rz, side_hint=(0, 1, 0)):
        tan, side, up = frames_along(path, side_hint)
        N = len(path)
        x = self.s * (N - 1); i = np.minimum(x.astype(int), N - 2); f = (x - i)[:, None]
        L = lambda a: a[i] * (1 - f) + a[i + 1] * f
        c, tn, sd, u = L(path), norm(L(tan)), norm(L(side)), norm(L(up))
        a, b = L(ry[:, None]), L(rz[:, None])
        cs, sn = np.cos(self.th)[:, None], np.sin(self.th)[:, None]
        root = c + sd * a * cs + u * b * sn
        nr = norm(sd * cs / a + u * sn / b)
        back = norm(-tn - nr * np.sum(-tn * nr, 1, keepdims=True))
        across = np.cross(nr, back)
        back = norm(back + across * self.roll[:, None])
        out = np.empty((self.n, 9, 3))
        for r, (along, w, h) in enumerate([(0, .55, .02), (.55, 1.0, .6), (1.0, .42, 1.0)]):
            ctr = root + back * (self.len * along)[:, None] + nr * (self.len * self.lift * h + .0015)[:, None]
            # wrap long feathers around the curvature so they do not stick out
            ctr -= nr * ((self.len * along) ** 2 * .5 / np.maximum(b[:, 0] * 2.6, .08))[:, None]
            for k, e in enumerate((-1, 0, 1)):
                out[:, r * 3 + k] = ctr + across * (self.wid * w * e * .5)[:, None] - nr * (abs(e) * self.wid * .14)[:, None]
        set_verts(self.o, out)

def by_s(*pairs):
    s, v = zip(*pairs); return lambda x: np.interp(x, s, v)

body_plumes = [
    Plumage('breast', 3400, (.04, .50), by_s((0, .07), (.2, .085), (.5, .045)), by_s((0, .022), (.3, .028), (.5, .017)), feathers, .17, seed=1),
    Plumage('neck', 3000, (.45, .86), by_s((.45, .038), (.86, .022)), by_s((.45, .012), (.86, .008)), feathers, .12, seed=2),
    Plumage('headf', 1300, (.85, .995), by_s((.85, .022), (1, .012)), by_s((.85, .008), (1, .005)), feathers, .10, seed=3, avoid_face=True),
    Plumage('crest', 90, (.90, .955), by_s((.9, .085), (1, .075)), by_s((.9, .007), (1, .006)), [feathers[2]], .35, th=(.9, 2.25), seed=4),
]

# wings reaching to the grips
def wing_path(t, s):
    p = pose(t); b = p['bob']
    tap = max(pulse(t, 3.0, 3.09, 3.11, 3.2), pulse(t, 3.26, 3.35, 3.37, 3.48)) if s < 0 else 0
    hand = V(.315, s * .232, 1.052 + tap * .085)
    if tap: hand = lerp(hand, BELL + V(-.045, 0, .012), pulse(t, 2.95, 3.05, 3.45, 3.55)) + V(0, 0, tap * .06)
    ctrl = [[.02, s * .09, 1.235 + b, .05, .07], [-.11, s * .195, 1.175 + b, .044, .095], [-.14, s * .245, 1.04 + b, .034, .070],
            [.07, s * .265, 1.035 + b * .6, .026, .045], [*(hand + V(-.07, s * .014, .004)), .020, .030], [*hand, .014, .018]]
    sm = spline(np.array(ctrl), 40)
    return sm[:, :3], np.maximum(sm[:, 3], .004), np.maximum(sm[:, 4], .004)

class Quills:
    """Long flight feathers hung from points along a wing."""
    def __init__(self, n, u0, u1, lengths, width, dirs, material, s):
        self.u = np.linspace(u0, u1, n); self.len = np.linspace(*lengths, n); self.w = width; self.s = s
        self.d0, self.d1 = np.array(dirs[0], float), np.array(dirs[1], float)
        faces = [[k * 14 + 2 * i, k * 14 + 2 * i + 1, k * 14 + 2 * i + 3, k * 14 + 2 * i + 2] for k in range(n) for i in range(6)]
        self.o = mesh_obj('quills', np.zeros((n * 14, 3)), faces, material)
    def update(self, path, t):
        n = len(self.u); x = self.u * (len(path) - 1); i = np.minimum(x.astype(int), len(path) - 2); f = (x - i)[:, None]
        root = path[i] * (1 - f) + path[i + 1] * f
        d = norm(lerp(self.d0, self.d1, np.linspace(0, 1, n)[:, None]) * V(1, self.s, 1))
        side = norm(np.cross(d, V(0, self.s, 0)))
        out = np.empty((n, 14, 3))
        for r, (a, w) in enumerate(zip(np.linspace(0, 1, 7), [.5, .85, 1, 1, .95, .78, .34])):
            flut = np.sin(TAU * (t * 5) - np.arange(n) * .9) * .010 * a * a
            c = root + d * (self.len * a)[:, None] + np.stack([0 * flut, self.s * (.02 + .004 * np.arange(n) / n + 0 * flut), flut], 1)
            out[:, 2 * r] = c + side * (self.w * w * .5); out[:, 2 * r + 1] = c - side * (self.w * w * .5)
        set_verts(self.o, out)

wings = []
for s in (-1, 1):
    o = mesh_obj('wing', loft_verts(*wing_path(0, s), 20), loft_faces(40, 20), white)
    pl = Plumage('wingcov', 900, (.02, .93), by_s((0, .08), (.5, .07), (1, .03)), by_s((0, .026), (1, .011)), feathers, .06, seed=10 + s)
    q = [Quills(11, .18, .66, (.26, .20), .042, [(-.92, .05, -.30), (-.75, .08, -.62)], black, s),
         Quills(8, .10, .55, (.18, .14), .044, [(-.93, .10, -.22), (-.80, .12, -.52)], feathers[:2], s),
         Quills(6, .72, .97, (.15, .075), .022, [(-.85, .05, -.50), (.15, -.10, -.99)], black, s)]
    q[1].o.location = (0, s * .016, 0)
    wings.append((s, o, pl, q))

# tail fan
for i in range(9):
    a = (i - 4) / 4
    tube('tailf', [(-.44, a * .06, 1.10), (-.60, a * .12, 1.10 - abs(a) * .01), (-.70, a * .16, 1.115 - abs(a) * .03)],
         [.012, .02, .003], feathers[i % 2], 8, curved=True)
tail_objs = [o for o in col.objects if o.name.startswith('tailf')]

# head: eyes, bare skin, bill, pouch
head_e = empty('head')
lids = []
for s in (-1, 1):
    sphere('patch', (.030, s * .051, .014), .027, face, head_e, (1.3, .34, .85))
    sphere('iris', (.028, s * .0575, .022), .0135, eye_white, head_e)
    sphere('pupil', (.030, s * .0685, .022), .0062, eye_black, head_e, (1, .65, 1))
    lids.append(sphere('lid', (.028, s * .060, .022), .0150, face, head_e))
    arc = [(x, s * math.sqrt(max(0, .0156 ** 2 - x * x - z * z)), z) for x, z in ((x, .006 - 30 * x * x) for x in np.linspace(-.014, .014, 9))]
    tube('lash', arc, .0018, eye_black, 6, parent=lids[-1], curved=True)

def bill_shape(path_ctrl, m=20, n=40):
    s = spline(np.array(path_ctrl), n)
    return mesh_obj('bill', loft_verts(s[:, :3], np.maximum(s[:, 3], .002), np.maximum(s[:, 4], .002), m), loft_faces(n, m), bill)

upper_e, lower_e = empty('upper', (.052, 0, -.002), head_e), empty('lower', (.046, 0, -.026), head_e)
up_o = bill_shape([[-.012, 0, .002, .050, .040], [.08, 0, -.004, .039, .026], [.22, 0, -.014, .030, .016], [.36, 0, -.022, .028, .012], [.425, 0, -.028, .015, .009]])
up_o.parent = upper_e
tube('culmen', [(0, 0, .034), (.09, 0, .017), (.23, 0, -.001), (.40, 0, -.016)], [.008, .0065, .005, .004], bill, parent=upper_e, curved=True)
tube('hook', [(.405, 0, -.022), (.437, 0, -.028), (.447, 0, -.048), (.438, 0, -.060)], [.012, .011, .007, .0015], nail, parent=upper_e, curved=True)
for s in (-1, 1):
    sphere('nostril', (.075, s * .027, .004), .006, nail, upper_e, (2.4, .5, .6))
    tube('tomium', [(.0, s * .047, -.021), (.1, s * .036, -.022), (.26, s * .029, -.027), (.41, s * .015, -.035)], .0028, nail, parent=upper_e, curved=True)

PL, PA = 34, 25
def pouch_verts(sag, jig):
    u = np.linspace(0, 1, PL)
    x = -.028 + u * .452
    w = np.interp(u, [0, .15, .5, 1], [.044, .043, .032, .012])
    zr = np.interp(u, [0, .3, 1], [-.004, -.005, -.010])
    depth = .012 + sag * np.interp(u, [0, .12, .32, .55, .8, 1], [.35, .85, 1.0, .68, .25, .02])
    a = np.linspace(0, math.pi, PA)
    v = np.empty((PL, PA, 3))
    v[..., 0] = x[:, None] + (jig * np.exp(-((u - .35) / .2) ** 2))[:, None] * np.sin(a)
    v[..., 1] = (w[:, None] * np.cos(a)) * (1 - .35 * np.sin(a) ** 4)
    v[..., 2] = zr[:, None] - depth[:, None] * np.sin(a) ** 1.35
    return v.reshape(-1, 3)
pouch_faces = [[i * PA + j, i * PA + j + 1, (i + 1) * PA + j + 1, (i + 1) * PA + j] for i in range(PL - 1) for j in range(PA - 1)]
pouch_o = mesh_obj('pouch', pouch_verts(.05, 0), pouch_faces, pouch, parent=lower_e)
for s in (-1, 1):
    tube('ramus', [(-.03, s * .046, -.003), (.09, s * .040, -.006), (.25, s * .029, -.009), (.422, s * .012, -.011)],
         [.013, .011, .0085, .0055], bill, parent=lower_e, curved=True)
tongue = tube('tongue', [(.0, 0, -.015), (.07, 0, -.02), (.15, 0, -.022)], [.012, .014, .004], mouth_m, parent=lower_e, curved=True)

# legs: feathered thigh, scaly shank, webbed foot
legs = []
for s in (-1, 1):
    thigh = mesh_obj('thigh', np.zeros((24 * 16, 3)), loft_faces(24, 16), white)
    thigh_f = Plumage('thighf', 700, (.0, .80), by_s((0, .075), (1, .045)), by_s((0, .024), (1, .013)), feathers, .30, seed=20 + s)
    shank = mesh_obj('shank', np.zeros((24 * 16, 3)), loft_faces(24, 16), skin)
    foot = empty('foot')
    toes = [V(.135, -.062, .004), V(.165, 0, .004), V(.135, .062, .004)]
    heel = V(-.01, 0, .025)
    for tip in toes:
        mid = lerp(heel, tip, .5) + V(0, 0, .016)
        tube('toe', [heel, mid, tip], [.025, .016, .008], skin, 10, parent=foot, curved=True)
        tube('claw', [tip, tip + V(.018, 0, -.006)], [.0055, .001], nail, 8, n=4, parent=foot)
    for a, b in zip(toes[:-1], toes[1:]):
        vs = [heel, lerp(heel, a, .92), lerp(a, b, .5) * V(.82, 1, 1), lerp(heel, b, .92)]
        mesh_obj('web', vs, [[0, 1, 2, 3]], skin, parent=foot)
    legs.append((s, thigh, thigh_f, shank, foot))

def leg_update(s, thigh, thigh_f, shank, foot, t):
    p = pose(t)
    a = t * CRANK_HZ * TAU + (math.pi if s > 0 else 0) + .6
    ped = BB + V(math.cos(-a) * .17, s * .12, math.sin(-a) * .17)
    hip = V(-.17, s * .12, 1.02 + p['bob'])
    ankle = ped + V(-.045, 0, .05)
    d = ankle - hip; D = min(np.linalg.norm(d), .879); l1 = l2 = .44
    dn = d / np.linalg.norm(d)
    fwd = V(1, 0, 0) - dn * dn[0]; fwd /= np.linalg.norm(fwd)
    ca = (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D)
    knee = hip + dn * (l1 * ca) + fwd * (l1 * math.sqrt(max(0, 1 - ca * ca)))
    tp = spline(np.array([hip + V(0, -s * .02, .02), lerp(hip, knee, .45), lerp(hip, knee, .9)]), 24)
    tr = np.interp(np.linspace(0, 1, 24), [0, .4, 1], [.100, .060, .027])
    set_verts(thigh, loft_verts(tp, tr, tr, 16))
    thigh_f.update(tp, tr, tr)
    sp = np.vstack([lerp(lerp(hip, knee, .82), knee, np.linspace(0, 1, 8)[:, None]), lerp(knee, ankle, np.linspace(0, 1, 17)[1:][:, None])])
    sr = np.interp(np.arange(24), [0, 7, 11, 23], [.030, .036, .023, .022])
    set_verts(shank, loft_verts(sp, sr, sr, 16))
    foot.location = ankle + V(.02, 0, -.028)
    foot.rotation_euler = (0, math.sin(a) * .15, 0)
    return ped

# scarf: a wrap round the neck and two streaming tails
NR, NW = 40, 7
ribbon_faces = [[i * NW + j, i * NW + j + 1, (i + 1) * NW + j + 1, (i + 1) * NW + j] for i in range(NR - 1) for j in range(NW - 1)]
ribbons = []
for k in range(2):
    o = mesh_obj('scarftail', np.zeros((NR * NW, 3)), ribbon_faces, red)
    m = o.modifiers.new('thick', 'SOLIDIFY'); m.thickness = .006
    ribbons.append(o)
wrap_o = mesh_obj('scarfwrap', np.zeros((65 * 14, 3)), loft_faces(65, 14), red)
knot = sphere('knot', (0, 0, 0), .032, red, scale=(1, .9, 1.1))

def scarf_update(t, path, ry, rz):
    i = int(.66 * (NS - 1))
    tan, side, up = frames_along(path)
    c, sd, u = path[i], side[i], up[i]
    a = np.linspace(0, TAU, 65)
    loop = c + sd * ((ry[i] + .022) * np.cos(a))[:, None] + u * ((rz[i] + .022) * np.sin(a))[:, None]
    loop += tan[i] * (np.sin(a * 3) * .006)[:, None]
    set_verts(wrap_o, loft_verts(loop, .019, .025, 14, side_hint=tan[i]))
    start = c + u * (rz[i] + .026) - sd * .03
    knot.location = start
    for k, o in enumerate(ribbons):
        s = np.linspace(0, 1, NR)
        ph = TAU * (t * 3.5 + k * .37) - s * 8
        center = np.stack([start[0] - s * (.56 - k * .12),
                           start[1] - s * (.19 - k * .42) + np.sin(ph + 1.3) * .045 * s,
                           start[2] + s * (.03 - k * .10) + np.sin(ph) * .060 * s], 1)
        width = .035 + .035 * s
        tw = np.sin(ph + 2.0) * .5 * s + 1.0
        across = np.stack([0 * s, np.cos(tw), np.sin(tw)], 1)
        v = center[:, None] + across[:, None] * (width[:, None] * np.linspace(-.5, .5, NW)[None])[..., None]
        v[..., 2] += np.sin(np.linspace(0, 3 * math.pi, NW))[None] * .004
        set_verts(o, v)

# ------------------------------------------------------------------ fish
def make_fish(name, scale=1.0):
    e = empty(name)
    u = np.linspace(0, 1, 32)
    path = np.stack([-.11 + u * .21, 0 * u, 0 * u], 1)
    ry = np.maximum(np.interp(u, [0, .12, .45, .75, .93, 1], [.006, .011, .027, .024, .014, .003]), .002)
    rz = np.interp(u, [0, .12, .45, .75, .93, 1], [.012, .018, .050, .042, .023, .004])
    v = loft_verts(path, ry, rz, 24)
    fm = [1 if (3 <= j < 9) else 0 for i in range(31) for j in range(24)] + [0, 0]
    mesh_obj(name + 'b', v, loft_faces(32, 24), [scales, fishback], parent=e, face_mats=fm)
    for s in (-1, 1):
        sphere('feye', (.062, s * .019, .009), .0095, chrome, e)
        sphere('fpup', (.064, s * .027, .009), .0048, eye_black, e)
        mesh_obj('pec', [(.035, s * .024, -.012), (-.01, s * .050, -.040), (.0, s * .030, -.012)], [[0, 1, 2]], fin, parent=e)
    mesh_obj('dorsal', [(.03, 0, .046), (-.005, 0, .085), (-.05, 0, .062), (-.055, 0, .030)], [[0, 1, 2, 3]], fin, parent=e)
    tail = empty(name + 't', (-.105, 0, 0), e)
    mesh_obj('caudal', [(.01, 0, .011), (-.062, 0, .050), (-.035, 0, 0), (-.062, 0, -.050), (.01, 0, -.011)], [[0, 1, 2], [0, 2, 4], [2, 3, 4]], fin, parent=tail)
    e.scale = (scale,) * 3
    return e, tail

hero, hero_tail = make_fish('hero', 1.05)
stow1, stow1_tail = make_fish('stow1', 1.0)
stow2, stow2_tail = make_fish('stow2', .95)

def mouth_point(t):
    return apply(head_matrix(pose(t)), [[.17, 0, .0]])[0]

def fish_flight(t):
    start, end = BASKET + V(-.02, -.05, .10), mouth_point(T_CATCH)
    u = (t - T_LAUNCH) / (T_CATCH - T_LAUNCH)
    p = lerp(start, end, u)
    p[0] += math.sin(u * math.pi) * .22
    p[1] -= math.sin(u * math.pi) * .12
    p[2] += 4 * .30 * u * (1 - u)
    return p

# ------------------------------------------------------------------ world
scroll = empty('scroll')

asphalt = noisy(mat('asphalt', (.05, .048, .048), .72), (.025, .024, .026), (.10, .092, .085), 38, .012, period=P, detail=8)
road_paint = noisy(mat('roadpaint', (.75, .68, .45), .6), (.55, .50, .34), (.80, .72, .50), 30, .003, period=P)
sand = noisy(mat('sand', (.45, .30, .16), .9), (.30, .19, .09), (.55, .39, .21), 6, .035, period=P, detail=9)

def strip(name, ys, zs, material, x0=-3 * P, x1=3 * P, nx=2, parent=scroll):
    xs = np.linspace(x0, x1, nx)
    v = [(x, y, z) for x in xs for y, z in zip(ys, zs)]
    k = len(ys)
    f = [[i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1] for i in range(nx - 1) for j in range(k - 1)]
    return mesh_obj(name, v, f, material, parent=parent)

strip('road', [-12, 1.15], [0, 0], asphalt)
strip('verge', [1.15, 1.3, 2.6, 4.5, 7, 9.5], [0, .025, .02, -.35, -1.3, -2.6], sand)
strip('edge', [.93, 1.01], [.002, .002], road_paint)
for i in range(-12, 12):
    x = i * P / 4
    strip('dash', [-.99, -.87], [.002, .002], road_paint, x, x + P / 9)

wood = noisy(mat('wood', (.18, .12, .07), .8), (.09, .055, .03), (.25, .17, .10), 14, .012, period=P, stretch=(5, 5, .6))
rope = mat('rope', (.30, .22, .12), .9)
sp_ = P / 4
for i in range(-12, 12):
    x = i * sp_
    tube('post', [(x, 1.75, -.05), (x, 1.75, .72)], [.055, .052, .048], wood, 12, n=8, parent=scroll)
    sphere('cap', (x, 1.75, .72), .049, wood, scroll, (1, 1, .5))
    for z, sag in ((.62, .09), (.36, .07)):
        u = np.linspace(0, 1, 16)
        tube('rope', np.stack([x + u * sp_, np.full(16, 1.70), z - sag * 4 * u * (1 - u)], 1), .012, rope, 8, n=2, parent=scroll)

def tuft(seed, green, hmin, hmax, blades=130):
    g = np.random.default_rng(seed); v, f = [], []
    for k in range(blades):
        base = V(g.normal(0, .07), g.normal(0, .07), 0)
        h = g.uniform(hmin, hmax); a = g.uniform(0, TAU); lean = g.uniform(.1, .55)
        d = V(math.cos(a) * lean - .15, math.sin(a) * lean, 0)
        side = V(-math.sin(a), math.cos(a), 0) * .0055
        o = len(v)
        for r, u in enumerate((0, .4, .75, 1)):
            c = base + d * (h * u * u) + V(0, 0, h * (u - .22 * u ** 3))
            w = (1 - u * .92)
            v += [c - side * w, c + side * w]
        f += [[o + 2 * r, o + 2 * r + 1, o + 2 * r + 3, o + 2 * r + 2] for r in range(3)]
    return mesh_obj(f'tuft{seed}', v, f, green, parent=scroll)

greens = [mat('grass_a', (.11, .17, .045), .7), mat('grass_b', (.30, .27, .09), .7)]
protos = [tuft(i, greens[i % 2], .14, .42) for i in range(5)]
for p_ in protos: p_.location = (0, 0, -10)
places = [(rng.uniform(0, P), rng.uniform(1.4, 4.2), rng.integers(5), rng.uniform(.6, 1.25), rng.uniform(0, TAU)) for _ in range(90)]
for x, y, k, s, a in places:
    z = np.interp(y, [1.15, 2.6, 4.5], [0, .02, -.35])
    for n_ in range(-2, 2):
        instance(protos[k], (x + n_ * P, y, z), (0, 0, a), (s, s, s), scroll)
pebble = sphere('pebble', (0, 0, -10), .02, noisy(mat('stone', (.2, .17, .14), .85), (.10, .085, .07), (.32, .27, .21), 90, .003), scroll, (1.3, 1, .6), 10)
for _ in range(220):
    x, y, s = rng.uniform(0, P), rng.uniform(1.15, 3.5), rng.uniform(.3, 1.6)
    for n_ in range(-2, 2): instance(pebble, (x + n_ * P, y, .012), (0, 0, x * 7), (s, s, s), scroll)

sea = noisy(mat('sea', (.012, .07, .10), .3, IOR=1.33), (.008, .05, .08), (.018, .09, .12), .9, .22, period=P, stretch=(1, 2.2, 1), detail=4)
strip('sea', [6, 20, 60, 200, 900], [-2.0] * 5, sea, -900, 900, 2)

# distant headlands and lighthouse (too far away to show parallax in 4 s)
def ridge(name, y, x0, x1, h, material, seed):
    xs = np.linspace(x0, x1, 220)
    g = np.random.default_rng(seed)
    prof = sum(np.sin(xs * f + g.uniform(0, TAU)) * a for f, a in [(.017, .5), (.047, .25), (.13, .12), (.41, .04)])
    top = -2 + h * np.clip(.6 + prof, 0, None) * np.clip(np.sin((xs - x0) / (x1 - x0) * math.pi) * 2, 0, 1)
    v = []
    for x, z in zip(xs, top): v += [(x, y - 14, -2.1), (x, y - 5, -2 + (z + 2) * .6), (x, y, z), (x, y + 14, -2.1)]
    f = [[i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1] for i in range(len(xs) - 1) for j in range(3)]
    return mesh_obj(name, v, f, material, parent=None)
hill_m = noisy(mat('hill', (.05, .08, .05), .95), (.035, .055, .040), (.16, .12, .08), .12, 1.0)
ridge('head1', 260, -240, -60, 11, hill_m, 1)
ridge('head2', 380, -20, 260, 15, hill_m, 2)
lh = mat('lhwhite', (.8, .76, .7), .6); lr = mat('lhred', (.35, .03, .02), .5)
ridge('isle', 131, -68, -36, 1.8, hill_m, 3)
for i in range(5):
    tube('lighthouse', [(-52, 128, -.4 + i * 1.7), (-52, 128, 1.3 + i * 1.7)], [1.25 - i * .11, 1.14 - i * .11], lr if i % 2 else lh, 20, n=4)
tube('gallery', [(-52, 128, 8.1), (-52, 128, 8.45)], .95, lr, 20)
tube('lantern', [(-52, 128, 8.45), (-52, 128, 9.5)], .6, glass, 16)
tube('dome', [(-52, 128, 9.5), (-52, 128, 10.3)], [.75, .08], lr, 20, n=8)

# sky: warm evening gradient with soft clouds
world = bpy.data.worlds.new('sky'); scene.world = world; world.use_nodes = True
nt = world.node_tree; N, L = nt.nodes.new, nt.links.new
bg = nt.nodes['Background']
tc = N('ShaderNodeTexCoord')
sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sep.inputs[0])
ramp = N('ShaderNodeValToRGB'); cr = ramp.color_ramp
cr.elements[0].position, cr.elements[0].color = 0, (.95, .52, .28, 1)
cr.elements[1].position, cr.elements[1].color = .045, (.90, .55, .42, 1)
for pos, c in [(.11, (.50, .48, .62, 1)), (.24, (.20, .34, .62, 1)), (.8, (.05, .13, .38, 1))]:
    cr.elements.new(pos).color = c
L(sep.outputs['Z'], ramp.inputs['Fac'])
mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 9); L(tc.outputs['Generated'], mp.inputs['Vector'])
nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 10; nz.inputs['Roughness'].default_value = .68
L(mp.outputs[0], nz.inputs['Vector'])
mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .48; mr.inputs['From Max'].default_value = .72; L(nz.outputs['Fac'], mr.inputs['Value'])
mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'
L(mr.outputs['Result'], mix.inputs['Factor']); L(ramp.outputs['Color'], mix.inputs['A'])
mix.inputs['B'].default_value = (1.25, .82, .64, 1)
L(mix.outputs['Result'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = .66

def sun(name, direction, energy, color, angle):
    l = bpy.data.lights.new(name, 'SUN'); l.energy, l.color, l.angle = energy, color, math.radians(angle)
    o = bpy.data.objects.new(name, l); col.objects.link(o)
    o.rotation_euler = Vector(direction).to_track_quat('Z', 'Y').to_euler()
    return o
sun('key', (.70, -.55, .40), 5.6, (1.0, .72, .45), 3)
sun('rim', (-.55, .72, .42), 3.2, (1.0, .62, .36), 2).visible_glossy = False   # no glare sheet on the sea
sun('fill', (-.6, -.7, .25), .5, (.55, .68, 1.0), 20)

# ------------------------------------------------------------------ camera
cam = bpy.data.cameras.new('cam'); cam.lens = 62; cam.sensor_width = 36
cam_o = bpy.data.objects.new('cam', cam); col.objects.link(cam_o); scene.camera = cam_o
focus = empty('focus')
cam.dof.use_dof = True; cam.dof.focus_object = focus; cam.dof.aperture_fstop = 2.0

def update(t):
    t = t % DUR
    p = pose(t)
    # world
    scroll.location.x = -((SPEED * t) % P)
    for w in wheels: w.rotation_euler.y = (TAU * WHEEL_HZ * t) % TAU
    ca = t * CRANK_HZ * TAU + .6
    ring_e.rotation_euler.y = ca % TAU
    cog_e.rotation_euler.y = (ca * 44 / 18) % TAU
    travel = t / DUR * round(TAU * CRANK_HZ * DUR * .097 / (CD[-1] / NL)) * (CD[-1] / NL)   # whole links per loop
    for i, l in enumerate(links):
        d = (i * CD[-1] / NL + travel) % CD[-1]
        pt = [np.interp(d, CD, CP[:, k]) for k in range(3)]
        nx = [np.interp((d + .004) % CD[-1], CD, CP[:, k]) for k in range(3)]
        l.location = pt
        l.rotation_euler = (0, -math.atan2(nx[2] - pt[2], nx[0] - pt[0]), 0)
    for leg, crank, ped_e in zip(legs, cranks, pedals):
        ped = leg_update(*leg, t)
        ped_e.location = ped
        crank.parent.rotation_euler.y = math.atan2(-(ped[2] - BB[2]), ped[0] - BB[0])
    # pelican
    path, ry, rz = skin_path(t)
    set_verts(skin_o, loft_verts(path, ry, rz, MS))
    for pl in body_plumes: pl.update(path, ry, rz)
    for s, o, pl, qs in wings:
        wp, wy, wz = wing_path(t, s)
        set_verts(o, loft_verts(wp, wy, wz, 20))
        pl.update(wp, wy, wz)
        for q in qs: q.update(wp, t)
    for o in tail_objs: o.location.z = p['bob']
    scarf_update(t, path, ry, rz)
    head_e.location = p['head']; head_e.rotation_euler = (0, -p['pitch'], p['yaw'])
    upper_e.rotation_euler.y = -p['open'] * .42
    lower_e.rotation_euler.y = p['open'] * .50
    full = pulse(t, T_CATCH - .02, T_CATCH + .09, 2.48, 2.66)
    sag = .085 + full * .085 + p['open'] * .030 + math.sin(TAU * BOB_HZ * t - 1.6) * .005
    set_verts(pouch_o, pouch_verts(sag, math.sin(t * 46) * .014 * pulse(t, 2.16, 2.22, 2.38, 2.5)))
    shut = max(pulse(t, 2.48, 2.54, 3.0, 3.07), pulse(t, 3.40, 3.46, 3.60, 3.68), pulse(t, .5, .54, .56, .61))
    for lid, s in zip(lids, (-1, 1)):
        lid.scale = (max(.05, shut),) * 3
        lid.location = (.029, s * lerp(.046, .0605, shut), .022)
    j = max(pulse(t, 3.08, 3.1, 3.14, 3.28), pulse(t, 3.34, 3.36, 3.4, 3.54))
    bell_o.location = BELL + V(math.sin(t * 190) * .004 * j, 0, 0)
    # fish
    flap = math.sin(t * 40) * .5
    hero_tail.rotation_euler.z = flap
    if T_LAUNCH <= t <= T_CATCH + .06:
        tc_ = min(t, T_CATCH)
        fp = fish_flight(tc_); d = fish_flight(tc_ + .01) - fp
        hero.location = fp
        hero.rotation_euler = (math.sin(t * 34) * .35, -math.atan2(d[2], math.hypot(d[0], d[1])), math.atan2(d[1], d[0]))
    else:
        hero.location = (0, 0, -10)
    wig = math.sin(TAU * t * 2)
    back = 1.0 if t < T_LAUNCH else seg(t, 3.45, 3.8)
    stow1.location = BASKET + V(.035, .05, .07); stow1.rotation_euler = (.3, 1.25 + wig * .08, .5)
    stow1_tail.rotation_euler.z = wig * .35
    stow2.location = BASKET + V(-.035, -.07, .075 - (1 - back) * .22); stow2.rotation_euler = (-.2, 1.40 - wig * .1, -.6)
    stow2_tail.rotation_euler.z = -wig * .4
    # camera: a slow arc that returns to its start
    w = TAU * t / DUR
    push = pulse(t, 1.1, 2.15, 2.9, 3.9)
    target = Vector((.06 + push * .05, 0, .99 + push * .08))
    az = .42 + .10 * math.sin(w)
    dist = 6.0 - push * .40
    cam_o.location = target + Vector((math.sin(az) * dist, -math.cos(az) * dist, .34 + .05 * math.sin(w * 2)))
    cam_o.rotation_euler = (target - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
    focus.location = (.22, -.08, 1.35)

def handler(sc, *_):
    update((sc.frame_current + sc.frame_subframe) / FPS)
bpy.app.handlers.frame_change_pre.append(handler)

# ------------------------------------------------------------------ render
r = scene.render
r.engine = 'CYCLES'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, args.scale
r.use_lock_interface = True
r.use_persistent_data = True
r.use_motion_blur = True
r.motion_blur_shutter = .45
r.image_settings.file_format = 'PNG'
c = scene.cycles
c.device = 'CPU'
if args.device == 'optix':
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
    except TypeError:
        sys.exit('This Blender build has no OptiX support.')
    for d in prefs.devices: d.use = d.type == 'OPTIX'
    found = [d.name for d in prefs.devices if d.use]
    if not found: sys.exit('No OptiX GPU found. Update the NVIDIA driver, or use --device cpu.')
    print('Rendering on', ', '.join(found), flush=True)
    c.device = 'GPU'
c.samples = args.samples
c.use_adaptive_sampling = True
c.adaptive_threshold = .02
c.use_denoising = True
c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 6, 2, 3, 8
c.sample_clamp_indirect = 6
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = .15

os.makedirs(args.out, exist_ok=True)
todo = [int(x) for x in args.frames.split(',')] if args.frames else range(int(FPS * DUR))
for f in todo:
    path = os.path.abspath(os.path.join(args.out, f'{f:04d}.png'))
    if os.path.exists(path) and not args.frames: continue
    scene.frame_set(f)
    r.filepath = path + '.tmp.png'
    bpy.ops.render.render(write_still=True)
    os.replace(r.filepath, path)
    print('DONE', f, flush=True)
