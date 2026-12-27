# 03 — Colab G4 (96 GB Blackwell) Multi-Layer Rendering, Automated VFX Breakdowns, Film Compositing & Sound Design

**Last Verified:** 2026-12-25  
**Target Cloud GPUs:** Colab **L4** (24 GB Ada, `2.73 CCU/hr`) for cheap lookdev + Colab **G4** (**NVIDIA RTX PRO 6000 Blackwell 96 GB GDDR7 ECC**, `12.35 CCU/hr`) for overnight 24fps film renders via `colab-offload`.

---

## 1. Colab G4 (96 GB) vs. L4 (24 GB): Benchmarks & Cost Math

### Hardware Comparison
| Metric | Colab L4 (Ada `sm_89`) | Colab G4 (RTX PRO 6000 Blackwell `sm_120`) | Delta |
| :--- | :--- | :--- | :--- |
| **CUDA / RT / Tensor Cores** | 7,424 / 58 (3rd Gen) / 232 | **24,064 / 188 (4th Gen) / 752** | **3.24×** |
| **VRAM & Bandwidth** | 24 GB GDDR6 (`300 GB/s`) | **96 GB GDDR7 ECC (`~1,600 GB/s`)** | **4.0× VRAM / 5.3× BW** |
| **Blender Open Data (OptiX)** | ~4,000–5,000 samples/min | **~16,000–18,500+ samples/min** | **~3.5–4.0× raw OptiX** |
| **Observed Colab Rate** | `2.73 CCU/hr` | `12.35 CCU/hr` | `4.52× CCU/hr` |

### Realistic 240-Frame Render Math (`10.0s @ 24fps`, Heavy Instanced Megacity + VDB Clouds, 256 spp + Multi-Layer EXR)
| Resolution | GPU | Est. Sec/Frame | Wall Time | Est. CCU | Est. Equivalent Cost |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`1080×1920`** (9:16 Vertical) | L4 (24 GB) | ~40–55 s | 2.7–3.7 hrs | **7.3–10.0 CCU** | ~$0.73–$1.00 |
| **`1080×1920`** (9:16 Vertical) | **G4 (96 GB)** | **~11–15 s** | **0.7–1.0 hrs** | **9.1–12.4 CCU** | ~$0.91–$1.24 |
| **`1440×2560`** (9:16 QHD Master) | L4 (24 GB) | ~70–95 s | 4.7–6.3 hrs | **12.7–17.3 CCU** | ~$1.27–$1.73 |
| **`1440×2560`** (9:16 QHD Master) | **G4 (96 GB)** | **~19–26 s** | **1.3–1.7 hrs** | **15.6–21.4 CCU** | ~$1.56–$2.14 |
| **`3840×1600`** (2.39:1 4K Scope) | L4 (24 GB) | ~115–160 s* | 7.7–10.7 hrs* | 20.9–29.1 CCU* | *High OOM / timeout risk!* |
| **`3840×1600`** (2.39:1 4K Scope) | **G4 (96 GB)** | **~31–44 s** | **2.1–2.9 hrs** | **25.5–36.2 CCU** | ~$2.55–$3.62 |

**Strategic Rule:** Use **L4** for all single-frame lookdev, clay blocking, and cheap 1080p playblasts (~0.05–0.50 CCU per session). Switch to **G4 (96 GB)** for every final 1440p/4K Multi-Layer EXR hero render—once 4K framebuffers + 15 EXR passes + 8K trims + VDB clouds cross L4's ~21 GB wall, L4 spills over PCIe into system RAM and slows down **3×–10×**, whereas G4 finishes 240 frames cleanly in **1–3 hours** out of your ~2,700 CCU pool!

---

## 2. Blackwell (`sm_120`) Headless Rules & Anti-Flicker Cycles Settings

### Mandatory Headless Linux Setup
1. **Blender ≥ 4.5 LTS (Recommended: 5.2 LTS)** + NVIDIA driver ≥ 575/580 for native `sm_120` Blackwell OptiX kernels.
2. **Persist Kernel Cache:** Symlink `~/.cache/cycles/kernels` to Google Drive / persistent storage so resumed sessions avoid 30–120s PTX JIT recompilation.
3. **Disable CPU Mixing:** Pass `-- --cycles-device OPTIX` AND disable CPU devices in Python—leaving CPU checked stalls Blackwell on trailing tiles.
4. **NEVER wrap Blender in `xvfb-run`:** It forces Mesa CPU software rendering (`llvmpipe`), making GPU compositing **50×–100× slower**. Run direct headless NVIDIA EGL/Vulkan with `unset DISPLAY WAYLAND_DISPLAY`.

