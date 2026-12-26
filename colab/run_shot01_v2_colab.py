#!/usr/bin/env python3
"""
Colab G4 (96 GB) / H100 / A100 / L4 Orchestrator for Shot 01 V2 (HYPERREAL OVERHAUL).
Supports two clean modes:
  1. `--hero-still-only`: Fetches all 31 CC0 photogrammetry scans + Wadi Rum DEM + 4K EXR PBRs,
     builds `shot_01_arrakeen_v2_ultra.blend` with `--quality ultra` (LOD0/1 scans + Cycles 0.75px
     Adaptive Micro-Displacement!), renders full-res 1440x2560 frames (f=120 & f=240) + 100% foreground
     & city crops (~0.5 CCU, ~4 min) so the user approves true hyperrealism BEFORE burning 240 frames!
  2. Default full render: 240 Dual-EXRs -> `--mode finish` BT.709 Master -> Video 1 (`-14 LUFS`)
     + 6 V2 progressive layers (incl. ShaderNodeWireframe + macro zoom + split_wipe) -> Video 2!
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

from PIL import Image

# Reuse verified Blender 5.2.6 installer & atomic sync helpers from V1 orchestrator
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_shot01_colab import detect_gpu, install_blender_52, run, sync_file_atomic


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", default="/content/ReelStudio")
    ap.add_argument("--work-dir", default="")
    ap.add_argument("--drive-studio", default="/content/drive/MyDrive/ReelStudioCinema")
    ap.add_argument("--version-tag", default="v3", help="Version tag for output/Drive folders and filenames (e.g. v2, v3)")
    ap.add_argument("--breakdown-style", default="locked_pop", choices=("locked_pop", "world_build"), help="Viral breakdown style")
    ap.add_argument("--force-rebuild", action="store_true", help="Force rebuild of .blend even if it already exists")
    ap.add_argument("--quality", default="ultra", choices=("local", "ultra"))
    ap.add_argument("--model-res", default="4k", choices=("2k", "4k"))
    ap.add_argument("--samples", type=int, default=128)
    ap.add_argument("--min-samples", type=int, default=36)
    ap.add_argument("--noise-threshold", type=float, default=0.024)
    ap.add_argument("--volume-bounces", type=int, default=2)
    ap.add_argument("--volume-step-rate", type=float, default=2.0)
    ap.add_argument("--volume-max-steps", type=int, default=128)
    ap.add_argument("--max-bounces", type=int, default=6)
    ap.add_argument("--res", default="1440x2560_vertical")
    ap.add_argument("--start-frame", type=int, default=1)
    ap.add_argument("--end-frame", type=int, default=240)
    ap.add_argument("--hero-still-only", action="store_true", help="Render cloud-native G4 ULTRA lookdev pack (f1, f120 + 4 crops, f240, wireframe f15)")
    ap.add_argument("--allow-fallback-gpu", action="store_true", help="Allow A100/L4 (>=20 GB) if G4/H100 unavailable")
    ap.add_argument("--skip-exr-drive-sync", action="store_true")
    args = ap.parse_args()
    vtag = args.version_tag
    if not args.work_dir:
        args.work_dir = f"/content/local_out/shot_01_arrakeen_{vtag}"

    gpu_name, vram_gb, drv_ver = detect_gpu()
    print(f"[colab-v2] Detected GPU: {gpu_name} | {vram_gb:.1f} GB VRAM | Driver {drv_ver}", flush=True)
    if vram_gb < 20.0 or "T4" in gpu_name:
        raise RuntimeError(f"Refusing weak/CPU runtime: {gpu_name} ({vram_gb:.1f} GB)")
    if not args.allow_fallback_gpu and vram_gb < 75.0:
        raise RuntimeError(f"Strict high-tier policy requires >=75 GB VRAM (G4/H100/A100-80), got {gpu_name} ({vram_gb:.1f} GB)")

    env = os.environ.copy()
    env.pop("DISPLAY", None)
    env.pop("WAYLAND_DISPLAY", None)
    env["XDG_RUNTIME_DIR"] = "/tmp/xdg-runtime"
    os.makedirs("/tmp/xdg-runtime", mode=0o700, exist_ok=True)
    env["__GLX_VENDOR_LIBRARY_NAME"] = "nvidia"
    env["PYTHONUNBUFFERED"] = "1"

    drive_studio = Path(args.drive_studio)
    drive_ok = drive_studio.parent.is_dir() and ((drive_studio.parent / "MyDrive").exists() or drive_studio.is_dir())
    if drive_ok:
        for sub in ("cache/blender", "cache/cycles_kernels", f"renders/shot_01_arrakeen_{vtag}"):
            (drive_studio / sub).mkdir(parents=True, exist_ok=True)
        k_local = Path.home() / ".cache/cycles/kernels"
        k_local.parent.mkdir(parents=True, exist_ok=True)
        if k_local.is_symlink() or k_local.exists():
            if k_local.is_symlink():
                k_local.unlink()
            else:
                shutil.rmtree(k_local)
        k_local.symlink_to(drive_studio / "cache/cycles_kernels")

    bl_bin = install_blender_52(drive_studio / "cache/blender" if drive_ok else None)

    repo_dir = Path(args.repo_dir)
    if not repo_dir.exists():
        run([
            "git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
            "-b", "main", "https://github.com/BraydenRic/ReelStudio.git", str(repo_dir),
        ])
        run(["git", "-C", str(repo_dir), "sparse-checkout", "set", "colab", "cinema/shot_01_arrakeen"])
    else:
        run(["git", "-C", str(repo_dir), "sparse-checkout", "add", "colab", "cinema/shot_01_arrakeen"])
        run(["git", "-C", str(repo_dir), "pull", "--ff-only"])

    shot_dir = repo_dir / "cinema/shot_01_arrakeen"
    env["ARK_SHOT_DIR"] = str(shot_dir)
    drv_script = repo_dir / "colab/cinema_render_driver.py"
    work_dir = Path(args.work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    # 0. Restore pre-baked V2 cloth & VDB caches from Drive (skips ~12 min cloth bake!)
    v2_assets = shot_dir / "assets_v2"
    v2_assets.mkdir(parents=True, exist_ok=True)
    if drive_ok:
        for sub in ("fig_cache", "vdb_cache"):
            src_c = drive_studio / "cache/v2_caches" / sub
            dst_c = v2_assets / sub
            if src_c.is_dir() and (not dst_c.is_dir() or not any(dst_c.iterdir())):
                shutil.copytree(src_c, dst_c, dirs_exist_ok=True)
                print(f"[colab-v2] Restored {sub} from Drive cache ({len(list(dst_c.iterdir()))} files)", flush=True)

    # 1. Fetch V1 minimal CC0 assets (CloudPack VDBs + base PBRs) + ALL 31 V2 Photogrammetry 3D Scans & Wadi Rum DEM!
    run([sys.executable, str(shot_dir / "fetch_assets.py"), "--minimal"], env=env)
    run([sys.executable, str(shot_dir / "fetch_v2_hyperreal_assets.py"), "--model-res", args.model_res, "--workers", "8"], env=env)

    # 2. Bake V2 cloth cache (`hero_v2/figure.py`) if missing, and persist to Drive cache
    fig_cache = shot_dir / "assets_v2/fig_cache"
    if not (fig_cache / "Fig_Cloth.pc2").is_file() or not (fig_cache / "Fig_Sash.pc2").is_file():
        run([
            str(bl_bin), "-b", "--factory-startup", "--python-exit-code", "1",
            "-P", str(shot_dir / "hero_v2/figure.py"), "--",
            "--bake", "--out", str(fig_cache),
        ], env=env)
        if drive_ok:
            shutil.copytree(fig_cache, drive_studio / "cache/v2_caches/fig_cache", dirs_exist_ok=True)

    # 3. Build hyperreal .blend with `--quality ultra`
    blend_path = work_dir / f"shot_01_arrakeen_{vtag}_{args.quality}.blend"
    if args.force_rebuild or not blend_path.is_file():
        run([
            str(bl_bin), "-b", "--factory-startup", "--python-exit-code", "1",
            "-P", str(shot_dir / "hero_v2/build_hero_arrakeen_v2.py"), "--",
            "--camera", "cam_a3_hold_figure", "--quality", args.quality, "--out", str(blend_path),
        ], env=env)
    else:
        print(f"[colab-v2] Reusing existing blend: {blend_path}", flush=True)

    v2_finish = shot_dir / "hero_v2/finish.py"
    finish_arg = ["--finish-module", str(v2_finish)] if v2_finish.is_file() else []

    opt_flags = [
        "--noise-threshold", str(args.noise_threshold),
        "--volume-bounces", str(args.volume_bounces),
        "--volume-step-rate", str(args.volume_step_rate),
        "--volume-max-steps", str(args.volume_max_steps),
        "--max-bounces", str(args.max_bounces),
    ]
    drive_shot_out = (drive_studio / f"renders/shot_01_arrakeen_{vtag}") if drive_ok else None

    if args.hero_still_only:
        still_dir = work_dir / "hero_still_gate"
        if args.force_rebuild and still_dir.exists():
            shutil.rmtree(still_dir)
        still_dir.mkdir(parents=True, exist_ok=True)
        for f in (1, 120, 240):
            t0 = time.time()
            run([
                str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
                "--mode", "gate5_overnight_hero_exr", "--res", args.res,
                "--start-frame", str(f), "--end-frame", str(f),
                "--samples", str(args.samples), "--min-samples", str(args.min_samples),
                *opt_flags, "--mist-lift", "0.0", *finish_arg, "--out-dir", str(still_dir),
            ], env=env)
            print(f"[{vtag.upper()}-STILL] Frame {f} EXR rendered in {time.time() - t0:.1f}s", flush=True)
        run([
            str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
            "--mode", "finish", "--res", args.res, "--mist-lift", "0.0", *finish_arg,
            "--out-dir", str(still_dir), "--exr-dir", str(still_dir / "exr/beauty"),
        ], env=env)
        # Also render 1 frame of `01_wireframe` (f=15) to verify clean photogrammetry cliff & Wadi Rum DEM wireframe!
        import json as _json
        wf_plan = still_dir / "wf_check_plan.json"
        wf_plan.write_text(_json.dumps({
            "managed_collections": ["01_Rampart_Figure", "02_Canyon_Cliffs", "03_City_Instances", "04_Citadel_Ships", "06_Atmosphere_Volumes_Clouds"],
            "always_keep_collections": ["00_Cameras_Lights"],
            "stages": [{
                "dir": "01_wireframe_check", "title": "WIREFRAME CHECK",
                "collections": ["01_Rampart_Figure", "02_Canyon_Cliffs"],
                "frame_start": 15, "frame_end": 15, "use_wireframe_shader": True, "samples": 24,
            }],
        }))
        run([
            str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
            "--mode", "progressive_layers", "--res", args.res,
            "--stage-plan", str(wf_plan), *opt_flags, "--mist-lift", "0.0", "--out-dir", str(still_dir),
        ], env=env)
        # Generate full-res masters + 4 surgical 100% inspection crops for ruthless cloud-native G4 lookdev!
        out_pack = still_dir / "approval_pack"
        out_pack.mkdir(parents=True, exist_ok=True)
        for f in (1, 120, 240):
            src = still_dir / f"passes/99_final_grade/f_{f:04d}.png"
            im = Image.open(src).convert("RGB")
            w, h = im.size
            im.save(out_pack / f"{vtag}_ultra_f{f:04d}_full.jpg", quality=95)
            if f == 1:
                # 100% shadowed foreground sand + boots + debris crop
                im.crop((int(w * 0.04), int(h * 0.68), int(w * 0.88), int(h * 0.99))).save(out_pack / f"{vtag}_ultra_f0001_crop_sand.jpg", quality=95)
            elif f == 120:
                # 1) Foreground figure, spiral puttees, relay box & airborne sand sparks
                im.crop((int(w * 0.14), int(h * 0.58), int(w * 0.99), int(h * 0.92))).save(out_pack / f"{vtag}_ultra_f0120_crop_fg_relay.jpg", quality=95)
                # 2) Mid-Citadel flank micro-architecture + hero descending drop-ship + multi-layer clouds
                im.crop((int(w * 0.08), int(h * 0.04), int(w * 0.96), int(h * 0.48))).save(out_pack / f"{vtag}_ultra_f0120_crop_citadel_clouds.jpg", quality=95)
                # 3) Midground city + closer banking ornithopters + LOD0 cliffs
                im.crop((int(w * 0.04), int(h * 0.42), int(w * 0.96), int(h * 0.72))).save(out_pack / f"{vtag}_ultra_f0120_crop_city_thopters.jpg", quality=95)
        wf_src = still_dir / "passes/01_wireframe_check/f_0015.png"
        if wf_src.is_file():
            Image.open(wf_src).convert("RGB").save(out_pack / f"{vtag}_ultra_f0015_wireframe.jpg", quality=95)
        tar_p = Path(f"/content/shot01_{vtag}_lookdev_pack.tar")
        with tarfile.open(tar_p, "w") as tf:
            for p in sorted(out_pack.iterdir()):
                tf.add(p, arcname=p.name)
        if drive_shot_out:
            for p in sorted(out_pack.iterdir()):
                sync_file_atomic(p, drive_shot_out / "approval_pack" / p.name)
        print(f"[{vtag.upper()}-LOOKDEV DONE] Bundle: {tar_p} ({tar_p.stat().st_size // 1024} KB)", flush=True)
        return

    # Full 240-Frame V2 Hero Dual-EXR (with atomic Drive background sync + resume)
    import threading
    resume_arg = ["--resume-done-dir", str(drive_shot_out / "done")] if (drive_shot_out and (drive_shot_out / "done").is_dir()) else []
    sync_stop = threading.Event()
    def _sync_once():
        if not drive_shot_out:
            return
        try:
            free_gb = shutil.disk_usage(drive_studio).free / (1024**3)
            for dfile in sorted((work_dir / "done").glob("frame_*.done")):
                dst_done = drive_shot_out / "done" / dfile.name
                if dst_done.is_file():
                    continue
                fnum = dfile.stem.split("_")[-1]
                if not args.skip_exr_drive_sync and free_gb > 18.0:
                    sync_file_atomic(work_dir / f"exr/beauty/beauty_{fnum}.exr", drive_shot_out / f"exr/beauty/beauty_{fnum}.exr")
                    sync_file_atomic(work_dir / f"exr/data/data_{fnum}.exr", drive_shot_out / f"exr/data/data_{fnum}.exr")
                sync_file_atomic(dfile, dst_done)
        except Exception as exc:
            print(f"[bg_sync_v2] warning: {exc}", flush=True)

    def _bg_sync_loop():
        while not sync_stop.is_set():
            _sync_once()
            sync_stop.wait(25.0)
    sync_thread = threading.Thread(target=_bg_sync_loop, daemon=True)
    sync_thread.start()
    try:
        run([
            str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
            "--mode", "gate5_overnight_hero_exr", "--res", args.res,
            "--start-frame", str(args.start_frame), "--end-frame", str(args.end_frame),
            "--samples", str(args.samples), "--min-samples", str(args.min_samples),
            *opt_flags, "--mist-lift", "0.0", *finish_arg, "--out-dir", str(work_dir), *resume_arg,
        ], env=env)
    finally:
        sync_stop.set()
        sync_thread.join(timeout=30)
        _sync_once()  # Flush final 1-2 frames cleanly after Blender exits!

    # Ensure ALL previously Drive-offloaded beauty EXRs are visible locally for `--mode finish` across disconnects!
    local_beauty = work_dir / "exr/beauty"
    local_beauty.mkdir(parents=True, exist_ok=True)
    if drive_shot_out and (drive_shot_out / "exr/beauty").is_dir():
        for remote_exr in sorted((drive_shot_out / "exr/beauty").glob("beauty_*.exr")):
            dst_exr = local_beauty / remote_exr.name
            if not dst_exr.exists():
                dst_exr.symlink_to(remote_exr)

    run([
        str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
        "--mode", "finish", "--res", args.res, "--mist-lift", "0.0", *finish_arg,
        "--out-dir", str(work_dir), "--exr-dir", str(local_beauty),
    ], env=env)
    stage_plan = shot_dir / ("stage_plan_v3_locked_pop.json" if args.breakdown_style == "locked_pop" else "stage_plan_v2.json")
    run([
        str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
        "--mode", "progressive_layers", "--res", args.res,
        "--stage-plan", str(stage_plan), *opt_flags, "--mist-lift", "0.0",
        "--out-dir", str(work_dir),
    ], env=env)

    deliv = work_dir / "final_deliverables"
    deliv.mkdir(parents=True, exist_ok=True)
    final_wav = deliv / f"arrakeen_{vtag}_final_10s.wav"
    run([sys.executable, str(shot_dir / "build_cinema_audio.py"), "--mode", "final", "--duration", "10.0", "--out-wav", str(final_wav)], env=env)
    vid1 = deliv / f"shot_01_arrakeen_{vtag}_final_10s.mp4"
    run([
        "ffmpeg", "-y", "-i", str(work_dir / "master_bt709_24fps.mp4"), "-i", str(final_wav),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", str(vid1),
    ])

    vid2_silent = deliv / f"shot_01_arrakeen_{vtag}_how_it_was_built_silent.mp4"
    run([
        sys.executable, str(drv_script), "--assemble-breakdown", "--style", args.breakdown_style,
        "--stage-plan", str(stage_plan), "--passes-dir", str(work_dir / "passes"),
        "--out-mp4", str(vid2_silent), "--fps", "24",
    ], env=env)
    wb_cues = vid2_silent.with_suffix(".cues.json")
    wb_wav = deliv / f"arrakeen_{vtag}_worldbuild.wav"
    run([sys.executable, str(shot_dir / "build_cinema_audio.py"), "--mode", "worldbuild", "--cues-json", str(wb_cues), "--out-wav", str(wb_wav)], env=env)
    vid2 = deliv / f"shot_01_arrakeen_{vtag}_how_it_was_built.mp4"
    run([
        "ffmpeg", "-y", "-i", str(vid2_silent), "-i", str(wb_wav),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", str(vid2),
    ])
    shutil.copy2(wb_cues, deliv / f"shot_01_arrakeen_{vtag}_how_it_was_built.cues.json")
    vid2_silent.unlink(missing_ok=True)

    tar_path = Path(f"/content/shot01_{vtag}_deliverables_bundle.tar")
    with tarfile.open(tar_path, "w") as tf:
        for p in sorted(deliv.iterdir()):
            if p.is_file():
                tf.add(p, arcname=p.name)
    if drive_shot_out:
        for p in sorted(deliv.iterdir()):
            if p.is_file():
                sync_file_atomic(p, drive_shot_out / "final_deliverables" / p.name)
        sync_file_atomic(work_dir / "master_bt709_24fps.mp4", drive_shot_out / "master_bt709_24fps.mp4")
    print(f"[{vtag.upper()} ALL DONE] {vid1} ({vid1.stat().st_size//1024} KB) | {vid2} ({vid2.stat().st_size//1024} KB)", flush=True)


if __name__ == "__main__":
    main()
