import bpy, math, sys, random
from mathutils import Vector

FPS = 12
SHOT = 48  # frames per shot (4 s)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
LIGHT = Vector((-0.45, -0.75, 0.5)).normalized()
MATS = {}


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]


def toon(h, flat=False):
    key = (h, flat)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(h)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputMaterial')
    em = t.nodes.new('ShaderNodeEmission')
    t.links.new(em.outputs[0], out.inputs[0])
    base = srgb(h)
    if flat:
        em.inputs[0].default_value = (*base, 1)
    else:
        geo = t.nodes.new('ShaderNodeNewGeometry')
        dot = t.nodes.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        dot.inputs[1].default_value = LIGHT
        t.links.new(geo.outputs['Normal'], dot.inputs[0])
        ramp = t.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.interpolation = 'CONSTANT'
        e = ramp.color_ramp.elements
        e[0].position = 0.0
        e[0].color = (base[0] * .5, base[1] * .48, base[2] * .62, 1)
        e[1].position = 0.12
        e[1].color = (*base, 1)
        t.links.new(dot.outputs['Value'], ramp.inputs[0])
        t.links.new(ramp.outputs[0], em.inputs[0])
    MATS[key] = m
    return m


def outline_mat():
    if 'ol' in MATS:
        return MATS['ol']
    m = bpy.data.materials.new('ol')
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputMaterial')
    mix = t.nodes.new('ShaderNodeMixShader')
    geo = t.nodes.new('ShaderNodeNewGeometry')
    tr = t.nodes.new('ShaderNodeBsdfTransparent')
    em = t.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*srgb('1b1233'), 1)
    t.links.new(geo.outputs['Backfacing'], mix.inputs[0])
    t.links.new(em.outputs[0], mix.inputs[1])
    t.links.new(tr.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])
    MATS['ol'] = m
    return m


def finish(o, name, color, parent, line, flat, smooth=True):
    o.name = name
    o.data.materials.append(toon(color, flat))
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if line:
        o.data.materials.append(outline_mat())
        s = o.modifiers.new('ol', 'SOLIDIFY')
        s.thickness = line
        s.offset = 1
        s.use_flip_normals = True
        s.material_offset = 1
    o.visible_shadow = False
    if parent:
        o.parent = parent
    return o


def ball(loc, scale, color, parent=None, line=.025, flat=False, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc, rotation=rot)
    o = bpy.context.object
    o.data.transform(__import__('mathutils').Matrix.Diagonal((*scale, 1)))
    return finish(o, 'b', color, parent, line, flat)


def box(loc, size, color, parent=None, line=.025, bevel=.04, rot=(0, 0, 0), flat=False):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.data.transform(__import__('mathutils').Matrix.Diagonal((size[0] / 2, size[1] / 2, size[2] / 2, 1)))
    if bevel:
        b = o.modifiers.new('bv', 'BEVEL')
        b.width = bevel
        b.segments = 3
    return finish(o, 'x', color, parent, line, flat, smooth=False)


def limb(a, b, r, color, parent=None, line=.022):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2, vertices=20)
    o = bpy.context.object
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    finish(o, 'l', color, parent, line, False)
    ball(b, (r, r, r), color, parent, line)
    return o


