#!/usr/bin/env python3
"""Remote Colab GPU worker for Microsoft TRELLIS.2-4B batch image-to-3D (.glb with 4K PBR)."""
from __future__ import annotations

import argparse
import gc
import json
import os
import subprocess
import sys
import time
from pathlib import Path

VENV_PY = Path("/opt/trellis2_venv/bin/python")
TRELLIS_REPO = Path("/content/TRELLIS.2")
WHL_BASE = "https://raw.githubusercontent.com/visualbruno/ComfyUI-Trellis2/main/wheels/Linux/Torch291"
BLENDER_URLS = [
    "https://mirrors.ocf.berkeley.edu/blender/release/Blender5.2/blender-5.2.6-linux-x64.tar.xz",
    "https://ftp.nluug.nl/pub/graphics/blender/release/Blender5.2/blender-5.2.6-linux-x64.tar.xz",
]
BLENDER_BIN = Path("/opt/blender-5.2/blender")


def sh(cmd: list[str], env: dict[str, str] | None = None) -> None:
    print("[cmd]", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, env=env)


def ensure_env() -> None:
    if not TRELLIS_REPO.exists():
        sh(["git", "clone", "--depth", "1", "--recursive", "https://github.com/microsoft/TRELLIS.2.git", str(TRELLIS_REPO)])
    if not VENV_PY.exists():
        sh([sys.executable, "-m", "pip", "install", "-q", "-U", "uv"])
        sh(["uv", "venv", "--python", "3.12", "/opt/trellis2_venv"])
        sh([
            "uv", "pip", "install", "--python", str(VENV_PY), "-q",
            "torch==2.9.1", "torchvision==0.24.1",
            "--index-url", "https://download.pytorch.org/whl/cu130",
        ])
        sh([
            "uv", "pip", "install", "--python", str(VENV_PY), "-q",
            "setuptools", "wheel", "ninja", "packaging", "pybind11",
            "transformers>=4.56.0,<5.0.0", "accelerate", "safetensors", "huggingface_hub", "hf_transfer",
            "trimesh", "easydict", "opencv-python-headless", "imageio", "imageio-ffmpeg", "pandas", "lpips",
            "kornia", "timm", "zstandard", "tqdm", "scipy", "pillow", "einops", "plyfile",
            "git+https://github.com/EasternJournalist/utils3d.git@9a4eb15e4021b67b12c460c7057d642626897ec8",
        ])
        # Detect ABI + live GPU compute capability dynamically
        probe = subprocess.check_output([
            str(VENV_PY), "-c",
            "import torch; maj,min_=torch.cuda.get_device_capability(0); "
            "abi='TRUE' if torch._C._GLIBCXX_USE_CXX11_ABI else 'FALSE'; "
            "print(f'{abi} {maj}.{min_} {torch.version.cuda}')"
        ]).decode().strip().split()
        abi, gpu_arch, torch_cu = probe[0], probe[1], probe[2]
        print(f"[env] Detected CUDA arch={gpu_arch}, CXX11_ABI={abi}, torch.cuda={torch_cu}", flush=True)

        fa_url = (
            "https://github.com/mjun0812/flash-attention-prebuild-wheels/releases/download/v0.9.0/"
            "flash_attn-2.8.3%2Bcu130torch2.9-cp312-cp312-linux_x86_64.whl"
        )
        sh(["uv", "pip", "install", "--python", str(VENV_PY), "-q", "--no-deps", fa_url])

        # Compile natively for this exact single GPU SM (e.g. 8.9 for L4, 8.0 for A100, 12.0 for G4) using Colab's native nvcc 13.0
        benv = os.environ.copy()
        benv["TORCH_CUDA_ARCH_LIST"] = gpu_arch
        benv["MAX_JOBS"] = str(max(4, os.cpu_count() or 8))
        benv["PATH"] = f"/opt/trellis2_venv/bin:{benv.get('PATH', '')}"
        ext_dir = Path("/tmp/trellis2_ext")
        ext_dir.mkdir(parents=True, exist_ok=True)
        for repo_url, dst_name, extra_args in [
            ("https://github.com/NVlabs/nvdiffrast.git", "nvdiffrast", ["-b", "v0.4.0", "--depth", "1"]),
            ("https://github.com/JeffreyXiang/FlexGEMM.git", "FlexGEMM", ["--depth", "1", "--recursive"]),
            ("https://github.com/JeffreyXiang/CuMesh.git", "CuMesh", ["--depth", "1", "--recursive"]),
        ]:
            dst = ext_dir / dst_name
            if not dst.exists():
                sh(["git", "clone", *extra_args, repo_url, str(dst)])
            sh(["uv", "pip", "install", "--python", str(VENV_PY), "--no-build-isolation", "--no-deps", str(dst)], env=benv)
        sh(["uv", "pip", "install", "--python", str(VENV_PY), "--no-build-isolation", "--no-deps", str(TRELLIS_REPO / "o-voxel")], env=benv)

        # Real GPU CUDA kernel smoke test before loading 4B model weights
        sh([
            str(VENV_PY), "-c",
            "import torch, flash_attn, cumesh, flex_gemm, nvdiffrast, o_voxel; "
            "from flex_gemm.ops.spconv.submanifold_conv3d import SubMConv3dFunction; "
            "c = torch.tensor([[0,1,1,1],[0,1,1,2]], dtype=torch.int32, device='cuda'); "
            "cache = SubMConv3dFunction._compute_neighbor_cache(c, (1, 4, 8, 8, 8), (3, 3, 3), (1, 1, 1), False); "
            "print('[ok] Native CUDA smoke test PASSED on', torch.cuda.get_device_name(0), 'torch', torch.__version__, cache.neighbor_map.shape)",
        ])


