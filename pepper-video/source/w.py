"""Shared 3D kit for "Inside a sneeze": noise, tunnels, wet tissue, droplets, camera paths, render set-up."""
import bpy, math, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from blib import NT, fast_mesh, mesh_obj, inst, ico, polygonize, smin, sdf_sphere, sdf_capsule, mat_emit
from mathutils import Vector, Matrix, Quaternion
D = bpy.data
FPS = 30


# ------------------------------------------------------------------ maths
def ss(a, b, x):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def lerp(a, b, u): return a + (b - a) * u


def kf(t, *k):
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return x + (y - x) * float(ss(a, b, t))
    return k[-1][1]


def kl(t, *k): return float(np.interp(t, [a for a, _ in k], [b for _, b in k]))


_perm = np.random.default_rng(0).permutation(256); _perm = np.concatenate([_perm, _perm, _perm])
_grad = np.random.default_rng(1).normal(size=(256, 3)); _grad /= np.linalg.norm(_grad, axis=1, keepdims=True)


def noise(P, seed=0):
    """Gradient noise, about -0.7..0.7, P (...,3)"""
    P = np.asarray(P, float) + seed * 17.31; i = np.floor(P).astype(int); f = P - i; u = f * f * f * (f * (f * 6 - 15) + 10); i &= 255; r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = _perm[_perm[_perm[i[..., 0] + dx] + i[..., 1] + dy] + i[..., 2] + dz]; g = _grad[h & 255]
                d = (f - np.array([dx, dy, dz])); w = np.abs(1 - dx - u[..., 0]) * np.abs(1 - dy - u[..., 1]) * np.abs(1 - dz - u[..., 2])
                r = r + w * (g * d).sum(-1)
    return r * 1.6


def fbm(P, o=4, seed=0, gain=.5): return sum(noise(P * 2 ** k, seed + k) * gain ** k for k in range(o))


# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.preferences.addon_enable(module="cycles")
    except Exception: pass


def setup(w, h, spp, threads=1, blur=.5, bounces=3, transp=False, trans=4, exposure=0., look=None):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = False
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"
    c.max_bounces = max(bounces, trans + 1); c.diffuse_bounces = 1; c.glossy_bounces = bounces - 1; c.transmission_bounces = trans; c.transparent_max_bounces = 8; c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.blur_glossy = .5
    c.use_light_tree = False
    s.render.use_persistent_data = True; s.render.threads_mode = "FIXED"; s.render.threads = threads; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100
    s.render.film_transparent = transp; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA" if transp else "RGB"; s.render.image_settings.compression = 10
    try: s.view_settings.view_transform = "Khronos PBR Neutral"
    except Exception: s.view_settings.view_transform = "Filmic"
    s.view_settings.exposure = exposure; s.render.fps = FPS; s.render.use_motion_blur = blur > 0; s.render.motion_blur_shutter = max(blur, .01)
    return s


def world(col=(0, 0, 0), s=1.0, img=None, rot=0.):
    w = D.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = s
    if img:
        e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = D.images.load(img); tc = nt.nodes.new("ShaderNodeTexCoord"); m = nt.nodes.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value[2] = rot
        nt.links.new(tc.outputs["Generated"], m.inputs["Vector"]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], bg.inputs[0])
    return w


def link(o): bpy.context.collection.objects.link(o); return o


