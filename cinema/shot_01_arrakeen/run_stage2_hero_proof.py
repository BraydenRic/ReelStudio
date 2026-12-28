#!/usr/bin/env python3
"""
Zero-Waste Colab GPU Stage 2 Hero Frame Proof Orchestrator (0% local PC GPU load!).
1. Connects/attaches to Colab G4 (96 GB Blackwell RT) or L4 (Ada RT).
2. Uploads ONLY our clean Stage 1 real assets (8 TRELLIS.2 GLBs + 5 Quixel Megascans FBXs +
   needed PBR/8K maps, skipping .zip/.bak/unused Gloss/Specular) + hero_v4/ scripts.
3. Fetches free CC0 HDRI + JangaFX OpenVDB clouds + Wadi Rum DEM + 5 figure/pebble Poly Haven packs
   directly on Colab's gigabit pipe (~15 seconds!).
4. Installs Blender 5.2.6 LTS on Colab, bakes Fremen cloth sim once, builds `shot_01_arrakeen_v4.blend`,
   and renders ONE true native 4K (2160x3840) @ 256 spp Hero Frame Proof (`f=120`) on Colab GPU!
5. Streams back `V4_HERO_4K_f120.png`, `fig_cache/`, and `shot_01_arrakeen_v4.blend`, auto-terminates
   Colab back to `0.00 CCU/hr`, and stitches `V4_STAGE2_PROOF_AND_100PCT_CROPS.png` into Downloads!
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "/home/lm1/tools/colab-offload")
from colab_offload_lib.core import ColabSession

SHOT_DIR = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen")
VAULT = SHOT_DIR / "assets_v4_studio"
OUT_LOCAL = SHOT_DIR / "renders/v4_studio"
FIG_LOCAL = SHOT_DIR / "assets_v2/fig_cache"

REMOTE_WORKER = r'''#!/usr/bin/env python3
import os, subprocess, sys
from pathlib import Path

ROOT = Path("/content/shot_01_arrakeen")
BLENDER = Path("/opt/blender-5.2/blender")
BLENDER_URLS = [
    "https://mirrors.ocf.berkeley.edu/blender/release/Blender5.2/blender-5.2.6-linux-x64.tar.xz",
    "https://ftp.nluug.nl/pub/graphics/blender/release/Blender5.2/blender-5.2.6-linux-x64.tar.xz",
]

def sh(cmd, env=None):
    print("[remote]", " ".join(str(x) for x in cmd), flush=True)
    subprocess.run(cmd, check=True, env=env)

# 1. Install Blender 5.2.6 LTS + minimal X11/GL libs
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

# 2. Fast gigabit fetch on Colab of free CC0 HDRI, JangaFX OpenVDB clouds, Wadi Rum DEM & 5 figure/pebble packs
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

# 3. Build complete V4 scene + render true native 4K (2160x3840) Hero Frame Proof!
samples = os.environ.get("V4_SAMPLES", "256")
frame = os.environ.get("V4_FRAME", "120")
res_scale = os.environ.get("V4_RES_SCALE", "100")
out_dir = ROOT / "out_stage2"
out_dir.mkdir(parents=True, exist_ok=True)
work_dir = ROOT / "work"
work_dir.mkdir(parents=True, exist_ok=True)

env = os.environ.copy()
env["ARK_SHOT_DIR"] = str(ROOT)
sh([
    str(BLENDER), "-b", "--factory-startup", "-y", "--python-exit-code", "1",
    "-P", str(ROOT / "hero_v4/build_hero_arrakeen_v4.py"), "--",
    "--quality", "ultra",
    "--out", str(work_dir / "shot_01_arrakeen_v4.blend"),
    "--fig-cache", str(ROOT / "assets_v2/fig_cache"),
    "--render-hero-frame", str(frame),
    "--hero-out", str(out_dir / f"V4_HERO_4K_f{int(frame):03d}.png"),
    "--samples", str(samples),
    "--res-scale", str(res_scale),
], env=env)
print("[remote] STAGE 2 HERO FRAME PROOF COMPLETE!", flush=True)
'''


def collect_upload_map() -> dict[Path, str]:
    fmap: dict[Path, str] = {}
    # Scripts
    for rel in [
        "fetch_assets.py",
        "fetch_v2_hyperreal_assets.py",
        "ornithopter_rig.py",
        "hero_v2/config.py",
        "hero_v2/kernel.py",
        "hero_v2/mats.py",
        "hero_v2/assets.py",
        "hero_v2/figure.py",
        "hero_v2/atmos.py",
    ]:
        p = SHOT_DIR / rel
        assert p.is_file(), f"Missing {p}"
        fmap[p] = rel
    for p in sorted((SHOT_DIR / "hero_v4").glob("*.py")):
        fmap[p] = f"hero_v4/{p.name}"

    # 8 sculpted TRELLIS.2 GLBs (exclude .bak and _manifest)
    for p in sorted((VAULT / "trellis2_meshes").glob("*.glb")):
        if not p.name.startswith("_"):
            fmap[p] = f"assets_v4_studio/trellis2_meshes/{p.name}"

    # 5 Quixel Megascans 4K FBX scans + 2 true 8K surfaces (exclude .zip, Gloss, Specular, & unused world-box Normal on 8K surfaces)
    skip_tokens = ("_Gloss.", "_Specular.")
    for sub in sorted((VAULT / "megascans").iterdir()):
        if not sub.is_dir():
            continue
        is_8k_surface = sub.name in ("sand_8k", "concrete_wall_8k")
        for f in sorted(sub.iterdir()):
            if not f.is_file():
                continue
            if f.suffix.lower() not in (".fbx", ".jpg", ".png", ".exr"):
                continue
            if any(tok in f.name for tok in skip_tokens):
                continue
            if is_8k_surface and any(tok in f.name for tok in ("_Normal.", "_Bump.")):
                continue
            fmap[f] = f"assets_v4_studio/megascans/{sub.name}/{f.name}"

    # Include cached fig_cache if already baked locally
    if FIG_LOCAL.is_dir():
        for f in sorted(FIG_LOCAL.iterdir()):
            if f.is_file() and f.suffix in (".npz", ".pc2"):
                fmap[f] = f"assets_v2/fig_cache/{f.name}"
    return fmap


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("attach", nargs="?", default=None)
    ap.add_argument("--samples", type=int, default=192)
    ap.add_argument("--frame", type=int, default=120)
    ap.add_argument("--res-scale", type=int, default=100)
    ap.add_argument("--gpu", default="L4")
    args = ap.parse_args()

    OUT_LOCAL.mkdir(parents=True, exist_ok=True)
    tmp_worker = OUT_LOCAL / "_remote_stage2_worker.py"
    tmp_worker.write_text(REMOTE_WORKER)

    fmap = collect_upload_map()
    fmap[tmp_worker] = "_remote_stage2_worker.py"
    total_mb = sum(p.stat().st_size for p in fmap) / 1e6
    print(f"[stage2] Prepared clean asset bundle: {len(fmap)} files ({total_mb:.1f} MB)", flush=True)

    remote_root = "/content/shot_01_arrakeen"
    with ColabSession(
        job_name="v4-stage2-hero4k",
        gpu=args.gpu,
        fallback_gpus=["L4", "A100", "H100"],
        attach_endpoint=args.attach,
        high_mem=True,
        max_minutes=30.0,
        repo="reels",
    ) as sess:
        # Warm-up SSH probe with retries (fresh G4 TLS proxy sometimes needs 5-10s to finish cert bootstrap)
        import time as _time
        for attempt in range(1, 6):
            try:
                sess.ssh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", timeout=30, stream=True)
                break
            except Exception as exc:
                print(f"[stage2] Waiting for G4 TLS/SSH proxy ({attempt}/5): {exc}", flush=True)
                _time.sleep(6)
        # Upload in ~250 MB chunks so Colab's WebSocket tunnel never chokes on a single 1 GB stream
        chunks: list[dict[Path, str]] = []
        cur: dict[Path, str] = {}
        cur_bytes = 0
        for lp, rel in fmap.items():
            sz = lp.stat().st_size
            if cur and cur_bytes + sz > 260_000_000:
                chunks.append(cur)
                cur = {}
                cur_bytes = 0
            cur[lp] = rel
            cur_bytes += sz
        if cur:
            chunks.append(cur)
        print(f"[stage2] Uploading {total_mb:.1f} MB in {len(chunks)} clean chunks -> {remote_root}...", flush=True)
        for ci, ch_map in enumerate(chunks, 1):
            cmb = sum(p.stat().st_size for p in ch_map) / 1e6
            print(f"  [chunk {ci}/{len(chunks)}] {len(ch_map)} files ({cmb:.1f} MB)...", flush=True)
            sess.upload_bundle(ch_map, remote_root=remote_root, compress=False)
        print(f"[stage2] Building V4 scene + rendering native 4K @ {args.samples} spp on Colab GPU...", flush=True)
        sess.ssh(
            f"V4_SAMPLES={args.samples} V4_FRAME={args.frame} V4_RES_SCALE={args.res_scale} "
            f"python3 -u {remote_root}/_remote_stage2_worker.py",
            timeout=int(sess.remaining_sec()),
            stream=True,
        )
        print(f"[stage2] Pulling native 4K Hero Frame Proof + baked fig_cache back to {OUT_LOCAL}...", flush=True)
        sess.download_dir(f"{remote_root}/out_stage2", OUT_LOCAL, compress=False)

    # Move returned fig_cache into assets_v2/fig_cache for instant reuse in Stages 3 & 4
    ret_fc = OUT_LOCAL / "fig_cache"
    if ret_fc.is_dir():
        FIG_LOCAL.mkdir(parents=True, exist_ok=True)
        for f in ret_fc.iterdir():
            if f.is_file():
                (FIG_LOCAL / f.name).write_bytes(f.read_bytes())

    hero_png = OUT_LOCAL / f"V4_HERO_4K_f{args.frame:03d}.png"
    if hero_png.is_file():
        subprocess.run([sys.executable, str(SHOT_DIR / "make_stage2_proof_sheet.py"), str(hero_png)], check=True)
    else:
        raise FileNotFoundError(f"Expected 4K hero PNG missing: {hero_png}")


if __name__ == "__main__":
    main()