def run_batch(manifest_path: Path, out_dir: Path) -> None:
    os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"
    os.environ["HF_XET_HIGH_PERFORMANCE"] = "1"
    os.environ["ATTN_BACKEND"] = "flash_attn"
    os.environ["SPARSE_ATTN_BACKEND"] = "flash_attn"
    os.environ["SPARSE_CONV_BACKEND"] = "flex_gemm"
    sys.path.insert(0, str(TRELLIS_REPO))

    import torch
    from PIL import Image
    import o_voxel
    from trellis2.pipelines import Trellis2ImageTo3DPipeline

    vram_gb = torch.cuda.get_device_properties(0).total_memory / 1e9
    print(
        f"[trellis2] GPU={torch.cuda.get_device_name(0)} "
        f"VRAM={vram_gb:.1f}GB "
        f"torch={torch.__version__}",
        flush=True,
    )
    t0 = time.time()
    pipe = Trellis2ImageTo3DPipeline.from_pretrained("camenduru/TRELLIS.2-4B")
    pipe.low_vram = vram_gb < 48.0
    pipe.cuda()
    use_remesh = False  # remesh=False keeps razor-sharp architectural corners & avoids 40M-face DC rounding/OOM
    print(f"[trellis2] Pipeline loaded in {time.time()-t0:.1f}s (low_vram={pipe.low_vram}, remesh={use_remesh})", flush=True)

    items = json.loads(manifest_path.read_text())
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = []
    for idx, item in enumerate(items, 1):
        name = item["name"]
        img_p = Path(item["image"])
        dec_target = int(item.get("decimation_target", 250000))
        tex_size = int(item.get("texture_size", 4096))
        seed = int(item.get("seed", 42))
        ptype = item.get("pipeline_type", "1024_cascade")
        out_glb = out_dir / f"{name}.glb"
        if out_glb.exists() and out_glb.stat().st_size > 100_000:
            print(f"[trellis2] [{idx}/{len(items)}] Skipping existing {out_glb.name}", flush=True)
            continue

        ti = time.time()
        print(f"\n[trellis2] [{idx}/{len(items)}] Sculpting {name} ({ptype}, dec={dec_target}, tex={tex_size})...", flush=True)
        img = Image.open(img_p).convert("RGB")
        mesh = pipe.run(img, seed=seed, pipeline_type=ptype)[0]
        gc.collect()
        torch.cuda.empty_cache()
        mesh.simplify(4_000_000)
        gc.collect()
        torch.cuda.empty_cache()
        print(f"  -> Extracted raw mesh: {mesh.vertices.shape[0]} verts, {mesh.faces.shape[0]} faces ({time.time()-ti:.1f}s)", flush=True)

        glb = o_voxel.postprocess.to_glb(
            vertices=mesh.vertices,
            faces=mesh.faces,
            attr_volume=mesh.attrs,
            coords=mesh.coords,
            attr_layout=mesh.layout,
            voxel_size=mesh.voxel_size,
            aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
            decimation_target=dec_target,
            texture_size=tex_size,
            remesh=use_remesh,
            remesh_band=1,
            remesh_project=0,
            verbose=True,
        )
        glb.export(str(out_glb))
        mb = out_glb.stat().st_size / 1e6
        dt = time.time() - ti
        print(f"  -> SAVED {out_glb.name} ({mb:.2f} MB) in {dt:.1f}s!", flush=True)
        summary.append({"name": name, "file": out_glb.name, "size_mb": round(mb, 2), "sec": round(dt, 1)})
        del mesh, glb
        gc.collect()
        torch.cuda.empty_cache()

    (out_dir / "trellis2_summary.json").write_text(json.dumps(summary, indent=2))
    print(f"\n[trellis2] ALL {len(summary)} MESHES COMPLETE!", flush=True)


def ensure_blender() -> Path:
    if BLENDER_BIN.is_file():
        return BLENDER_BIN
    BLENDER_BIN.parent.mkdir(parents=True, exist_ok=True)
    tarball = Path("/tmp/blender-5.2.6.tar.xz")
    for url in BLENDER_URLS:
        try:
            sh(["curl", "-fsSL", "-o", str(tarball), url])
            break
        except Exception as exc:
            print(f"[blender] Mirror failed ({url}): {exc}", flush=True)
    else:
        raise RuntimeError("All Blender 5.2.6 mirrors failed")
    sh(["tar", "-xf", str(tarball), "-C", str(BLENDER_BIN.parent), "--strip-components=1"])
    tarball.unlink(missing_ok=True)
    sh(["apt-get", "update", "-qq"])
    sh(["apt-get", "install", "-qq", "-y", "libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libxkbcommon0", "libsm6", "libgl1", "libegl1"])
    return BLENDER_BIN


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--audit-script", default="")
    ap.add_argument("--inside-venv", action="store_true")
    args = ap.parse_args()

    if not args.inside_venv:
        ensure_env()
        sh([str(VENV_PY), __file__, "--manifest", args.manifest, "--out-dir", args.out_dir, "--inside-venv"])
        if args.audit_script and Path(args.audit_script).is_file():
            print("\n[colab-audit] Rendering all 6 sculpted GLB studio close-ups on Colab GPU (0% local PC load)...", flush=True)
            b = ensure_blender()
            tt_dir = Path(args.out_dir) / "turntables"
            tt_dir.mkdir(parents=True, exist_ok=True)
            sh([
                str(b), "-b", "--factory-startup", "--python-exit-code", "1",
                "-P", args.audit_script, "--",
                "--glb-dir", args.out_dir,
                "--out-dir", str(tt_dir),
                "--json-name", "audit_results_trellis2.json",
            ])
    else:
        run_batch(Path(args.manifest), Path(args.out_dir))


if __name__ == "__main__":
    main()
