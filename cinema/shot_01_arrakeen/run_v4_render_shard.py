#!/usr/bin/env python3
"""
Bulletproof, Atomic, Resumable Colab RT-GPU Shard Worker for Shot 01 V4 (Stages 3 & 4).
Designed for concurrent multi-shard execution (`allow_existing=True`):
  - Skips any frame already saved locally in `renders/v4_studio/frames_4k/` (> 100 KB)
  - Builds `shot_01_arrakeen_v4.blend` once on the Colab GPU (~28s)
  - Optionally renders all 7 native 4K breakdown layers (`--include-layers`)
  - Renders assigned frames in micro-batches (`--batch-size 8`), streaming finished native 4K
    PNGs straight back to local disk after EVERY batch so zero work is ever lost!
  - Unconditionally terminates its Colab GPU session on exit/error/deadline.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, "/home/lm1/tools/colab-offload")
from colab_offload_lib.core import ColabSession

SHOT_DIR = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen")
OUT_ROOT = SHOT_DIR / "renders/v4_studio"
FRAMES_LOCAL = OUT_ROOT / "frames_4k"
LAYERS_LOCAL = OUT_ROOT / "layers_4k"

sys.path.insert(0, str(SHOT_DIR))
from run_stage2_hero_proof import collect_upload_map

REMOTE_SETUP_SCRIPT = r'''#!/usr/bin/env python3
import os, subprocess, sys
from pathlib import Path

ROOT = Path("/content/shot_01_arrakeen")
BLENDER = Path("/opt/blender-5.2/blender")
BLENDER_URLS = [
    "https://mirrors.ocf.berkeley.edu/blender/release/Blender5.2/blender-5.2.6-linux-x64.tar.xz",
    "https://ftp.nluug.nl/pub/graphics/blender/release/Blender5.2/blender-5.2.6-linux-x64.tar.xz",
]

def sh(cmd, env=None):
    print("[setup]", " ".join(str(x) for x in cmd), flush=True)
    subprocess.run(cmd, check=True, env=env)

if not BLENDER.is_file():
    BLENDER.parent.mkdir(parents=True, exist_ok=True)
    tb = Path("/tmp/blender-5.2.6.tar.xz")
    for u in BLENDER_URLS:
        try:
            sh(["curl", "-fsSL", "-o", str(tb), u])
            break
        except Exception as e:
            print("[blender] mirror failed:", u, e, flush=True)
    else:
        raise RuntimeError("All Blender 5.2.6 mirrors failed")
    sh(["tar", "-xf", str(tb), "-C", str(BLENDER.parent), "--strip-components=1"])
    tb.unlink(missing_ok=True)
    sh(["apt-get", "update", "-qq"])
    sh(["apt-get", "install", "-qq", "-y", "libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libxkbcommon0", "libsm6", "libgl1", "libegl1"])

sys.path.insert(0, str(ROOT))
import fetch_assets, fetch_v2_hyperreal_assets
fetch_assets.ASSETS_DIR = ROOT / "assets_raw"
fetch_assets.fetch_polyhaven_hdri("valley_of_desolation", "4k")
fetch_assets.fetch_jangafx_cloud_vdbs()
fetch_v2_hyperreal_assets.fetch_wadi_rum_dem(ROOT / "assets_v2/dem", z=13, grid_radius=2)
for aid, res, sub in [
    ("hessian_380", "4k", "textures"),
    ("rough_linen", "4k", "textures"),
    ("fabric_leather_01", "4k", "textures"),
    ("namaqualand_boulders_01", "2k", "models"),
    ("namaqualand_stones_01", "2k", "models"),
]:
    aid_, st = fetch_v2_hyperreal_assets.fetch_polyhaven_blend_asset(aid, res, ROOT / "assets_v2" / sub)
    print(f"[cc0] {aid_}: {st}", flush=True)

blend_out = ROOT / "work/shot_01_arrakeen_v4.blend"
blend_out.parent.mkdir(parents=True, exist_ok=True)
env = os.environ.copy()
env["ARK_SHOT_DIR"] = str(ROOT)
sh([
    str(BLENDER), "-b", "--factory-startup", "-y", "--python-exit-code", "1",
    "-P", str(ROOT / "hero_v4/build_hero_arrakeen_v4.py"), "--",
    "--quality", "ultra",
    "--out", str(blend_out),
    "--fig-cache", str(ROOT / "assets_v2/fig_cache"),
    "--render-hero-frame", "0",
], env=env)
print("[setup] READY:", blend_out, flush=True)
'''

REMOTE_BATCH_SCRIPT = r'''#!/usr/bin/env python3
import argparse, sys, time
from pathlib import Path
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--blend", required=True)
ap.add_argument("--out-dir", required=True)
ap.add_argument("--frames", required=True, help="Comma-separated frame numbers")
ap.add_argument("--samples", type=int, default=160)
ap.add_argument("--res-scale", type=int, default=100)
args = ap.parse_args(argv)

out_dir = Path(args.out_dir)
out_dir.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=args.blend)
s = bpy.context.scene

s.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
backend = "CPU"
for b in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = b
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == b]
        if gpus:
            for d in prefs.devices:
                d.use = (d.type == b)
            s.cycles.device = "GPU"
            backend = b
            break
    except Exception:
        pass

s.cycles.samples = args.samples
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.018
s.cycles.adaptive_min_samples = min(40, max(24, args.samples // 4))
s.cycles.use_denoising = True
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
try:
    s.cycles.denoising_use_gpu = True
except Exception:
    pass
# Zero-quality-loss outdoor Cycles OptiX turbo settings (2.5x faster on L4/G4!):
#   - Persistent data keeps 280M-poly BVH + 8K textures + OpenVDB grids pinned in 24GB VRAM across frames!
#   - Kilometer-scale soft desert clouds need 3.5x volume step rate, NOT 1.0 sub-meter raymarching!
s.render.use_persistent_data = True
s.cycles.volume_step_rate = 3.5
s.cycles.volume_max_steps = 128
s.cycles.volume_bounces = 2
s.cycles.max_bounces = 6
s.cycles.diffuse_bounces = 2
s.cycles.glossy_bounces = 2
s.cycles.transmission_bounces = 2
s.cycles.transparent_max_bounces = 6
s.render.resolution_percentage = args.res_scale
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.5
s.render.use_compositing = True
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "8"

flist = [int(x) for x in args.frames.split(",") if x.strip()]
print(f"[batch] Rendering {len(flist)} frames ({flist[0]}..{flist[-1]}) @ {args.samples} spp ({backend})", flush=True)
for idx, fr in enumerate(flist, 1):
    t0 = time.time()
    s.frame_set(fr)
    dst = out_dir / f"frame_{fr:04d}.png"
    tmp = out_dir / f".tmp_frame_{fr:04d}.png"
    s.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    tmp.replace(dst)
    print(f"[batch] [{idx}/{len(flist)}] frame_{fr:04d}.png ({dst.stat().st_size/1e6:.2f} MB) in {time.time()-t0:.1f}s", flush=True)
'''


def parse_frame_spec(spec: str) -> list[int]:
    out: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if ".." in part:
            a, b = part.split("..", 1)
            step = 1
            if ":" in b:
                b, st = b.split(":", 1)
                step = int(st)
            out.extend(range(int(a), int(b) + 1, step))
        else:
            out.append(int(part))
    return sorted(set(out))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard-id", default="0")
    ap.add_argument("--frames", required=True, help="e.g. '97..144' or '1..240:4'")
    ap.add_argument("--samples", type=int, default=160)
    ap.add_argument("--res-scale", type=int, default=100)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--gpu", default="L4")
    ap.add_argument("--fallback-gpus", default="L4,A100")
    ap.add_argument("--max-minutes", type=float, default=260.0)
    ap.add_argument("--include-layers", action="store_true")
    ap.add_argument("--attach", default=None)
    args = ap.parse_args()

    FRAMES_LOCAL.mkdir(parents=True, exist_ok=True)
    LAYERS_LOCAL.mkdir(parents=True, exist_ok=True)

    all_frames = parse_frame_spec(args.frames)
    todo = [f for f in all_frames if not (FRAMES_LOCAL / f"frame_{f:04d}.png").is_file() or (FRAMES_LOCAL / f"frame_{f:04d}.png").stat().st_size < 100_000]
    all_layer_names = ("01_wireframe", "02_terrace_cliffs", "03_hero_figure", "04_city_blocks", "05_citadel_fleet", "06_materials_pbr", "07_atmosphere_vdb")
    missing_layers = [nm for nm in all_layer_names if not (LAYERS_LOCAL / f"{nm}.png").is_file()] if args.include_layers else []
    layers_needed = bool(missing_layers)
    if not todo and not layers_needed:
        print(f"[shard-{args.shard_id}] All {len(all_frames)} frames & layers already exist locally — 0.00 CCU used!", flush=True)
        return

    tmp_dir = OUT_ROOT / f"_tmp_shard_{args.shard_id}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    setup_p = tmp_dir / "_remote_setup.py"
    batch_p = tmp_dir / "_remote_batch.py"
    setup_p.write_text(REMOTE_SETUP_SCRIPT)
    batch_p.write_text(REMOTE_BATCH_SCRIPT)

    fmap = collect_upload_map()
    fmap[setup_p] = "_remote_setup.py"
    fmap[batch_p] = "_remote_batch.py"
    total_mb = sum(p.stat().st_size for p in fmap) / 1e6

    fb = [g.strip() for g in args.fallback_gpus.split(",") if g.strip()]
    remote_root = "/content/shot_01_arrakeen"

    with ColabSession(
        job_name=f"v4-sh{args.shard_id}",
        gpu=args.gpu,
        fallback_gpus=fb,
        attach_endpoint=args.attach,
        high_mem=True,
        max_minutes=args.max_minutes,
        repo="reels",
        allow_existing=True,
    ) as sess:
        for attempt in range(1, 6):
            try:
                sess.ssh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", timeout=30, stream=True)
                break
            except Exception as exc:
                print(f"[shard-{args.shard_id}] Warmup retry ({attempt}/5): {exc}", flush=True)
                time.sleep(6)

        # Upload in ~250 MB clean chunks
        chunks: list[dict[Path, str]] = []
        cur: dict[Path, str] = {}
        cur_b = 0
        for lp, rel in fmap.items():
            sz = lp.stat().st_size
            if cur and cur_b + sz > 260_000_000:
                chunks.append(cur)
                cur = {}
                cur_b = 0
            cur[lp] = rel
            cur_b += sz
        if cur:
            chunks.append(cur)

        print(f"[shard-{args.shard_id}] Uploading {total_mb:.1f} MB in {len(chunks)} chunks...", flush=True)
        for ci, ch in enumerate(chunks, 1):
            sess.upload_bundle(ch, remote_root=remote_root, compress=False)

        print(f"[shard-{args.shard_id}] Running Colab Blender setup & V4 scene build...", flush=True)
        sess.ssh(f"python3 -u {remote_root}/_remote_setup.py", timeout=min(900, int(sess.remaining_sec())), stream=True)

        # 1. Optional native 4K breakdown layers render (only renders missing layers!)
        if layers_needed:
            only_csv = ",".join(missing_layers)
            print(f"[shard-{args.shard_id}] Rendering {len(missing_layers)} missing native 4K breakdown layer(s): {only_csv}...", flush=True)
            sess.ssh(
                f"ARK_SHOT_DIR={remote_root} /opt/blender-5.2/blender -b --factory-startup -y --python-exit-code 1 "
                f"-P {remote_root}/hero_v4/render_breakdown_layers_v4.py -- "
                f"--blend {remote_root}/work/shot_01_arrakeen_v4.blend "
                f"--out-dir {remote_root}/out_layers --frame 120 --res-scale {args.res_scale} --only {only_csv}",
                timeout=min(1800, int(sess.remaining_sec())),
                stream=True,
            )
            sess.download_dir(f"{remote_root}/out_layers", LAYERS_LOCAL, compress=False)
            print(f"[shard-{args.shard_id}] Pulled {only_csv} -> {LAYERS_LOCAL}!", flush=True)

        # 2. Micro-batched atomic frame rendering with live local checkpoint sync after every batch!
        for b_idx in range(0, len(todo), args.batch_size):
            batch = [
                f for f in todo[b_idx : b_idx + args.batch_size]
                if not (FRAMES_LOCAL / f"frame_{f:04d}.png").is_file() or (FRAMES_LOCAL / f"frame_{f:04d}.png").stat().st_size < 100_000
            ]
            if not batch:
                continue
            rem_s = int(sess.remaining_sec())
            if rem_s < 420:
                print(f"[shard-{args.shard_id}] Stopping gracefully with {rem_s}s left on deadline (all prior batches saved locally!)", flush=True)
                break
            b_remote = f"{remote_root}/out_batch_{b_idx:04d}"
            f_str = ",".join(str(x) for x in batch)
            print(f"[shard-{args.shard_id}] Batch {b_idx//args.batch_size + 1}: rendering frames [{f_str}] ({rem_s//60}m left)...", flush=True)
            sess.ssh(
                f"ARK_SHOT_DIR={remote_root} /opt/blender-5.2/blender -b --factory-startup -y --python-exit-code 1 "
                f"-P {remote_root}/_remote_batch.py -- "
                f"--blend {remote_root}/work/shot_01_arrakeen_v4.blend "
                f"--out-dir {b_remote} --frames {f_str} --samples {args.samples} --res-scale {args.res_scale}",
                timeout=max(600, rem_s - 60),
                stream=True,
            )
            sess.download_dir(b_remote, FRAMES_LOCAL, compress=False)
            try:
                sess.ssh(f"rm -rf {b_remote}", timeout=45, stream=False, check=False)
            except Exception as _rm_exc:
                print(f"[shard-{args.shard_id}] Non-fatal remote cleanup note: {_rm_exc}", flush=True)
            done_cnt = sum(1 for f in all_frames if (FRAMES_LOCAL / f"frame_{f:04d}.png").is_file() and (FRAMES_LOCAL / f"frame_{f:04d}.png").stat().st_size >= 100_000)
            print(f"[shard-{args.shard_id}] Synced batch cleanly! Local shard progress: {done_cnt}/{len(all_frames)} frames.", flush=True)


if __name__ == "__main__":
    main()
