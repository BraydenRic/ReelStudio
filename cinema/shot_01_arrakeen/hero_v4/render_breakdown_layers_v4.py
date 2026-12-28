#!/usr/bin/env python3
"""
Render all 7 intermediate native 4K (2160x3840) VFX breakdown layers at locked `f=120`
from `shot_01_arrakeen_v4.blend` (Layer 08 = the final hero frame `f=120` itself!).

Layers (matching our clean alternating-wipe A24/ILM breakdown):
  01_wireframe       — Architectural wireframe of Megascans terrace & Wadi Rum cliffs
  02_terrace_cliffs  — Matte studio clay: Quixel Megascans 8K terrace, stairs & canyon cliffs
  03_hero_figure     — Matte studio clay: + simulated Fremen hero figure & wind cloak
  04_city_blocks     — Matte studio clay: + 953 sculpted 5-archetype Arrakeen city blocks
  05_citadel_fleet   — Matte studio clay: + 1.48 km sculpted Citadel, Dropships & 8-blade Thopters
  06_materials_pbr   — Full 4K/8K PBR textures & displacement (atmosphere/clouds off)
  07_atmosphere_vdb  — + JangaFX OpenVDB storm clouds & golden canyon dust (pre-compositor raw)
  (08_final_grade    — Final 65mm IMAX composited hero frame f=120)
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
import bpy

MANAGED = [
    "01_Rampart_Figure",
    "02_Canyon_Cliffs",
    "03_City_Instances",
    "04_Citadel_Ships",
    "06_Atmosphere_Volumes_Clouds",
]

LAYERS_SPEC = [
    {
        "name": "01_wireframe",
        "cols": ["01_Rampart_Figure", "02_Canyon_Cliffs"],
        "hide_prefixes": ["Hero_Figure", "Fig_"],
        "mode": "wireframe",
        "samples": 48,
    },
    {
        "name": "02_terrace_cliffs",
        "cols": ["01_Rampart_Figure", "02_Canyon_Cliffs"],
        "hide_prefixes": ["Hero_Figure", "Fig_"],
        "mode": "clay",
        "samples": 64,
    },
    {
        "name": "03_hero_figure",
        "cols": ["01_Rampart_Figure", "02_Canyon_Cliffs"],
        "hide_prefixes": [],
        "mode": "clay",
        "samples": 64,
    },
    {
        "name": "04_city_blocks",
        "cols": ["01_Rampart_Figure", "02_Canyon_Cliffs", "03_City_Instances"],
        "hide_prefixes": [],
        "mode": "clay",
        "samples": 64,
    },
    {
        "name": "05_citadel_fleet",
        "cols": ["01_Rampart_Figure", "02_Canyon_Cliffs", "03_City_Instances", "04_Citadel_Ships"],
        "hide_prefixes": [],
        "mode": "clay",
        "samples": 64,
    },
    {
        "name": "06_materials_pbr",
        "cols": ["01_Rampart_Figure", "02_Canyon_Cliffs", "03_City_Instances", "04_Citadel_Ships"],
        "hide_prefixes": [],
        "mode": "pbr",
        "samples": 112,
    },
    {
        "name": "07_atmosphere_vdb",
        "cols": ["01_Rampart_Figure", "02_Canyon_Cliffs", "03_City_Instances", "04_Citadel_Ships", "06_Atmosphere_Volumes_Clouds"],
        "hide_prefixes": [],
        "mode": "raw_vol",
        "samples": 128,
    },
]


def enable_gpu(s: bpy.types.Scene) -> str:
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == backend]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                s.cycles.device = "GPU"
                return backend
        except Exception:
            pass
    s.cycles.device = "CPU"
    return "CPU"


def make_clay_mat() -> bpy.types.Material:
    m = bpy.data.materials.new("V4_Breakdown_Clay")
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 18.0
    ao.inputs["Color"].default_value = (0.58, 0.56, 0.52, 1.0)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.55
    a_s = next(i for i in mx.inputs if i.name == "A" and i.type == "RGBA")
    b_s = next(i for i in mx.inputs if i.name == "B" and i.type == "RGBA")
    r_s = next(o for o in mx.outputs if o.name == "Result" and o.type == "RGBA")
    a_s.default_value = (0.60, 0.58, 0.54, 1.0)
    L(ao.outputs["Color"], b_s)
    L(r_s, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wireframe_mat() -> bpy.types.Material:
    m = bpy.data.materials.new("V4_Breakdown_Wireframe")
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    wf = nt.nodes.new("ShaderNodeWireframe")
    wf.use_pixel_size = True
    wf.inputs["Size"].default_value = 0.80
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    a_s = next(i for i in mx.inputs if i.name == "A" and i.type == "RGBA")
    b_s = next(i for i in mx.inputs if i.name == "B" and i.type == "RGBA")
    r_s = next(o for o in mx.outputs if o.name == "Result" and o.type == "RGBA")
    L(wf.outputs["Fac"], mx.inputs["Factor"])
    a_s.default_value = (0.045, 0.048, 0.055, 1.0)
    b_s.default_value = (0.92, 0.72, 0.42, 1.0)
    L(r_s, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    em = nt.nodes.new("ShaderNodeMath")
    em.operation = "MULTIPLY"
    em.inputs[1].default_value = 1.35
    L(wf.outputs["Fac"], em.inputs[0])
    bsdf.inputs["Emission Color"].default_value = (0.95, 0.75, 0.45, 1.0)
    L(em.outputs[0], bsdf.inputs["Emission Strength"])
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--frame", type=int, default=120)
    ap.add_argument("--res-scale", type=int, default=100)
    ap.add_argument("--only", default="", help="Optional comma-separated subset of layer names to render")
    args = ap.parse_args(argv)
    only_set = {x.strip() for x in args.only.split(",") if x.strip()}

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=args.blend)
    s = bpy.context.scene
    backend = enable_gpu(s)
    s.frame_set(args.frame)
    s.render.resolution_percentage = args.res_scale
    s.render.use_motion_blur = False  # crisp razor-sharp locked still breakdown!
    try:
        s.cycles.denoising_use_gpu = True
    except Exception:
        pass
    s.cycles.volume_step_rate = 3.5
    s.cycles.volume_max_steps = 128
    s.cycles.volume_bounces = 2
    s.cycles.max_bounces = 6
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    vl = s.view_layers[0]

    mat_clay = make_clay_mat()
    mat_wire = make_wireframe_mat()

    for spec in LAYERS_SPEC:
        if only_set and spec["name"] not in only_set:
            continue
        out_png = out_dir / f"{spec['name']}.png"
        if out_png.is_file() and out_png.stat().st_size > 100_000:
            print(f"[breakdown] Skipping existing {out_png.name}", flush=True)
            continue

        # Toggle managed collections cleanly
        active_set = set(spec["cols"])
        for cname in MANAGED:
            col = bpy.data.collections.get(cname)
            if col is not None:
                col.hide_render = (cname not in active_set)

        # Toggle object name prefixes (e.g. Hero_Figure)
        prefixes = tuple(spec["hide_prefixes"])
        for obj in bpy.data.objects:
            if obj.name.startswith(("Hero_Figure", "Fig_")):
                obj.hide_render = bool(prefixes and obj.name.startswith(prefixes))

        mode = spec["mode"]
        # Disable adaptive pixel-subsurf during wireframe pass so foreground terrace slabs show crisp architectural quads instead of dense white sub-pixel mesh!
        for obj in bpy.data.objects:
            for mod in obj.modifiers:
                if mod.type == "SUBSURF":
                    mod.show_render = (mode != "wireframe")
        if mode == "wireframe":
            vl.material_override = mat_wire
            s.render.use_compositing = False
        elif mode == "clay":
            vl.material_override = mat_clay
            s.render.use_compositing = False
        elif mode == "pbr":
            vl.material_override = None
            s.render.use_compositing = False
        else:  # raw_vol
            vl.material_override = None
            s.render.use_compositing = False

        s.cycles.samples = spec["samples"]
        s.render.filepath = str(out_png)
        t0 = time.time()
        print(f"[breakdown] Rendering {spec['name']} ({s.render.resolution_x}x{s.render.resolution_y}@{args.res_scale}% @ {spec['samples']} spp, {backend})...", flush=True)
        bpy.ops.render.render(write_still=True)
        print(f"[breakdown] DONE {out_png.name} in {time.time() - t0:.1f}s ({out_png.stat().st_size/1e6:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
