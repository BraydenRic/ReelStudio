#!/home/lm1/88lab/tools/syncenv/bin/python
"""Local $0 GPU Audio-Visual Sync Detector powered by Oxford Synchformer.

Runs pretrained AudioSet Synchformer (`24-01-04T16-39-21`) in-process on CUDA,
decoding video+audio directly via ffmpeg (no torchvision.io.read_video dependency
and no temp files). Supports batch scoring of multiple clips in one GPU load.

Usage:
    /home/lm1/88lab/tools/syncenv/bin/python scripts/qa_synchformer.py clip1.mp4 [clip2.mp4 ...] [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch
from omegaconf import OmegaConf

SYNCHFORMER_DIR = Path("/home/lm1/88lab/tools/Synchformer")
EXP_NAME = "24-01-04T16-39-21"
VFPS = 25
AFPS = 16000
IN_SIZE = 256


def decode_av_ffmpeg(path: Path, t_start: float = 0.0, t_end: float | None = None):
    """Decode video at 25fps (min_side=256) and mono 16kHz audio via ffmpeg."""
    # Probe original width/height to compute exact scaled even dims
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path),
        ],
        capture_output=True, text=True, check=True,
    ).stdout.strip().split(",")
    ow, oh = int(probe[0]), int(probe[1])
    scale = IN_SIZE / min(ow, oh)
    sw = int(round(ow * scale)) // 2 * 2
    sh = int(round(oh * scale)) // 2 * 2

    common = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(path)]
    if t_start > 0:
        common += ["-ss", f"{t_start:.3f}"]
    if t_end is not None:
        common += ["-t", f"{max(0.1, t_end - t_start):.3f}"]

    v_cmd = common + [
        "-vf", f"fps={VFPS},scale={sw}:{sh}:flags=lanczos",
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ]
    v_raw = subprocess.run(v_cmd, capture_output=True, check=True).stdout
    v_np = np.frombuffer(v_raw, dtype=np.uint8).reshape(-1, sh, sw, 3)
    # TCHW uint8 tensor in [0, 255]
    rgb = torch.from_numpy(v_np.copy()).permute(0, 3, 1, 2)

    a_cmd = common + ["-vn", "-ac", "1", "-ar", str(AFPS), "-f", "f32le", "-"]
    a_raw = subprocess.run(a_cmd, capture_output=True).stdout
    if a_raw:
        a_np = np.frombuffer(a_raw, dtype=np.float32).copy()
    else:
        a_np = np.zeros(int(round(len(rgb) / VFPS * AFPS)), dtype=np.float32)
    audio = torch.from_numpy(a_np)

    meta = {
        "video": {"fps": [float(VFPS)]},
        "audio": {"framerate": [int(AFPS)]},
    }
    return rgb, audio, meta


def load_synchformer(device_str: str = "cuda:0"):
    sys.path.insert(0, str(SYNCHFORMER_DIR))
    os.chdir(SYNCHFORMER_DIR)
    from dataset.transforms import make_class_grid
    from scripts.train_utils import get_model, get_transforms, prepare_inputs

    cfg_path = SYNCHFORMER_DIR / "logs" / "sync_models" / EXP_NAME / f"cfg-{EXP_NAME}.yaml"
    ckpt_path = SYNCHFORMER_DIR / "logs" / "sync_models" / EXP_NAME / f"{EXP_NAME}.pt"
    cfg = OmegaConf.load(cfg_path)
    cfg.model.params.afeat_extractor.params.ckpt_path = None
    cfg.model.params.vfeat_extractor.params.ckpt_path = None
    cfg.model.params.transformer.target = cfg.model.params.transformer.target.replace(
        ".modules.feature_selector.", ".sync_model."
    )

    use_cuda = False
    if device_str.startswith("cuda") and torch.cuda.is_available():
        try:
            free_mb = int(subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, check=True,
            ).stdout.strip().splitlines()[0].strip())
            use_cuda = free_mb >= 2500
            if not use_cuda:
                print(f"[Synchformer] Free VRAM {free_mb} MB < 2500 MB (sibling GPU job active) -> falling back to CPU.", file=sys.stderr)
        except Exception:
            use_cuda = True
    device = torch.device(device_str if use_cuda else "cpu")
    _, model = get_model(cfg, device)
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    model.load_state_dict(ckpt["model"])
    model.eval()

    max_off_sec = cfg.data.max_off_sec
    num_cls = cfg.model.params.transformer.params.off_head_cfg.params.out_features
    grid = make_class_grid(-max_off_sec, max_off_sec, num_cls)
    test_tf = get_transforms(cfg, ["test"])["test"]
    return cfg, model, grid, test_tf, prepare_inputs, device


def score_clip(
    vid_path: Path,
    cfg,
    model,
    grid,
    test_tf,
    prepare_inputs,
    device,
    t_start: float = 0.0,
    t_end: float | None = None,
    v_start_sec: float = 0.0,
) -> dict:
    rgb, audio, meta = decode_av_ffmpeg(vid_path, t_start=t_start, t_end=t_end)
    dur_v = rgb.shape[0] / VFPS
    # Synchformer expects >= 5.0s; pad slightly if shorter
    min_frames = int(5.2 * VFPS)
    if rgb.shape[0] < min_frames:
        pad_n = min_frames - rgb.shape[0]
        rgb = torch.cat([rgb, rgb[-1:].repeat(pad_n, 1, 1, 1)], dim=0)
    min_aud = int(5.2 * AFPS)
    if audio.shape[0] < min_aud:
        audio = torch.cat([audio, torch.zeros(min_aud - audio.shape[0], dtype=torch.float32)], dim=0)

    # Evaluate across up to 2 windows (0.0s and 0.6s if dur >= 5.7s) and average probs for stability
    starts = [v_start_sec]
    if dur_v >= 5.65 and v_start_sec == 0.0:
        starts.append(min(0.6, dur_v - 5.05))

    probs_list = []
    for vs in starts:
        item = dict(
            video=rgb.clone(),
            audio=audio.clone(),
            meta=meta,
            path=str(vid_path),
            split="test",
            targets={"v_start_i_sec": float(vs), "offset_sec": 0.0},
        )
        item = test_tf(item)
        batch = torch.utils.data.default_collate([item])
        aud, vid, _ = prepare_inputs(batch, device)
        with torch.no_grad():
            with torch.autocast(device.type, enabled=(device.type == "cuda" and cfg.training.use_half_precision)):
                _, logits = model(vid, aud)
        probs = torch.softmax(logits[0].float(), dim=-1).cpu().numpy()
        probs_list.append(probs)

    avg_probs = np.mean(probs_list, axis=0)
    grid_np = grid.cpu().numpy() if torch.is_tensor(grid) else np.array(grid, dtype=np.float32)

    top_idxs = np.argsort(avg_probs)[::-1][:5]
    top1_off = float(grid_np[top_idxs[0]])
    top1_p = float(avg_probs[top_idxs[0]])
    exp_off = float(np.sum(avg_probs * grid_np))
    p_within_02 = float(np.sum(avg_probs[np.abs(grid_np) <= 0.21]))
    p_within_04 = float(np.sum(avg_probs[np.abs(grid_np) <= 0.41]))
    entropy = float(-np.sum(avg_probs * np.log(np.clip(avg_probs, 1e-9, 1.0))))
    max_ent = float(np.log(len(grid_np)))
    conf = 1.0 - entropy / max_ent

    # Heuristic sync verdict:
    # - IN_SYNC: top1 within ±0.2s OR p_within_02 >= 0.45
    # - BORDERLINE: top1 within ±0.4s OR p_within_04 >= 0.45
    # - DESYNC: confident prediction >= 0.4s off AND p_within_02 < 0.25
    if abs(top1_off) <= 0.21 or p_within_02 >= 0.45:
        verdict = "IN_SYNC"
    elif abs(top1_off) <= 0.41 or p_within_04 >= 0.45:
        verdict = "SLIGHT_DRIFT"
    else:
        verdict = "DESYNC"

    return {
        "path": str(vid_path),
        "name": vid_path.name,
        "verdict": verdict,
        "top1_offset_sec": round(top1_off, 2),
        "top1_prob": round(top1_p, 3),
        "expected_offset_sec": round(exp_off, 2),
        "p_within_02s": round(p_within_02, 3),
        "p_within_04s": round(p_within_04, 3),
        "confidence": round(conf, 3),
        "top3": [
            {"offset_sec": round(float(grid_np[i]), 2), "prob": round(float(avg_probs[i]), 3)}
            for i in top_idxs[:3]
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+", type=Path)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()

    orig_cwd = Path.cwd()
    vids = [v if v.is_absolute() else (orig_cwd / v) for v in args.videos]
    out_json = (args.json if args.json.is_absolute() else (orig_cwd / args.json)) if args.json else None

    cfg, model, grid, test_tf, prepare_inputs, device = load_synchformer(args.device)
    results = []
    for vp in vids:
        res = score_clip(vp, cfg, model, grid, test_tf, prepare_inputs, device, t_start=args.start, t_end=args.end)
        results.append(res)
        t3 = ", ".join(f"{x['offset_sec']:+.2f}s({x['prob']:.2f})" for x in res["top3"])
        print(
            f"[{res['verdict']:12s}] {vp.name:48s} | top1={res['top1_offset_sec']:+.2f}s (p={res['top1_prob']:.2f}) "
            f"| exp={res['expected_offset_sec']:+.2f}s | p<=0.2s={res['p_within_02s']:.2f} | p<=0.4s={res['p_within_04s']:.2f} | top3=[{t3}]"
        )
    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
