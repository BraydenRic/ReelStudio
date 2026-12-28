# Shot 01 V4 (*Dune: Arrakeen*) — End-to-End Pipeline, Post-Mortem & V5 Perfection Standards

**Date:** 2026-12-27  
**Status:** Shipped (`shot_01_arrakeen_v4_4K_CINEMA_10s_THEATER_CLEAN.mp4` + `shot_01_arrakeen_v4_4K_HOW_IT_WAS_BUILT_THEATER_CLEAN.mp4`, target account **`@88chimes`** — both posted together; Trial Reels where eligible).  
**Total Production Spend (240 native 4K frames + 7 native 4K layers + Stage 2 V4.3/V4.4 proofs):** **`~33.8 CCU`** on Google Colab (`L4` 24 GB Ada RT @ `2.73 CCU/hr`), **`$0` paid assets**, **0% local PC GPU load**.

---

## 1. Honest Assessment — What Worked vs. What Was NOT Perfect

> **Record this explicitly so future sessions never repeat V4's flaws:** Shot 01 V4 was a massive generational leap over V3 (true native `2160×3840` 4K, 1,192 sculpted city blocks, 8K Megascans terrace & sandstone cliffs, Wadi Rum 21 km satellite DEM, simulated Fremen cloth cloak, 8-blade fluttering ornithopters, zero fog washout, zero temporal flicker, silky A24 alternating-wipe breakdown), **AND it was NOT 10/10 perfect.**

### Four Flaws Identified in Shot 01 V4 (MUST Fix From Gate 1 on Shot 02+)
1. **Hero Megastructure Softness / AI Mesh Distortion at 100% 4K Zoom:**
   - **What happened:** We scaled a `TRELLIS.2-4B` image-to-3D `.glb` (`citadel_hero.glb`, 433k tris) up to **`1,580 m` tall** occupying ~40% of a native 4K frame. At 100%–200% zoom, marching-cubes AI geometry shows slightly wavy "straight" lines, soft melted bevels, and small baked polygon artifacts along the hangar arch rim.
   - **Permanent V5 Rule:** **NEVER use an AI image-to-3D mesh (`TRELLIS.2`) for a giant hero focal architecture piece.** `TRELLIS.2` shines on **midground/background city blocks (30–50m scale)** and **distant vehicles/ships** (our 1,192 city blocks looked phenomenal!). For the **primary hero megastructure**, ALWAYS build **CAD-exact hard-surface architectural geometry** (razor-straight sloped batter walls, crisp recessed vertical shadow flutes, true structural hangar trusses/ribs/louvers/bevels) wrapped in **true 8K Quixel Megascans PBR + micro-displacement** (just like our foreground terrace, which stayed razor-sharp at 200% zoom).
2. **Stretched Low-Density Clouds Looked Like a Soft Smudge:**
   - **What happened:** Stretching a single 300-voxel JangaFX OpenVDB cloud across **`2,150 m`–`3,500 m`** at low density (`0.0068–0.010`) with `volume_step_rate = 3.5` turned billowing storm clouds into a uniform hazy mist smear across the center of the Citadel.
   - **Permanent V5 Rule:** NEVER stretch one low-density VDB across >1 km of hero sky. Use **6–8 compact, overlapping high-density billowing cumulus clusters (`450–850 m`, density `0.032–0.048`)** with **3D multi-octave fractal FBM erosion** (`ShaderNodeTexNoise` multiplied into VDB `Density` for sharp cauliflower edges), **`volume_bounces = 4`** (bright sunlit tops + deep shadowed undersides), positioned around flanks/crowns rather than smudging the hero face.
3. **Animated Ship Clipped Straight Through the Citadel Wall (`V4_Dropship_Hero`):**
   - **What happened:** `V4_Dropship_Hero` flew from `(-580, 1960, 625)` to `(65, 2580, 475)` — directly into the solid front wall of `V4_Citadel_Hero` during the final seconds of the shot. Because Stage 2 Hero Proof only inspected Frame 120 (mid-flight in clear sky), the late-frame mesh penetration slipped past visual QA until after posting.
   - **Permanent V5 Rule (Mandatory Pre-Render Gate):** Before rendering Frame 1 of ANY animated scene, run an automated **240-frame 3D `mathutils.bvhtree.BVHTree` collision & clearance check** testing every animated ship/vehicle/character bounding box at every frame `1..N` against every architecture/cliff/terrain mesh (requiring `min_clearance >= 1.5× craft_length` unless explicitly entering a verified recessed hollow hangar portal!). **PLUS** render a fast 3-frame proof trio (**Frame 1, Frame 120, Frame 240**) — NEVER just a single mid-frame — before committing CCUs to a full sequence!
