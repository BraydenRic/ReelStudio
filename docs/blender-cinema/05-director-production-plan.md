# 05 — Director-Approved Production Plan & Shot #1 Blueprint (Zero Blind Overnight Renders)

**Created:** 2026-12-25  
**Standing Owner Rule:** No long-running Colab GPU renders, no mass batches, and no unattended final generations until the owner (Director) explicitly reviews and signs off on every upstream creative gate.

---

## 1. The 6-Gate Human-in-the-Loop Director Pipeline

Every high-craft Blender cinema short moves strictly through **6 explicit Go/No-Go gates**. You have full creative veto and steering at every step while burning **< 2 CCU total** before locking the overnight hero render.

```text
[Gate 0: Brief & Look] ──(Director OK)──▶ [Gate 1: Kit & OSM Skeleton] ──(Director OK)──▶ [Gate 2: Clay Framing & Camera]
                                                                                                      │ (Director OK)
[Gate 5: Overnight G4 EXR + 7-Stage Breakdown] ◀──(Director OK)── [Gate 4: Motion Playblast] ◀──(Director OK)── [Gate 3: Hero 1-Frame Lookdev Loop]
```

| Gate | What Gets Built & Shown to You | GPU Used & Est. CCU | Your Exact Director Decision |
| :--- | :--- | :--- | :--- |
| **Gate 0 — Shot Brief & Visual Direction** | Lock 1-page `shot_brief.md`: city vibe/era, lighting mood, camera move, lens focal length (`50–135mm`), primary framing (`9:16` vs `2.39:1` or dual), and the **2–3 "secret cheats"** we'll highlight in the viral breakdown. Show 2–3 reference stills/moodboard cues. | **0 CCU** (laptop only) | *"Yes, this is the exact movie shot I want to build."* |
| **Gate 1 — Asset Kit, OSM Skeleton & Shader Turntables** | Pull real OSM city footprint (`OSMnx 2.x`), verify CC0/Fab/KitBash3D/TRELLIS.2 asset catalog (`assets_catalog.json`), and render **1 turntable still** each of: (a) Parallax Interior Window Shader, (b) Wet Asphalt/Weathering Shader, (c) VDB Cloud Layer. | **Colab L4** (~0.1–0.3 CCU, ~3 min) | *"Materials & window depth look real—no plastic CG."* |
| **Gate 2 — Grey Clay Blocking & Camera Framing** | Assemble the 4-Depth-Band city geometry onto the OSM skeleton (untextured neutral grey clay + sun). Render **4 keyframe clay stills** (`f001`, `f080`, `f160`, `f240`) + top-down layout map. | **Colab L4** (~0.1–0.2 CCU, ~2 min) | *"Even in grey clay, the silhouette & 20M-person scale feel massive."* **(If not, fix geometry/lens here—never try to texture a weak composition!)** |
| **Gate 3 — Hero 1-Frame Visual Lookdev Loop** | Turn on all shaders, parallax windows, lighting, VDB clouds, traffic curves, and linear film compositing (halation, mist, AgX/ACES 2.0, 35mm grain). Render **4-panel diagnostic contact sheet** (`Hero 1-Frame`, `Top-Down`, `Mist`, `100% Foreground Crop`). Iterate 4–8 rapid rounds fixing CGI tells together. | **Colab L4** (~0.5–1.5 CCU total across iterations) | *"This single still frame looks indistinguishable from a feature film screenshot."* |
| **Gate 4 — Low-Res 240-Frame Motion Playblast + Audio Scratch** | Render all `240 frames @ 24fps` at low res (`540×960` / `960×400`, 32 spp, ~2–4 min on L4/G4) + rough 5-stem sound design scratch track. Check camera inertia, traffic speed, cloud drift, motion blur, and temporal flicker on a 10-frame full-res crop! | **Colab L4 or G4** (~0.5–1.5 CCU, ~4 min) | *"Camera weight, traffic speed, motion blur, and audio timing feel cinematic—no flickering."* |
| **Gate 5 — Overnight G4 Dual-EXR Hero Render + Free 7-Stage Breakdown** | **ONLY AFTER GATES 0–4 SIGN-OFF:** Run checkpointed overnight **Colab G4 (96 GB)** render of `240 frames`: Dual-EXR (`16-bit DWAA` Beauty/AOVs + `32-bit ZIP` Data/Crypto) + automatic 3-pass technical capture (`Quad Wireframe`, `Technical Clay`, `Untextured Light`) + composite + `-14 LUFS` 5-stem audio master. | **Colab G4** (**~12–36 CCU**, ~1–3 hrs overnight, auto-teardown guaranteed) | Final review of Clean Cinema Cut + Layer-Stack Breakdown + Diagonal Wipe + Stills Carousel! |

> **Total Pre-Commit Cost (Gates 0–4): ~1.5–3.5 CCU** (out of ~2,700 CCU available). You NEVER gamble an overnight render on an unproven frame.

---

## 2. Infrastructure Prep Needed Once (Before Gate 1)

