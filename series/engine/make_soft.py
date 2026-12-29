# Build ep1/film_soft.py: the same film with the lit, textured look.
s = open('ep1/film.py').read()
i = s.index('def joint(loc, parent):')
s = s[:i] + "exec(open(os.path.join(HERE, 'softstyle.py')).read())\n\n\n" + s[i:]
j = s.rindex("sc.render.engine = 'CYCLES'\n")
k = s.index("index = [(bi, f)", j)
cfg = s[j:k]
for a, b in (('sc.cycles.use_denoising = False', 'sc.cycles.use_denoising = True'), ('sc.cycles.max_bounces = 2', 'sc.cycles.max_bounces = 3'),
             ('sc.render.resolution_x, sc.render.resolution_y = 1280, 720', 'sc.render.resolution_x, sc.render.resolution_y = 960, 540')):
    assert a in cfg, a
    cfg = cfg.replace(a, b)
cfg += "sun = bpy.data.lights.new('sun', 'SUN')\nsun.angle = .12\nso = bpy.data.objects.new('sun', sun)\nsc.collection.objects.link(so)\nso.rotation_euler = (math.radians(48), 0, math.radians(-32))\n"
s = s[:j] + cfg + s[k:]
a = "    bg.inputs[0].default_value = (*srgb(SKY[sname]), 1)\n"
assert a in s
s = s.replace(a, a + """    dark = 'night' in b['fx'] or sname in ('dam_night', 'room_night', 'yard_night', 'doorstep', 'dining_night')
    bg.inputs[1].default_value = 1.15 if dark else .68
    so.data.energy = 1.8 if dark else 2.4
    so.data.color = (.6, .7, 1) if dark else (1, .92, .8)
""")
a = "    if beats[bi]['card'] or (os.path.exists(path) and not force):\n"
assert a in s
s = s.replace(a, a.replace('if beats', "_l = beats[bi]['line']\n    if _l is not None and _l != 48 and not force and not os.path.exists(os.path.join(HERE, '..', 'voice', f'{_l:03d}.wav')):\n        continue\n    if beats"))
open('ep1/film_soft.py', 'w').write(s)
