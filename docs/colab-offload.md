# Shared Zero-Waste Google Colab GPU Offloading (`colab-offload`)

**Added:** `2026-12-21` (shared across `/home/lm1/BibleVerseDaily` and `/home/lm1/roblox-games`)
**CLI Entrypoint:** `/home/lm1/.local/bin/colab-offload` → `/home/lm1/tools/colab-offload/colab_offload.py`
**Global Agent Skill:** `/home/lm1/.agents/skills/colab-offload/SKILL.md`
**Google Account:** `fullstach@gmail.com` (Google AI Ultra, ~2,000 CCUs/mo + 90-day rollover; balance `2,711.22 CCU` after all 2026-12-21 benchmarks)

> **Permanent Local Fallback Rule (owner, 2026-12-21):** ALWAYS keep all local GPU/CPU pipelines (`~/rifeenv`, `bz3d`, Windows Blender 4.5, local scripts) intact as zero-CCU fallbacks whenever Colab is unavailable, out of compute units, or not measurably better.

---

## 1. Live GPU Rate Table & Selection Policy (Verified 2026-12-21)

| GPU | VRAM / Arch | Hourly Rate (CCU/hr) | CLI Allocation | Best Fit |
|---|---|---:|---|---|
| **T4** | 15–16 GB (Turing) | **1.32 CCU/hr** *(measured live)* | Instant (~3.5s) | Ultra-cheap scripts / light `rife-esrgan` |
| **L4** | 22–24 GB (Ada + **OptiX RT cores**) | **2.73 CCU/hr** *(measured live)* | Instant (~3.5s) | **Default daily driver:** Blender 4.5.5 Cycles OptiX, Roblox PBR baking/turntables, `rife-esrgan`, `Z-Image`/`DreamShaper`, `MMAudio`, parallel `--shards 4` `@88chimes` renders |
| **A100** | 40–80 GB (Ampere, no RT cores) | **~5.3–8.9 CCU/hr** *(est. Colab range)* | Web UI + `--attach auto` *(legacy CLI tunnel times out at 30s)* | Full-VRAM `Hunyuan3D-2.1`, `TRELLIS.2-4B`, `Wan 2.2 14B`, `SeedVR2-7B`, custom LoRA training |
| **G4** | **96 GB (RTX PRO 6000 Blackwell + RT cores)** | **12.35 CCU/hr** *(measured live)* | Web UI + `--attach auto` *(confirmed live `gpu-g4-s-euw4a0`)* | 4.5× L4 rate — save for 80–96 GB jobs (`Wan 2.2 14B` + `SeedVR2-7B`, 20-asset full-VRAM Roblox sweeps, heavy 1440p60 Cycles) |
| **H100** | 80 GB (Hopper, no RT cores) | **~18.0–19.0 CCU/hr** *(est. Colab range)* | Web UI + `--attach auto` | Fastest AI diffusion / LoRA training *(never use for Blender Cycles — no RT cores)* |

---

## 2. Measured Live Benchmarks (2026-12-21, Colab `L4` @ `2.73 CCU/hr`)

| Benchmark | Measured Speed | Measured Cost | Visual / Quality Verdict |
|---|---:|---:|---|
| **Blender 4.5.5 LTS Cycles OptiX + OIDN GPU** (`@88chimes` `grow_clean_2d`, `1080×1920 @ 40 spp`, AgX + HDRI) | **1.88 s/frame** steady-state (`359 MB` Blender tarball pulls in `1s` at `336 MB/s`; full install `31.9s`) | `0.06 CCU` (10f); **~2.5 CCU** per full 30s 60fps Reel; **~0.02–0.04 CCU** per Roblox PBR bake/turntable | **100% pixel-identical** to local Windows Blender 4.5.5 (`0%` local GPU load) |
| **`Real-ESRGAN 1440p`** (`realesr-general-x4v3`, `720×1280 → 1440×2560`) | **0.44 s/frame** (`37.4s` for 85 frames) | `0.09 CCU` (85f); **~0.14 CCU** per 15s Reel | **100% bit-identical** to local `sr_upscale.py`; sharp & fast daily driver (slightly waxy on fine wet-sand micro-texture) |
| **`SeedVR2-3B` Diffusion 1440p** (`seedvr2_ema_3b_fp16`, `batch=9`, `tile=768`, LAB color) | **11.5 s/frame** on `L4` (`288s` for 25 frames, zero VRAM thrash) | `0.27 CCU` (25f); ~`3.1 CCU` per 15s Reel on `L4` (much faster on `G4`/`A100`) | **Visibly superior filmic micro-texture** (natural sand grain, palm fronds, zero foam ringing); reserve for flagship hero Reels |
| **Roblox `sm_89` CUDA wheel cache** (`custom_rasterizer` + `mesh_inpaint_processor.so` for `cp313`, CUDA 13.0, PyTorch 2.14.1) | Built once (`193s`, `0.15 CCU`); restored in **<1s** on future runs | `0.00` recompile overhead forever | Cached permanently in `/home/lm1/tools/colab-offload/wheels/sm_89/` |

