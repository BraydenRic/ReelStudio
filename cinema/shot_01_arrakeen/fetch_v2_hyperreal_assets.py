#!/usr/bin/env python3
"""
Fetch Commercial-Safe CC0 V2 Hyperrealism Assets for Shot 01 (Arrakeen V2):
  1. Poly Haven CC0 3D Photogrammetry `.blend` models (with 4K/2K textures in-place)
     - Real desert cliffs, boulders, stones, weathered masonry fort walls, concrete barriers,
       architectural facades, and rooftop/terrace industrial greeble.
  2. Poly Haven CC0 4K/8K PBR texture packs with true EXR/PNG Displacement maps
     - Woven desert burlap/linen/leather for hero figure, cracked masonry, stratified cliffs,
       wind-rippled sand, weathered concrete.
  3. Real Wadi Rum, Jordan 32-bit float satellite DEM heightfield (AWS Open Data Terrarium,
     5x5 zoom-13 stitch = 1280x1280 real desert elevation meters, ~20km x 20km).

Zero login, zero CAPTCHA, 100% reproducible on both local workstation and Colab G4/A100/H100!
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

UA = {"User-Agent": "ReelStudioCinema/2.0 (HyperrealV2)"}

# Real Poly Haven CC0 3D Photogrammetry Models
POLYHAVEN_MODELS = [
    # Real desert cliffs, mountainsides & boulders (replaces procedural cliff blobs!)
    ("namaqualand_cliff_01", "2k"),
    ("namaqualand_cliff_02", "2k"),
    ("mountainside", "2k"),
    ("coastal_cliff_02", "2k"),
    ("namaqualand_boulders_01", "2k"),
    ("namaqualand_boulder_02", "2k"),
    ("namaqualand_boulder_04", "2k"),
    ("namaqualand_rocks_01", "2k"),
    ("namaqualand_stones_01", "2k"),
    # Real weathered masonry, chipped concrete & architectural/industrial greeble
    ("modular_fort_01", "2k"),
    ("concrete_road_barrier", "2k"),
    ("concrete_road_barrier_02", "2k"),
    ("modular_factory_facade", "2k"),
    ("modular_urban_apartments_facade", "2k"),
    ("modular_airduct_circular_01", "2k"),
    ("modular_industrial_pipes_01", "2k"),
    ("modular_electric_cables", "2k"),
    ("exterior_aircon_unit", "2k"),
    ("utility_box_01", "2k"),
    ("utility_box_02", "2k"),
    ("portable_searchlight", "2k"),
    ("Barrel_01", "2k"),
]

# Real Poly Haven CC0 4K PBR Texture Packs (with EXR/PNG Displacement for adaptive micro-disp!)
POLYHAVEN_TEXTURES = [
    ("hessian_380", "4k"),
    ("rough_linen", "4k"),
    ("fabric_leather_01", "4k"),
    ("broken_wall", "4k"),
    ("cliff_side", "4k"),
    ("coast_sand_02", "4k"),
    ("aerial_rocks_02", "4k"),
    ("concrete_wall_008", "4k"),
    ("plastered_wall_02", "4k"),
]


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def download_file(url: str, dst: Path) -> bool:
    if dst.is_file() and dst.stat().st_size > 1024:
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + ".part")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r, open(tmp, "wb") as fh:
        while True:
            chunk = r.read(1 << 18)
            if not chunk:
                break
            fh.write(chunk)
    tmp.replace(dst)
    return True


def fetch_polyhaven_blend_asset(asset_id: str, res: str, out_root: Path) -> tuple[str, str]:
    asset_dir = out_root / asset_id
    marker = asset_dir / ".complete"
    if marker.is_file():
        return asset_id, "cached"
    try:
        meta = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
        blend_meta = meta.get("blend")
        if not blend_meta:
            return asset_id, "ERROR: no blend entry"
        chosen_res = res if res in blend_meta else next((r for r in ("4k", "2k", "1k") if r in blend_meta), None)
        if not chosen_res:
            return asset_id, "ERROR: no valid resolution"
        entry = blend_meta[chosen_res]["blend"]
        main_url = entry["url"]
        main_name = Path(main_url).name
        download_file(main_url, asset_dir / main_name)
        inc = entry.get("include", {}) or {}
        for rel_path, info in inc.items():
            download_file(info["url"], asset_dir / rel_path)
        # Also grab 4K EXR/PNG displacement if texture has a standalone Displacement map
        disp = meta.get("Displacement")
        if isinstance(disp, dict):
            dres = chosen_res if chosen_res in disp else next((r for r in ("4k", "2k") if r in disp), None)
            if dres and isinstance(disp[dres], dict):
                for fmt in ("exr", "png", "jpg"):
                    if fmt in disp[dres]:
                        durl = disp[dres][fmt]["url"]
                        download_file(durl, asset_dir / "textures" / Path(durl).name)
                        break
        marker.write_text(json.dumps({"asset_id": asset_id, "res": chosen_res, "blend": main_name, "includes": len(inc)}))
        return asset_id, f"OK ({chosen_res}, {len(inc)} includes)"
    except Exception as e:
        return asset_id, f"ERROR: {e}"


def fetch_wadi_rum_dem(dem_dir: Path, z: int = 13, grid_radius: int = 2) -> Path:
    """Download & stitch real Wadi Rum, Jordan (29.5765 N, 35.4194 E) 32-bit Terrarium DEM."""
    out_npy = dem_dir / f"wadi_rum_z{z}_elev_m.npy"
    out_png = dem_dir / f"wadi_rum_z{z}_norm16.png"
    out_meta = dem_dir / f"wadi_rum_z{z}_meta.json"
    if out_npy.is_file() and out_png.is_file() and out_meta.is_file():
        print(f"[DEM] Cached Wadi Rum DEM: {out_npy}")
        return out_npy

    dem_dir.mkdir(parents=True, exist_ok=True)
    lat, lon = 29.5765, 35.4194
    n = 2 ** z
    xc = int((lon + 180.0) / 360.0 * n)
    yc = int((1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n)

    side = 2 * grid_radius + 1
    tile_sz = 256
    elev = np.zeros((side * tile_sz, side * tile_sz), dtype=np.float32)

    for dy in range(-grid_radius, grid_radius + 1):
        for dx in range(-grid_radius, grid_radius + 1):
            xt, yt = xc + dx, yc + dy
            url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{xt}/{yt}.png"
            tpath = dem_dir / f"tile_{z}_{xt}_{yt}.png"
            download_file(url, tpath)
            rgb = np.array(Image.open(tpath).convert("RGB"), dtype=np.float32)
            h_m = (rgb[..., 0] * 256.0 + rgb[..., 1] + rgb[..., 2] / 256.0) - 32768.0
            r0 = (dy + grid_radius) * tile_sz
            c0 = (dx + grid_radius) * tile_sz
            elev[r0 : r0 + tile_sz, c0 : c0 + tile_sz] = h_m

    emin, emax = float(elev.min()), float(elev.max())
    np.save(out_npy, elev)
    norm16 = np.clip((elev - emin) / max(1e-3, emax - emin) * 65535.0, 0, 65535).astype(np.uint16)
    Image.fromarray(norm16).save(out_png)
    # Approximate meters per pixel at lat 29.58 deg
    mpp = 156543.03392 * math.cos(math.radians(lat)) / (2 ** z)
    meta = {
        "location": "Wadi Rum, Jordan",
        "lat": lat, "lon": lon, "zoom": z,
        "shape": list(elev.shape),
        "meters_per_pixel": round(mpp, 3),
        "span_km": round(elev.shape[0] * mpp / 1000.0, 2),
        "elev_min_m": round(emin, 2),
        "elev_max_m": round(emax, 2),
        "relief_m": round(emax - emin, 2),
    }
    out_meta.write_text(json.dumps(meta, indent=2))
    print(f"[DEM] Stitched real Wadi Rum DEM: {elev.shape}, span={meta['span_km']}km, relief={meta['relief_m']}m ({emin:.0f}m..{emax:.0f}m)")
    return out_npy


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(Path(__file__).resolve().parent / "assets_v2"))
    ap.add_argument("--model-res", default="2k", choices=("1k", "2k", "4k"), help="Texture resolution inside 3D model blends (2k fast, 4k ultra)")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    out = Path(args.out_dir)
    models_dir = out / "models"
    tex_dir = out / "textures"
    dem_dir = out / "dem"

    # 1. Real Wadi Rum Satellite DEM
    fetch_wadi_rum_dem(dem_dir, z=13, grid_radius=2)

    # 2. Parallel fetch Poly Haven 3D Photogrammetry models & 4K PBR packs
    jobs: list[tuple[str, str, Path]] = []
    for aid, r in POLYHAVEN_MODELS:
        jobs.append((aid, args.model_res if args.model_res else r, models_dir))
    for aid, r in POLYHAVEN_TEXTURES:
        jobs.append((aid, r, tex_dir))

    print(f"[V2 ASSETS] Fetching {len(POLYHAVEN_MODELS)} 3D photogrammetry scans + {len(POLYHAVEN_TEXTURES)} 4K PBR packs...")
    ok, fail = 0, 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(fetch_polyhaven_blend_asset, aid, r, d) for aid, r, d in jobs]
        for fut in concurrent.futures.as_completed(futs):
            aid, status = fut.result()
            print(f"  [{aid:34s}] {status}")
            if status.startswith("ERROR"):
                fail += 1
            else:
                ok += 1
    print(f"[V2 ASSETS] Done! ok={ok}, fail={fail} | dir={out}")


if __name__ == "__main__":
    main()
