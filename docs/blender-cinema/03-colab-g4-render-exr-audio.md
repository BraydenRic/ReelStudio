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

### Eliminating 24fps Temporal Denoiser Boiling (The #1 Animation Ruin)
Spatial OIDN evaluates frames independently; low-sample noise changes on tiny city windows cause ugly shimmering/boiling across 240 frames. Fix it with four rules:
1. **`use_animated_seed = True`** (mandatory for temporal denoisers; fixed seed creates a frozen "dirty screen door" artifact).
2. **Lock Minimum Sample Floor (`adaptive_min_samples = 48–64`, `adaptive_threshold = 0.015–0.02`, `samples = 256–512`):** Never leave `adaptive_min_samples = 0` on animated cities—Cycles retires sub-pixel window pixels too early and causes twinkling.
3. **Indirect-Only Clamping:** `sample_clamp_direct = 0.0` (OFF — keeps true HDR luminance for film halation) + `sample_clamp_indirect = 8.0–10.0` (kills glossy/emissive bounce fireflies before they poison denoisers).
4. **Per-Pass Denoising OR Temporal Post-Denoising:**
   - **Per-Pass Trick:** Leave **`Emit`** and **`Env`** 100% un-denoised so 2-pixel skyscraper windows stay razor-sharp; run OIDN (`Accurate` prefilter) *only* on `DiffInd`, `GlossInd` (with Albedo+Normal), and `VolumeDir/Ind` (**WITHOUT** Albedo/Normal—surface normals cause halo rings around buildings in fog!).
   - **Hidden Native Temporal Denoiser (`bpy.ops.cycles.denoise_animation`):** Works headlessly on NVIDIA GPU using raw noisy Multi-Layer EXR (`use_denoising = False`) + `Denoising Data` + `Vector` pass! *(Also compatible with DaVinci Resolve Studio Temporal NR or Neat Video v5/v6).*

### Bulletproof Overnight Colab Checkpoint & Resume
- **NEVER write EXRs directly to Google Drive FUSE (`/content/drive/MyDrive/`)** — causes severe I/O stalls and truncated frames.
- Write frames to fast local NVMe (`/content/local_out/`), set `use_overwrite = False` and **`use_placeholder = False`** (single-node Colab trap: `use_placeholder = True` leaves 0-byte stub EXRs on crash that `use_overwrite = False` mistakenly skips on resume!).
- Run a pre-flight cleaner deleting any `.exr < 500 KB` (or failing header check), and sync completed frames every 60s to GCS (`gsutil -m cp`) or Drive via background `rclone` alongside `colab-offload`'s detached `setsid` auto-teardown watchdog.

---

## 3. Dual-EXR Architecture & "7-Stage VFX Breakdown Almost for Free"

### The OpenEXR DWAA vs. ZIP Data-Corruption Trap
- **`16-bit Half DWAA`** cuts color EXR file sizes by **60–75%** while looking visually lossless on scene-linear lighting passes.
- **CRITICAL TRAP:** **Never save `Cryptomatte`, `Vector`, or `Depth (Z)` in 16-bit DWAA!** Cryptomatte encodes exact 32-bit **MurmurHash3** float IDs—half-float truncation or lossy DWAA destroys the hashes and completely breaks selection mattes.

### Dual File-Output Architecture (1 Render Pass → 2 Lean EXR Streams)
| Stream | Format / Depth / Codec | Passes | ~Size / 240 Frames (4K Scope) |
| :--- | :--- | :--- | :--- |
| **`beauty_####.exr`** | `OPEN_EXR_MULTILAYER` / **16-bit Half** / **`DWAA`** | `Combined`, `DiffDir/Ind/Col`, `GlossDir/Ind/Col`, `TransDir/Ind/Col`, `VolumeDir/Ind`, `Emit`, `Env`, `Mist`, `Denoising Normal/Albedo` | ~4.5–8.5 GB |
| **`data_####.exr`** | `OPEN_EXR_MULTILAYER` / **32-bit Full** / **`ZIP`** (Lossless) | `CryptoObject00-02`, `CryptoMaterial00-02`, `CryptoAsset00-02` (depth `6`), `Vector`, `Depth (Z)` | ~3.0–5.3 GB |

