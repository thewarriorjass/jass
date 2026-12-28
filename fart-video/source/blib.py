"""Shared Blender library: meshes, materials, scene set-up. World units: frame width = 9, height = 16 at y=0."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils import noise as mnoise

D = bpy.data


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.preferences.addon_enable(module="cycles")
    except Exception as e:
        print("addon", e)


def setup_render(w, h, samples, threads=4, transparent=False):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.05
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 6
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transmission_bounces = 4
    c.transparent_max_bounces = 10
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    s.render.use_persistent_data = True
    s.render.threads_mode = "FIXED"
    s.render.threads = threads
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = 100
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    s.render.image_settings.compression = 15
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    return s


def world(col=(0.02, 0.012, 0.01), strength=1.0):
    w = D.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (*col, 1)
    bg.inputs[1].default_value = strength
    return w


def camera(loc, look, lens=100, focus=None, fstop=2.0, sensor_h=None):
    cd = D.cameras.new("cam")
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = sensor_h or 36
    o = D.objects.new("cam", cd)
    bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    aim(o, loc, look)
    if focus is not None:
        cd.dof.use_dof = True
        cd.dof.focus_distance = focus
        cd.dof.aperture_fstop = fstop
    return o


def aim(o, loc, look, roll=0):
    loc, look = Vector(loc), Vector(look)
    q = (look - loc).to_track_quat("-Z", "Y")
    o.location = loc
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q @ Quaternion((0, 0, 1), roll)


def area(loc, look, size, power, col, name="L"):
    ld = D.lights.new(name, "AREA")
    ld.energy = power
    ld.size = size
    ld.color = col
    o = D.objects.new(name, ld)
    bpy.context.collection.objects.link(o)
    aim(o, loc, look)
    return o


# ---------------------------------------------------------------- materials
class NT:
    """Tiny helper around a node tree."""

    def __init__(self, mat):
        mat.use_nodes = True
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.out = self.n("ShaderNodeOutputMaterial")

    def n(self, typ, **kw):
        nd = self.t.nodes.new(typ)
        for k, v in kw.items():
            if k.startswith("_"):
                key = k[1:]
                key = int(key) if key.isdigit() else key.replace("_", " ")
                nd.inputs[key].default_value = v
            else:
                setattr(nd, k, v)
        return nd

    def l(self, a, b):
        self.t.links.new(a, b)

    def ramp(self, fac, stops, interp="LINEAR"):
        r = self.n("ShaderNodeValToRGB")
        cr = r.color_ramp
        cr.interpolation = interp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops):
            e.position = p
            e.color = (*c, 1) if len(c) == 3 else c
        self.l(fac, r.inputs[0])
        return r

    def math(self, op, a, b=None, clamp=False):
        m = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                self.l(v, m.inputs[i])
        return m.outputs[0]


def mat_principled(name, col, rough=0.4, sss=0.0, sss_r=(1, 0.3, 0.15), sss_scale=0.2, spec=0.5, coat=0.0,
                   coat_rough=0.08, noise_scale=None, noise_mix=0.3, col2=None, bump=0.0, bump_scale=8,
                   emis=None, emis_s=0.0):
    m = D.materials.new(name)
    t = NT(m)
    p = t.n("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = coat_rough
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = sss_r
        p.inputs["Subsurface Scale"].default_value = sss_scale
    if emis:
        p.inputs["Emission Color"].default_value = (*emis, 1)
        p.inputs["Emission Strength"].default_value = emis_s
    tc = t.n("ShaderNodeTexCoord")
    if noise_scale and col2:
        nz = t.n("ShaderNodeTexNoise", _Scale=noise_scale, _Detail=6.0)
        t.l(tc.outputs["Object"], nz.inputs["Vector"])
        r = t.ramp(nz.outputs[0], [(0.35, col), (0.65, col2)])
        t.l(r.outputs[0], p.inputs["Base Color"])
    if bump:
        nb = t.n("ShaderNodeTexNoise", _Scale=bump_scale, _Detail=5.0)
        t.l(tc.outputs["Object"], nb.inputs["Vector"])
        b = t.n("ShaderNodeBump", _Strength=bump, _Distance=0.05)
        t.l(nb.outputs[0], b.inputs["Height"])
        t.l(b.outputs[0], p.inputs["Normal"])
        t.l(b.outputs[0], p.inputs["Coat Normal"])
    t.l(p.outputs[0], t.out.inputs[0])
    return m


def mat_cell(name="cell", cloudy=0.0):
    """White blood cell membrane: see-through in the middle, bright milky rim, ruffled wet surface."""
    m = D.materials.new(name)
    t = NT(m)
    tc = t.n("ShaderNodeTexCoord")
    # ruffles: ridged folds + fine grain
    n1 = t.n("ShaderNodeTexNoise", _Scale=2.6, _Detail=3.0, _Roughness=0.55, _Distortion=1.2)
    n1.noise_type = "RIDGED_MULTIFRACTAL" if "RIDGED_MULTIFRACTAL" in [i.identifier for i in n1.bl_rna.properties["noise_type"].enum_items] else n1.noise_type
    n2 = t.n("ShaderNodeTexNoise", _Scale=11.0, _Detail=4.0)
    t.l(tc.outputs["Object"], n1.inputs["Vector"])
    t.l(tc.outputs["Object"], n2.inputs["Vector"])
    h = t.math("ADD", t.math("MULTIPLY", n1.outputs[0], 0.7), t.math("MULTIPLY", n2.outputs[0], 0.35))
    b = t.n("ShaderNodeBump", _Strength=0.75, _Distance=0.10)
    t.l(h, b.inputs["Height"])
    p = t.n("ShaderNodeBsdfPrincipled")
    cold, warm = (0.80, 0.88, 0.98), (0.83, 0.76, 0.52)
    c = tuple(a * (1 - cloudy) + w * cloudy for a, w in zip(cold, warm))
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = 0.32
    p.inputs["Subsurface Weight"].default_value = 0.6
    p.inputs["Subsurface Radius"].default_value = (0.5, 0.6, 0.9)
    p.inputs["Subsurface Scale"].default_value = 0.25
    p.inputs["Coat Weight"].default_value = 0.6
    p.inputs["Coat Roughness"].default_value = 0.12
    t.l(b.outputs[0], p.inputs["Normal"])
    t.l(b.outputs[0], p.inputs["Coat Normal"])
    tr = t.n("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value = (0.90, 0.93, 1.0, 1)
    lw = t.n("ShaderNodeLayerWeight", _Blend=0.5)
    t.l(b.outputs[0], lw.inputs["Normal"])
    lo = 0.42 + 0.45 * cloudy
    op = t.n("ShaderNodeMapRange")
    op.inputs["From Min"].default_value = 0.05
    op.inputs["From Max"].default_value = 0.75
    op.inputs["To Min"].default_value = lo
    op.inputs["To Max"].default_value = 1.0
    t.l(lw.outputs["Facing"], op.inputs["Value"])
    mx = t.n("ShaderNodeMixShader")
    t.l(op.outputs[0], mx.inputs[0])
    t.l(tr.outputs[0], mx.inputs[1])
    t.l(p.outputs[0], mx.inputs[2])
    t.l(mx.outputs[0], t.out.inputs[0])
    return m


def mat_wood(img=None):
    m = D.materials.new("wood")
    t = NT(m)
    p = t.n("ShaderNodeBsdfPrincipled", _Roughness=0.72)
    p.inputs["Specular IOR Level"].default_value = 0.3
    tc = t.n("ShaderNodeTexCoord")
    mp = t.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 5.0, 5.0)
    t.l(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = t.n("ShaderNodeTexNoise", _Scale=2.2, _Detail=9.0, _Roughness=0.68)
    n2 = t.n("ShaderNodeTexNoise", _Scale=9.0, _Detail=6.0, _Roughness=0.7)
    t.l(mp.outputs[0], n1.inputs["Vector"])
    t.l(mp.outputs[0], n2.inputs["Vector"])
    r = t.ramp(n1.outputs[0], [(0.30, (0.018, 0.008, 0.004)), (0.46, (0.085, 0.036, 0.013)),
                               (0.58, (0.21, 0.098, 0.036)), (0.74, (0.42, 0.24, 0.10))])
    r2 = t.ramp(n2.outputs[0], [(0.36, (0.25, 0.25, 0.25)), (0.6, (1, 1, 1))])
    mul = t.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs[0].default_value = 0.85
    t.l(r.outputs[0], mul.inputs[6])
    t.l(r2.outputs[0], mul.inputs[7])
    t.l(mul.outputs[2], p.inputs["Base Color"])
    b = t.n("ShaderNodeBump", _Strength=0.9, _Distance=0.06)
    h = t.math("ADD", n1.outputs[0], t.math("MULTIPLY", n2.outputs[0], 0.6))
    t.l(h, b.inputs["Height"])
    t.l(b.outputs[0], p.inputs["Normal"])
    t.l(p.outputs[0], t.out.inputs[0])
    return m


def mat_emit(name, col, s=1.0):
    m = D.materials.new(name)
    t = NT(m)
    e = t.n("ShaderNodeEmission", _Strength=s)
    e.inputs[0].default_value = (*col, 1)
    t.l(e.outputs[0], t.out.inputs[0])
    return m


# ---------------------------------------------------------------- meshes
def mesh_obj(name, verts, faces, mat=None, smooth=True, parent=None):
    me = D.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if mat:
        me.materials.append(mat)
    o = D.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def fast_mesh(me, verts, faces):
    """Replace geometry of mesh `me` with numpy triangles, keeps materials."""
    me.clear_geometry()
    nv, nf = len(verts), len(faces)
    me.vertices.add(nv)
    me.vertices.foreach_set("co", np.asarray(verts, np.float32).ravel())
    me.loops.add(nf * 3)
    me.loops.foreach_set("vertex_index", np.asarray(faces, np.int32).ravel())
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(0, nf * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(nf, bool))
    me.update(calc_edges=True)


def splinter(mat, length=6.0, rad=0.62, seed=4):
    """Hero splinter along +X: tip at +length/2, torn end at -length/2. Same mesh for every shot."""
    rng = np.random.default_rng(seed)
    nu, nv = 260, 96
    ang = np.linspace(0, 2 * np.pi, nv, endpoint=False)
    # long fibre ridges: constant along the length, slightly drifting
    ridges = sum(a * np.sin(k * ang + ph) for k, a, ph in
                 zip([2, 3, 5, 8, 13, 21, 29], [.10, .11, .09, .07, .05, .035, .03], rng.uniform(0, 6.28, 7)))
    steps = np.repeat(rng.uniform(-.13, .13, nv // 6), 6)  # flat split facets
    torn = np.interp(np.arange(nv), np.arange(0, nv + 8, 8), rng.uniform(0, 1, nv // 8 + 1)) * 0.55 \
        + rng.uniform(0, .16, nv)
    V = []
    for i in range(nu):
        u = i / (nu - 1)
        x0 = -length / 2 + u * length
        # profile: nearly constant body, then long taper with a shoulder
        body = 1 - 0.16 * (1 - u) ** 2
        taper = 1.0 if u < 0.42 else max(0.0, 1 - ((u - 0.42) / 0.58)) ** 0.86
        r = rad * body * taper + 0.004
        drift = 0.35 * math.sin(u * 3.1 + 0.7)
        rr = r * (1 + np.roll(ridges, int(drift * 6)) * (0.9 + 0.3 * math.sin(9 * u)) + steps * (0.6 + .4 * math.sin(5 * u + 1)))
        nzl = np.array([mnoise.noise(Vector((x0 * 1.6, math.cos(a) * 1.5, math.sin(a) * 1.5))) for a in ang])
        rr = rr * (1 + 0.14 * nzl)
        k = max(0, 1 - u / 0.16)  # torn end
        x = x0 + torn * k * 1.35
        cy = 0.05 * math.sin(u * 5) ; cz = 0.07 * math.sin(u * 3.3 + 1)
        V.append(np.stack([x, cy + rr * np.cos(ang) * 0.72, cz + rr * np.sin(ang)], 1))
    V = np.concatenate(V)
    F = []
    for i in range(nu - 1):
        for j in range(nv):
            a, b = i * nv + j, i * nv + (j + 1) % nv
            F.append((a, b, b + nv, a + nv))
    c0 = len(V)
    V = np.vstack([V, [[-length / 2 + 0.62, 0, 0]], [[length / 2 + 0.03, 0, .02]]])
    for j in range(nv):
        F.append((c0, (j + 1) % nv, j))
        F.append((c0 + 1, (nu - 1) * nv + j, (nu - 1) * nv + (j + 1) % nv))
    o = mesh_obj("splinter", V, F, mat)
    # loose fibres
    cu = D.curves.new("fib", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.014
    cu.bevel_resolution = 1
    for k in range(60):
        u = rng.uniform(0.0, 0.9) ** 1.5
        a = rng.uniform(0, 6.28)
        r = rad * (1.0 if u < .42 else (1 - (u - .42) / .58))
        L = rng.uniform(.25, 1.0) * (1.25 if u < .15 else .6)
        d = -1 if u < 0.12 or rng.random() < .45 else 1
        lift = rng.uniform(.05, .32)
        p0 = np.array([-length / 2 + u * length + .25, .7 * r * math.cos(a), r * math.sin(a)])
        sp = cu.splines.new("POLY")
        sp.points.add(5)
        for q in range(6):
            s = q / 5
            rad2 = 1 + lift * s * s * (1.2 if r > .2 else 2.5)
            pt = (p0[0] + d * L * s, p0[1] * rad2, p0[2] * rad2 + .05 * math.sin(3 * s + k), 1)
            sp.points[q].co = pt
            sp.points[q].radius = 1 - .85 * s
    cu.materials.append(mat)
    fo = D.objects.new("fib", cu)
    bpy.context.collection.objects.link(fo)
    fo.parent = o
    return o


def rbc_mesh(mat):
    """Biconcave red blood cell, radius 1."""
    nr, na = 14, 28
    V, F = [], []
    prof = []
    for i in range(nr + 1):
        r = i / nr
        h = 0.5 * math.sqrt(max(0, 1 - r * r)) * (0.207 + 2.003 * r * r - 1.123 * r ** 4)
        prof.append((r, h))
    pts = [(r, h) for r, h in prof] + [(r, -h) for r, h in reversed(prof[:-1])]
    for r, h in pts:
        for j in range(na):
            a = 2 * math.pi * j / na
            V.append((r * math.cos(a), r * math.sin(a), h * 1.15))
    for i in range(len(pts) - 1):
        for j in range(na):
            a, b = i * na + j, i * na + (j + 1) % na
            F.append((a, a + na, b + na, b))
    me = D.meshes.new("rbc")
    me.from_pydata(V, [], F)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.materials.append(mat)
    return me


def capsule_mesh(name, mat, r=0.5, L=1.3, bend=0.12):
    V, F = [], []
    na, rings = 16, []
    for k in range(7):
        a = math.pi / 2 * k / 6
        rings.append((-L / 2 - r * math.cos(a), r * math.sin(a)))
    for k in range(1, 6):
        rings.append((-L / 2 + L * k / 6, r * (1 + .03 * math.sin(k * 2))))
    for k in range(7):
        a = math.pi / 2 * (1 - k / 6)
        rings.append((L / 2 + r * math.cos(a), r * math.sin(a)))
    for x, rr in rings:
        for j in range(na):
            t = 2 * math.pi * j / na
            V.append((x, rr * math.cos(t), rr * math.sin(t) + bend * x * x))
    for i in range(len(rings) - 1):
        for j in range(na):
            a, b = i * na + j, i * na + (j + 1) % na
            F.append((a, b, b + na, a + na))
    me = D.meshes.new(name)
    me.from_pydata(V, [], F)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.materials.append(mat)
    return me


def inst(me, name="i", parent=None):
    o = D.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def ico(name, mat, sub=4, r=1.0, disp=None):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    if disp:
        for v in bm.verts:
            v.co *= disp(v.co)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if mat:
        me.materials.append(mat)
    return me


# ---------------------------------------------------------------- organic SDF blobs (cells that change shape, pus)
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def sdf_sphere(P, c, r, scale=(1, 1, 1)):
    q = (P - np.asarray(c)) / np.asarray(scale)
    return (np.sqrt((q ** 2).sum(-1)) - r) * min(scale)


def sdf_capsule(P, a, b, ra, rb):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ba = b - a
    h = np.clip(((P - a) @ ba) / max(ba @ ba, 1e-9), 0, 1)
    return np.linalg.norm(P - a - h[..., None] * ba, axis=-1) - (ra * (1 - h) + rb * h)


def polygonize(f, lo, hi, res):
    """Sample f on a grid and extract the zero surface. Returns verts, tris."""
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    n = np.maximum(((hi - lo) / res).astype(int) + 1, 4)
    ax = [lo[i] + np.arange(n[i]) * res for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    v = f(P).astype(np.float32)
    if v.min() > 0 or v.max() < 0:
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    ve, fa, _, _ = marching_cubes(v, 0.0, spacing=(res,) * 3)
    return ve + lo, fa[:, ::-1]
