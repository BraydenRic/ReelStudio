#!/usr/bin/env python3
"""
Film-Grade 5-Stem Cinema Sound Designer for Shot 01 (Arrakeen — Dune 3 IMAX).
Synthesizes:
  1) `arrakeen_final_10s.wav` — 5 frequency-carved stems mastered via two-pass EBU R128 loudnorm (-14 LUFS).
  2) `arrakeen_worldbuild.wav` — Progressive layer-unlocking soundscape synchronized to `*.cues.json`
     (opens with 1.5s full hook -> drops to bare desert wind -> layers stems in on every visual lock!).
Uses NumPy + scipy/FFmpeg (pure stereo 48kHz PCM -> two-pass loudnorm).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 48000


def butter_band(x: np.ndarray, lo: float | None, hi: float | None, sr: int = SR) -> np.ndarray:
    """Zero-phase FFT brickwall-tapered filter (clean, zero scipy dependency required)."""
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    spec = np.fft.rfft(x)
    mask = np.ones_like(freqs)
    if lo is not None and lo > 0:
        # Smooth 2nd-order-like high-pass rolloff
        mask *= (freqs ** 2) / (freqs ** 2 + lo ** 2)
    if hi is not None and hi > 0:
        mask *= (hi ** 2) / (freqs ** 2 + hi ** 2)
    return np.fft.irfft(spec * mask, n=n)


def synth_5stems(duration: float, seed: int = 2026) -> dict[str, np.ndarray]:
    """Generate 5 frequency-carved stereo stems shaped for Shot 01 Arrakeen's 10s crane rise."""
    rng = np.random.default_rng(seed)
    n = int(round(duration * SR))
    t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float64)
    prog = np.clip(t / max(duration, 0.1), 0.0, 1.0)

    # Stem 1: Sub-Bass Monumental Hum (32-95 Hz, slow Hans Zimmer 44Hz/66Hz swell)
    f0 = 43.65  # F1 — deep IMAX brass-sub foundation
    sub_env = 0.35 + 0.65 * np.power(prog, 0.85)
    sub_l = (
        0.72 * np.sin(2 * np.pi * f0 * t + 0.18 * np.sin(2 * np.pi * 0.17 * t))
        + 0.28 * np.sin(2 * np.pi * (f0 * 1.5) * t + 0.4)
        + 0.14 * np.sin(2 * np.pi * (f0 * 2.003) * t)
    ) * sub_env
    sub_r = (
        0.72 * np.sin(2 * np.pi * (f0 * 1.0018) * t + 0.25 + 0.18 * np.sin(2 * np.pi * 0.19 * t))
        + 0.28 * np.sin(2 * np.pi * (f0 * 1.498) * t + 1.1)
        + 0.14 * np.sin(2 * np.pi * (f0 * 1.997) * t)
    ) * sub_env
    stem1 = np.stack([butter_band(sub_l, 28, 125), butter_band(sub_r, 28, 125)], axis=1) * 0.34

    # Stem 2: High-Altitude Stereo Desert Wind (180-1,300 Hz, uncorrelated L/R gusts)
    wn_l = rng.standard_normal(n)
    wn_r = rng.standard_normal(n)
    wind_l = butter_band(wn_l, 150, 950) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.14 * t + 0.3))
    wind_r = butter_band(wn_r, 170, 1050) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.19 * t + 1.9))
    # Add airy canyon whistle harmonic band
    air_l = butter_band(rng.standard_normal(n), 420, 720) * (0.3 + 0.7 * np.sin(2 * np.pi * 0.11 * t + 0.8) ** 2)
    air_r = butter_band(rng.standard_normal(n), 440, 760) * (0.3 + 0.7 * np.sin(2 * np.pi * 0.13 * t + 2.4) ** 2)
    stem2 = np.stack([wind_l * 1.8 + air_l * 0.7, wind_r * 1.8 + air_r * 0.7], axis=1) * 0.24

    # Stem 3: Foreground Sand Grit & Draped Cloak Wind Flutter (1.8-6.5 kHz, fades gently as crane rises)
    grit_env = np.clip(1.15 - 0.85 * prog, 0.22, 1.0)
    flutter_l = 0.55 + 0.45 * np.sin(2 * np.pi * 2.8 * t + 0.7 * np.sin(2 * np.pi * 0.45 * t))
    flutter_r = 0.55 + 0.45 * np.sin(2 * np.pi * 3.1 * t + 1.4 + 0.7 * np.sin(2 * np.pi * 0.39 * t))
    g_l = butter_band(rng.standard_normal(n), 1800, 6200) * grit_env * flutter_l
    g_r = butter_band(rng.standard_normal(n), 1900, 6500) * grit_env * flutter_r
    stem3 = np.stack([g_l, g_r], axis=1) * 0.11

    # Stem 4: Heavy Descending Drop-Ship Turbine Swell + Midground Ornithopter Wing-Buzz Doppler (65-520 Hz)
    ship_env = np.sin(np.pi * np.clip((prog - 0.10) / 0.90, 0.0, 1.0)) ** 1.15
    pan = np.clip(0.32 + 0.42 * prog, 0.18, 0.82)
    rumble_raw = butter_band(rng.standard_normal(n), 58, 230) * (0.72 + 0.28 * np.sin(2 * np.pi * 4.8 * t))
    # Pitch gently descends as the 132m Imperial drop-ship flares toward the Citadel hangar
    f_turb = 92.0 - 11.0 * prog
    turb_phase = 2 * np.pi * np.cumsum(f_turb) / SR
    rumble_tone = 0.42 * np.sin(turb_phase + 0.25 * np.sin(2 * np.pi * 0.42 * t))
    # Subtle dragonfly ornithopter wing-shimmer pass (t=28%..62%, panning L->R across the canyon)
    thop_env = np.exp(-0.5 * ((prog - 0.45) / 0.13) ** 2)
    thop_mod = 0.5 + 0.5 * np.sin(2 * np.pi * 24.5 * t)
    thop_sig = butter_band(rng.standard_normal(n), 180, 560) * thop_mod * thop_env * 0.45
    thop_pan = np.clip(0.20 + 0.65 * np.clip((prog - 0.25) / 0.42, 0.0, 1.0), 0.15, 0.85)
    ship_mono = (rumble_raw * 2.4 + rumble_tone) * ship_env
    stem4 = np.stack([
        ship_mono * (1.0 - pan) + thop_sig * (1.0 - thop_pan),
        ship_mono * pan + thop_sig * thop_pan,
    ], axis=1) * 0.25

    # Stem 5: Theatrical Dune Brass-Formant Choir Swell w/ Canyon Reverb Delay Taps (110-540 Hz)
    swell_env = np.exp(-0.5 * ((prog - 0.72) / 0.28) ** 2) * np.clip(prog / 0.22, 0.0, 1.0)
    b1, b2, b3, b4 = 130.81, 174.61, 261.63, 349.23  # C3, F3, C4, F4 (open monumental fifth/octave)
    vib = 1.0 + 0.0022 * np.sin(2 * np.pi * 0.35 * t)
    brass_l = (
        0.54 * np.tanh(1.85 * np.sin(2 * np.pi * b1 * vib * t))
        + 0.36 * np.tanh(1.65 * np.sin(2 * np.pi * b2 * t + 0.2))
        + 0.20 * np.tanh(1.35 * np.sin(2 * np.pi * b3 * t + 0.6))
        + 0.09 * np.sin(2 * np.pi * b4 * t + 1.1)
    )
    brass_r = (
        0.54 * np.tanh(1.85 * np.sin(2 * np.pi * (b1 * 1.0032) * vib * t + 0.5))
        + 0.36 * np.tanh(1.65 * np.sin(2 * np.pi * (b2 * 0.9968) * t + 0.9))
        + 0.20 * np.tanh(1.35 * np.sin(2 * np.pi * (b3 * 1.0024) * t + 1.2))
        + 0.09 * np.sin(2 * np.pi * (b4 * 0.998) * t + 1.7)
    )
    bl = butter_band(brass_l, 105, 520) * swell_env
    br = butter_band(brass_r, 105, 520) * swell_env
    # Wide canyon echo taps (180ms & 340ms cross-feed for epic theatrical space)
    d1, d2 = int(0.18 * SR), int(0.34 * SR)
    if n > d2 + 10:
        bl_wet = bl.copy(); br_wet = br.copy()
        bl_wet[d1:] += 0.24 * br[:-d1]; br_wet[d1:] += 0.24 * bl[:-d1]
        bl_wet[d2:] += 0.14 * bl[:-d2]; br_wet[d2:] += 0.14 * br[:-d2]
        bl, br = bl_wet, br_wet
    stem5 = np.stack([bl, br], axis=1) * 0.17

    return {
        "sub_bass": stem1,
        "desert_wind": stem2,
        "cloth_grit": stem3,
        "ship_rumble": stem4,
        "brass_swell": stem5,
    }


