#!/usr/bin/env python3
"""
Museum-Grade Alternating-Directional-Wipe VFX Breakdown Assembler (A24 / ILM / DNEG Style).

Upgrades over V3's choppy hard-pop + boxy dark grey monospace HUD:
  1. Smooth cubic-eased ALTERNATING directional wipe sweeps across layers:
       Layer 1 -> 2: Left-to-Right sweep
       Layer 2 -> 3: Right-to-Left sweep
       Layer 3 -> 4: Left-to-Right sweep
       Layer 4 -> 5: Right-to-Left sweep
       ...with a razor-thin warm luminous scan edge + micro-feathered anti-aliased transition!
  2. Ultra-clean MINIMAL LUXURY EDITORIAL typography (zero dark rounded monospace programmer box!):
       - Clean tracked uppercase sans-serif (`Segoe UI Semibold` / `Bahnschrift` / `Ubuntu Sans`)
       - Subtle soft-shadow readability with zero heavy opaque rectangle
       - Hairline warm gold accent rule & ultra-subtle minimal step indicator (`03 / 08`)
       - Smooth opacity fade-in / fade-out synced to each wipe arrival
  3. Built-in procedural tactile mechanical whoosh + subtle aperture click SFX synced millisecond-
     accurately to EVERY directional wipe sweep (clean SFX-only audio ready for official Dune score
     in Instagram Reels!).

Supports ANY resolution (1440x2560 or native 4K 2160x3840) and writes BT.709 H.264 masters.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS_DIR = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen/assets_v4_studio/fonts")


def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for p in candidates:
        if Path(p).is_file():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _tracked_text_size(draw: ImageDraw.ImageDraw, text: str, font, tracking: float) -> tuple[float, float]:
    if not text:
        return 0.0, 0.0
    w = 0.0
    h = 0.0
    for i, ch in enumerate(text):
        bb = draw.textbbox((0, 0), ch, font=font)
        w += (bb[2] - bb[0]) + (tracking if i < len(text) - 1 else 0.0)
        h = max(h, bb[3] - bb[1])
    return w, h


def _draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font,
    fill: tuple[int, int, int, int],
    tracking: float = 0.0,
) -> None:
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        bb = draw.textbbox((0, 0), ch, font=font)
        x += (bb[2] - bb[0]) + tracking


def build_luxury_label_overlay(
    width: int,
    height: int,
    step_num: int,
    total_steps: int,
    title: str,
    subtitle: str,
    poly_label: str = "",
    is_hook: bool = False,
) -> Image.Image:
    """Render an ultra-clean A24 / ILM minimal editorial typography overlay (RGBA, transparent bg)."""
    scale = width / 1440.0
    ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    # Whisper-soft top atmospheric legibility vignette (zero visible edge/box — ensures crisp phone-screen readability!)
    grad_h = int(480 * scale)
    g_arr = np.zeros((height, width, 4), dtype=np.uint8)
    ys = np.linspace(1.0, 0.0, grad_h, dtype=np.float32) ** 1.75
    g_arr[:grad_h, :, 3] = np.clip(ys[:, None] * 168.0, 0, 255).astype(np.uint8)
    ov = Image.alpha_composite(ov, Image.fromarray(g_arr, "RGBA"))

    semi = [
        str(FONTS_DIR / "seguisb.ttf"),
        str(FONTS_DIR / "bahnschrift.ttf"),
        "/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    reg = [
        str(FONTS_DIR / "segoeui.ttf"),
        str(FONTS_DIR / "segoeuil.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]

    f_kicker = _load_font(semi, max(16, int(25 * scale)))
    f_title = _load_font(semi, max(28, int(52 * scale)))
    f_sub = _load_font(reg, max(18, int(29 * scale)))

    pad_x = int(78 * scale)
    # Instagram Reels mobile safe-zone top offset (clears iOS status bar + Dynamic Island while staying 100% in open sky!)
    top_y = int(192 * scale)

    kicker = "HOW IT WAS BUILT" if is_hook else f"{step_num:02d} / {total_steps:02d}"
    if poly_label and not is_hook:
        kicker = f"{kicker}   ·   {poly_label.upper()}"

    title_up = title.upper()

    d_sh = ImageDraw.Draw(shadow)
    d_tx = ImageDraw.Draw(ov)

    # Soft multi-layered shadow for effortless legibility over bright sunlit desert sky
    title_y = top_y + int(38 * scale)
    sub_y = title_y + int(70 * scale)
    for dy_s in (2, 4):
        _draw_tracked_text(d_sh, (pad_x, top_y + int(dy_s * scale)), kicker, f_kicker, (0, 0, 0, 195), tracking=3.2 * scale)
        _draw_tracked_text(d_sh, (pad_x, title_y + int(dy_s * scale)), title_up, f_title, (0, 0, 0, 225), tracking=2.4 * scale)
        _draw_tracked_text(d_sh, (pad_x, sub_y + int(dy_s * scale)), subtitle, f_sub, (0, 0, 0, 215), tracking=0.7 * scale)

    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=max(3.0, 8.0 * scale)))
    ov = Image.alpha_composite(ov, shadow)
    d_tx = ImageDraw.Draw(ov)

    _draw_tracked_text(d_tx, (pad_x, top_y), kicker, f_kicker, (245, 206, 142, 255), tracking=3.2 * scale)
    _draw_tracked_text(d_tx, (pad_x, title_y), title_up, f_title, (253, 251, 247, 255), tracking=2.4 * scale)
    _draw_tracked_text(d_tx, (pad_x, sub_y), subtitle, f_sub, (242, 238, 230, 248), tracking=0.7 * scale)

    # Hairline minimal progress rule beneath subtitle (no clunky box!)
    if not is_hook and total_steps > 0:
        bar_y = sub_y + int(48 * scale)
        bar_w = int(380 * scale)
        bar_h = max(2, int(3.5 * scale))
        d_tx.rectangle([pad_x, bar_y, pad_x + bar_w, bar_y + bar_h], fill=(255, 255, 255, 68))
        fill_w = int(bar_w * (step_num / float(total_steps)))
        d_tx.rectangle([pad_x, bar_y, pad_x + fill_w, bar_y + bar_h], fill=(245, 206, 142, 245))

    return ov


def composite_rgba_alpha(base_rgb: np.ndarray, overlay_rgba: np.ndarray, opacity: float) -> np.ndarray:
    """Fast numpy alpha blend of an RGBA overlay onto uint8 RGB base."""
    if opacity <= 0.001:
        return base_rgb
    a = (overlay_rgba[:, :, 3:4].astype(np.float32) / 255.0) * float(opacity)
    out = base_rgb.astype(np.float32) * (1.0 - a) + overlay_rgba[:, :, :3].astype(np.float32) * a
    return np.clip(out, 0, 255).astype(np.uint8)


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def directional_wipe_frame(
    img_a: np.ndarray,
    img_b: np.ndarray,
    progress: float,
    direction: str = "ltr",
    edge_glow: bool = True,
) -> np.ndarray:
    """
    Smooth feathered directional wipe from img_a -> img_b with a crisp subtle warm cinema scanline edge.
    direction: 'ltr' (left-to-right), 'rtl' (right-to-left), 'btt' (bottom-to-top), 'ttb' (top-to-bottom).
    """
    h, w, _ = img_a.shape
    p = ease_in_out_cubic(progress)
    feather = max(3.5, w * 0.005)
    glow_w = max(6.0, w * 0.010)

    if direction in ("ltr", "rtl"):
        coords = np.arange(w, dtype=np.float32)
        pos = p * (w + 2 * feather) - feather
        dist = (pos - coords) if direction == "ltr" else (coords - (w - pos))
        mask = np.clip((dist / feather) * 0.5 + 0.5, 0.0, 1.0)[None, :, None]
        if edge_glow:
            # Razor-sharp core line + soft warm glow halo along the moving boundary
            edge_core = np.exp(-((dist / max(1.6, w * 0.0015)) ** 2))[None, :, None]
            edge_halo = np.exp(-((dist / glow_w) ** 2))[None, :, None]
    else:
        coords = np.arange(h, dtype=np.float32)
        pos = p * (h + 2 * feather) - feather
        dist = (coords - (h - pos)) if direction == "btt" else (pos - coords)
        mask = np.clip((dist / feather) * 0.5 + 0.5, 0.0, 1.0)[:, None, None]
        if edge_glow:
            edge_core = np.exp(-((dist / max(1.6, h * 0.0012)) ** 2))[:, None, None]
            edge_halo = np.exp(-((dist / glow_w) ** 2))[:, None, None]

    blended = img_a.astype(np.float32) * (1.0 - mask) + img_b.astype(np.float32) * mask

    if edge_glow:
        # Fade scanline cleanly in/out at very start and end of sweep
        env = math.sin(math.pi * max(0.0, min(1.0, progress))) ** 0.65
        core_col = np.array([255.0, 246.0, 224.0], dtype=np.float32)
        halo_col = np.array([235.0, 182.0, 112.0], dtype=np.float32)
        blended += env * (edge_core * core_col * 0.85 + edge_halo * halo_col * 0.28)

    return np.clip(blended, 0, 255).astype(np.uint8)


def synthesize_wipe_sfx_wav(
    total_sec: float,
    wipe_timestamps_sec: list[float],
    unfreeze_sec: float | None,
    out_wav: Path,
    sr: int = 48000,
) -> None:
    """
    Generate an ultra-clean, subtle SFX-only stereo audio track (ready to layer directly under
    official Hans Zimmer Dune music on Instagram Reels without muddying the score!):
      - Gentle warm high-altitude desert air bed (-28 dBFS)
      - Crisp cinematic swept air-whoosh + subtle tactile mechanical lock click on every wipe
      - Clean sub-bass release pulse on camera unfreeze!
    """
    n = int(round(total_sec * sr))
    rng = np.random.default_rng(42)
    t = np.arange(n, dtype=np.float64) / sr

    # Subtle filtered warm desert wind bed (stereo decorrelated)
    def _smooth_noise(seed_off: int, cutoff_passes: int = 18) -> np.ndarray:
        x = rng.standard_normal(n)
        # Fast box-filter low-pass cascade -> velvety desert air
        k = np.ones(48) / 48.0
        for _ in range(3):
            x = np.convolve(x, k, mode="same")
        x /= (np.max(np.abs(x)) + 1e-9)
        return x

    bed_l = _smooth_noise(1) * 0.045
    bed_r = _smooth_noise(2) * 0.045
    # Slow breathing wind swell
    wind_mod = 0.7 + 0.3 * np.sin(2 * math.pi * 0.17 * t + 0.5)
    out_l = bed_l * wind_mod
    out_r = bed_r * wind_mod

    # Synced alternating stereo wipe whooshes (L->R pans L to R; R->L pans R to L!)
    for i, ts in enumerate(wipe_timestamps_sec):
        dur = 0.52
        i0 = int(round(max(0.0, ts - 0.02) * sr))
        m = int(round(dur * sr))
        if i0 + m > n:
            m = max(0, n - i0)
        if m < 100:
            continue
        lt = np.arange(m, dtype=np.float64) / sr
        u = lt / dur
        env = np.sin(math.pi * u) ** 1.6
        # Band-swept air whoosh + crisp subtle resonant sweep
        noise = rng.standard_normal(m)
        k1 = np.ones(12) / 12.0
        whoosh = np.convolve(noise, k1, mode="same")
        whoosh /= (np.max(np.abs(whoosh)) + 1e-9)
        freq = 160.0 + 520.0 * (u ** 1.4)
        tone = np.sin(2.0 * math.pi * np.cumsum(freq) / sr) * 0.14
        # Tiny mechanical aperture tick at peak (u=0.55)
        tick = np.exp(-((lt - dur * 0.55) / 0.0045) ** 2) * np.sin(2 * math.pi * 1650.0 * lt) * 0.18
        sig = (whoosh * 0.24 + tone) * env + tick

        # Pan across stereo field matching visual wipe direction!
        pan = u if (i % 2 == 0) else (1.0 - u)
        out_l[i0:i0 + m] += sig * np.cos(pan * math.pi * 0.5)
        out_r[i0:i0 + m] += sig * np.sin(pan * math.pi * 0.5)

    # Clean sub-bass cinema release pulse on unfreeze
    if unfreeze_sec is not None:
        dur = 0.85
        i0 = int(round(max(0.0, unfreeze_sec) * sr))
        m = min(int(round(dur * sr)), max(0, n - i0))
        if m > 100:
            lt = np.arange(m, dtype=np.float64) / sr
            env = np.exp(-lt * 4.5) * np.minimum(1.0, lt / 0.02)
            sub = np.sin(2 * math.pi * (58.0 * np.exp(-lt * 0.7)) * lt) * 0.34 * env
            out_l[i0:i0 + m] += sub
            out_r[i0:i0 + m] += sub

    # Clean gentle limiter & 16-bit stereo WAV export
    peak = max(np.max(np.abs(out_l)), np.max(np.abs(out_r)), 1e-6)
    gain = min(1.0, 0.82 / peak)
    stereo = np.stack([out_l * gain, out_r * gain], axis=1)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def assemble_wipe_breakdown(
    hook_frames: list[Path],
    layer_specs: list[dict],
    unfreeze_frames: list[Path],
    out_mp4: Path,
    fps: int = 24,
    wipe_frames: int = 9,
    hook_title: str = "ARRAKEEN · CITY OF 20 MILLION",
    hook_subtitle: str = "100% real 3D Blender Cycles · how it was built",
) -> Path:
    """
    Stream frames directly into FFmpeg (zero slow temp PNG disk bottleneck!) producing a crisp
    BT.709 H.264 4K/1440p alternating-wipe breakdown video with synced SFX-only audio.
    """
    first_img = Image.open(layer_specs[0]["image"]).convert("RGB")
    w, h = first_img.size
    total_layers = len(layer_specs)

    # Preload layer images + pre-render minimal luxury typography overlays
    layer_imgs = [np.asarray(Image.open(s["image"]).convert("RGB"), dtype=np.uint8) for s in layer_specs]
    layer_ovs = [
        np.asarray(
            build_luxury_label_overlay(
                w, h, i + 1, total_layers,
                s["title"], s.get("subtitle", ""), s.get("poly_label", ""), is_hook=False
            ),
            dtype=np.uint8,
        )
        for i, s in enumerate(layer_specs)
    ]
    hook_ov = np.asarray(
        build_luxury_label_overlay(w, h, 0, total_layers, hook_title, hook_subtitle, is_hook=True),
        dtype=np.uint8,
    )

    # Compute exact timeline & wipe timestamps for synced SFX
    frame_idx = 0
    wipe_timestamps_sec: list[float] = []
    # Directions alternate cleanly across layers: ltr, rtl, ltr, rtl...
    dirs = ["ltr", "rtl"]

    # Calculate total frames ahead of time for WAV length
    n_hook = len(hook_frames)
    n_layers_total = 0
    for i, s in enumerate(layer_specs):
        hold_f = max(8, int(round(float(s.get("hold_sec", 0.95)) * fps)))
        n_layers_total += hold_f + (wipe_frames if i < total_layers - 1 else 0)
    # Also wipe smoothly from hook -> Layer 1!
    n_hook_to_l1 = wipe_frames if n_hook > 0 else 0
    n_unfreeze = len(unfreeze_frames)
    total_frames = n_hook + n_hook_to_l1 + n_layers_total + n_unfreeze

    # Track wipe timestamps
    cur = n_hook
    if n_hook > 0:
        wipe_timestamps_sec.append(cur / fps)
        cur += n_hook_to_l1
    for i, s in enumerate(layer_specs):
        hold_f = max(8, int(round(float(s.get("hold_sec", 0.95)) * fps)))
        cur += hold_f
        if i < total_layers - 1:
            wipe_timestamps_sec.append(cur / fps)
            cur += wipe_frames
    unfreeze_sec = (cur / fps) if n_unfreeze > 0 else None

    tmp_wav = out_mp4.with_suffix(".sfx.wav")
    synthesize_wipe_sfx_wav(total_frames / fps, wipe_timestamps_sec, unfreeze_sec, tmp_wav)

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
        "-i", str(tmp_wav),
        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    def write_f(arr: np.ndarray) -> None:
        proc.stdin.write(arr.tobytes())

    # 1. Moving Hook
    last_hook_arr = None
    for fi, hp in enumerate(hook_frames):
        arr = np.asarray(Image.open(hp).convert("RGB"), dtype=np.uint8)
        last_hook_arr = arr
        fade_in = min(1.0, fi / 8.0)
        fade_out = min(1.0, (n_hook - 1 - fi) / 8.0)
        op = min(fade_in, fade_out)
        write_f(composite_rgba_alpha(arr, hook_ov, op))

    # Smooth wipe from Hook -> Layer 1 (top-to-bottom reveal into Wireframe!)
    if last_hook_arr is not None:
        for wi in range(wipe_frames):
            prog = (wi + 1) / float(wipe_frames + 1)
            fr = directional_wipe_frame(last_hook_arr, layer_imgs[0], prog, direction="ltr")
            write_f(composite_rgba_alpha(fr, layer_ovs[0], prog))

    # 2. Alternating Directional Wipes Across All Layers
    for i, s in enumerate(layer_specs):
        hold_f = max(8, int(round(float(s.get("hold_sec", 0.95)) * fps)))
        for hi in range(hold_f):
            # Subtle clean text fade at start/end of hold
            op = min(1.0, (hi + 3) / 6.0)
            if i == total_layers - 1 and n_unfreeze > 0 and hi >= hold_f - 6:
                op = max(0.0, (hold_f - 1 - hi) / 6.0)
            write_f(composite_rgba_alpha(layer_imgs[i], layer_ovs[i], op))

        if i < total_layers - 1:
            direction = dirs[i % 2]  # Alternates LTR -> RTL -> LTR -> RTL!
            for wi in range(wipe_frames):
                prog = (wi + 1) / float(wipe_frames + 1)
                fr = directional_wipe_frame(layer_imgs[i], layer_imgs[i + 1], prog, direction=direction)
                # Crossfade clean label seamlessly mid-wipe
                if prog < 0.45:
                    fr = composite_rgba_alpha(fr, layer_ovs[i], 1.0 - prog / 0.45)
                else:
                    fr = composite_rgba_alpha(fr, layer_ovs[i + 1], (prog - 0.45) / 0.55)
                write_f(fr)

    # 3. Seamless Unfreeze Final Cinema Climax (zero HUD clutter!)
    for up in unfreeze_frames:
        write_f(np.asarray(Image.open(up).convert("RGB"), dtype=np.uint8))

    proc.stdin.close()
    rc = proc.wait()
    tmp_wav.unlink(missing_ok=True)
    if rc != 0:
        raise RuntimeError(f"FFmpeg encode failed with rc={rc}")
    print(f"[wipe-breakdown] Wrote {out_mp4} ({out_mp4.stat().st_size/1e6:.2f} MB, {total_frames}f @ {fps}fps)", flush=True)
    return out_mp4


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cfg = json.loads(Path(args.plan).read_text())
    assemble_wipe_breakdown(
        hook_frames=[Path(p) for p in cfg.get("hook_frames", [])],
        layer_specs=cfg["layers"],
        unfreeze_frames=[Path(p) for p in cfg.get("unfreeze_frames", [])],
        out_mp4=Path(args.out),
        fps=int(cfg.get("fps", 24)),
        wipe_frames=int(cfg.get("wipe_frames", 10)),
        hook_title=cfg.get("hook_title", "ARRAKEEN · CITY OF 20 MILLION"),
        hook_subtitle=cfg.get("hook_subtitle", "100% real 3D Blender Cycles · how it was built"),
    )