4. **Audio & Breakdown Pacing Polished Too Late:**
   - **What happened:** Early breakdown had 8 rapid layers (`0.90s` holds, `0.54s` wipes, 4 stacked HUD lines) and initial audio used synthetic SFX / FFmpeg `alimiter` that caused digital static (`max_dx = 0.2934`).
   - **Permanent V5 Rule:** Lock the **exact soundtrack track, YouTube Most-Replayed timestamp, phrase-boundary cut, and zero-phase 64-bit theater bass master** *before* final render, and default directly to the **ultra-clean 2-line A24 editorial breakdown spec** (`0.83s` wipes, `1.35–1.60s` holds, 7 high-impact layers).

---

## 2. Exact Repeatable V4 Production Architecture (`cinema/shot_01_arrakeen/`)

### Asset Vault (`assets_v4_studio/` — Permanent Local Cache, `$0`)
- **`trellis2_meshes/` (8 GLBs, 4K PBR):** `citadel_hero.glb`, `dropship_hero.glb`, `ornithopter_fuselage.glb`, `city_ziggurat.glb`, `city_residential.glb`, `city_bastion.glb`, `city_palace.glb`, `city_market.glb` (sculpted via `run_trellis2_batch.py` + `remote_trellis2_worker.py`).
- **`megascans/` (7 Free Fab Quixel Laser Scans):** `cliff_01`, `cliff_02`, `cliff_03_layered`, `stairs_01`, `concrete_barrier` (4K FBX + PBR/Disp) + `sand_8k`, `concrete_wall_8k` (true 8K PBR).
- **CC0 Environment & Hero Figure (`assets_raw/`, `assets_v2/`):** Poly Haven `valley_of_desolation_4k.exr` HDRI, 10 JangaFX CC0 OpenVDB clouds, 21.3 km Wadi Rum satellite DEM (`wadi_rum_z13_elev_m.npy`), baked 240-frame Fremen cloth sim (`fig_cache/{Fig_Cloth,Fig_Sash}.{npz,pc2}`), Poly Haven 3D rocks/pebbles & 4K fabric scans.
- **Articulated 8-Blade Ornithopter Wing Rig:** `ornithopter_rig.py` — bolts 8 cambered carbon-titanium blades with `16–17 Hz` flutter drivers for authentic 180° shutter dragonfly motion-blur arcs.

### Modular Scene Code (`hero_v4/`)
- `config.py` — Master constants (`2160×3840`, `24fps`, `SUN_EL=15.8°`, `SUN_AZ=-85°`, `SKY_FILL=0.82`, `CIT_HEIGHT=1580m`).
- `vault.py` — GLB/FBX/8K Megascans loaders + `enhance_trellis_architecture()` (world-space 8K concrete micro-bump, weathering streaks, dust, per-instance `b_seed` pigment).
- `terrace_v4.py` — Parapet-aligned `(u, v)` 8K stone paving (zero diagonal stair-stepping), 8K drifted sand, weathered parapet, flush-bedded Megascans stairs.
- `cliffs_v4.py` — Frustum-edge-hugging (`frac_in = 0.76..0.94`) sun-bleached Arrakis sandstone cliffs (`sat=0.52..0.54`, `tint=(0.94, 0.80, 0.64)` — NEVER `sat > 1.0` which turns cliffs neon Martian red!) + 21 km Wadi Rum DEM horizon.
- `city_v4.py` — 1,192 wall-to-wall instanced sculpted city blocks (~280M instanced polys, 98.5% low/mid-rise + 11 curated hero flank landmarks).
- `citadel_ships_v4.py` — Citadel with deep-recessed `visible_glossy=False` warm sodium hangar area lights (prevents outer-pier specular white dots) + quadratic-Bezier velocity-tangent & curvature-banked Dropships & Ornithopters.
- `atmos_v4.py` — Warm champagne-parchment zenith + distance-gated (`y > 1250m`) warm aerial perspective + JangaFX OpenVDB clouds.
- `camera_v4.py` & `finish_v4.py` — `f/14.0` deep focus, 70mm IMAX sensor, `soften=0.0`, zero `Lensdist`, subtle bloom/halation.
- `build_hero_arrakeen_v4.py` — Master builder + mandatory **20-ray camera-to-city visibility gate** (aborts if cliffs occlude >4/20 central sightlines) + 10s local pure-CPU dry-build (`--render-hero-frame 0`).