def cam(lens=20, fstop=None, clip=.01):
    cd = D.cameras.new("cam"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.lens = lens; cd.clip_start = clip; cd.clip_end = 500; o = link(D.objects.new("cam", cd)); bpy.context.scene.camera = o; o.rotation_mode = "QUATERNION"
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    return o


def light(kind, loc, power, col, size=.5, look=None, parent=None, spot=60):
    ld = D.lights.new("L", kind); ld.energy = power; ld.color = col
    if kind == "AREA": ld.size = size
    elif kind in ("POINT", "SPOT"): ld.shadow_soft_size = size
    if kind == "SPOT": ld.spot_size = math.radians(spot); ld.spot_blend = .6
    o = link(D.objects.new("L", ld)); o.location = loc
    if look is not None: o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y")
    if parent: o.parent = parent
    o.visible_camera = False; return o


def key(o, f, loc=None, look=None, roll=0., quat=None, scale=None, eul=None, up=None):
    """keyframe an object so that Cycles gets true motion blur"""
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if look is not None:
        d = (Vector(look) - Vector(loc)).normalized(); u = Vector(up) if up is not None else Vector((0, 0, 1)); r = d.cross(u); r = r.normalized() if r.length > 1e-5 else Vector((1, 0, 0)); u2 = r.cross(d)
        q = Matrix((r, u2, -d)).transposed().to_quaternion() @ Quaternion((0, 0, 1), roll); quat = q
    if quat is not None:
        o.rotation_mode = "QUATERNION"; prev = o.get("_q")
        if prev is not None and sum(a * b for a, b in zip(prev, quat)) < 0: quat = -Quaternion(quat)
        o["_q"] = list(quat); o.rotation_quaternion = quat; o.keyframe_insert("rotation_quaternion", frame=f)
    if eul is not None: o.rotation_mode = "XYZ"; o.rotation_euler = eul; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = (scale,) * 3 if np.isscalar(scale) else scale; o.keyframe_insert("scale", frame=f)


def keyv(idblock, path, f, v):
    ob = idblock; *a, last = path.split(".");
    for k in a: ob = getattr(ob, k)
    setattr(ob, last, v); ob.keyframe_insert(last, frame=f)


def linear():
    for a in D.actions:
        try: fcs = a.fcurves
        except AttributeError: fcs = [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"


# ------------------------------------------------------------------ paths and tunnels
class Path:
    """smooth 3D curve with parallel-transport frames. pts (n,3); s is arc length."""
    def __init__(s, pts, n=900):
        from scipy.interpolate import CubicSpline
        pts = np.asarray(pts, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; cs = CubicSpline(u, pts); t = np.linspace(0, u[-1], n); P = cs(t); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        s.L = L[-1]; s.S = np.linspace(0, s.L, n); s.P = np.stack([np.interp(s.S, L, P[:, k]) for k in range(3)], 1); T = np.gradient(s.P, axis=0); s.T = T / np.linalg.norm(T, axis=1, keepdims=True)
        N = np.zeros_like(s.P); v = np.cross(s.T[0], [0, 0, 1.]); v = v if np.linalg.norm(v) > .1 else np.array([1., 0, 0]); N[0] = v / np.linalg.norm(v)
        for i in range(1, n): q = N[i - 1] - (N[i - 1] @ s.T[i]) * s.T[i]; N[i] = q / np.linalg.norm(q)
        s.N = N; s.B = np.cross(s.T, N)
    def at(s, x, A=None): A = s.P if A is None else A; return np.stack([np.interp(x, s.S, A[:, k]) for k in range(3)], -1)
    def frame(s, x): return s.at(x), s.at(x, s.T), s.at(x, s.N), s.at(x, s.B)
    def pos(s, x, a, b): p, t, n, B = s.frame(np.asarray(x, float)); return p + np.asarray(a)[..., None] * n + np.asarray(b)[..., None] * B


def tunnel(path, rad, mat, s0=0, s1=None, ns=500, nt=200, uv=(3, .16), disp=None, name="tun", shape=None):
    """rad(s, th) -> radius. Normals point inwards."""
    s1 = s1 or path.L; S = np.linspace(s0, s1, ns); th = np.linspace(0, 2 * np.pi, nt + 1); SS, TT = np.meshgrid(S, th, indexing="ij"); R = rad(SS, TT); c, s = np.cos(TT), np.sin(TT); V = path.pos(SS, R * c, R * s)
    if disp is not None: V = V + disp(V, SS, TT)[..., None] * (-(path.at(SS, path.N) * c[..., None] + path.at(SS, path.B) * s[..., None]))
    i = np.arange(ns - 1)[:, None]; j = np.arange(nt)[None]; a = i * (nt + 1) + j; F = np.stack([a, a + 1, a + nt + 2, a + nt + 1], -1).reshape(-1, 4)
    me = D.meshes.new(name); me.vertices.add(V.shape[0] * V.shape[1]); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(calc_edges=True); ul = me.uv_layers.new(name="UVMap"); U = np.stack([TT / (2 * np.pi) * uv[0], SS * uv[1]], -1).reshape(-1, 2)[F.ravel()]; ul.data.foreach_set("uv", U.astype(np.float32).ravel()); me.materials.append(mat)
    o = link(D.objects.new(name, me)); o["_shape"] = 1; return o


def set_verts(me, V, vel=None):
    me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    if vel is not None: velocity(me, vel)
    me.update()


def velocity(me, vel):
    a = me.attributes.get("velocity") or me.attributes.new("velocity", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.asarray(vel, np.float32).ravel())


# ------------------------------------------------------------------ materials
def tissue(name="tissue", tint=(1, 1, 1), sat=1.15, val=1.0, rough=.34, coat=1., bump=.6, veins=.5, glow=.0, glow_col=(1, .08, .05), img="tissue", scale=1., wet=.05):
    """photo-textured wet lining: colour + height from the tissue photograph, extra fine noise, veins, clear coat"""
    m = D.materials.new(name); t = NT(m); p = t.n("ShaderNodeBsdfPrincipled"); uv = t.n("ShaderNodeTexCoord"); mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; t.l(uv.outputs["UV"], mp.inputs["Vector"])
    c = t.n("ShaderNodeTexImage"); c.image = D.images.load(f"{HERE}/tex/{img}.jpg", check_existing=True); t.l(mp.outputs[0], c.inputs[0]); h = t.n("ShaderNodeTexImage"); h.image = D.images.load(f"{HERE}/tex/{'tissue_h.png' if img == 'tissue' else img + '.jpg'}", check_existing=True); h.image.colorspace_settings.name = "Non-Color"; t.l(mp.outputs[0], h.inputs[0])
    hs = t.n("ShaderNodeHueSaturation", _Saturation=sat, _Value=val); t.l(c.outputs[0], hs.inputs["Color"]); mul = t.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); mul.inputs[0].default_value = 1; t.l(hs.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1); col = mul.outputs[2]
    if veins:
        n1 = t.n("ShaderNodeTexNoise", _Scale=1.1, _Detail=2., _Distortion=.8); t.l(uv.outputs["Object"], n1.inputs["Vector"]); v = t.math("ABSOLUTE", t.math("SUBTRACT", n1.outputs[0], .5)); v = t.ramp(v, [(0, (1, 1, 1)), (.012, (.7, .7, .7)), (.035, (0, 0, 0))]).outputs[0]
        mx = t.n("ShaderNodeMix", data_type="RGBA"); t.l(t.math("MULTIPLY", v, veins), mx.inputs[0]); t.l(col, mx.inputs[6]); mx.inputs[7].default_value = (.35 * tint[0], .012, .05, 1); col = mx.outputs[2]
    t.l(col, p.inputs["Base Color"]); fn = t.n("ShaderNodeTexNoise", _Scale=9. , _Detail=2.); t.l(uv.outputs["Object"], fn.inputs["Vector"]); hh = t.math("ADD", h.outputs[0], t.math("MULTIPLY", fn.outputs[0], .35)); b = t.n("ShaderNodeBump", _Strength=bump, _Distance=.09); t.l(hh, b.inputs["Height"]); t.l(b.outputs[0], p.inputs["Normal"])
    t.l(b.outputs[0], p.inputs["Coat Normal"])
    p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = wet; p.inputs["Coat IOR"].default_value = 1.45
    if glow:
        lw = t.n("ShaderNodeLayerWeight", _Blend=.35); gm = t.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); gm.inputs[0].default_value = .75; t.l(col, gm.inputs[7]); gm.inputs[6].default_value = (*glow_col, 1); t.l(gm.outputs[2], p.inputs["Emission Color"]); e = t.math("MULTIPLY", t.math("ADD", lw.outputs["Facing"], .25), glow); t.l(e, p.inputs["Emission Strength"])
    t.l(p.outputs[0], t.out.inputs[0]); m["p"] = p.name; return m


def princ(name, col, rough=.35, coat=0., sss=0., sss_r=(1, .35, .2), sss_s=.1, emis=None, es=0., trans=0., ior=1.4, bump=0., bscale=8., metallic=0., rim=None, rim_s=0., col2=None, nscale=3., spec=.5):
    m = D.materials.new(name); t = NT(m); p = t.n("ShaderNodeBsdfPrincipled"); I = p.inputs; I["Base Color"].default_value = (*col, 1); I["Roughness"].default_value = rough; I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .06; I["IOR"].default_value = ior; I["Transmission Weight"].default_value = trans; I["Metallic"].default_value = metallic; I["Specular IOR Level"].default_value = spec
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = sss_r; I["Subsurface Scale"].default_value = sss_s
    if emis: I["Emission Color"].default_value = (*emis, 1); I["Emission Strength"].default_value = es
    tc = t.n("ShaderNodeTexCoord")
    if col2: nz = t.n("ShaderNodeTexNoise", _Scale=nscale, _Detail=5.); t.l(tc.outputs["Object"], nz.inputs["Vector"]); t.l(t.ramp(nz.outputs[0], [(.35, col), (.65, col2)]).outputs[0], I["Base Color"])
    if rim: lw = t.n("ShaderNodeLayerWeight", _Blend=.3); I["Emission Color"].default_value = (*rim, 1); t.l(t.math("MULTIPLY", t.math("POWER", lw.outputs["Facing"], 2.2), rim_s), I["Emission Strength"])
    if bump: nb = t.n("ShaderNodeTexNoise", _Scale=bscale, _Detail=5.); t.l(tc.outputs["Object"], nb.inputs["Vector"]); b = t.n("ShaderNodeBump", _Strength=bump, _Distance=.05); t.l(nb.outputs[0], b.inputs["Height"]); t.l(b.outputs[0], I["Normal"]); t.l(b.outputs[0], I["Coat Normal"])
    t.l(p.outputs[0], t.out.inputs[0]); return m


def glassy(name, col=(1, 1, 1), rough=.02, ior=1.33, mixc=None, body=.0):
    """clear liquid; body>0 mixes in a milky/coloured body so it reads against any background"""
    m = D.materials.new(name); t = NT(m); g = t.n("ShaderNodeBsdfGlass", _Roughness=rough, _IOR=ior); g.inputs[0].default_value = (*col, 1); o = g.outputs[0]
    if body: p = t.n("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value = (*(mixc or col), 1); p.inputs["Roughness"].default_value = .18; p.inputs["Coat Weight"].default_value = 1; p.inputs["Emission Color"].default_value = (*(mixc or col), 1); p.inputs["Emission Strength"].default_value = .12; mx = t.n("ShaderNodeMixShader"); mx.inputs[0].default_value = body; t.l(o, mx.inputs[1]); t.l(p.outputs[0], mx.inputs[2]); o = mx.outputs[0]
    lp = t.n("ShaderNodeLightPath"); tr = t.n("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (*[.6 + .4 * c for c in col], 1); mx = t.n("ShaderNodeMixShader"); t.l(lp.outputs["Is Shadow Ray"], mx.inputs[0]); t.l(o, mx.inputs[1]); t.l(tr.outputs[0], mx.inputs[2]); t.l(mx.outputs[0], t.out.inputs[0]); return m


def emit(name, col, s): return mat_emit(name, col, s)


# ------------------------------------------------------------------ geometry
def points(name, P, R, mat, vel=None):
    pc = D.pointclouds.get(name)
    if pc is None or len(pc.points) != len(P):
        if pc is not None: D.pointclouds.remove(pc)
        pc = D.pointclouds.new(name); pc.resize(len(P)); pc.materials.append(mat); o = D.objects.get("o_" + name) or link(D.objects.new("o_" + name, pc)); o.data = pc
    a = pc.attributes;
    pa = a.get("position") or a.new("position", "FLOAT_VECTOR", "POINT"); pa.data.foreach_set("vector", np.asarray(P, np.float32).ravel()); ra = a.get("radius") or a.new("radius", "FLOAT", "POINT"); ra.data.foreach_set("value", np.asarray(R, np.float32).ravel())
    if vel is not None: va = a.get("velocity") or a.new("velocity", "FLOAT_VECTOR", "POINT"); va.data.foreach_set("vector", np.asarray(vel, np.float32).ravel())
    pc.update_tag(); return D.objects["o_" + name]


def strands(name, C, R, mat, nseg=8, cap=True, carry=False):
    """many tapered tubes as one mesh. C (n,m,3) centre lines, R (n,m) radii"""
    C = np.asarray(C, float); n, m = C.shape[:2]; T = np.gradient(C, axis=1); T /= np.linalg.norm(T, axis=-1, keepdims=True) + 1e-9; ref = np.where(np.abs(T[..., 2:3]) < .9, np.array([0, 0, 1.]), np.array([1., 0, 0])); N = np.cross(T, ref); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    if carry:      # carry the cross-section along the tube, so it never flips where the tube points straight up
        for q in range(1, m): u = N[:, q - 1] - T[:, q] * (N[:, q - 1] * T[:, q]).sum(-1, keepdims=True); N[:, q] = u / (np.linalg.norm(u, axis=-1, keepdims=True) + 1e-9)
    B = np.cross(T, N); th = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    V = C[:, :, None] + np.asarray(R)[:, :, None, None] * (np.cos(th)[:, None] * N[:, :, None] + np.sin(th)[:, None] * B[:, :, None]); idx = np.arange(n * m * nseg).reshape(n, m, nseg); a, b = idx[:, :-1], idx[:, 1:]; F = np.stack([a, np.roll(a, -1, 2), np.roll(b, -1, 2), b], -1).reshape(-1, 4); F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    me = D.meshes.get(name) or D.meshes.new(name); fast_mesh(me, V.reshape(-1, 3), F)
    if not me.materials: me.materials.append(mat)
    return D.objects.get("o_" + name) or link(D.objects.new("o_" + name, me))


def fib(n):
    i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], -1)


def pollen(mat, spikes=150, sub=6, h=.30):
    """spiky ragweed / hibiscus style pollen grain, radius about 1"""
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co for v in bm.verts]); V /= np.linalg.norm(V, axis=1, keepdims=True); S = fib(spikes); S += np.random.default_rng(2).normal(0, .02, S.shape); S /= np.linalg.norm(S, axis=1, keepdims=True); c = np.concatenate([(V[i:i + 20000] @ S.T).max(1) for i in range(0, len(V), 20000)]); a = np.arccos(np.clip(c, -1, 1)); w = 1.75 / math.sqrt(spikes)
    k = np.clip(1 - a / (w * .82), 0, 1); r = 1 + h * (k ** 2.1) + .05 * ss(0, .5, k) + .035 * fbm(V * 5, 3) + .02 * noise(V * 22)
    for v, q, rr in zip(bm.verts, V, r): v.co = q * rr
    me = D.meshes.new("pollen"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool));
    at = me.attributes.new("tip", "FLOAT", "POINT"); at.data.foreach_set("value", (k ** 1.2).astype(np.float32)); me.materials.append(mat); return me


