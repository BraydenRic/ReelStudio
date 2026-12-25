# 05 — Director-Approved Production Plan & Shot #1 Blueprint (Audited 10/10 Edition)

**Created:** 2026-12-25 | **Audited & Hardened:** 2026-12-25 (incorporating Opus 5.6 `xhigh` empirical audit)  
**Standing Owner Rules:**
1. **Zero blind overnight renders:** No long-running Colab GPU renders until every upstream gate is visually reviewed and locked.
2. **Preferred Agent Tier:** Default to **Claude Opus 5.6 on `xhigh`** for heavy Blender architecture, lookdev critique, and reviews (unless hitting usage limits).
3. **Strict Off-Peak GPU Tier Guard (Enforced in Colab Cell 1):**
   - **Gate 0C (Grey-box animatics):** Run **locally on this laptop's RTX 3070 (8 GB) at `0.00 CCU`**!
   - **Gates 1–4 (Lookdev / Contact Sheets / Playblasts):** Require **Colab L4 (24 GB OptiX)** or **G4 (96 GB)** — refuse peak-hour T4/CPU/non-RT fallbacks unless explicitly overridden.
   - **Gate 5 (Overnight Dual-EXR Hero):** Strictly require **Colab G4 (96 GB RTX PRO 6000 Blackwell, `>=80 GB VRAM`)** — if peak hours hand out anything weaker, **abort in 1 second and immediately call `runtime.unassign()` (`0.00 CCU` burned)**. Run Gate 5 during off-peak overnight hours.

---

## 1. The Upgraded Director Approval Pipeline (Gates 0A–0C → 1–5)

Show **at most 3 concrete options per decision**, always provide a phone-friendly **static visual review page** (previous vs. current + real film reference side-by-side + phone-size thumbnail), and **always judge motion as video, never from stills**.

| Gate | What Gets Built & Shown to You | Compute & Est. CCU | Your Exact Director Decision |
| :--- | :--- | :--- | :--- |
| **Gate 0A — Real Film/Photo Look Lock** | Curate **12 real photographs / theatrical film frames** (*Blade Runner 2049*, *Dune*, real aerial Tokyo/Hong Kong dusk). You pick 3, reject 3, and lock **1 single North-Star reference frame** for black level, haze falloff, highlight roll-off, and saturation. | **0 CCU** (Orca inline visual board) | *"Match THIS exact photographic lighting & black level."* |
| **Gate 0B — AI Concept Mood Board** | Generate **3–6 Nano Banana concept frames** of the *same* composition under different lighting/moods, displayed inline in Orca chat (**explicitly labelled "mood only, not a 3D geometry promise"**). Zero Blender demos yet! | **0 CCU** (Nano Banana + Orca visual lookbook) | *"Lock mood/palette + focal silhouette."* |
| **Gate 0C — 3 Grey-Box Camera Animatics** | Render **3 short grey-box camera animatics** (10s @ 24fps, pure primitive blocks + focal tower + 1 human figure + moving cloud shadow + rough scratch audio) **locally on the laptop RTX 3070**. Judge pacing, scale shift, and 10-second narrative arc (*beginning → turn → reveal*) as real video **before buying kits or building towers!** | **0 CCU** (Laptop RTX 3070!) | *"Animatic #X feels huge and cinematic even in grey boxes—build THIS shot."* |
| **Gate 1 — Asset Intake & Shader Turntables** | Run every selected asset through the intake script (metric scale, origin, PBR, license). Render **1 turntable still** each of hero rooftop scans, 12–20 approved towers, and a **3-angle test of 1 Parallax Interior Window** (dead-on, 45° left, 45° up — proving straight walls!). | **Local RTX 3070 or Colab L4** (~0.1–0.3 CCU) | *"Materials, parallax depth & scale match across kits."* |
| **Gate 2 — Fog-Free Clay Keyframes** | Assemble ONLY what the locked camera frustum sees (4 zones: hand-directed 0–100m rooftop, 12–20 OSM-placed towers, ~30 LOD instanced sprawl, 8km+ silhouette cards). Render **4 neutral-lit fog-free clay stills** (`f001, f080, f160, f240`) + phone-size squint thumbnail. | **Local RTX 3070 or Colab L4** (~0.1–0.2 CCU) | *"Even as a phone thumbnail in grey clay, focal point & 20M scale hit in 0.5s."* |
| **Gate 3 — 5-Panel Lookdev Contact Sheet (Shared Film Comp)** | Turn on Light Groups (`sun`, `sky`, `windows`, `signs`, `traffic`), shaders, VDB clouds, and the **EXACT same restrained film finishing compositor** used in Gate 5. Render **5-Panel Sheet** (Hero Beauty, False-Color Exposure from same EXR, Mist, Fog-Free Top-Down, True 1:1 100% Crop) beside your **Gate 0A real film reference**. Archive every round (`V01 → V12`) automatically! | **Colab L4** (~0.5–1.5 CCU total) | *"Black level, haze falloff, highlight rolloff, and foreground craft match our real film reference."* |
| **Gate 4 — Motion Playblast + 100% Window Flicker Test + Approval Lock** | Render versioned 50% BT.709 playblast (240f) + **real 10-frame 100% full-res crop of the worst distant window grid** (`--flicker-frames 10`) + 5-stem scratch audio. Upon approval, write a **Gate 5 SHA256 Approval Lock** hashing `.blend`, manifest, driver & settings! | **Colab L4** (~0.5–1.5 CCU) | *"Motion, audio, and 100% window crop are rock-solid with zero flicker—LOCK Gate 5!"* |
| **Gate 5 — Overnight G4 Dual-EXR + Causal Breakdowns** | **ONLY AFTER APPROVAL LOCK + G4 (96 GB) GUARD PASS:** Check `df` (~38–60 GB needed), render 240f frame-by-frame with fail-loud EXR channel validation + atomic `done/frame_####.done` receipts + fog-free Quad Wireframe, AO Clay, True No-Fog & `--mode finish` BT.709 Master. Verify Drive checksums → `drive.flush_and_unmount()` → `runtime.unassign()`! | **Colab G4 96 GB (Off-Peak)** (~15–36 CCU, ~1–3 hrs) | Final review of 3 launch cuts: Clean Cinema Cut, Causal Breakdown Wipe (4.5s final hold!), and "Secret Trick / 20M Math" Explainer! |

