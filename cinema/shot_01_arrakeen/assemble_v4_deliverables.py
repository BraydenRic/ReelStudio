#!/usr/bin/env python3
"""
Master V4 Native 4K Deliverables Assembler:
  1) `shot_01_arrakeen_v4_4K_CINEMA_10s.mp4`
       True native 4K (2160x3840, 24fps, CRF 15 BT.709 H.264) pure film cut with
       clean SFX-ONLY stereo audio (desert wind + distant cloth grit + Imperial dropship
       sub-turbine + midground ornithopter dragonfly wing-buzz Doppler — ZERO competing music
       so official Hans Zimmer Dune soundtrack layers straight over it in Instagram Reels!).
  2) `shot_01_arrakeen_v4_4K_HOW_IT_WAS_BUILT.mp4`
       True native 4K (2160x3840, 24fps, CRF 15 BT.709 H.264) museum-grade alternating
       LTR <-> RTL directional-wipe breakdown with luminous scanline edge, ultra-clean tracked
       Segoe UI editorial typography, synced stereo wipe whoosh SFX, and seamless live unfreeze!
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

SHOT_DIR = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen")
sys.path.insert(0, str(SHOT_DIR))
import assemble_wipe_breakdown as wb
import build_cinema_audio as aud


def synth_sfx_only_cinema_wav(out_wav: Path, duration: float = 10.0) -> None:
    """Clean theatrical SFX-only desert soundscape (NO brass/music stems!) ready for official Dune Reels audio."""
    stems = aud.synth_5stems(duration, seed=2026)
    # Keep ONLY organic cinema Foley/SFX stems: airy desert wind + subtle cloak grit + heavy dropship & ornithopter pass!
    mix = (
        stems["desert_wind"] * 0.65
        + stems["cloth_grit"] * 0.55
        + stems["ship_rumble"] * 0.85
        + stems["sub_bass"] * 0.22  # subtle low atmospheric air pressure (no melodic notes!)
    )
    mix = aud.apply_fade_edges(mix, fade_in_s=0.18, fade_out_s=0.50)
    raw = out_wav.with_suffix(".raw.wav")
    aud.write_wav_f32(raw, mix)
    # Master gently at -19 LUFS so official Dune soundtrack sits proudly on top without clipping!
    aud.master_two_pass_loudnorm(raw, out_wav, target_i=-19.0, target_tp=-2.0, target_lra=10.0)
    raw.unlink(missing_ok=True)


def encode_cinema_cut(frames_dir: Path, out_mp4: Path, fps: int = 24, start: int = 1, end: int = 240) -> Path:
    frames = [frames_dir / f"frame_{f:04d}.png" for f in range(start, end + 1)]
    missing = [p.name for p in frames if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing {len(missing)} frames (first 5: {missing[:5]})")

    dur = len(frames) / float(fps)
    wav_p = out_mp4.with_suffix(".sfx_only.wav")
    synth_sfx_only_cinema_wav(wav_p, duration=dur)

    # Write concat manifest so arbitrary frame ranges (e.g. 97..144 for 2s Stage 3 proof!) encode cleanly
    flist = out_mp4.with_suffix(".frames.txt")
    lines = []
    for p in frames:
        lines.append(f"file '{p.resolve()}'")
        lines.append(f"duration {1.0 / fps:.8f}")
    lines.append(f"file '{frames[-1].resolve()}'")
    flist.write_text("\n".join(lines) + "\n")

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(flist),
        "-i", str(wav_p),
        "-r", str(fps),
        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    flist.unlink(missing_ok=True)
    wav_p.unlink(missing_ok=True)
    print(f"[deliverables] Encoded {out_mp4} ({out_mp4.stat().st_size/1e6:.2f} MB, {len(frames)}f @ {fps}fps)", flush=True)
    return out_mp4


def encode_wipe_breakdown(frames_dir: Path, layers_dir: Path, out_mp4: Path, fps: int = 24, hook_start: int = 145, hook_end: int = 216, unfreeze_start: int = 121, unfreeze_end: int = 240, hero_frame: int = 120) -> Path:
    hero_png = frames_dir / f"frame_{hero_frame:04d}.png"
    if not hero_png.is_file():
        raise FileNotFoundError(f"Missing hero frame {hero_png}")

    hook_frames = [frames_dir / f"frame_{f:04d}.png" for f in range(hook_start, hook_end + 1) if (frames_dir / f"frame_{f:04d}.png").is_file()]
    unfreeze_frames = [frames_dir / f"frame_{f:04d}.png" for f in range(unfreeze_start, unfreeze_end + 1) if (frames_dir / f"frame_{f:04d}.png").is_file()]

    layer_specs = [
        {"image": str(layers_dir / "01_wireframe.png"),      "title": "PHOTOGRAMMETRY WIREFRAME",    "subtitle": "Quixel Megascans 4K/8K scans & real Wadi Rum DEM",       "poly_label": "1.2M BASE",   "hold_sec": 0.90},
        {"image": str(layers_dir / "02_terrace_cliffs.png"), "title": "8K TERRACE & WADI RUM CLIFFS","subtitle": "Laser-scanned sandstone canyon walls & cracked stairs",  "poly_label": "1.4M SCANS",  "hold_sec": 0.90},
        {"image": str(layers_dir / "03_hero_figure.png"),    "title": "FREMEN HERO & CLOTH SIM",     "subtitle": "Simulated desert cloak, stillsuit pack & wind sashes",   "poly_label": "1.5M POLYS",  "hold_sec": 0.90},
        {"image": str(layers_dir / "04_city_blocks.png"),    "title": "1,192 SCULPTED CITY BLOCKS",  "subtitle": "5 bespoke Arrakeen architectural archetypes across 2.8km","poly_label": "280M INST",  "hold_sec": 1.00},
        {"image": str(layers_dir / "05_citadel_fleet.png"),  "title": "1.58 KM CITADEL & FLEET",     "subtitle": "Sculpted monolith, Dropships & 8-blade Ornithopters",    "poly_label": "282M INST",   "hold_sec": 1.00},
        {"image": str(layers_dir / "06_materials_pbr.png"),  "title": "4K & 8K PBR MICRO-RELIEF",    "subtitle": "True displacement, weathered concrete & raking desert sun","poly_label": "8K PBR",     "hold_sec": 1.05},
        {"image": str(layers_dir / "07_atmosphere_vdb.png"), "title": "OPENVDB STORM CLOUDS & DUST", "subtitle": "Multi-scatter billowing cumulus & canyon-floor haze",    "poly_label": "VDB SIM",     "hold_sec": 1.05},
        {"image": str(hero_png),                             "title": "65MM IMAX FILM GRADE",        "subtitle": "Native 4K AgX contrast, subtle halation & living motion", "poly_label": "NATIVE 4K",  "hold_sec": 0.75},
    ]

    return wb.assemble_wipe_breakdown(
        hook_frames=hook_frames,
        layer_specs=layer_specs,
        unfreeze_frames=unfreeze_frames,
        out_mp4=out_mp4,
        fps=fps,
        wipe_frames=13,
        hook_title="ARRAKEEN · CITY OF 20 MILLION",
        hook_subtitle="100% real 3D Blender 5.2 Cycles · how it was built",
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames-dir", required=True)
    ap.add_argument("--layers-dir", default="")
    ap.add_argument("--out-cinema", required=True)
    ap.add_argument("--out-breakdown", default="")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=240)
    ap.add_argument("--copy-to-downloads", action="store_true")
    args = ap.parse_args()

    fdir = Path(args.frames_dir)
    out_c = encode_cinema_cut(fdir, Path(args.out_cinema), start=args.start, end=args.end)
    dl = Path("/mnt/c/Users/brays/Downloads")
    if args.copy_to_downloads:
        shutil.copy2(out_c, dl / out_c.name)

    if args.out_breakdown and args.layers_dir:
        out_b = encode_wipe_breakdown(
            fdir, Path(args.layers_dir), Path(args.out_breakdown),
            hook_start=max(args.start, min(args.end - 36, 145)),
            hook_end=min(args.end, max(args.start + 35, 216)),
            unfreeze_start=max(args.start, 121) if args.end >= 140 else args.start,
            unfreeze_end=args.end,
            hero_frame=120 if (fdir / "frame_0120.png").is_file() else args.start,
        )
        if args.copy_to_downloads:
            shutil.copy2(out_b, dl / out_b.name)


if __name__ == "__main__":
    main()
