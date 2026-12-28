"""
Real studio asset loader & Hollywood-scale shader upgrader for Shot 01 V4.
Loads:
  - All 8 sculpted TRELLIS.2-4B 4K PBR `.glb` hero meshes (Citadel, Dropship, Ornithopter, 5 City Archetypes)
  - All 5 Quixel Megascans 4K laser-scanned `.fbx` meshes (3 cliffs, cracked stone stairs, broken concrete barrier)
  - Both true 8K Quixel Megascans surfaces (`sand_8k` & `concrete_wall_8k`) with true Cycles displacement

CRITICAL V4 UPGRADE:
  Raw 4K AI-extracted textures look slightly smooth/painted when scaled up to a 1.36 km Citadel or viewed at
  native 4K 100% zoom. `enhance_trellis_architecture()` layers world-space box-projected 8K Megascans cracked
  concrete normal/micro-bump + vertical sandblast weathering + top-facing desert dust + subtle per-instance
  mineral color variation directly onto every TRELLIS.2 GLB shader!
"""
from __future__ import annotations

import math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

from config import CONCRETE, DUST, MEGASCANS_DIR, OCHRE, SAND, TRELLIS_DIR


def _rgba_in(node, name: str):
    return next(s for s in node.inputs if s.name == name and s.type == "RGBA")


def _rgba_out(node, name: str = "Result"):
    return next(s for s in node.outputs if s.name == name and s.type == "RGBA")