def apply_fade_edges(audio: np.ndarray, fade_in_s: float = 0.25, fade_out_s: float = 0.6) -> np.ndarray:
    out = audio.copy()
    fi = min(int(fade_in_s * SR), len(out) // 4)
    fo = min(int(fade_out_s * SR), len(out) // 3)
    if fi > 0:
        out[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    if fo > 0:
        out[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    return out


def write_wav_f32(path: Path, stereo: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(stereo))) if len(stereo) else 1.0
    if peak > 0.95:
        stereo = stereo * (0.92 / peak)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def master_two_pass_loudnorm(raw_wav: Path, out_wav: Path, target_i: float = -14.0, target_tp: float = -1.5, target_lra: float = 11.0) -> dict:
    """Two-pass EBU R128 loudness normalization via FFmpeg."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    p1 = subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_wav),
        "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
        "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    if not m:
        raise RuntimeError(f"Could not parse loudnorm pass-1 stats:\n{p1.stderr[-800:]}")
    stats = json.loads(m.group(0))
    af = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=json"
    )
    p2 = subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_wav),
        "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
    ], capture_output=True, text=True, check=True)
    m2 = re.search(r"\{[^{}]*\"output_i\"[^{}]*\}", p2.stderr, re.S)
    out_stats = json.loads(m2.group(0)) if m2 else {}
    print(f"[build_cinema_audio] Mastered {out_wav.name}: I={out_stats.get('output_i')} LUFS, TP={out_stats.get('output_tp')} dBTP")
    return out_stats


def build_final_audio(out_wav: Path, duration: float = 10.0) -> dict:
    stems = synth_5stems(duration)
    mix = sum(stems.values())
    mix = apply_fade_edges(mix, fade_in_s=0.18, fade_out_s=0.55)
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw.wav"
        write_wav_f32(raw, mix)
        return master_two_pass_loudnorm(raw, out_wav)


def build_worldbuild_audio(cues_json: Path, out_wav: Path) -> dict:
    """Progressive stem-unlocking soundscape locked to `world_build` cue timestamps."""
    data = json.loads(cues_json.read_text())
    dur = float(data["duration_sec"])
    cues = data.get("cues", [])
    stems = synth_5stems(dur, seed=2027)
    n = len(stems["desert_wind"])

    # Build smooth per-stem gain envelopes unlocked stage by stage
    g_wind = np.full(n, 0.35, dtype=np.float64)
    g_grit = np.full(n, 0.45, dtype=np.float64)
    g_sub = np.zeros(n, dtype=np.float64)
    g_ship = np.zeros(n, dtype=np.float64)
    g_brass = np.zeros(n, dtype=np.float64)

    def set_ramp(arr: np.ndarray, t_s: float, target: float, ramp_s: float = 0.25) -> None:
        i0 = max(0, min(n - 1, int(round(t_s * SR))))
        i1 = max(i0 + 1, min(n, i0 + int(round(ramp_s * SR))))
        start_v = arr[i0]
        arr[i0:i1] = np.linspace(start_v, target, i1 - i0)
        arr[i1:] = target

    # Tactile damped sub-lock thump + kinetic scatter ticks + split-wipe air whoosh
    pulses = np.zeros((n, 2), dtype=np.float64)
    rng_fx = np.random.default_rng(4242)

    def add_lock_pulse(t_s: float, amp: float = 0.24, f_start: float = 105.0, f_end: float = 38.0, dur_s: float = 0.22) -> None:
        i0 = max(0, min(n - 1, int(round(t_s * SR))))
        plen = min(int(round(dur_s * SR)), n - i0)
        if plen <= 10:
            return
        pt = np.linspace(0.0, dur_s, plen, endpoint=False)
        freq = np.linspace(f_start, f_end, plen)
        phase = 2.0 * np.pi * np.cumsum(freq) / SR
        sig = np.sin(phase) * np.exp(-pt * 18.0) * amp
        # Crisp metallic click transient (first 18ms)
        click = butter_band(rng_fx.standard_normal(plen), 1800, 5200) * np.exp(-pt * 140.0) * (amp * 0.45)
        pulses[i0 : i0 + plen, 0] += sig + click
        pulses[i0 : i0 + plen, 1] += sig + click

    def add_whoosh(t_s: float, dur_s: float = 0.42, amp: float = 0.16) -> None:
        i0 = max(0, min(n - 1, int(round((t_s - dur_s * 0.65) * SR))))
        plen = min(int(round(dur_s * SR)), n - i0)
        if plen <= 32:
            return
        env = np.sin(np.pi * np.linspace(0.0, 1.0, plen)) ** 1.6
        wl = butter_band(rng_fx.standard_normal(plen), 220, 2400) * env * amp
        wr = butter_band(rng_fx.standard_normal(plen), 240, 2600) * env * amp
        pulses[i0 : i0 + plen, 0] += wl
        pulses[i0 : i0 + plen, 1] += wr

    def add_city_scatter_ticks(t_s: float, dur_s: float = 1.65, count: int = 18, amp: float = 0.08) -> None:
        for k in range(count):
            tk = t_s + (k / float(max(1, count))) * dur_s
            add_lock_pulse(tk, amp=amp * (0.55 + 0.45 * (k / count)), f_start=180.0 + k * 6.0, f_end=68.0, dur_s=0.055)

    # Hook starts at full cinema intensity, then bass-drops cleanly into Layer 01 Wireframe!
    for cue in cues:
        ev = cue.get("event", "")
        t_s = float(cue.get("ms", 0)) / 1000.0
        si = int(cue.get("stage_index", 0))
        if ev == "hook_start":
            g_wind[:] = 1.0
            g_grit[:] = 0.85
            g_sub[:] = 0.95
            g_ship[:] = 0.85
            g_brass[:] = 0.85
        elif ev == "layer_lock":
            if si == 1:
                # Sharp bass-drop snap freezing the 4s moving hook onto Layer 01!
                add_lock_pulse(t_s, amp=0.40, f_start=135.0, f_end=34.0, dur_s=0.34)
                set_ramp(g_wind, t_s, 0.34, 0.04)
                set_ramp(g_grit, t_s, 0.65, 0.04)
                set_ramp(g_sub, t_s, 0.14, 0.04)
                set_ramp(g_ship, t_s, 0.0, 0.04)
                set_ramp(g_brass, t_s, 0.0, 0.04)
            elif si == 2:
                add_lock_pulse(t_s, amp=0.28, f_start=120.0, f_end=42.0, dur_s=0.20)
                set_ramp(g_wind, t_s, 0.50, 0.10)
                set_ramp(g_sub, t_s, 0.24, 0.10)
            elif si == 3:
                add_lock_pulse(t_s, amp=0.30, f_start=135.0, f_end=44.0, dur_s=0.20)
                set_ramp(g_grit, t_s, 0.80, 0.10)
                set_ramp(g_sub, t_s, 0.34, 0.10)
            elif si == 4:
                # 4,114 city blocks instant pop! Heavy sub-thump + rapid micro-scatter burst
                add_lock_pulse(t_s, amp=0.34, f_start=145.0, f_end=38.0, dur_s=0.26)
                add_city_scatter_ticks(t_s + 0.04, dur_s=0.45, count=10, amp=0.09)
                set_ramp(g_sub, t_s, 0.56, 0.12)
                set_ramp(g_wind, t_s, 0.72, 0.12)
            elif si == 5:
                # 1.36 km Citadel & Fleet monumental bass impact!
                add_lock_pulse(t_s, amp=0.38, f_start=118.0, f_end=32.0, dur_s=0.32)
                set_ramp(g_sub, t_s, 0.78, 0.12)
                set_ramp(g_ship, t_s, 0.75, 0.14)
            elif si == 6:
                # 4K EXR PBR & Micro-Displacement tactile snap
                add_lock_pulse(t_s, amp=0.32, f_start=155.0, f_end=46.0, dur_s=0.22)
                set_ramp(g_grit, t_s, 0.95, 0.10)
                set_ramp(g_sub, t_s, 0.85, 0.12)
            elif si >= 7:
                # Volumetric clouds, smog & blowing sand air-swell pop!
                add_whoosh(t_s, dur_s=0.32, amp=0.20)
                add_lock_pulse(t_s, amp=0.34, f_start=125.0, f_end=36.0, dur_s=0.28)
                set_ramp(g_wind, t_s, 1.0, 0.12)
                set_ramp(g_brass, t_s, 0.58, 0.16)
        elif ev == "final_reveal_drop":
            # Theatrical 130ms silence vacuum immediately before final 65mm film grade locks in!
            vac_i0 = max(0, int(round((t_s - 0.13) * SR)))
            vac_i1 = max(vac_i0 + 1, min(n, int(round(t_s * SR))))
            for arr in (g_wind, g_grit, g_sub, g_ship, g_brass):
                arr[vac_i0:vac_i1] *= np.linspace(0.35, 0.04, vac_i1 - vac_i0)
            add_whoosh(t_s, dur_s=0.35, amp=0.22)
            add_lock_pulse(t_s, amp=0.46, f_start=128.0, f_end=30.0, dur_s=0.45)
            set_ramp(g_wind, t_s, 1.0, 0.12)
            set_ramp(g_grit, t_s, 0.85, 0.12)
            set_ramp(g_sub, t_s, 1.0, 0.12)
            set_ramp(g_ship, t_s, 1.0, 0.14)
            set_ramp(g_brass, t_s, 1.0, 0.18)
        elif ev == "climax_unfreeze":
            # Subtle kinetic air release as the locked frame unfreezes into full cinema motion!
            add_whoosh(t_s + 0.08, dur_s=0.30, amp=0.14)

    mix = (
        stems["desert_wind"] * g_wind[:, None]
        + stems["cloth_grit"] * g_grit[:, None]
        + stems["sub_bass"] * g_sub[:, None]
        + stems["ship_rumble"] * g_ship[:, None]
        + stems["brass_swell"] * g_brass[:, None]
        + pulses
    )
    mix = apply_fade_edges(mix, fade_in_s=0.10, fade_out_s=0.65)
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw_wb.wav"
        write_wav_f32(raw, mix)
        return master_two_pass_loudnorm(raw, out_wav)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["final", "worldbuild"], required=True)
    p.add_argument("--out-wav", required=True)
    p.add_argument("--duration", type=float, default=10.0)
    p.add_argument("--cues-json", default="")
    args = p.parse_args()
    if args.mode == "final":
        build_final_audio(Path(args.out_wav), duration=args.duration)
    else:
        build_worldbuild_audio(Path(args.cues_json), Path(args.out_wav))


if __name__ == "__main__":
    main()
