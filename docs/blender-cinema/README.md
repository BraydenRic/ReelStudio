# High-Craft Blender Cinema & Viral VFX Breakdown Studio (`docs/blender-cinema/`)

**Created:** 2026-12-25  
**Scope:** Film-production-grade 10-second+ Blender megacity & environment shorts + automated layer-by-layer VFX breakdown / "How It Was Made" viral content, engineered specifically for a **laptop + Google Colab L4/G4 (96 GB RTX PRO 6000 Blackwell) + AI Technical Director (Claude Opus / Gemini)** workflow.

---

## Executive Verdict: Is Our Old `88chimes` Blender Workflow Optimal?

**No — not for photoreal film-grade environments.**

Our `88chimes/lab/` workflow (pure Python `bpy` constructing math primitives → single-pass 40 spp 60fps Cycles on Blender 4.5.5) is great for clean minimalist geometric loops, **but hits a hard plastic ceiling for a 20-million-person photoreal city**:
- Raw `bmesh` geometry + procedural noise always reads as "programmer art," even if written by Opus.
- 60fps looks like a video game; film photorealism lives at **24fps with a 180° shutter (`0.5`)** — which also cuts frame count by **2.5×** (`240 frames` for 10 seconds instead of `600`).
- Rendering a single flat PNG bakes fog, bloom, and grading together, forcing multi-hour re-renders for every lighting tweak and producing zero free VFX breakdown passes.

### Engine Shootout Summary (Laptop + Ephemeral Colab G4 96 GB + AI Agents)
- **Winner: Blender 5.2 LTS (or 5.3) Cycles OptiX + Targeted Hybrid Stack.**
  - **Why it beats Unreal Engine 5.7/5.8 here:** UE5's Linux binary is 43–115 GB unpacked + massive Derived Data Caches + binary `.uasset`/`.umap` blobs that AI coding agents cannot cleanly edit/diff, and its real-time viewport advantage vanishes on a headless cloud VM.
  - **Why it beats Houdini Indie ($299/yr) here:** Node-locked `sesirolmd` licensing fights ephemeral Colab VMs that rotate hardware fingerprints. Use Houdini/EmberGen *only* offline to bake hero OpenVDB clouds/pyro if ever needed.
  - **Where AI Hybrids WIN vs. FAIL:**
    - **WIN:** 2D AI facade trim sheets / cyberpunk billboard atlases / overcast projection photos + `TRELLIS.2` (MIT) background megastructures & rooftop greebles + optional `SeedVR2-7B` 4K upscale on heavy volumetric shots + Blender 5.3 native **3D Gaussian Splatting** background plates.
    - **FAIL:** Full-frame AI diffusion relighting / ControlNet video-to-video (`IC-Light`, `DiffusionRenderer`) **boils and crawls** on sub-pixel skyscraper windows and breaks architectural straight lines across camera parallax. Never use diffusion relighting on moving megacity hero shots.

---

## The 5 "Optimal → Even More Optimal" Upgrades Discovered

1. **Upgrade Colab Blender from `4.5.5 LTS` → `5.2 LTS` (July 2026, supported to July 2028) or `5.3` (Nov 2026):**
   - **5.0:** Native **ACES 1.3 & 2.0**, **Unbiased Null-Scattering OpenVDB/NanoVDB volumes** (zero blocky intersection seams between clouds and city smog), **Multiple-Scattering Nishita Sky** (photographic golden-hour/blue-hour ambient bounce), Metallic Thin-Film Iridescence.
   - **5.2 LTS:** **Cycles Texture Cache** (dynamic mipmap tile streaming = **up to 90%+ VRAM reduction**), Principled BSDF **Thin Wall** mode, GeoNodes `Mesh Bevel` & `Lists`.
   - **5.3 (optional):** Native **3D Gaussian Splatting** path-tracing in Cycles + Glass Dispersion.
2. **Real-World City Skeleton + Pure-GPU Parallax Interior Mapping (Zero OSL Tax):**
   - Extract real **Shinjuku / Kowloon / Lower Manhattan** building parcels & road splines via headless **`OSMnx 2.x`** so street networks never look like fake CG grids.
   - Use **pure Cycles SVM shader nodes** (analytical ray-box slab math) for **3D parallax interior-mapped skyscraper windows**—avoiding the ~50% global slowdown and `trace()` breakage of shader-wide OSL on OptiX GPU.
   - Leverage **Quixel Megascans on Fab (permanently FREE again since Nov 5, 2026)** + **Poly Haven & ambientCG zero-auth headless APIs** + **JangaFX CC0 OpenVDB clouds/steam**.