### Eliminating 24fps Temporal Denoiser Boiling (Audited 2026-12-25)
Spatial OIDN evaluates frames independently; low-sample noise changes on tiny city windows cause ugly shimmering/boiling across 240 frames.
- **CRITICAL Cycles Fact (Verified Live):** When in-camera **Motion Blur is ON**, Cycles outputs **all zeros for the `Vector` pass**! Therefore, do **NOT** plan around motion-blur-ON + Vector-pass OptiX temporal denoising (`bpy.ops.cycles.denoise_animation`) in the same render.
- **Proven Cinema Anti-Flicker Stack:**
  1. Keep in-camera **180° Motion Blur (`shutter = 0.5`)** + **`use_animated_seed = True`** + high minimum sample floor (**`adaptive_min_samples = 48–64`**, `samples = 256–512`, `noise_threshold = 0.015–0.02`).
  2. **Indirect-Only Clamping:** `sample_clamp_direct = 0.0` (OFF — keeps true HDR peak energy for halation) + `sample_clamp_indirect = 8.0–10.0`.
  3. **Gate 4 Mandatory 10-Frame 100% Flicker Crop Test:** Before approving Gate 5, render 10 full-resolution (`100%`) frames cropped tightly around the finest distant skyscraper window grid (`--flicker-frames 10`) and visually inspect for boiling/shimmer! Only if real flicker appears do you raise samples or render a separate motion-vector/Resolve temporal NR pass.
  4. **Denoising Per Layer:** Raw lighting AOVs (`Diffuse Direct`, etc.) are **un-denoised** (measured ~3.6× noisier than denoised Beauty!)—always run OIDN per layer (or per **Light Group**) before wiping between layers so transitions never pop!

### Bulletproof Overnight Colab Checkpoint, Disk Math & Atomic Resume (Audited 2026-12-25)
- **Realistic Dual-EXR Disk Budget (Verified Live on Blender 5.2.6):** With all 17+ beauty passes + 10 Cryptomatte/Depth passes properly populated, expect **~29 GB** for 240 frames at `1440×2560` and **~49 GB** at `3840×1600` (4K Scope). Always check Drive & NVMe `df` headroom before launching Gate 5!
- **Atomic Receipt-Only Sync (Never `--ignore-existing`!):**
  - Render frame-by-frame to fast local NVMe (`/content/local_out/`).
  - After EACH frame finishes, validate BOTH EXRs by parsing their **binary OpenEXR `chlist` headers** (confirming all 17+ beauty layers + 10 data layers, non-empty payload, and SHA256!), then atomically write **`done/frame_####.done` LAST**.
  - Background sync copies **ONLY frames with a `.done` receipt** via temp-file + atomic `os.replace`, copying `.done` last.
  - On resume, read **ONLY the tiny `done/*.done` receipts** from Drive (never pull 30–50 GB of EXRs back!) and skip only verified frames.
  - Auto-unassign (`runtime.unassign()`) runs **ONLY AFTER** final sync succeeds, Drive receipt count matches, and **`drive.flush_and_unmount()`** completes (backed by a hard `MAX_RUNTIME_MINUTES` cap).
- **Mandatory BT.709 Video Tagging:** Raw FFmpeg encodes of PNGs default to untagged BT.601 matrix (visibly shifting reds/oranges on HD players!). ALWAYS pass `-vf scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`.

---

## 3. Dual-EXR Architecture, Light Groups & Honest Breakdown Pass Strategy

### The OpenEXR DWAA vs. ZIP Data-Corruption Trap
- **`16-bit Half DWAA`** cuts color EXR file sizes by **60–75%** while remaining visually lossless on linear light passes.
- **CRITICAL TRAP:** Never put `Cryptomatte` or `Depth (Z)` in 16-bit DWAA — it destroys 32-bit MurmurHash3 IDs!

### Dual File-Output Architecture (Blender 5.2.6 LTS Verified Pass Names!)
> **CRITICAL Blender 5.x Fix:** Blender 5.2 names Render Layer outputs **`Diffuse Direct`, `Diffuse Indirect`, `Diffuse Color`, `Glossy Direct`, `Emission`, `Environment`, `Volume Direct`, `Volume Indirect`** — NOT `DiffDir`/`Emit`/`VolumeDir`! Our driver (`colab/cinema_render_driver.py`) asserts every expected pass exists and **fails loudly (`RuntimeError`)** if any socket is missing.

