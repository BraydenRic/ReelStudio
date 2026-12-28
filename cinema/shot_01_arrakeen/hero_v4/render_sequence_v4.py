#!/usr/bin/env python3
"""
Atomic, Resumable Frame-Range Renderer for Shot 01 V4 (Stage 3 2s proof & Stage 4 240f production).
Opens `shot_01_arrakeen_v4.blend` ONCE on Colab GPU (OptiX -> CUDA), skips existing completed
frames, writes each frame atomically, and logs exact sec/frame + ETA.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
import bpy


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
                print(f"[seq] Activated {backend} on {[g.name for g in gpus]}", flush=True)
                return backend
        except Exception:
            pass
    s.cycles.device = "CPU"
    return "CPU"


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=240)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--samples", type=int, default=192)
    ap.add_argument("--res-scale", type=int, default=100)
    args = ap.parse_args(argv)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=args.blend)
    s = bpy.context.scene
    backend = enable_gpu(s)

    s.cycles.samples = args.samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.014
    s.cycles.adaptive_min_samples = min(48, max(24, args.samples // 4))
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    s.render.resolution_percentage = args.res_scale
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.5
    s.render.use_compositing = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"

    frames = list(range(args.start, args.end + 1, args.step))
    todo = [f for f in frames if not (out_dir / f"frame_{f:04d}.png").is_file() or (out_dir / f"frame_{f:04d}.png").stat().st_size < 100_000]
    print(f"[seq] Total frames={len(frames)}, remaining={len(todo)} ({s.render.resolution_x}x{s.render.resolution_y}@{args.res_scale}%, {args.samples} spp, {backend})", flush=True)

    times = []
    for idx, fr in enumerate(todo, 1):
        t0 = time.time()
        s.frame_set(fr)
        final_p = out_dir / f"frame_{fr:04d}.png"
        tmp_p = out_dir / f".tmp_frame_{fr:04d}.png"
        s.render.filepath = str(tmp_p)
        bpy.ops.render.render(write_still=True)
        tmp_p.replace(final_p)
        dt = time.time() - t0
        times.append(dt)
        avg = sum(times[-10:]) / len(times[-10:])
        rem_min = avg * (len(todo) - idx) / 60.0
        print(f"[seq] [{idx:3d}/{len(todo)}] frame_{fr:04d}.png ({final_p.stat().st_size/1e6:.2f} MB) in {dt:.1f}s | avg={avg:.1f}s | ETA={rem_min:.1f}m", flush=True)

    print(f"[seq] COMPLETE: {len(frames)} frames ready in {out_dir}!", flush=True)


if __name__ == "__main__":
    main()
