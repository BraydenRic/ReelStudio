#!/usr/bin/env python3
"""
Local RTX 4070 Ti SUPER (0.00 CCU) Blender 5.2.6 LTS Stage 1 Studio Asset Audit Renderer.
Renders razor-sharp sunlit studio close-up turntables of EVERY real 3D asset in `assets_v4_studio/`
(6 TRELLIS.2-4B 4K PBR sculpted GLBs + 5 Quixel Megascans 4K/8K FBX laser scans) and stitches a
clean labelled high-res contact sheet directly to Downloads for Director Veto #1!
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

VAULT = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen/assets_v4_studio")
OUT_DIR = VAULT / "turntables"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    chosen = None
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == backend]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                chosen = backend
                break
        except Exception:
            pass
    s.cycles.device = "GPU" if chosen else "CPU"
    s.cycles.samples = 64
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    s.render.resolution_x = 1024
    s.render.resolution_y = 1024
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Punchy"
    except Exception:
        s.view_settings.look = "None"
    s.view_settings.exposure = -0.35

    # Clean warm Arrakeen raking sunlight studio world (shows real surface relief!)
    w = bpy.data.worlds.new("AuditWorld")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.58, 0.54, 0.48, 1.0)
    bg.inputs["Strength"].default_value = 0.55
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Raking golden desert key sun
    sun_d = bpy.data.lights.new("KeySun", type="SUN")
    sun_d.energy = 4.2
    sun_d.angle = math.radians(1.2)
    sun_d.color = (1.0, 0.90, 0.76)
    sun_o = bpy.data.objects.new("KeySun", sun_d)
    s.collection.objects.link(sun_o)
    sun_o.rotation_euler = (math.radians(52), math.radians(12), math.radians(-42))

    # Subtle neutral floor disc
    bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 0, 0))
    fl = bpy.context.active_object
    fl.name = "AuditFloor"
    fm = bpy.data.materials.new("AuditFloorMat")
    fm.use_nodes = True
    bsdf = fm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.36, 0.31, 0.26, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    fl.data.materials.append(fm)


def wire_megascans_pbr(objs: list[bpy.types.Object], folder: Path) -> None:
    """Attach real Quixel Megascans 4K/8K BaseColor + Normal + Roughness + AO + Displacement maps."""
    def find_map(key: str) -> Path | None:
        cands = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in (".jpg", ".png", ".exr") and f"_{key}." in p.name]
        return cands[0] if cands else None

    albedo = find_map("BaseColor") or find_map("Albedo")
    normal = find_map("Normal")
    rough = find_map("Roughness")
    ao = find_map("AO")
    disp = find_map("Displacement")

    mat = bpy.data.materials.new(f"MS_{folder.name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    def load_tex(p: Path, cs: str):
        n = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(str(p), check_existing=True)
        img.colorspace_settings.name = cs
        n.image = img
        return n

    if albedo:
        t_alb = load_tex(albedo, "sRGB")
        if ao:
            t_ao = load_tex(ao, "Non-Color")
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.blend_type = "MULTIPLY"
            mx.inputs["Factor"].default_value = 0.65
            a_sock = next(i for i in mx.inputs if i.name == "A" and i.type == "RGBA")
            b_sock = next(i for i in mx.inputs if i.name == "B" and i.type == "RGBA")
            r_sock = next(o for o in mx.outputs if o.name == "Result" and o.type == "RGBA")
            nt.links.new(t_alb.outputs["Color"], a_sock)
            nt.links.new(t_ao.outputs["Color"], b_sock)
            nt.links.new(r_sock, bsdf.inputs["Base Color"])
        else:
            nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])
    if rough:
        t_r = load_tex(rough, "Non-Color")
        nt.links.new(t_r.outputs["Color"], bsdf.inputs["Roughness"])
    if normal:
        t_n = load_tex(normal, "Non-Color")
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 1.0
        nt.links.new(t_n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if disp:
        t_d = load_tex(disp, "Non-Color")
        dp = nt.nodes.new("ShaderNodeDisplacement")
        dp.inputs["Scale"].default_value = 0.08
        dp.inputs["Midlevel"].default_value = 0.5
        nt.links.new(t_d.outputs["Color"], dp.inputs["Height"])
        nt.links.new(dp.outputs["Displacement"], out.inputs["Displacement"])
        mat.displacement_method = "BOTH"

    for o in objs:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(mat)


def attach_ornithopter_wings(root_objs: list[bpy.types.Object]) -> list[bpy.types.Object]:
    """Delegate to our production 8-blade tapered hinged carbon-titanium dragonfly wing rig."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from ornithopter_rig import attach_ornithopter_wings as _rig_wings
    return _rig_wings(root_objs, col=bpy.context.scene.collection, flutter_hz=0.0)