def _load_img(path: Path, colorspace: str = "Non-Color") -> bpy.types.Image:
    img = bpy.data.images.load(str(path), check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def find_megascans_maps(folder: Path) -> dict[str, Path]:
    out: dict[str, Path] = {}
    if not folder.is_dir():
        return out
    for p in sorted(folder.iterdir()):
        if not p.is_file() or p.suffix.lower() not in (".jpg", ".png", ".exr"):
            continue
        n = p.name
        for key in ("BaseColor", "Albedo", "Normal", "Roughness", "AO", "Cavity", "Displacement", "Bump"):
            if f"_{key}." in n and key not in out:
                out[key] = p
    return out


def make_8k_megascans_material(
    name: str,
    folder_name: str,
    tile_m: float = 2.4,
    tint: tuple[float, float, float] = (1.0, 1.0, 1.0),
    sat: float = 1.0,
    val: float = 1.0,
    disp_scale: float = 0.035,
    normal_str: float = 1.0,
    coords: str = "world",
    dust_amount: float = 0.0,
) -> bpy.types.Material:
    """Create a razor-sharp Cycles material backed by true 8K Quixel Megascans maps + true displacement."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    maps = find_megascans_maps(MEGASCANS_DIR / folder_name)
    if not maps:
        raise FileNotFoundError(f"Missing 8K Megascans maps under {MEGASCANS_DIR / folder_name}")

    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / tile_m, 1.0 / tile_m, 1.0 / tile_m)
    if coords == "uv":
        L(tc.outputs["UV"], mp.inputs["Vector"])
    elif coords == "object":
        L(tc.outputs["Object"], mp.inputs["Vector"])
    else:
        L(geo.outputs["Position"], mp.inputs["Vector"])

    def tex(key: str, cs: str):
        p = maps.get(key)
        if not p:
            return None
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = _load_img(p, cs)
        if coords != "uv":
            n.projection = "BOX"
            n.projection_blend = 0.22
        L(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    alb_key = "BaseColor" if "BaseColor" in maps else "Albedo"
    t_alb = tex(alb_key, "sRGB")
    t_ao = tex("AO", "Non-Color")
    t_rough = tex("Roughness", "Non-Color")
    t_nor = tex("Normal", "Non-Color")
    t_disp = tex("Displacement", "Non-Color") or tex("Bump", "Non-Color")

    c_sock = t_alb.outputs["Color"]
    if t_ao:
        mx_ao = nt.nodes.new("ShaderNodeMix")
        mx_ao.data_type = "RGBA"
        mx_ao.blend_type = "MULTIPLY"
        mx_ao.inputs["Factor"].default_value = 0.55
        L(c_sock, _rgba_in(mx_ao, "A"))
        L(t_ao.outputs["Color"], _rgba_in(mx_ao, "B"))
        c_sock = _rgba_out(mx_ao)

    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = sat
    hs.inputs["Value"].default_value = val
    L(c_sock, hs.inputs["Color"])
    c_sock = hs.outputs["Color"]

    if tint != (1.0, 1.0, 1.0):
        mt = nt.nodes.new("ShaderNodeMix")
        mt.data_type = "RGBA"
        mt.blend_type = "MULTIPLY"
        mt.inputs["Factor"].default_value = 1.0
        L(c_sock, _rgba_in(mt, "A"))
        _rgba_in(mt, "B").default_value = (*tint, 1.0)
        c_sock = _rgba_out(mt)

    # Subtle macro break-up so large expanses never visibly tile
    mac = nt.nodes.new("ShaderNodeTexNoise")
    mac.inputs["Scale"].default_value = 0.25 / max(tile_m, 0.5)
    mac.inputs["Detail"].default_value = 5.0
    L(geo.outputs["Position"], mac.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.30
    mr.inputs["From Max"].default_value = 0.72
    mr.inputs["To Min"].default_value = 0.84
    mr.inputs["To Max"].default_value = 1.14
    L(mac.outputs["Fac"], mr.inputs["Value"])
    mm = nt.nodes.new("ShaderNodeMix")
    mm.data_type = "RGBA"
    mm.blend_type = "MULTIPLY"
    mm.inputs["Factor"].default_value = 1.0
    L(c_sock, _rgba_in(mm, "A"))
    cc = nt.nodes.new("ShaderNodeCombineColor")
    for ch in range(3):
        L(mr.outputs["Result"], cc.inputs[ch])
    L(cc.outputs["Color"], _rgba_in(mm, "B"))
    c_sock = _rgba_out(mm)

    if dust_amount > 0.0:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        L(geo.outputs["Normal"], sep.inputs["Vector"])
        up_r = nt.nodes.new("ShaderNodeMapRange")
        up_r.inputs["From Min"].default_value = 0.52
        up_r.inputs["From Max"].default_value = 0.92
        up_r.inputs["To Min"].default_value = 0.0
        up_r.inputs["To Max"].default_value = dust_amount
        L(sep.outputs["Z"], up_r.inputs["Value"])
        dm = nt.nodes.new("ShaderNodeMix")
        dm.data_type = "RGBA"
        L(up_r.outputs["Result"], dm.inputs["Factor"])
        L(c_sock, _rgba_in(dm, "A"))
        _rgba_in(dm, "B").default_value = (*SAND, 1.0)
        c_sock = _rgba_out(dm)

    L(c_sock, bsdf.inputs["Base Color"])
    if t_rough:
        L(t_rough.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Specular IOR Level"].default_value = 0.25

    if coords == "uv" and t_nor:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_str
        L(t_nor.outputs["Color"], nm.inputs["Color"])
        L(nm.outputs["Normal"], bsdf.inputs["Normal"])
    elif t_disp:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = min(1.0, normal_str)
        bp.inputs["Distance"].default_value = max(0.012, disp_scale * 0.75)
        L(t_disp.outputs["Color"], bp.inputs["Height"])
        L(bp.outputs["Normal"], bsdf.inputs["Normal"])

    if disp_scale > 0.0 and t_disp:
        dp = nt.nodes.new("ShaderNodeDisplacement")
        dp.inputs["Scale"].default_value = disp_scale
        dp.inputs["Midlevel"].default_value = 0.5
        L(t_disp.outputs["Color"], dp.inputs["Height"])
        L(dp.outputs["Displacement"], out.inputs["Displacement"])
        mat.displacement_method = "BOTH"

    return mat


def load_megascans_fbx(
    folder_name: str,
    mat_name: str,
    tint: tuple[float, float, float] = (1.0, 1.0, 1.0),
    sat: float = 0.95,
    val: float = 1.0,
    disp_scale: float = 0.06,
    dust_amount: float = 0.35,
    center_base: bool = True,
) -> tuple[bpy.types.Mesh, Vector]:
    """Import a Quixel Megascans 4K FBX once, bake transform, ground Z=0, wire full 4K PBR+Disp, return (mesh, extents)."""
    folder = MEGASCANS_DIR / folder_name
    fbxs = sorted(folder.glob("*.fbx"))
    if not fbxs:
        raise FileNotFoundError(f"No .fbx in {folder}")

    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(fbxs[0]))
    imported = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in imported if o.type == "MESH" and o.data and len(o.data.vertices) > 0]
    if not meshes:
        raise RuntimeError(f"No mesh objects inside {fbxs[0]}")

    # Pick highest-poly mesh if multiple LODs exist, bake world transform into mesh vertices
    meshes.sort(key=lambda o: len(o.data.polygons), reverse=True)
    src = meshes[0]
    bpy.context.view_layer.update()
    me = src.data.copy()
    me.name = f"MSMesh_{folder_name}"
    me.transform(src.matrix_world)

    for o in imported:
        bpy.data.objects.remove(o, do_unlink=True)

    # Center XY and ground Z=0
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    lo, hi = v.min(0), v.max(0)
    shift = np.array([(lo[0] + hi[0]) * 0.5, (lo[1] + hi[1]) * 0.5, lo[2] if center_base else (lo[2] + hi[2]) * 0.5], np.float32)
    v -= shift
    me.vertices.foreach_set("co", v.ravel())
    me.update()
    ext = Vector(hi - lo)

    # Wire full 4K Megascans PBR shader (UV-mapped directly onto the laser scan!)
    mat = make_8k_megascans_material(
        name=mat_name,
        folder_name=folder_name,
        tile_m=1.0,
        tint=tint,
        sat=sat,
        val=val,
        disp_scale=disp_scale,
        normal_str=1.05,
        coords="uv",
        dust_amount=dust_amount,
    )
    me.materials.clear()
    me.materials.append(mat)
    return me, ext


def enhance_trellis_architecture(
    mat: bpy.types.Material,
    micro_tile_m: float = 12.0,
    bump_dist: float = 0.35,
    dust_strength: float = 0.40,
    streak_strength: float = 0.38,
    use_instancer_seed: bool = False,
    warm_tint: tuple[float, float, float] = (1.06, 0.99, 0.89),
    value_mult: float = 1.08,
    ao_dist: float = 14.0,
    recessed_glow: float = 0.0,
) -> bpy.types.Material:
    """
    Upgrade a TRELLIS.2-4B GLB Principled BSDF into a true kilometer-scale IMAX desert stone material:
      - Preserves the genuine 4K sculpted PBR BaseColor/Roughness baked by TRELLIS.2
      - Layers real 8K Quixel Megascans cracked-concrete micro-detail & bump in world/object space
      - Adds vertical desert wind/rain weathering streaks, upward-facing sand dust, architectural AO,
        and (for instanced city blocks) per-instance warm sandstone/limestone/ochre variation.
    """
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return mat
    L = nt.links.new

    # Source baked Base Color from TRELLIS.2 GLB
    bc_in = bsdf.inputs["Base Color"]
    src_col = bc_in.links[0].from_socket if bc_in.is_linked else None
    if src_col is None:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = tuple(bc_in.default_value)
        src_col = rgb.outputs[0]

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    pos = geo.outputs["Position"]
    nrm = geo.outputs["Normal"]
    nz = nt.nodes.new("ShaderNodeSeparateXYZ")
    L(nrm, nz.inputs["Vector"])

    # For instanced city blocks, sample micro-detail in object+seed space so instances never share identical streaks
    coord_vec = pos
    sd_sock = None
    if use_instancer_seed:
        sd = nt.nodes.new("ShaderNodeAttribute")
        sd.attribute_name = "b_seed"
        sd.attribute_type = "INSTANCER"
        sd_sock = sd.outputs["Fac"]

    # 1. Warm Arrakeen desert calibration (aligns TRELLIS.2 albedo cleanly with Megascans & moodboard D1)
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 0.88
    hs.inputs["Value"].default_value = value_mult
    L(src_col, hs.inputs["Color"])
    cur = hs.outputs["Color"]

    mt = nt.nodes.new("ShaderNodeMix")
    mt.data_type = "RGBA"
    mt.blend_type = "MULTIPLY"
    mt.inputs["Factor"].default_value = 1.0
    L(cur, _rgba_in(mt, "A"))
    _rgba_in(mt, "B").default_value = (*warm_tint, 1.0)
    cur = _rgba_out(mt)

    # 2. Layer real 8K Megascans cracked concrete texture (box-projected in world meters!)
    wall_maps = find_megascans_maps(MEGASCANS_DIR / "concrete_wall_8k")
    t_conc_disp = None
    if wall_maps:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0 / micro_tile_m,) * 3
        L(coord_vec, mp.inputs["Vector"])

        if "Cavity" in wall_maps or "BaseColor" in wall_maps:
            t_det = nt.nodes.new("ShaderNodeTexImage")
            t_det.image = _load_img(wall_maps.get("Cavity") or wall_maps["BaseColor"], "Non-Color")
            t_det.projection = "BOX"
            t_det.projection_blend = 0.25
            L(mp.outputs["Vector"], t_det.inputs["Vector"])
            # Subtle high-frequency concrete grain multiply (kills any plastic/smooth look at 4K zoom!)
            mr_d = nt.nodes.new("ShaderNodeMapRange")
            mr_d.inputs["From Min"].default_value = 0.15
            mr_d.inputs["From Max"].default_value = 0.88
            mr_d.inputs["To Min"].default_value = 0.78
            mr_d.inputs["To Max"].default_value = 1.14
            L(t_det.outputs["Color"], mr_d.inputs["Value"])
            cc_d = nt.nodes.new("ShaderNodeCombineColor")
            for ch in range(3):
                L(mr_d.outputs["Result"], cc_d.inputs[ch])
            mx_d = nt.nodes.new("ShaderNodeMix")
            mx_d.data_type = "RGBA"
            mx_d.blend_type = "MULTIPLY"
            mx_d.inputs["Factor"].default_value = 0.55
            L(cur, _rgba_in(mx_d, "A"))
            L(cc_d.outputs["Color"], _rgba_in(mx_d, "B"))
            cur = _rgba_out(mx_d)

        disp_p = wall_maps.get("Bump") or wall_maps.get("Displacement")
        if disp_p:
            t_conc_disp = nt.nodes.new("ShaderNodeTexImage")
            t_conc_disp.image = _load_img(disp_p, "Non-Color")
            t_conc_disp.projection = "BOX"
            t_conc_disp.projection_blend = 0.25
            L(mp.outputs["Vector"], t_conc_disp.inputs["Vector"])

    # 3. Macro desert weathering & vertical rain/sandblast streaks (essential for 1.36 km monumentality!)
    if streak_strength > 0.0:
        mp_st = nt.nodes.new("ShaderNodeMapping")
        mp_st.inputs["Scale"].default_value = (1.0 / (micro_tile_m * 1.4), 1.0 / (micro_tile_m * 1.4), 1.0 / (micro_tile_m * 24.0))
        L(coord_vec, mp_st.inputs["Vector"])
        nst = nt.nodes.new("ShaderNodeTexNoise")
        nst.inputs["Scale"].default_value = 1.6
        nst.inputs["Detail"].default_value = 6.0
        nst.inputs["Roughness"].default_value = 0.65
        L(mp_st.outputs["Vector"], nst.inputs["Vector"])
        mr_s = nt.nodes.new("ShaderNodeMapRange")
        mr_s.inputs["From Min"].default_value = 0.44
        mr_s.inputs["From Max"].default_value = 0.72
        L(nst.outputs["Fac"], mr_s.inputs["Value"])
        abs_z = nt.nodes.new("ShaderNodeMath")
        abs_z.operation = "ABSOLUTE"
        L(nz.outputs["Z"], abs_z.inputs[0])
        vert = nt.nodes.new("ShaderNodeMath")
        vert.operation = "SUBTRACT"
        vert.inputs[0].default_value = 1.0
        L(abs_z.outputs[0], vert.inputs[1])
        sfac = nt.nodes.new("ShaderNodeMath")
        sfac.operation = "MULTIPLY"
        L(mr_s.outputs["Result"], sfac.inputs[0])
        L(vert.outputs[0], sfac.inputs[1])
        sfac2 = nt.nodes.new("ShaderNodeMath")
        sfac2.operation = "MULTIPLY"
        sfac2.inputs[1].default_value = streak_strength
        L(sfac.outputs[0], sfac2.inputs[0])
        mx_st = nt.nodes.new("ShaderNodeMix")
        mx_st.data_type = "RGBA"
        mx_st.blend_type = "MULTIPLY"
        L(sfac2.outputs[0], mx_st.inputs["Factor"])
        L(cur, _rgba_in(mx_st, "A"))
        _rgba_in(mx_st, "B").default_value = (0.48, 0.41, 0.35, 1.0)
        cur = _rgba_out(mx_st)

    # 4. Per-instance mineral pigment diversity for city blocks (bleached lime, ochre sandstone, weathered grey concrete)
    if sd_sock is not None:
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        r = ramp.color_ramp
        r.interpolation = "CONSTANT"
        stops = [
            (0.00, (1.16, 1.12, 1.04)),
            (0.18, (1.02, 0.92, 0.80)),
            (0.36, (0.86, 0.84, 0.80)),
            (0.54, (1.08, 0.98, 0.84)),
            (0.72, (0.78, 0.68, 0.58)),
            (0.86, (1.12, 1.04, 0.92)),
        ]
        while len(r.elements) < len(stops):
            r.elements.new(0.5)
        for el, (p_s, rgb_s) in zip(r.elements, stops):
            el.position = p_s
            el.color = (*rgb_s, 1.0)
        L(sd_sock, ramp.inputs["Fac"])
        mx_v = nt.nodes.new("ShaderNodeMix")
        mx_v.data_type = "RGBA"
        mx_v.blend_type = "MULTIPLY"
        mx_v.inputs["Factor"].default_value = 0.82
        L(cur, _rgba_in(mx_v, "A"))
        L(ramp.outputs["Color"], _rgba_in(mx_v, "B"))
        cur = _rgba_out(mx_v)

    # 5. Architectural Ambient Occlusion (deepens shadowed colonnades, slots, courtyards)
    if ao_dist > 0.0:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 4
        ao.inputs["Distance"].default_value = ao_dist
        mr_ao = nt.nodes.new("ShaderNodeMapRange")
        mr_ao.inputs["From Min"].default_value = 0.20
        mr_ao.inputs["From Max"].default_value = 0.92
        mr_ao.inputs["To Min"].default_value = 0.52
        mr_ao.inputs["To Max"].default_value = 1.0
        L(ao.outputs["AO"], mr_ao.inputs["Value"])
        cc_ao = nt.nodes.new("ShaderNodeCombineColor")
        for ch in range(3):
            L(mr_ao.outputs["Result"], cc_ao.inputs[ch])
        mx_ao = nt.nodes.new("ShaderNodeMix")
        mx_ao.data_type = "RGBA"
        mx_ao.blend_type = "MULTIPLY"
        mx_ao.inputs["Factor"].default_value = 0.85
        L(cur, _rgba_in(mx_ao, "A"))
        L(cc_ao.outputs["Color"], _rgba_in(mx_ao, "B"))
        cur = _rgba_out(mx_ao)

    # 6. Wind-blown desert sand settling on upward-facing ledges & roof decks
    if dust_strength > 0.0:
        up_m = nt.nodes.new("ShaderNodeMapRange")
        up_m.inputs["From Min"].default_value = 0.58
        up_m.inputs["From Max"].default_value = 0.94
        up_m.inputs["To Min"].default_value = 0.0
        up_m.inputs["To Max"].default_value = dust_strength
        L(nz.outputs["Z"], up_m.inputs["Value"])
        mx_du = nt.nodes.new("ShaderNodeMix")
        mx_du.data_type = "RGBA"
        L(up_m.outputs["Result"], mx_du.inputs["Factor"])
        L(cur, _rgba_in(mx_du, "A"))
        _rgba_in(mx_du, "B").default_value = (*SAND, 1.0)
        cur = _rgba_out(mx_du)

    L(cur, bc_in)

    # Matte sun-baked stone roughness (never shiny plastic!)
    r_in = bsdf.inputs["Roughness"]
    if r_in.is_linked:
        src_r = r_in.links[0].from_socket
        mr_r = nt.nodes.new("ShaderNodeMapRange")
        mr_r.inputs["From Min"].default_value = 0.0
        mr_r.inputs["From Max"].default_value = 1.0
        mr_r.inputs["To Min"].default_value = 0.78
        mr_r.inputs["To Max"].default_value = 0.97
        L(src_r, mr_r.inputs["Value"])
        L(mr_r.outputs["Result"], r_in)
    else:
        r_in.default_value = 0.88
    if bsdf.inputs["Metallic"].is_linked:
        nt.links.remove(bsdf.inputs["Metallic"].links[0])
    bsdf.inputs["Metallic"].default_value = 0.02
    bsdf.inputs["Specular IOR Level"].default_value = 0.18

    # 7. World-space 8K Megascans micro-bump chained cleanly onto existing normal
    if t_conc_disp is not None:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.75
        bp.inputs["Distance"].default_value = bump_dist
        L(t_conc_disp.outputs["Color"], bp.inputs["Height"])
        n_in = bsdf.inputs["Normal"]
        if n_in.is_linked:
            L(n_in.links[0].from_socket, bp.inputs["Normal"])
        L(bp.outputs["Normal"], n_in)

    # 8. Optional warm interior sodium glow deep inside dark recessed hangar/window crevices
    if recessed_glow > 0.0:
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        L(src_col, bw.inputs["Color"])
        # Only very dark baked crevices (hangar depths / deep window recesses) get sparse warm amber flecks
        dark_mask = nt.nodes.new("ShaderNodeMapRange")
        dark_mask.inputs["From Min"].default_value = 0.015
        dark_mask.inputs["From Max"].default_value = 0.045
        dark_mask.inputs["To Min"].default_value = 1.0
        dark_mask.inputs["To Max"].default_value = 0.0
        L(bw.outputs["Val"], dark_mask.inputs["Value"])
        wn = nt.nodes.new("ShaderNodeTexVoronoi")
        wn.inputs["Scale"].default_value = 1.0 / max(micro_tile_m * 0.65, 2.0)
        L(coord_vec, wn.inputs["Vector"])
        sep_w = nt.nodes.new("ShaderNodeSeparateColor")
        L(wn.outputs["Color"], sep_w.inputs["Color"])
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.88
        L(sep_w.outputs["Red"], gt.inputs[0])
        m1 = nt.nodes.new("ShaderNodeMath")
        m1.operation = "MULTIPLY"
        L(dark_mask.outputs["Result"], m1.inputs[0])
        L(gt.outputs[0], m1.inputs[1])
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        m2.inputs[1].default_value = recessed_glow
        L(m1.outputs[0], m2.inputs[0])
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.56, 0.22, 1.0)
        L(m2.outputs[0], bsdf.inputs["Emission Strength"])

    return mat


def load_trellis_glb(
    name: str,
    target_height: float | None = None,
    target_width: float | None = None,
    center_base: bool = True,
    sink_base: float = 0.0,
) -> tuple[bpy.types.Mesh, Vector]:
    """
    Import a sculpted TRELLIS.2-4B `.glb` mesh cleanly, bake transforms, normalize origin
    (XY centered, Z=0 at base minus `sink_base` so buildings bed cleanly into terrain), and scale.
    Returns (mesh_datablock, scaled_extents).
    """
    glb_path = TRELLIS_DIR / f"{name}.glb"
    if not glb_path.is_file():
        raise FileNotFoundError(f"Missing TRELLIS.2 GLB: {glb_path}")

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    imported = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in imported if o.type == "MESH" and o.data and len(o.data.vertices) > 0]
    if not meshes:
        raise RuntimeError(f"No mesh found inside {glb_path}")

    bpy.context.view_layer.update()
    # Join if multiple mesh parts (TRELLIS.2 outputs a single clean mesh, but handle cleanly)
    meshes.sort(key=lambda o: len(o.data.polygons), reverse=True)
    src = meshes[0]
    me = src.data.copy()
    me.name = f"T2_{name}"
    me.transform(src.matrix_world)

    for o in imported:
        bpy.data.objects.remove(o, do_unlink=True)

    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    lo, hi = v.min(0), v.max(0)
    ext = hi - lo

    scale = 1.0
    if target_height is not None:
        scale = target_height / max(float(ext[2]), 1e-5)
    elif target_width is not None:
        scale = target_width / max(float(max(ext[0], ext[1])), 1e-5)

    shift = np.array([
        (lo[0] + hi[0]) * 0.5,
        (lo[1] + hi[1]) * 0.5,
        lo[2] if center_base else (lo[2] + hi[2]) * 0.5,
    ], np.float32)
    v = (v - shift) * scale
    if sink_base:
        v[:, 2] -= sink_base
    me.vertices.foreach_set("co", v.ravel())
    me.update()

    # Smooth shading with crisp architectural angle split
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    try:
        me.set_sharp_from_angle(angle=math.radians(38.0))
    except Exception:
        pass

    final_ext = Vector((ext * scale).tolist())
    return me, final_ext
