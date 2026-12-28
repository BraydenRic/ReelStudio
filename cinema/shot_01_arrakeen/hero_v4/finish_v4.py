"""
Shot 01 V4 Razor-Sharp IMAX 65mm Film Finish (Zero Softness!).
CRITICAL V4 FIXES vs V3:
  - soften = 0.0 (kills V3's 1.0px full-frame Gaussian blur!)
  - NO Lensdist bilinear resampling (kills V3's full-frame subpixel blur!)
  - High-threshold subtle Bloom (2.4+) & delicate Kodak halation (2.6+) so highlights breathe
    cinematically without turning midtone stonework into mush.
"""
from __future__ import annotations

import bpy


def _sock(socks, name: str, typ: str | None = None):
    for s in socks:
        if s.name == name and s.enabled and (typ is None or s.type == typ):
            return s
    raise KeyError(f"{name}/{typ} not found")


def _mix(t, f, a, b, blend: str = "MIX"):
    x = t.nodes.new("ShaderNodeMix")
    x.data_type = "RGBA"
    x.blend_type = blend
    x.clamp_factor = True
    for n, ty, v in (("Factor", "VALUE", f), ("A", "RGBA", a), ("B", "RGBA", b)):
        k = _sock(x.inputs, n, ty)
        if isinstance(v, bpy.types.NodeSocket):
            t.links.new(v, k)
        else:
            k.default_value = v
    return _sock(x.outputs, "Result", "RGBA")


def _glare(t, img, **kw):
    n = t.nodes.new("CompositorNodeGlare")
    t.links.new(img, n.inputs["Image"])
    for k, v in kw.items():
        n.inputs[k.replace("_", " ")].default_value = v
    return n.outputs["Image"]


def _math(t, op: str, a, b=None):
    n = t.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, bpy.types.NodeSocket):
            t.links.new(v, n.inputs[i])
        elif v is not None:
            n.inputs[i].default_value = v
    return n.outputs[0]


def film_finish(
    t,
    img,
    halation: float = 0.045,
    veil: float = 0.022,
    vignette: float = 0.16,
    region: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0),
):
    cur = img
    if veil > 0.0:
        cur = _glare(
            t, cur,
            Type="Bloom", Quality="High",
            Threshold=2.4, Smoothness=0.45, Strength=veil, Size=0.72,
            Tint=(1.0, 0.92, 0.78, 1.0),
        )
    if halation > 0.0:
        cur = _glare(
            t, cur,
            Type="Fog Glow", Quality="High",
            Threshold=2.6, Smoothness=0.35, Strength=halation, Size=0.38,
            Tint=(1.0, 0.30, 0.09, 1.0),
        )
    if vignette > 0.0:
        ic = t.nodes.new("CompositorNodeImageCoordinates")
        t.links.new(img, ic.inputs[0])
        sp = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(ic.outputs["Normalized"], sp.inputs[0])
        x, y = [
            _math(t, "ADD", _math(t, "MULTIPLY", sp.outputs[i], region[i + 2] - region[i]), region[i] - 0.5)
            for i in (0, 1)
        ]
        r2 = _math(t, "ADD", _math(t, "MULTIPLY", _math(t, "MULTIPLY", x, x), 0.9), _math(t, "MULTIPLY", _math(t, "MULTIPLY", y, y), 1.5))
        k = _math(t, "SUBTRACT", 1.0, _math(t, "MULTIPLY", r2, vignette * 1.4))
        cc = t.nodes.new("CompositorNodeCombineColor")
        for i in range(3):
            t.links.new(k, cc.inputs[i])
        cur = _mix(t, 1.0, cur, cc.outputs[0], "MULTIPLY")
    # ZERO soften blur, ZERO Lensdist bilinear resampling -> 100% crisp native 4K pixel clarity!
    return cur


def install(s: bpy.types.Scene, **kw):
    t = bpy.data.node_groups.new("V4_IMAX_Finish", "CompositorNodeTree")
    t.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    s.compositing_node_group = t
    rl = t.nodes.new("CompositorNodeRLayers")
    out = t.nodes.new("NodeGroupOutput")
    t.links.new(film_finish(t, rl.outputs["Image"], **kw), out.inputs[0])
    s.render.use_compositing = True
    return t
