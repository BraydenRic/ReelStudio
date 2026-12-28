#!/usr/bin/env python3
"""
Generate Stage 2 Director Veto #2 Proof Sheet:
  - Copies full native 4K (2160x3840) render -> /mnt/c/Users/brays/Downloads/V4_STAGE2_HERO_4K_f120.png
  - Builds side-by-side comparison (Moodboard D1 vs V4 4K Render) + four TRUE 100% native-pixel 4K zoom crops
    -> /mnt/c/Users/brays/Downloads/V4_STAGE2_PROOF_AND_100PCT_CROPS.png
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SHOT_DIR = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen")
FONT_DIR = SHOT_DIR / "assets_v4_studio/fonts"
REF_IMG = SHOT_DIR / "refs/gate0b_moodboard_d1.jpg"
DEFAULT_HERO = SHOT_DIR / "renders/v4_studio/V4_HERO_4K_f120.png"
DL_DIR = Path("/mnt/c/Users/brays/Downloads")


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    p = FONT_DIR / name
    return ImageFont.truetype(str(p), size) if p.is_file() else ImageFont.load_default()


def main() -> None:
    hero_p = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_HERO
    if not hero_p.is_file():
        raise FileNotFoundError(f"Missing 4K hero render: {hero_p}")

    hero = Image.open(hero_p).convert("RGB")
    ref = Image.open(REF_IMG).convert("RGB")
    hw, hh = hero.size

    # Copy raw full native 4K PNG directly to Downloads
    dl_full = DL_DIR / "V4_STAGE2_HERO_4K_f120.png"
    dl_full.write_bytes(hero_p.read_bytes())

    # Build side-by-side + 4x 100% native-pixel zoom crops (ZERO upscaling/downscaling on the 4 crops!)
    panel_w = 1080
    panel_h = 1920
    crop_sz = 460
    pad = 28
    hdr_h = 130
    cap_h = 44

    W = pad + panel_w + pad + panel_w + pad + (crop_sz * 2 + pad) + pad
    H = hdr_h + pad + panel_h + cap_h + pad
    canvas = Image.new("RGB", (W, H), (14, 13, 12))
    draw = ImageDraw.Draw(canvas)

    f_title = load_font("seguisb.ttf", 40)
    f_sub = load_font("segoeuil.ttf", 22)
    f_lbl = load_font("seguisb.ttf", 22)

    draw.text((pad, 26), f"SHOT 01 ARRAKEEN V4  ·  STAGE 2 HERO FRAME PROOF (NATIVE {hw}x{hh} 4K · DIRECTOR VETO #2)", fill=(244, 236, 222), font=f_title)
    draw.text((pad, 80), "Left: Target Reference (gate0b_moodboard_d1)   |   Center: V4 Real Blender 5.2.6 Cycles 4K Render   |   Right: True 100% Native 4K Pixel Zoom Crops", fill=(182, 168, 148), font=f_sub)
    draw.line([(pad, hdr_h - 8), (W - pad, hdr_h - 8)], fill=(68, 60, 50), width=2)

    y0 = hdr_h + pad
    # Panel 1: Target Moodboard Ref
    x_ref = pad
    ref_fit = ref.resize((panel_w, panel_h), Image.Resampling.LANCZOS)
    canvas.paste(ref_fit, (x_ref, y0))
    draw.rectangle([x_ref - 1, y0 - 1, x_ref + panel_w + 1, y0 + panel_h + 1], outline=(72, 64, 54), width=2)
    draw.text((x_ref, y0 + panel_h + 10), "TARGET POV & CLARITY REFERENCE (gate0b_moodboard_d1.jpg)", fill=(210, 198, 180), font=f_lbl)

    # Panel 2: Our V4 Native 4K Render
    x_v4 = x_ref + panel_w + pad
    v4_fit = hero.resize((panel_w, panel_h), Image.Resampling.LANCZOS)
    canvas.paste(v4_fit, (x_v4, y0))
    draw.rectangle([x_v4 - 1, y0 - 1, x_v4 + panel_w + 1, y0 + panel_h + 1], outline=(196, 154, 96), width=2)
    draw.text((x_v4, y0 + panel_h + 10), f"V4 REAL BLENDER CYCLES RENDER ({hw}x{hh} · f/14 · soften=0 · 100% Real Assets)", fill=(244, 212, 158), font=f_lbl)

    # Panel 3: Four TRUE 1:1 (100% native pixel) crops from our 4K render!
    # (cx_frac, cy_frac, label)
    crop_specs = [
        (0.64, 0.24, "100% CROP: CITADEL CROWN & CLOUDS"),
        (0.28, 0.34, "100% CROP: SKY FLEET & CITADEL FLANK"),
        (0.50, 0.56, "100% CROP: SCULPTED MEGACITY & CLIFFS"),
        (0.32, 0.78, "100% CROP: FREMEN FIGURE & 8K STAIRS"),
    ]
    x_cr0 = x_v4 + panel_w + pad
    # Stack 2x2 vertically centered, actually 2 columns x 2 rows = 948 wide x 1012 tall -> scale crop_sz to 620? Wait: 1920 height allows 4 vertical or 2x2 big 100% crops!
    # Let's make a crisp 2x2 grid of 460x460 native 100% crops (or 2x2 of 460x880? No, 1:1 460x460 + 2nd row of 460x880? Let's make 4 tall 460x880 100% native crops = exact 1920 height!).
    crop_w = crop_sz
    crop_h = (panel_h - pad - cap_h * 2) // 2
    for idx, (fx, fy, lbl) in enumerate(crop_specs):
        rr, cc = divmod(idx, 2)
        cx = int(hw * fx)
        cy = int(hh * fy)
        x1 = max(0, min(hw - crop_w, cx - crop_w // 2))
        y1 = max(0, min(hh - crop_h, cy - crop_h // 2))
        sub = hero.crop((x1, y1, x1 + crop_w, y1 + crop_h))
        dx = x_cr0 + cc * (crop_w + pad)
        dy = y0 + rr * (crop_h + cap_h + pad)
        canvas.paste(sub, (dx, dy))
        draw.rectangle([dx - 1, dy - 1, dx + crop_w + 1, dy + crop_h + 1], outline=(88, 78, 66), width=2)
        draw.text((dx, dy + crop_h + 8), lbl, fill=(224, 214, 198), font=load_font("seguisb.ttf", 18))

    out_local = hero_p.with_name("V4_STAGE2_PROOF_AND_100PCT_CROPS.png")
    out_dl = DL_DIR / "V4_STAGE2_PROOF_AND_100PCT_CROPS.png"
    canvas.save(out_local, optimize=True)
    canvas.save(out_dl, optimize=True)
    print(f"[stage2-sheet] Saved {W}x{H} proof sheet -> {out_dl} ({out_dl.stat().st_size/1e6:.2f} MB)")
    print(f"[stage2-sheet] Copied raw 4K PNG -> {dl_full} ({dl_full.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