---

## 3. Zero-Idle-Waste & Security Architecture

1. **Isolated per-job session config** (`~/.local/state/colab-offload/configs/<session>.json`): Reel Studio and Roblox sessions can run concurrently without clobbering `~/.config/colab-cli/sessions.json`.
2. **4-Layer Unconditional Teardown:**
   - Python `try / finally` + `SIGINT` / `SIGTERM` / `atexit` traps (`colab stop -s <name>` retried 3×).
   - Direct Google Colab API fallback (`colab_cli.common.state.client.unassign(endpoint)`) — essential for `--attach` sessions and server-side `[?]` orphans.
   - **Independent detached `setsid` watchdog guardian** (`colab_offload_lib/watchdog.py`): survives even `kill -9` or terminal crashes; if the parent PID dies or `--max-minutes` expires, it waits 4s and unconditionally stops/unassigns the VM.
   - **Emergency global nuke:** `colab-offload sweep` stops local configs AND calls `state.client.unassign()` on every server-side assignment, guaranteeing **`Usage rate: 0.00/hr` (`Active assignments: 0`)**.
3. **CCU Spend Ledger:** Every job logs pre/post `colab usage`, elapsed seconds, burn rate, and CCU delta to `~/.local/state/colab-offload/ledger.jsonl` (`colab-offload status`).
4. **Passwordless Binary SSH Transfers:** Uses dedicated passphrase-less `~/.ssh/colab_offload_ed25519` (never touches personal `~/.ssh/id_ed25519`) to stream tar archives over `colab ssh` (avoiding `colab upload`'s slow base64-over-JSON API).
5. **Strict Secret Isolation:** Hard-blocks uploading `.env`, `roblox_open_cloud`, `HANDOFF.private`, SSH keys, or credentials. Keep Meta/IG/Buffer posting and `upload_vault_to_roblox.py` strictly local.

---

## 4. Repeatable CLI Recipes

```bash
# Inspect live balance, active VMs, and recent spend ledger
colab-offload status

# Immediately stop ALL active/orphaned Colab VMs (guarantees 0.00/hr)
colab-offload sweep

# Quick 20s GPU hardware + burn-rate probe
colab-offload smoke --gpu L4

# @88chimes Blender 4.5.5 Cycles OptiX (single VM or --shards 4 seamless PNG parallel split)
colab-offload blender --mode chimes --gpu L4 --shards 4 \
  --project-dir /home/lm1/88lab/overnight_2026_12_21/grow_clean_2d \
  --render-mode final --frames all --spp 40 --encode-mp4 \
  --mp4-name CHIMES_GROW_CLEAN_2D_60FPS_1080P.mp4 \
  --out /home/lm1/88lab/colab_out/grow_clean_2d

# Reel Studio: fast daily Real-ESRGAN 1440p (L4) or flagship SeedVR2 diffusion 1440p
colab-offload video-upscale clip1.mp4 --engine rife-esrgan --gpu L4 --size 1440x2560 --fps 30 --out ./out
colab-offload video-upscale clip1.mp4 --engine seedvr2 --gpu L4 --resolution 1440 --batch-size 9 --out ./out

# Attach to a Chrome-allocated G4 (96GB) / A100 / H100 runtime with automatic unassign on exit!
colab-offload video-upscale clip1.mp4 --engine seedvr2 --gpu G4 --attach auto --resolution 1440 --out ./out
colab-offload aigen-video --engine wan22-i2v --gpu G4 --attach auto --image still.png --prompt "..." --out ./wan_out

# Roblox: single asset or --batch manifest.json (Concept -> Hunyuan3D full-VRAM -> Blender bake -> Turntable)
colab-offload roblox-asset --gpu L4 --slug my_prop --concept-engine z-image \
  --prompt "Stylized royal crown..." --tier relic --target-height 2.5 --target-tris 2400 --turntable \
  --out /home/lm1/roblox-games/build/assets/factory

# Both repos: video-to-synced-foley (MMAudio large_44k_v2)
colab-offload audio-foley clip.mp4 --prompt "heavy metallic lock click, ambient wind" --out ./foley
```

---

## 5. Faults Hit & Solved (2026-12-21 — Do Not Repeat!)

1. **Personal SSH key passphrase hang:** `colab ssh` defaulted to `~/.ssh/id_ed25519` (passphrase-protected) and hung waiting for TTY input. **Fix:** Dedicated passphrase-less `~/.ssh/colab_offload_ed25519` passed via `-i` on every SSH call.
2. **`colab stop --all` skips `[?]` server orphans:** Browser-allocated runtimes or orphaned configs show as `[?]` in `colab sessions` and are ignored by `colab stop --all`. **Fix:** `colab-offload sweep`, `ColabSession.stop()`, and `watchdog.py` call `colab_cli.common.state.client.unassign(endpoint)` directly.
3. **`G4`/`A100`/`H100` HTTP 503 on legacy `/tun/m/assign`:** Colab's web UI uses `RuntimeService/CreateAssignment` (connected `G4` in ~22s cleanly), while `colab-cli`'s `/tun/m/assign` times out at 30s with HTTP 503 (and passing `--high-mem` for `G4`/`H100` returns HTTP 400 because they only have one shape). **Fix:** Use `--attach auto` to attach CLI onto a Web-UI-allocated `G4`/`A100`/`H100` and auto-unassign it when done.
4. **Colab rapid-churn 503 limit:** Spinning up 9+ short test VMs inside ~45 minutes triggered a 260ms fast-reject 503 on `/tun/m/assign`. **Fix:** Batch multi-item sweeps (`--batch manifest.json`) onto one VM and stagger `--shards` launches by 6s; never spam rapid tiny allocate/destroy loops.
5. **`SeedVR2` `batch_size=17` VRAM thrash on `L4` (22 GB):** Caused repeated `cudaMallocAsync` retries during VAE tiled decode (~68s/batch, hitting the 12-min deadline). **Fix:** Auto-switch to `seedvr2_ema_3b_fp16.safetensors` + `--batch_size 9` + `--vae_encode_tile_size 768 --vae_decode_tile_size 768` whenever VRAM `< 38 GB` (zero retries, 13s DiT batch!).
6. **Missing `python3-config` on Colab Linux:** Failed compiling `mesh_inpaint_processor`. **Fix:** Use stdlib `sysconfig.get_config_var("EXT_SUFFIX")` + `sysconfig.get_path("include")`, and cache the compiled `.so` alongside `custom_rasterizer` `.whl` inside arch-keyed `wheels/sm_89/` (preserving PEP 427 wheel filename!).
7. **`signal.signal()` in worker threads:** Raises `ValueError` during `--shards N` parallel `ThreadPoolExecutor` runs. **Fix:** Guard signal handlers with `threading.current_thread() is threading.main_thread()` and rely on `atexit` + detached `setsid` watchdog per shard.
8. **Deprecated `HF_HUB_ENABLE_HF_TRANSFER`:** Set `HF_XET_HIGH_PERFORMANCE=1` alongside it on all remote runners for full-speed HF downloads.
9. **Colab CLI 1-active-VM concurrency limit (`Allocation refused: precondition failed`) & raw-PNG SSH drops:** Concurrent `--shards > 1` CLI sessions on `fullstach@gmail.com` hit `precondition failed` once 1 CLI VM is active, and streaming 580 MB of raw PNGs over a single SSH pipe is fragile. **Fix:** Run full `@88chimes` Cycles renders on **1 single `L4` VM with `--shards 1 --encode-mp4`** (encodes the `~12 MB` `CRF 14` MP4 right on Colab so download takes `1s`; measured `1.92 s/f` = only **`~1.75 CCU` actual** per 26s Reel!) — or connect a single `G4` (96 GB Blackwell) in Colab Web UI + `--attach auto` for ~3× faster single-VM speed. Also added 3× SSH retry to `download_dir()` in `core.py` and capped any local `ffmpeg` stitch to `nice -n 19 -threads 4`.
