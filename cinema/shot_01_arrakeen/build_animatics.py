#!/usr/bin/env python3
"""
Gate 0C — Real Blender 5.2.6 Grey-Box Blocking & 3-Camera Animatic Builder (`shot_01_arrakeen`).

Supports `--stills-only` (5-second framing check on frames 1 & 200 per camera) and full 10s
animatic renders locally on RTX 3070 (0 CCU) with desert-wind + sub-bass scratch audio & BT.709 tags.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import bpy


FFMPEG_BT709_FLAGS = [
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
    "-colorspace", "bt709",
    "-color_primaries", "bt709",
    "-color_trc", "bt709",
    "-color_range", "tv",
]


def make_mat(name: str, color: tuple[float, float, float, float], roughness: float = 0.88, metallic: float = 0.0):
    m = bpy.data.materials.new(name)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m


def create_tapered_monolith(name: str, width: float, depth: float, height: float, taper: float, loc: tuple[float, float, float], mat):
    import bmesh

    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    hw, hd = width * 0.5, depth * 0.5
    thw, thd = hw * taper, hd * taper

    v0 = bm.verts.new((-hw, -hd, 0.0))
    v1 = bm.verts.new((hw, -hd, 0.0))
    v2 = bm.verts.new((hw, hd, 0.0))
    v3 = bm.verts.new((-hw, hd, 0.0))
    v4 = bm.verts.new((-thw, -thd, height))
    v5 = bm.verts.new((thw, -thd, height))
    v6 = bm.verts.new((thw, thd, height))
    v7 = bm.verts.new((-thw, thd, height))

    bm.faces.new((v0, v3, v2, v1))
    bm.faces.new((v4, v5, v6, v7))
    bm.faces.new((v0, v1, v5, v4))
    bm.faces.new((v1, v2, v6, v5))
    bm.faces.new((v2, v3, v7, v6))
    bm.faces.new((v3, v0, v4, v7))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_arrakeen_greybox(manifest: dict) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    fmt = manifest["format"]
    sc = manifest["scale_architecture"]
    lt = manifest["lighting_event"]

    scene.frame_start = fmt["frame_start"]
    scene.frame_end = fmt["frame_end"]
    scene.render.fps = fmt["fps"]

    # Rich sculptural warm-grey clay palette (clear foreground / canyon / city / citadel value hierarchy!)
    m_sand_clay = make_mat("Clay_Sand", (0.50, 0.42, 0.32, 1.0), 0.94)
    m_stone_light = make_mat("Clay_Rampart", (0.48, 0.43, 0.37, 1.0), 0.86)
    m_canyon_rock = make_mat("Clay_Canyon", (0.31, 0.22, 0.16, 1.0), 0.94)
    m_city_a = make_mat("Clay_City_A", (0.40, 0.35, 0.29, 1.0), 0.88)
    m_city_b = make_mat("Clay_City_B", (0.30, 0.26, 0.22, 1.0), 0.88)
    m_citadel = make_mat("Clay_Citadel", (0.37, 0.33, 0.28, 1.0), 0.84)
    m_figure = make_mat("Clay_Figure", (0.06, 0.055, 0.05, 1.0), 0.85)
    m_ship = make_mat("Clay_Ship", (0.07, 0.07, 0.08, 1.0), 0.40, metallic=0.4)

    # Wispy translucent cloud ribbon (cuts across Citadel upper half for instant monumental scale)
    m_cloud = bpy.data.materials.new("Greybox_CloudDeck")
    cnt = m_cloud.node_tree
    cnt.nodes.clear()
    cout = cnt.nodes.new("ShaderNodeOutputMaterial")
    cmix = cnt.nodes.new("ShaderNodeMixShader")
    ctrans = cnt.nodes.new("ShaderNodeBsdfTransparent")
    cdiff = cnt.nodes.new("ShaderNodeBsdfPrincipled")
    cdiff.inputs["Base Color"].default_value = (0.76, 0.72, 0.65, 1.0)
    cdiff.inputs["Roughness"].default_value = 0.96
    cnoise = cnt.nodes.new("ShaderNodeTexNoise")
    cnoise.inputs["Scale"].default_value = 0.0028
    cnoise.inputs["Detail"].default_value = 6.0
    cramp = cnt.nodes.new("ShaderNodeValToRGB")
    cramp.color_ramp.elements[0].position = 0.42
    cramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cramp.color_ramp.elements[1].position = 0.74
    cramp.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)
    texc = cnt.nodes.new("ShaderNodeTexCoord")
    cnt.links.new(texc.outputs["Object"], cnoise.inputs["Vector"])
    cnt.links.new(cnoise.outputs["Fac"], cramp.inputs["Fac"])
    cnt.links.new(cramp.outputs["Color"], cmix.inputs["Fac"])
    cnt.links.new(ctrans.outputs["BSDF"], cmix.inputs[1])
    cnt.links.new(cdiff.outputs["BSDF"], cmix.inputs[2])
    cnt.links.new(cmix.outputs["Shader"], cout.inputs["Surface"])

    # World: Blender 5.2 Multiple-Scattering Desert Sky (sun_disc=False so our single Sun lamp controls shadows cleanly!)
    world = bpy.data.worlds.new("Arrakeen_Greybox_World")
    scene.world = world
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wsky = wnt.nodes.new("ShaderNodeTexSky")
    wsky.sky_type = "MULTIPLE_SCATTERING" if bpy.app.version >= (5, 0, 0) else "NISHITA"
    wsky.sun_disc = False
    wsky.sun_elevation = math.radians(lt["sun_elevation_deg"])
    wsky.sun_rotation = math.radians(lt["sun_azimuth_deg"])
    wsky.air_density = 1.5
    if hasattr(wsky, "aerosol_density"):
        wsky.aerosol_density = 3.5
    elif hasattr(wsky, "dust_density"):
        wsky.dust_density = 3.5
    wbg.inputs["Strength"].default_value = 0.35
    wnt.links.new(wsky.outputs["Color"], wbg.inputs["Color"])
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    # Single crisp low-angle desert Sun (carves dramatic sculptural shadows & moving cloud gobo!)
    sun_d = bpy.data.lights.new("DesertSun", type="SUN")
    sun_d.energy = 4.5
    sun_d.angle = math.radians(1.0)
    sun_d.color = (1.0, 0.89, 0.74)
    sun = bpy.data.objects.new("DesertSun", sun_d)
    sun.rotation_euler = (math.radians(90.0 - lt["sun_elevation_deg"]), 0.0, math.radians(lt["sun_azimuth_deg"]))
    scene.collection.objects.link(sun)

    # ------------------------------------------------------------------
    # ZONE 1 (0-35m): High Sandstone Rampart Overlooking the 160m Deep Canyon Basin
    # ------------------------------------------------------------------
    rz = sc["zone1_rooftop_z_m"]
    create_tapered_monolith("Rampart_Base", 42.0, 32.0, rz, 0.80, (0.0, -10.0, 0.0), m_stone_light)
    # Angled stone parapet matching D1's iconic diagonal terrace foreground
    par_c = create_tapered_monolith("Parapet_Front", 24.0, 1.25, sc["parapet_height_m"], 0.88, (2.0, 2.5, rz), m_stone_light)
    par_c.rotation_euler = (0.0, 0.0, math.radians(-14.0))
    par_l = create_tapered_monolith("Parapet_Left", 1.35, 16.0, sc["parapet_height_m"] + 0.12, 0.88, (-11.0, -4.5, rz), m_stone_light)
    par_l.rotation_euler = (0.0, 0.0, math.radians(12.0))
    for i in range(6):
        st = create_tapered_monolith(
            f"Rampart_Step_{i}", 7.5, 1.35, 0.32 * (6 - i), 0.98,
            (8.5, -2.0 - i * 1.3, rz - 0.12), m_stone_light,
        )
        st.rotation_euler = (0.0, 0.0, math.radians(-14.0))
    for idx, (sx, sy, sw, sd, sh) in enumerate([(-8.0, 1.0, 7.5, 5.0, 0.85), (6.5, 0.5, 6.5, 4.5, 0.65), (-10.0, -5.5, 5.5, 6.5, 1.0)]):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(sx, sy, rz + sh * 0.22))
        s = bpy.context.active_object
        s.name = f"Sand_Drift_{idx}"
        s.scale = (sw * 0.5, sd * 0.5, sh * 0.5)
        bpy.ops.object.transform_apply(scale=True)
        s.data.materials.append(m_sand_clay)

    # 1.78m Lone Robed Human Silhouette standing near the angled stone parapet
    hx, hy, hz = -1.9, 1.65, rz
    create_tapered_monolith("Hero_Cloak", 0.58, 0.42, 1.44, 0.48, (hx, hy, hz), m_figure)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(hx, hy, hz + 1.58))
    head = bpy.context.active_object
    head.name = "Hero_Head"
    head.data.materials.append(m_figure)

    # ------------------------------------------------------------------
    # ZONE 2 (60m - 2.2km): Deep Terraced Canyon Floor, Framing Cliffs & 800+ Brutalist City Blocks
    # ------------------------------------------------------------------
    bpy.ops.mesh.primitive_plane_add(size=18000.0, location=(0.0, 3500.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Desert_Basin_Floor"
    floor.data.materials.append(m_sand_clay)

    rng = random.Random(2026)

    # Lower, wider stepped red-sandstone canyon cliffs framing ONLY the lower-mid city canyon
    # (stays below terrace horizon like D1 — leaves the entire upper sky 100% open!)
    for side in (-1, 1):
        for ci in range(18):
            cy = 135.0 + ci * 135.0 + rng.uniform(-16, 16)
            cx = side * (185.0 + ci * 38.0 + rng.uniform(-16, 20))
            ch = rng.uniform(110.0, 152.0) + (12.0 if ci < 4 else 0.0)
            cw = rng.uniform(165.0, 260.0)
            cd = rng.uniform(140.0, 230.0)
            cliff = create_tapered_monolith(
                f"Canyon_Cliff_{'L' if side < 0 else 'R'}_{ci}", cw, cd, ch, rng.uniform(0.62, 0.78),
                (cx, cy, -5.0), m_canyon_rock,
            )
            cliff.rotation_euler = (0.0, 0.0, rng.uniform(-0.35, 0.35))
            # Stepped upper rock shelf for natural stratified canyon mesa silhouette
            if ci < 10:
                shelf = create_tapered_monolith(
                    f"Canyon_Shelf_{'L' if side < 0 else 'R'}_{ci}", cw * 0.72, cd * 0.68, ch * 0.32, 0.74,
                    (cx + side * 38.0, cy + 12.0, ch - 18.0), m_canyon_rock,
                )
                shelf.rotation_euler = (0.0, 0.0, rng.uniform(-0.25, 0.25))

    proto_col = bpy.data.collections.new("City_Prototypes")
    scene.collection.children.link(proto_col)
    proto_col.hide_render = True
    proto_col.hide_viewport = True

    protos = []
    for pname, pw, pd, ph, ptap, pmat in [
        ("Proto_Low", 18, 18, 18, 0.88, m_city_a),
        ("Proto_Stepped", 24, 22, 34, 0.76, m_city_b),
        ("Proto_Slab", 36, 16, 26, 0.84, m_city_a),
        ("Proto_Pylon", 30, 30, 74, 0.66, m_citadel),
        ("Proto_Courtyard", 42, 36, 24, 0.86, m_city_b),
        ("Proto_Megablock", 54, 44, 56, 0.74, m_city_a),
    ]:
        o = create_tapered_monolith(pname, pw, pd, ph, ptap, (0, 0, -500), pmat)
        scene.collection.objects.unlink(o)
        proto_col.objects.link(o)
        protos.append(o)

    city_col = bpy.data.collections.new("Arrakeen_City_Instances")
    scene.collection.children.link(city_col)
    count = 0
    for row in range(66):
        y = 48.0 + row * 40.0
        half_w = min(155.0 + row * 31.0, 1850.0)
        n_in_row = max(14, int(half_w / 21.0))
        for col in range(n_in_row):
            x = rng.uniform(-half_w, half_w)
            if abs(x - math.sin(y * 0.003) * 40.0) < 16.0 and y < 1200.0:
                continue
            r = rng.random()
            # Keep foreground canyon a dense, low-slung horizontal sandstone carpet like D1;
            # introduce occasional sculpted mid-ground accent pylons only past y > 360m.
            if y < 360.0:
                src = rng.choice([protos[0], protos[2], protos[4]])
                sz = rng.uniform(0.52, 0.96)
            elif y < 1250.0:
                if r < 0.045:
                    src, sz = protos[3], rng.uniform(0.75, 1.15)
                elif r < 0.14:
                    src, sz = protos[5], rng.uniform(0.65, 1.05)
                else:
                    src, sz = rng.choice([protos[0], protos[1], protos[2], protos[4]]), rng.uniform(0.60, 1.18)
            else:
                if r < 0.07:
                    src, sz = protos[3], rng.uniform(0.80, 1.30)
                elif r < 0.18:
                    src, sz = protos[5], rng.uniform(0.70, 1.20)
                else:
                    src, sz = rng.choice([protos[0], protos[1], protos[2], protos[4]]), rng.uniform(0.65, 1.35)

            inst = bpy.data.objects.new(f"Bld_{count:04d}", src.data)
            base_z = max(0.0, (y - 950.0) * 0.030)
            inst.location = (x, y + rng.uniform(-14, 14), base_z)
            inst.scale = (rng.uniform(0.75, 1.35), rng.uniform(0.75, 1.35), sz)
            inst.rotation_euler = (0.0, 0.0, rng.choice([0.0, math.pi * 0.5, math.pi, -math.pi * 0.5]) + rng.uniform(-0.08, 0.08))
            city_col.objects.link(inst)
            count += 1
    print(f"[build_animatics] Instanced {count} brutalist desert city blocks.")

    # ------------------------------------------------------------------
    # ZONE 3 (2.4km - 6.0km): Colossal Off-Center Imperial Citadel + 3D Cloud Bank + Horizon Mesas + Ships
    # ------------------------------------------------------------------
    cy = sc["citadel_distance_y_m"]
    ch = sc["citadel_height_m"]
    cw = sc["citadel_base_width_m"]
    cx_cit = 240.0  # Positioned slightly right of center on rule-of-thirds, just like D1!

    create_tapered_monolith("Citadel_Plinth", cw * 1.45, cw * 0.96, 250.0, 0.84, (cx_cit, cy, 45.0), m_citadel)
    create_tapered_monolith("Citadel_Core", cw * 0.86, cw * 0.62, ch, 0.58, (cx_cit, cy, 50.0), m_citadel)
    create_tapered_monolith("Citadel_Buttress_L", cw * 0.28, cw * 0.68, ch * 0.94, 0.62, (cx_cit - cw * 0.25, cy - 45.0, 50.0), m_citadel)
    create_tapered_monolith("Citadel_Buttress_R", cw * 0.28, cw * 0.68, ch * 0.96, 0.62, (cx_cit + cw * 0.25, cy - 45.0, 50.0), m_citadel)
    create_tapered_monolith("Citadel_Crown_Core", cw * 0.22, cw * 0.46, ch * 1.04, 0.66, (cx_cit, cy + 50.0, 50.0), m_city_b)

    # Distant desert horizon mesas
    for mi in range(10):
        mx = -3800.0 + mi * 840.0 + rng.uniform(-160, 160)
        my = rng.uniform(4800.0, 6500.0)
        create_tapered_monolith(f"Horizon_Mesa_{mi}", rng.uniform(800, 1400), rng.uniform(600, 1000), rng.uniform(220, 440), 0.56, (mx, my, 0.0), m_canyon_rock)

    # 3D Sculpted Cumulus Cloud Bank physically wrapping around the Citadel midsection (zero flat plane lines!)
    cloud_parent = bpy.data.objects.new("Cloud_Bank_Group", None)
    cloud_parent.location = (-260.0, cy - 280.0, sc["cloud_deck_z_m"])
    scene.collection.objects.link(cloud_parent)
    cloud_parent.keyframe_insert(data_path="location", frame=1)
    cloud_parent.location.x += 260.0
    cloud_parent.keyframe_insert(data_path="location", frame=240)

    # Soft Fresnel-feathered volume-like cloud material for fast 3D cloud puffs
    m_puff = bpy.data.materials.new("Greybox_CloudPuff")
    pnt = m_puff.node_tree
    pnt.nodes.clear()
    pout = pnt.nodes.new("ShaderNodeOutputMaterial")
    pmix = pnt.nodes.new("ShaderNodeMixShader")
    ptrans = pnt.nodes.new("ShaderNodeBsdfTransparent")
    pdiff = pnt.nodes.new("ShaderNodeBsdfPrincipled")
    pdiff.inputs["Base Color"].default_value = (0.82, 0.77, 0.70, 1.0)
    pdiff.inputs["Roughness"].default_value = 0.98
    lw = pnt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.55
    inv = pnt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    mul = pnt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.65
    pnt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pnt.links.new(inv.outputs[0], mul.inputs[0])
    pnt.links.new(mul.outputs[0], pmix.inputs["Fac"])
    pnt.links.new(ptrans.outputs["BSDF"], pmix.inputs[1])
    pnt.links.new(pdiff.outputs["BSDF"], pmix.inputs[2])
    pnt.links.new(pmix.outputs["Shader"], pout.inputs["Surface"])

    for pi in range(18):
        px = -950.0 + pi * 135.0 + rng.uniform(-60, 60)
        py = rng.uniform(-180.0, 260.0)
        pz = rng.uniform(-75.0, 95.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(px, py, pz))
        pf = bpy.context.active_object
        pf.name = f"Cloud_Puff_{pi:02d}"
        pf.scale = (rng.uniform(180, 340), rng.uniform(120, 220), rng.uniform(65, 130))
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        pf.data.materials.append(m_puff)
        pf.visible_shadow = False
        pf.parent = cloud_parent

    # Overhead Cloud Gobo Shadow Caster (invisible to camera; sweeps dramatic shadow across canyon & Citadel!)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(lt["cloud_gobo_drift_start_x"], 1350.0, 2400.0))
    gobo = bpy.context.active_object
    gobo.name = "Cloud_Gobo_Shadow_Caster"
    gobo.scale = (1800.0, 3400.0, 1.0)
    gobo.visible_camera = False
    gobo.visible_diffuse = False
    gobo.visible_glossy = False
    gobo.visible_shadow = True
    gobo.keyframe_insert(data_path="location", frame=1)
    gobo.location.x = lt["cloud_gobo_drift_end_x"]
    gobo.keyframe_insert(data_path="location", frame=240)

    # 6 Tiny Slow-Drifting Ships in hazy sky
    for si, (p0, p1, sdim) in enumerate([
        ((-520, 1650, 560), (-160, 1740, 590), (42, 14, 10)),
        ((480, 1450, 460), (180, 1540, 480), (34, 11, 8)),
        ((-260, 2150, 740), (90, 2220, 760), (54, 18, 12)),
        ((-320, 1200, 390), (-80, 1280, 410), (24, 8, 6)),
        ((280, 1980, 920), (520, 2060, 945), (46, 15, 11)),
        ((-650, 2350, 680), (-340, 2400, 700), (52, 17, 11)),
    ]):
        sh = create_tapered_monolith(f"Ship_{si}", sdim[0], sdim[1], sdim[2], 0.72, p0, m_ship)
        sh.keyframe_insert(data_path="location", frame=1)
        sh.location = p1
        sh.keyframe_insert(data_path="location", frame=240)


def synthesize_dune_scratch_audio(out_wav: Path, duration: float = 10.0) -> None:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    fc = (
        f"anoisesrc=color=brown:duration={duration}:sample_rate=48000,highpass=f=150,lowpass=f=1050,"
        f"tremolo=f=0.22:d=0.45,volume=-12dB,afade=t=in:d=0.8,afade=t=out:st={duration-1.0}:d=1.0[wind];"
        f"sine=frequency=46:duration={duration}:sample_rate=48000,"
        f"volume='0.14 + 0.16*min(1,t/6.5)':eval=frame,lowpass=f=110,afade=t=in:d=1.0,afade=t=out:st={duration-1.2}:d=1.2[sub];"
        f"sine=frequency=92:duration={duration}:sample_rate=48000,"
        f"volume='0.04 + 0.08*min(1,max(0,(t-3.0)/4.5))':eval=frame,lowpass=f=220,afade=t=out:st={duration-1.2}:d=1.2[harm];"
        f"[wind][sub][harm]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9[out]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-filter_complex", fc, "-map", "[out]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def configure_fast_rtx_cycles(scene, w: int, h: int, samples: int, exposure: float) -> None:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type == backend for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = "GPU"
                break
        except Exception:
            continue

    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.use_persistent_data = True
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.06
    scene.cycles.adaptive_min_samples = min(4, samples)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 6
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = exposure
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"


def setup_camera_rig(scene, cam_spec: dict):
    cid = cam_spec["id"]
    cam_data = bpy.data.cameras.new(cid)
    cam_data.lens = cam_spec["lens_mm"]
    cam_data.clip_start = 0.5
    cam_data.clip_end = 20000.0
    cam = bpy.data.objects.new(cid, cam_data)
    scene.collection.objects.link(cam)

    tgt = bpy.data.objects.new(f"{cid}_Target", None)
    scene.collection.objects.link(tgt)
    track = cam.constraints.new(type="TRACK_TO")
    track.target = tgt
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    cam.location = cam_spec["loc_start"]
    cam.keyframe_insert(data_path="location", frame=scene.frame_start)
    cam.location = cam_spec["loc_end"]
    cam.keyframe_insert(data_path="location", frame=scene.frame_end)

    tgt.location = cam_spec["target_start"]
    tgt.keyframe_insert(data_path="location", frame=scene.frame_start)
    tgt.location = cam_spec["target_end"]
    tgt.keyframe_insert(data_path="location", frame=scene.frame_end)

    for obj in (cam, tgt):
        if obj.animation_data and obj.animation_data.action:
            act = obj.animation_data.action
            fcurves = getattr(act, "fcurves", None)
            if fcurves is None and hasattr(act, "layers"):
                fcurves = []
                for layer in act.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            fcurves.extend(bag.fcurves)
            for fc in (fcurves or []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"
    return cam


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--samples", type=int, default=6)
    p.add_argument("--stills-only", action="store_true")
    p.add_argument("--camera", default="", help="Optional single camera id to render")
    args = p.parse_args(argv)

    manifest = json.loads(Path(args.manifest).read_text())
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    build_arrakeen_greybox(manifest)
    w, h = manifest["format"]["animatic_res"]
    step = int(manifest["format"].get("animatic_frame_step", 2))
    fps = int(manifest["format"]["fps"])
    configure_fast_rtx_cycles(bpy.context.scene, w, h, args.samples, float(manifest["lighting_event"].get("exposure", -1.4)))

    cams = []
    for cam_spec in manifest["cameras"]:
        cams.append((cam_spec, setup_camera_rig(bpy.context.scene, cam_spec)))

    blend_out = out_dir.parent / "shot_01_arrakeen_greybox.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out))
    print(f"[build_animatics] Saved grey-box scene: {blend_out}")

    active_cams = [c for c in cams if not args.camera or c[0]["id"] == args.camera]
    if not active_cams:
        raise RuntimeError(f"Unknown --camera id: {args.camera}")

    scene = bpy.context.scene
    if args.stills_only:
        for cam_spec, cam in active_cams:
            scene.camera = cam
            sdir = out_dir / "stills"
            sdir.mkdir(parents=True, exist_ok=True)
            for f in (1, 120, 240):
                scene.frame_set(f)
                scene.render.filepath = str(sdir / f"{cam_spec['id']}_f{f:04d}.png")
                bpy.ops.render.render(write_still=True)
        print("[build_animatics] Stills-only check complete!")
        return

    scratch_wav = out_dir / "scratch_dune_10s.wav"
    synthesize_dune_scratch_audio(scratch_wav, duration=manifest["format"]["frame_end"] / float(fps))

    results = []
    for cam_spec, cam in active_cams:
        cid = cam_spec["id"]
        scene.camera = cam
        fdir = out_dir / cid / "frames"
        fdir.mkdir(parents=True, exist_ok=True)
        frames_list = list(range(scene.frame_start, scene.frame_end + 1, step))
        for seq_i, f in enumerate(frames_list, start=1):
            scene.frame_set(f)
            scene.render.filepath = str(fdir / f"s_{seq_i:04d}.png")
            bpy.ops.render.render(write_still=True)

        mp4_path = out_dir / f"{cid}.mp4"
        src_fps = fps / float(step)
        subprocess.run([
            "ffmpeg", "-y", "-framerate", str(src_fps),
            "-i", str(fdir / "s_%04d.png"),
            "-i", str(scratch_wav),
            "-r", str(fps),
            *FFMPEG_BT709_FLAGS,
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
            str(mp4_path),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[build_animatics] Rendered BT.709 animatic: {mp4_path}")
        results.append({"id": cid, "label": cam_spec["label"], "hook": cam_spec["hook"], "mp4": str(mp4_path)})

    idx_path = out_dir / "animatics_index.json"
    existing = {}
    if idx_path.exists():
        try:
            existing = {r["id"]: r for r in json.loads(idx_path.read_text())}
        except Exception:
            existing = {}
    for r in results:
        existing[r["id"]] = r
    ordered = [existing[c["id"]] for c in manifest["cameras"] if c["id"] in existing]
    idx_path.write_text(json.dumps(ordered, indent=2) + "\n")
    print(f"[build_animatics] Rendered {len(results)} animatic(s) cleanly!")


if __name__ == "__main__":
    main()
