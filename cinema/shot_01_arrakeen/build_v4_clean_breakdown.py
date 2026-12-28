#!/usr/bin/env python3
"""
Ultra-Clean A24 / Apple Editorial Native 4K Breakdown Builder (0.00 CCU local re-cut).
- Minimal 2-line cinema typography (zero subtitles, zero progress bar, zero stats clutter!)
- Slower, hypnotic 20-frame (0.83s) cubic-eased alternating LTR <-> RTL scanline wipes
- Generous 1.35s-1.60s holds across 7 dramatic high-impact layers (zero filler layer!)
- Pure zero-phase 64-bit clean theater-bass Hans Zimmer 'Paul's Dream' audio ending right on 03:21.7 climax!
"""
from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

SHOT = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen")
OUT = SHOT / "renders/v4_studio"
FRAMES = OUT / "frames_4k"
LAYERS = OUT / "layers_4k"
FONTS = SHOT / "assets_v4_studio/fonts"
SCORE = SHOT / "assets_v4_studio/audio/pauls_dream_official.wav"
DL = Path("/mnt/c/Users/brays/Downloads")

sys.path.insert(0, str(SHOT))
import assemble_wipe_breakdown as wb


def _font(cands: list[str], sz: int) -> ImageFont.FreeTypeFont:
    for p in cands:
        if Path(p).is_file():
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def build_minimal_a24_overlay(width: int, height: int, kicker: str, title: str) -> Image.Image:
    """Whisper-clean 2-line luxury A24/Apple editorial overlay in Reels safe zone (ZERO clutter!)."""
    sc = width / 1440.0
    ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sh = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    # Ultra-subtle invisible sky top-readability feather (max alpha 92 — zero dark bar!)
    gh = int(380 * sc)
    g = np.zeros((height, width, 4), dtype=np.uint8)
    ys = np.linspace(1.0, 0.0, gh, dtype=np.float32) ** 2.0
    g[:gh, :, 3] = np.clip(ys[:, None] * 96.0, 0, 255).astype(np.uint8)
    ov = Image.alpha_composite(ov, Image.fromarray(g, "RGBA"))

    f_k = _font([str(FONTS / "seguisb.ttf"), str(FONTS / "segoeui.ttf")], max(16, int(22 * sc)))
    f_t = _font([str(FONTS / "segoeuil.ttf"), str(FONTS / "segoeui.ttf")], max(28, int(54 * sc)))
    # Use regular weight for ultra-crisp legibility on phones, wide tracking for pure luxury look
    f_t = _font([str(FONTS / "segoeui.ttf"), str(FONTS / "seguisb.ttf")], max(28, int(48 * sc)))

    pad_x = int(84 * sc)
    top_y = int(205 * sc)
    title_y = top_y + int(34 * sc)

    d_sh = ImageDraw.Draw(sh)
    for dy in (2, 4):
        wb._draw_tracked_text(d_sh, (pad_x, top_y + int(dy * sc)), kicker.upper(), f_k, (0, 0, 0, 175), tracking=4.5 * sc)
        wb._draw_tracked_text(d_sh, (pad_x, title_y + int(dy * sc)), title.upper(), f_t, (0, 0, 0, 200), tracking=3.8 * sc)
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(3.0, 9.0 * sc)))
    ov = Image.alpha_composite(ov, sh)

    d_tx = ImageDraw.Draw(ov)
    wb._draw_tracked_text(d_tx, (pad_x, top_y), kicker.upper(), f_k, (242, 208, 152, 245), tracking=4.5 * sc)
    wb._draw_tracked_text(d_tx, (pad_x, title_y), title.upper(), f_t, (254, 252, 248, 255), tracking=3.8 * sc)
    return ov