| Stream | Format / Depth / Codec | Passes | Realistic Size / 240 Frames |
| :--- | :--- | :--- | :--- |
| **`beauty_####.exr`** | `OPEN_EXR_MULTILAYER` / **16-bit Half** / **`DWAA`** | `Image`, `Diffuse/Glossy/Transmission (Direct/Indirect/Color)`, `Volume Direct/Indirect`, `Emission`, `Environment`, `Mist`, `Denoising Normal/Albedo` + **Light Groups (`Combined_sun`, `Combined_sky`, `Combined_windows`, `Combined_signs`, `Combined_traffic`)** | ~18–32 GB (`1440p` → `4K`) |
| **`data_####.exr`** | `OPEN_EXR_MULTILAYER` / **32-bit Full** / **`ZIP`** | `Depth`, `CryptoObject00-02`, `CryptoMaterial00-02`, `CryptoAsset00-02` (depth `6`) | ~11–17 GB (`1440p` → `4K`) |

### Honest Breakdown Layer Architecture (Audited 2026-12-25)
**Important Physics Correction:** Subtracting `Volume Direct/Indirect` from a foggy EXR does **NOT** make a clean no-fog image (surfaces remain dimmed by volumetric transmittance!), and subtracting `Emission` does **NOT** turn off light bounced onto nearby walls! To get **clean, museum-grade causal breakdowns** with zero brightness/noise popping:
1. **Pass 01 — True Quad Wireframe (`~2 min` on G4):** Hide all fog boxes, VDB clouds, gobos & cards; attach our Geometry Nodes quad-wireframe (`Mesh to Curve → Curve to Mesh`) ONLY to base prototype meshes before instancing (zero triangulated diagonals!).
2. **Pass 02 — Fog-Free Neutral AO Clay (`~2 min` on G4):** Hide all volumes/fog/clouds/gobos (otherwise global `material_override` turns the fog cube into a solid black box!) and swap in clean neutral studio sun + sky fill.
3. **Pass 03 — True No-Fog Shaded Beauty (`~6–10 min` on G4 at 48–64 spp):** Real render with volumes/clouds hidden so toggling clouds/fog ON shows the authentic scale & transmittance jump!
4. **Light Group Isolations (FREE inside Stream A EXR!):** Configure Cycles **Light Groups** (`sun`, `sky`, `windows`, `signs`, `traffic`) on the View Layer — then you can cleanly toggle city windows, signage, and traffic ON with *accurate bounced illumination on surrounding walls* (denoise each Light Group cleanly before wiping!).
5. **Pass 99 — Final Graded Composite (`0 s` extra / `--mode finish`):** Same restrained film-finishing compositor used in Gates 3, 4, and 5, held for **4–5 full seconds** at the end of every breakdown!

### Blender 5.0+ / 5.2 LTS Verified Python Compositor API Changes (Live-Tested 2026-12-25)
Verified directly on **Blender 5.2.6 LTS** on Colab GPU:
- `scene.use_nodes` and `scene.node_tree` were removed → use `scene.compositing_node_group` (`CompositorNodeTree`) + `NodeGroupOutput` with an explicit `Image` interface socket.
- `CompositorNodeOutputFile` removed `base_path` and `file_slots` → use **`node.directory`**, **`node.file_name`**, and **`node.file_output_items.new(socket_type, name)`** (`'RGBA'`, `'FLOAT'`, `'VECTOR'`). Also set **`node.format.media_type`** (`'MULTI_LAYER_IMAGE'` for `OPEN_EXR_MULTILAYER`, `'IMAGE'` for `PNG`/`OPEN_EXR`) *before* assigning `node.format.file_format`!
- Always pass **`--python-exit-code 1`** to headless `blender -b` invocations (without it, Blender exits `0` even when a Python script raises an uncaught exception!).
- `ShaderNodeTexSky`: `"NISHITA"` was renamed to **`"MULTIPLE_SCATTERING"`** (or `"SINGLE_SCATTERING"`), and `dust_density` was renamed to **`aerosol_density`** (verified live on Blender 5.2.6 LTS).
- `ShaderNodeMix` (`data_type='RGBA'`): select sockets by `(socket.name, socket.type == 'RGBA')` rather than name alone (`.inputs['A']` hits the `VALUE` socket first).
- `CompositorNodeGlare` & `CompositorNodeLensdist`: legacy node properties moved to `.inputs[...]` sockets with Title Case enum strings (e.g. `"Bloom"`, `"Fog Glow"`).
- EEVEE reverted from `'BLENDER_EEVEE_NEXT'` back to `'BLENDER_EEVEE'`.
- `download.blender.org` directory listings return Cloudflare HTTP 403 to headless scrapers → pull official release tarballs from **UC Berkeley (`mirrors.ocf.berkeley.edu`)**, **Clarkson (`mirror.clarkson.edu`)**, or **NLUUG (`ftp.nluug.nl`)**.

