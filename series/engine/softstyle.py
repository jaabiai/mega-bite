# Lit, textured look: replaces the flat toon shading and outlines.
def toon(h, flat=False):
    key_ = (h, flat)
    if key_ in MATS:
        return MATS[key_]
    m = bpy.data.materials.new(h)
    m.use_nodes = True
    t = m.node_tree
    base = (*srgb(h), 1)
    if flat:
        t.nodes.clear()
        out = t.nodes.new('ShaderNodeOutputMaterial')
        em = t.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value = base
        t.links.new(em.outputs[0], out.inputs[0])
    else:
        bsdf = t.nodes['Principled BSDF']
        bsdf.inputs['Roughness'].default_value = .6
        tc = t.nodes.new('ShaderNodeNewGeometry')
        noise = t.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 7
        noise.inputs['Detail'].default_value = 5
        t.links.new(tc.outputs['Position'], noise.inputs['Vector'])
        mr = t.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = .35
        mr.inputs['From Max'].default_value = .65
        mr.inputs['To Min'].default_value = .82
        mr.inputs['To Max'].default_value = 1.12
        t.links.new(noise.outputs['Fac'], mr.inputs['Value'])
        mul = t.nodes.new('ShaderNodeVectorMath')
        mul.operation = 'SCALE'
        mul.inputs[0].default_value = base[:3]
        t.links.new(mr.outputs[0], mul.inputs['Scale'])
        t.links.new(mul.outputs[0], bsdf.inputs['Base Color'])
        bump = t.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .25
        bump.inputs['Distance'].default_value = .05
        t.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        t.links.new(bump.outputs[0], bsdf.inputs['Normal'])
    MATS[key_] = m
    return m


def finish(o, name, color, parent, line, flat, smooth=True):
    o.name = name
    o.data.materials.append(toon(color, flat))
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    o.visible_shadow = not flat
    if parent:
        o.parent = parent
    return o