def mat_pollen():
    m = D.materials.new("pollen"); t = NT(m); p = t.n("ShaderNodeBsdfPrincipled"); at = t.n("ShaderNodeAttribute", attribute_name="tip"); r = t.ramp(at.outputs["Fac"], [(0, (.75, .17, .004)), (.35, (1., .42, .012)), (1, (1., .86, .30))]); t.l(r.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .42; p.inputs["Coat Weight"].default_value = .35; p.inputs["Coat Roughness"].default_value = .2; t.l(r.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .10
    tc = t.n("ShaderNodeTexCoord"); nb = t.n("ShaderNodeTexNoise", _Scale=16., _Detail=4.); t.l(tc.outputs["Object"], nb.inputs["Vector"]); b = t.n("ShaderNodeBump", _Strength=.5, _Distance=.05); t.l(nb.outputs[0], b.inputs["Height"]); t.l(b.outputs[0], p.inputs["Normal"]); t.l(p.outputs[0], t.out.inputs[0]); return m


# ------------------------------------------------------------------ camera shake
def shk(t, amp=1., f=9., seed=0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, (3, 3)); fr = f * np.array([1, 1.7, 2.6]); a = np.array([.6, .3, .18]); return amp * (a * np.sin(fr * t * 2 * np.pi / 2 + ph)).sum(1)


def impulse(t, t0, amp, d=9., f=13.): return 0. if t < t0 else amp * math.exp(-(t - t0) * d) * math.sin((t - t0) * f * 2 * math.pi)


# ------------------------------------------------------------------ driver used by every shot file
def run(shot, build, w=720, h=1280, spp=8):
    """python shot.py <out dir> <frames a:b:step> <part> <parts> [scale] [spp]"""
    a = sys.argv; out, rng, part, parts = a[1], a[2], int(a[3]), int(a[4]); sc = float(a[5]) if len(a) > 5 else 1.; spp = int(a[6]) if len(a) > 6 else spp
    f0, f1, st = (int(x) for x in rng.split(":")); fr = list(range(f0, f1, st))[part::parts]; os.makedirs(out, exist_ok=True); fr = [f for f in fr if not os.path.exists(f"{out}/{f:04d}.png")]
    if not fr: print("nothing"); return
    import time; t = time.time(); reset(); s = setup(int(w * sc), int(h * sc), spp, threads=int(os.environ.get("TH", "1"))); upd = build(s); linear()
    for m in D.materials:
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.type == 'BSDF_PRINCIPLED': n.subsurface_method = 'BURLEY'
    print("built", round(time.time() - t, 1), flush=True)
    for f in fr:
        t = time.time()
        if os.path.exists(f"{out}/{f:04d}.png"): continue
        if upd: upd(f)
        s.frame_set(f); s.render.filepath = f"{out}/.{f:04d}.{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath, f"{out}/{f:04d}.png"); print(shot, f, round(time.time() - t, 1), flush=True)
