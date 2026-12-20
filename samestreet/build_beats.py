"""Build a beat-cut Reel: one still image per musical hit, each with a gentle
push-in, cut exactly where each note starts.

    python samestreet/build_beats.py samestreet/beats/<name>/beats.json

beats.json:
    {"song": "../../../endlessplace/sounds/main.m4a",
     "start": 0.012, "end": 14.5,            # the part of the song used
     "onset_threshold": 0.45,                 # 0-1, lower = more cuts
     "min_gap": 0.18,                         # seconds between cuts, at least
     "images": ["../../reels/01/shot1.jpg", ...],   # one per segment
     "zoom": 0.05, "size": [1440, 2560], "out": "reel.mp4"}

Why onsets and not a fixed BPM grid (user, 2026-12-11: "it's on the wrong
beats … the beats change, bum bum bum bum bum, so it can't be a consistent
cut every certain time, it has to be matched to the actual beat"): "main"
only has bass on its 4 big drops; the rhythm you hear is the melody notes
in between, which are not evenly spaced. So the cuts are the song's note
onsets: spectral flux (30 Hz-3 kHz, where all of this song's energy is),
peaks above `onset_threshold`, at least `min_gap` apart. Each cut is placed
on the frame at or just before the note (a cut a hair early reads as "on
the beat"; late reads as lag). The detected times are written to
`cuts.json` next to beats.json so they can be checked or hand-edited
("cuts": [...] in beats.json overrides detection).
"""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

FPS = 30


def detect_onsets(song: Path, start: float, end: float, threshold: float, min_gap: float) -> list[float]:
    sr, hop, n_fft = 22050, 128, 2048
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(song), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    window = np.hanning(n_fft)
    spec = np.array([np.abs(np.fft.rfft(x[i:i + n_fft] * window)) for i in range(0, len(x) - n_fft, hop)])
    freqs = np.fft.rfftfreq(n_fft, 1 / sr)
    times = np.arange(len(spec)) * hop / sr + n_fft / 2 / sr
    band = np.log1p(10 * spec[:, (freqs > 30) & (freqs < 3000)])
    flux = np.concatenate([[0], np.maximum(0, np.diff(band, axis=0)).sum(1)])
    kernel = np.hanning(5)
    flux = np.convolve(flux, kernel / kernel.sum(), "same")
    flux /= flux.max()
    peaks = []
    for i in range(1, len(flux) - 1):
        if flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1] and flux[i] > threshold:
            if peaks and times[i] - peaks[-1][0] < min_gap:
                if flux[i] > peaks[-1][1]:
                    peaks[-1] = (times[i], flux[i])
            else:
                peaks.append((times[i], flux[i]))
    # keep onsets inside the used part, not too close to its start/end
    return [round(float(t), 3) for t, _ in peaks if start + min_gap <= t <= end - min_gap]


def render_still(image: Path, frames: int, zoom: float, size, out: Path):
    # Push-in = a per-frame scale (eval=frame) then a fixed centre crop:
    # ffmpeg's crop size is set once at init, so shrinking the crop does
    # nothing. Working at 2x keeps the zoom steps small (no visible jitter).
    width, height = size
    big_w, big_h = width * 2, height * 2
    t_end = max(frames - 1, 1)
    grow = f"(1+{zoom}*n/{t_end})"
    vf = (f"scale={big_w}:{big_h}:force_original_aspect_ratio=increase:flags=lanczos,crop={big_w}:{big_h},"
          f"scale=w='trunc({big_w}*{grow}/2)*2':h='trunc({big_h}*{grow}/2)*2':eval=frame:flags=bicubic,"
          f"crop={big_w}:{big_h}:(in_w-{big_w})/2:(in_h-{big_h})/2,"
          f"scale={width}:{height}:flags=lanczos,setsar=1,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(image),
                    "-vf", vf, "-frames:v", str(frames), "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                    "-r", str(FPS), str(out)], check=True)


def build(spec_path: Path) -> Path:
    spec = json.loads(spec_path.read_text())
    base = spec_path.parent
    song = base / spec["song"]
    start, end = spec["start"], spec["end"]
    cuts = spec.get("cuts") or detect_onsets(song, start, end, spec.get("onset_threshold", 0.45),
                                             spec.get("min_gap", 0.18))
    # Hard guard (2026-12-20): permanently block the retired Dec 11 offbeat main.m4a cuts (7.448 / 11.105)
    if song.name == "main.m4a" and any(abs(c - bad) < 0.005 for c in cuts for bad in (7.448, 11.105)):
        raise SystemExit(
            "REFUSING TO BUILD: detected retired Dec 11 offbeat main.m4a cuts (7.448 / 11.105). "
            "Use main_22slot_v2 from docs/dreamcore-beat-templates.json (7.259 / 10.887) instead."
        )
    (base / "cuts.json").write_text(json.dumps({"cuts": cuts}, indent=1))
    # frame of each cut (at or just before the note), from the start
    # "frame_mode": "floor" (default) = the frame at or before each note
    # (up to 33 ms early); "round" = the nearest frame (within ~17 ms).
    snap = round if spec.get("frame_mode") == "round" else math.floor
    cut_frames = [0] + [snap((c - start) * FPS) for c in cuts] + [round((end - start) * FPS)]
    images = [base / p for p in spec["images"]]
    segments = len(cut_frames) - 1
    if len(images) < segments:
        raise SystemExit(f"{len(cuts)} cuts make {segments} segments; got only {len(images)} images")
    images = images[:segments]
    size = spec.get("size", [1440, 2560])
    out = base / spec.get("out", "reel.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts = []
        for i, (img, f0, f1) in enumerate(zip(images, cut_frames, cut_frames[1:])):
            part = tmp / f"{i:03d}.mp4"
            # Constant push-in SPEED (user, 2026-12-11: a fixed 5% per image was
            # "too overpowering": on 0.2 s cuts it zoomed fast). zoom_per_second
            # times the image's duration, capped at zoom_max.
            if "zoom_per_second" in spec:
                zoom = min(spec["zoom_per_second"] * (f1 - f0) / FPS, spec.get("zoom_max", 0.025))
            else:
                zoom = spec.get("zoom", 0.05)
            render_still(img, f1 - f0, zoom, size, part)
            parts.append(part)
        (tmp / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        total = cut_frames[-1] / FPS
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
                        "-ss", str(start), "-t", f"{total:.3f}", "-i", str(song),
                        "-map", "0:v", "-map", "1:a",
                        "-af", f"loudnorm=I=-16.5:TP=-1.5:LRA=11,afade=t=out:st={total - 0.4:.3f}:d=0.4",
                        "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
                        "-maxrate", "18M", "-bufsize", "9M",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(out)], check=True)
    gaps = np.diff([start, *cuts, end])
    print(f"{out} {total:.2f}s, {segments} images, cuts {len(cuts)} "
          f"(gap {gaps.min():.2f}-{gaps.max():.2f}s, mean {gaps.mean():.2f}s)")
    return out


if __name__ == "__main__":
    build(Path(sys.argv[1]))