3. **Fail-Loud Dual-EXR + Honest Light Groups & Fog-Free Breakdowns (Audited & Live-Tested):**
   - **Stream A (`16-bit Half DWAA`):** Verified Blender 5.2+ pass names (`Diffuse Direct`, `Emission`, `Volume Direct`, ...) + Cycles **Light Groups** (`sun`, `sky`, `windows`, `signs`, `traffic`) — **fails loudly** if any pass is missing!
   - **Stream B (`32-bit Full ZIP`):** Lossless `Cryptomatte` (`Object`/`Material`/`Asset`) + `Depth`. *(Realistic budget: ~29 GB @ 1440p, ~49 GB @ 4K Scope for 240 frames).*
   - **Honest Causal Breakdowns:** Fog/volume-safe prototype **Quad Wireframe** + **Neutral AO Clay** + **True No-Fog Shaded Pass** + denoised **Light Group** layers + **Final Composite** (4.5s climax hold, explicitly tagged BT.709).
   - **Bulletproof Resume & Teardown:** Binary OpenEXR `chlist` verification + atomic `done/frame_####.done` SHA256 receipts, receipt-only Drive sync, `drive.flush_and_unmount()`, and **Strict Off-Peak GPU Tier Guard** (aborts in 1s if peak hours downgrade G4!).
4. **Zone-Based Scene Architecture + Laptop RTX 3070 Local Blocking (0 CCU!):**
   - Never let AI agents rewrite giant `bmesh` cube scripts. Build ONLY what the locked camera sees across 4 zones (0–100m hand-directed rooftop, 12–20 vetted towers on OSM parcels, ~30 LOD instanced sprawl, 8km+ silhouette cards).
   - Use **this laptop's RTX 3070 (8 GB)** for 0-CCU Gate 0C grey-box camera animatics, and **Colab L4/G4** for full-pass lookdev & overnight Dual-EXR renders.
   - Default to **Claude Opus 5.6 (`xhigh`)** for heavy Blender architecture & reviews.
5. **Causal Viral Breakdowns & Radical Honesty (Start With 3 Killer Drops):**
   - Lead with a surprising concrete truth (*"Everything past this rooftop is 30 buildings"*) and **prove the 20M population math on screen** using 100% real scene-generated telemetry—being transparently honest about what was human-directed vs. automated.
   - Ship **3 focused pieces first** for Shot #1: (1) Clean 10s Cinema Cut, (2) Causal Layer Breakdown (holding the final composite 4–5s), and (3) "Secret Trick / Population Math" Explainer.

---

## Document Index (Read in Order)