---

## 3. Colab GPU Benchmarks, Speedups & Solved Faults

### Verified Cycles OptiX GPU Hierarchy (Native 4K `2160×3840`, `144–192 spp`)
| Rank | Colab GPU | Rate | Native 4K Speed | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **#1** | **`G4` (96 GB Blackwell RTX PRO 6000)** | `12.35 CCU/hr` | `~55–80s/frame` | 4th-gen hardware RT cores. **Always try first via Chrome Web UI**, but often out of capacity (Colab silently downgrades to `A100` or `T4` — ALWAYS check `colab-offload status` immediately and sweep downgrades!). |
| **#2** | **`L4` (24 GB Ada)** | `2.73 CCU/hr` | **`155s/frame`** (turbo) | **3rd-gen hardware RT cores — 2× faster AND 5× cheaper than A100!** Rendered all 240 native 4K frames + 7 layers for only `~33.8 CCU`. |
| **AVOID** | **`A100` / `H100`** | `9.59–13.1+ CCU/hr` | `375–668s/frame` | **NO hardware RT cores** — slower than `L4` for Cycles raytracing at 5× the cost! |
| **AVOID** | **`T4`** | `1.32–2.17 CCU/hr` | `~600s+/frame` | Too slow for native 4K. |

### The 2.35× Zero-Quality-Loss Cycles OptiX Turbo Settings (`370s → 155s/frame` on `L4`)
Verified pixel-identical at true 100% native 4K crop zoom (`144 spp` turbo vs `192 spp` default):
- `s.render.use_persistent_data = True` (pins 280M-poly BVH + 8K textures + VDBs in L4 24 GB VRAM across all frames in a batch; verified PC2 `MeshCache` cloth animation still updates cleanly per frame!).
- `s.cycles.denoising_use_gpu = True` (runs OpenImageDenoise `RGB_ALBEDO_NORMAL` on GPU — saves ~18s/frame).
- `s.cycles.volume_step_rate = 3.5` (use `1.5–2.0` on V5 compact crisp clouds!), `volume_max_steps = 128`, `volume_bounces = 2` (use `4` on V5 hero clouds).
- `s.cycles.max_bounces = 6`, `diffuse_bounces = 2`, `glossy_bounces = 2`, `transmission_bounces = 2`, `transparent_max_bounces = 6`, `adaptive_threshold = 0.018`, `samples = 144`.
- **Batch size:** `--batch-size 12` minimizes cold Blender restarts while still streaming 12 finished 4K PNGs straight to local disk every ~31 minutes (zero work lost on disconnect!).

### Hard-Won Colab & Pipeline Faults Solved Permanently
1. **Colab 1-Session Cap:** This account enforces **1 active GPU session at a time** ("Too many sessions"). Do not try to launch multi-tab concurrent shards.
2. **Colab `HTTP 429 Already-active SSH session` after long renders:** Colab takes `8–18s` to release the server-side SSH lock when a long `ssh` command finishes. **Fixed in `/home/lm1/tools/colab-offload/colab_offload_lib/core.py`:** added a `3s` settle pause + **6 progressive retries (`6s..22s`)** across `ssh()`, `upload_bundle()`, and `download_dir()`.
3. **Fresh G4/L4 WebSocket SSL drop on 1 GB single uploads:** Always upload in **`~250 MB` chunks** (`compress=False`) after an `nvidia-smi` warmup probe (`run_stage2_hero_proof.py` & `run_v4_render_shard.py`).
4. **Non-fatal remote `rm -rf` cleanup timeout:** Always wrap optional remote cleanup in `try/except` with `check=False` (`run_v4_render_shard.py`) so a 30s SSH hiccup never aborts an active 4-hour render shard.
5. **Avoid reCAPTCHA lockouts:** Rapidly cycling connect/disconnect in Chrome Web UI triggers Google's *"Are you still there? I'm not a robot"* reCAPTCHA. Check `G4` ONLY at clean session boundaries (~4-hour passes), never mid-batch.
6. **`01_wireframe` Adaptive Subsurf Washout:** Adaptive pixel subdivision creates 1-pixel triangles that make `ShaderNodeWireframe` look solid white on foreground slabs. **Fixed in `hero_v4/render_breakdown_layers_v4.py`:** toggle `mod.show_render = (mode != "wireframe")` on all `SUBSURF` modifiers during Layer 1 (`Size=0.80px`).
7. **Stage 2 `.blend` Download Bloat:** Write `shot_01_arrakeen_v4.blend` to `/content/.../work/` instead of `out_stage2/` so Stage 2 pulls only the `10 MB` 4K PNG (~3s instead of ~4.5 min).

