"""3D styles from the Blender scene.  python styles3d.py {real|gbuf|clay|lowpoly} out"""
import os, sys
MODE, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
sys.argv = ['x']
here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(here, '../realistic/scene3d.py')).read().split('# ------------------------------------------------------------------ render')[0])
scene.frame_set(57)   # rendering re-runs the frame handler, so set the frame rather than the pose
WORLD = ('road', 'verge', 'edge', 'dash', 'post', 'cap', 'rope', 'tuft', 'pebble', 'sea', 'head1', 'head2', 'isle', 'lighthouse', 'gallery', 'lantern', 'dome')
base = lambda o: o.name.split('.')[0]
FEATHER = ('breast', 'neck', 'headf', 'crest', 'wingcov', 'thighf')
for o in bpy.data.objects: o.pass_index = 0 if base(o).startswith(WORLD) else 1

def recolor(fn):
    for m in bpy.data.materials:
        b = m.node_tree.nodes['Principled BSDF']
        ramp = [n for n in m.node_tree.nodes if n.type == 'VALTORGB']
        c = [sum(e.color[i] for e in ramp[0].color_ramp.elements) / 2 for i in range(3)] if ramp else list(b.inputs['Base Color'].default_value)[:3]
        for s in ('Base Color', 'Normal'):
            for l in list(b.inputs[s].links): m.node_tree.links.remove(l)
        fn(m, b, c)
def sky(bottom, top, strength):
    cr.elements[0].color = (*bottom, 1)
    while len(cr.elements) > 2: cr.elements.remove(cr.elements[-2])
    cr.elements[1].position, cr.elements[1].color = .45, (*top, 1)
    nt.links.remove(bg.inputs['Color'].links[0]); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
def hide(pred):
    for o in bpy.data.objects:
        if pred(base(o)): o.hide_render = True
bright = {'white': 0}
PAL = {'down': (.86, .82, .76), 'flight': (.05, .05, .08), 'flight2': (.05, .05, .08), 'feather0': (.88, .85, .80), 'feather1': (.80, .78, .76), 'feather2': (.88, .84, .78),
       'bill': (.95, .45, .04), 'pouch': (.95, .33, .05), 'leg': (.95, .30, .03), 'facepatch': (.95, .62, .15), 'paint': (.02, .42, .38), 'chrome': (.55, .58, .62), 'steel': (.25, .26, .3),
       'rubber': (.03, .03, .04), 'sidewall': (.75, .6, .4), 'wicker': (.60, .32, .11), 'scarf': (.75, .03, .04), 'asphalt': (.17, .16, .20), 'sand': (.80, .56, .30), 'sea': (.03, .28, .46),
       'hill': (.16, .36, .17), 'iris': (.95, .93, .88), 'fishside': (.45, .60, .72), 'fishback': (.08, .22, .36), 'fin': (.10, .26, .40), 'wood': (.36, .19, .09), 'grass_a': (.12, .38, .07), 'roadpaint': (.9, .8, .5)}

if MODE == 'clay':
    def clay(m, b, c):
        c = PAL.get(m.name, c)
        n, L = m.node_tree.nodes.new, m.node_tree.links.new
        b.inputs['Base Color'].default_value = (*c, 1)
        for k, v in (('Metallic', 0), ('Roughness', .52), ('Coat Weight', 0), ('Subsurface Weight', .12), ('Subsurface Scale', .01), ('Alpha', 1), ('Emission Strength', 0), ('Sheen Weight', 0)): b.inputs[k].default_value = v
        tc_ = n('ShaderNodeTexCoord'); prev = None
        for kind, sc, dist in (('N', 9, .035), ('N', 34, .009), ('W', 55, .0009)):   # thumb dents, lumps, fingerprints
            x = n('ShaderNodeTexNoise' if kind == 'N' else 'ShaderNodeTexWave'); x.inputs['Scale'].default_value = sc
            if kind == 'W': x.inputs['Distortion'].default_value = 9
            L(tc_.outputs['Object'], x.inputs['Vector'])
            bp = n('ShaderNodeBump'); bp.inputs['Distance'].default_value = dist; bp.inputs['Strength'].default_value = .8
            L(x.outputs['Fac'], bp.inputs['Height'])
            if prev: L(prev.outputs[0], bp.inputs['Normal'])
            prev = bp
        L(prev.outputs[0], b.inputs['Normal'])
    recolor(clay)
    hide(lambda n: n.startswith(FEATHER + ('tuft', 'pebble', 'nostril', 'weave.')) and not n.startswith('head1'))
    for o in bpy.data.objects:
        if base(o) == 'quills':
            m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .016; m.offset = 0
            m = o.modifiers.new('b', 'BEVEL'); m.width = .006; m.segments = 3
        if base(o) == 'iris': o.scale = (1.9,) * 3
        if base(o) == 'pupil': o.scale = (1.7, 1.2, 1.7); o.location.y *= 1.19
        if base(o) == 'spoke': o.scale = (1, 1, 1)
    g = np.random.default_rng(5)
    blob = sphere('bush', (0, 0, -10), .2, bpy.data.materials['grass_a'])
    for i in range(46):
        k = g.uniform(.5, 1.25); instance(blob, (g.uniform(-9, 4), g.uniform(2.1, 3.6), .02), (0, 0, g.uniform(0, 6)), (k * 1.2, k, k * g.uniform(.7, 1.2)))
    cl = mat('cloudclay', (.92, .90, .88), .6)
    puff = sphere('puff', (0, 0, -30), 1, cl)
    for x, z in ((-29, 8.6), (-52, 7.4), (-13, 7.2)):
        for dx, dz, k in ((-4, 0, 2.2), (-1, 1.3, 3), (2.4, .5, 2.5), (5, -.2, 1.8)): instance(puff, (x + dx * .55, 78, z + dz * .55), (0, 0, 0), (k * .55, k * .35, k * .55))
    sky((.50, .82, 1.0), (.16, .48, .95), 1.15)
