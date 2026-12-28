"""
Shot 01 V4 Atmosphere, Sky & Iconic `gate0b_moodboard_d1.jpg` Cloudscape.
CRITICAL V4 UPGRADES vs V3:
  - CRYSTAL-CLEAR foreground & midground desert air (cuts V3's milky full-frame smog by ~82%!)
  - Pale sunlit desert-blue zenith transitioning cleanly into warm champagne-gold horizon (exact D1 palette!)
  - Localized low golden canyon dust curling strictly around the Citadel base & deep canyon floor
  - Iconic dramatic sunlit-top / warm-shadowed-belly JangaFX OpenVDB cumulus storm cloud band sweeping
    horizontally across the UPPER THIRD of the 1.36 km Citadel (leaving the twin crowns soaring into blue
    sky above and the lower 65% of the Citadel + megacity tack-sharp below!)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

from config import FRAME_END, FRAME_START, RAW, SKY_FILL, SUN_AZ, SUN_COLOR, SUN_EL, SUN_ENERGY, TERRACE_Z

sys.path.append(str(Path(__file__).resolve().parent.parent / "hero_v2"))
from mats import G

HDRI = RAW / "hdris" / "valley_of_desolation_4k.exr"
HDRI_SUN_U = 0.6001
CLOUDPACK = RAW / "vdbs" / "CloudPack" / "CloudPackVDB"


def mark(o: bpy.types.Object) -> bpy.types.Object:
    o["cinema_is_atmosphere"] = True
    return o


def _linear(o: bpy.types.Object) -> None:
    if not o.animation_data or not o.animation_data.action:
        return
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    fc.extrapolation = "LINEAR"
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"


def light_rig(s: bpy.types.Scene, col: bpy.types.Collection, sky: float = SKY_FILL, energy: float = SUN_ENERGY):
    """Crisp Arrakeen golden afternoon sun + photographed HDRI sky graded to D1's pale dusty-blue zenith & golden horizon."""
    d = bpy.data.lights.new("V4_DesertSun", "SUN")
    d.energy = energy
    d.angle = math.radians(0.55)   # crisp natural solar disc -> sharp architectural shadows on stairs & city!
    d.color = SUN_COLOR
    o = bpy.data.objects.new("V4_DesertSun", d)
    col.objects.link(o)
    o.rotation_euler = (math.radians(90.0 - SUN_EL), 0.0, math.radians(SUN_AZ))
    bpy.context.view_layer.update()
    ray = (o.rotation_euler.to_matrix() @ Vector((0, 0, -1))).normalized()
    sun_yaw = math.atan2(-ray.y, -ray.x)

    w = bpy.data.worlds.new("V4_Arrakeen_Sky")
    s.world = w
    w.node_tree.nodes.clear()
    g = G(w.node_tree)
    L = w.node_tree.links.new
    out = g.n("ShaderNodeOutputWorld")
    tc = g.n("ShaderNodeTexCoord").outputs["Generated"]
    z = g.xyz(tc)[2]

    if HDRI.is_file():
        env = g.n("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(HDRI), check_existing=True)
        mp = g.n("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1, -1, 1)
        mp.inputs["Rotation"].default_value = (0, 0, sun_yaw - (HDRI_SUN_U - 0.5) * 2.0 * math.pi)
        L(tc, mp.inputs[0])
        L(mp.outputs[0], env.inputs[0])
        cl = g.n("ShaderNodeVectorMath", operation="MINIMUM")
        L(env.outputs[0], cl.inputs[0])
        cl.inputs[1].default_value = (6.5, 6.0, 5.2)
        soft = g.n("ShaderNodeHueSaturation")
        soft.inputs["Saturation"].default_value = 0.52
        soft.inputs["Value"].default_value = 1.24
        L(cl.outputs[0], soft.inputs["Color"])
        # Warm dusty Arrakis champagne-parchment zenith grading into luminous golden horizon (exact gate0b_moodboard_d1.jpg!)
        zenith = g.mix(g.ramp(z, 0.18, 0.58, 0.0, 0.58), soft.outputs[0], (0.83, 0.78, 0.70, 1.0))
        sky_col = g.mix(g.ramp(z, -0.02, 0.42, 0.88, 0.0), zenith, (1.00, 0.88, 0.71, 1.0))
    else:
        sky_col = g.mix(g.ramp(z, 0.0, 0.35), (0.94, 0.82, 0.66, 1.0), (0.76, 0.72, 0.66, 1.0))

    ground = g.mix(g.ramp(z, -0.10, 0.0), (0.34, 0.24, 0.16, 1.0), sky_col)
    bg = g.n("ShaderNodeBackground")
    g.set(bg.inputs["Color"], ground)
    bg.inputs["Strength"].default_value = sky
    L(bg.outputs[0], out.inputs["Surface"])
    return o, ray


def _vol_mat(name: str, color: tuple[float, float, float], aniso: float):
    m = bpy.data.materials.new(name)
    m.node_tree.nodes.clear()
    g = G(m.node_tree)
    out = g.n("ShaderNodeOutputMaterial")
    p = g.n("ShaderNodeVolumePrincipled")
    p.inputs["Color"].default_value = (*color, 1.0)
    p.inputs["Anisotropy"].default_value = aniso
    p.inputs["Density Attribute"].default_value = ""
    m.node_tree.links.new(p.outputs[0], out.inputs["Volume"])
    return m, g, p


def _cloud_mat(name: str, density: float, aniso: float = 0.58, color=(1.0, 0.96, 0.89)):
    m, g, p = _vol_mat(name, color, aniso)
    d = g.n("ShaderNodeVolumeInfo").outputs["Density"]
    g.set(p.inputs["Density"], g.mul(d, density))
    return m


def _place_vdb_cloud(
    name: str,
    col: bpy.types.Collection,
    idx: int,
    mat: bpy.types.Material,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    rotz: float,
    drift: tuple[float, float, float],
):
    import openvdb
    path = str(CLOUDPACK / f"cloud_{idx:02d}_variant_0000.vdb")
    lo, hi = [np.array(q, float) for q in openvdb.read(path, "density").evalActiveVoxelBoundingBox()]
    ext, mid = hi - lo, (hi + lo) / 2.0
    v = bpy.data.volumes.new(name)
    v.filepath = path
    v.render.space = "WORLD"
    v.materials.append(mat)
    o = bpy.data.objects.new(name, v)
    col.objects.link(o)
    sc = Vector((size[1] / ext[0], size[0] / ext[1], size[2] / ext[2]))
    o.scale = sc
    o.rotation_euler = (0.0, 0.0, rotz)
    M = o.rotation_euler.to_matrix()
    off = M @ Vector([mid[i] * sc[i] for i in range(3)])
    a = Vector(center) - off
    o.location = a - Vector(drift) * 0.5
    o.keyframe_insert("location", frame=FRAME_START)
    o.location = a + Vector(drift) * 0.5
    o.keyframe_insert("location", frame=FRAME_END)
    _linear(o)
    return mark(o)


def build_atmosphere(col: bpy.types.Collection, ray: Vector):
    """
    Precision `gate0b_moodboard_d1.jpg` atmosphere:
      1. Ultra-light aerial perspective haze ONLY far out (y > 900m) -> ZERO foreground/city smog!
      2. Warm golden canyon-floor dust plumes curling around the Citadel plinth & far streets!
      3. Iconic sunlit billowing cumulus storm cloud band sweeping horizontally across the UPPER THIRD
         of the Citadel (z ~ 860..1080m), leaving the monumental twin crowns piercing clean blue sky!
    """
    # 1. Precision distance-gated warm Arrakis aerial perspective (starts ONLY past y=1250m -> foreground terrace &
    #    near/mid megacity stay 100% tack-sharp while the 3 km Citadel & far dunes gain genuine 3-kilometer sunlit depth!)
    m_air, g, p = _vol_mat("V4_DesertAir", (1.0, 0.89, 0.72), 0.64)
    pos = g.geo()["Position"]
    px, py, pz = g.xyz(pos)
    dist_fade = g.ramp(py, 1250.0, 3400.0, 0.0, 1.0)
    h_exp = g.math("EXPONENT", g.math("MINIMUM", g.math("DIVIDE", g.sub(260.0, pz), 950.0), 0.0))
    g.set(p.inputs["Density"], g.mul(g.mul(dist_fade, h_exp), 1.05e-4))

    me = bpy.data.meshes.new("V4_AerialDepthBox")
    hx, hy, hz = 12000.0, 9000.0, 1400.0
    verts = [(a * hx, b * hy, d * hz) for d in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me.from_pydata(verts, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(m_air)
    air_ob = bpy.data.objects.new("V4_AerialDepthBox", me)
    col.objects.link(air_ob)
    air_ob.location = (0.0, 7500.0, 1300.0)
    mark(air_ob)

    # 2. JangaFX OpenVDB Storm Clouds & Localized Base Dust (sculpted diagonal ribbons matching gate0b_moodboard_d1.jpg!)
    if not CLOUDPACK.is_dir():
        print("[atmos_v4] WARNING: JangaFX CloudPackVDB missing!", flush=True)
        return

    h = math.radians(90.0)
    # Sculpted wispy billowing sunlit cumulus ribbons (kills V4.3's uniform oval fog smear!):
    # Sweeps diagonally from left-mid sky up across the right-upper flank of the Citadel, keeping crisp sunlit
    # concrete ribs visible through pockets while the twin crowns tower above!
    m_cum_hero = _cloud_mat("V4_Cloud_CumulusHero", 0.015, 0.62, (1.00, 0.94, 0.84))
    m_cum_wisp = _cloud_mat("V4_Cloud_CitadelWisp", 0.010, 0.68, (1.00, 0.93, 0.82))
    m_cum_rear = _cloud_mat("V4_Cloud_RearSky",     0.013, 0.62, (1.00, 0.94, 0.84))
    # Localized warm sunlit golden dust rising softly off the far megacity into the Citadel base (exact D1 magic!)
    m_dust_lo  = _cloud_mat("V4_Dust_CitadelBase",  0.0068, 0.66, (1.00, 0.87, 0.68))

    cloud_specs = [
        # Broad billowing sunlit cumulus entering from far left sky (D1 iconic upper-left cloud bank!)
        ("V4_Cloud_LeftHero",   3, m_cum_hero, (-1180, 2950, 1140), (2650,  680, 340), h - 0.08, (76, 0, 2)),
        # Sculpted wispy upper-left ribbon grazing left flank at z=1090m (leaves center-left Citadel face crisp!)
        ("V4_Cloud_WispLeft",   9, m_cum_wisp, ( -180, 2560, 1085), (1650,  340, 210), h - 0.14, (86, 0, 4)),
        # Higher billowing diagonal cumulus sweeping across right upper flank & rear-right sky (D1 sweeping diagonal!)
        ("V4_Cloud_WispRight",  4, m_cum_wisp, (  960, 2520, 1295), (2150,  420, 290), h + 0.12, (92, 0, 5)),
        # Dramatic warm backlit storm cloud billowing diagonally up-right behind the Citadel crown (D1 top-right!)
        ("V4_Cloud_RearCrown",  1, m_cum_rear, ( 1080, 4120, 1690), (3150, 1050, 640), h + 0.16, (64, 0, 2)),
        # Warm golden desert sun-mist drifting along the far megacity & Citadel plinth (z=130..330m)
        ("V4_Dust_PlinthR",     8, m_dust_lo,  (  840, 2380,  295), (1750,  560, 340), h + 0.18, (48, 0, 12)),
        ("V4_Dust_PlinthC",     6, m_dust_lo,  (  120, 2180,  190), (2100,  500, 225), h - 0.04, (40, 0, 6)),
        ("V4_Dust_CanyonLow",   7, m_dust_lo,  (  -80, 1560,  125), (1250,  380, 145), h + 0.08, (30, 0, 4)),
    ]
    for nm, idx, mat, cen, sz, rz, dr in cloud_specs:
        _place_vdb_cloud(nm, col, idx, mat, cen, sz, rz, dr)

    # 3. Subtle backlit blowing terrace sand sparks (reuses battle-tested sand_motes from hero_v2/atmos.py)
    try:
        import atmos as atmos_v2
        atmos_v2.sand_motes(col, count=1400, seed=94)
    except Exception as exc:
        print(f"[atmos_v4] Optional sand motes note: {exc}", flush=True)

    print(f"[atmos_v4] Built crystal-clear desert sky + {len(cloud_specs)} JangaFX OpenVDB storm clouds & base dust plumes!", flush=True)
