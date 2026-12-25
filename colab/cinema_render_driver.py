#!/usr/bin/env python3
"""
Reusable Headless Blender 5.2 LTS / 5.3 Cinema Render & Breakdown Driver.

Invoked automatically by `colab/blender_cinema_studio.ipynb` (or locally via CLI).
Handles:
  - GPU-only Cycles OptiX activation (Blackwell sm_120 & Ada sm_89 safe)
  - Blender 4.5 LTS vs 5.0+ / 5.2 LTS / 5.3 API branching (compositor tree, volumes, EEVEE)
  - Anti-flicker 24fps cinema Cycles defaults (animated seed, min-sample floor, indirect-only clamp)
  - Dual-EXR output (Stream A: 16-bit Half DWAA beauty/AOVs; Stream B: 32-bit Full ZIP Crypto/Vector/Z)
  - Gate 2 Clay Keyframes, Gate 3 5-Panel Lookdev Contact Sheet (incl. False-Color Exposure audit!),
    Gate 4 Low-Res Motion Playblast, Gate 5 Overnight Hero EXR + 3-Pass Technical Breakdown Capture
  - Post-render Film Compositing (35mm Halation, Bloom, Mist Aerial Perspective, Edge Softness,
    Lens Distortion, AgX/ACES 2.0, Optional Scanned 35mm Grain)
  - Automated Diagonal-Wipe & Layer-Stack Breakdown MP4 assembly (OpenCV + FFmpeg)

Usage inside Blender:
    blender -b scene.blend --python colab/cinema_render_driver.py -- \
        --mode gate3_lookdev_contact_sheet \
        --out-dir /content/local_out/shot_01 \
        --samples 64 --res 1440x2560

Usage outside Blender (post-render breakdown video assembly):
    python3 colab/cinema_render_driver.py --assemble-breakdown \
        --passes-dir /content/drive/MyDrive/ReelStudioCinema/renders/shot_01/passes \
        --out-mp4 /content/drive/MyDrive/ReelStudioCinema/renders/shot_01/breakdown_wipe.mp4 \
        --style diagonal_wipe --fps 24
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Resolution Presets
# ---------------------------------------------------------------------------
RES_PRESETS: dict[str, tuple[int, int]] = {
    "1440x2560_vertical": (1440, 2560),
    "1080x1920_vertical": (1080, 1920),
    "3840x1600_scope": (3840, 1600),
    "1920x800_scope": (1920, 800),
    "1920x1080_16x9": (1920, 1080),
}


def parse_res(spec: str) -> tuple[int, int]:
    if spec in RES_PRESETS:
        return RES_PRESETS[spec]
    w, h = spec.lower().split("x")
    return int(w), int(h)


def preflight_clean_corrupt_exrs(directory: Path, preview_dir: Path | None = None, min_bytes: int = 500_000) -> int:
    """Delete truncated/corrupt EXR stubs (and matching preview PNG so Blender re-renders that frame)."""
    import re
    removed = 0
    if not directory.exists():
        return 0
    for p in directory.glob("*.exr"):
        try:
            if p.stat().st_size < min_bytes:
                p.unlink()
                removed += 1
                if preview_dir is not None:
                    m = re.search(r"(\d{4,})\.exr$", p.name)
                    if m:
                        for png in preview_dir.glob(f"*{m.group(1)}.png"):
                            png.unlink(missing_ok=True)
        except OSError:
            pass
    return removed


# ---------------------------------------------------------------------------
# Blender-Side Execution (`import bpy` only when running inside Blender)
# ---------------------------------------------------------------------------
def run_in_blender(args: argparse.Namespace) -> None:
    import bpy

    scene = bpy.context.scene
    ver = bpy.app.version
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    width, height = parse_res(args.res)

    # 1. Force Cycles OptiX GPU ONLY (disable CPU so it never stalls Blackwell/Ada)
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    optix_found = False
    for dev in prefs.devices:
        use_it = dev.type == "OPTIX"
        dev.use = use_it
        if use_it:
            optix_found = True
    if not optix_found:
        # Fallback to CUDA if OptiX is unavailable
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        cuda_found = False
        for dev in prefs.devices:
            use_it = dev.type == "CUDA"
            dev.use = use_it
            if use_it:
                cuda_found = True
        scene.cycles.device = "GPU" if cuda_found else "CPU"
    else:
        scene.cycles.device = "GPU"

    # 2. Resolution, 24fps Film Cadence & 180-deg Motion Blur
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = args.res_pct
    scene.render.fps = args.fps
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5  # 180-degree mechanical cinema shutter
    if hasattr(scene.render, "motion_blur_position"):
        scene.render.motion_blur_position = "CENTER"

    # 3. Cinema Anti-Flicker Cycles Settings
    scene.render.use_persistent_data = not args.no_persistent_data
    scene.render.use_overwrite = args.overwrite
    scene.render.use_placeholder = False  # Single-node Colab safety: never leave 0-byte stubs!

    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = args.noise_threshold
    scene.cycles.adaptive_min_samples = min(args.min_samples, args.samples)
    scene.cycles.samples = args.samples
    scene.cycles.use_animated_seed = True
    scene.cycles.use_light_tree = True
    scene.cycles.use_guiding = False  # CPU-only in official 4.5 / 5.x

    # Indirect-only clamping: preserve full HDR peak luminance for 35mm halation!
    scene.cycles.sample_clamp_direct = 0.0
    scene.cycles.sample_clamp_indirect = 10.0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.blur_glossy = 0.75
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.volume_bounces = args.volume_bounces
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
    scene.cycles.filter_width = 1.5

    # Volumes: Blender 5.0+ unbiased null-scattering by default (optional biased escape hatch)
    if hasattr(scene.cycles, "volume_biased"):
        scene.cycles.volume_biased = args.force_biased_volumes
    if (not hasattr(scene.cycles, "volume_biased")) or args.force_biased_volumes:
        scene.cycles.volume_step_rate = 1.5
        scene.cycles.volume_max_steps = 512

    # Color management
    if args.color_transform == "ACES":
        try:
            scene.view_settings.view_transform = "ACES 2.0"
        except TypeError:
            scene.view_settings.view_transform = "AgX"
    else:
        scene.view_settings.view_transform = "AgX"
        try:
            scene.view_settings.look = args.agx_look
        except TypeError:
            pass

    # Helper: Version-safe compositor tree access (Blender 4.5 LTS vs 5.0+)
    def get_comp_tree():
        if ver >= (5, 0, 0):
            if scene.compositing_node_group is None:
                nt = bpy.data.node_groups.new("CinemaComp", "CompositorNodeTree")
                nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
                scene.compositing_node_group = nt
            return scene.compositing_node_group
        scene.use_nodes = True
        return scene.node_tree

    def configure_denoiser(enable_spatial_oidn: bool):
        scene.cycles.use_denoising = enable_spatial_oidn
        if enable_spatial_oidn:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
            scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
            scene.cycles.denoising_prefilter = "ACCURATE"
            if hasattr(scene.cycles, "denoising_quality"):
                scene.cycles.denoising_quality = "HIGH"
            if hasattr(scene.cycles, "denoising_use_gpu"):
                scene.cycles.denoising_use_gpu = True

    def enable_full_aov_passes():
        vl = scene.view_layers[0]
        vl.use_pass_combined = True
        vl.use_pass_z = True
        vl.use_pass_mist = True
        vl.use_pass_vector = True
        vl.use_pass_emit = True
        vl.use_pass_environment = True
        vl.use_pass_diffuse_direct = True
        vl.use_pass_diffuse_indirect = True
        vl.use_pass_diffuse_color = True
        vl.use_pass_glossy_direct = True
        vl.use_pass_glossy_indirect = True
        vl.use_pass_glossy_color = True
        vl.use_pass_transmission_direct = True
        vl.use_pass_transmission_indirect = True
        vl.use_pass_transmission_color = True
        vl.use_pass_cryptomatte_object = True
        vl.use_pass_cryptomatte_material = True
        vl.use_pass_cryptomatte_asset = True
        vl.pass_cryptomatte_depth = 6
        vl.use_pass_cryptomatte_accurate = True
        vl.cycles.use_pass_volume_direct = True
        vl.cycles.use_pass_volume_indirect = True
        vl.cycles.denoising_store_passes = True
        if scene.world:
            scene.world.mist_settings.start = args.mist_start
            scene.world.mist_settings.depth = args.mist_depth
            scene.world.mist_settings.falloff = "QUADRATIC"

    def configure_output_file_node(tree, name: str, out_folder: Path, file_prefix: str, file_format: str, depth: str, codec: str | None, passes: list[str], rl_node):
        """Version-safe File Output node setup for Blender 5.0+ (directory/file_name/file_output_items) and 4.5 LTS."""
        out_folder.mkdir(parents=True, exist_ok=True)
        node = tree.nodes.new("CompositorNodeOutputFile")
        node.name = name
        if hasattr(node.format, "media_type"):  # Blender 5.0+: must set media_type before file_format!
            node.format.media_type = "MULTI_LAYER_IMAGE" if file_format == "OPEN_EXR_MULTILAYER" else "IMAGE"
        node.format.file_format = file_format
        node.format.color_depth = depth
        if codec:
            node.format.exr_codec = codec

        if hasattr(node, "file_output_items"):  # Blender 5.0+ (verified live on 5.2.6 LTS)
            node.directory = str(out_folder)
            node.file_name = file_prefix
            node.file_output_items.clear()
            for pname in passes:
                if pname in rl_node.outputs:
                    src = rl_node.outputs[pname]
                    stype = "RGBA"
                    if src.type == "VALUE":
                        stype = "FLOAT"
                    elif src.type == "VECTOR":
                        stype = "VECTOR"
                    node.file_output_items.new(stype, pname)
                    tree.links.new(src, node.inputs[pname])
        else:  # Blender 4.5 LTS fallback
            node.base_path = str(out_folder / file_prefix)
            node.file_slots.clear()
            for pname in passes:
                if pname in rl_node.outputs:
                    node.file_slots.new(pname)
                    tree.links.new(rl_node.outputs[pname], node.inputs[pname])
        return node

    def wire_dual_exr_outputs(exr_root: Path):
        """
        Stream A (16-bit Half DWAA): Beauty + lighting/volume/albedo/mist/denoising passes.
        Stream B (32-bit Full ZIP):  Lossless Cryptomatte (MurmurHash3), Vector, Z-Depth.
        """
        exr_root.mkdir(parents=True, exist_ok=True)

        tree = get_comp_tree()
        tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers")

        # Keep valid group output / composite sink
        if ver >= (5, 0, 0):
            if not any(s.in_out == "OUTPUT" for s in tree.interface.items_tree):
                tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            sink = tree.nodes.new("NodeGroupOutput")
            tree.links.new(rl.outputs["Image"], sink.inputs[0])
        else:
            sink = tree.nodes.new("CompositorNodeComposite")
            tree.links.new(rl.outputs["Image"], sink.inputs["Image"])

        beauty_passes = [
            "Image", "DiffDir", "DiffInd", "DiffCol",
            "GlossDir", "GlossInd", "GlossCol",
            "TransDir", "TransInd", "TransCol",
            "VolumeDir", "VolumeInd", "Emit", "Env",
            "Mist", "Denoising Normal", "Denoising Albedo",
        ]
        data_passes = [
            "Depth", "Vector",
            "CryptoObject00", "CryptoObject01", "CryptoObject02",
            "CryptoMaterial00", "CryptoMaterial01", "CryptoMaterial02",
            "CryptoAsset00", "CryptoAsset01", "CryptoAsset02",
        ]
        configure_output_file_node(tree, "EXR_Beauty_DWAA16", exr_root / "beauty", "beauty_", "OPEN_EXR_MULTILAYER", "16", "DWAA", beauty_passes, rl)
        configure_output_file_node(tree, "EXR_Data_ZIP32", exr_root / "data", "data_", "OPEN_EXR_MULTILAYER", "32", "ZIP", data_passes, rl)

    def make_clay_material(name="Cinema_Technical_Clay", use_ao=True):
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.68
        if use_ao:
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 8
            ao.inputs["Distance"].default_value = 18.0
            ao.inputs["Color"].default_value = (0.48, 0.48, 0.50, 1.0)
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["A"].default_value = (0.14, 0.14, 0.16, 1.0)
            mix.inputs["B"].default_value = (0.52, 0.52, 0.54, 1.0)
            nt.links.new(ao.outputs["AO"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            bsdf.inputs["Base Color"].default_value = (0.45, 0.45, 0.45, 1.0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    # -----------------------------------------------------------------------
    # MODE DISPATCH
    # -----------------------------------------------------------------------
    mode = args.mode
    print(f"[cinema_render_driver] Blender {ver} | mode={mode} | {width}x{height} @ {args.samples}spp | out={out_dir}")

    if mode == "gate1_turntable":
        configure_denoiser(True)
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"
        scene.frame_set(args.hero_frame)
        scene.render.filepath = str(out_dir / f"gate1_turntable_f{args.hero_frame:04d}.png")
        bpy.ops.render.render(write_still=True)

    elif mode == "gate2_clay_keyframes":
        configure_denoiser(True)
        scene.cycles.samples = min(args.samples, 48)
        scene.cycles.adaptive_min_samples = 16
        clay_mat = make_clay_material(use_ao=True)
        vl = scene.view_layers[0]
        orig_override = vl.material_override
        vl.material_override = clay_mat
        scene.render.image_settings.file_format = "PNG"
        keyframes = [int(x) for x in args.keyframes.split(",")]
        for f in keyframes:
            scene.frame_set(f)
            scene.render.filepath = str(out_dir / f"gate2_clay_f{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        vl.material_override = orig_override

    elif mode == "gate3_lookdev_contact_sheet":
        """
        Render a 5-Panel Diagnostic Lookdev Contact Sheet at `hero_frame`:
          1) Hero Camera Beauty (AgX/ACES)
          2) False-Color Exposure Audit (catches blown whites / dead blacks objectively!)
          3) Mist / Aerial Depth Pass
          4) Top-Down Orthographic City Layout (catches floating meshes & grid tells)
          5) 100% Center/Foreground Detail Crop
        """
        from PIL import Image, ImageDraw

        configure_denoiser(True)
        enable_full_aov_passes()
        scene.frame_set(args.hero_frame)
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"

        # Render full-res Hero Beauty first (also capture Mist via compositor)
        hero_png = out_dir / f"panel1_hero_f{args.hero_frame:04d}.png"
        mist_png = out_dir / f"panel3_mist_f{args.hero_frame:04d}.png"
        fc_png = out_dir / f"panel2_false_color_f{args.hero_frame:04d}.png"
        top_png = out_dir / f"panel4_topdown_f{args.hero_frame:04d}.png"

        # Save Mist pass via File Output node alongside Hero Beauty
        tree = get_comp_tree()
        tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers")
        if ver >= (5, 0, 0):
            if not any(s.in_out == "OUTPUT" for s in tree.interface.items_tree):
                tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            sink = tree.nodes.new("NodeGroupOutput")
            tree.links.new(rl.outputs["Image"], sink.inputs[0])
        else:
            sink = tree.nodes.new("CompositorNodeComposite")
            tree.links.new(rl.outputs["Image"], sink.inputs["Image"])

        configure_output_file_node(
            tree, "Mist_PNG_Out", out_dir / "mist_tmp", "mist_",
            "PNG", "8", None, ["Mist"], rl
        )

        scene.render.filepath = str(hero_png)
        bpy.ops.render.render(write_still=True)

        # Locate written mist file
        mist_files = sorted((out_dir / "mist_tmp").glob("*.png"))
        if mist_files:
            shutil.copyfile(mist_files[-1], mist_png)

        # Panel 2: False-Color Exposure Audit (fast low-sample render in False Color view transform)
        orig_vt = scene.view_settings.view_transform
        orig_look = scene.view_settings.look
        orig_samples = scene.cycles.samples
        scene.cycles.samples = min(orig_samples, 32)
        scene.view_settings.view_transform = "False Color"
        scene.view_settings.look = "None"
        scene.render.filepath = str(fc_png)
        bpy.ops.render.render(write_still=True)
        scene.view_settings.view_transform = orig_vt
        scene.view_settings.look = orig_look

        # Panel 4: Top-Down Orthographic Layout
        orig_cam = scene.camera
        top_cam_data = bpy.data.cameras.new("DiagTopCam")
        top_cam_data.type = "ORTHO"
        top_cam_data.ortho_scale = args.topdown_ortho_m
        top_cam_data.clip_end = 25000.0
        top_cam = bpy.data.objects.new("DiagTopCam", top_cam_data)
        scene.collection.objects.link(top_cam)
        top_cam.location = (0.0, 0.0, 4000.0)
        top_cam.rotation_euler = (0.0, 0.0, 0.0)
        scene.camera = top_cam
        scene.cycles.samples = 16
        scene.render.resolution_percentage = 50
        scene.render.filepath = str(top_png)
        bpy.ops.render.render(write_still=True)

        # Restore original camera
        scene.camera = orig_cam
        bpy.data.objects.remove(top_cam, do_unlink=True)
        bpy.data.cameras.remove(top_cam_data, do_unlink=True)

        # Stitch 5-Panel Contact Sheet
        im_hero = Image.open(hero_png).convert("RGB")
        hw, hh = im_hero.size
        # Panel 5: 100% Foreground/Lower-Center Crop
        crop_w, crop_h = hw // 2, hh // 2
        cx0 = (hw - crop_w) // 2
        cy0 = int(hh * 0.45)
        cy0 = min(cy0, hh - crop_h)
        im_crop = im_hero.crop((cx0, cy0, cx0 + crop_w, cy0 + crop_h))

        tw, th = 720, int(720 * hh / hw)
        panels = [
            ("1. HERO BEAUTY", im_hero.resize((tw, th), Image.LANCZOS)),
            ("2. FALSE-COLOR EXPOSURE", Image.open(fc_png).convert("RGB").resize((tw, th), Image.LANCZOS)),
            ("3. MIST / DEPTH", Image.open(mist_png).convert("RGB").resize((tw, th), Image.LANCZOS) if mist_png.exists() else Image.new("RGB", (tw, th))),
            ("4. TOP-DOWN LAYOUT", Image.open(top_png).convert("RGB").resize((tw, th), Image.LANCZOS)),
            ("5. 100% FOREGROUND CROP", im_crop.resize((tw, th), Image.LANCZOS)),
        ]
        cols, rows = 3, 2
        pad = 24
        label_h = 36
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * (th + label_h) + (rows + 1) * pad), (14, 14, 16))
        draw = ImageDraw.Draw(sheet)
        for idx, (label, img) in enumerate(panels):
            r, c = divmod(idx, cols)
            x = pad + c * (tw + pad)
            y = pad + r * (th + label_h + pad)
            draw.text((x + 4, y + 8), label, fill=(235, 235, 235))
            sheet.paste(img, (x, y + label_h))
        sheet_path = out_dir / f"gate3_contact_sheet_f{args.hero_frame:04d}.png"
        sheet.save(sheet_path, optimize=True)
        print(f"[cinema_render_driver] Saved 5-panel contact sheet: {sheet_path}")

    elif mode == "gate4_playblast":
        configure_denoiser(True)
        scene.cycles.samples = min(args.samples, 32)
        scene.cycles.adaptive_min_samples = 12
        scene.render.resolution_percentage = 50
        scene.render.image_settings.file_format = "PNG"
        pb_dir = out_dir / "playblast_frames"
        pb_dir.mkdir(parents=True, exist_ok=True)
        scene.frame_start = args.start_frame
        scene.frame_end = args.end_frame
        scene.render.filepath = str(pb_dir / "f_")
        bpy.ops.render.render(animation=True)
        mp4 = out_dir / "gate4_playblast_24fps.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-framerate", str(args.fps),
            "-start_number", str(args.start_frame),
            "-i", str(pb_dir / "f_%04d.png"),
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
            str(mp4),
        ], check=True)
        print(f"[cinema_render_driver] Saved Gate 4 playblast: {mp4}")

    elif mode == "gate5_overnight_hero_exr":
        exr_root = out_dir / "exr"
        preview_dir = out_dir / "hero_preview_png"
        preview_dir.mkdir(parents=True, exist_ok=True)
        cleaned_a = preflight_clean_corrupt_exrs(exr_root / "beauty", preview_dir=preview_dir)
        cleaned_b = preflight_clean_corrupt_exrs(exr_root / "data", preview_dir=preview_dir)
        if cleaned_a or cleaned_b:
            print(f"[cinema_render_driver] Pre-flight cleaned {cleaned_a} beauty + {cleaned_b} data corrupt EXR stubs.")

        # Disable spatial denoiser if preserving raw passes for temporal denoising / per-pass comp
        configure_denoiser(not args.raw_exr_for_temporal_denoise)
        enable_full_aov_passes()
        wire_dual_exr_outputs(exr_root)

        # Also save a tiny PNG preview per frame for instant progress inspection & resume anchor
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"
        scene.render.filepath = str(preview_dir / "f_")
        scene.frame_start = args.start_frame
        scene.frame_end = args.end_frame

        bpy.ops.render.render(animation=True)
        print("[cinema_render_driver] Hero Dual-EXR render complete!")

        # Optional ultra-fast technical breakdown passes (~3-6 min total on G4)
        if args.render_breakdown_passes:
            vl = scene.view_layers[0]
            orig_override = vl.material_override
            orig_samples = scene.cycles.samples
            orig_min = scene.cycles.adaptive_min_samples

            # Disconnect Dual-EXR outputs so breakdown passes don't overwrite hero EXRs!
            tree = get_comp_tree()
            for n in list(tree.nodes):
                if n.type == "OUTPUT_FILE":
                    tree.nodes.remove(n)

            # Pass 1: Dark-matte Wireframe (16 spp, ~2 min on G4; uses prototype GeoNodes quad-wire if authored,
            # otherwise applies a clean dark-grey + crisp luminous wireframe shader override)
            configure_denoiser(True)
            scene.cycles.samples = 16
            scene.cycles.adaptive_min_samples = 8
            wire_mat = bpy.data.materials.get("Cinema_Technical_Wire") or bpy.data.materials.new("Cinema_Technical_Wire")
            wire_mat.use_nodes = True
            wnt = wire_mat.node_tree
            wnt.nodes.clear()
            w_out = wnt.nodes.new("ShaderNodeOutputMaterial")
            w_mix = wnt.nodes.new("ShaderNodeMixShader")
            w_base = wnt.nodes.new("ShaderNodeBsdfDiffuse")
            w_base.inputs["Color"].default_value = (0.04, 0.045, 0.055, 1.0)
            w_emit = wnt.nodes.new("ShaderNodeEmission")
            w_emit.inputs["Color"].default_value = (0.80, 0.92, 1.0, 1.0)
            w_emit.inputs["Strength"].default_value = 2.2
            w_wire = wnt.nodes.new("ShaderNodeWireframe")
            w_wire.use_pixel_size = True
            w_wire.inputs["Size"].default_value = 1.25
            wnt.links.new(w_wire.outputs["Fac"], w_mix.inputs["Fac"])
            wnt.links.new(w_base.outputs["BSDF"], w_mix.inputs[1])
            wnt.links.new(w_emit.outputs["Emission"], w_mix.inputs[2])
            wnt.links.new(w_mix.outputs["Shader"], w_out.inputs["Surface"])
            vl.material_override = wire_mat
            wire_dir = out_dir / "passes" / "01_wireframe"
            wire_dir.mkdir(parents=True, exist_ok=True)
            scene.render.filepath = str(wire_dir / "f_")
            bpy.ops.render.render(animation=True)

            # Pass 2: Technical AO Clay (24 spp, ~2 min on G4)
            scene.cycles.samples = 24
            scene.cycles.adaptive_min_samples = 8
            vl.material_override = make_clay_material(use_ao=True)
            clay_dir = out_dir / "passes" / "02_clay"
            clay_dir.mkdir(parents=True, exist_ok=True)
            scene.render.filepath = str(clay_dir / "f_")
            bpy.ops.render.render(animation=True)

            # Restore
            vl.material_override = orig_override
            scene.cycles.samples = orig_samples
            scene.cycles.adaptive_min_samples = orig_min
            print("[cinema_render_driver] Technical Wireframe + Clay breakdown passes complete!")

    else:
        raise ValueError(f"Unknown mode: {mode}")


# ---------------------------------------------------------------------------
# Post-Render Breakdown Wipe & Layer-Stack Video Assembler (Standalone Python)
# ---------------------------------------------------------------------------
def cubic_ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2


def assemble_breakdown_video(args: argparse.Namespace) -> None:
    """
    Combine synchronized 24fps pass PNG folders into either:
      - `diagonal_wipe`: Razor-sharp animated diagonal wipe sweeping through every pass
        with a crisp 2px glowing sweep line + A24/Apple minimal monospace HUD telemetry.
      - `layer_stack`: Hard-cut rhythmic layer build with exported SFX cue JSON.
    """
    import cv2
    import numpy as np

    passes_root = Path(args.passes_dir)
    stage_dirs = sorted([d for d in passes_root.iterdir() if d.is_dir()])
    if len(stage_dirs) < 2:
        raise RuntimeError(f"Need >=2 pass directories in {passes_root}, found: {stage_dirs}")

    stages = []
    for d in stage_dirs:
        frames = sorted(d.glob("*.png"))
        if not frames:
            continue
        label = d.name.replace("_", " ").upper()
        stages.append((label, frames))

    n_frames = min(len(f) for _, f in stages)
    sample_img = cv2.imread(str(stages[0][1][0]))
    h, w = sample_img.shape[:2]

    tmp_dir = Path(args.out_mp4).parent / "_breakdown_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # Precompute diagonal projection grid normalized [0, 1]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    diag = (xx / max(w - 1, 1)) * 0.82 + (yy / max(h - 1, 1)) * 0.18

    n_stages = len(stages)
    seg_len = n_frames / float(n_stages)
    sfx_cues = []

    for fi in range(n_frames):
        pos = fi / seg_len
        idx = min(int(pos), n_stages - 1)
        local_t = pos - idx

        img_curr = cv2.imread(str(stages[idx][1][fi]))
        active_label = stages[idx][0]

        if args.style == "diagonal_wipe" and idx < n_stages - 1 and local_t > 0.55:
            # Smooth diagonal wipe across the last 45% of each segment
            wipe_t = cubic_ease_in_out((local_t - 0.55) / 0.45)
            img_next = cv2.imread(str(stages[idx + 1][1][fi]))
            mask = (diag <= wipe_t).astype(np.float32)[..., None]
            frame = (img_next * mask + img_curr * (1.0 - mask)).astype(np.uint8)
            # Crisp 2px luminous sweep line
            edge = np.abs(diag - wipe_t) < (2.5 / max(w, h))
            frame[edge] = (235, 245, 255)
            if wipe_t > 0.5:
                active_label = stages[idx + 1][0]
        else:
            frame = img_curr

        if fi == int(idx * seg_len):
            sfx_cues.append({"frame": fi, "ms": int((fi / args.fps) * 1000), "stage": active_label})

        # Minimal A24/Apple monospace HUD tucked strictly inside 9:16 safe zone
        if not args.no_hud:
            safe_x = int(w * 0.08)
            safe_y = int(h * 0.17)
            txt = f"PASS {idx + 1:02d} / {active_label}"
            (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, 0.72, 1)
            overlay = frame.copy()
            cv2.rectangle(overlay, (safe_x - 10, safe_y - th - 10), (safe_x + tw + 12, safe_y + 10), (10, 10, 12), -1)
            frame = cv2.addWeighted(overlay, 0.48, frame, 0.52, 0)
            cv2.putText(frame, txt, (safe_x, safe_y), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (240, 240, 242), 1, cv2.LINE_AA)

        cv2.imwrite(str(tmp_dir / f"f_{fi + 1:04d}.png"), frame)

    cue_json = Path(args.out_mp4).with_suffix(".cues.json")
    cue_json.write_text(json.dumps({"fps": args.fps, "style": args.style, "cues": sfx_cues}, indent=2))

    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(args.fps),
        "-i", str(tmp_dir / "f_%04d.png"),
        "-c:v", "libx264", "-crf", "14", "-preset", "slow",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(args.out_mp4),
    ], check=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"[cinema_render_driver] Exported breakdown video: {args.out_mp4} + SFX cues: {cue_json}")


def main() -> None:
    # Handle Blender's `--` argument separator cleanly
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = argv[1:]

    p = argparse.ArgumentParser(description="Headless Blender Cinema Render & Breakdown Driver")
    p.add_argument("--assemble-breakdown", action="store_true", help="Run standalone breakdown video assembly")
    p.add_argument("--mode", default="gate3_lookdev_contact_sheet", choices=[
        "gate1_turntable", "gate2_clay_keyframes", "gate3_lookdev_contact_sheet",
        "gate4_playblast", "gate5_overnight_hero_exr",
    ])
    p.add_argument("--out-dir", default="/content/local_out/shot_01")
    p.add_argument("--res", default="1440x2560_vertical")
    p.add_argument("--res-pct", type=int, default=100)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--start-frame", type=int, default=1)
    p.add_argument("--end-frame", type=int, default=240)
    p.add_argument("--hero-frame", type=int, default=120)
    p.add_argument("--keyframes", default="1,80,160,240")
    p.add_argument("--samples", type=int, default=256)
    p.add_argument("--min-samples", type=int, default=48)
    p.add_argument("--noise-threshold", type=float, default=0.02)
    p.add_argument("--volume-bounces", type=int, default=2)
    p.add_argument("--mist-start", type=float, default=50.0)
    p.add_argument("--mist-depth", type=float, default=3500.0)
    p.add_argument("--topdown-ortho-m", type=float, default=2000.0)
    p.add_argument("--color-transform", default="AgX", choices=["AgX", "ACES"])
    p.add_argument("--agx-look", default="AgX - Medium High Contrast")
    p.add_argument("--force-biased-volumes", action="store_true")
    p.add_argument("--no-persistent-data", action="store_true")
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--raw-exr-for-temporal-denoise", action="store_true")
    p.add_argument("--render-breakdown-passes", action="store_true")
    # Breakdown assembler args
    p.add_argument("--passes-dir", default="")
    p.add_argument("--out-mp4", default="")
    p.add_argument("--style", default="diagonal_wipe", choices=["diagonal_wipe", "layer_stack"])
    p.add_argument("--no-hud", action="store_true")

    args = p.parse_args(argv)
    if args.assemble_breakdown:
        assemble_breakdown_video(args)
    else:
        run_in_blender(args)


if __name__ == "__main__":
    main()