Zero creative guesswork — just 3 clean one-time upgrades to our existing `colab-offload` + repo workspace:
1. **Upgrade Colab Blender Runner to `Blender 5.2 LTS`** (with persistent `~/.cache/cycles/kernels` cache + verified `bpy.app.version >= (5, 0, 0)` compositor support + `use_placeholder = False` integrity-checked resume). Keep `4.5.5` fallback intact per owner standing rule.
2. **Create a dedicated project workspace folder** (e.g., `cinema/` or `blender-cinema/` — with `assets_catalog.json` git-tracked, heavy `.blend`/EXR/VDB assets git-ignored and synced to Drive/GCS so the public repo stays lightweight and clean!).
3. **Assemble our Starter Legally-Clean City Kit:**
   - **Poly Haven + ambientCG** automated CC0 downloader (HDRIs, concrete, wet asphalt, metal, grime).
   - **JangaFX Free CC0 VDBs** (steam vents, fog, clouds).
   - **Fab Quixel Megascans** (free commercial foreground street/concrete/decal packs) + **KitBash3D *Mission to Minerva*** ($0 free sci-fi kit) + optional 1–2 `TRELLIS.2` (MIT) distant arcology silhouettes.
   - **Reusable Core `.blend` Modules:** `parallax_interior_gpu.blend` (pure-GPU 4×4 EXR room atlas shader + custom sci-fi room baker), `wet_asphalt_weathering.blend`, `spline_traffic_geonodes.blend`, `film_comp_halation_agx.blend`, and `auto_breakdown_passes.py`.

---

## 3. Creative Brief Decision Menu for Shot #1 (*20-Million-Person Futuristic Megacity*)

Before touching a single script or GPU credit, pick your creative direction across these **5 Director Decisions** (Gate 0):

### Decision 1 — City Aesthetic & Lighting Mood
- **A. Misty Rain-Slicked Dusk (*Blade Runner 2049* / Neo-Tokyo):** Wet neon reflections on dark rooftops, towering brutalist arcologies sliced by amber/teal fog decks, thousands of warm/cool parallax windows, subtle anamorphic flares. *(Highest viral contrast for Layer-Stack reveals because toggling Lights + Volumetrics creates an insane transformation!)*
- **B. Golden-Hour Monumental Megacity (*Dune* × *Coruscant*):** Massive sunlit hazy bronze/sandstone/titanium mega-towers, blinding crepuscular god-rays cutting between km-wide canyons, giant slow-moving cargo vessels, dense low smog. *(Ultra-photoreal in Blender 5.0+ Multiple-Scattering Nishita Sky!)*
- **C. Crisp Daylight Solarpunk / Year-2500 Arcology (*Elysium* / Syd Mead):** Vivid cerulean sky, sculpted sunlit OpenVDB cumulus clouds piercing terraced white-titanium & vertical-garden megastructures, reflective glass transit ribbons. *(Directly aligns with `@the.same.street` / `@near.unreal`'s proven daylight viral DNA!)*

### Decision 2 — Hero Camera Shot (10–12 Seconds @ 24fps)
- **A. The Rooftop Reveal (Helicopter Rise):** Starts tight behind a gritty Band-1 wet rooftop parapet + steaming HVAC vent + lone 1.75m human silhouette → rises smoothly over the ledge to unveil an endless 20km ocean of cloud-piercing skyscrapers and 40,000 moving traffic streaks (`50mm–85mm`). *(Best scale shock!)*
- **B. The "Powers of Ten" Pull-Back:** Starts inches from a single glowing rain-streaked apartment window → pulls straight back through a 400-window tower facade → punches out through a cloud deck revealing a colossal megastructure (`35mm–50mm`). *(Insane retention hook!)*
- **C. Telephoto Canyon Flythrough:** Slow, heavy `85mm–100mm` helicopter glide threading between monumental skyline towers while a foreground craft whips past with real 180° motion blur and Doppler sound. *(Most "IMAX trailer" feel!)*

### Decision 3 — Primary Aspect Ratio & Delivery Target
- **A. Native `9:16` Vertical Master (`1440×2560`, 24fps):** Composed specifically for monumental vertical height (best discovery on IG Reels, TikTok, YT Shorts).
- **B. Cinema `2.39:1` Widescreen Master (`3840×1600`, 24fps):** Pure theatrical IMAX/A24 flex (works great for YouTube, X, and occasional `5120×1080` IG pattern-break reels, though harder on YT Shorts).
- **C. Dual-Camera Open-Gate Workflow:** Build the 3D scene once, lock both a dedicated **9:16 Vertical Cinema Camera** AND a **2.39:1 Widescreen Camera** so one scene yields both vertical viral breakdowns AND a widescreen YouTube flagship cut!

### Decision 4 — Which Breakdown Formats We Target From Shot #1
- **Clean Cinema Cut** (10s pure soundscape, zero text)
- **Progressive Layer-Stack Drop** (`Grid → Clay → Greebles → Shaders → Parallax Windows → Clouds → Traffic → Film Grade`)
- **Live Diagonal VFX Wipe** (animated pass peel across the moving shot)
- **"How I Faked a 20M-Person City" Craft Mini-Doc** (35–50s dry VO revealing the 4-vert parallax windows, 1-cloud-deck scale trick, and 1-curve traffic rig)
- **6–8 Slide `4:5` Pass & Node Carousel** (TikTok Photo Mode + IG Carousel)

### Decision 5 — Channel Home
- **A. Brand-new flagship high-craft studio account** (clean, curated `3:4` A24-style portfolio grid across IG + TikTok + YouTube, zero legacy baggage — safest under Meta's standalone-account rules!).
- **B. Repurpose the paused `@feral.footwork` slot** (remember Dec 16 Meta anti-hijack rule: never bulk-delete/suddenly rebrand if pivoting an old account — a clean brand-new flagship account is strongly recommended for a long-term high-craft brand!).

---

## 4. Recommended Immediate Next Step (Zero GPU Spend)

Reply with your picks on **Decisions 1–5** (or remix them however you want!). Once locked, we will write `shot_01_brief.md` + `shot_manifest.json` together and execute **Gate 1 (Starter Kit + Parallax Window Shader Turntable on L4, ~0.2 CCU)** so you can judge real shader quality with your own eyes before building a single tower.
