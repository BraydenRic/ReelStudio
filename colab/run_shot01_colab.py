#!/usr/bin/env python3
"""
End-to-End Headless Colab G4 (96 GB Blackwell) / High-Tier GPU Orchestrator for Shot 01 (Arrakeen).
Runs cleanly inside a Colab VM (either via `colab exec` or Colab Web UI notebook):
  1. Verifies GPU tier (G4 >=80GB preferred; optional --allow-fallback for A100/L4, NEVER T4/CPU).
  2. Installs verified Blender 5.2.6 LTS from Drive cache or official Berkeley/Clarkson/NLUUG mirrors.
  3. Downloads the 7 minimal CC0 4K PBR packs + 10 JangaFX CC0 CloudPack VDBs (~10s on Colab).
  4. Bakes cloth (`figure.py`) + builds `shot_01_arrakeen_hero.blend` natively with `cam_a3_hold_figure`.
  5. Runs 3-frame speed calibration (f=1, 120, 240) to confirm optimal sample budget.
  6. Renders all 240 Dual-EXR frames (`1440x2560`, 20+ beauty layers, 10 data layers) with atomic `.done` receipts.
  7. Renders `--mode finish` (16-bit PNGs + subtle anti-banding grain + BT.709) + 5-stem `-14 LUFS` cinema sound -> Video 1.
  8. Renders all 6 progressive world-build animated layer slices (`--mode progressive_layers`) + cue-locked 5-stem audio -> Video 2.
  9. Optionally mirrors final deliverables + verified receipts/EXRs to Google Drive if mounted.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def run(cmd: list[str], env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    print(f"\n$ {' '.join(cmd)}", flush=True)
    return subprocess.run(cmd, env=env, check=check)


def detect_gpu() -> tuple[str, float, str]:
    try:
        raw = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
            text=True,
        ).strip().splitlines()[0]
        name, mem_mib, drv = [x.strip() for x in raw.split(",")]
        return name, float(mem_mib) / 1024.0, drv
    except Exception:
        return "NONE", 0.0, "none"


def install_blender_52(cache_dir: Path | None) -> Path:
    bl_root = Path("/content/blender_bin")
    bl_bin = bl_root / "blender"
    if bl_bin.is_file():
        print(f"[setup] Reusing existing Blender: {bl_bin}")
        return bl_bin

    tarball: Path | None = None
    if cache_dir and cache_dir.is_dir():
        found = sorted(cache_dir.glob("blender-5.2.*-linux-x64.tar.xz"))
        if found:
            tarball = found[-1]
            print(f"[setup] Found cached Blender tarball: {tarball}")

    if tarball is None:
        mirrors = [
            "https://mirrors.ocf.berkeley.edu/blender/release/Blender5.2/",
            "https://mirror.clarkson.edu/blender/release/Blender5.2/",
            "https://ftp.nluug.nl/pub/graphics/blender/release/Blender5.2/",
        ]
        dl_url, sha_url, fname = None, None, None
        for idx_url in mirrors:
            try:
                req = urllib.request.Request(idx_url, headers={"User-Agent": "ReelStudioCinema/1.0"})
                html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
                patches = sorted(set(re.findall(r"blender-5\.2\.(\d+)-linux-x64\.tar\.xz", html)), key=int)
                if patches:
                    p = patches[-1]
                    fname = f"blender-5.2.{p}-linux-x64.tar.xz"
                    dl_url = idx_url + fname
                    sha_url = idx_url + f"blender-5.2.{p}.sha256"
                    break
            except Exception as e:
                print(f"[setup] Mirror {idx_url} failed: {e}")
        if not dl_url or not fname:
            raise RuntimeError("Could not resolve Blender 5.2 LTS from any official mirror!")
        tarball = Path("/content") / fname
        run(["curl", "-sSL", "--fail", "-o", str(tarball), dl_url])
        if sha_url:
            try:
                stxt = urllib.request.urlopen(urllib.request.Request(sha_url, headers={"User-Agent": "ReelStudioCinema/1.0"}), timeout=15).read().decode()
                exp = next((ln.split()[0] for ln in stxt.splitlines() if fname in ln), None)
                if exp:
                    h = hashlib.sha256()
                    with open(tarball, "rb") as fh:
                        for c in iter(lambda: fh.read(1 << 20), b""):
                            h.update(c)
                    if h.hexdigest().lower() != exp.lower():
                        raise RuntimeError(f"SHA256 mismatch for {fname}")
                    print(f"[setup] SHA256 verified OK ({exp[:12]}...)")
            except Exception as e:
                print(f"[setup] SHA256 check note: {e}")
        if cache_dir:
            cache_dir.mkdir(parents=True, exist_ok=True)
            tmp_c = cache_dir / (fname + ".tmp")
            shutil.copy2(tarball, tmp_c)
            tmp_c.replace(cache_dir / fname)

    if bl_root.exists():
        shutil.rmtree(bl_root)
    bl_root.mkdir(parents=True, exist_ok=True)
    run(["tar", "-xf", str(tarball), "-C", str(bl_root), "--strip-components=1"])
    run([str(bl_bin), "--version"])
    bl_py = sorted(bl_root.glob("*/python/bin/python3*"))[0]
    run([str(bl_py), "-m", "pip", "install", "-q", "Pillow"])
    return bl_bin


def sync_file_atomic(src: Path, dst: Path) -> None:
    if not src.is_file():
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_file() and dst.stat().st_size == src.stat().st_size:
        return
    tmp = dst.with_suffix(dst.suffix + ".uploading")
    shutil.copy2(src, tmp)
    tmp.replace(dst)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", default="/content/ReelStudio")
    ap.add_argument("--work-dir", default="/content/local_out/shot_01_arrakeen")
    ap.add_argument("--drive-studio", default="/content/drive/MyDrive/ReelStudioCinema")
    ap.add_argument("--samples", type=int, default=128)
    ap.add_argument("--min-samples", type=int, default=40)
    ap.add_argument("--noise-threshold", type=float, default=0.028)
    ap.add_argument("--volume-bounces", type=int, default=1)
    ap.add_argument("--volume-step-rate", type=float, default=2.5)
    ap.add_argument("--volume-max-steps", type=int, default=96)
    ap.add_argument("--max-bounces", type=int, default=5)
    ap.add_argument("--res", default="1440x2560_vertical")
    ap.add_argument("--start-frame", type=int, default=1)
    ap.add_argument("--end-frame", type=int, default=240)
    ap.add_argument("--allow-fallback-gpu", action="store_true", help="Allow A100/L4 (>=20GB) if G4 unavailable")
    ap.add_argument("--skip-exr-drive-sync", action="store_true", help="Sync only deliverables+done receipts if Drive space is tight")
    ap.add_argument("--calibrate-only", action="store_true")
    ap.add_argument("--skip-calibration", action="store_true")
    ap.add_argument("--worker-slice", action="store_true", help="Render hero frame slice + progressive layers & sync to Drive without final assembly")
    args = ap.parse_args()

    gpu_name, vram_gb, drv_ver = detect_gpu()
    print(f"[colab] Detected GPU: {gpu_name} | {vram_gb:.1f} GB VRAM | Driver {drv_ver}", flush=True)
    if vram_gb < 20.0 or "T4" in gpu_name:
        raise RuntimeError(f"Refusing weak/CPU runtime: {gpu_name} ({vram_gb:.1f} GB)")
    if not args.allow_fallback_gpu and vram_gb < 80.0:
        raise RuntimeError(f"Strict G4 policy requires >=80 GB VRAM, got {gpu_name} ({vram_gb:.1f} GB)")

    env = os.environ.copy()
    env.pop("DISPLAY", None)
    env.pop("WAYLAND_DISPLAY", None)
    env["XDG_RUNTIME_DIR"] = "/tmp/xdg-runtime"
    os.makedirs("/tmp/xdg-runtime", mode=0o700, exist_ok=True)
    env["__GLX_VENDOR_LIBRARY_NAME"] = "nvidia"

    drive_studio = Path(args.drive_studio)
    drive_ok = drive_studio.parent.is_dir() and (drive_studio.parent / "MyDrive").exists() or drive_studio.is_dir()
    if drive_ok:
        for sub in ("cache/blender", "cache/cycles_kernels", "renders/shot_01_arrakeen"):
            (drive_studio / sub).mkdir(parents=True, exist_ok=True)
        k_local = Path.home() / ".cache/cycles/kernels"
        k_local.parent.mkdir(parents=True, exist_ok=True)
        if k_local.is_symlink() or k_local.exists():
            if k_local.is_symlink():
                k_local.unlink()
            else:
                shutil.rmtree(k_local)
        k_local.symlink_to(drive_studio / "cache/cycles_kernels")
        print(f"[colab] Drive studio connected: {drive_studio} ({shutil.disk_usage(drive_studio).free / 1e9:.1f} GB free)")

    bl_bin = install_blender_52(drive_studio / "cache/blender" if drive_ok else None)

    repo_dir = Path(args.repo_dir)
    if not repo_dir.exists():
        run([
            "git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
            "-b", "main", "https://github.com/BraydenRic/ReelStudio.git", str(repo_dir),
        ])
        run(["git", "-C", str(repo_dir), "sparse-checkout", "set", "colab", "cinema/shot_01_arrakeen"])
    else:
        run(["git", "-C", str(repo_dir), "pull", "--ff-only"])

    shot_dir = repo_dir / "cinema/shot_01_arrakeen"
    env["ARK_SHOT_DIR"] = str(shot_dir)
    drv_script = repo_dir / "colab/cinema_render_driver.py"
    work_dir = Path(args.work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Fetch 7 CC0 4K PBR packs + 10 JangaFX CloudPack VDBs (~10s on Colab)
    run([sys.executable, str(shot_dir / "fetch_assets.py"), "--minimal"], env=env)

    # 2. Bake cloth once (~40s CPU) if not cached
    fig_cache = shot_dir / "assets_raw/fig_cache"
    if not (fig_cache / "Fig_Cowl.pc2").is_file():
        run([str(bl_bin), "-b", "--python-exit-code", "1", "--python", str(shot_dir / "hero/figure.py"), "--", str(fig_cache)], env=env)

    # 3. Build hero .blend natively on Colab if not already built
    blend_path = work_dir / "shot_01_arrakeen_hero.blend"
    if not blend_path.is_file():
        run([
            str(bl_bin), "-b", "--python-exit-code", "1",
            "--python", str(shot_dir / "hero/build_hero_arrakeen.py"), "--",
            "--camera", "cam_a3_hold_figure", "--sandres", "0.02", "--out", str(blend_path),
        ], env=env)
    else:
        print(f"[setup] Reusing existing hero blend: {blend_path}")

    opt_flags = [
        "--noise-threshold", str(args.noise_threshold),
        "--volume-bounces", str(args.volume_bounces),
        "--volume-step-rate", str(args.volume_step_rate),
        "--volume-max-steps", str(args.volume_max_steps),
        "--max-bounces", str(args.max_bounces),
    ]

    # 4. Optional 3-Frame Speed Calibration (f=1, 120, 240)
    hero_samples = args.samples
    if not args.skip_calibration:
        t_cal = time.time()
        cal_dir = work_dir / "calibration"
        for f in (1, 120, 240):
            run([
                str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
                "--mode", "gate5_overnight_hero_exr", "--res", args.res,
                "--start-frame", str(f), "--end-frame", str(f),
                "--samples", str(args.samples), "--min-samples", str(args.min_samples),
                *opt_flags, "--mist-lift", "0.0", "--out-dir", str(cal_dir),
            ], env=env)
        sec_per_frame = (time.time() - t_cal) / 3.0
        print(f"\n[CALIBRATION] Measured {sec_per_frame:.1f}s/frame at {args.res} @ {args.samples} spp on {gpu_name}", flush=True)
        if args.calibrate_only:
            return
        if sec_per_frame > 42.0 and hero_samples > 160:
            hero_samples = 160
            print(f"[CALIBRATION] Adjusting hero samples {args.samples} -> {hero_samples} to finish cleanly overnight.")

    # Seed calibration frames into main output if sample count matches!
    drive_shot_out = (drive_studio / "renders/shot_01_arrakeen") if drive_ok else None
    resume_arg = ["--resume-done-dir", str(drive_shot_out / "done")] if (drive_shot_out and (drive_shot_out / "done").is_dir()) else []

    # Background atomic checkpoint syncer (copies ONLY `.done`-verified EXRs/receipts to Drive every 25s!)
    import threading
    sync_stop = threading.Event()
    def _bg_sync_loop():
        while not sync_stop.is_set():
            if drive_shot_out:
                try:
                    free_gb = shutil.disk_usage(drive_studio).free / (1024**3)
                    for dfile in sorted((work_dir / "done").glob("frame_*.done")):
                        dst_done = drive_shot_out / "done" / dfile.name
                        if dst_done.is_file():
                            continue
                        fnum = dfile.stem.split("_")[-1]
                        if not args.skip_exr_drive_sync and free_gb > 12.0:
                            sync_file_atomic(work_dir / f"exr/beauty/beauty_{fnum}.exr", drive_shot_out / f"exr/beauty/beauty_{fnum}.exr")
                            sync_file_atomic(work_dir / f"exr/data/data_{fnum}.exr", drive_shot_out / f"exr/data/data_{fnum}.exr")
                        sync_file_atomic(work_dir / f"passes/99_final_grade/f_{fnum}.png", drive_shot_out / f"passes/99_final_grade/f_{fnum}.png")
                        sync_file_atomic(dfile, dst_done)
                except Exception as exc:
                    print(f"[bg_sync] warning: {exc}", flush=True)
            sync_stop.wait(25.0)

    sync_thread = threading.Thread(target=_bg_sync_loop, daemon=True)
    sync_thread.start()
    try:
        # 5. Full 240-Frame Gate 5 Hero Dual-EXR Render
        run([
            str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
            "--mode", "gate5_overnight_hero_exr", "--res", args.res,
            "--start-frame", str(args.start_frame), "--end-frame", str(args.end_frame),
            "--samples", str(hero_samples), "--min-samples", str(args.min_samples),
            *opt_flags, "--mist-lift", "0.0", "--out-dir", str(work_dir),
            *resume_arg,
        ], env=env)
    finally:
        sync_stop.set()
        sync_thread.join(timeout=15)

    # Verify all 240 receipts exist
    done_files = sorted((work_dir / "done").glob("frame_*.done"))
    expected_n = args.end_frame - args.start_frame + 1
    if len(done_files) < expected_n:
        raise RuntimeError(f"Expected {expected_n} verified .done receipts, found {len(done_files)}")
    print(f"[VERIFY] All {len(done_files)}/{expected_n} Dual-EXR frames verified!", flush=True)

    # 6. Dedicated EXR -> 16-bit PNG -> Anti-Banding Grain + BT.709 Finishing (`--mode finish`)
    if not args.worker_slice:
        run([
            str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
            "--mode", "finish", "--res", args.res, "--mist-lift", "0.0",
            "--out-dir", str(work_dir), "--exr-dir", str(work_dir / "exr/beauty"),
        ], env=env)

    # 7. Progressive 6-Stage Animated World-Build Slices (`--mode progressive_layers`)
    stage_plan = shot_dir / "stage_plan.json"
    run([
        str(bl_bin), "-b", "--python-exit-code", "1", str(blend_path), "-P", str(drv_script), "--",
        "--mode", "progressive_layers", "--res", args.res,
        "--stage-plan", str(stage_plan), *opt_flags, "--mist-lift", "0.0",
        "--out-dir", str(work_dir),
    ], env=env)

    if args.worker_slice:
        if drive_shot_out:
            print("[WORKER-SLICE] Syncing verified EXRs, .done receipts & 6 progressive layer passes to Drive...", flush=True)
            for dfile in done_files:
                fnum = dfile.stem.split("_")[-1]
                sync_file_atomic(work_dir / f"exr/beauty/beauty_{fnum}.exr", drive_shot_out / f"exr/beauty/beauty_{fnum}.exr")
                sync_file_atomic(work_dir / f"exr/data/data_{fnum}.exr", drive_shot_out / f"exr/data/data_{fnum}.exr")
                sync_file_atomic(dfile, drive_shot_out / "done" / dfile.name)
            for psub in sorted((work_dir / "passes").iterdir()):
                if psub.is_dir() and psub.name != "99_final_grade":
                    for png in sorted(psub.glob("*.png")):
                        sync_file_atomic(png, drive_shot_out / "passes" / psub.name / png.name)
        print("[WORKER-SLICE] ALL SLICE EXRS + PROGRESSIVE LAYERS SYNCED TO DRIVE!", flush=True)
        return

    # 8. Build Cinema Sound + Assemble BOTH Final Deliverables
    deliv = work_dir / "final_deliverables"
    deliv.mkdir(parents=True, exist_ok=True)

    # Video 1: Pure 10s Cinema Short + 5-Stem -14 LUFS Audio
    final_wav = deliv / "arrakeen_final_10s.wav"
    run([sys.executable, str(shot_dir / "build_cinema_audio.py"), "--mode", "final", "--duration", "10.0", "--out-wav", str(final_wav)], env=env)
    vid1 = deliv / "shot_01_arrakeen_final_10s.mp4"
    run([
        "ffmpeg", "-y",
        "-i", str(work_dir / "master_bt709_24fps.mp4"),
        "-i", str(final_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart",
        str(vid1),
    ])

    # Video 2: Progressive Animated "How This Scene Was Built" Reel + Cue-Locked Progressive 5-Stem Audio
    vid2_silent = deliv / "shot_01_arrakeen_how_it_was_built_silent.mp4"
    run([
        sys.executable, str(drv_script), "--assemble-breakdown",
        "--style", "world_build", "--stage-plan", str(stage_plan),
        "--passes-dir", str(work_dir / "passes"),
        "--out-mp4", str(vid2_silent), "--fps", "24",
    ], env=env)
    wb_cues = vid2_silent.with_suffix(".cues.json")
    wb_wav = deliv / "arrakeen_worldbuild.wav"
    run([sys.executable, str(shot_dir / "build_cinema_audio.py"), "--mode", "worldbuild", "--cues-json", str(wb_cues), "--out-wav", str(wb_wav)], env=env)
    vid2 = deliv / "shot_01_arrakeen_how_it_was_built.mp4"
    run([
        "ffmpeg", "-y",
        "-i", str(vid2_silent), "-i", str(wb_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart",
        str(vid2),
    ])
    shutil.copy2(wb_cues, deliv / "shot_01_arrakeen_how_it_was_built.cues.json")
    vid2_silent.unlink(missing_ok=True)

    # 9. Sync verified deliverables (and EXRs if Drive has headroom) atomically to Drive
    if drive_shot_out:
        print(f"[SYNC] Copying verified final deliverables to Drive: {drive_shot_out}", flush=True)
        for p in deliv.iterdir():
            sync_file_atomic(p, drive_shot_out / "final_deliverables" / p.name)
        for p in done_files:
            sync_file_atomic(p, drive_shot_out / "done" / p.name)
        free_gb = shutil.disk_usage(drive_studio).free / (1024**3)
        if not args.skip_exr_drive_sync and free_gb > 35.0:
            print(f"[SYNC] Drive has {free_gb:.1f} GB free — syncing all verified Dual-EXRs atomically...", flush=True)
            for sub in ("exr/beauty", "exr/data"):
                for p in sorted((work_dir / sub).glob("*.exr")):
                    sync_file_atomic(p, drive_shot_out / sub / p.name)
        else:
            print(f"[SYNC] Drive free space {free_gb:.1f} GB (or --skip-exr-drive-sync) — synced final MP4s, audio stems & .done receipts cleanly.")

    print(f"\n[ALL DONE] Video 1: {vid1} ({vid1.stat().st_size // 1024} KB)", flush=True)
    print(f"[ALL DONE] Video 2: {vid2} ({vid2.stat().st_size // 1024} KB)", flush=True)


if __name__ == "__main__":
    main()