| File | What It Covers |
| :--- | :--- |
| **[01-photoreal-engine-shootout.md](01-photoreal-engine-shootout.md)** | Blender 4.5 LTS → 5.3 Cycles OptiX deep dive, the 4-Depth-Band "20M-Person City" architecture, Ian Hubert / Max Hay / William Landgren / *Blade Runner 2049* & *Dune* scale cues, Top 10 CGI tells & fixes, and the brutal Cycles vs. UE5 vs. Houdini vs. AI-Hybrid shootout. |
| **[02-assets-shaders-ai3d.md](02-assets-shaders-ai3d.md)** | Verified 2025–2026 asset libraries & commercial licenses (Fab FREE Megascans, KitBash3D, Poly Haven/ambientCG headless APIs, BigMediumSmall, Ian Hubert Patreon), `OSMnx 2.x` real city skeleton script, OpenVDB clouds, pure-GPU Parallax Interior Mapping & Wet Asphalt/Weathering shaders, `TRELLIS.2` vs. Hunyuan3D/Rodin/Tripo, and the 5-layer Human + AI Agent workflow. |
| **[03-colab-g4-render-exr-audio.md](03-colab-g4-render-exr-audio.md)** | Colab G4 (96 GB RTX PRO 6000 Blackwell) vs. L4 (24 GB) speed/cost math for 240-frame renders, anti-flicker temporal denoising, bulletproof checkpoint/resume, Dual-EXR Python setup, free 7-stage VFX breakdown capture, headless Blender GPU Compositor film recipes (35mm halation, bloom, mist, AgX/ACES 2.0, Kodak 5219 grain), and 5-stem `-14 LUFS` sound design. |
| **[04-viral-vfx-breakdown-strategy.md](04-viral-vfx-breakdown-strategy.md)** | Real creator case studies (Ian Hubert, Polyfjord, Max Hay, William Landgren, Pwnisher, Rui Huang, Corridor Crew, *Flow*, *Backrooms*), 6 second-by-second viral breakdown & layer-reveal formats, the 1-Render → 6-Asset flywheel, IG Trial Reels / `3:4` grid & aspect ratio rules, A24/Apple typography & audio restraint, and 6-tier monetization economics. |
| **[05-director-production-plan.md](05-director-production-plan.md)** | **Start here before running ANY GPU job.** Our mandatory 6-Gate Human-in-the-Loop Director Approval Pipeline (zero blind overnight renders), exact CCU cost per gate, licensing safety checklist, and the creative brief decision menu for Shot #1 (*20-Million-Person Futuristic Megacity*). |
| **[06-pro-realism-secrets-gap-audit.md](06-pro-realism-secrets-gap-audit.md)** | Top-0.1% photorealism gap audit: focal storytelling anchor, cloud gobo shadows & negative fill, Light/Shadow Linking, 5th-panel False-Color exposure auditing, world-space macro grime, edge lens softness, 2.5D fog cards, and automated breakdown wipe assembly. |
| **[07-invisible-transitions.md](07-invisible-transitions.md)** | **Idea, parked until Shot 01 ships (2026-12-26):** one-shot transitions where thousands of specks become something else unnoticed (sand → birds → stars). Why it works in pixels, 7 rules for a hidden switch, a 12 s shot plan, Blender vs. AI start/end frames, and the pass/fail test. |
| **[08-shot01-v4-postmortem-and-v5-standards.md](08-shot01-v4-postmortem-and-v5-standards.md)** | **Shot 01 V4 Shipped Post-Mortem & V5 Standards (2026-12-27):** Exact repeatable 4K pipeline (`~33.8 CCU` on `L4`), 2.35× zero-quality-loss Cycles OptiX turbo settings (`155s/f`), Colab HTTP-429 & GPU hierarchy lessons, A24 2-line minimal breakdown spec, zero-static 64-bit zero-phase FFT IMAX audio mastering, and **mandatory V5 perfection rules** (CAD-crisp 8K hard-surface hero megastructures instead of scaled AI meshes + compact fractal-eroded billowing clouds). |
| **[`colab/blender_cinema_studio.ipynb`](../../colab/blender_cinema_studio.ipynb)** & **[`colab/cinema_render_driver.py`](../../colab/cinema_render_driver.py)** | **Permanent reusable Google Colab L4 / G4 (96 GB) Studio:** Drive-cached Blender 5.2 LTS / 5.3 + OptiX kernel persistence, 5-panel lookdev contact sheets (with False Color!), checkpointed Dual-EXR hero renders, automated breakdown wipe assembler, and `runtime.unassign()` zero-idle-burn teardown. |

---

## License & Commercial Safety Red Flags (Quick Reference)
Before downloading or enabling any tool in a commercial project, check these verified landmines from our research pass:
- **SAFE (Commercial / CC0 / MIT):** Blender (GPL), **Fab Quixel Megascans** (permanently Free since Nov 5, 2026, cross-engine Fab Standard), **Poly Haven** (CC0), **ambientCG** (CC0), **JangaFX Free VDBs** (CC0), **Microsoft TRELLIS.2** (MIT), **FLUX.1 [schnell] / FLUX.2 Klein** (Apache 2.0), **Depth Anything V2 / Marigold** (Apache 2.0/MIT), **Freesound CC0**, **ElevenLabs SFX v2/v3** (paid commercial), **KitBash3D perpetual** (incl. free *Mission to Minerva*).
- **TRAPS / AVOID FOR COMMERCIAL RELEASES:**
  - **Tencent Hunyuan3D 2.0/2.1:** License **explicitly excludes EU, UK, and South Korea** + 1M MAU cap.
  - **Ubisoft CHORD:** Research / **non-commercial only**.
  - **MMAudio (`large_44k_v2`):** Weights are **`CC BY-NC 4.0` (non-commercial only)** — scratch/R&D tracks only.
  - **Disney Cloud VDB Dataset:** **`CC BY-SA 3.0`** (ShareAlike copyleft — use JangaFX CC0 or Pixel Lab commercial packs instead).
  - **FLUX.1 [dev]:** Non-commercial license — use `FLUX.1 [schnell]` / `FLUX.2 Klein` / `FLUX.2 Pro` or Nano Banana instead.
