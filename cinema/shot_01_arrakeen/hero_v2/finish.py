"""Film finish in scene-linear light, ahead of AgX. Also callable by the render driver: finish.film_finish(tree, image_socket) -> socket."""
import bpy
from mats import S

def _mix(t, f, a, b, blend='MIX'):
    x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = blend; x.clamp_factor = True
    for n, ty, v in (('Factor', 'VALUE', f), ('A', 'RGBA', a), ('B', 'RGBA', b)):
        k = S(x.inputs, n, ty)
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, k)
        else: k.default_value = v
    return S(x.outputs, 'Result', 'RGBA')

def _glare(t, img, **kw):
    n = t.nodes.new('CompositorNodeGlare'); t.links.new(img, n.inputs['Image'])
    for k, v in kw.items(): n.inputs[k.replace('_', ' ')].default_value = v
    return n.outputs['Image']

def _math(t, op, a, b=None):
    n = t.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[i])
        elif v is not None: n.inputs[i].default_value = v
    return n.outputs[0]

def film_finish(t, img, halation=.10, veil=.055, vignette=.30, soften=.18, region=(0, 0, 1, 1)):
    """region = the part of the full frame being rendered (x0, y0, x1, y1), so a crop gets the vignette it would have in the whole picture."""
    cur = _glare(t, img, Type='Bloom', Quality='High', Threshold=0.9, Smoothness=.5, Strength=veil, Size=.85, Tint=(1, .90, .76, 1))              # veiling glare: haze scattered inside the glass
    cur = _glare(t, cur, Type='Fog Glow', Quality='Medium', Threshold=1.5, Smoothness=.35, Strength=halation, Size=.42, Tint=(1, .27, .07, 1))    # halation: red light bouncing off the film base
    if soften:                                                                                                                                   # lens MTF: CG is pixel-sharp, 65 mm glass at f/5 is not
        b = t.nodes.new('CompositorNodeBlur'); b.inputs['Size'].default_value = (1.0, 1.0) if len(b.inputs['Size'].default_value) == 2 else (1.0, 1.0, 0); t.links.new(cur, b.inputs['Image']); cur = _mix(t, soften, cur, b.outputs[0])
    if vignette:
        ic = t.nodes.new('CompositorNodeImageCoordinates'); t.links.new(img, ic.inputs[0]); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(ic.outputs['Normalized'], sp.inputs[0]); x, y = [_math(t, 'ADD', _math(t, 'MULTIPLY', sp.outputs[i], region[i + 2] - region[i]), region[i] - .5) for i in (0, 1)]
        r2 = _math(t, 'ADD', _math(t, 'MULTIPLY', _math(t, 'MULTIPLY', x, x), .9), _math(t, 'MULTIPLY', _math(t, 'MULTIPLY', y, y), 1.6)); k = _math(t, 'SUBTRACT', 1.0, _math(t, 'MULTIPLY', r2, vignette * 1.5)); cc = t.nodes.new('CompositorNodeCombineColor')
        for i in range(3): t.links.new(k, cc.inputs[i])
        cur = _mix(t, 1.0, cur, cc.outputs[0], 'MULTIPLY')
    if tuple(region) != (0, 0, 1, 1): return cur                                                                                                 # barrel distortion is centred on the lens axis; on a crop it would bend the wrong pixels
    ld = t.nodes.new('CompositorNodeLensdist'); ld.inputs['Distortion'].default_value = -.004; ld.inputs['Dispersion'].default_value = .0025; ld.inputs['Fit'].default_value = True; t.links.new(cur, ld.inputs['Image']); return ld.outputs[0]

def install(s, **kw):
    t = bpy.data.node_groups.new('V2_FilmFinish', 'CompositorNodeTree'); t.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor'); s.compositing_node_group = t; rl = t.nodes.new('CompositorNodeRLayers'); out = t.nodes.new('NodeGroupOutput'); t.links.new(film_finish(t, rl.outputs['Image'], **kw), out.inputs[0]); s.render.use_compositing = True; return t