---

## 4. Film-Grade Post-Processing Recipes (Scene-Linear Compositor)

Run all optical effects **in linear space BEFORE the AgX / ACES 2.0 view transform** (except display-space grain if compositing in Resolve/FFmpeg):

1. **True 35mm / IMAX Film Halation:**
   - Extract unclamped super-highlights: `RGB to BW → Subtract(1.2–2.0) → Maximum(0.0) × Original Linear RGB`.
   - Dual-radius Fast Gaussian blur: `0.65 × Tight (0.4% relative)` + `0.35 × Wide (2.2% relative)`.
   - Multiply by Kodak Vision3 crimson-orange `(1.00, 0.14, 0.02)` (or `(1.00, 0.22, 0.04)` for warmer IMAX).
   - `ADD` at `Fac = 0.08–0.16` back into linear image **before AgX/ACES** so red halation rolls organically into white highlight cores.
2. **Optical Bloom + Subtle Anamorphic Streaks:**
   - `Glare (BLOOM, Quality=HIGH, Threshold=1.5–2.5, Smoothness=0.3, Size=7)` blended gently (`0.15–0.25`).
   - For `2.39:1` scope shots, optional subtle horizontal `Glare (STREAKS, Streaks=2, Angle=0°, Threshold=4.0–6.0, Fade=0.88)` tinted cool cyan `(0.75, 0.90, 1.0)` at `0.06–0.10`.
3. **Mist-Pass Aerial Perspective Grading:**
   - Remap `Mist` via `Power(1.5)` so foreground stays punchy while horizon ramps exponentially; desaturate distant towers subtly (`HSV Sat = 0.82` masked by `Mist * 0.4`) and `SCREEN/ADD` atmospheric sky/smog color at `Mist * 0.25–0.45`.
4. **Anti-CG Optical Softness & Micro Lens Flaws:**
   - Tiny `0.35–0.50 px` Gaussian blur before grain (kills sterile pixel-sharp CG aliasing).
   - `Lens Distortion`: `Distortion = -0.004` to `-0.008`, `Dispersion = 0.004` to `0.010`, `use_fit = True`. Never exceed `0.012` dispersion!
5. **Real Scanned 35mm Film Grain (Kodak Vision3 500T / 5219):**
   - Real film grain clumps organically and is coarsest in Blue, medium in Green, finest in Red—peaking in midtones and rolling off cleanly in pure shadows/highlights.
   - Use 4K ProRes/PNG real scans (**Grainzilla** free 4K pack, **Color Grading Central** free scan—never compressed H.264!). Apply **post-view-transform** in Rec.709 via `Soft Light @ 15–22%`, OR linear-multiply with a midtone bell mask `4*L*(1-L)` at `strength = 0.04–0.07`.

---

## 5. Film-Grade 5-Stem Sound Design & Two-Pass `-14 LUFS` Mastering

Sound is **50% of whether a 10-second city shot gives chills**. Never drop one muddy AI track over a render; frequency-carve 5 clean stems:

1. **Stem 1 — Sub-Bass Urban Grid Hum (`28–130 Hz`):** Power-grid/turbine foundation (`-16 to -18 dBFS`).
2. **Stem 2 — High-Altitude Canyon Wind (`220 Hz–9 kHz`):** Stereo-wide air shear; high-passed so it never muddies sub-bass.
3. **Stem 3 — Foreground Doppler Vehicle Flybys (`120 Hz–6 kHz`):** Stereo-panned (`L→R`), synced via `adelay` to exact Blender vehicle frame timestamps (`frame / 24.0 * 1000 ms`), triggering a **2–3 dB `sidechaincompress` duck** on Stems 1 & 2.
4. **Stem 4 — Midground Diegetic Sci-Fi Accents (`600 Hz–10 kHz`):** Distant reverberant transit horns, holo-billboard hum, rain patter.
5. **Stem 5 — Tactile Layer-Reveal SFX (For Breakdown Cuts):** Crisp mechanical aperture clicks, muted hydraulic locks, and pneumatic air hisses locked millisecond-accurately to every layer snap/wipe, with a `150 ms` silence vacuum immediately before the final composite score drop!

