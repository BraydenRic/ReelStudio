#!/usr/bin/env python3
"""Zero-waste Colab orchestrator for sculpting Shot 01 V4 studio hero meshes via TRELLIS.2-4B + Colab Blender audit renders."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, "/home/lm1/tools/colab-offload")
from colab_offload_lib.core import ColabSession

SHOT_DIR = Path("/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen")
VAULT = SHOT_DIR / "assets_v4_studio"
OUT_GLB_DIR = VAULT / "trellis2_meshes"
OUT_TT_DIR = VAULT / "turntables"
WORKER_SCRIPT = SHOT_DIR / "remote_trellis2_worker.py"
AUDIT_SCRIPT = SHOT_DIR / "render_v4_asset_audit.py"
THOPTER_RIG_SCRIPT = SHOT_DIR / "ornithopter_rig.py"

BATCH = [
    {
        "name": "citadel_hero",
        "local_image": VAULT / "citadel/citadel_concept_hero.jpg",
        "decimation_target": 450000,
        "texture_size": 4096,
        "pipeline_type": "1024_cascade",
        "seed": 42,
    },
    {
        "name": "dropship_hero",
        "local_image": VAULT / "ships/dropship_concept_hero.jpg",
        "decimation_target": 240000,
        "texture_size": 4096,
        "pipeline_type": "1024_cascade",
        "seed": 42,
    },
    {
        "name": "ornithopter_fuselage",
        "local_image": VAULT / "ships/ornithopter_fuselage_concept.jpg",
        "decimation_target": 220000,
        "texture_size": 4096,
        "pipeline_type": "1024_cascade",
        "seed": 42,
    },
    {
        "name": "city_ziggurat",
        "local_image": VAULT / "city_concepts/city_ziggurat.jpg",
        "decimation_target": 220000,
        "texture_size": 4096,
        "pipeline_type": "1024_cascade",
        "seed": 42,
    },
    {
        "name": "city_residential",
        "local_image": VAULT / "city_concepts/city_residential.jpg",
        "decimation_target": 250000,
        "texture_size": 4096,
        "pipeline_type": "1024_cascade",
        "seed": 42,
    },
    {
        "name": "city_bastion",
        "local_image": VAULT / "city_concepts/city_bastion_v2.jpg",
        "decimation_target": 240000,
        "texture_size": 4096,
        "pipeline_type": "1024_cascade",
        "seed": 42,
    },
    {
        "name": "city_palace",
        "local_image": VAULT / "city_concepts/city_palace.jpg",
        "decimation_target": 260000,
        "texture_size": 4096,
        "pipeline_type": "1024_cascade",
        "seed": 42,
    },
    {
        "name": "city_market",
        "local_image": VAULT / "city_concepts/city_market.jpg",
        "decimation_target": 260000,
        "texture_size": 4096,
        "pipeline_type": "1024_cascade",
        "seed": 42,
    },
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("attach", nargs="?", default=None)
    ap.add_argument("--only", default="", help="Comma-separated mesh names to sculpt (default: all missing)")
    ap.add_argument("--also-audit", default="", help="Comma-separated existing GLB names to upload just for Colab Blender re-audit")
    args = ap.parse_args()

    OUT_GLB_DIR.mkdir(parents=True, exist_ok=True)
    only_set = {x.strip() for x in args.only.split(",") if x.strip()}
    also_audit = [x.strip() for x in args.also_audit.split(",") if x.strip()]

    remote_root = "/content/trellis2_job"
    file_map: dict[Path, str] = {
        WORKER_SCRIPT: "remote_trellis2_worker.py",
        AUDIT_SCRIPT: "render_v4_asset_audit.py",
        THOPTER_RIG_SCRIPT: "ornithopter_rig.py",
    }
    remote_manifest = []
    for item in BATCH:
        if only_set and item["name"] not in only_set:
            continue
        lp = item["local_image"]
        assert lp.is_file(), f"Missing input concept image: {lp}"
        rel = f"inputs/{item['name']}{lp.suffix}"
        file_map[lp] = rel
        remote_manifest.append({
            "name": item["name"],
            "image": f"{remote_root}/{rel}",
            "decimation_target": item["decimation_target"],
            "texture_size": item["texture_size"],
            "pipeline_type": item["pipeline_type"],
            "seed": item["seed"],
        })

    for ex_name in also_audit:
        ex_glb = OUT_GLB_DIR / f"{ex_name}.glb"
        assert ex_glb.is_file(), f"Missing existing GLB for re-audit: {ex_glb}"
        file_map[ex_glb] = f"out/{ex_name}.glb"

    tmp_manifest = OUT_GLB_DIR / "_manifest.json"
    tmp_manifest.write_text(json.dumps(remote_manifest, indent=2))
    file_map[tmp_manifest] = "manifest.json"

    with ColabSession(
        job_name="trellis2-v4-polish",
        gpu="G4",
        fallback_gpus=["A100", "L4"],
        attach_endpoint=args.attach,
        high_mem=True,
        max_minutes=35.0,
        repo="reels",
    ) as sess:
        print(f"[local] Uploading {len(file_map)} files to {remote_root}...", flush=True)
        sess.upload_bundle(file_map, remote_root=remote_root, compress=False)
        print("[local] Running TRELLIS.2-4B + Colab Blender 5.2.6 audit renders on Colab GPU (0% local GPU)...", flush=True)
        sess.ssh(
            f"python3 -u {remote_root}/remote_trellis2_worker.py "
            f"--manifest {remote_root}/manifest.json --out-dir {remote_root}/out "
            f"--audit-script {remote_root}/render_v4_asset_audit.py",
            timeout=int(sess.remaining_sec()),
            stream=True,
        )
        print(f"[local] Streaming finished 4K PBR GLB meshes + Colab audit renders back...", flush=True)
        pulled = sess.download_dir(f"{remote_root}/out", OUT_GLB_DIR, compress=False)
        OUT_TT_DIR.mkdir(parents=True, exist_ok=True)
        tt_src = OUT_GLB_DIR / "turntables"
        if tt_src.is_dir():
            for f in tt_src.iterdir():
                if f.is_file():
                    (OUT_TT_DIR / f.name).write_bytes(f.read_bytes())
        base_j = OUT_TT_DIR / "audit_results.json"
        t2_j = OUT_TT_DIR / "audit_results_trellis2.json"
        if t2_j.is_file():
            merged = {}
            if base_j.is_file():
                for r in json.loads(base_j.read_text()):
                    merged[r["label"]] = r
            for r in json.loads(t2_j.read_text()):
                merged[r["label"]] = r
            base_j.write_text(json.dumps(list(merged.values()), indent=2))
        print(f"[local] Pulled {len(pulled)} files cleanly!", flush=True)
        for p in sorted(OUT_GLB_DIR.glob("*.glb")):
            print(f"  - {p.name}: {p.stat().st_size/1e6:.2f} MB")


if __name__ == "__main__":
    main()
