#!/usr/bin/env python3
"""
Stitch all Stage 1 V4 Studio Asset Turntables into a high-res museum-grade 5x3 Director Veto #1 sheet:
  -> /mnt/c/Users/brays/Downloads/V4_STAGE1_ASSET_CHECK.png
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SHOT_DIR = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen")
VAULT = SHOT_DIR / "assets_v4_studio"
TT_DIR = VAULT / "turntables"
FONT_DIR = VAULT / "fonts"
OUT_LOCAL = TT_DIR / "V4_STAGE1_ASSET_CHECK.png"
OUT_DL = Path("/mnt/c/Users/brays/Downloads/V4_STAGE1_ASSET_CHECK.png")

CARDS = [
    ("citadel_hero",          "HERO CITADEL",           "TRELLIS.2-4B Sculpted · 4K PBR"),
    ("dropship_hero",         "IMPERIAL DROPSHIP",      "TRELLIS.2-4B Sculpted · 4K PBR"),
    ("ornithopter_fuselage",  "ORNITHOPTER (8-BLADE)",  "Sculpted Fuselage + Hinged Airfoils"),
    ("city_ziggurat",         "CITY 01: ZIGGURAT",      "TRELLIS.2-4B Sculpted · 4K PBR"),
    ("city_residential",      "CITY 02: COURTYARDS",    "TRELLIS.2-4B Sculpted · 4K PBR"),
    ("city_bastion",          "CITY 03: BASTION V2",    "Clean Re-Sculpt · 4K PBR"),
    ("city_palace",           "CITY 04: GRAND PALACE",  "TRELLIS.2-4B Sculpted · 4K PBR"),
    ("city_market",           "CITY 05: MARKET BLOCK",  "TRELLIS.2-4B Sculpted · 4K PBR"),
    ("ms_cliff_01",           "SANDSTONE CLIFF 01",     "Quixel Megascans 4K Scan"),
    ("ms_cliff_02",           "SANDSTONE CLIFF 02",     "Quixel Megascans 4K Scan"),
    ("ms_cliff_03_layered",   "RED LAYERED CANYON XL",  "Quixel Megascans 4K Scan"),
    ("ms_stairs_01",          "FOREGROUND STAIRS",      "Quixel Megascans 4K Scan"),
    ("ms_concrete_barrier",   "BROKEN PARAPET",         "Quixel Megascans 4K Scan"),
    ("__surfaces_8k__",       "8K MEGASCANS SURFACES",  "Rippled Sand + Cracked Wall (8K)"),
    ("__env_kit__",           "WADI RUM DEM & CLOUDS",  "Satellite 21km DEM + JangaFX VDBs"),
]


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    p = FONT_DIR / name
    if p.is_file():
        return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def build_8k_surface_tile(tile_sz: int) -> Image.Image:
    tile = Image.new("RGB", (tile_sz, tile_sz), (26, 24, 22))
    half = tile_sz // 2
    sand_p = VAULT / "megascans/sand_8k/Dry_Rippled_Sand_vl3jdcpg_8K_BaseColor.jpg"
    wall_p = VAULT / "megascans/concrete_wall_8k/Damaged_Concrete_Block_Wall_vmdjaflfw_8K_BaseColor.jpg"
    Image.MAX_IMAGE_PIXELS = None
    for idx, p in enumerate((sand_p, wall_p)):
        if p.is_file():
            im = Image.open(p).convert("RGB")
            w, h = im.size
            cw, ch = min(w, 2400), min(h, 1200)
            crop = im.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2))
            crop = crop.resize((tile_sz, half - 2), Image.Resampling.LANCZOS)
            tile.paste(crop, (0, idx * half + (2 if idx == 1 else 0)))
    return tile


def build_env_kit_tile(tile_sz: int) -> Image.Image:
    """Visual card showing the actual Wadi Rum satellite DEM relief + target POV reference."""
    tile = Image.new("RGB", (tile_sz, tile_sz), (24, 21, 18))
    half = tile_sz // 2
    dem_p = SHOT_DIR / "assets_v2/dem/wadi_rum_z13_norm16.png"
    ref_p = SHOT_DIR / "refs/gate0b_moodboard_d1.jpg"
    if dem_p.is_file():
        import numpy as np
        arr = np.array(Image.open(dem_p), dtype=np.float32)
        arr = (arr - arr.min()) / max(1e-5, arr.max() - arr.min())
        # Warm desert topographic hillshade visualization
        gy, gx = np.gradient(arr)
        shade = np.clip(0.55 + 2.4 * (gx * 0.7 - gy * 0.5), 0.15, 1.0)
        rgb = np.stack([
            np.clip((0.35 + 0.55 * arr) * shade * 255, 0, 255),
            np.clip((0.22 + 0.40 * arr) * shade * 255, 0, 255),
            np.clip((0.14 + 0.24 * arr) * shade * 255, 0, 255),
        ], axis=-1).astype(np.uint8)
        im_dem = Image.fromarray(rgb).resize((tile_sz, half - 2), Image.Resampling.LANCZOS)
        tile.paste(im_dem, (0, 0))
    if ref_p.is_file():
        im_ref = Image.open(ref_p).convert("RGB")
        # Center-crop wide banner strip of moodboard ref for lower half
        w, h = im_ref.size
        target_ar = tile_sz / (half - 2)
        ch = min(h, int(w / target_ar))
        y0 = max(0, int((h - ch) * 0.35))
        crop = im_ref.crop((0, y0, w, y0 + ch)).resize((tile_sz, half - 2), Image.Resampling.LANCZOS)
        tile.paste(crop, (0, half + 2))
    return tile


def main() -> None:
    meta_map = {}
    res_p = TT_DIR / "audit_results.json"
    if res_p.is_file():
        for r in json.loads(res_p.read_text()):
            meta_map[r["label"]] = r

    cols, rows = 5, 3
    tile_sz = 700
    pad = 32
    hdr_h = 165
    cap_h = 80
    cell_h = tile_sz + cap_h
    W = pad + cols * (tile_sz + pad)
    H = hdr_h + pad + rows * (cell_h + pad) + 36

    canvas = Image.new("RGB", (W, H), (14, 13, 12))
    draw = ImageDraw.Draw(canvas)

    f_title = load_font("seguisb.ttf", 48)
    f_sub = load_font("segoeuil.ttf", 26)
    f_card = load_font("seguisb.ttf", 23)
    f_meta = load_font("segoeui.ttf", 18)

    draw.text((pad, 36), "SHOT 01 ARRAKEEN V4  ·  STAGE 1 POLISHED ASSET VAULT (DIRECTOR VETO #1)", fill=(242, 234, 220), font=f_title)
    draw.text((pad, 100), "5 Distinct Sculpted Arrakeen City Archetypes + Hero Citadel + Dropship + Hinged 8-Blade Ornithopter + 4K/8K Quixel Megascans + Wadi Rum DEM", fill=(182, 168, 148), font=f_sub)
    draw.line([(pad, hdr_h - 12), (W - pad, hdr_h - 12)], fill=(70, 62, 52), width=2)

    for i, (key, title, subtitle) in enumerate(CARDS):
        r, c = divmod(i, cols)
        x = pad + c * (tile_sz + pad)
        y = hdr_h + pad + r * (cell_h + pad)

        draw.rectangle([x - 2, y - 2, x + tile_sz + 2, y + cell_h + 2], fill=(24, 22, 20), outline=(62, 55, 47), width=2)

        if key == "__surfaces_8k__":
            tile = build_8k_surface_tile(tile_sz)
        elif key == "__env_kit__":
            tile = build_env_kit_tile(tile_sz)
        else:
            p = TT_DIR / f"audit_{key}.png"
            if p.is_file():
                tile = Image.open(p).convert("RGB").resize((tile_sz, tile_sz), Image.Resampling.LANCZOS)
            else:
                tile = Image.new("RGB", (tile_sz, tile_sz), (38, 22, 22))
                ImageDraw.Draw(tile).text((36, tile_sz // 2), f"MISSING: {p.name}", fill=(255, 110, 110), font=f_card)

        canvas.paste(tile, (x, y))

        poly_str = ""
        if key in meta_map:
            poly_str = f" · {meta_map[key]['polys']:,} tris"
        draw.text((x + 16, y + tile_sz + 13), f"{i + 1:02d}  {title}", fill=(240, 230, 214), font=f_card)
        draw.text((x + 16, y + tile_sz + 45), f"{subtitle}{poly_str}", fill=(166, 152, 134), font=f_meta)

    canvas.save(OUT_LOCAL, optimize=True)
    OUT_DL.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_DL, optimize=True)
    print(f"[contact-sheet] Saved {W}x{H} -> {OUT_LOCAL} & {OUT_DL} ({OUT_DL.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
