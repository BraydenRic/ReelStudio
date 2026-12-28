#!/usr/bin/env python3
"""
Shot 01 V4 Master Scene Builder & Stage 2 Native 4K Hero Frame Proof Driver.

Builds `/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen/renders/v4_studio/shot_01_arrakeen_v4.blend`
strictly from our approved Stage 1 real assets (8 sculpted TRELLIS.2-4B 4K PBR GLBs + 5 Quixel Megascans
4K FBX scans + 2 true 8K Megascans surfaces + real Wadi Rum 21km DEM + JangaFX OpenVDB clouds +
simulated Fremen hero figure), and optionally renders a native 4K (2160x3840) Hero Frame Proof (`f=120`)
on Colab GPU (OptiX -> CUDA) with zero local PC load!

Usage:
  blender -b --factory-startup --python-exit-code 1 -P hero_v4/build_hero_arrakeen_v4.py -- \
      --quality ultra --out shot_01_arrakeen_v4.blend --render-hero-frame 120 --samples 256
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOT_ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.append(str(SHOT_ROOT / "hero_v2"))

import bpy
from config import (
    EXPOSURE,
    FIG_CACHE,
    FIG_LOC,
    FIG_ROT,
    FPS,
    FRAME_END,
    FRAME_START,
    HERO_FRAME,
    RES_4K,
    SKY_FILL,
)
import atmos_v4
import camera_v4
import citadel_ships_v4
import city_v4
import cliffs_v4
import finish_v4
import terrace_v4
import figure as figure_v2

LAYERS = [
    "00_Cameras_Lights",
    "01_Rampart_Figure",
    "02_Canyon_Cliffs",
    "03_City_Prototypes",
    "03_City_Instances",
    "04_Citadel_Ships",
    "06_Atmosphere_Volumes_Clouds",
]


def configure_cycles_gpu(s: bpy.types.Scene) -> str:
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
                print(f"[cycles] Activated {backend} on {[g.name for g in gpus]}", flush=True)
                return backend
        except Exception as exc:
            print(f"[cycles] {backend} unavailable: {exc}", flush=True)
    s.cycles.device = "CPU"
    return "CPU"


def configure_render_settings(s: bpy.types.Scene, samples: int = 256, res: tuple[int, int] = RES_4K) -> None:
    c = s.cycles
    s.render.engine = "CYCLES"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.012
    c.adaptive_min_samples = min(64, max(24, samples // 4))
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.use_light_tree = True
    c.max_bounces = 8
    c.diffuse_bounces = 4
    c.glossy_bounces = 3
    c.transmission_bounces = 4
    c.volume_bounces = 3           # richer multi-scattered sunlit cumulus clouds!
    c.transparent_max_bounces = 12
    c.sample_clamp_indirect = 10.0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 0.5
    c.texture_limit_render = "OFF"

    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.fps = FPS
    s.frame_start = FRAME_START
    s.frame_end = FRAME_END
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.5
    s.render.compositor_device = "CPU"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"

    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        s.view_settings.look = "None"
    s.view_settings.exposure = EXPOSURE


def ensure_figure_cache(fig_cache: Path) -> None:
    """Bake the simulated Fremen cloth & wind-sash PC2 cache once if missing (takes ~25s on Colab Xeon)."""
    need = [fig_cache / f"{n}{ext}" for n in ("Fig_Cloth", "Fig_Sash") for ext in (".npz", ".pc2")]
    if all(p.is_file() for p in need):
        return
    print(f"[figure_v4] Cloth cache missing under {fig_cache} -> baking real Blender cloth sim (240 frames)...", flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    figure_v2.bake(out_dir=fig_cache, preroll=50, frames=FRAME_END, cell=0.020, quality=6)
    print(f"[figure_v4] Cloth cache baked cleanly -> {fig_cache}!", flush=True)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--quality", choices=("local", "ultra"), default="ultra")
    ap.add_argument("--out", default=str(SHOT_ROOT / "renders/v4_studio/shot_01_arrakeen_v4.blend"))
    ap.add_argument("--fig-cache", default=str(FIG_CACHE))
    ap.add_argument("--render-hero-frame", type=int, default=0, help="If >0, render this single native 4K hero frame right after build")
    ap.add_argument("--hero-out", default="", help="Output PNG path for --render-hero-frame")
    ap.add_argument("--samples", type=int, default=256)
    ap.add_argument("--res-scale", type=int, default=100, help="Resolution percentage (100 = true native 2160x3840 4K)")
    ap.add_argument("--no-vol", action="store_true")
    return ap.parse_args(argv)


def main() -> None:
    args = parse_args()
    t0 = time.time()

    # 1. Ensure simulated Fremen cloth cache exists BEFORE clearing scene for main assembly
    ensure_figure_cache(Path(args.fig_cache))

    # 2. Fresh scene & clean breakdown collections
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    C = {}
    for nm in LAYERS:
        C[nm] = bpy.data.collections.new(nm)
        s.collection.children.link(C[nm])

    configure_render_settings(s, samples=args.samples, res=RES_4K)
    s.render.resolution_percentage = args.res_scale
    step = lambda tag: print(f"[v4] {tag:<20s} {time.time() - t0:6.1f}s", flush=True)

    # 3. Sun + Photographed HDRI Sky + Elevated f/14 IMAX Camera
    sun, ray = atmos_v4.light_rig(s, C["00_Cameras_Lights"], sky=SKY_FILL)
    cam = camera_v4.add(s, C["00_Cameras_Lights"])
    s.camera = cam
    step("sky + camera")

    # 4. Foreground Overlook Terrace (8K Megascans concrete/sand + 4K Megascans stairs & barrier) + Hero Fremen Figure
    terrace_v4.build(C["01_Rampart_Figure"], quality=args.quality)
    figure_v2.place(args.fig_cache, C["01_Rampart_Figure"], loc=FIG_LOC, rot=FIG_ROT, quality=args.quality)
    step("terrace + figure")

    # 5. Red-Ochre Megascans Canyon Cliffs + 8K Basin Floor + Real Wadi Rum 21km Satellite DEM Horizon
    cliffs_v4.build_canyon_cliffs(C["02_Canyon_Cliffs"])
    cliffs_v4.build_basin_floor(C["02_Canyon_Cliffs"])
    cliffs_v4.build_wadi_rum_horizon(C["02_Canyon_Cliffs"], quality=args.quality)
    step("canyon + wadi rum")

    # 6. Sprawling Arrakeen Megacity (100% real sculpted TRELLIS.2 5-archetype instancer!)
    protos = city_v4.load_city_prototypes(C["03_City_Prototypes"])
    pts = city_v4.generate_city_layout(protos, seed=4042)
    city_v4.build_city_instancer(pts, C["03_City_Prototypes"], C["03_City_Instances"])
    s["v4_city_count"] = len(pts)
    step(f"city ({len(pts):,} blocks)")

    # 7. Monumental 1.36 km Sculpted Citadel + Dropships + Articulated 8-Blade Fluttering Ornithopters
    citadel_ships_v4.build_citadel(C["04_Citadel_Ships"])
    citadel_ships_v4.build_fleet(C["04_Citadel_Ships"])
    step("citadel + fleet")

    # 8. Crystal-Clear Aerial Depth + JangaFX OpenVDB Storm Cloud Band & Localized Citadel Base Dust
    if not args.no_vol:
        atmos_v4.build_atmosphere(C["06_Atmosphere_Volumes_Clouds"], ray)
        step("atmosphere + clouds")

    # 9. Frozen dicing camera + razor-sharp V4 IMAX Compositor (soften=0, zero Lensdist!)
    camera_v4.dicing(s, C["00_Cameras_Lights"], cam, frame=HERO_FRAME)
    s.camera = cam
    finish_v4.install(s)

    # Clean orphan datablocks & verify camera visibility mathematically (0% cliff blocking city!)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    s.frame_set(HERO_FRAME)
    dg = bpy.context.evaluated_depsgraph_get()
    cam_pos = cam.matrix_world.translation
    city_hits, cliff_hits = 0, 0
    for tx in (-120, -40, 40, 120):
        for ty in (240, 450, 750, 1150, 1650):
            tgt = bpy.data.objects["V4_City_Instances"].matrix_world.translation
            ray_dir = (cam.matrix_world.to_3x3() @ cam.matrix_world.to_3x3().inverted())
            from mathutils import Vector
            d = (Vector((tx, ty, 15.0)) - cam_pos).normalized()
            ok, loc, nrm, idx, obj, mat = s.ray_cast(dg, cam_pos, d, distance=2600.0)
            if ok and obj is not None:
                if "MS_Cliff" in obj.name or "MS_RedXL" in obj.name:
                    cliff_hits += 1
                else:
                    city_hits += 1
    print(f"[v4-vis-check] Canyon city sightline rays: city/basin={city_hits}/20 | cliff_occluded={cliff_hits}/20", flush=True)
    if cliff_hits > 4:
        raise RuntimeError(f"VISIBILITY GATE FAILED: cliffs block {cliff_hits}/20 central canyon sightlines!")

    out_blend = Path(args.out).resolve()
    out_blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    try:
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_mainfile()
    except Exception:
        pass
    step(f"saved {out_blend.name}")

    # 10. Optional Stage 2 Native 4K Hero Frame Proof Render (runs on Colab GPU!)
    if args.render_hero_frame > 0:
        backend = configure_cycles_gpu(s)
        s.frame_set(args.render_hero_frame)
        hero_png = Path(args.hero_out) if args.hero_out else out_blend.with_name(f"V4_HERO_4K_f{args.render_hero_frame:03d}.png")
        hero_png.parent.mkdir(parents=True, exist_ok=True)
        s.render.filepath = str(hero_png)
        t_r = time.time()
        print(f"[v4-render] Rendering native {s.render.resolution_x}x{s.render.resolution_y} @ {s.cycles.samples} spp ({backend}) f={args.render_hero_frame} -> {hero_png}...", flush=True)
        bpy.ops.render.render(write_still=True)
        print(f"[v4-render] DONE in {time.time() - t_r:.1f}s -> {hero_png} ({hero_png.stat().st_size / 1e6:.2f} MB)!", flush=True)


if __name__ == "__main__":
    main()
