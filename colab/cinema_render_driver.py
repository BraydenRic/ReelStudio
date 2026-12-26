#!/usr/bin/env python3
"""
Production-Hardened Headless Blender 5.2 LTS / 5.3 Cinema Render, Finishing & Breakdown Driver.

Audited & hardened for zero silent failures on Colab G4 (96 GB Blackwell) / L4 / local RTX GPUs:
  - Exact Blender 5.x Render Layer pass names ('Diffuse Direct', 'Emission', 'Volume Direct', ...)
    with FAIL-LOUD RuntimeError if any requested pass is missing (never silently skipped!).
  - Pure-Python OpenEXR header/channel inspector (verifies magic bytes, chlist channels, size,
    non-empty payload) + atomic `done/frame_####.done` SHA256 receipts for lossless resume.
  - Fog/Volume-safe Clay & Prototype-level Quad Wireframe passes (hides volumes, fog boxes,
    clouds, gobos & cards, applies neutral studio lighting, restores everything cleanly).
  - Shared Film Finishing Compositor (used identically across Gate 3, Gate 4, Gate 5 & `--mode finish`)
    with restrained halation, soft-knee bloom, Mist lift, AgX/ACES 2.0, and explicit BT.709 FFmpeg tags.
  - 5-Panel Gate 3 Lookdev Contact Sheet: TrueType scaled labels, False Color directly from Hero EXR
    (no wasteful re-render), true 100% pixel crop, and cloud/fog-free Top-Down layout.
  - Gate 4 Playblast + real 10-frame full-res worst-window flicker test MP4.
  - Breakdown Wipe / Layer-Stack assembler (NumPy + Pillow, zero cv2 required): matches strictly by
    frame number, includes the Final Graded Shot with 4-5s climax hold, scaled monospace HUD,
    wipe-aligned SFX cue JSON, local `/tmp` temp frames, and tagged BT.709 output.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any


RES_PRESETS: dict[str, tuple[int, int]] = {
    "1440x2560_vertical": (1440, 2560),
    "1080x1920_vertical": (1080, 1920),
    "3840x1600_scope": (3840, 1600),
    "1920x800_scope": (1920, 800),
    "1920x1080_16x9": (1920, 1080),
}

# Blender 5.0+ canonical Render Layer socket names (verified live on Blender 5.2.6 LTS)
BEAUTY_PASSES_5X = [
    "Image",
    "Diffuse Direct", "Diffuse Indirect", "Diffuse Color",
    "Glossy Direct", "Glossy Indirect", "Glossy Color",
    "Transmission Direct", "Transmission Indirect", "Transmission Color",
    "Volume Direct", "Volume Indirect",
    "Emission", "Environment", "Mist",
    "Denoising Normal", "Denoising Albedo",
]
BEAUTY_PASSES_4X = [
    "Image",
    "DiffDir", "DiffInd", "DiffCol",
    "GlossDir", "GlossInd", "GlossCol",
    "TransDir", "TransInd", "TransCol",
    "VolumeDir", "VolumeInd",
    "Emit", "Env", "Mist",
    "Denoising Normal", "Denoising Albedo",
]
DATA_PASSES_COMMON = [
    "Depth",
    "CryptoObject00", "CryptoObject01", "CryptoObject02",
    "CryptoMaterial00", "CryptoMaterial01", "CryptoMaterial02",
    "CryptoAsset00", "CryptoAsset01", "CryptoAsset02",
]

# FFmpeg flags that eliminate BT.601 color shifts in HD players and tag VUI cleanly as BT.709
FFMPEG_BT709_FLAGS = [
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
    "-colorspace", "bt709",
    "-color_primaries", "bt709",
    "-color_trc", "bt709",
    "-color_range", "tv",
]


def parse_res(spec: str) -> tuple[int, int]:
    if spec in RES_PRESETS:
        return RES_PRESETS[spec]
    w, h = spec.lower().split("x")
    return int(w), int(h)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2) + "\n")
    os.replace(tmp, path)


# ---------------------------------------------------------------------------
# Pure-Python OpenEXR Binary Header & Channel Validator (Zero External Deps)
# ---------------------------------------------------------------------------
def inspect_exr_channels(path: Path) -> set[str]:
    """
    Parse an OpenEXR (single-part or multi-part) binary header and return all channel names.
    Raises ValueError if magic bytes, header structure, or trailing pixel payload are invalid/truncated.
    """
    data = path.read_bytes()
    if len(data) < 64:
        raise ValueError(f"{path.name}: file too small ({len(data)} bytes)")
    magic, version_field = struct.unpack_from("<II", data, 0)
    if magic != 20000630:  # 0x01312f76
        raise ValueError(f"{path.name}: invalid OpenEXR magic 0x{magic:08x}")

    is_multipart = bool(version_field & 0x1000)
    pos = 8
    channels: set[str] = set()

    def read_cstr(buf: bytes, offset: int) -> tuple[str, int]:
        end = buf.index(b"\x00", offset)
        return buf[offset:end].decode("utf-8", errors="replace"), end + 1

    while True:
        # Read one header (terminated by empty attribute name b"\x00")
        if pos >= len(data):
            raise ValueError(f"{path.name}: truncated inside EXR header")
        if data[pos] == 0:
            pos += 1
            break
        while True:
            if pos >= len(data):
                raise ValueError(f"{path.name}: truncated attribute in EXR header")
            if data[pos] == 0:
                pos += 1
                break
            attr_name, pos = read_cstr(data, pos)
            attr_type, pos = read_cstr(data, pos)
            if pos + 4 > len(data):
                raise ValueError(f"{path.name}: truncated attr size for {attr_name}")
            (attr_size,) = struct.unpack_from("<i", data, pos)
            pos += 4
            if attr_size < 0 or pos + attr_size > len(data):
                raise ValueError(f"{path.name}: truncated attr body for {attr_name}")
            if attr_name == "channels" and attr_type == "chlist":
                cpos = pos
                cend = pos + attr_size
                while cpos < cend and data[cpos] != 0:
                    cname, cpos = read_cstr(data, cpos)
                    channels.add(cname)
                    cpos += 16  # pixel_type(4) + pLinear(1) + reserved(3) + xSampling(4) + ySampling(4)
            pos += attr_size
        if not is_multipart:
            break

    # Verify non-empty offset table + pixel payload exists after header
    payload_bytes = len(data) - pos
    if payload_bytes < 1024:
        raise ValueError(f"{path.name}: truncated pixel payload ({payload_bytes} bytes after header)")
    if not channels:
        raise ValueError(f"{path.name}: zero channels parsed from chlist")
    return channels


def validate_exr_frame(path: Path, expected_prefixes: list[str], min_bytes: int = 8_192) -> dict[str, Any]:
    """Validate EXR integrity, file size, and presence of EVERY expected pass prefix."""
    if not path.is_file():
        raise ValueError(f"Missing EXR file: {path}")
    size = path.stat().st_size
    if size < min_bytes:
        raise ValueError(f"{path.name}: size {size} < min_bytes {min_bytes}")
    channels = inspect_exr_channels(path)
    # Channel names look like `Diffuse Direct.R`, `Mist.V`, `Image.R`, `Depth.V`, `CryptoObject00.R`
    found_layers = {c.split(".")[0] for c in channels}
    missing = [p for p in expected_prefixes if p not in found_layers]
    if missing:
        raise ValueError(
            f"{path.name}: missing expected EXR layers {missing}! Found layers: {sorted(found_layers)}"
        )
    return {
        "file": path.name,
        "bytes": size,
        "sha256": sha256_file(path),
        "layers": sorted(found_layers),
        "channel_count": len(channels),
    }


def load_completed_frames(done_dir: Path) -> set[int]:
    """Read verified `frame_####.done` receipts (works across Drive sync without re-downloading EXRs)."""
    completed: set[int] = set()
    if not done_dir.exists():
        return completed
    for p in done_dir.glob("frame_*.done"):
        try:
            rec = json.loads(p.read_text())
            if rec.get("status") == "ok" and isinstance(rec.get("frame"), int):
                completed.add(int(rec["frame"]))
        except Exception:
            continue
    return completed


def find_monospace_font(size: int):
    from PIL import ImageFont
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        "/usr/share/fonts/truetype/ubuntu/UbuntuMono-B.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for fp in candidates:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Blender-Side Helpers & Execution (`import bpy` inside Blender only)
# ---------------------------------------------------------------------------
def run_in_blender(args: argparse.Namespace) -> None:
    import bpy
    import numpy as np

    scene = bpy.context.scene
    ver = bpy.app.version
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    width, height = parse_res(args.res)

    # Gate 5 SHA256 Approval Lock Check (refuses to render if .blend or driver drifted after approval!)
    if args.mode == "gate5_overnight_hero_exr" and args.approval_lock:
        lock_path = Path(args.approval_lock)
        if not lock_path.is_file():
            raise RuntimeError(f"Approval lock missing: {lock_path}")
        lock = json.loads(lock_path.read_text())
        blend_fp = Path(bpy.data.filepath)
        if lock.get("blend_sha256") and blend_fp.is_file():
            actual = sha256_file(blend_fp)
            if actual != lock["blend_sha256"]:
                raise RuntimeError(
                    f"GATE 5 LOCK FAILED: .blend hash changed since approval ({actual[:12]} != {lock['blend_sha256'][:12]})"
                )
        if lock.get("driver_sha256"):
            actual_d = sha256_file(Path(__file__).resolve())
            if actual_d != lock["driver_sha256"]:
                raise RuntimeError("GATE 5 LOCK FAILED: cinema_render_driver.py changed since approval!")
        print(f"[cinema_render_driver] Gate 5 approval lock verified ({lock_path.name}).")

    # 1. GPU-Only Cycles Setup (OptiX preferred -> CUDA -> CPU fallback for local testing)
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    active_backend = "CPU"
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpu_devs = [d for d in prefs.devices if d.type == backend]
            if gpu_devs:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                active_backend = backend
                break
        except Exception:
            continue
    scene.cycles.device = "GPU" if active_backend in ("OPTIX", "CUDA") else "CPU"
    print(f"[cinema_render_driver] Cycles backend={active_backend} device={scene.cycles.device}")

    # Safe compositor device detection (use GPU if libEGL loads, else clean CPU fallback!)
    if hasattr(scene.render, "compositor_device"):
        import ctypes
        try:
            ctypes.CDLL("libEGL.so.1")
            scene.render.compositor_device = "GPU"
        except OSError:
            scene.render.compositor_device = "CPU"

    # 2. Resolution, 24fps Cinema Cadence & 180-deg Mechanical Shutter
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = args.res_pct
    scene.render.fps = args.fps
    scene.render.use_motion_blur = not args.no_motion_blur
    scene.render.motion_blur_shutter = 0.5
    if hasattr(scene.render, "motion_blur_position"):
        scene.render.motion_blur_position = "CENTER"

    # 3. Anti-Flicker Cycles Settings
    scene.render.use_persistent_data = not args.no_persistent_data
    scene.render.use_overwrite = True  # We manage frame skipping explicitly via verified .done receipts!
    scene.render.use_placeholder = False

    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = args.noise_threshold
    scene.cycles.adaptive_min_samples = min(args.min_samples, args.samples)
    scene.cycles.samples = args.samples
    scene.cycles.use_animated_seed = True
    scene.cycles.use_light_tree = True
    scene.cycles.use_guiding = False

    # Indirect-only clamping: keeps full HDR sun/neon peak luminance for physically plausible halation
    scene.cycles.sample_clamp_direct = 0.0
    scene.cycles.sample_clamp_indirect = 10.0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.blur_glossy = 0.75
    scene.cycles.max_bounces = args.max_bounces
    scene.cycles.diffuse_bounces = min(3, args.max_bounces)
    scene.cycles.glossy_bounces = min(4 if args.max_bounces > 5 else 2, args.max_bounces)
    scene.cycles.transmission_bounces = min(6 if args.max_bounces > 5 else 1, args.max_bounces)
    scene.cycles.volume_bounces = args.volume_bounces
    scene.cycles.transparent_max_bounces = 8 if args.max_bounces <= 5 else 12
    scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
    scene.cycles.filter_width = 1.5

    if hasattr(scene.cycles, "volume_biased"):
        scene.cycles.volume_biased = args.force_biased_volumes
    if hasattr(scene.cycles, "volume_step_rate"):
        scene.cycles.volume_step_rate = args.volume_step_rate
    if hasattr(scene.cycles, "volume_max_steps"):
        scene.cycles.volume_max_steps = args.volume_max_steps

    # Color management
    if args.color_transform == "ACES":
        try:
            scene.view_settings.view_transform = "ACES 2.0"
            scene.view_settings.look = "None"
        except TypeError:
            scene.view_settings.view_transform = "AgX"
    else:
        scene.view_settings.view_transform = "AgX"
        try:
            scene.view_settings.look = args.agx_look
        except TypeError:
            pass

    def get_comp_tree():
        if ver >= (5, 0, 0):
            if scene.compositing_node_group is None:
                nt = bpy.data.node_groups.new("CinemaComp", "CompositorNodeTree")
                nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
                scene.compositing_node_group = nt
            return scene.compositing_node_group
        scene.use_nodes = True
        return scene.node_tree

    def ensure_comp_sink(tree):
        if ver >= (5, 0, 0):
            if not any(s.in_out == "OUTPUT" for s in tree.interface.items_tree):
                tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            sink = tree.nodes.new("NodeGroupOutput")
            return sink, sink.inputs[0]
        sink = tree.nodes.new("CompositorNodeComposite")
        return sink, sink.inputs["Image"]

    def build_film_finish_chain(tree, img_socket, mist_socket=None):
        """
        Shared restrained film-finishing chain used identically in Gates 3, 4, 5 previews & `--mode finish`.
        Operates in scene-linear space BEFORE AgX / ACES 2.0 view transform.
        Verified live on Blender 5.2.6 LTS socket API (and compatible with 4.5 LTS).
        """
        if getattr(args, "finish_module", "") and Path(args.finish_module).is_file():
            import importlib.util
            fm_path = Path(args.finish_module).resolve()
            if str(fm_path.parent) not in sys.path:
                sys.path.insert(0, str(fm_path.parent))
            spec = importlib.util.spec_from_file_location("_custom_film_finish", str(fm_path))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod.film_finish(tree, img_socket)

        cur = img_socket

        # 1. Optional subtle Mist aerial-perspective lift (disabled if mist_lift == 0)
        if mist_socket is not None and args.mist_lift > 0.0:
            mc = tuple(float(x) for x in args.mist_color.split(","))
            mist_rgba = (mc[0], mc[1], mc[2], 1.0)
            if ver >= (5, 0, 0):
                mix_mist = tree.nodes.new("ShaderNodeMix")
                mix_mist.data_type = "RGBA"
                mix_mist.blend_type = "ADD"
                mul = tree.nodes.new("ShaderNodeMath")
                mul.operation = "MULTIPLY"
                mul.inputs[1].default_value = args.mist_lift
                tree.links.new(mist_socket, mul.inputs[0])
                fac_in = next(s for s in mix_mist.inputs if s.name == "Factor" and s.type == "VALUE")
                a_in = next(s for s in mix_mist.inputs if s.name == "A" and s.type == "RGBA")
                b_in = next(s for s in mix_mist.inputs if s.name == "B" and s.type == "RGBA")
                out_rgba = next(s for s in mix_mist.outputs if s.name == "Result" and s.type == "RGBA")
                tree.links.new(mul.outputs[0], fac_in)
                tree.links.new(cur, a_in)
                b_in.default_value = mist_rgba
                cur = out_rgba
            else:
                mix_mist = tree.nodes.new("CompositorNodeMixRGB")
                mix_mist.blend_type = "ADD"
                mix_mist.inputs[0].default_value = args.mist_lift
                tree.links.new(cur, mix_mist.inputs[1])
                mix_mist.inputs[2].default_value = mist_rgba
                cur = mix_mist.outputs[0]

        # 2. Restrained optical Bloom / Fog Glow (soft knee, never overcooked)
        if args.bloom_strength > 0.0:
            glare = tree.nodes.new("CompositorNodeGlare")
            if "Type" in glare.inputs:  # Blender 5.0+ socket API
                glare.inputs["Type"].default_value = "Bloom"
                glare.inputs["Quality"].default_value = "High"
                glare.inputs["Threshold"].default_value = 1.6
                glare.inputs["Smoothness"].default_value = 0.3
                glare.inputs["Strength"].default_value = args.bloom_strength
                glare.inputs["Size"].default_value = 0.65
            else:  # Blender 4.5 LTS
                glare.glare_type = "BLOOM" if hasattr(glare, "glare_type") else "FOG_GLOW"
                glare.quality = "HIGH"
                glare.threshold = 1.6
                glare.mix = -0.82
            tree.links.new(cur, glare.inputs["Image"])
            cur = glare.outputs["Image"]

        # 3. Subtle 35mm Film Halation (warm red-orange glow around unclamped highlights > 1.8)
        if args.halation_strength > 0.0:
            h_glare = tree.nodes.new("CompositorNodeGlare")
            if "Type" in h_glare.inputs:  # Blender 5.0+ socket API
                h_glare.inputs["Type"].default_value = "Fog Glow"
                h_glare.inputs["Quality"].default_value = "Medium"
                h_glare.inputs["Threshold"].default_value = 1.8
                h_glare.inputs["Smoothness"].default_value = 0.25
                h_glare.inputs["Tint"].default_value = (1.0, 0.18, 0.03, 1.0)
                h_glare.inputs["Strength"].default_value = args.halation_strength
                h_glare.inputs["Size"].default_value = 0.55
            else:
                h_glare.glare_type = "FOG_GLOW"
                h_glare.quality = "MEDIUM"
                h_glare.threshold = 1.8
                h_glare.mix = -0.88
            tree.links.new(cur, h_glare.inputs["Image"])
            cur = h_glare.outputs["Image"]

        # 4. Very restrained lens distortion / micro edge dispersion (never > 0.008)
        if abs(args.lens_dist) > 0.0 or args.lens_disp > 0.0:
            ld = tree.nodes.new("CompositorNodeLensdist")
            if "Distortion" in ld.inputs:
                ld.inputs["Distortion"].default_value = args.lens_dist
            elif "Distort" in ld.inputs:
                ld.inputs["Distort"].default_value = args.lens_dist
            if "Dispersion" in ld.inputs:
                ld.inputs["Dispersion"].default_value = min(args.lens_disp, 0.008)
            if "Fit" in ld.inputs:
                ld.inputs["Fit"].default_value = True
            elif hasattr(ld, "use_fit"):
                ld.use_fit = True
            tree.links.new(cur, ld.inputs["Image"])
            cur = ld.outputs["Image"]

        return cur

    def configure_denoiser(enable_spatial_oidn: bool):
        scene.cycles.use_denoising = enable_spatial_oidn
        if enable_spatial_oidn:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
            scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
            scene.cycles.denoising_prefilter = "ACCURATE"
            if hasattr(scene.cycles, "denoising_quality"):
                scene.cycles.denoising_quality = "HIGH"
            if hasattr(scene.cycles, "denoising_use_gpu"):
                scene.cycles.denoising_use_gpu = (scene.cycles.device == "GPU")

    def enable_full_aov_passes() -> tuple[list[str], list[str]]:
        vl = scene.view_layers[0]
        vl.use_pass_combined = True
        vl.use_pass_z = True
        vl.use_pass_mist = True
        vl.use_pass_vector = bool(args.no_motion_blur)  # Vector is all-zeros when motion blur is ON!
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

        beauty_list = list(BEAUTY_PASSES_5X if ver >= (5, 0, 0) else BEAUTY_PASSES_4X)
        # Automatically include any scene-defined Light Groups (`Combined_<group>`)
        if hasattr(vl, "lightgroups"):
            for lg in vl.lightgroups:
                beauty_list.append(f"Combined_{lg.name}")
        data_list = list(DATA_PASSES_COMMON)
        if args.no_motion_blur:
            data_list.insert(1, "Vector")
        return beauty_list, data_list

    def configure_output_file_node(
        tree, name: str, out_folder: Path, file_prefix: str,
        file_format: str, depth: str, codec: str | None,
        passes: list[str], rl_node, fail_on_missing: bool = True,
    ):
        """Version-safe File Output setup with FAIL-LOUD check on any missing pass!"""
        out_folder.mkdir(parents=True, exist_ok=True)
        node = tree.nodes.new("CompositorNodeOutputFile")
        node.name = name
        if hasattr(node.format, "media_type"):
            node.format.media_type = "MULTI_LAYER_IMAGE" if file_format == "OPEN_EXR_MULTILAYER" else "IMAGE"
        node.format.file_format = file_format
        node.format.color_depth = depth
        if codec:
            node.format.exr_codec = codec

        missing = [p for p in passes if (p not in rl_node.outputs or not rl_node.outputs[p].enabled)]
        if missing and fail_on_missing:
            available = [o.name for o in rl_node.outputs if o.enabled]
            raise RuntimeError(
                f"FATAL: Requested render passes missing/disabled on RenderLayers: {missing}. "
                f"Available enabled passes: {available}"
            )

        if hasattr(node, "file_output_items"):  # Blender 5.0+
            node.directory = str(out_folder)
            node.file_name = file_prefix
            node.file_output_items.clear()
            for pname in passes:
                src = rl_node.outputs[pname]
                stype = "RGBA"
                if src.type == "VALUE":
                    stype = "FLOAT"
                elif src.type == "VECTOR":
                    stype = "VECTOR"
                item = node.file_output_items.new(stype, pname)
                if pname == "Vector" and hasattr(item, "vector_socket_dimensions"):
                    item.vector_socket_dimensions = 4
                tree.links.new(src, node.inputs[pname])
        else:  # Blender 4.5 LTS
            node.base_path = str(out_folder / file_prefix)
            node.file_slots.clear()
            for pname in passes:
                node.file_slots.new(pname)
                tree.links.new(rl_node.outputs[pname], node.inputs[pname])
        return node

    def is_volume_or_helper_object(obj) -> bool:
        """Identify fog boxes, OpenVDB clouds, atmospheric cards & gobos that MUST be hidden in clay/wire/topdown."""
        if obj.type == "VOLUME":
            return True
        if obj.get("cinema_exclude_clay") or obj.get("cinema_is_atmosphere"):
            return True
        lname = obj.name.lower()
        if any(tok in lname for tok in ("fog", "cloud", "gobo", "mist_card", "steam_card", "vol_domain", "haze")):
            return True
        if obj.type == "MESH":
            # Check if ALL materials on this mesh are volume-only (no Surface shader -> fog box!)
            mats = [slot.material for slot in obj.material_slots if slot.material]
            if mats:
                all_vol_only = True
                for m in mats:
                    if not m.node_tree:
                        all_vol_only = False
                        break
                    out_node = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
                    has_surface = bool(out_node and out_node.inputs["Surface"].is_linked)
                    has_volume = bool(out_node and out_node.inputs["Volume"].is_linked)
                    if has_surface or not has_volume:
                        all_vol_only = False
                        break
                if all_vol_only:
                    return True
        return False

    def save_and_hide_atmosphere_and_lights(add_neutral_rig: bool = True) -> dict[str, Any]:
        """Hide fog cubes, VDB clouds, gobos & cards (and optionally swap to clean neutral studio sun) for Clay/Wire."""
        saved: dict[str, Any] = {"hidden_objs": [], "hidden_lights": [], "world_vol_links": [], "temp_objs": []}
        for obj in bpy.data.objects:
            if is_volume_or_helper_object(obj) and not obj.hide_render:
                obj.hide_render = True
                saved["hidden_objs"].append(obj)
            elif add_neutral_rig and obj.type == "LIGHT" and not obj.hide_render:
                obj.hide_render = True
                saved["hidden_lights"].append(obj)

        # Disconnect world volume temporarily if linked
        if scene.world and scene.world.node_tree:
            wnt = scene.world.node_tree
            wout = next((n for n in wnt.nodes if n.type == "OUTPUT_WORLD"), None)
            if wout and wout.inputs["Volume"].is_linked:
                for lk in list(wout.inputs["Volume"].links):
                    saved["world_vol_links"].append((lk.from_socket, lk.to_socket))
                    wnt.links.remove(lk)

        # Save world background strength and ensure gentle neutral sky fill + crisp key sun
        saved["orig_world"] = scene.world
        if add_neutral_rig:
            neutral_world = bpy.data.worlds.new("Cinema_Neutral_Clay_World")
            if ver < (5, 0, 0):
                neutral_world.use_nodes = True
            wnt = neutral_world.node_tree
            bg = next((n for n in wnt.nodes if n.type == "BACKGROUND"), None)
            if bg:
                bg.inputs["Color"].default_value = (0.28, 0.31, 0.36, 1.0)
                bg.inputs["Strength"].default_value = 0.7
            scene.world = neutral_world
            saved["temp_world"] = neutral_world

            sun_data = bpy.data.lights.new("Cinema_Neutral_Clay_Sun", type="SUN")
            sun_data.energy = 3.2
            sun_data.angle = 0.06
            sun_obj = bpy.data.objects.new("Cinema_Neutral_Clay_Sun", sun_data)
            sun_obj.rotation_euler = (0.72, 0.15, -0.78)
            scene.collection.objects.link(sun_obj)
            saved["temp_objs"].append((sun_obj, sun_data))

        return saved

    def restore_atmosphere_and_lights(saved: dict[str, Any]) -> None:
        for obj in saved.get("hidden_objs", []):
            obj.hide_render = False
        for obj in saved.get("hidden_lights", []):
            obj.hide_render = False
        if "orig_world" in saved:
            scene.world = saved["orig_world"]
        if "temp_world" in saved:
            bpy.data.worlds.remove(saved["temp_world"], do_unlink=True)
        if scene.world and scene.world.node_tree:
            wnt = scene.world.node_tree
            for f_sock, t_sock in saved.get("world_vol_links", []):
                wnt.links.new(f_sock, t_sock)
        for obj, data in saved.get("temp_objs", []):
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.lights.remove(data, do_unlink=True)

    def make_clay_material(name="Cinema_Technical_Clay"):
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        if ver < (5, 0, 0):
            mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.68
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 4  # Fast + clean without 150s kernel stalls
        ao.inputs["Distance"].default_value = 15.0
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (0.14, 0.15, 0.17, 1.0)
        mix.inputs["B"].default_value = (0.56, 0.57, 0.59, 1.0)
        nt.links.new(ao.outputs["AO"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    def make_wireframe_clay_material(name="Cinema_Architectural_Wireframe"):
        """Crisp VFX-reel dark AO clay + distance-aware hairline wireframe (never blows out on 470M micro-tris!)."""
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        if ver < (5, 0, 0):
            mat.use_nodes = True
        if hasattr(mat, "cycles") and hasattr(mat.cycles, "emission_sampling"):
            mat.cycles.emission_sampling = "NONE"
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.62
        bsdf.inputs["Specular IOR Level"].default_value = 0.35

        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 4
        ao.inputs["Distance"].default_value = 2.0
        mix_col = nt.nodes.new("ShaderNodeMix")
        mix_col.data_type = "RGBA"
        mix_col.inputs["A"].default_value = (0.018, 0.021, 0.028, 1.0)
        mix_col.inputs["B"].default_value = (0.115, 0.125, 0.145, 1.0)
        nt.links.new(ao.outputs["AO"], mix_col.inputs["Factor"])
        nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

        # Sleek dark graphite ILM/Weta wireframe: razor-fine world hairline (0.00028m) on all foreground & LOD0 cliffs
        # + crisp amber topographic grid strictly on the far basin & Wadi Rum satellite DEM (Z > 1800m, never blowing out LOD0 cliffs!).
        cam_d = nt.nodes.new("ShaderNodeCameraData")
        far_mask = nt.nodes.new("ShaderNodeMapRange")
        far_mask.clamp = True
        far_mask.inputs["From Min"].default_value = 1800.0
        far_mask.inputs["From Max"].default_value = 3400.0
        far_mask.inputs["To Min"].default_value = 0.0
        far_mask.inputs["To Max"].default_value = 0.65
        nt.links.new(cam_d.outputs["View Z Depth"], far_mask.inputs["Value"])

        wf_near = nt.nodes.new("ShaderNodeWireframe")
        wf_near.use_pixel_size = False
        wf_near.inputs["Size"].default_value = 0.00028
        near_mul = nt.nodes.new("ShaderNodeMath")
        near_mul.operation = "MULTIPLY"
        near_mul.inputs[1].default_value = 0.24
        nt.links.new(wf_near.outputs["Fac"], near_mul.inputs[0])

        wf_far = nt.nodes.new("ShaderNodeWireframe")
        wf_far.use_pixel_size = True
        wf_far.inputs["Size"].default_value = 0.65
        far_mul = nt.nodes.new("ShaderNodeMath")
        far_mul.operation = "MULTIPLY"
        nt.links.new(wf_far.outputs["Fac"], far_mul.inputs[0])
        nt.links.new(far_mask.outputs["Result"], far_mul.inputs[1])

        wf_comb = nt.nodes.new("ShaderNodeMath")
        wf_comb.operation = "MAXIMUM"
        wf_comb.use_clamp = True
        nt.links.new(near_mul.outputs[0], wf_comb.inputs[0])
        nt.links.new(far_mul.outputs[0], wf_comb.inputs[1])

        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1.0, 0.72, 0.32, 1.0)
        em.inputs["Strength"].default_value = 2.2

        msh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(wf_comb.outputs[0], msh.inputs["Fac"])
        nt.links.new(bsdf.outputs["BSDF"], msh.inputs[1])
        nt.links.new(em.outputs["Emission"], msh.inputs[2])
        nt.links.new(msh.outputs["Shader"], out.inputs["Surface"])
        return mat

    def make_quad_wire_gn_group(wire_radius: float = 0.018):
        """True quad wireframe via Geometry Nodes (Mesh -> Mesh to Curve -> Curve to Mesh) preserving clean quads!"""
        gname = "Cinema_QuadWire_GN"
        ng = bpy.data.node_groups.get(gname)
        if ng is not None:
            bpy.data.node_groups.remove(ng)
        ng = bpy.data.node_groups.new(gname, "GeometryNodeTree")
        ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

        gin = ng.nodes.new("NodeGroupInput")
        gout = ng.nodes.new("NodeGroupOutput")
        m2c = ng.nodes.new("GeometryNodeMeshToCurve")
        prof = ng.nodes.new("GeometryNodeCurvePrimitiveCircle")
        prof.inputs["Resolution"].default_value = 4
        prof.inputs["Radius"].default_value = wire_radius
        c2m = ng.nodes.new("GeometryNodeCurveToMesh")
        set_dark = ng.nodes.new("GeometryNodeSetMaterial")
        set_wire = ng.nodes.new("GeometryNodeSetMaterial")
        join = ng.nodes.new("GeometryNodeJoinGeometry")

        mat_dark = bpy.data.materials.get("Cinema_Wire_Body") or bpy.data.materials.new("Cinema_Wire_Body")
        if ver < (5, 0, 0):
            mat_dark.use_nodes = True
        dnt = mat_dark.node_tree
        dnt.nodes.clear()
        d_out = dnt.nodes.new("ShaderNodeOutputMaterial")
        d_bsdf = dnt.nodes.new("ShaderNodeBsdfDiffuse")
        d_bsdf.inputs["Color"].default_value = (0.04, 0.045, 0.055, 1.0)
        dnt.links.new(d_bsdf.outputs["BSDF"], d_out.inputs["Surface"])

        mat_line = bpy.data.materials.get("Cinema_Wire_Edge") or bpy.data.materials.new("Cinema_Wire_Edge")
        if ver < (5, 0, 0):
            mat_line.use_nodes = True
        lnt = mat_line.node_tree
        lnt.nodes.clear()
        l_out = lnt.nodes.new("ShaderNodeOutputMaterial")
        l_emit = lnt.nodes.new("ShaderNodeEmission")
        l_emit.inputs["Color"].default_value = (0.78, 0.90, 1.0, 1.0)
        l_emit.inputs["Strength"].default_value = 2.0
        lnt.links.new(l_emit.outputs["Emission"], l_out.inputs["Surface"])

        set_dark.inputs["Material"].default_value = mat_dark
        set_wire.inputs["Material"].default_value = mat_line

        ng.links.new(gin.outputs["Geometry"], set_dark.inputs["Geometry"])
        ng.links.new(gin.outputs["Geometry"], m2c.inputs["Mesh"])
        ng.links.new(m2c.outputs["Curve"], c2m.inputs["Curve"])
        ng.links.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
        ng.links.new(c2m.outputs["Mesh"], set_wire.inputs["Geometry"])
        ng.links.new(set_dark.outputs["Geometry"], join.inputs["Geometry"])
        ng.links.new(set_wire.outputs["Geometry"], join.inputs["Geometry"])
        ng.links.new(join.outputs["Geometry"], gout.inputs["Geometry"])
        return ng

    def attach_quad_wire_modifiers(wire_radius: float = 0.018) -> list[tuple[Any, str]]:
        """Attach true Quad Wireframe GeoNodes to non-excluded base mesh prototypes (preserves instancing!)."""
        ng = make_quad_wire_gn_group(wire_radius=wire_radius)
        added: list[tuple[Any, str]] = []
        for obj in bpy.data.objects:
            if obj.type != "MESH" or obj.hide_render or is_volume_or_helper_object(obj):
                continue
            # Skip objects that ALREADY host a scatter GeoNodes instancer (attach to prototypes instead!)
            has_gn_instancer = any(m.type == "NODES" for m in obj.modifiers)
            if has_gn_instancer and not obj.get("cinema_quad_wire"):
                continue
            mod = obj.modifiers.new(name="_CinemaQuadWire", type="NODES")
            mod.node_group = ng
            added.append((obj, mod.name))
        return added

    def remove_quad_wire_modifiers(added: list[tuple[Any, str]]) -> None:
        for obj, mname in added:
            m = obj.modifiers.get(mname)
            if m is not None:
                obj.modifiers.remove(m)

    def convert_linear_exr_to_display_png(exr_path: Path, png_path: Path, view_transform: str, look: str = "None") -> None:
        """Convert a linear EXR (e.g., Hero EXR) to a display PNG (AgX or False Color) with ZERO re-render!"""
        img = bpy.data.images.load(str(exr_path), check_existing=False)
        orig_vt = scene.view_settings.view_transform
        orig_look = scene.view_settings.look
        orig_fmt = scene.render.image_settings.file_format
        orig_depth = scene.render.image_settings.color_depth
        try:
            scene.view_settings.view_transform = view_transform
            scene.view_settings.look = look
            scene.render.image_settings.file_format = "PNG"
            scene.render.image_settings.color_depth = "8"
            img.save_render(str(png_path), scene=scene)
        finally:
            scene.view_settings.view_transform = orig_vt
            scene.view_settings.look = orig_look
            scene.render.image_settings.file_format = orig_fmt
            scene.render.image_settings.color_depth = orig_depth
            bpy.data.images.remove(img)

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
        clay_mat = make_clay_material()
        vl = scene.view_layers[0]
        orig_override = vl.material_override
        saved_env = save_and_hide_atmosphere_and_lights(add_neutral_rig=True)
        try:
            vl.material_override = clay_mat
            scene.render.image_settings.file_format = "PNG"
            for f in [int(x) for x in args.keyframes.split(",")]:
                scene.frame_set(f)
                scene.render.filepath = str(out_dir / f"gate2_clay_f{f:04d}.png")
                bpy.ops.render.render(write_still=True)
        finally:
            vl.material_override = orig_override
            restore_atmosphere_and_lights(saved_env)

    elif mode == "gate3_lookdev_contact_sheet":
        """
        5-Panel Diagnostic Lookdev Contact Sheet (shared film comp + zero wasted False-Color re-render):
          1) Hero Beauty (through the EXACT same film finishing compositor as Gate 5!)
          2) False-Color Exposure Audit (derived directly from Hero EXR buffer -> 0 extra render seconds!)
          3) Mist / Aerial Depth Pass
          4) Fog-Free Top-Down Orthographic City Layout
          5) True 100% Native-Pixel Foreground Detail Crop (zero scaling distortion!)
        """
        from PIL import Image, ImageDraw

        configure_denoiser(True)
        enable_full_aov_passes()
        scene.frame_set(args.hero_frame)

        hero_exr = out_dir / f"panel1_hero_f{args.hero_frame:04d}.exr"
        hero_png = out_dir / f"panel1_hero_f{args.hero_frame:04d}.png"
        fc_png = out_dir / f"panel2_false_color_f{args.hero_frame:04d}.png"
        mist_png = out_dir / f"panel3_mist_f{args.hero_frame:04d}.png"
        top_png = out_dir / f"panel4_topdown_f{args.hero_frame:04d}.png"

        # Wire shared film finishing comp + Mist PNG export
        tree = get_comp_tree()
        tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers")
        finished_sock = build_film_finish_chain(tree, rl.outputs["Image"], rl.outputs.get("Mist"))
        _, sink_in = ensure_comp_sink(tree)
        tree.links.new(finished_sock, sink_in)

        mist_node = configure_output_file_node(
            tree, "Mist_PNG_Out", out_dir / "mist_tmp", "mist_",
            "PNG", "8", None, ["Mist"], rl, fail_on_missing=True,
        )

        # Render Hero once as 16-bit Half EXR (captures exact linear buffer for BOTH Hero PNG & False Color!)
        scene.render.image_settings.file_format = "OPEN_EXR"
        scene.render.image_settings.color_depth = "16"
        scene.render.image_settings.exr_codec = "DWAA"
        scene.render.filepath = str(hero_exr)
        bpy.ops.render.render(write_still=True)

        # Remove Mist output node immediately so Top-Down pass doesn't overwrite Mist!
        tree.nodes.remove(mist_node)
        mist_files = sorted((out_dir / "mist_tmp").glob("*.png"))
        if mist_files:
            shutil.copyfile(mist_files[-1], mist_png)

        # Derive Panel 1 (Hero Display PNG) & Panel 2 (False Color Exposure Audit) straight from Hero EXR!
        convert_linear_exr_to_display_png(
            hero_exr, hero_png,
            view_transform=scene.view_settings.view_transform,
            look=scene.view_settings.look,
        )
        convert_linear_exr_to_display_png(hero_exr, fc_png, view_transform="False Color", look="None")

        # Panel 4: Fog-Free Top-Down Orthographic Layout (hide volumes/clouds/gobos!)
        orig_cam = scene.camera
        saved_top = save_and_hide_atmosphere_and_lights(add_neutral_rig=True)
        top_cam_data = bpy.data.cameras.new("DiagTopCam")
        top_cam_data.type = "ORTHO"
        top_cam_data.ortho_scale = args.topdown_ortho_m
        top_cam_data.clip_end = 25000.0
        top_cam = bpy.data.objects.new("DiagTopCam", top_cam_data)
        scene.collection.objects.link(top_cam)
        top_cam.location = (0.0, 0.0, 4000.0)
        top_cam.rotation_euler = (0.0, 0.0, 0.0)
        try:
            scene.camera = top_cam
            scene.cycles.samples = 16
            scene.render.resolution_percentage = 50
            scene.render.image_settings.file_format = "PNG"
            scene.render.image_settings.color_depth = "8"
            scene.render.filepath = str(top_png)
            bpy.ops.render.render(write_still=True)
        finally:
            scene.camera = orig_cam
            bpy.data.objects.remove(top_cam, do_unlink=True)
            bpy.data.cameras.remove(top_cam_data, do_unlink=True)
            restore_atmosphere_and_lights(saved_top)
            scene.render.resolution_percentage = args.res_pct

        # Stitch 5-Panel Contact Sheet with crisp scaled TrueType labels & true 1:1 native crop
        im_hero = Image.open(hero_png).convert("RGB")
        hw, hh = im_hero.size
        tw = max(480, min(720, hw))
        th = max(270, int(tw * hh / hw))

        # True 100% 1:1 pixel crop centered on lower-mid foreground (clipped to source bounds)
        cw, ch = min(tw, hw), min(th, hh)
        cx0 = max(0, (hw - cw) // 2)
        cy0 = max(0, min(int(hh * 0.48), hh - ch))
        im_crop = im_hero.crop((cx0, cy0, cx0 + cw, cy0 + ch))
        if im_crop.size != (tw, th):
            canvas_crop = Image.new("RGB", (tw, th), (10, 10, 12))
            canvas_crop.paste(im_crop, ((tw - cw) // 2, (th - ch) // 2))
            im_crop = canvas_crop

        panels = [
            ("1. HERO BEAUTY (SHARED FILM COMP)", im_hero.resize((tw, th), Image.LANCZOS)),
            ("2. FALSE-COLOR EXPOSURE AUDIT", Image.open(fc_png).convert("RGB").resize((tw, th), Image.LANCZOS)),
            ("3. MIST / DEPTH PASS", Image.open(mist_png).convert("RGB").resize((tw, th), Image.LANCZOS) if mist_png.exists() else Image.new("RGB", (tw, th))),
            ("4. FOG-FREE TOP-DOWN LAYOUT", Image.open(top_png).convert("RGB").resize((tw, th), Image.LANCZOS)),
            ("5. TRUE 100% PIXEL CROP (1:1)", im_crop),
        ]
        cols, rows = 3, 2
        pad = 28
        font_sz = max(20, int(tw * 0.032))
        font = find_monospace_font(font_sz)
        label_h = font_sz + 18
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * (th + label_h) + (rows + 1) * pad), (14, 14, 16))
        draw = ImageDraw.Draw(sheet)
        for idx, (label, img) in enumerate(panels):
            r, c = divmod(idx, cols)
            x = pad + c * (tw + pad)
            y = pad + r * (th + label_h + pad)
            draw.text((x + 4, y + 6), label, fill=(242, 242, 244), font=font)
            sheet.paste(img, (x, y + label_h))
        sheet_path = out_dir / f"gate3_contact_sheet_f{args.hero_frame:04d}.png"
        sheet.save(sheet_path, optimize=True)
        print(f"[cinema_render_driver] Saved 5-panel contact sheet: {sheet_path}")

    elif mode == "gate4_playblast":
        """
        Gate 4 Motion Sanity Check:
          A) Low-res (50%) 24fps playblast through the shared film compositor (clean versioned folder!)
          B) Optional real 10-frame FULL-RES (100%) worst-window crop MP4 for temporal flicker auditing!
        """
        configure_denoiser(True)
        enable_full_aov_passes()
        tree = get_comp_tree()
        tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers")
        finished_sock = build_film_finish_chain(tree, rl.outputs["Image"], rl.outputs.get("Mist"))
        _, sink_in = ensure_comp_sink(tree)
        tree.links.new(finished_sock, sink_in)

        pb_dir = out_dir / "playblast_frames"
        if pb_dir.exists():
            shutil.rmtree(pb_dir)  # Never reuse stale frames from an older Gate 4 run!
        pb_dir.mkdir(parents=True, exist_ok=True)

        scene.cycles.samples = min(args.samples, 32)
        scene.cycles.adaptive_min_samples = min(12, scene.cycles.samples)
        scene.render.resolution_percentage = 50
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"
        for f in range(args.start_frame, args.end_frame + 1):
            scene.frame_set(f)
            scene.render.filepath = str(pb_dir / f"f_{f:04d}.png")
            bpy.ops.render.render(write_still=True)

        mp4 = out_dir / "gate4_playblast_24fps.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-framerate", str(args.fps),
            "-start_number", str(args.start_frame),
            "-i", str(pb_dir / "f_%04d.png"),
            *FFMPEG_BT709_FLAGS,
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(mp4),
        ], check=True)
        print(f"[cinema_render_driver] Saved BT.709 Gate 4 playblast: {mp4}")

        # Full-res temporal flicker test on a bounded border crop (e.g. 10 frames of finest window grid)
        if args.flicker_frames > 0:
            fl_dir = out_dir / "flicker_crop_frames"
            if fl_dir.exists():
                shutil.rmtree(fl_dir)
            fl_dir.mkdir(parents=True, exist_ok=True)
            scene.cycles.samples = args.samples
            scene.cycles.adaptive_min_samples = min(args.min_samples, args.samples)
            scene.render.resolution_percentage = 100
            scene.render.use_border = True
            scene.render.use_crop_to_border = True
            bx0, by0, bx1, by1 = [float(v) for v in args.flicker_border.split(",")]
            scene.render.border_min_x, scene.render.border_min_y = bx0, by0
            scene.render.border_max_x, scene.render.border_max_y = bx1, by1
            fl_end = min(args.end_frame, args.hero_frame + args.flicker_frames - 1)
            for f in range(args.hero_frame, fl_end + 1):
                scene.frame_set(f)
                scene.render.filepath = str(fl_dir / f"f_{f:04d}.png")
                bpy.ops.render.render(write_still=True)
            scene.render.use_border = False
            scene.render.use_crop_to_border = False
            fl_mp4 = out_dir / "gate4_flicker_test_100pct.mp4"
            fl_vf = (
                "crop=trunc(iw/2)*2:trunc(ih/2)*2,"
                "scale=out_color_matrix=bt709:out_range=tv,"
                "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
            )
            subprocess.run([
                "ffmpeg", "-y", "-framerate", str(args.fps),
                "-start_number", str(args.hero_frame),
                "-i", str(fl_dir / "f_%04d.png"),
                "-vf", fl_vf,
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                str(fl_mp4),
            ], check=True)
            print(f"[cinema_render_driver] Saved 100% temporal flicker crop test: {fl_mp4}")

    elif mode == "gate5_overnight_hero_exr":
        """
        Bulletproof frame-by-frame Gate 5 Overnight Dual-EXR Render:
          - Fails loudly if any of the 17+ lighting/volume/albedo/crypto passes are missing.
          - Validates EVERY beauty & data EXR's binary chlist header + size + payload per frame.
          - Writes atomic `done/frame_####.done` SHA256 receipt LAST; resume ONLY skips verified `.done` frames!
          - Also renders fog-free Quad Wireframe (`01_wireframe`), AO Clay (`02_clay`),
            and optional true No-Fog Beauty (`03_nofog`) + Final Graded PNGs (`99_final_grade`)!
        """
        exr_root = out_dir / "exr"
        beauty_dir = exr_root / "beauty"
        data_dir = exr_root / "data"
        done_dir = out_dir / "done"
        final_png_dir = out_dir / "passes" / "99_final_grade"
        for d in (beauty_dir, data_dir, done_dir, final_png_dir):
            d.mkdir(parents=True, exist_ok=True)

        # Resume check: combine local `.done` + remote Drive `.done` (never re-downloads 30-50GB of EXRs!)
        done_frames = load_completed_frames(done_dir)
        if args.resume_done_dir:
            done_frames |= load_completed_frames(Path(args.resume_done_dir))

        configure_denoiser(not args.raw_exr_for_temporal_denoise)
        beauty_passes, data_passes = enable_full_aov_passes()

        # Build shared film finishing comp on the main Composite/GroupOutput AND dual EXR outputs!
        tree = get_comp_tree()
        tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers")
        finished_sock = build_film_finish_chain(tree, rl.outputs["Image"], rl.outputs.get("Mist"))
        _, sink_in = ensure_comp_sink(tree)
        tree.links.new(finished_sock, sink_in)

        b_node = configure_output_file_node(
            tree, "EXR_Beauty_DWAA16", beauty_dir, "beauty_####",
            "OPEN_EXR_MULTILAYER", "16", "DWAA", beauty_passes, rl, fail_on_missing=True,
        )
        d_node = configure_output_file_node(
            tree, "EXR_Data_ZIP32", data_dir, "data_####",
            "OPEN_EXR_MULTILAYER", "32", "ZIP", data_passes, rl, fail_on_missing=True,
        )

        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"

        rendered_count = 0
        skipped_count = 0
        for f in range(args.start_frame, args.end_frame + 1):
            if f in done_frames:
                # If local files exist, verify integrity too; if already offloaded to Drive, trust `.done` receipt
                b_local = beauty_dir / f"beauty_{f:04d}.exr"
                d_local = data_dir / f"data_{f:04d}.exr"
                if (not b_local.exists() and not d_local.exists() and args.resume_done_dir):
                    skipped_count += 1
                    continue
                try:
                    validate_exr_frame(b_local, beauty_passes, min_bytes=args.min_exr_bytes)
                    validate_exr_frame(d_local, data_passes, min_bytes=args.min_exr_bytes)
                    skipped_count += 1
                    continue
                except Exception as exc:
                    print(f"[cinema_render_driver] Frame {f:04d} local EXR failed validation ({exc}); re-rendering!")
                    (done_dir / f"frame_{f:04d}.done").unlink(missing_ok=True)

            scene.frame_set(f)
            # In Blender 5.2+ `write_still=True` uses `file_name` literally -> set exact frame name per frame!
            if hasattr(b_node, "file_name"):
                b_node.file_name = f"beauty_{f:04d}"
                d_node.file_name = f"data_{f:04d}"
            final_png = final_png_dir / f"f_{f:04d}.png"
            scene.render.filepath = str(final_png)
            t_f = time.time()
            bpy.ops.render.render(write_still=True)

            # Locate and strictly validate BOTH Dual-EXRs (channel list + non-empty payload + SHA256!)
            b_exr = beauty_dir / f"beauty_{f:04d}.exr"
            d_exr = data_dir / f"data_{f:04d}.exr"
            b_info = validate_exr_frame(b_exr, beauty_passes, min_bytes=args.min_exr_bytes)
            d_info = validate_exr_frame(d_exr, data_passes, min_bytes=args.min_exr_bytes)
            if not final_png.is_file() or final_png.stat().st_size < 1024:
                raise RuntimeError(f"Missing/empty graded preview PNG: {final_png}")

            receipt = {
                "status": "ok",
                "frame": f,
                "elapsed_sec": round(time.time() - t_f, 2),
                "beauty_exr": b_info,
                "data_exr": d_info,
                "final_png": {"file": final_png.name, "bytes": final_png.stat().st_size, "sha256": sha256_file(final_png)},
            }
            atomic_write_json(done_dir / f"frame_{f:04d}.done", receipt)
            rendered_count += 1
            print(
                f"[cinema_render_driver] Frame {f:04d} OK ({receipt['elapsed_sec']}s) | "
                f"beauty={b_info['bytes']//1024}KB ({len(b_info['layers'])} layers) | "
                f"data={d_info['bytes']//1024}KB ({len(d_info['layers'])} layers)"
            )

        print(f"[cinema_render_driver] Hero Dual-EXR complete! rendered={rendered_count}, skipped_verified={skipped_count}")

        # Breakdown passes (fog/volume-safe, neutral-lit, prototype Quad Wireframe + Technical AO Clay + optional True No-Fog)
        if args.render_breakdown_passes:
            vl = scene.view_layers[0]
            orig_override = vl.material_override
            orig_samples = scene.cycles.samples
            orig_min = scene.cycles.adaptive_min_samples

            # Disconnect Dual-EXR outputs & simplify compositor so breakdown passes never clobber Hero EXRs!
            tree = get_comp_tree()
            tree.nodes.clear()
            rl_b = tree.nodes.new("CompositorNodeRLayers")
            _, sink_b = ensure_comp_sink(tree)
            tree.links.new(rl_b.outputs["Image"], sink_b)

            configure_denoiser(True)
            scene.render.image_settings.file_format = "PNG"
            scene.render.image_settings.color_depth = "8"

            # Pass 01: True Quad Wireframe (fog/volume/cloud/gobo hidden + prototype GeoNodes quad-wires!)
            wire_dir = out_dir / "passes" / "01_wireframe"
            wire_dir.mkdir(parents=True, exist_ok=True)
            saved_env = save_and_hide_atmosphere_and_lights(add_neutral_rig=True)
            wire_mods = attach_quad_wire_modifiers(wire_radius=args.wire_radius)
            try:
                scene.cycles.samples = 16
                scene.cycles.adaptive_min_samples = 8
                for f in range(args.start_frame, args.end_frame + 1):
                    out_p = wire_dir / f"f_{f:04d}.png"
                    if out_p.is_file() and out_p.stat().st_size > 1024:
                        continue
                    scene.frame_set(f)
                    scene.render.filepath = str(out_p)
                    bpy.ops.render.render(write_still=True)
            finally:
                remove_quad_wire_modifiers(wire_mods)
                restore_atmosphere_and_lights(saved_env)

            # Pass 02: Fog-Free Neutral-Lit AO Clay
            clay_dir = out_dir / "passes" / "02_clay"
            clay_dir.mkdir(parents=True, exist_ok=True)
            saved_clay = save_and_hide_atmosphere_and_lights(add_neutral_rig=True)
            try:
                scene.cycles.samples = 24
                scene.cycles.adaptive_min_samples = 8
                vl.material_override = make_clay_material()
                for f in range(args.start_frame, args.end_frame + 1):
                    out_p = clay_dir / f"f_{f:04d}.png"
                    if out_p.is_file() and out_p.stat().st_size > 1024:
                        continue
                    scene.frame_set(f)
                    scene.render.filepath = str(out_p)
                    bpy.ops.render.render(write_still=True)
            finally:
                vl.material_override = orig_override
                restore_atmosphere_and_lights(saved_clay)

            # Pass 03 (Optional): True No-Fog Shaded Beauty (real atmospheric transmittance comparison!)
            if args.render_nofog_pass:
                nofog_dir = out_dir / "passes" / "03_shaded_no_fog"
                nofog_dir.mkdir(parents=True, exist_ok=True)
                saved_nf = save_and_hide_atmosphere_and_lights(add_neutral_rig=False)
                try:
                    scene.cycles.samples = max(48, orig_samples // 4)
                    scene.cycles.adaptive_min_samples = 16
                    for f in range(args.start_frame, args.end_frame + 1):
                        out_p = nofog_dir / f"f_{f:04d}.png"
                        if out_p.is_file() and out_p.stat().st_size > 1024:
                            continue
                        scene.frame_set(f)
                        scene.render.filepath = str(out_p)
                        bpy.ops.render.render(write_still=True)
                finally:
                    restore_atmosphere_and_lights(saved_nf)

            scene.cycles.samples = orig_samples
            scene.cycles.adaptive_min_samples = orig_min
            print("[cinema_render_driver] Fog-free Quad Wireframe + Clay breakdown passes complete!")

    elif mode == "finish":
        """
        Dedicated EXR -> Shared Film Finishing Compositor -> Tagged BT.709 Master MP4 stage.
        Re-grade / tweak halation, bloom, mist lift & AgX/ACES from saved EXRs with ZERO Cycles re-render!
        """
        exr_beauty_dir = Path(args.exr_dir) if args.exr_dir else (out_dir / "exr" / "beauty")
        exr_files = sorted(exr_beauty_dir.glob("beauty_*.exr"))
        if not exr_files:
            raise RuntimeError(f"No beauty_*.exr files found in {exr_beauty_dir}")

        graded_dir = out_dir / "passes" / "99_final_grade"
        graded_dir.mkdir(parents=True, exist_ok=True)

        # Strip 3D scene geometry & world (preserving view_settings AgX/exposure!) so compositor-only
        # EXR finishing runs in ~0.4s/frame with ZERO redundant 3D Cycles raytracing!
        for _obj in list(bpy.data.objects):
            bpy.data.objects.remove(_obj, do_unlink=True)
        scene.world = None
        scene.cycles.samples = 1

        # Build headless EXR-loading compositor graph using the EXACT shared film finishing chain!
        tree = get_comp_tree()
        tree.nodes.clear()
        img_node = tree.nodes.new("CompositorNodeImage")
        sink_node, sink_in = ensure_comp_sink(tree)

        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "16"

        first_num = None
        for exr_p in exr_files:
            m = re.search(r"(\d{4,})\.exr$", exr_p.name)
            fnum = int(m.group(1)) if m else 1
            if first_num is None:
                first_num = fnum
            bl_img = bpy.data.images.load(str(exr_p), check_existing=False)
            try:
                img_node.image = bl_img
                # Guard against lazy-loaded Multi-Layer EXR reporting (0, 0) -> never clamp to 4x4!
                ew, eh = bl_img.size[0], bl_img.size[1]
                if ew >= 16 and eh >= 16:
                    scene.render.resolution_x = ew
                    scene.render.resolution_y = eh
                else:
                    scene.render.resolution_x = width
                    scene.render.resolution_y = height
                scene.render.resolution_percentage = 100
                img_sock = img_node.outputs["Image"] if "Image" in img_node.outputs else img_node.outputs[0]
                mist_sock = img_node.outputs["Mist"] if "Mist" in img_node.outputs else None
                # Rebuild chain cleanly per frame without leaking orphan nodes across 240 frames!
                for lk in list(tree.links):
                    tree.links.remove(lk)
                for nd in list(tree.nodes):
                    if nd not in (img_node, sink_node):
                        tree.nodes.remove(nd)
                finished_sock = build_film_finish_chain(tree, img_sock, mist_sock)
                tree.links.new(finished_sock, sink_in)
                scene.frame_set(fnum)
                scene.render.filepath = str(graded_dir / f"f_{fnum:04d}.png")
                # Render compositor only (fast, zero 3D Cycles raytracing if using empty view layer or render)
                bpy.ops.render.render(write_still=True)
            finally:
                bpy.data.images.remove(bl_img)

        master_mp4 = out_dir / "master_bt709_24fps.mp4"
        grain_vf = (
            "scale=out_color_matrix=bt709:out_range=tv,"
            "noise=alls=2:allf=t+u,"
            "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
        )
        subprocess.run([
            "ffmpeg", "-y", "-framerate", str(args.fps),
            "-start_number", str(first_num or 1),
            "-i", str(graded_dir / "f_%04d.png"),
            "-vf", grain_vf,
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-c:v", "libx264", "-crf", "13", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(master_mp4),
        ], check=True)
        print(f"[cinema_render_driver] Finished BT.709 Master MP4: {master_mp4}")

    elif mode == "progressive_layers":
        """
        Render frame-sliced progressive world-building stages for the viral 'How This Scene Was Built' video.
        Reads `--stage-plan <json>` describing each layer's enabled collections, clay/atmosphere flags,
        sample count, and exact `[frame_start, frame_end]` slice (resumes cleanly on existing PNGs).
        """
        if not args.stage_plan or not Path(args.stage_plan).is_file():
            raise RuntimeError("--mode progressive_layers requires an existing --stage-plan JSON file!")
        plan = json.loads(Path(args.stage_plan).read_text())
        stages = plan.get("stages", [])
        if not stages:
            raise RuntimeError("Stage plan contains zero stages.")

        vl = scene.view_layers[0]
        orig_override = vl.material_override
        orig_samples = scene.cycles.samples
        orig_min = scene.cycles.adaptive_min_samples
        orig_col_states = {c.name: c.hide_render for c in bpy.data.collections}

        # Wire compositor (clean pass-through or shared film comp per stage — skip heavy 27-AOV EXR buffers!)
        configure_denoiser(True)
        if any(st.get("use_film_comp", False) for st in stages):
            scene.view_layers[0].use_pass_mist = True
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"

        try:
            for st in stages:
                if st.get("use_hero_final"):
                    continue  # Final stage reuses already-rendered `passes/99_final_grade`!
                sdir = out_dir / "passes" / st["dir"]
                sdir.mkdir(parents=True, exist_ok=True)
                f0 = int(st.get("frame_start", args.start_frame))
                f1 = int(st.get("frame_end", args.end_frame))
                enabled_cols = set(st.get("collections", []))
                always_keep = set(plan.get("always_keep_collections", ["00_Cameras_Lights"]))

                # Toggle top-level managed collections strictly per stage
                managed = set(plan.get("managed_collections", []))
                for cname in managed:
                    col = bpy.data.collections.get(cname)
                    if col is not None:
                        col.hide_render = (cname not in enabled_cols and cname not in always_keep)

                # Optional per-stage object name prefix hiding (e.g. reveal Hero_Figure on its own pop beat!)
                hide_prefixes = tuple(st.get("hide_name_prefixes", []))
                saved_obj_hide: list[tuple[Any, bool]] = []
                if hide_prefixes:
                    for ob in bpy.data.objects:
                        if ob.name.startswith(hide_prefixes):
                            saved_obj_hide.append((ob, ob.hide_render))
                            ob.hide_render = True

                # Optional city build-in custom property animation hook
                if "city_build_factor" in st:
                    scene["city_build_override"] = float(st["city_build_factor"])
                elif "city_build_override" in scene:
                    scene["city_build_override"] = -1000.0
                scene.update_tag()

                # Wire clean compositor (optional film comp for late stages)
                tree = get_comp_tree()
                tree.nodes.clear()
                rl_s = tree.nodes.new("CompositorNodeRLayers")
                _, sink_s = ensure_comp_sink(tree)
                if st.get("use_film_comp", False):
                    fin = build_film_finish_chain(tree, rl_s.outputs["Image"], rl_s.outputs.get("Mist"))
                    tree.links.new(fin, sink_s)
                else:
                    tree.links.new(rl_s.outputs["Image"], sink_s)

                hide_atmo = bool(st.get("hide_atmosphere", False))
                use_clay = bool(st.get("use_clay", False))
                use_wire = bool(st.get("use_wireframe", False))
                use_wire_shader = bool(st.get("use_wireframe_shader", False))
                saved_env = save_and_hide_atmosphere_and_lights(add_neutral_rig=use_clay or use_wire or use_wire_shader) if (hide_atmo or use_clay or use_wire or use_wire_shader) else None
                wire_mods = attach_quad_wire_modifiers(wire_radius=args.wire_radius) if use_wire else []
                # Disable render-time MicroDisp adaptive subdivision during wireframe shader pass so Cycles renders
                # clean sculpted quad topology instead of sub-millimeter micro-tris turning the foreground cream!
                saved_microdisp: list[tuple[Any, bool]] = []
                if use_wire_shader:
                    for ob in bpy.data.objects:
                        for md in ob.modifiers:
                            if md.type == "SUBSURF" and (md.name == "MicroDisp" or getattr(md, "use_adaptive_subdivision", False)):
                                saved_microdisp.append((md, md.show_render))
                                md.show_render = False
                try:
                    if use_wire_shader:
                        vl.material_override = make_wireframe_clay_material()
                    elif use_clay:
                        vl.material_override = make_clay_material()
                    else:
                        vl.material_override = None
                    scene.cycles.samples = int(st.get("samples", 32))
                    scene.cycles.adaptive_min_samples = min(12, scene.cycles.samples)
                    rendered = 0
                    for f in range(f0, f1 + 1):
                        out_p = sdir / f"f_{f:04d}.png"
                        if out_p.is_file() and out_p.stat().st_size > 2048:
                            continue
                        scene.frame_set(f)
                        scene.render.filepath = str(out_p)
                        bpy.ops.render.render(write_still=True)
                        rendered += 1
                    print(f"[progressive_layers] Stage '{st['dir']}' ({f0}..{f1}) complete! rendered={rendered}")
                finally:
                    if wire_mods:
                        remove_quad_wire_modifiers(wire_mods)
                    for md, prev_sr in saved_microdisp:
                        md.show_render = prev_sr
                    for ob, prev_h in saved_obj_hide:
                        ob.hide_render = prev_h
                    vl.material_override = orig_override
                    if saved_env is not None:
                        restore_atmosphere_and_lights(saved_env)
        finally:
            for cname, prev_hide in orig_col_states.items():
                col = bpy.data.collections.get(cname)
                if col is not None:
                    col.hide_render = prev_hide
            vl.material_override = orig_override
            scene.cycles.samples = orig_samples
            scene.cycles.adaptive_min_samples = orig_min

    else:
        raise ValueError(f"Unknown mode: {mode}")


# ---------------------------------------------------------------------------
# Post-Render Breakdown Wipe & Layer-Stack Video Assembler (NumPy + Pillow)
# ---------------------------------------------------------------------------
def cubic_ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2


def clean_stage_label(dirname: str) -> str:
    """Turn '01_wireframe' -> 'WIREFRAME', '99_final_grade' -> 'FINAL COMPOSITE' (no duplicate numbering!)."""
    stripped = re.sub(r"^\d+[_-]+", "", dirname).replace("_", " ").strip().upper()
    if stripped in ("FINAL GRADE", "FINAL"):
        return "FINAL COMPOSITE"
    return stripped or dirname.upper()


def assemble_world_build_video(args: argparse.Namespace) -> None:
    """
    Assemble the viral progressive 'How This Scene Was Built' reel from frame-sliced layer passes:
      - Optional 1.5s Final-Shot Hook (opens with finished photoreal beauty -> clean snap back to Layer 01!)
      - Progressive animated build-up across all stages in `--stage-plan`, with crisp directional wipe
        or smooth crossfade transitions + clean minimalist monospace step counter, title & subtitle
      - Uninterrupted 4.5s+ Final Graded Climax Hold (HUD fades cleanly out)
      - Exports exact beat-aligned SFX cue JSON + explicitly tagged BT.709 H.264 MP4!
    """
    import numpy as np
    from PIL import Image, ImageDraw

    if not args.stage_plan or not Path(args.stage_plan).is_file():
        raise RuntimeError("--style world_build requires --stage-plan <json>")
    plan = json.loads(Path(args.stage_plan).read_text())
    stages = plan.get("stages", [])
    passes_root = Path(args.passes_dir)
    if len(stages) < 2:
        raise RuntimeError("Need >= 2 stages in stage_plan")

    def frame_path(stage_dir: str, fnum: int) -> Path:
        p = passes_root / stage_dir / f"f_{fnum:04d}.png"
        if not p.is_file():
            raise FileNotFoundError(f"Missing expected stage frame: {p}")
        return p

    # Identify final stage dir (for hook + climax)
    final_stage = stages[-1]
    final_dir = final_stage["dir"]
    sample_f = int(final_stage.get("frame_end", 240))
    if not (passes_root / final_dir / f"f_{sample_f:04d}.png").is_file():
        avail = sorted((passes_root / final_dir).glob("f_*.png"))
        if not avail:
            raise RuntimeError(f"No final frames in {passes_root / final_dir}")
        sample_img = np.array(Image.open(avail[0]).convert("RGB"))
    else:
        sample_img = np.array(Image.open(frame_path(final_dir, sample_f)).convert("RGB"))
    h, w = sample_img.shape[:2]

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    horiz = xx / max(w - 1, 1)
    diag = horiz * 0.85 + (yy / max(h - 1, 1)) * 0.15

    title_sz = max(24, int(min(w, h) * 0.025))
    sub_sz = max(17, int(min(w, h) * 0.017))
    badge_sz = max(16, int(min(w, h) * 0.0155))
    f_title = find_monospace_font(title_sz)
    f_sub = find_monospace_font(sub_sz)
    f_badge = find_monospace_font(badge_sz)

    def draw_minimal_hud(im: Image.Image, step_tag: str, title: str, subtitle: str, alpha: float = 1.0) -> Image.Image:
        if args.no_hud or alpha <= 0.02:
            return im
        overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        x0 = int(w * 0.065)
        y0 = int(h * 0.085)
        pad_x = max(14, int(w * 0.016))
        pad_y = max(10, int(h * 0.008))

        tb = d.textbbox((0, 0), title, font=f_title)
        sb = d.textbbox((0, 0), subtitle, font=f_sub) if subtitle else (0, 0, 0, 0)
        bb = d.textbbox((0, 0), step_tag, font=f_badge)

        box_w = max(tb[2] - tb[0], sb[2] - sb[0], bb[2] - bb[0]) + pad_x * 2 + 12
        box_h = (bb[3] - bb[1]) + (tb[3] - tb[1]) + ((sb[3] - sb[1]) + 8 if subtitle else 0) + pad_y * 2 + 10

        bg_a = int(155 * alpha)
        accent_a = int(235 * alpha)
        txt_a = int(245 * alpha)
        sub_a = int(195 * alpha)

        # Clean translucent dark architectural slab + thin warm Dune-amber left bar
        d.rounded_rectangle((x0, y0, x0 + box_w, y0 + box_h), radius=10, fill=(10, 10, 12, bg_a))
        d.rectangle((x0, y0 + 8, x0 + 5, y0 + box_h - 8), fill=(224, 168, 92, accent_a))

        cy = y0 + pad_y
        d.text((x0 + pad_x + 6, cy), step_tag, fill=(224, 168, 92, accent_a), font=f_badge)
        cy += (bb[3] - bb[1]) + 6
        d.text((x0 + pad_x + 6, cy), title, fill=(246, 245, 242, txt_a), font=f_title)
        if subtitle:
            cy += (tb[3] - tb[1]) + 7
            d.text((x0 + pad_x + 6, cy), subtitle, fill=(205, 202, 196, sub_a), font=f_sub)

        return Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")

    timeline_entries: list[dict[str, Any]] = []
    sfx_cues: list[dict[str, Any]] = []
    out_idx = 0

    with tempfile.TemporaryDirectory(prefix="cinema_worldbuild_") as tmp_str:
        tmp_dir = Path(tmp_str)

        def write_frame(arr: np.ndarray, hud: tuple[str, str, str, float] | None = None) -> None:
            nonlocal out_idx
            out_idx += 1
            im = Image.fromarray(arr)
            if hud is not None:
                im = draw_minimal_hud(im, *hud)
            im.save(tmp_dir / f"f_{out_idx:05d}.png", compress_level=1)

        # 1. Optional Final-First Hook (e.g. 1.5s of finished shot -> quick crisp dip snap to Layer 01!)
        hook_sec = float(plan.get("hook_sec", args.hook_sec))
        if hook_sec > 0.0:
            hook_f0 = int(plan.get("hook_frame_start", 160))
            hook_n = max(12, int(round(hook_sec * args.fps)))
            hook_title = plan.get("hook_title", "ARRAKEEN · BUILT IN BLENDER")
            hook_sub = plan.get("hook_subtitle", "7 layers from empty desert to final film grade")
            sfx_cues.append({"out_frame": 1, "ms": 0, "event": "hook_start", "stage": "HOOK"})
            for i in range(hook_n):
                fnum = min(240, hook_f0 + i)
                arr = np.array(Image.open(frame_path(final_dir, fnum)).convert("RGB"))
                # Subtle 4-frame dip on the last frames before snapping to Layer 01
                if i >= hook_n - 4:
                    fade = max(0.08, (hook_n - 1 - i) / 4.0)
                    arr = (arr.astype(np.float32) * fade).astype(np.uint8)
                write_frame(arr, ("FINAL SHOT", hook_title, hook_sub, 1.0 if i < hook_n - 4 else 0.0))

        # 2. Progressive World-Build Timeline across all stages
        total_stages = len(stages)
        trans_len = int(plan.get("transition_frames", 10))
        for si, st in enumerate(stages):
            f0 = int(st["play_start"])
            f1 = int(st["play_end"])
            step_tag = f"LAYER {si + 1:02d} / {total_stages:02d}"
            title = st["title"]
            subtitle = st.get("subtitle", "")
            is_last = (si == total_stages - 1)
            next_st = stages[si + 1] if not is_last else None

            sfx_cues.append({
                "out_frame": out_idx + 1,
                "ms": int((out_idx / float(args.fps)) * 1000),
                "event": "final_reveal_drop" if is_last else "layer_lock",
                "stage_index": si + 1,
                "stage": title,
            })

            n_seg = f1 - f0 + 1
            mzoom = st.get("macro_zoom")
            for k, fnum in enumerate(range(f0, f1 + 1)):
                curr_arr = np.array(Image.open(frame_path(st["dir"], fnum)).convert("RGB"))
                # Optional kinetic macro detail zoom-in (shows off scanned micro-detail & EXR displacement!)
                if isinstance(mzoom, dict) and n_seg >= 18:
                    u = k / float(max(1, n_seg - 1))
                    if u < 0.25:
                        zt = cubic_ease_in_out(u / 0.25)
                    elif u < 0.72:
                        zt = 1.0
                    else:
                        zt = 1.0 - cubic_ease_in_out((u - 0.72) / 0.28)
                    z_scl = 1.0 + (float(mzoom.get("scale", 2.2)) - 1.0) * zt
                    if z_scl > 1.005:
                        cx_f = float(mzoom.get("cx", 0.35))
                        cy_f = float(mzoom.get("cy", 0.65))
                        cw, ch = int(round(w / z_scl)), int(round(h / z_scl))
                        x_c = int(round(cx_f * w))
                        y_c = int(round(cy_f * h))
                        x1 = max(0, min(w - cw, x_c - cw // 2))
                        y1 = max(0, min(h - ch, y_c - ch // 2))
                        crop_im = Image.fromarray(curr_arr[y1 : y1 + ch, x1 : x1 + cw]).resize((w, h), Image.Resampling.LANCZOS)
                        curr_arr = np.array(crop_im)

                hud_alpha = min(1.0, (k + 1) / 5.0)
                pr = st.get("poly_range")
                if isinstance(pr, list) and len(pr) == 2:
                    pu = k / float(max(1, n_seg - 1))
                    pm = float(pr[0]) + (float(pr[1]) - float(pr[0])) * cubic_ease_in_out(pu)
                    poly_lbl = f"  ·  {pm:,.1f}M POLYS" if pm >= 10.0 else f"  ·  {pm:.2f}M POLYS"
                else:
                    poly_lbl = ""
                active_tag, active_title, active_sub = step_tag + poly_lbl, title, subtitle

                # On final climax stage, cleanly fade HUD out after 1.1s so the shot breathes pure!
                if is_last:
                    fade_start = int(args.fps * 1.1)
                    fade_dur = int(args.fps * 0.5)
                    if k >= fade_start:
                        hud_alpha = max(0.0, 1.0 - (k - fade_start) / float(max(1, fade_dur)))

                # Smooth transition into next stage over the final `trans_len` frames of this slice
                if next_st is not None and k >= n_seg - trans_len:
                    t_idx = k - (n_seg - trans_len)
                    t_norm = cubic_ease_in_out((t_idx + 1) / float(trans_len + 1))
                    next_p = passes_root / next_st["dir"] / f"f_{fnum:04d}.png"
                    if next_p.is_file():
                        next_arr = np.array(Image.open(next_p).convert("RGB"))
                        t_mode = st.get("transition", "wipe")
                        if t_mode in ("wipe", "split_wipe"):
                            mask = (diag <= t_norm).astype(np.float32)[..., None]
                            curr_arr = (next_arr * mask + curr_arr * (1.0 - mask)).astype(np.uint8)
                            bw = 3.2 if t_mode == "split_wipe" else 2.2
                            edge = np.abs(diag - t_norm) < (bw / max(w, h))
                            if t_mode == "split_wipe":
                                halo = np.exp(-((diag - t_norm) / (12.0 / max(w, h))) ** 2)[..., None]
                                curr_arr = np.clip(curr_arr.astype(np.float32) + halo * np.array([62.0, 44.0, 20.0]), 0, 255).astype(np.uint8)
                            curr_arr[edge] = (248, 212, 148) if t_mode == "split_wipe" else (244, 224, 190)
                        else:
                            curr_arr = (next_arr.astype(np.float32) * t_norm + curr_arr.astype(np.float32) * (1.0 - t_norm)).astype(np.uint8)
                        if t_norm > 0.5:
                            active_tag = f"LAYER {si + 2:02d} / {total_stages:02d}"
                            active_title = next_st["title"]
                            active_sub = next_st.get("subtitle", "")
                            hud_alpha = 1.0

                write_frame(curr_arr, (active_tag, active_title, active_sub, hud_alpha))

            timeline_entries.append({"stage": title, "dir": st["dir"], "play_start": f0, "play_end": f1})

            # Optional clean climax replay after reaching frame 240 so viewers get a full uninterrupted 5s+ payoff!
            if is_last and st.get("climax_replay_start") and st.get("climax_replay_end"):
                cr0, cr1 = int(st["climax_replay_start"]), int(st["climax_replay_end"])
                sfx_cues.append({
                    "out_frame": out_idx + 1,
                    "ms": int((out_idx / float(args.fps)) * 1000),
                    "event": "climax_replay_start",
                    "stage": "FINAL UNINTERRUPTED CLIMAX",
                })
                for rk, rf in enumerate(range(cr0, cr1 + 1)):
                    rarr = np.array(Image.open(frame_path(st["dir"], rf)).convert("RGB"))
                    # Brief 4-frame dip-from-dark beat transition into the uninterrupted climax
                    if rk < 4:
                        fade = (rk + 1) / 4.0
                        rarr = (rarr.astype(np.float32) * fade).astype(np.uint8)
                    write_frame(rarr, None)
                timeline_entries.append({"stage": "CLIMAX_REPLAY", "dir": st["dir"], "play_start": cr0, "play_end": cr1})

        out_mp4 = Path(args.out_mp4)
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        cue_json = out_mp4.with_suffix(".cues.json")
        atomic_write_json(cue_json, {
            "fps": args.fps,
            "style": "world_build",
            "total_frames": out_idx,
            "duration_sec": round(out_idx / float(args.fps), 3),
            "timeline": timeline_entries,
            "cues": sfx_cues,
        })

        ff_cmd = [
            "ffmpeg", "-y", "-framerate", str(args.fps),
            "-i", str(tmp_dir / "f_%05d.png"),
        ]
        if args.audio_wav and Path(args.audio_wav).is_file():
            ff_cmd += ["-i", args.audio_wav, "-c:a", "aac", "-b:a", "320k", "-shortest"]
        ff_cmd += [
            *FFMPEG_BT709_FLAGS,
            "-c:v", "libx264", "-crf", "14", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(out_mp4),
        ]
        subprocess.run(ff_cmd, check=True)

    print(f"[cinema_render_driver] Exported BT.709 world-build reel ({out_idx}f): {out_mp4} + SFX cues: {cue_json}")


def assemble_locked_pop_video(args: argparse.Namespace) -> None:
    """
    Viral Locked-Camera Instant-Pop Breakdown Reel:
      1. Longer 4.0s Final-First Moving Hook (lets the viewer experience the real finished video first!)
      2. Hard cut onto ONE 100% LOCKED STILL HERO FRAME (zero camera movement!)
      3. Every layer INSTANTLY POPS IN cleanly on the beat (zero slow wipes, zero fades!) with sleek
         minimalist HUD + polygon count + segmented progress bar + tight percussive SFX cues
      4. Seamless UNFREEZE directly from the final locked graded frame into 5.0s of uninterrupted moving climax!
    """
    import numpy as np
    from PIL import Image, ImageDraw

    if not args.stage_plan or not Path(args.stage_plan).is_file():
        raise RuntimeError("--style locked_pop requires --stage-plan <json>")
    plan = json.loads(Path(args.stage_plan).read_text())
    stages = plan.get("stages", [])
    passes_root = Path(args.passes_dir)
    if len(stages) < 2:
        raise RuntimeError("Need >= 2 stages in stage_plan")

    locked_f = int(plan.get("locked_frame", 120))
    final_dir = stages[-1]["dir"]

    def frame_path(stage_dir: str, fnum: int) -> Path:
        p = passes_root / stage_dir / f"f_{fnum:04d}.png"
        if not p.is_file():
            raise FileNotFoundError(f"Missing expected stage frame: {p}")
        return p

    sample_img = np.array(Image.open(frame_path(final_dir, locked_f)).convert("RGB"))
    h, w = sample_img.shape[:2]

    title_sz = max(24, int(min(w, h) * 0.025))
    sub_sz = max(17, int(min(w, h) * 0.0165))
    badge_sz = max(16, int(min(w, h) * 0.0155))
    f_title = find_monospace_font(title_sz)
    f_sub = find_monospace_font(sub_sz)
    f_badge = find_monospace_font(badge_sz)

    def draw_pop_hud(im: Image.Image, step_tag: str, title: str, subtitle: str, alpha: float = 1.0, step_idx: int = 0, total_steps: int = 0) -> Image.Image:
        if args.no_hud or alpha <= 0.02:
            return im
        overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        x0 = int(w * 0.065)
        y0 = int(h * 0.082)
        pad_x = max(16, int(w * 0.018))
        pad_y = max(11, int(h * 0.0085))

        tb = d.textbbox((0, 0), title, font=f_title)
        sb = d.textbbox((0, 0), subtitle, font=f_sub) if subtitle else (0, 0, 0, 0)
        bb = d.textbbox((0, 0), step_tag, font=f_badge)

        bar_h = 6 if total_steps > 0 else 0
        box_w = max(tb[2] - tb[0], sb[2] - sb[0], bb[2] - bb[0]) + pad_x * 2 + 14
        box_h = (bb[3] - bb[1]) + (tb[3] - tb[1]) + ((sb[3] - sb[1]) + 8 if subtitle else 0) + pad_y * 2 + 12 + (bar_h + 10 if bar_h else 0)

        bg_a = int(172 * alpha)
        accent_a = int(245 * alpha)
        txt_a = int(250 * alpha)
        sub_a = int(205 * alpha)

        d.rounded_rectangle((x0, y0, x0 + box_w, y0 + box_h), radius=10, fill=(9, 10, 13, bg_a))
        d.rectangle((x0, y0 + 8, x0 + 5, y0 + box_h - 8), fill=(228, 172, 92, accent_a))

        cy = y0 + pad_y
        d.text((x0 + pad_x + 6, cy), step_tag, fill=(228, 172, 92, accent_a), font=f_badge)
        cy += (bb[3] - bb[1]) + 6
        d.text((x0 + pad_x + 6, cy), title, fill=(248, 247, 244, txt_a), font=f_title)
        if subtitle:
            cy += (tb[3] - tb[1]) + 7
            d.text((x0 + pad_x + 6, cy), subtitle, fill=(210, 206, 198, sub_a), font=f_sub)
            cy += (sb[3] - sb[1]) + 10
        else:
            cy += (tb[3] - tb[1]) + 10

        if total_steps > 0:
            bar_x0 = x0 + pad_x + 6
            bar_w = box_w - pad_x * 2 - 12
            gap = 5
            seg_w = max(8, (bar_w - gap * (total_steps - 1)) // total_steps)
            for s_i in range(total_steps):
                sx = bar_x0 + s_i * (seg_w + gap)
                col = (228, 172, 92, accent_a) if s_i < step_idx else (255, 255, 255, int(42 * alpha))
                d.rounded_rectangle((sx, cy, sx + seg_w, cy + bar_h), radius=3, fill=col)

        return Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")

    timeline_entries: list[dict[str, Any]] = []
    sfx_cues: list[dict[str, Any]] = []
    out_idx = 0

    with tempfile.TemporaryDirectory(prefix="cinema_lockedpop_") as tmp_str:
        tmp_dir = Path(tmp_str)

        def write_frame(arr: np.ndarray, hud: tuple | None = None) -> None:
            nonlocal out_idx
            out_idx += 1
            im = Image.fromarray(arr)
            if hud is not None:
                im = draw_pop_hud(im, *hud)
            im.save(tmp_dir / f"f_{out_idx:05d}.png", compress_level=1)

        # 1. Longer Final-First Moving Hook (4.0s of real moving final video!)
        hook_sec = float(plan.get("hook_sec", 4.0))
        hook_f0 = int(plan.get("hook_frame_start", 145))
        hook_n = max(24, int(round(hook_sec * args.fps)))
        hook_title = plan.get("hook_title", "CITY OF 20 MILLION")
        hook_sub = plan.get("hook_subtitle", "100% real Blender 3D · how it was built")
        sfx_cues.append({"out_frame": 1, "ms": 0, "event": "hook_start", "stage": "HOOK"})
        for i in range(hook_n):
            fnum = min(240, hook_f0 + i)
            arr = np.array(Image.open(frame_path(final_dir, fnum)).convert("RGB"))
            if i < int(2.6 * args.fps):
                h_a = min(1.0, (i + 1) / 6.0)
            elif i < int(3.0 * args.fps):
                h_a = max(0.0, 1.0 - (i - int(2.6 * args.fps)) / float(max(1, int(0.4 * args.fps))))
            else:
                h_a = 0.0
            write_frame(arr, ("FINAL SHOT", hook_title, hook_sub, h_a, 0, 0) if h_a > 0.02 else None)

        # 2. 100% LOCKED STILL CAMERA — INSTANT HARD-POP LAYER UPDATES!
        total_stages = len(stages)
        for si, st in enumerate(stages):
            sf = int(st.get("frame_start", locked_f))
            hold_sec = float(st.get("hold_sec", 0.90))
            n_hold = max(8, int(round(hold_sec * args.fps)))
            poly_lbl = st.get("poly_label", "")
            step_tag = f"LAYER {si + 1:02d} / {total_stages:02d}" + (f"  ·  {poly_lbl}" if poly_lbl else "")
            title = st["title"]
            subtitle = st.get("subtitle", "")
            is_last = (si == total_stages - 1)

            sfx_cues.append({
                "out_frame": out_idx + 1,
                "ms": int((out_idx / float(args.fps)) * 1000),
                "event": "final_reveal_drop" if is_last else "layer_lock",
                "stage_index": si + 1,
                "stage": title,
            })

            base_arr = np.array(Image.open(frame_path(st["dir"], sf)).convert("RGB"))
            pop_arr = np.clip(base_arr.astype(np.float32) + 9.0, 0, 255).astype(np.uint8)
            for k in range(n_hold):
                frame_arr = pop_arr if k == 0 else base_arr
                write_frame(frame_arr, (step_tag, title, subtitle, 1.0, si + 1, total_stages))
            timeline_entries.append({"stage": title, "dir": st["dir"], "locked_frame": sf, "hold_frames": n_hold})

        # 3. SEAMLESS UNFREEZE directly from locked_f into full moving climax (f=121..240, 5.0s, zero cut!)
        uf0 = int(plan.get("unfreeze_start", locked_f + 1))
        uf1 = int(plan.get("unfreeze_end", 240))
        sfx_cues.append({
            "out_frame": out_idx + 1,
            "ms": int((out_idx / float(args.fps)) * 1000),
            "event": "climax_unfreeze",
            "stage": "SEAMLESS UNFREEZE CLIMAX",
        })
        last_st = stages[-1]
        last_tag = f"LAYER {total_stages:02d} / {total_stages:02d}" + (f"  ·  {last_st.get('poly_label', '')}" if last_st.get("poly_label") else "")
        for rk, rf in enumerate(range(uf0, uf1 + 1)):
            rarr = np.array(Image.open(frame_path(final_dir, rf)).convert("RGB"))
            hud_a = max(0.0, 1.0 - rk / float(max(1, int(0.45 * args.fps))))
            write_frame(rarr, (last_tag, last_st["title"], last_st.get("subtitle", ""), hud_a, total_stages, total_stages) if hud_a > 0.02 else None)
        timeline_entries.append({"stage": "CLIMAX_UNFREEZE", "dir": final_dir, "play_start": uf0, "play_end": uf1})

        out_mp4 = Path(args.out_mp4)
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        cue_json = out_mp4.with_suffix(".cues.json")
        atomic_write_json(cue_json, {
            "fps": args.fps,
            "style": "locked_pop",
            "locked_frame": locked_f,
            "total_frames": out_idx,
            "duration_sec": round(out_idx / float(args.fps), 3),
            "timeline": timeline_entries,
            "cues": sfx_cues,
        })

        ff_cmd = [
            "ffmpeg", "-y", "-framerate", str(args.fps),
            "-i", str(tmp_dir / "f_%05d.png"),
        ]
        if args.audio_wav and Path(args.audio_wav).is_file():
            ff_cmd += ["-i", args.audio_wav, "-c:a", "aac", "-b:a", "320k", "-shortest"]
        ff_cmd += [
            *FFMPEG_BT709_FLAGS,
            "-c:v", "libx264", "-crf", "13", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(out_mp4),
        ]
        subprocess.run(ff_cmd, check=True)

    print(f"[cinema_render_driver] Exported BT.709 locked-pop reel ({out_idx}f): {out_mp4} + SFX cues: {cue_json}")


def assemble_breakdown_video(args: argparse.Namespace) -> None:
    if args.style == "locked_pop":
        assemble_locked_pop_video(args)
        return
    if args.style == "world_build":
        assemble_world_build_video(args)
        return
    """
    Combine synchronized 24fps pass PNG folders (matching strictly by frame number!):
      - Includes Final Graded Shot (`99_final_grade`) with dedicated climax hold (`--final-hold-sec`).
      - Uses Pillow + NumPy (zero OpenCV dependency) & resolution-scaled TrueType monospace HUD.
      - Writes temp frames to fast local `/tmp` (never Google Drive!).
      - Exports wipe-aligned SFX cue JSON + explicitly tagged BT.709 MP4!
    """
    import numpy as np
    from PIL import Image, ImageDraw

    passes_root = Path(args.passes_dir)
    stage_dirs = sorted([d for d in passes_root.iterdir() if d.is_dir()])
    if len(stage_dirs) < 2:
        raise RuntimeError(f"Need >=2 pass directories in {passes_root}, found: {stage_dirs}")

    # Index each stage strictly by integer frame number (never blind list index!)
    stages: list[tuple[str, dict[int, Path]]] = []
    for d in stage_dirs:
        fmap: dict[int, Path] = {}
        for fp in sorted(d.glob("*.png")):
            m = re.search(r"(\d{4,})\.png$", fp.name)
            if m:
                fmap[int(m.group(1))] = fp
        if fmap:
            stages.append((clean_stage_label(d.name), fmap))

    if len(stages) < 2:
        raise RuntimeError(f"Fewer than 2 stages with numbered PNGs in {passes_root}")

    common_frames = sorted(set.intersection(*(set(m.keys()) for _, m in stages)))
    if not common_frames:
        raise RuntimeError("No overlapping frame numbers across breakdown stages!")

    n_frames = len(common_frames)
    sample = np.array(Image.open(stages[0][1][common_frames[0]]).convert("RGB"))
    h, w = sample.shape[:2]

    # Allocate final climax hold frames (4-5s on a 10s shot, gracefully scaled on short test sequences)
    hold_frames = min(int(round(args.final_hold_sec * args.fps)), max(1, int(n_frames * 0.45)))
    transition_frames = max(1, n_frames - hold_frames)
    n_pre_stages = len(stages) - 1
    seg_len = transition_frames / float(max(1, n_pre_stages))

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    diag = (xx / max(w - 1, 1)) * 0.82 + (yy / max(h - 1, 1)) * 0.18

    font_sz = max(18, int(min(w, h) * 0.028))
    font = find_monospace_font(font_sz)
    sfx_cues: list[dict[str, Any]] = []
    recorded_wipes: set[int] = set()

    with tempfile.TemporaryDirectory(prefix="cinema_breakdown_") as tmp_str:
        tmp_dir = Path(tmp_str)
        for seq_i, fnum in enumerate(common_frames):
            if seq_i >= transition_frames:
                # Final climax hold: pure uninterrupted final composite!
                idx = len(stages) - 1
                arr = np.array(Image.open(stages[idx][1][fnum]).convert("RGB"))
                active_label = stages[idx][0]
                stage_num = idx + 1
                if idx not in recorded_wipes:
                    recorded_wipes.add(idx)
                    sfx_cues.append({
                        "seq_frame": seq_i, "source_frame": fnum,
                        "ms": int((seq_i / args.fps) * 1000),
                        "event": "final_reveal_drop", "stage": active_label,
                    })
            else:
                pos = seq_i / seg_len
                idx = min(int(pos), n_pre_stages - 1)
                local_t = pos - idx
                curr_arr = np.array(Image.open(stages[idx][1][fnum]).convert("RGB"))
                active_label = stages[idx][0]
                stage_num = idx + 1

                if args.style == "diagonal_wipe" and local_t >= 0.50:
                    wipe_t = cubic_ease_in_out((local_t - 0.50) / 0.50)
                    next_arr = np.array(Image.open(stages[idx + 1][1][fnum]).convert("RGB"))
                    mask = (diag <= wipe_t).astype(np.float32)[..., None]
                    arr = (next_arr * mask + curr_arr * (1.0 - mask)).astype(np.uint8)
                    edge = np.abs(diag - wipe_t) < (2.5 / max(w, h))
                    arr[edge] = (242, 246, 255)
                    if idx not in recorded_wipes:
                        recorded_wipes.add(idx)
                        sfx_cues.append({
                            "seq_frame": seq_i, "source_frame": fnum,
                            "ms": int((seq_i / args.fps) * 1000),
                            "event": "wipe_start", "to_stage": stages[idx + 1][0],
                        })
                    if wipe_t > 0.5:
                        active_label = stages[idx + 1][0]
                        stage_num = idx + 2
                else:
                    arr = curr_arr
                    if args.style == "layer_stack" and idx not in recorded_wipes:
                        recorded_wipes.add(idx)
                        sfx_cues.append({
                            "seq_frame": seq_i, "source_frame": fnum,
                            "ms": int((seq_i / args.fps) * 1000),
                            "event": "layer_snap", "stage": active_label,
                        })

            out_im = Image.fromarray(arr)
            if not args.no_hud and seq_i < transition_frames + int(args.fps * 0.6):
                draw = ImageDraw.Draw(out_im, "RGBA")
                txt = f"{stage_num:02d} / {active_label}"
                safe_x = int(w * 0.08)
                safe_y = int(h * 0.16)
                bbox = draw.textbbox((safe_x, safe_y), txt, font=font)
                pad_x, pad_y = max(8, font_sz // 2), max(5, font_sz // 4)
                draw.rectangle(
                    (bbox[0] - pad_x, bbox[1] - pad_y, bbox[2] + pad_x, bbox[3] + pad_y),
                    fill=(10, 10, 12, 135),
                )
                draw.text((safe_x, safe_y), txt, fill=(242, 242, 245, 240), font=font)

            out_im.save(tmp_dir / f"f_{seq_i + 1:04d}.png")

        out_mp4 = Path(args.out_mp4)
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        cue_json = out_mp4.with_suffix(".cues.json")
        atomic_write_json(cue_json, {
            "fps": args.fps,
            "style": args.style,
            "total_frames": n_frames,
            "final_hold_frames": hold_frames,
            "stages": [name for name, _ in stages],
            "cues": sfx_cues,
        })

        ff_cmd = [
            "ffmpeg", "-y", "-framerate", str(args.fps),
            "-i", str(tmp_dir / "f_%04d.png"),
        ]
        if args.audio_wav and Path(args.audio_wav).is_file():
            ff_cmd += ["-i", args.audio_wav, "-c:a", "aac", "-b:a", "320k", "-shortest"]
        ff_cmd += [
            *FFMPEG_BT709_FLAGS,
            "-c:v", "libx264", "-crf", "14", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(out_mp4),
        ]
        subprocess.run(ff_cmd, check=True)

    print(f"[cinema_render_driver] Exported BT.709 breakdown: {out_mp4} + SFX cues: {cue_json}")


def main() -> None:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = argv[1:]

    p = argparse.ArgumentParser(description="Headless Blender 5.2+ Cinema Render, Finish & Breakdown Driver")
    p.add_argument("--assemble-breakdown", action="store_true")
    p.add_argument("--mode", default="gate3_lookdev_contact_sheet", choices=[
        "gate1_turntable", "gate2_clay_keyframes", "gate3_lookdev_contact_sheet",
        "gate4_playblast", "gate5_overnight_hero_exr", "progressive_layers", "finish",
    ])
    p.add_argument("--out-dir", default="/content/local_out/shot_01")
    p.add_argument("--stage-plan", default="", help="JSON spec for progressive world-build stages")
    p.add_argument("--exr-dir", default="", help="Override EXR beauty dir for `--mode finish`")
    p.add_argument("--resume-done-dir", default="", help="Remote/Drive `done/` folder for verified resume")
    p.add_argument("--approval-lock", default="", help="Gate 5 SHA256 approval lock JSON")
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
    p.add_argument("--volume-step-rate", type=float, default=1.5)
    p.add_argument("--volume-max-steps", type=int, default=512)
    p.add_argument("--max-bounces", type=int, default=8)
    p.add_argument("--mist-start", type=float, default=50.0)
    p.add_argument("--mist-depth", type=float, default=3500.0)
    p.add_argument("--topdown-ortho-m", type=float, default=2000.0)
    p.add_argument("--color-transform", default="AgX", choices=["AgX", "ACES"])
    p.add_argument("--agx-look", default="AgX - Medium High Contrast")
    # Shared restrained film finishing params
    p.add_argument("--finish-module", default="", help="Optional scene-specific Python module defining film_finish(tree, img_socket)")
    p.add_argument("--mist-lift", type=float, default=0.0)
    p.add_argument("--mist-color", default="0.04,0.065,0.11", help="RGB linear tint for Mist aerial-perspective lift")
    p.add_argument("--bloom-strength", type=float, default=0.12)
    p.add_argument("--halation-strength", type=float, default=0.08)
    p.add_argument("--lens-dist", type=float, default=-0.004)
    p.add_argument("--lens-disp", type=float, default=0.004)
    # Technical toggles
    p.add_argument("--no-motion-blur", action="store_true")
    p.add_argument("--force-biased-volumes", action="store_true")
    p.add_argument("--no-persistent-data", action="store_true")
    p.add_argument("--raw-exr-for-temporal-denoise", action="store_true")
    p.add_argument("--render-breakdown-passes", action="store_true")
    p.add_argument("--render-nofog-pass", action="store_true")
    p.add_argument("--wire-radius", type=float, default=0.018)
    p.add_argument("--min-exr-bytes", type=int, default=8_192)
    # Gate 4 flicker test
    p.add_argument("--flicker-frames", type=int, default=10)
    p.add_argument("--flicker-border", default="0.30,0.35,0.70,0.75")
    # Breakdown assembler args
    p.add_argument("--passes-dir", default="")
    p.add_argument("--out-mp4", default="")
    p.add_argument("--audio-wav", default="")
    p.add_argument("--style", default="diagonal_wipe", choices=["diagonal_wipe", "layer_stack", "world_build", "locked_pop"])
    p.add_argument("--hook-sec", type=float, default=1.5)
    p.add_argument("--final-hold-sec", type=float, default=4.5)
    p.add_argument("--no-hud", action="store_true")

    args = p.parse_args(argv)
    if args.assemble_breakdown:
        assemble_breakdown_video(args)
    else:
        run_in_blender(args)


if __name__ == "__main__":
    main()
