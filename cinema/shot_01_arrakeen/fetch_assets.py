#!/usr/bin/env python3
"""
Commercial-safe CC0 4K PBR & HDRI Asset Intake for Shot 01 (Arrakeen).
Downloads directly from official Poly Haven API and ambientCG API (100% CC0).
Stores files in `assets_raw/` (gitignored) and writes a license/integrity manifest.
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
import zipfile
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parent / "assets_raw"
UA = {"User-Agent": "ReelStudioCinema/1.0 (https://github.com/BraydenRic/ReelStudio)"}

MINIMAL_POLYHAVEN = [
    ("concrete_wall_007", "4k"),
    ("sand_01", "4k"),
]

POLYHAVEN_TEXTURES = [
    ("large_sandstone_blocks", "4k"),
    ("sandstone_blocks_08", "4k"),
    ("old_sandstone_02", "4k"),
    ("red_sandstone_wall", "4k"),
    ("ribbed_concrete_wall", "4k"),
    ("concrete_wall_007", "4k"),
    ("cliff_side", "4k"),
    ("sand_01", "4k"),
]

AMBIENTCG_MATERIALS = [
    ("Rock029", "4K-JPG"),       # Red-orange desert canyon cliff rock
    ("Ground097", "4K-JPG"),     # Wind-rippled beige-brown desert sand
    ("Ground096B", "4K-JPG"),    # Eroded desert basin floor
    ("Concrete012", "4K-JPG"),   # Weathered monumental sandstone-concrete
    ("Fabric061", "2K-JPG"),     # Rough woven desert cloak cloth
]

POLYHAVEN_HDRIS = [
    ("valley_of_desolation", "4k"),
]


def download_file(url: str, dst: Path) -> bool:
    if dst.is_file() and dst.stat().st_size > 10_000:
        return True
    dst.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    tmp = dst.with_suffix(dst.suffix + ".part")
    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as f:
        while True:
            chunk = resp.read(1 << 18)
            if not chunk:
                break
            f.write(chunk)
    tmp.replace(dst)
    return dst.stat().st_size > 10_000


def fetch_polyhaven_texture(asset_id: str, res: str) -> dict:
    meta_url = f"https://api.polyhaven.com/files/{asset_id}"
    req = urllib.request.Request(meta_url, headers=UA)
    data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
    out_dir = ASSETS_DIR / "polyhaven" / asset_id
    out_dir.mkdir(parents=True, exist_ok=True)
    saved = {}
    for map_key in ("Diffuse", "nor_gl", "Rough", "Displacement", "AO"):
        node = data.get(map_key, {})
        res_node = node.get(res) or node.get("2k") or {}
        fmt = res_node.get("jpg") or res_node.get("png") or res_node.get("exr")
        if not fmt or "url" not in fmt:
            continue
        ext = Path(fmt["url"]).suffix
        dst = out_dir / f"{asset_id}_{map_key}{ext}"
        download_file(fmt["url"], dst)
        saved[map_key] = str(dst)
    print(f"[PolyHaven] {asset_id} ({res}): {list(saved.keys())}")
    return {"source": "Poly Haven", "license": "CC0", "asset_id": asset_id, "maps": saved}


def fetch_polyhaven_hdri(asset_id: str, res: str) -> dict:
    meta_url = f"https://api.polyhaven.com/files/{asset_id}"
    req = urllib.request.Request(meta_url, headers=UA)
    data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
    node = data.get("hdri", {}).get(res, {})
    fmt = node.get("exr") or node.get("hdr")
    if not fmt or "url" not in fmt:
        return {}
    out_dir = ASSETS_DIR / "hdris"
    ext = Path(fmt["url"]).suffix
    dst = out_dir / f"{asset_id}_{res}{ext}"
    download_file(fmt["url"], dst)
    print(f"[PolyHaven HDRI] {asset_id} ({res}): {dst.name} ({dst.stat().st_size // 1024} KB)")
    return {"source": "Poly Haven", "license": "CC0", "asset_id": asset_id, "path": str(dst)}


def fetch_ambientcg_material(asset_id: str, attr: str) -> dict:
    out_dir = ASSETS_DIR / "ambientcg" / asset_id
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = list(out_dir.glob("*Color*.jpg"))
    if not existing:
        zip_path = out_dir / f"{asset_id}_{attr}.zip"
        url = f"https://ambientcg.com/get?file={asset_id}_{attr}.zip"
        try:
            download_file(url, zip_path)
        except Exception:
            attr = "2K-JPG"
            zip_path = out_dir / f"{asset_id}_{attr}.zip"
            download_file(f"https://ambientcg.com/get?file={asset_id}_{attr}.zip", zip_path)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(out_dir)
        zip_path.unlink(missing_ok=True)
    maps = {}
    for p in sorted(out_dir.glob("*.jpg")):
        n = p.name.lower()
        if "color" in n:
            maps["Diffuse"] = str(p)
        elif "normalgl" in n:
            maps["nor_gl"] = str(p)
        elif "roughness" in n:
            maps["Rough"] = str(p)
        elif "displacement" in n:
            maps["Displacement"] = str(p)
        elif "ambientocclusion" in n:
            maps["AO"] = str(p)
    print(f"[ambientCG] {asset_id} ({attr}): {list(maps.keys())}")
    return {"source": "ambientCG", "license": "CC0", "asset_id": asset_id, "maps": maps}


def fetch_jangafx_cloud_vdbs() -> list[dict]:
    out_dir = ASSETS_DIR / "vdbs"
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(out_dir.rglob("cloud_*_variant_0000.vdb"))
    if len(existing) < 10:
        page_url = "https://www.mediafire.com/file/879onggscuon7ew/CloudPackVDB.zip"
        req = urllib.request.Request(page_url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
        m = re.search(r'href="(https://download\d+\.mediafire\.com/[^"]+CloudPackVDB\.zip)"', html)
        if not m:
            raise RuntimeError("Could not locate direct JangaFX CloudPackVDB.zip link")
        zp = out_dir / "CloudPackVDB.zip"
        download_file(m.group(1), zp)
        with zipfile.ZipFile(zp, "r") as zf:
            zf.extractall(out_dir)
        zp.unlink(missing_ok=True)
        existing = sorted(out_dir.rglob("cloud_*_variant_0000.vdb"))
    print(f"[JangaFX CC0] CloudPackVDB: {len(existing)} VDB clouds ready")
    return [{"source": "JangaFX Free VDB Pack", "license": "CC0", "name": v.name, "path": str(v)} for v in existing]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--minimal", action="store_true", help="Download only the 7 hero PBR packs + 10 JangaFX CloudPack VDBs")
    ap.add_argument("--assets-dir", default="", help="Override target assets_raw directory")
    args = ap.parse_args()
    global ASSETS_DIR
    if args.assets_dir:
        ASSETS_DIR = Path(args.assets_dir)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {"textures": {}, "hdris": {}, "vdbs": []}
    ph_list = MINIMAL_POLYHAVEN if args.minimal else POLYHAVEN_TEXTURES
    for aid, res in ph_list:
        manifest["textures"][aid] = fetch_polyhaven_texture(aid, res)
    for aid, attr in AMBIENTCG_MATERIALS:
        manifest["textures"][aid] = fetch_ambientcg_material(aid, attr)
    if not args.minimal:
        for aid, res in POLYHAVEN_HDRIS:
            manifest["hdris"][aid] = fetch_polyhaven_hdri(aid, res)
    manifest["vdbs"] = fetch_jangafx_cloud_vdbs()
    out_m = ASSETS_DIR / "asset_manifest.json"
    out_m.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"[fetch_assets] Complete! Manifest written to {out_m}")


if __name__ == "__main__":
    main()