def stroke(pts, r, color='1b1233', parent=None):
    cu = bpy.data.curves.new('s', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new('s', cu)
    o.data.materials.append(toon(color, True))
    sc.collection.objects.link(o)
    o.parent = parent
    return o


def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new('e', None)
    sc.collection.objects.link(o)
    o.location = loc
    o.parent = parent
    return o


def key(o, path, frame, value):
    setattr(o, path, value)
    o.keyframe_insert(path, frame=frame)


def visible(o, f0, f1):
    for c in [o, *o.children_recursive]:
        for f, v in ((1, f0 > 1), (f0, False), (f1 + 1, True)):
            if f >= 1:
                c.hide_render = v
                c.keyframe_insert('hide_render', frame=f)


# ---------- Appu: an original boy with curly hair and a mustard shirt ----------
def appu(origin, mood):
    root = empty(origin)
    skin, shirt, hair = 'c98a5e', 'f2b01e', '241a2e'
    ball((0, 0, .62), (.36, .27, .46), shirt, root)
    box((0, -.27, .66), (.04, .02, .5), 'fff3c4', root, line=0, bevel=0)
    for s in (-1, 1):
        limb((s * .16, 0, .35), (s * .2, 0, -.15), .11, '2f5d8a', root)
    head = empty((0, 0, 1.45), root)
    ball((0, 0, 0), (.47, .43, .45), skin, head)
    for s in (-1, 1):
        ball((s * .47, .02, -.03), (.08, .06, .11), skin, head)
    random.seed(3)
    ball((0, .08, .17), (.49, .42, .37), hair, head)
    for i in range(34):
        a = random.uniform(-math.pi, math.pi)
        rr = random.uniform(0, .42)
        x, y = rr * math.cos(a), rr * math.sin(a) * .8
        z = .46 - rr * rr * .9
        if y < -.2:
            z = max(z, .36)
        ball((x, y, z), (.12, .12, .11), hair, head, line=.018)
    wide = mood == 'shock'
    for s in (-1, 1):
        ex = s * .165
        ball((ex, -.40, 0), (.095, .04, .12 if wide else .09), 'ffffff', head, line=.012)
        ball((ex, -.445, -.005), (.042 if wide else .05, .02, .048 if wide else .062), '1b1233', head, line=0, flat=True)
        ball((ex - .015, -.468, .025), (.014, .008, .014), 'ffffff', head, line=0, flat=True)
        if mood == 'annoyed':
            ball((ex, -.43, .065), (.11, .045, .05), skin, head, line=0)
            stroke([(ex - .1, -.475, .045), (ex + .1, -.475, .045)], .012, parent=head)
            stroke([(s * .28, -.40, .19), (s * .07, -.44, .13)], .022, parent=head)
        elif wide:
            stroke([(s * .27, -.39, .22), (ex, -.43, .27), (s * .07, -.43, .24)], .02, parent=head)
        else:
            stroke([(s * .26, -.40, .15), (ex, -.44, .18), (s * .08, -.44, .16)], .02, parent=head)
    ball((0, -.43, -.1), (.045, .045, .04), 'bd7c52', head, line=0)
    if wide:
        ball((0, -.405, -.24), (.085, .035, .11), '4a1030', head, line=.012)
    elif mood == 'annoyed':
        stroke([(-.11, -.415, -.25), (0, -.43, -.22), (.11, -.415, -.25)], .017, parent=head)
    else:
        stroke([(-.12, -.41, -.2), (0, -.425, -.25), (.12, -.41, -.2)], .017, parent=head)
    hands_up = wide
    for s in (-1, 1):
        if hands_up:
            el, hand = (s * .55, -.1, .62), (s * .48, -.3, 1.08)
        else:
            el, hand = (s * .5, -.02, .55), (s * .46, -.08, .22)
        limb((s * .29, 0, .88), el, .09, shirt, root)
        limb(el, hand, .07, skin, root)
        ball(hand, (.1, .09, .1), skin, root)
    return root, head


# ---------- the dog ----------
def dog(origin, f0, f1):
    root = empty(origin)
    fur, light = 'b9652f', 'f1d2a8'
    ball((.05, .25, .42), (.34, .52, .33), fur, root)
    ball((0, -.1, .45), (.22, .2, .24), light, root)
    for x in (-.2, .2):
        for y in (-.05, .55):
            limb((x, y, .35), (x, y - .03, .06), .085, fur, root)
            ball((x, y - .08, .06), (.11, .14, .07), light, root)
    stroke([(.1, .72, .55), (.2, .95, .75), (.15, 1.0, 1.0)], .06, fur, root)
    head = empty((0, -.18, .98), root)
    ball((0, 0, 0), (.36, .32, .33), fur, head)
    ball((0, -.29, -.09), (.19, .17, .14), light, head)
    ball((0, -.45, -.03), (.075, .05, .055), '1b1233', head, line=0)
    for s in (-1, 1):
        ball((s * .34, .02, .02), (.1, .12, .25), '6e3418', head, rot=(0, -s * .45, 0))
        ball((s * .13, -.295, .07), (.06, .03, .075), '1b1233', head, line=0, flat=True)
        ball((s * .12, -.325, .1), (.018, .01, .018), 'ffffff', head, line=0, flat=True)
        stroke([(s * .21, -.27, .18), (s * .07, -.31, .21)], .016, parent=head)
    jaw = empty((0, -.3, -.19), head)
    ball((0, -.03, -.02), (.14, .13, .05), light, jaw, line=.015)
    mouth = ball((0, -.34, -.19), (.1, .05, .05), '4a1030', head, line=0)
    n = 0
    for f in range(f0, f1 + 1, 3):
        op = n % 2 == 0
        key(jaw, 'location', f, (0, -.3, -.27 if op else -.19))
        key(head, 'rotation_euler', f, (-.18 if op else .04, 0, 0))
        n += 1
    return root


# ---------- the stranger ----------
def stranger(origin):
    root = empty(origin)
    ball((0, 0, .55), (.45, .25, .6), '2b2346', root)
    head = empty((0, 0, 1.3), root)
    ball((0, 0, 0), (.37, .33, .37), '3a2f5c', head)
    ball((0, -.27, -.02), (.27, .09, .22), 'b07a58', head)
    box((0, -.355, .04), (.52, .05, .15), '14101f', head)
    for s in (-1, 1):
        ball((s * .11, -.385, .04), (.06, .02, .035), 'ffffff', head, line=0, flat=True)
        ball((s * .11, -.405, .04), (.025, .01, .025), '14101f', head, line=0, flat=True)
        ball((s * .27, -.3, .42), (.11, .09, .1), 'b07a58', root)
    return root, head


# ---------- places ----------
def bedroom(x):
    items = empty((x, 0, 0))
    box((0, 1.6, 1.8), (9, .2, 5), '5b5fa8', items, bevel=0, line=0)
    box((0, 0, -.35), (9, 5, .2), '4a3560', items, bevel=0, line=0)
    box((1.35, 1.45, 1.85), (1.7, .08, 1.6), '14204a', items, line=.04)
    ball((1.75, 1.38, 2.25), (.2, .02, .2), 'fff2b0', items, line=0, flat=True)
    for px, pz in ((.8, 2.3), (1.0, 1.5), (1.9, 1.35), (1.3, 1.9)):
        ball((px, 1.38, pz), (.022, .01, .022), 'ffffff', items, line=0, flat=True)
    for dx in (-.88, 0, .88):
        box((1.35 + dx, 1.34, 1.85), (.09, .08, 1.7), 'd99b5b', items)
    for dz in (-.83, .83):
        box((1.35, 1.34, 1.85 + dz), (1.9, .08, .1), 'd99b5b', items)
    box((-1.6, 1.3, 1.9), (.75, .06, .95), 'ff8a5c', items)
    ball((-1.6, 1.24, 1.95), (.22, .02, .22), 'ffe08a', items, line=0, flat=True)
    box((0, -.35, -.05), (3.2, 1.5, .5), 'e05a6d', items, bevel=.18)
    box((-1.2, .15, .35), (.8, .5, .3), 'f7f0ff', items, bevel=.14)
    return items


def yard(x, y=0):
    items = empty((x, y, 0))
    box((0, 3.4, 2.5), (14, .2, 8), '1c2a63', items, bevel=0, line=0, flat=True)
    ball((-2.2, 3.25, 3.0), (.42, .02, .42), 'fff2b0', items, line=0, flat=True)
    random.seed(9)
    for _ in range(45):
        ball((random.uniform(-4, 4), 3.27, random.uniform(1.6, 4)), (.018, .01, .018), 'ffffff', items, line=0, flat=True)
    box((0, 0, -.15), (14, 8, .3), '3f5a4a', items, bevel=0, line=0)
    for row in range(4):
        for i in range(-10, 11):
            box((i * .55 + (row % 2) * .27, 1.5, .16 + row * .3), (.52, .3, .28), 'a9584a', items, line=.015)
    box((0, 1.5, 1.32), (12, .42, .12), 'c9c2d6', items)
    for tx in (-3.2, 3.1):
        limb((tx, 2.6, 0), (tx, 2.6, 2.4), .12, '4a2f22', items)
        for i in range(9):
            a = i * math.tau / 9
            stroke([(tx, 2.55, 2.45), (tx + .55 * math.cos(a), 2.55, 2.6 + .4 * math.sin(a)),
                    (tx + 1.0 * math.cos(a), 2.55, 2.4 + .65 * math.sin(a))], .07, '2e7d55', items)
    return items


S = [(1 + i * SHOT, (i + 1) * SHOT) for i in range(5)]

# shot 1: the yard at night, dog barking
yard(0)
dog((-.3, .1, 0), *S[0])
# shot 2: annoyed Appu in bed
bedroom(20)
r2, h2 = appu((20, -.1, .15), 'annoyed')
# shot 3: close on the dog
yard(40)
dog((40, .1, 0), *S[2])
# shot 4: stranger rises behind the wall
yard(60)
r4, h4 = stranger((60.5, 2.0, -.6))
key(r4, 'location', S[3][0], (60.5, 2.0, -.6))
key(r4, 'location', S[3][0] + 22, (60.5, 2.0, .62))
for i, dx in enumerate((-.05, -.05, .08, .08, -.08)):
    key(h4, 'location', S[3][0] + 22 + i * 6, (dx, 0, 1.3))
# shot 5: shocked Appu
bedroom(80)
r5, h5 = appu((80, -.1, .15), 'shock')
for i in range(6):
    key(h5, 'location', S[4][0] + i * 2, (0, 0, 1.45 + (.09 if i % 2 else 0) * (1 - i / 6)))
for f in range(S[1][0], S[1][1] + 1, 6):
    key(h2, 'rotation_euler', f, (0, .05 * math.sin((f - S[1][0]) / 9), .12 * math.sin((f - S[1][0]) / 14)))

CAMS = [  # start position, end position, target start, target end, lens
    ((1.6, -6.2, 2.3), (.9, -5.0, 1.8), (0, .5, 1.0), (-.2, .3, .9), 45),
    ((19.3, -5.6, 1.7), (19.7, -4.4, 1.6), (20.1, 0, 1.3), (20, 0, 1.4), 55),
    ((41.0, -3.4, 1.0), (40.5, -2.6, 1.05), (40, -.1, 1.0), (40, -.1, 1.0), 55),
    ((59.2, -5.6, 1.9), (60.0, -4.3, 1.8), (60.3, 1.5, 1.4), (60.5, 1.8, 1.75), 55),
    ((80, -4.6, 1.5), (80, -3.2, 1.55), (80, 0, 1.4), (80, 0, 1.55), 55),
]
for i, (p0, p1, t0, t1, lens) in enumerate(CAMS):
    cam = bpy.data.cameras.new(f'c{i}')
    cam.lens = lens
    co = bpy.data.objects.new(f'c{i}', cam)
    sc.collection.objects.link(co)
    tgt = empty(t0)
    tr = co.constraints.new('TRACK_TO')
    tr.target = tgt
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'
    key(co, 'location', S[i][0], p0)
    key(co, 'location', S[i][1], p1)
    key(tgt, 'location', S[i][0], t0)
    key(tgt, 'location', S[i][1], t1)
    mk = sc.timeline_markers.new(f'm{i}', frame=S[i][0])
    mk.camera = co
    if i == 0:
        sc.camera = co

sc.render.engine = 'CYCLES'
sc.cycles.samples = 8
sc.cycles.use_denoising = False
sc.cycles.transparent_max_bounces = 64
sc.cycles.filter_width = 1.2
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.frame_start, sc.frame_end = 1, S[-1][1]

args = sys.argv[1:]
import os
os.makedirs('out', exist_ok=True)
frames = [int(a) for a in args] or range(1, S[-1][1] + 1)
for f in frames:
    sc.frame_set(f)
    for m in sc.timeline_markers:
        if m.frame <= f:
            sc.camera = m.camera
    sc.render.filepath = os.path.abspath(f'out/{f:04d}.png')
    bpy.ops.render.render(write_still=True)