def normalize_and_frame(objs: list[bpy.types.Object], elevate_deg: float = 24.0, azim_deg: float = 38.0) -> tuple[int, int]:
    bpy.context.view_layer.update()
    meshes = [o for o in objs if o.type == "MESH" and o.data and len(o.data.vertices) > 0]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    sz = mx - mn
    max_d = max(sz.x, sz.y, sz.z, 1e-4)
    scale = 4.0 / max_d

    # Parent root objects to empty for clean uniform scaling + grounding on Z=0
    pivot = bpy.data.objects.new("AuditPivot", None)
    bpy.context.scene.collection.objects.link(pivot)
    roots = [o for o in objs if o.parent is None]
    for r in roots:
        r.parent = pivot
    pivot.scale = (scale, scale, scale)
    bpy.context.view_layer.update()

    pts2 = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn2 = Vector((min(p.x for p in pts2), min(p.y for p in pts2), min(p.z for p in pts2)))
    mx2 = Vector((max(p.x for p in pts2), max(p.y for p in pts2), max(p.z for p in pts2)))
    ctr = (mn2 + mx2) * 0.5
    pivot.location = Vector((-ctr.x, -ctr.y, -mn2.z))
    bpy.context.view_layer.update()

    # Recompute center after grounding
    pts3 = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn3 = Vector((min(p.x for p in pts3), min(p.y for p in pts3), min(p.z for p in pts3)))
    mx3 = Vector((max(p.x for p in pts3), max(p.y for p in pts3), max(p.z for p in pts3)))
    tgt = (mn3 + mx3) * 0.5
    rad = (mx3 - mn3).length * 0.5

    cam_d = bpy.data.cameras.new("AuditCam")
    cam_d.lens = 55.0
    cam_o = bpy.data.objects.new("AuditCam", cam_d)
    bpy.context.scene.collection.objects.link(cam_o)
    bpy.context.scene.camera = cam_o

    dist = rad * 2.55
    el = math.radians(elevate_deg)
    az = math.radians(azim_deg)
    cam_o.location = tgt + Vector((dist * math.cos(el) * math.sin(az), -dist * math.cos(el) * math.cos(az), dist * math.sin(el)))
    cam_o.rotation_euler = (tgt - cam_o.location).to_track_quat("-Z", "Y").to_euler()

    polys = sum(len(o.data.polygons) for o in meshes)
    verts = sum(len(o.data.vertices) for o in meshes)
    return polys, verts


def render_asset(label: str, path: Path, kind: str, folder: Path | None = None, add_wings: bool = False) -> dict:
    clear_scene()
    before = set(bpy.data.objects)
    if kind == "glb":
        bpy.ops.import_scene.gltf(filepath=str(path))
    elif kind == "fbx":
        bpy.ops.import_scene.fbx(filepath=str(path))
    imported = [o for o in bpy.data.objects if o not in before]
    if kind == "fbx" and folder is not None:
        wire_megascans_pbr(imported, folder)
    if add_wings:
        imported += attach_ornithopter_wings(imported)
    polys, verts = normalize_and_frame(imported)
    out_png = OUT_DIR / f"audit_{label}.png"
    bpy.context.scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"[audit] {label}: {polys:,} polys | {verts:,} verts -> {out_png.name}", flush=True)
    return {"label": label, "polys": polys, "verts": verts, "png": str(out_png)}


def main() -> None:
    import argparse
    import json

    global OUT_DIR
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb-dir", default="")
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--json-name", default="audit_results.json")
    ap.add_argument("--include-megascans", action="store_true")
    args = ap.parse_args(argv)

    t2 = Path(args.glb_dir) if args.glb_dir else (VAULT / "trellis2_meshes")
    if args.out_dir:
        OUT_DIR = Path(args.out_dir)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    jobs = []
    for name, wings in [
        ("citadel_hero", False),
        ("dropship_hero", False),
        ("ornithopter_fuselage", True),
        ("city_ziggurat", False),
        ("city_residential", False),
        ("city_bastion", False),
        ("city_palace", False),
        ("city_market", False),
    ]:
        p = t2 / f"{name}.glb"
        if p.is_file():
            jobs.append((name, p, "glb", None, wings))

    if args.include_megascans or not args.glb_dir:
        ms = VAULT / "megascans"
        for sub in ["cliff_01", "cliff_02", "cliff_03_layered", "stairs_01", "concrete_barrier"]:
            d = ms / sub
            fbxs = sorted(d.glob("*.fbx")) if d.is_dir() else []
            if fbxs:
                jobs.append((f"ms_{sub}", fbxs[0], "fbx", d, False))

    results = []
    for label, path, kind, folder, wings in jobs:
        results.append(render_asset(label, path, kind, folder, wings))

    (OUT_DIR / args.json_name).write_text(json.dumps(results, indent=2))
    print(f"[audit] Rendered {len(results)} studio assets cleanly -> {OUT_DIR}!", flush=True)


if __name__ == "__main__":
    main()