def build_clean_zimmer_wav(out_wav: Path, start_s: float, dur_s: float, fade_in_s: float = 0.25, fade_out_s: float = 0.95) -> None:
    with wave.open(str(SCORE), "rb") as wf:
        sr = wf.getframerate(); ch = wf.getnchannels()
        raw_all = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).reshape(-1, ch).astype(np.float64) / 32768.0
    if ch == 1:
        raw_all = np.repeat(raw_all, 2, axis=1)

    n = int(round(dur_s * sr))
    pad = int(0.5 * sr)
    i0 = max(0, int(round(start_s * sr)) - pad)
    seg_pad = raw_all[i0 : i0 + n + 2 * pad].copy()

    n_fft = len(seg_pad)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)
    f_safe = np.maximum(freqs, 1.0)
    logf = np.log2(f_safe)
    eq_db = (
        7.0 * np.exp(-0.5 * ((logf - np.log2(58.0)) / 0.62) ** 2)
        + 3.5 * np.exp(-0.5 * ((logf - np.log2(110.0)) / 0.55) ** 2)
        - 2.2 * np.exp(-0.5 * ((logf - np.log2(360.0)) / 0.55) ** 2)
        - 1.5 * np.exp(-0.5 * ((logf - np.log2(3500.0)) / 0.70) ** 2)
    )
    hp = 1.0 / np.sqrt(1.0 + (26.0 / f_safe) ** 8)
    gain_lin = (10.0 ** (eq_db / 20.0)) * hp

    out = np.zeros((n, 2), dtype=np.float64)
    for c in range(2):
        S = np.fft.rfft(seg_pad[:, c])
        out[:, c] = np.fft.irfft(S * gain_lin, n=n_fft)[pad : pad + n]

    ceil = 10.0 ** (-1.2 / 20.0)
    for target_rms in (-10.2, -10.5):
        rms = float(np.sqrt(np.mean(out ** 2)) + 1e-12)
        out *= (10.0 ** (target_rms / 20.0)) / rms
        inst = np.max(np.abs(out), axis=1)
        env = maximum_filter1d(inst, size=int(0.030 * sr), mode="nearest")
        env = gaussian_filter1d(env, sigma=0.012 * sr, mode="nearest")
        g = np.minimum(1.0, ceil / np.maximum(env, 1e-9))
        out *= g[:, None]
    pk = float(np.max(np.abs(out)) + 1e-12)
    if pk > ceil:
        out *= (ceil / pk)

    n_fi, n_fo = int(round(fade_in_s * sr)), int(round(fade_out_s * sr))
    if n_fi > 0:
        out[:n_fi] *= (np.linspace(0.0, 1.0, n_fi)[:, None] ** 1.5)
    if n_fo > 0:
        out[-n_fo:] *= (np.linspace(1.0, 0.0, n_fo)[:, None] ** 1.6)

    pcm = np.round(np.clip(out, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    mono = out.mean(axis=1)
    dx = np.abs(np.diff(mono)).max()
    rms_db = 20 * np.log10(float(np.sqrt(np.mean(mono**2)) + 1e-12))
    print(f"[audio] Pure theater-clean Zimmer WAV ready: {dur_s:.2f}s | RMS={rms_db:.1f}dB | max_dx={dx:.4f}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview-only", action="store_true")
    args = ap.parse_args()

    # 7 high-impact visual layers (eliminates redundant Layer 7->8 micro-jump so EVERY sweep is a wow reveal!)
    layers_spec = [
        (LAYERS / "01_wireframe.png",      "01 / 07", "WIREFRAME",          1.35),
        (LAYERS / "02_terrace_cliffs.png", "02 / 07", "TERRACE & CLIFFS",   1.35),
        (LAYERS / "03_hero_figure.png",    "03 / 07", "FREMEN HERO",        1.35),
        (LAYERS / "04_city_blocks.png",    "04 / 07", "1,192 CITY BLOCKS",  1.55),
        (LAYERS / "05_citadel_fleet.png",  "05 / 07", "CITADEL & FLEET",    1.55),
        (LAYERS / "06_materials_pbr.png",  "06 / 07", "8K PBR MATERIALS",   1.60),
        (FRAMES / "frame_0120.png",        "07 / 07", "CLOUDS & FILM GRADE", 1.15),
    ]

    hero_img = np.asarray(Image.open(FRAMES / "frame_0120.png").convert("RGB"), dtype=np.uint8)
    h, w, _ = hero_img.shape
    hook_ov = np.asarray(build_minimal_a24_overlay(w, h, "BLENDER 5.2 · NATIVE 4K", "HOW IT WAS BUILT"), dtype=np.uint8)

    if args.preview_only:
        pdir = Path("/tmp/wipe_a24_preview")
        pdir.mkdir(parents=True, exist_ok=True)
        Image.fromarray(wb.composite_rgba_alpha(hero_img, hook_ov, 1.0)).resize((1080, 1920), Image.Resampling.LANCZOS).save(pdir / "hook_clean.jpg", quality=93)
        img5 = np.asarray(Image.open(LAYERS / "05_citadel_fleet.png").convert("RGB"), dtype=np.uint8)
        img6 = np.asarray(Image.open(LAYERS / "06_materials_pbr.png").convert("RGB"), dtype=np.uint8)
        ov6 = np.asarray(build_minimal_a24_overlay(w, h, "06 / 07", "8K PBR MATERIALS"), dtype=np.uint8)
        wipe = wb.directional_wipe_frame(img5, img6, 0.50, direction="rtl", edge_glow=True)
        Image.fromarray(wb.composite_rgba_alpha(wipe, ov6, 1.0)).resize((1080, 1920), Image.Resampling.LANCZOS).save(pdir / "wipe_clean.jpg", quality=93)
        print("Saved previews to", pdir)
        return

    fps = 24
    wipe_frames = 20  # Silky, hypnotic 0.83s cubic-eased alternating scanline sweep!
    hook_frames = [FRAMES / f"frame_{f:04d}.png" for f in range(145, 209)]     # 64f (2.67s)
    unfreeze_frames = [FRAMES / f"frame_{f:04d}.png" for f in range(121, 241)] # 120f (5.00s)

    layer_imgs = [np.asarray(Image.open(p).convert("RGB"), dtype=np.uint8) for p, _, _, _ in layers_spec]
    layer_ovs = [np.asarray(build_minimal_a24_overlay(w, h, k, t), dtype=np.uint8) for _, k, t, _ in layers_spec]
    hold_counts = [int(round(sec * fps)) for _, _, _, sec in layers_spec]

    total_frames = len(hook_frames) + wipe_frames + sum(hold_counts) + (len(layers_spec) - 1) * wipe_frames + len(unfreeze_frames)
    dur_s = total_frames / float(fps)
    # Lock audio end strictly at 201.72s (03:21.72 — right on the giant -9.5 dB peak BEFORE the 03:22 break!)
    score_start = 201.72 - dur_s
    print(f"[clean-breakdown] Assembling {total_frames}f ({dur_s:.2f}s @ 24fps) | Zimmer start={score_start:.2f}s -> 201.72s", flush=True)

    out_local = OUT / "shot_01_arrakeen_v4_4K_HOW_IT_WAS_BUILT_THEATER_CLEAN.mp4"
    tmp_wav = OUT / ".tmp_clean_brk_zimmer.wav"
    build_clean_zimmer_wav(tmp_wav, start_s=score_start, dur_s=dur_s)

    tmp_mp4 = out_local.with_suffix(".recut.mp4")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
        "-i", str(tmp_wav),
        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(tmp_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    def wf(arr: np.ndarray) -> None:
        proc.stdin.write(arr.tobytes())

    # 1. Moving 4K Hook (2.67s)
    last_h = None
    n_h = len(hook_frames)
    for i, hp in enumerate(hook_frames):
        arr = np.asarray(Image.open(hp).convert("RGB"), dtype=np.uint8)
        last_h = arr
        op = min(min(1.0, i / 10.0), min(1.0, (n_h - 1 - i) / 10.0))
        wf(wb.composite_rgba_alpha(arr, hook_ov, op))

    # Wipe Hook -> Layer 1 (LTR, 0.83s)
    for wi in range(wipe_frames):
        prog = (wi + 1) / float(wipe_frames + 1)
        fr = wb.directional_wipe_frame(last_h, layer_imgs[0], prog, direction="ltr", edge_glow=True)
        wf(wb.composite_rgba_alpha(fr, layer_ovs[0], max(0.0, (prog - 0.35) / 0.65)))

    # 2. All 7 Dramatic Layers with Slower Alternating LTR <-> RTL Sweeps!
    dirs = ["rtl", "ltr"]
    for idx in range(len(layers_spec)):
        hf = hold_counts[idx]
        is_last = (idx == len(layers_spec) - 1)
        for hi in range(hf):
            op = min(1.0, (hi + 4) / 8.0)
            if is_last and hi >= hf - 10:
                op = max(0.0, (hf - 1 - hi) / 10.0)
            wf(wb.composite_rgba_alpha(layer_imgs[idx], layer_ovs[idx], op))
        if not is_last:
            d = dirs[idx % 2]
            for wi in range(wipe_frames):
                prog = (wi + 1) / float(wipe_frames + 1)
                fr = wb.directional_wipe_frame(layer_imgs[idx], layer_imgs[idx + 1], prog, direction=d, edge_glow=True)
                if prog < 0.42:
                    fr = wb.composite_rgba_alpha(fr, layer_ovs[idx], 1.0 - prog / 0.42)
                elif prog > 0.52:
                    fr = wb.composite_rgba_alpha(fr, layer_ovs[idx + 1], (prog - 0.52) / 0.48)
                wf(fr)

    # 3. Seamless 5.00s Live 4K Cinema Unfreeze Climax (0% HUD!)
    for up in unfreeze_frames:
        wf(np.asarray(Image.open(up).convert("RGB"), dtype=np.uint8))

    proc.stdin.close()
    rc = proc.wait()
    tmp_wav.unlink(missing_ok=True)
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed rc={rc}")
    tmp_mp4.replace(out_local)
    out_dl = DL / out_local.name
    try:
        shutil.copy2(out_local, out_dl)
        dst = out_dl
    except PermissionError:
        dst = DL / (out_local.stem + "_V2.mp4")
        shutil.copy2(out_local, dst)
    print(f"[DONE] {dst} ({dst.stat().st_size/1e6:.2f} MB, {total_frames}f @ 24fps = {dur_s:.2f}s)", flush=True)


if __name__ == "__main__":
    main()