### Commercial-Safe Audio Sourcing
- **[Freesound API v2](https://freesound.org/docs/api/) (`license:"Creative Commons 0"`):** Free authentic wind, subways, transformer hums, mechanical switches.
- **[ElevenLabs Sound Effects API (`v2`/`v3`)](https://elevenlabs.io/docs/overview/capabilities/sound-effects):** Commercial on paid plans (`eleven_text_to_sound_v3`, `loop: true` for seamless beds, up to 48 kHz) — great for bespoke Doppler flybys and mechanical wipe clicks.
- **[Boom Library](https://www.boomlibrary.com/) (96 kHz / 24-bit WAV):** Survives extreme pitch-down/Doppler stretching with zero aliasing.
- **LICENSE TRAP — `MMAudio` (`large_44k_v2`):** Weights are **`CC BY-NC 4.0` (non-commercial only)**. Great for personal R&D timing scratch tracks (6–8 GB VRAM), but replace with CC0/commercial stems before monetized release.
- **Mastering Rule:** Always run **two-pass linear EBU R128 FFmpeg `loudnorm`** (`I=-14:TP=-1.5:LRA=11:linear=true`) at `48 kHz` — never single-pass `loudnorm`, which pumps dynamic range between quiet wind and loud flybys!

---

## Verified Shot 01 Production Benchmarks (Colab L4 OptiX, Blender 5.2.6 LTS)
- **GPU Capacity Fallback:** When G4/A100/H100 return transient HTTP 400 capacity errors, **NVIDIA L4 (22.5 GB Ada OptiX, `2.73 CCU/hr`)** renders the full `1440×2560` scene cleanly with only `~3.5 GB` peak VRAM (zero PCIe spill).
- **Verified Volumetric Tuning (A/B tested):** `--samples 128 --min-samples 40 --noise-threshold 0.028 --volume-bounces 1 --volume-step-rate 2.5 --volume-max-steps 96 --max-bounces 5` cut L4 Dual-EXR time from `183s/frame` → **`~89s/frame`** (`2.6/255` diff vs `vb=2`; do **not** use `vb=0`, which visibly darkens OpenVDB clouds).
- **End-to-End Cost (`Shot 01` — 240 Dual-EXRs + Finish + 6 Progressive Layers + 2 Mastered MP4s):** **`21.93 CCU` total** (~8h L4 wall time across 240× 21-layer beauty + 10-layer data EXRs, 240 finished BT.709 frames, 262 progressive layer frames, and Drive sync).
- **World-Build Temp PNG Speedup:** Always pass `compress_level=1` to `PIL.Image.save()` when writing intermediate `1440×2560` breakdown PNGs for FFmpeg — default zlib level 6 takes ~1.5s/frame (~10 min for 396 frames on Colab CPU), whereas lossless `compress_level=1` is ~6× faster with zero visual difference.

---

## Verified Shot 01 V2 ULTRA Production Benchmarks (Colab G4 96 GB Blackwell vs A100-40GB, Blender 5.2.6 LTS)
- **Scene Complexity (`--quality ultra`):** `8,116,850` unique / **`473,912,980` instanced polygons**, 31 Poly Haven 4K photogrammetry scans (LOD0/LOD1), 1,280×1,280 32-bit Wadi Rum satellite DEM, `0.75px` pixel-space adaptive micro-displacement (frozen `dicing_cam`), `147` 4K tiled textures (`use_texture_cache = True`).
- **CRITICAL Hardware RT-Core Rule (`G4` vs `A100`):**
  - **NVIDIA A100-SXM4-40GB (`9.59 CCU/hr`, `sm_80` — ZERO RT cores):** Software BVH raytracing took `866.6s` cold (f120) and **`292.65s/frame` warm** (f240, 160 spp) → ~19.5h / ~187 CCU for 240 frames. **Never run heavy multi-hundred-million-poly Cycles scenes on A100/H100 when G4 or L4 is available!**
  - **NVIDIA RTX PRO 6000 Blackwell G4 (`12.35 CCU/hr`, `95.6 GB VRAM`, `176.9 GB RAM`, 4th-gen RT cores):**
    - Ultra `.blend` build: **`55.4s`** (vs `200.0s` on A100 — 3.6× faster).
    - Cold Frame 1 (`sm_120` OptiX compile + `.tx` mipmap cache): **`171.7s`** (5.0× faster than A100).
    - Warm `1440×2560` Dual-EXR (`128 spp`, `min=36`, `noise=0.024`, `vb=1`, `step_rate=2.2`, `max_bounces=6`, 21 beauty + 10 data layers): **`~51.2s/frame`** (**5.65× faster than A100!**) — all 240/240 frames finished in **`3h 25m 41s`** at only `~22 GB / 176.9 GB` host RAM!
    - Dedicated 65mm film finish (`--mode finish --finish-module hero_v2/finish.py`) + BT.709 Master MP4: **`3m 42s`** (after fixing orphan compositor node cleanup inside the 240-frame loop).
    - All 6 V2 progressive breakdown layers (`01_wireframe` with `emission_sampling="NONE"`, `02_canyon_scans`, `03_city`, `04_citadel`, `05_materials`, `06_atmosphere` — **262 frames**): **`24m 33s`** total.
    - **End-to-End V2 ULTRA Total on G4:** **`242.6 min` (`4h 03m`) | `50.44 CCU` total** (240/240 Dual-EXRs synced to Drive + both verified `1440×2560 @ 24fps` BT.709 `-14.0 / -13.9 LUFS` MP4s).
- **Pre-Baked Cache Persistence:** Backing up `assets_v2/fig_cache` (cloth `.pc2` bakes) and `assets_v2/vdb_cache` to `My Drive/ReelStudioCinema/cache/v2_caches/` saves **~12 minutes** on every fresh VM rebuild.

---

## Verified Shot 01 V3 ULTRA Production Benchmarks (Colab L4 22.5 GB Ada RT + Locked-Pop Breakdown, Blender 5.2.6 LTS)
- **Scene Complexity (`--quality ultra`, V3 10/10 Pass 3):** `8,145,335` unique / **`473,972,307` instanced polygons**, 31 Poly Haven 4K photogrammetry scans (`LOD0`/`LOD1`), `0.75px` pixel-space adaptive micro-displacement (parapet + sand), `150` 4K tiled textures (`use_texture_cache = True`), Beer-Lambert multi-scatter JangaFX OpenVDB cloudscape (`volume_bounces=2`, `erode=0`), 3.5× denser Citadel micro-architecture (`17,616` detail faces), 10 animated aircraft (incl. 132 m descending Hero Drop-Ship & banking ornithopters), spiral cloth puttees, and 2,200 backlit airborne sand sparks.
- **Cloud-Native Lookdev Loop (L4 Ada RT, `2.73 CCU/hr`):** Ran 3 full-res `1440×2560` ULTRA critique passes (`f=1, 120, 240` + native 100% crops + graphite wireframe check) directly on L4 for **~2.7 CCU total** (`~0.6–0.9 CCU` per pass), eliminating every CG tell before committing to 240 frames.
- **Full 240-Frame V3 Production Run on L4 (`128 spp`, `min=36`, `noise=0.024`, `vb=2`, `step_rate=2.0`, `max_bounces=6`, `use_persistent_data=True`):**
  - Steady warm speed: **`~171–181s/frame`** (vs `293s/frame` on A100-40GB — L4 Ada RT cores are **1.6× faster and 3.5× cheaper** than A100!).
  - Peak host RAM: **`~19.4 / 53.0 GB`** (zero OOM or PCIe spill on 22.5 GB VRAM thanks to tiled texture streaming).
  - `--mode finish` (65mm film finish across 240 EXRs): **`12m 48s`**.
  - `locked_pop` 8-layer viral breakdown (`stage_plan_v3_locked_pop.json` — 4.0s moving hook → 8 instant-pop layers on locked `f=120` → 5.0s seamless unfreeze, `389f`): all 7 locked renders finished in **`6m 34s`** total!
  - **End-to-End V3 Total on L4:** **`744.8 min` (`12h 25m`) | `34.36 CCU` total** (`240/240` Dual-EXRs + `shot_01_arrakeen_v3_final_10s.mp4` [`52.4 MB`] + `shot_01_arrakeen_v3_how_it_was_built.mp4` [`51.3 MB`] synced to `My Drive/ReelStudioCinema/renders/shot_01_arrakeen_v3/`).