**Exact Beauty Reconstruction Equation:**
$$\text{Beauty} = (\text{DiffDir} + \text{DiffInd})\cdot\text{DiffCol} + (\text{GlossDir} + \text{GlossInd})\cdot\text{GlossCol} + (\text{TransDir} + \text{TransInd})\cdot\text{TransCol} + \text{VolumeDir} + \text{VolumeInd} + \text{Emit} + \text{Env}$$

### Auto-Generating a 7-Stage Hollywood VFX Breakdown (~3–7 Min Extra Total on G4!)

Because Stream A already separates albedo, lighting, emissives, and volumes, **4 of the 7 viral breakdown stages cost ZERO extra GPU render time**:

| Breakdown Stage | Extra G4 Time (240f) | Exact Automated Technique (Same `.blend` & Camera) |
| :--- | :--- | :--- |
| **1. Clean Quad Wireframe** | **~2–3 min** (16–24 spp Cycles) | **Megacity Trick:** Avoid Freestyle (CPU crash on 40M polys) and `ShaderNodeWireframe` (ugly triangulated diagonals). Attach a GeoNodes modifier (`Mesh to Curve → Curve to Mesh` with 4-sided `Curve Circle`) **ONLY to the ~20–50 master prototype meshes before instancing** → keeps 100% Cycles instancing speed and renders razor-sharp quad wireframes headlessly! |
| **2. Viewport Solid / Technical Clay** | **~30–60 s** (Workbench EGL) or **~2 min** (Cycles AO) | `BLENDER_WORKBENCH` via headless NVIDIA EGL (`studio` + `show_cavity` + `show_object_outline`), or EGL-free Cycles 16-spp `material_override` with `Ambient Occlusion (15m)` + `Pointiness`. |
| **3. Untextured Lighting (`Clay + Sun`)** | **0 s (EXR)** or **~3 min (True Clay)** | Free EXR: `DiffDir + DiffInd + 0.15*GlossDir`. Or duplicate View Layer with grey clay override (`Base Color 0.45`, volumes OFF) at 32–48 spp. |
| **4. Flat Base Albedo (`DiffCol`)** | **0 s (FREE)** | Direct slice of `DiffCol` from `beauty_####.exr`. |
| **5. Shaded, No Lights / No Fog** | **0 s (FREE)** | Reconstruct Beauty equation **omitting `Emit`, `VolumeDir`, `VolumeInd`**. |
| **6. City Lights + OpenVDB Volumetrics** | **0 s (FREE)** | Two consecutive wipes directly from EXR: first add `+ Emit` (skyline illuminates!), then add `+ VolumeDir + VolumeInd` (god-rays & cloud decks snap in!). |
| **7. Final Film-Graded Composite** | **~1 min** (GPU Comp) | Mist aerial perspective + 35mm Halation + Optical Bloom + Lens Optics + AgX/ACES 2.0 + 35mm Scanned Film Grain. |

### Blender 5.0+ / 5.2 LTS Verified Python Compositor API Changes (Live-Tested 2026-12-25)
Verified directly on **Blender 5.2.6 LTS** on Colab GPU:
- `scene.use_nodes` and `scene.node_tree` were removed → use `scene.compositing_node_group` (`CompositorNodeTree`) + `NodeGroupOutput` with an explicit `Image` interface socket.
- `CompositorNodeOutputFile` removed `base_path` and `file_slots` → use **`node.directory`**, **`node.file_name`**, and **`node.file_output_items.new(socket_type, name)`** (`'RGBA'`, `'FLOAT'`, `'VECTOR'`). Also set **`node.format.media_type`** (`'MULTI_LAYER_IMAGE'` for `OPEN_EXR_MULTILAYER`, `'IMAGE'` for `PNG`/`OPEN_EXR`) *before* assigning `node.format.file_format`!
- Always pass **`--python-exit-code 1`** to headless `blender -b` invocations (without it, Blender exits `0` even when a Python script raises an uncaught exception!).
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
