# 02 — Optimal Assets, Pure-GPU Shaders, Real City Skeletons, AI-to-3D & Agentic Architecture

**Last Verified:** 2026-12-25  
**Core Rule:** Stop asking AI agents to code cities out of `bmesh` cubes. Build a **curated, metric-normalized asset + pure-GPU shader library** assembled declaratively onto real-world city footprints.

---

## 1. Verified 2025–2026 Asset Ecosystems (Headless Linux / Blender CLI)

| Ecosystem | Megacity Role | 2025–2026 Pricing | License & Commercial Safety | Headless Linux / Colab Fit |
| :--- | :--- | :--- | :--- | :--- |
| **[Fab — Quixel Megascans](https://www.fab.com/)** | ~23,000 photoscanned road asphalt, concrete, grime decals, rubble, vegetation | **Permanently FREE again as of Nov 5, 2026!** *(Reversed the Jan 2025 paywall with full refunds).* | **Fab Standard License:** Commercial cross-engine (Blender/Maya/Unity/UE — zero lock-in). Explicitly permits AI training. No raw asset resale. | **Good (manual web pull once):** No Linux Epic Launcher; download glTF/FBX + textures via web to NAS/Drive, then auto-wire PBR via `bpy`. |
| **[Poly Haven](https://polyhaven.com/)** | 8K–16K EXR sky/city HDRIs, calibrated concrete/asphalt/metal PBRs, CC0 industrial props | **100% Free** (open REST API, zero key needed). | **CC0 (Public Domain)** — unrestricted commercial use. | **10/10 Gold Standard:** Native `.blend` & `.exr` pull directly via `https://api.polyhaven.com/files/{id}` in headless Python. |
| **[ambientCG](https://ambientcg.com/)** | Huge tileable 4K–8K PBR surfaces, wet/grime decals, HDRIs | **100% Free** (REST API v3, zero key needed). | **CC0 (Public Domain)** — unrestricted commercial use. | **10/10 Gold Standard:** Direct 4K/8K ZIP & OpenUSD URLs via `https://ambientcg.com/api/v3/assets`. |
| **[KitBash3D](https://kitbash3d.com/)** | Flagship sci-fi towers, brutalist arcologies (*Neo Tokyo* ~$199, *Utopia* ~$145, *Cyber Streets* ~$95, ***Mission to Minerva* = $0 FREE**) | Perpetual single kits ($0–$199); Cargo sub (Teams ~$79/seat/mo). | Commercial-safe in Larger Work; **sub caveat:** cannot start new projects if Cargo lapses. | **Use perpetual `.zip` kits ONLY on Linux** (Cargo app is Win/macOS only). Download `Blender + Cycles` zip once and link via `bpy.data.libraries.load()`. |
| **[BigMediumSmall](https://www.bigmediumsmall.com/)** | Film-grade kitbashing (*Cyberpunk*, *Industrial*, *Modelshop Greebles*) | Perpetual: Freelance ~$250, Indie Studio ~$999. | Commercial EULA by seat tier; no raw redistribution. | **9/10:** Native Cycles `.blend` packs with zero DRM launcher; unpack to Linux storage & link cleanly. |
| **[Ian Hubert Patreon](https://www.patreon.com/IanHubert)** | Gritty cyberpunk *Dynamo Dream* greebles, photo-projected buildings, steam/crowd footage, robots | **$7/mo** (*Machine Shop* asset drops). | Permissive personal & commercial use (no raw redistribution). | **9/10:** Pure `.blend` files & image/video textures with zero add-on lock-in. |
| **[Blendkit (ex-BlenderKit)](https://www.blendkit.com/)** | Searchable Blender models, procedural mats, vehicles, HDRIs | Free tier; Full ~$4–$10/mo (≤5 people, ≤$100k rev). | Mixed CC0 & Royalty-Free — audit license tag per asset. | **Moderate:** Needs local Go/Python daemon (`BlenderKit/headless-blender-container`). |
| **[Sketchfab](https://sketchfab.com/)** | Legacy photogrammetry / indie models (Store retired into Fab) | Free creator downloads remain. | **Audit carefully** (filter strictly `CC0` / `CC-BY 4.0`, never `NC`/`ND`). | Prefer Poly Haven + ambientCG + Fab Megascans for automated pipelines. |

### Zero-Auth Headless Asset Fetchers (Poly Haven & ambientCG)
```python
import requests

HEADERS = {"User-Agent": "ReelStudioMegacity/1.0"}

def fetch_polyhaven_hdri(asset_id="night_bridge", res="8k", out="sky.exr"):
    files = requests.get(f"https://api.polyhaven.com/files/{asset_id}", headers=HEADERS, timeout=30).json()
    url = files["hdri"][res]["exr"]["url"]
    with open(out, "wb") as f:
        f.write(requests.get(url, headers=HEADERS, timeout=120).content)

def fetch_ambientcg_pbr(query="Asphalt", res="4K"):
    r = requests.get(
        f"https://ambientcg.com/api/v3/assets?type=Material&q={query}&limit=5",
        headers=HEADERS, timeout=30
    ).json()
    for asset in r.get("assets", []):
        for opt in asset.get("downloadOptions", []):
            if opt.get("fileFormat") == "zip" and opt.get("resolution") == res:
                return asset["id"], opt["downloadUrl"]
```

---

## 2. Zone-Based City Construction & Real-World Street Skeletons (`OSMnx 2.x`)

**Critical Scale & Architecture Reality Check (Audited 2026-12-25):**
- **The 20M-Person Area Math:** A `1.36 × 1.33 km` Shinjuku box (~1.8 km²) cannot honestly house 20 million people (~1,300 km² at 15,000/km², or ~17 km² even at Kowloon Walled City density). Viewers *will* check the math! Design the shot to **embrace real density & visible horizon sprawl** (and show the real population math honestly on screen—e.g. stacked multi-tier vertical arcologies extending to the horizon!).
- **OSM Is Street Density, NOT Architecture:** Extruded OSM footprints look like flat boxes, and fixed-footprint kitbash towers don't neatly fit irregular parcels. Build **ONLY what the locked camera frustum sees**, using a strict 4-zone architecture:

| Zone | Distance | Construction Strategy |
| :--- | :--- | :--- |
| **Zone 1: Foreground Hero** | `0–100 m` | **One hand-directed hero rooftop** from Fab Megascans + vetted kits — **zero blind procedural layout**. Spend ~50% of total asset effort here; use a real scanned/filmed person rather than a generic CG figure. |
| **Zone 2: Midground Core** | `100 m–2 km` | **12–20 approved hero towers** placed onto OSM street parcels matched by footprint size & orientation (`OSMnx` drives organic street angles & clustering density, NOT raw box extrusion). |
| **Zone 3: Deep Sprawl** | `2–8 km` | **~30 low-poly LOD variants** of those towers, instanced via Geometry Nodes. |
| **Zone 4: Horizon** | `8 km+` | **Silhouette cards / matte painting** fading into haze (zero wasted geometry). |

- **Mandatory Asset Intake & Compilation Rule:** Vendors mix scales, origins, and texel densities. Every kit/scan passes **one intake script** (normalized metric scale, bottom-center origin `Z=0`, clean PBR materials, license tag, and a director-approved turntable) before entering `assets_catalog.json`. Compile shots via `shot_manifest.json → build_shot.py → .blend + validation report` (failing loudly on missing textures, floating meshes, or VRAM spikes).
- **Use Your Laptop's RTX 3070 (8 GB) for Local Blocking (0 CCU!):** WSL on this laptop has an **RTX 3070 (8 GB)** (verified running Blender 5.2.6 CUDA; watch WSL's 7.8 GB system RAM ceiling—keep full-pass 1440p on Colab, use the 3070 for **Gate 0C grey-box animatics** and fast clay blocking!).

### Headless `OSMnx 2.x` Street & Density Skeleton Script

```python
import osmnx as ox
import numpy as np

# Shinjuku Tokyo (west, south, east, north)
# Alternatives: Kowloon HK (114.165, 22.300, 114.178, 22.315) | Lower Manhattan (-74.016, 40.702, -74.002, 40.714)
bbox = (139.690, 35.685, 139.705, 35.697)

blds = ox.features.features_from_bbox(bbox=bbox, tags={"building": True})
blds = blds[blds.geometry.type.isin(["Polygon", "MultiPolygon"])].copy()
roads = ox.graph_from_bbox(bbox=bbox, network_type="drive")

# Project to metric UTM (1 Blender Unit = 1 meter)
blds_m = ox.projection.project_gdf(blds)
roads_edges = ox.projection.project_gdf(ox.graph_to_gdfs(roads, nodes=False))

def parse_height(row):
    h = row.get("height")
    if isinstance(h, str):
        try: return float(h.replace("m", "").strip())
        except ValueError: pass
    lvls = row.get("building:levels")
    if isinstance(lvls, str):
        try: return float(lvls) * 3.6
        except ValueError: pass
    return float(np.clip(np.random.lognormal(mean=3.1, sigma=0.75), 12.0, 260.0))

blds_m["est_height_m"] = blds_m.apply(parse_height, axis=1) * 2.2  # Sci-fi verticality multiplier
blds_m["area_m2"] = blds_m.geometry.area
blds_m["zone"] = np.where(blds_m["area_m2"] > 1800, "megatower",
                 np.where(blds_m["est_height_m"] > 80, "highrise", "midrise_alley"))

# CRITICAL: Center around (0,0) to prevent float32 precision jitter in Cycles!
minx, miny, maxx, maxy = blds_m.total_bounds
ox_c, oy_c = (minx + maxx) * 0.5, (miny + maxy) * 0.5
blds_m["geometry"] = blds_m.translate(xoff=-ox_c, yoff=-oy_c)
roads_edges["geometry"] = roads_edges.translate(xoff=-ox_c, yoff=-oy_c)

blds_m[["est_height_m", "area_m2", "zone", "geometry"]].to_file("shinjuku_footprints.geojson", driver="GeoJSON")
roads_edges[["highway", "lanes", "geometry"]].to_file("shinjuku_roads.geojson", driver="GeoJSON")
```

---

## 3. OpenVDB Cloud, Fog & Steam Libraries

- **[JangaFX EmberGen Free VDBs](https://jangafx.com/software/embergen/download/free-vdb-animations/):** **CC0 (Public Domain), Free.** Animated steam vents, ground fog, plumes, static clouds — **best legally clean source** for street-level steam and commercial projects.
- **[The Pixel Lab VDB Libraries](https://www.thepixellab.net/):** Commercial royalty-free (~$59+/pack, free samplers). Production cumulus/storm decks verified for Cycles.
- **[Disney Cloud Data Set](https://www.disneyanimation.com/resources/clouds/):** Free hero Hyperion clouds — **WARNING: `CC BY-SA 3.0` (ShareAlike copyleft)**; use for R&D/tests only, not proprietary commercial work.

**3-Layer Cycles Volume Architecture (Blender 5.0+ Null-Scattering):**
1. **Bounded Global Haze Cube** (never unbounded World Volume!): `Density = 0.0004–0.0025`, height-attenuated by `Object Z`. *(Audit correction 2026-12-25: do **NOT** gate haze density by `Is Camera Ray` by default—that breaks physical consistency between reflections, lighting attenuation, and fog; only restrict rays if volumetric noise truly forces it!)*
2. **Mid/High Cloud Deck (OpenVDBs):** Immediately set **`OpenVDB Precision = Half`** and **`Clipping = 0.001`** (cuts VRAM ~50% with zero visual loss); set `Anisotropy = 0.35–0.65` for Mie sunlight silver linings; `Volume Bounces = 2–4`.
3. **Street Steam & Exhaust Plumes:** Instance JangaFX CC0 VDB sequences near vents/rooftops via Geometry Nodes.

---

## 4. Photoreal Pure-GPU Shaders (Zero OSL Tax!)

### Why Never Enable Shader-Wide OSL on Cycles OptiX GPU
Enabling shader-wide OSL (`shading_system = 'OSL'`) on OptiX incurs **up to ~50% global render-time overhead** (especially in volumetric scenes), breaks `trace()` ray queries (AO/bevel), and forces static texture strings. **Build 100% pure SVM Shader Node Groups** for all city materials (note: Blender 4.5+ *OSL Custom Cameras* run separately without this shader tax).

### A. Parallax Interior Mapping (Fake 3D Rooms Inside 4-Vert Flat Windows — Pure GPU)

Replaces flat glowing window stickers with genuine 3D shifting room depth using closed-form analytical ray-box intersection in pure `Math` / `Vector Math` nodes:

1. **Grid Tiling & Per-Window Seed:**
   - Multiply `UV` by `(Columns, Rows, 1)` (e.g., `12 × 40` floors).
   - `Floor(UV)` + `INSTANCER` random attribute → `4D White Noise`:
     - `R, G` → pick tile `(tile_x, tile_y)` from a `4×4` (16-room) perspective atlas.
     - `B` → room on/off switch (`Greater Than 0.42` → ~42–60% dark rooms; multiply unlit rooms by `0.03` vs lit `3.0–8.0`).
     - `Value` → Kelvin color temperature variation (`2700K–6500K`).
   - `Fraction(UV)` → centered front-face origin $P = (2u - 1,\; 2v - 1,\; 0)$.
2. **Tangent-Space Inward Ray (OptiX Zero-Safe Guard — Audited 2026-12-25):**
   - Transform `Geometry → Incoming` from World to Tangent space ($T = \text{Tangent}$, $N = \text{Normal}$, $B = \text{Cross}(N, T)$), negate into room ($D = -V_{\text{tan}}$).
   - **CRITICAL Divide-by-Zero Guard:** Do **NOT** use `D + sign(D) * 1e-5` because `sign(0) == 0`, which still divides by zero at exact perpendicular angles! Instead compute `s = 1.0 if D_i >= 0.0 else -1.0` (in Blender nodes: `Greater Than or Equal(D_i, 0) * 2 - 1`) and enforce $D'_i = s \cdot \max(|D_i|,\; 10^{-5})$.
3. **Analytical Slab Intersection (Normalized Cube Room $X,Y \in [-1, 1],\; Z \in [-d, 0]$):**
   $$t_x = \frac{s_x - P_x}{D'_x}, \quad t_y = \frac{s_y - P_y}{D'_y}, \quad t_z = \frac{-d - P_z}{D'_z}$$
   $$t = \min(t_x,\; \min(t_y,\; t_z)), \qquad H = P + t \cdot D'$$
4. **True Perspective Atlas Projection (`Extension = Clip` — Audited 2026-12-25):**
   - Normalize depth $z_{\text{norm}} = \text{clamp}(-H_z / d,\; 0,\; 1)$.
   - **CRITICAL Perspective Law (No Bent Walls!):** Linear mixing `mix(1.0, 0.5, z)` bends straight side walls! For a room baked with a `90° FOV` camera placed at distance $z_0$ in front of the window plane (e.g., for a $2\times 2\times 2$ cubic room with camera 1 unit in front of the front face, back wall spans $\frac{1}{1+2} = 0.333$ of the frame; for a camera placed at $z_0$ units ahead of a depth-$d$ box):
     $$k = \frac{z_0}{z_0 + (-H_z)} \quad \Big(\text{for } z_0 = 1.0,\; d = 2.0:\; k = \frac{1}{1 + (-H_z)} \in \big[\tfrac{1}{3},\; 1\big]\Big)$$
   - Local tile UV: $\text{uv}_{\text{room}} = 0.5 + 0.5 \cdot k \cdot (H_x, H_y)$, then offset into the `4×4` atlas: $\text{uv}_{\text{atlas}} = (\text{uv}_{\text{room}} + (\text{tile}_x, \text{tile}_y)) / 4.0$.
   - **Mandatory Verification Test:** Always test 1 parallax window from **3 angles** (dead-on, 45° left, 45° steep up) at Gate 1 to confirm straight interior wall corners!
5. **Glass Layering (Mandatory):**
   - Mix interior `Emission` + subtle `Diffuse` with a glossy exterior glass `Principled BSDF` (`Roughness = 0.04–0.14` modulated by grime streaks, thin mullion border mask) using **`Fresnel (IOR = 1.52)`** so windows reflect neighboring towers while revealing 3D interiors inside.
- **Sourcing Sci-Fi Room Atlases:** Use **[wParallax](https://wparallax.com/) GPU KPACKs** (skip their OSL script; free demo KPACK available) OR **self-bake a custom `4096×4096` 16-room EXR sci-fi atlas** in headless Blender (16 miniature `2m×2m×2m` cyber-offices/server bays/hydroponics rendered with a `90° FOV` `18mm` camera on a `36mm` sensor, stitched via Python!).

### B. Procedural Weathering, Wet Asphalt & Per-Instance Variation (100% GPU)
- **Crevice Dirt & Edge Wear:** Prefer `Geometry → Pointiness` (free) on beveled Band 1 meshes; use `Ambient Occlusion` (`Samples = 4–8`, `Distance = 0.3–1.2m`) and `Bevel` edge mask (`1 - Dot(Bevel(Samples=4), Normal)`) selectively on Band 1–2.
- **Vertical Rain Streaks:** World-space `Geometry → Position` (flows continuously across stacked kitbash blocks!) → `Scale = (6.0, 6.0, 0.12)` + slight XY noise warp → vertical drip mask applied where `Abs(Normal.Z) < 0.35`.
- **Photoreal Wet Asphalt Puddles:**
  - `Damp_Halo = MapRange(0.38 → 0.54)` darkens porous asphalt albedo by **`~0.32×`**!
  - `Puddle_Core = MapRange(0.52 → 0.56)` pulls `Roughness` to **`0.008–0.025`**, sets `Coat Weight = Puddle_Core` (`IOR = 1.333`), and **flattens surface normals to `Geometry.Normal`** inside puddles (`Mix Vector` by `Puddle_Core`).
  - Set Cycles `Filter Glossy = 1.0–1.5` to kill neon reflection fireflies.
- **Per-Instance Variation Without Breaking Instancing:**
  - In Geometry Nodes (WITHOUT `Realize Instances`), write a 3-channel random vector via `Store Named Attribute (Domain='INSTANCE', Name='city_inst_seed')`.
  - In Cycles Shader Editor, read it via **`ShaderNodeAttribute` with `attribute_type = 'INSTANCER'`** (NOT `'GEOMETRY'`). Drives independent building tint, weathering amount, and parallax room seed across 50,000 zero-VRAM instances.

---

## 5. 2025–2026 AI-to-3D & AI PBR Texture Hybrid (Colab A100 / G4)

### 3D Generation Models
| Model | Weights / API | License & Safety | Colab Fit | Verdict for Megacities |
| :--- | :--- | :--- | :--- | :--- |
| **[Microsoft TRELLIS.2](https://github.com/microsoft/TRELLIS.2)** | Open Weights (4B **O-Voxel**) | **MIT License** (best commercial-safe open model) | ≥24 GB (flies on A100 & G4 96 GB) | **#1 Open Choice:** O-Voxel excels at open trusses, antennas, catwalks & native PBR (Albedo/Roughness/Metallic/Opacity). |
| **[Tencent Hunyuan3D 2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1)** | Open Weights (DiT + Paint) | **LEGAL TRAP:** Explicitly **excludes EU, UK, South Korea** + 1M MAU cap! | 40–96 GB | Strong PBR, but skip for globally distributed commercial work unless license clears. |
| **[Hyper3D Rodin Gen-2.5](https://hyper3d.ai/)** | Hosted API (~$0.40–$1.24/model) | Commercial | Cloud API | Cleanest commercial API quad retopo + **BANG to Parts** component splitting + 8K textures. |
| **[Tripo 3.5](https://www.tripo3d.ai/)** / **[Meshy](https://meshy.ai/)** | Hosted API (~$0.05–$0.80/asset) | Commercial | Cloud API | Tripo has best cost/volume ratio for bulk rooftop HVACs, kiosks, distant vehicles. |

### 2D Seamless 4K Facade Trim Sheets & PBR Decomposition (10× Better Than AI-3D Towers!)
1. **Generate Flat Overcast 4K Facade / Neon Signage Atlases:** **FLUX.1 [schnell] / FLUX.2 Klein 4B** (Apache 2.0, Colab) or **Nano Banana Pro / FLUX.2 Pro** (unbeatable sharp futuristic multilingual signage). Prompt strictly for *flat orthographic front elevation, even overcast diffuse lighting, zero perspective distortion*.
2. **Extract Commercial-Safe PBR Maps (Normal, Height, Roughness, Emission):**
   - **Commercial-Safe Open Stack:** **[MaterialAnything](https://github.com/3DTopia/MaterialAnything)** (CVPR 2025) + **[Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2)** (Apache 2.0/MIT) + **[Marigold](https://github.com/prs-eth/marigold)** (Apache 2.0) + **[DeepBump](https://github.com/HugoTini/DeepBump)** + **[Material Maker](https://www.materialmaker.org/)** (MIT).
   - **TRAP:** **Ubisoft CHORD** is state-of-the-art SVBRDF decomposition, **but is non-commercial / research only**!

### The Honest Film-Readiness Boundary
- **AI-3D IS Film-Ready For:** Band 2–3 distant megastructure silhouettes (re-shaded in Cycles), rooftop greeble clusters (HVACs, radomes, pipes, cranes), distant motion-blurred flying vehicles, and 2D 4K facade/billboard atlases.
- **AI-3D FAILS For:** Band 1 close-up foreground architecture & hero vehicles (`<10m` from lens — wobbly bevels, melted text, baked lighting) and metric-exact modular snapping grids. Use **Fab Megascans, KitBash3D, BigMediumSmall, or human-modeled hero `.blend` pieces** for Band 1.

---

## 6. Optimal 5-Layer Human + AI Agent Workflow (Anti-Monolithic-Script Architecture)

Never let an AI agent rewrite a giant imperative `bmesh` city script. Separate **Assets**, **Shot Intent**, **Procedural Assembly**, **Execution**, and **Visual Critique**:

1. **Layer 1 — Semantic Asset Catalog (`assets_catalog.json`):** Pre-indexed `.blend` / OpenUSD assets with exact metric `bounds_m`, `origin: "bottom_center"`, `zone`, and `lod` tags. Agents link via `bpy.data.libraries.load(filepath, link=True)` (zero bloat).
2. **Layer 2 — Real OSM Skeleton + Declarative `shot_manifest.json` (Git-Tracked):** Camera coords/lens/f-stop, AgX/ACES look, HDRI rotation, VDB cloud placements, hero overrides, and Geometry Nodes seeds live in one small JSON file.
3. **Layer 3 — Parametric Geometry Nodes Assembly (`assemble_city.blend`):** Reusable modular builder reading the OSM GeoJSON + manifest (parcel extrusions, kitbash snapping, rooftop scatter, aerial spline traffic).
4. **Layer 4 — Headless Colab CLI + Optional Local MCP:** Deterministic `blender -b --factory-startup --python build_shot.py -- shot_manifest.json` on Colab L4/G4 (or live co-direction via [`ahujasid/blender-mcp`](https://github.com/ahujasid/blender-mcp) on desktop).
5. **Layer 5 — Closed-Loop 4-Panel VLM Critique & Minimal JSON Patching:** Every lookdev test renders a single **4-panel diagnostic contact sheet** in ~15–25s on L4/G4:
   - `[1] Hero Camera (48 spp OptiX)` · `[2] Top-Down Orthographic Layout` · `[3] Mist/Depth Pass` · `[4] 100% Foreground Street Crop`.
   - Both you (Director) and Claude Opus / Gemini inspect the actual pixels for floating meshes, scale cues, silhouette separation, and exposure, emitting tiny JSON diffs to `shot_manifest.json` instead of regenerating code from scratch.