elif MODE == 'lowpoly':
    def flat(m, b, c):
        c = PAL.get(m.name, c)
        b.inputs['Base Color'].default_value = (*c, 1)
        for k, v in (('Metallic', 0), ('Roughness', .8), ('Coat Weight', 0), ('Subsurface Weight', 0), ('Alpha', 1), ('Emission Strength', 0), ('Sheen Weight', 0)): b.inputs[k].default_value = v
    recolor(flat)
    hide(lambda n: n.startswith(FEATHER + ('tuft', 'nostril', 'lash', 'sea', 'weave', 'stake', 'culmen')))
    ratio = {'skin': .035, 'wing': .06, 'thigh': .10, 'shank': .10, 'pouch': .06, 'bill': .06, 'head1': .10, 'head2': .08, 'isle': .1, 'herob': .07, 'stow1b': .07, 'stow2b': .07, 'tyre': .12, 'sidewall': .3, 'fender': .15,
             'scarftail': .15, 'scarfwrap': .10, 'knot': .1, 'ramus': .2, 'toe': .2, 'frame': .5, 'saddle': .1, 'bell': .15, 'tailf': .25, 'post': .3, 'cap': .15, 'lighthouse': .3, 'pebble': .3}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        o.data.polygons.foreach_set('use_smooth', np.zeros(len(o.data.polygons), bool)); o.data.update()
        if base(o) in ratio:
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio[base(o)]
        if base(o) == 'iris': o.scale = (1.5,) * 3
        if base(o) == 'pupil': o.scale = (1.5, 1.2, 1.5); o.location.y *= 1.1
    w = bpy.data.materials['wicker']
    mesh_obj('lpbasket', [BASKET + V(x * k, y * k, z) for z, k in ((-.09, .8), (.09, 1.05)) for x, y in ((-.12, -.15), (.12, -.15), (.12, .15), (-.12, .15))],
             [[0, 3, 2, 1], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], w, False)
    g = np.random.default_rng(2)
    nx, ny = 70, 26
    v = [(x + g.uniform(-1, 1) * (1 + y * .02), y + g.uniform(-.3, .3) * (1 + y * .05), -2 + g.uniform(-.13, .13) * (1 + y * .008)) for y in np.geomspace(7, 700, ny) for x in np.linspace(-1.1, .55, nx) * (30 + y)]
    f = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; f += [[a, a + 1, a + nx], [a + 1, a + nx + 1, a + nx]]
    mesh_obj('lpsea', v, f, bpy.data.materials['sea'], False)
    def cone(x, y, z, r, h, m, n=6):
        a = np.linspace(0, TAU, n, endpoint=False) + g.uniform(0, 6)
        mesh_obj('cone', [(x + math.cos(q) * r, y + math.sin(q) * r, z) for q in a] + [(x, y, z + h)], [[i, (i + 1) % n, n] for i in range(n)], m, False)
    leaf = [mat('l1', (.10, .36, .12), .8), mat('l2', (.20, .46, .10), .8)]
    for i in range(34):
        x, y, k = g.uniform(-9, 3), g.uniform(2.2, 3.8), g.uniform(.6, 1.3)
        for q in range(3): cone(x, y, q * .13 * k, (.2 - q * .045) * k, .26 * k, leaf[i % 2])
    cl = mat('cl', (.95, .93, .92), .9)
    for x, z, k in ((-29, 8.8, .55), (-52, 7.6, .6), (-13, 7.4, .5)):
        for dx, r in ((-4, 2), (-1, 3), (2.5, 2.3)):
            o = sphere('lpcloud', (x + dx * k, 78, z), r * k, cl, scale=(1.3, .7, .75), seg_=8)
            o.data.polygons.foreach_set('use_smooth', np.zeros(len(o.data.polygons), bool))
    sky((1.0, .66, .42), (.25, .55, 1.0), 1.2)

r = scene.render; r.engine = 'CYCLES'; c = scene.cycles
r.resolution_x, r.resolution_y = 1920, 1080
c.samples = 32 if MODE != 'gbuf' else 24
c.use_denoising = True; c.max_bounces = 5
scene.view_settings.view_transform = 'AgX' if MODE == 'real' else 'Standard'
if MODE == 'real': scene.view_settings.look = 'AgX - Medium High Contrast'
cam.dof.aperture_fstop = {'real': 2.0, 'clay': 2.8}.get(MODE, 100)
if MODE in ('clay', 'lowpoly'): scene.view_settings.exposure = -.55
if MODE == 'gbuf':
    vl = scene.view_layers[0]
    vl.use_pass_normal = vl.use_pass_z = vl.use_pass_diffuse_color = vl.use_pass_object_index = True
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
    r.use_motion_blur = False
r.filepath = OUT
bpy.ops.render.render(write_still=True)