---

## 2. Recommended Shot #1 Lock (Zero Scope Creep)

Per both our research and Opus 5.6's independent audit, **keep Shot #1 razor-focused** (save 4K Scope, dual aspect ratios, Gaussian splats, and SeedVR2 upscaling for P2 after Shot #1 ships!):
- **Look & Time of Day:** **Misty Rain-Slicked Dusk** (hides deep horizon geometry honestly, maximizes dramatic Light Group & cloud-deck causal reveals, one unified exposure in real physical units).
- **Composition & Format:** **Native `9:16` Vertical (`1440×2560`, 24fps, 180° shutter)** — slow **Rooftop Reveal** rising past **1 hand-directed wet Band-1 rooftop + 1 scanned/filmed human silhouette** → **1 colossal landmark tower** → **1 moving cloud shadow/deck event** across a 10-second narrative arc (*beginning → cloud clears → landmark reveal*).
- **First 3 Releases Only:** (1) Clean 10s Cinema Shot, (2) Causal Breakdown Wipe (*"Everything past this rooftop is 30 buildings"*, 4.5s final hold), (3) 35–45s Craft Explainer proving the **20M population math + 4-vert parallax windows** honestly!
- **Channel Home:** Clean brand-new flagship studio account across IG (`3:4` grid) + TikTok + YouTube (never bulk-wipe/suddenly rebrand an existing Meta account).

---

## 3. Immediate Next Step (0.00 CCU)

Start **Gate 0A + 0B** right in Orca chat:
1. Lock 1 real photographic / theatrical film reference (Gate 0A).
2. Generate 3–6 Nano Banana mood-board stills of the same rooftop-reveal composition displayed inline in Orca chat so you pick visually in seconds without rendering Blender demos (Gate 0B).
3. Render 3 grey-box camera animatics locally on the laptop RTX 3070 (`0 CCU`) before building or buying a single tower (Gate 0C).