---

## 4. Ultra-Clean A24 Breakdown & Zero-Static Theater Audio Recipe (`0.00 CCU` Local Re-Cut)

### Ultra-Clean A24 Breakdown Spec (`build_v4_clean_breakdown.py`)
- **7 High-Impact Layers** (merged subtle Layer 7→8 so every wipe is a dramatic reveal): `01 WIREFRAME` → `02 TERRACE & CLIFFS` → `03 FREMEN HERO` → `04 1,192 CITY BLOCKS` → `05 CITADEL & FLEET` → `06 8K PBR MATERIALS` → `07 CLOUDS & FILM GRADE` → **5.00s live 4K unfreeze** (`23.33s`, `560` frames @ `24fps`).
- **Slower Hypnotic Pacing:** `20-frame` (`0.83s`) cubic-eased alternating LTR ↔ RTL luminous scanline sweeps + `1.35–1.60s` breathing holds.
- **Minimal 2-Line Reels-Safe-Zone Typography:** Top offset `y = 205 * (w/1440)` (clears iOS notch & Reels top UI), ONLY tracked gold kicker (`06 / 07`) + tracked pure-white 2–3 word title (`8K PBR MATERIALS`), whisper-soft `alpha=96` sky feather — ZERO subtitles, ZERO poly stats, ZERO progress bars.

### Zero-Static 64-Bit Zero-Phase IMAX Audio Mastering (Why FFmpeg `alimiter` Failed)
- **Fault discovered:** FFmpeg's `asoftclip`, `loudnorm` single-pass buffer truncation (`-shortest` chopped 3s off MP4s!), and `alimiter` (`level=enabled` auto-makeup + abrupt gain jumps `max_dx = 0.2934` vs clean source `0.1257`) injected audible static/crackle.
- **Verified Clean Formula (`build_v4_clean_breakdown.py`):**
  1. Find viral song drop scientifically via YouTube's **`yt-dlp -j` `heatmap` (`Most Replayed` peak)** + 0.5s phrase-energy profiling (aligned *Paul's Dream* to end right on `03:21.72` giant `-9.5 dB` peak, cutting out the abrupt `03:22` percussion break!).
  2. Apply **64-bit zero-phase FFT EQ** (`numpy.fft.rfft` with 0.5s padding: `+7.0 dB @ 58 Hz`, `+3.5 dB @ 110 Hz`, `-2.2 dB @ 360 Hz`, `-1.5 dB @ 3.5 kHz`, smooth 26 Hz subsonic high-pass).
  3. Level with **two-pass `scipy.ndimage` lookahead Gaussian envelope** (`maximum_filter1d` `30ms` + `gaussian_filter1d` `sigma=12ms`, ceiling `-1.20 dBFS`).
  4. Verify mathematically: **`RMS ≈ -12.6 dBFS`**, **`Peak = -1.20 dBFS`**, **`Clipped = 0`**, **`max_dx <= 0.078`** (smoother than raw source — 0.00% static!), mux with `-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k`.
- **Mandatory Final QA Gate:** Always run `~/.agents/skills/video-qa/scripts/video_qa.py` and visually inspect `anomalies_burst.png` + every `filmstrip_*.png` + `ffprobe` before shipping.
