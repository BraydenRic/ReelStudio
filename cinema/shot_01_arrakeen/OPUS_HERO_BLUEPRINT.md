# Shot 01 · Arrakeen: Hero Build Blueprint

**Target:** Blender 5.2.6 LTS · 1440×2560 · 24 fps · 240 frames · Colab G4
**Status:** every code listing here ran on Blender 5.2.6 (local RTX 3070, CUDA) before it was written down. The appendix is the working source, not pseudocode.

| Tested | Not tested |
|---|---|
| Full scene build, about 12 s, 4,093 buildings | Colab G4 and OptiX (WSL has no OptiX) |
| One complete 1440×2560 frame: 80 s on the 3070, 64 samples, no motion blur | A full-size frame at 256 samples with motion blur |
| Source extracted from this document, then cloth bake, build, driver Gate 3 and a 13-frame Gate 4, all at 360×640 | 240 consecutive hero frames, flicker at full size, final audio |
| Gate 5 (one frame, 270×480) and all 6 rendered build stages, on an earlier look version | Gate 5 and the build stages on this exact version |

---

## 1. Decide before the overnight render

### 1.1 Camera A v2 loses the figure at frame 83

| Frame | Figure's head (0 = top of frame, 1 = bottom) | In frame? |
|---|---|---|
| 1 | 0.76 | yes |
| 60 | 0.89 | head only, feet are out |
| 83 | about 1.0 | last visible frame |
| 120 | 1.23 | no |
| 240 | 2.10 | no |

The parapet leaves at frame 80. For the last 6.5 s there is no person, wall or sand, so D1's foreground and its scale cue are both gone. The camera also pitches **up** (+2.7° to +5.8°), while D1 looks slightly down.

**Recommended: `cam_a3_hold_figure`.** Same 34 mm lens, same open sky, still a crane rise. It rises 3.8 m and drifts back 2.8 m, so the city is revealed over the wall while the figure stays in frame throughout.

| | Frame 1 | Frame 240 |
|---|---|---|
| Location | (-0.60, -12.6, 163.4) | (-0.15, -15.4, 167.2) |
| Target | (20, 1500, 111) | (5, 1500, 48) |

**The `m_v8` frames you approved are `cam_a3_hold_figure`, not v2.** Both cameras are in the scene. Locked v2 is still the script's default and the manifest was not edited, so you must pass `--camera cam_a3_hold_figure` to get the look you approved.

### 1.2 The cloud-shadow event has to change

- **It misses the city.** At 22° sun elevation, a caster at 2,400 m throws its shadow 5.9 km sideways. At ground level the grey-box shadow covers x = 2,596 m and beyond on every frame.
- **It is too fast.** 2,750 m in 10 s is 275 m/s. Real cloud shadows move at roughly 10–20 m/s, and fast shadows make big things look like models.
- **Replacement:** `gobo()` takes the point where the shadow should *land* and projects back up the sun ray. The shadow edge slides 740 m across the Citadel between frames 60 and 205 (about 120 m/s, a deliberate compromise so the reveal reads within the shot).

### 1.3 Other grey-box errors this blueprint fixes

| Problem | Fix |
|---|---|
| Sky glow is about 64° away from the sun lamp | `sun_rotation` is derived from the lamp's direction, never typed twice |
| Far buildings float up to about 50 m above a flat floor | The basin mesh and the buildings share the same `basin_z(y)` slope |
| Cliffs barely enter the 33° horizontal field of view | The canyon narrows at y ≈ 520 m, so two buttes frame the city |
| Off-frame cliffs throw 370 m shadows over the city | Left-hand buttes closer than y = 600 m removed |

---

## 2. Blender 5.2.6 facts that will bite

| Topic | What works in 5.2.6 |
|---|---|
| Geometry Nodes modifier inputs | `mod["Socket_2"] = x` raises **TypeError**. Use `mod.properties.inputs.Socket_2.value = x` |
| Driver path for that input | `modifiers["CityRise"].properties.inputs.Socket_1.value` |
| Drivers reading a scene property | The property must exist in the saved `.blend` (`scene["city_build_override"] = -1000.0`). After changing it in code, call `scene.update_tag()` |
| Sky | `sky_type="MULTIPLE_SCATTERING"`, `aerosol_density`, `air_density`, `ozone_density`. Sun direction in XY is `(sin r, cos r)` for `sun_rotation = r` |
| `ShaderNodeMix` | Socket names repeat across data types, so pick by name **and** type **and** `enabled` (helper `S()`) |
| Compositor | `scene.compositing_node_group` |
| Light groups | `view_layer.lightgroups.add(name=…)`, `obj.lightgroup`, `world.lightgroup`. Passes are named `Combined_LG_Sun` etc. |
| Per-instance values | Store on the `INSTANCE` domain, read with an Attribute node set to `INSTANCER` |
| Keyframes | F-curves live under `action.layers[].strips[].channelbags[].fcurves` |
| Light linking on VDB clouds | **Don't use it.** Excluding a cloud removed its light, but including it on a second sun did not restore it |
| Self-colliding cloth at 1.25 cm | Produced no frames in 10 minutes. The 2.1 cm version without self-collision takes 80 s |

**About the city rise:** in an isolated test the driver value did not refresh without `scene.update_tag()`. Inside your driver it refreshed anyway, because the collection toggles trigger an update. Adding `scene.update_tag()` right after the `city_build_override` block in `progressive_layers` is cheap insurance, not a required fix.

---

## 3. Where detail pays off

At 34 mm and 2560 px tall, focal length is 2,418 px. One metre covers:

| Distance | Pixels per metre | Smallest detail worth modelling |
|---|---|---|
| 14 m (figure, v3) | 173 | 1 cm |
| 400 m (nearest visible city) | 6 | 0.35 m |
| 1,000 m | 2.4 | 0.8 m |
| 3,200 m (Citadel) | 0.76 | 3 m |

So window slits matter near the canyon mouth, and Citadel seams must be about 3 m wide to survive.

---

## 4. Collections

| Collection | Contents | In build-up reel |
|---|---|---|
| `00_Cameras_Lights` | Both cameras, `DesertSun` | always on |
| `01_Rampart_Figure` | Parapet, paving, stairs, inner walls, sand, robed figure | Layer 1 |
| `02_Canyon_Cliffs` | Basin floor, 4 buttes re-used, horizon mesas | Layer 2 |
| `03_City_Prototypes` | 10 source buildings, parked out of view. **Never list in `managed_collections`** | none |
| `03_City_Instances` | One point mesh + `GN_City_Rise` | Layer 3 |
| `04_Citadel_Ships` | Citadel, 6 ships | Layer 4 |
| `05_Materials_4K_PBR` | Empty marker; this layer is the same geometry with clay switched off | Layer 5 |
| `06_Atmosphere_Volumes_Clouds` | 2 haze boxes, 6 clouds, 4 dust plumes, gobo | Layer 6 |
| `07_Film_Compositor` | Empty marker; the driver's finish chain does this | Layer 7 |

Names containing `cloud`, `fog`, `haze` or `gobo` are treated as atmosphere by the driver and hidden in clay passes. Don't use those words for solid objects.

---

## 5. Zone 1: rampart, sand, figure

**Stone blocks (`worn_block`).** Each block is a rounded box whose edge radius changes with noise: 10–32 mm of wear, plus chips up to about 10 cm deep. Blocks are 2.7–3.9 m long with 12–35 mm open joints and two 1.42 m corner posts. Paving slabs settle by ±12 mm and tilt slightly, so no two joints match.

**Sand (`Sand_Drifts`).** One height field, three parts:
- a 0.6 m drift against the parapet, fading over about 1 m
- tongues over the paving, stretched along the wind (even noise made star-shaped puddles)
- ripples 15.5 cm apart and about 1 cm high, warped by noise and present only where sand is deep

A `sand_h` attribute stores the thickness. The shader uses it to thin the sand out grain by grain, so it never ends on a hard polygon edge. The main drift starts to the right of the figure, which keeps the 4.5 m shadow clean on the wall.

Use `--sandres 0.02` for the final render. Previews used 0.03.

**Figure.** 1.82 m to the top of the hood. A capsule body acts as collider for two cloth layers (robe, hooded cowl), each cut with extra pleated width so gravity makes real folds. Wind strength is keyframed so gusts rise and fall. The simulation has a 70-frame settle, then 240 frames baked to PC2, so any frame renders alone after a crash.

The top of the robe is masked under the cowl, which removes the poke-through I saw at the shoulders.

---

## 6. Zone 2: canyon

**Buttes (`butte`).** A 520 × 210 polar wall, about 113k quads each, built in this order:
1. Broad outline noise
2. Deep vertical clefts, which should dominate (my first version had strong ledges and looked like stacked pancakes)
3. About 38 uneven rock beds with rounded profiles
4. Talus skirt at the base and a rounded cap

Tops sit at about 138–150 m or lower, below the 160 m terrace. Scale z is capped at 1.0 to keep it that way. Farther buttes stand on the rising basin floor, so check that none crosses the horizon if you add more.

---

## 7. Zone 3: city

**One tool builds everything: `relief()`.** It turns a grid of cuts into real recessed geometry, so slits and shadow gaps cast true shadows. The same function builds the Citadel.

| # | Prototype | Read |
|---|---|---|
| P01 | LowCourt | everyday house |
| P02 | TwoStep | stepped house |
| P03 | LongSlab | street wall |
| P04 | CourtRing | courtyard block |
| P05 | Terraces | small ziggurat |
| P06 | TwinPylon | landmark towers |
| P07 | GateBlock | D1's battered block with a central slot |
| P08 | Colonnade | shaded hall |
| P09 | Granary | clustered cubes |
| P10 | Mastaba | D1's large stepped block |

- **Facade rules:** 3.6 m floors, 0.55 × 1.9 m slits recessed 0.9 m, about 35% of bays left blank, and a dark 0.8 m gap under the roof slab. That shadow line does more for realism than the windows.
- **Roofs:** 1.1 m parapet with a sunken, sand-filled floor.
- **Interiors:** about 7% of slits glow warm, in light group `LG_Interiors`. In daylight they should barely register.
- **Layout:** buildings are packed side by side along the canyon with 1.2–3.5 m alleys and occasional wider streets. Random scatter leaves gaps that read as CG.
- **Variation:** one stored value per building drives brightness (0.72–1.22), hue, saturation and texture offset.
- **Landmarks:** 10 hand-placed large blocks (`LANDMARKS`) with cleared ground around them, plus one open avenue leading to the Citadel. Without these the city read as even texture.
- **Count:** 4,093 in the tested build, stored as `scene["city_count"]`.

**Rise animation.** Each building starts underground and rises with an ease-out, nearest first. `city_build_override` is the **frame the rise starts on**. `-1000` means fully built. The rise lasts 52 frames (`spread` 32 + `dur` 20).

---

## 8. Citadel and ships

**Citadel.** 254,444 faces, 1,360 m tall, rotated 34° so one narrow face takes the sun and the broad face falls into shade, as in D1. Parts, from the bottom:
- flared plinth, 1,150 m wide
- dark recessed waist
- leaning core
- two slabs on the lit side, split by a gap
- a taller crown block

Relief includes flutes 45–75 m deep, 70 m-deep hangar gates, stacked horizontal ribs, and panels of uneven size. `tier()` stops with an error if a taper would make a block fold through itself, which happened in my first version.

**Ships.** Four parts or more each: three heavy lighters (64–88 m) and three eight-winged flyers (26–40 m). They cover roughly 40–100 px, so silhouette matters more than surface. Paths come from your grey-box, set to linear motion.

---

## 9. Materials

The CC0 packs vary from 0.08 to 0.63 in average brightness, so using them raw makes each building look like it came from a different film. `stone()` rescales each pack to a chosen brightness first.

| Material | Pack | Tile size | Target brightness |
|---|---|---|---|
| Rampart | Concrete012 | 2.6 m | 0.36 |
| Paving | concrete_wall_007 | 3.2 m | 0.46 |
| Sand drift | Ground097 | 2.4 m | 0.36 |
| City | concrete_wall_007 | 11 m | 0.30 |
| Roof sand | sand_01 | 7 m | 0.36 |
| Citadel | Concrete012 | 210 m + 47 m | 0.175 |
| Cliffs | Rock029 | 26 m + 7 m | 0.19 |
| Basin | Ground096B | 28 m + 190 m | 0.36 |
| Robe / cowl | Fabric061 | 0.42 / 0.36 m | 0.13 / 0.16 |

Layers inside `stone()`: levelled texture, large-scale world noise, rock strata (cliffs), vertical streaks on walls only, per-building variation, sand on upward faces, then normal map and bump.

UVs are in metres (`UVm`). That keeps normal maps correct; box-projected normal maps would light wrongly. Unused packs (`large_sandstone_blocks`, `sandstone_blocks_08`, `old_sandstone_02`, `red_sandstone_wall`, `ribbed_concrete_wall`, `cliff_side`) and the HDRI are optional spares. Ten stone materials share seven packs on purpose, for a unified look.

---

## 10. Light, sky and air

| Setting | Value |
|---|---|
| Sun | energy 12.0, angle 0.53°, colour (1.0, 0.80, 0.58), elevation 22°, azimuth -58° |
| Sky | strength 0.095, air 0.8, aerosol 5.0, ozone 0.6, altitude 300 m |
| Sky seen by camera | saturation 0.78, gain 4.4, tint (1.09, 0.99, 0.84), horizon lift (2.15, 1.90, 1.48) |
| Sky as fill light | tint (1.06, 0.88, 0.68), which keeps shadows warm |
| View | AgX, Medium High Contrast, exposure **-0.75** |
| Haze, whole basin | density 1.25e-4, anisotropy 0.6, 1,300 m tall |
| Haze, low layer | density 1.6e-4, anisotropy 0.5, 150 m tall |
| Clouds | density 0.14, anisotropy 0.30, small density-linked glow (0.42) |
| Hero ribbon (`CloudDeck_0`) | density 0.24, glow 0.34, squash 0.36 |
| Dust plumes | density 0.012, anisotropy 0.45, glow 0.35 |

The camera sees a brighter sky than the one lighting the scene. That is a deliberate cheat to match D1. The cloud glow is another: raising volume bounces from 4 to 12 made almost no difference (0.525 to 0.530).

**The ribbon.** `CloudDeck_0` and `CloudDeck_1` together form the wide horizontal band across the Citadel's midsection, with the crown clear. Each VDB has its own internal origin, so `loc` in `vdb()` is an anchor and not the visible centre. Check the object's bounding box before moving one.

Haze boxes have constant density, which is cheap and clean. Leave the driver's `--mist-lift` at 0, or haze gets applied twice.

### Match against D1 (`cam_a3`, frame 240, display-linear brightness)

| Region | D1 | Build | Status |
|---|---|---|---|
| Sky, top | 0.600 | 0.561 | close |
| Sky, horizon | 0.729 | 0.633 | too dark |
| Cloud, lit | 0.769 | 0.571 | **too dim** |
| Citadel, lit | 0.225 | 0.269 | slightly bright |
| Citadel, shade | 0.136 | 0.099 | slightly dark |
| City, middle | 0.182 | 0.188 | match |
| City, near shadow | 0.052 | 0.053 | match |
| Cliff | 0.068 | 0.081 | close |
| Parapet | 0.313 | 0.324 | match |
| Floor | 0.416 | 0.384 | close |

The build's Citadel values were sampled just below the ribbon, because cloud covers D1's sample area.

---

## 11. Honest critique: what still separates this from D1

About **7.5/10** now. None of these block Gate 3. In order of payoff:

1. **Figure.** Good folds, but symmetrical and still; the cowl moves only about 3 mm per frame. Shift the weight to one leg, open the cloak on one side, let the hem trail right.
2. **Cloud brightness.** The ribbon's shape is right, but D1 has bright gold tops over dark bellies. Try more density with less glow, or a warmer key.
3. **Foreground.** D1 frames the bottom with dark low walls and stairs. Ours is mostly bright paving, and the stairs sit just out of frame.
4. **Left butte.** Its vertical clefts are too regular and read as a jelly mould. Rotate it to show the rougher side, or vary the cleft depth.
5. **Citadel panels.** The fine line work looks a bit like a circuit board. Use fewer, larger seams, a deeper main flute and broken crown edges.
6. **Lighter ships.** Up close they read as blimps. Flatten the hull and add an asymmetrical deck.
7. **Bare ground** around two of the near landmarks. Tighten their clearance or add low walls.

---

## 12. Build-up reel

### Your `stage_plan.json` needs one line

It has no `city_build_factor`, so **the city never rises**: at every frame I sampled (58 to 118) all 4,093 buildings were already standing. Add this to the `03_city_carpet` stage:

```json
"city_build_factor": 58.0
```

- It is the **frame the rise starts on**, not a 0–1 amount.
- The full rise takes 52 frames and your layer plays 69–102, so the last far buildings are still settling by a few metres at the cut. That should be invisible at 3 km.
- For a slower, more readable rise, Appendix B gives the city 62 frames.

### Other notes

- Appendix B ran through your driver and produced a 396-frame, 16.5 s BT.709 reel at 144×256. The final-grade frames in that test were stand-in copies of one stage-6 frame.
- Each layer must start rendering 10 frames before it plays, as both plans do. If those frames are missing, the assembler **skips the transition without an error**.
- "5-stem IMAX mix" isn't accurate, because this isn't an IMAX mix. "5-stem mix" is true and still sounds good. Label the video as fan-made.

---

## 13. Run order

### Files to promote

Only these six go into the repo. The extraction step below writes them to `hero/`.

| File | Job |
|---|---|
| `kernel.py` | Noise, mesh builder, `worn_block`, `relief`, `tier` |
| `mats.py` | Asset lookup and all shaders |
| `city.py` | Prototypes, layout, landmarks, rise animation |
| `scene.py` | Citadel, buttes, terrace, ships, light, gobo, volumes |
| `figure.py` | Cloth bake and figure placement |
| `build_hero_arrakeen.py` | Entry point (called `build.py` in the prototype folder) |

### Commands

```bash
# 0. Extract the source from this document
cd /home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen
python3 - <<'PY'
import re, pathlib
t = pathlib.Path('OPUS_HERO_BLUEPRINT.md').read_text(); d = pathlib.Path('hero'); d.mkdir(exist_ok=True)
for name, body in re.findall(r'<!-- file: (\S+) -->\n```\w+\n(.*?)\n```', t, re.S): (d/name).write_text(body + '\n'); print(name)
PY

# 1. Bake the cloth once (about 80 s, CPU)
blender -b --python-exit-code 1 --python hero/figure.py -- "$PWD/assets_raw/fig_cache"

# 2. Build the scene (about 12 s)
blender -b --python-exit-code 1 --python hero/build_hero_arrakeen.py -- --camera cam_a3_hold_figure --sandres 0.02
```

**On Colab,** set `ARK_SHOT_DIR` to the shot folder and run step 2 **there**. The `.blend` stores absolute texture, VDB and cloth paths, so a file built on the laptop will not find them. Copy `assets_raw/` (973 MB) including `fig_cache/` (44 MB) first.

**Driver settings:** `--samples 256 --min-samples 48 --volume-bounces 2 --mist-lift 0`. More volume bounces barely changed the clouds. Default bloom and halation are safe.

### The Colab notebook isn't ready for this shot yet

| Cell setting | Now | Change to |
|---|---|---|
| `SHOT_ID`, `BLEND_FILE_ON_DRIVE` | `shot_01_megacity` | this shot |
| `RENDER_BREAKDOWN_PASSES`, `RENDER_NOFOG_PASS` | `True` | `False`; the stage plan replaces them, and they add extra renders to Gate 5 |
| `RUN_MODE` | no `progressive_layers` option | call the driver directly with `--mode progressive_layers --stage-plan …` |
| `BREAKDOWN_STYLE` | no `world_build` option | call the driver directly with `--style world_build` |

### Tonight's order

| Step | Pass condition |
|---|---|
| 1. Gate 3 at frames 1, 120, 240 | You approve look and camera |
| 2. Gate 4 playblast plus its 10-frame flicker strip | Camera, shadow speed and cloth feel right; no shimmer in windows, clouds or haze |
| 3. Three full-size hero frames on G4 (1, 120, 240) | Record seconds per frame, then use the table below |
| 4. Gate 5 hero, then build-up stages | Hero first, because the reel needs its frames |

### Will it fit in 3–4 hours?

I have no G4 measurement, so step 3 decides this. Hero render time for 240 frames:

| Measured on G4 | Hero total | Do this |
|---|---|---|
| 30 s per frame | 2.0 h | Go; leaves time for the build-up stages |
| 45 s per frame | 3.0 h | Hero only, or drop to 128 samples |
| 60 s per frame | 4.0 h | Drop to 128 samples and re-time before launching |

Your build-up plan renders 331 more frames. At 8 s each that is about 45 minutes. If time runs short, render those at 1080×1920.

**Two delivery risks in the current driver:**
- **Banding.** The `finish` stage writes 8-bit PNGs and 8-bit video, and this shot is mostly smooth sky. Use 16-bit PNGs and a 10-bit master, and check the sky on a phone.
- **No grain step.** Light grain added at the end hides banding and helps the image feel photographed.

**Memory:** use a machine with well over 8 GB of system RAM. The full-size frame ran out of memory on the laptop until persistent data was turned off (`--no-persistent-data` in the driver).

---

## Appendix A: tested source

### `kernel.py`

<!-- file: kernel.py -->
```python
import bpy, math, random
import numpy as np

# ---------- vectorised noise (deterministic, no mathutils loops) ----------
def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64)*374761393 + iy.astype(np.int64)*668265263 + iz.astype(np.int64)*2147483647 + seed*1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)

def vnoise(P, seed=0):
    i = np.floor(P).astype(np.int64); f = P - i; u = f*f*f*(f*(f*6-15)+10); r = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:,0] if dx else 1-u[:,0])*(u[:,1] if dy else 1-u[:,1])*(u[:,2] if dz else 1-u[:,2])
                r = r + w*_hash(i[:,0]+dx, i[:,1]+dy, i[:,2]+dz, seed)
    return r*2-1

def fbm(P, freq=1.0, octaves=4, seed=0, gain=0.5):
    P = np.asarray(P, float)*freq; a, s, n = 1.0, 0.0, 0.0
    for o in range(octaves):
        s = s + a*vnoise(P + 17.3*o, seed+o); n += a; a *= gain; P = P*2.03
    return s/n

def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

# ---------- mesh builder with metric box UVs ----------
class MB:
    def __init__(self): self.v, self.f, self.m = [], [], []
    def quad(self, a, b, c, d, mat=0):
        n = len(self.v); self.v += [a, b, c, d]; self.f.append((n, n+1, n+2, n+3)); self.m.append(mat)
    def build(self, name, mats, col, smooth_shade=False):
        return mesh_obj(name, np.array(self.v, float), np.array(self.f), mats, col, np.array(self.m), smooth_shade)

def mesh_obj(name, V, F, mats, col, mat_idx=None, smooth_shade=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.tolist()); me.validate(clean_customdata=False)
    for m in mats: me.materials.append(m)
    if mat_idx is not None and len(mat_idx) == len(me.polygons): me.polygons.foreach_set('material_index', mat_idx.astype(np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth_shade))
    metric_box_uv(me); me.update()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob

def metric_box_uv(me, layer='UVm'):
    """UV in METRES by dominant face axis -> one lookup per map and correct tangent-space normal maps."""
    uv = me.uv_layers.get(layer) or me.uv_layers.new(name=layer)
    nl, nv, nf = len(me.loops), len(me.vertices), len(me.polygons)
    co = np.empty(nv*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    no = np.empty(nf*3); me.polygons.foreach_get('normal', no); no = np.abs(no.reshape(-1, 3))
    lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt)
    ax = np.repeat(np.argmax(no*np.array([1, 1, 1.15]), 1), lt); p = co[vi]
    u = np.where(ax == 0, p[:,1], p[:,0]); v = np.where(ax == 2, p[:,1], p[:,2])
    uv.data.foreach_set('uv', np.stack([u, v], 1).astype(np.float32).ravel())

# ---------- worn chiselled block: rounded box whose edge radius is noise-driven ----------
def worn_block(name, size, mats, col, loc=(0,0,0), rot=0.0, cell=0.05, r=(0.015, 0.05), chip=0.11, rough=0.006, seed=0):
    h = np.array(size)/2; V, F, off = [], [], 0
    for ax in range(3):
        a, b = [(1,2),(2,0),(0,1)][ax]
        na, nb = max(2, int(size[a]/cell)), max(2, int(size[b]/cell))
        A, B = np.meshgrid(np.linspace(-h[a], h[a], na+1), np.linspace(-h[b], h[b], nb+1), indexing='ij')
        for s in (-1, 1):
            p = np.zeros((A.size, 3)); p[:,ax] = s*h[ax]; p[:,a] = A.ravel(); p[:,b] = B.ravel(); V.append(p)
            i = np.arange(na)[:,None]*(nb+1) + np.arange(nb)[None,:]; i = i.ravel()+off
            q = np.stack([i, i+nb+1, i+nb+2, i+1], 1); F.append(q if s > 0 else q[:, ::-1]); off += A.size
    V = np.concatenate(V); F = np.concatenate(F); W = V + np.array(loc) + seed*7.7
    rad = r[0] + (r[1]-r[0])*(0.5+0.5*fbm(W, 1.7, 3, seed)) + chip*smooth(0.30, 0.62, fbm(W, 2.6, 3, seed+9))
    rad = np.minimum(rad, h.min()*0.9)[:,None]
    inner = np.clip(V, -(h-rad), h-rad); d = V-inner; L = np.linalg.norm(d, axis=1, keepdims=True); n = d/np.maximum(L, 1e-9)
    V = inner + n*rad
    V = V + n*((rough*fbm(W, 9, 4, seed+3) + 0.012*fbm(W, 1.1, 2, seed+5))[:,None])
    ob = mesh_obj(name, V, F, mats, col, None, True); ob.location = loc; ob.rotation_euler = (0, 0, rot); return ob

# ---------- relief wall: crisp real recesses from a cut grid (used by city AND citadel) ----------
def relief(mb, P, uc, zc, D, M):
    nu, nz = len(uc)-1, len(zc)-1
    for i in range(nu):
        u0, u1 = uc[i], uc[i+1]
        for j in range(nz):
            z0, z1, d = zc[j], zc[j+1], D[i][j]
            mb.quad(P(u0,z0,d), P(u1,z0,d), P(u1,z1,d), P(u0,z1,d), int(M[i][j]))
            dl = D[i-1][j] if i else 0.0; db = D[i][j-1] if j else 0.0
            if abs(dl-d) > 1e-6: mb.quad(P(u0,z0,dl), P(u0,z0,d), P(u0,z1,d), P(u0,z1,dl), 0)
            if abs(db-d) > 1e-6: mb.quad(P(u0,z0,db), P(u1,z0,db), P(u1,z0,d), P(u0,z0,d), 0)
            if i == nu-1 and abs(d) > 1e-6: mb.quad(P(u1,z0,d), P(u1,z0,0), P(u1,z1,0), P(u1,z1,d), 0)
            if j == nz-1 and abs(d) > 1e-6: mb.quad(P(u0,z1,d), P(u1,z1,d), P(u1,z1,0), P(u0,z1,0), 0)

def tier(mb, c, w, d, z0, z1, batter, facade, parapet=(1.1, 0.7), roof_mat=3):
    """Battered box with 4 relief walls, a real parapet lip and a sunken sand-filled roof."""
    H = z1-z0; cx, cy = c; bt = batter if isinstance(batter, (tuple, list)) else (batter,)*4   # (left, right, front, back)
    X = lambda t: (-w/2+bt[0]*H*t, w/2-bt[1]*H*t); Y = lambda t: (-d/2+bt[2]*H*t, d/2-bt[3]*H*t)
    assert X(1)[1]-X(1)[0] > 2*parapet[1] and Y(1)[1]-Y(1)[0] > 2*parapet[1], 'batter collapses tier top'
    for s, L in enumerate((w, d, w, d)):
        uc, zc, D, M = facade(L, H, s)
        def P(u, z, o, L=L, s=s):
            t = z/H; (xa, xb), (ya, yb) = X(t), Y(t); f = u/L
            if s == 0: p = (xa+(xb-xa)*f, ya-o)
            elif s == 1: p = (xb+o, ya+(yb-ya)*f)
            elif s == 2: p = (xb-(xb-xa)*f, yb+o)
            else: p = (xa-o, yb-(yb-ya)*f)
            return (cx+p[0], cy+p[1], z0+z)
        relief(mb, P, uc, zc, D, M)
    (xa, xb), (ya, yb) = X(1), Y(1); ph, pt = parapet; zr = z1-ph
    o = [(xa,ya),(xb,ya),(xb,yb),(xa,yb)]; i = [(xa+pt,ya+pt),(xb-pt,ya+pt),(xb-pt,yb-pt),(xa+pt,yb-pt)]
    for q in range(4):
        r = (q+1) % 4
        mb.quad((cx+o[q][0],cy+o[q][1],z1),(cx+o[r][0],cy+o[r][1],z1),(cx+i[r][0],cy+i[r][1],z1),(cx+i[q][0],cy+i[q][1],z1),0)
        mb.quad((cx+i[q][0],cy+i[q][1],z1),(cx+i[r][0],cy+i[r][1],z1),(cx+i[r][0],cy+i[r][1],zr),(cx+i[q][0],cy+i[q][1],zr),0)
    mb.quad(*[(cx+p[0], cy+p[1], zr) for p in i], roof_mat)

def plain(L, H, s): return [0, L], [0, H], [[0.0]], [[0]]

def city_facade(rng, floor=3.6, bay=3.4, slit=(0.55, 1.9), depth=0.9, lit=0.07, skip=0.35, cornice=True, colonnade=False):
    """Slits + shadow-gap cornice. mat 0 stone, 1 dark reveal, 2 warm interior, 3 sand."""
    def f(L, H, side):
        nb = max(1, int((L-1.6)/bay)); m = (L-nb*bay)/2; uc = [0.0]; col = [None]
        for b in range(nb):
            wv = slit[0]*(2.6 if colonnade else 1.0); c = m+(b+0.5)*bay
            uc += [c-wv/2, c+wv/2]; col += [b, None]
        uc.append(L); zc, row = [0.0], []; top = H-(1.9 if cornice else 0.4); z, fl = 1.2, 0
        while z+slit[1]+0.5 < top:
            hh = slit[1]*(1.35 if colonnade else 1.0); zc += [z, min(z+hh, top-0.2)]; row += [None, fl]; z += floor; fl += 1
        if cornice: zc += [H-1.55, H-0.75, H]; row += [None, 'gap', None]
        else: zc.append(H); row.append(None)
        D = [[0.0]*(len(zc)-1) for _ in col]; M = [[0]*(len(zc)-1) for _ in col]
        for i, c in enumerate(col):
            for j, r in enumerate(row):
                if r == 'gap' and 0 < i < len(col)-1: D[i][j] = -0.7; M[i][j] = 1
                elif c is not None and r is not None and r != 'gap' and rng.random() > skip:
                    D[i][j] = -depth; M[i][j] = 2 if rng.random() < lit else 1
        return uc, zc, D, M
    return f
```

### `mats.py`

<!-- file: mats.py -->
```python
import bpy, math, json, os
from pathlib import Path
SHOT=Path(os.environ.get('ARK_SHOT_DIR','/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen'))
RAW=SHOT/'assets_raw'; _MAN=json.loads((RAW/'asset_manifest.json').read_text())
def asset(p): return str(RAW/str(p).split('/assets_raw/')[-1])      # manifest stores laptop-absolute paths; re-root them for Colab
def S(socks, name, typ=None):
    for s in socks:
        if s.name==name and s.enabled and (typ is None or s.type==typ): return s
    raise KeyError(f'{name}/{typ} not in {[(s.name,s.type,s.enabled) for s in socks]}')
class G:
    def __init__(s, nt): s.nt=nt
    def n(s, t, **kw):
        x=s.nt.nodes.new(t)
        for k,v in kw.items(): setattr(x,k,v)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif v is not None: sock.default_value=v
    def math(s, op, a, b=None, clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.set(x.inputs[0],a); s.set(x.inputs[1],b); return x.outputs[0]
    def mix(s, f, a, b, blend='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=blend,clamp_factor=True)
        s.set(S(x.inputs,'Factor','VALUE'),f); s.set(S(x.inputs,'A','RGBA'),a); s.set(S(x.inputs,'B','RGBA'),b); return S(x.outputs,'Result','RGBA')
    def mixf(s, f, a, b):
        x=s.n('ShaderNodeMix',data_type='FLOAT',clamp_factor=True)
        s.set(S(x.inputs,'Factor','VALUE'),f); s.set(S(x.inputs,'A','VALUE'),a); s.set(S(x.inputs,'B','VALUE'),b); return S(x.outputs,'Result','VALUE')
    def ramp(s, v, lo, hi, a=0.0, b=1.0):
        x=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.set(x.inputs['Value'],v)
        for k,q in (('From Min',lo),('From Max',hi),('To Min',a),('To Max',b)): x.inputs[k].default_value=q
        return x.outputs['Result']
    def noise(s, vec, scale, detail=4.0, rough=0.55):
        x=s.n('ShaderNodeTexNoise'); s.set(x.inputs['Vector'],vec); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough
        return x.outputs[0]
    def vmul(s, v, xyz, add=None):
        x=s.n('ShaderNodeMapping'); s.set(x.inputs['Vector'],v); x.inputs['Scale'].default_value=xyz
        if add is not None: s.set(x.inputs['Location'],add)
        return x.outputs[0]
    def tex(s, pack, m, vec, data=True):
        x=s.n('ShaderNodeTexImage'); x.image=bpy.data.images.load(asset(_MAN['textures'][pack]['maps'][m]),check_existing=True)
        if data: x.image.colorspace_settings.name='Non-Color'
        s.set(x.inputs['Vector'],vec); return x.outputs['Color']

ALBEDO={'large_sandstone_blocks':.095,'sandstone_blocks_08':.300,'old_sandstone_02':.158,'red_sandstone_wall':.219,'ribbed_concrete_wall':.080,'concrete_wall_007':.227,'cliff_side':.114,'sand_01':.313,'Rock029':.111,'Ground097':.383,'Ground096B':.630,'Concrete012':.219,'Fabric061':.269}

def stone(name, pack, tile, target, tint=(1,1,1), tint_mix=0.5, macro=(0.012,0.35), streak=0.35, sand=0.0, sand_col=(.46,.31,.18,1), normal=0.8, bump_dist=0.03, seed=True, tile2=None, rough=(0.78,0.95), strata=0.0, feather=0.0):
    """One parametric mineral shader: levelled PBR + world macro break-up + streaks + sand on ledges."""
    m=bpy.data.materials.new(name); g=G(m.node_tree); m.node_tree.nodes.clear()
    out=g.n('ShaderNodeOutputMaterial'); b=g.n('ShaderNodeBsdfPrincipled'); m.node_tree.links.new(b.outputs[0],out.inputs['Surface'])
    geo=g.n('ShaderNodeNewGeometry'); uv=g.n('ShaderNodeUVMap',uv_map='UVm').outputs[0]; pos=geo.outputs['Position']
    off=None
    if seed:
        at=g.n('ShaderNodeAttribute',attribute_type='INSTANCER',attribute_name='b_seed'); sd=at.outputs['Fac']
        cx=g.n('ShaderNodeCombineXYZ'); g.set(cx.inputs[0],g.math('MULTIPLY',sd,37.3)); g.set(cx.inputs[1],g.math('MULTIPLY',sd,91.7)); off=cx.outputs[0]
    v=g.vmul(uv,(1/tile,)*3,off); c=g.tex(pack,'Diffuse',v,False)
    k=target/ALBEDO[pack]; c=g.mix(1.0,c,(k*tint[0],k*tint[1],k*tint[2],1),'MULTIPLY')
    if tile2: c=g.mix(0.45,c,g.mix(1.0,g.tex(pack,'Diffuse',g.vmul(uv,(1/tile2,)*3),False),(k*tint[0],k*tint[1],k*tint[2],1),'MULTIPLY'))
    c=g.mix(tint_mix,c,(target*tint[0],target*tint[1],target*tint[2],1))
    mac=g.noise(pos,macro[0],5.0,0.6); c=g.mix(1.0,c,g.mix(g.ramp(mac,.35,.65),(1-macro[1],)*3+(1,),(1+macro[1]*.5,)*3+(1,)),'MULTIPLY')
    if strata:
        sx=g.n('ShaderNodeSeparateXYZ'); g.set(sx.inputs[0],pos); zz=g.math('ADD',sx.outputs[2],g.math('MULTIPLY',g.noise(pos,.012,3),26))
        cz=g.n('ShaderNodeCombineXYZ'); g.set(cz.inputs[2],zz); st=g.noise(cz.outputs[0],.16,6,.75)
        c=g.mix(g.ramp(st,.38,.62),c,g.mix(1.0,c,(1-strata,1-strata*1.15,1-strata*1.25,1),'MULTIPLY'))
    if streak:
        stv=g.noise(g.vmul(pos,(1,1,.045)),macro[0]*28,4,.65); wall=g.n('ShaderNodeSeparateXYZ'); g.set(wall.inputs[0],geo.outputs['Normal'])
        vert=g.math('SUBTRACT',1.0,g.math('ABSOLUTE',wall.outputs[2])); c=g.mix(g.math('MULTIPLY',g.ramp(stv,.5,.72),vert),c,g.mix(1.0,c,(1-streak,1-streak*1.05,1-streak*1.1,1),'MULTIPLY'))
    if seed:
        val=g.ramp(sd,0,1,.72,1.22); hs=g.n('ShaderNodeHueSaturation'); g.set(hs.inputs['Value'],val); g.set(hs.inputs['Hue'],g.ramp(g.math('FRACT',g.math('MULTIPLY',sd,7.13)),0,1,.488,.512)); g.set(hs.inputs['Saturation'],g.ramp(g.math('FRACT',g.math('MULTIPLY',sd,3.7)),0,1,.75,1.15)); g.set(hs.inputs['Color'],c); c=hs.outputs[0]
    r=g.mixf(g.tex(pack,'Rough',v),rough[0],rough[1])
    if sand:
        nz=g.n('ShaderNodeSeparateXYZ'); g.set(nz.inputs[0],geo.outputs['Normal'])
        sm=g.math('MULTIPLY',g.ramp(nz.outputs[2],.55,.9),g.ramp(g.noise(pos,.16,5,.6),.5-sand*.35,.62-sand*.1)); c=g.mix(sm,c,sand_col); r=g.mixf(sm,r,.95)
    nm=g.n('ShaderNodeNormalMap',uv_map='UVm'); nm.inputs['Strength'].default_value=normal; g.set(nm.inputs['Color'],g.tex(pack,'nor_gl',v))
    bp=g.n('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=bump_dist; g.set(bp.inputs['Height'],g.noise(pos,1.3/tile*4,6,.62)); g.set(bp.inputs['Normal'],nm.outputs[0])
    g.set(b.inputs['Base Color'],c); g.set(b.inputs['Roughness'],r); g.set(b.inputs['Normal'],bp.outputs[0]); b.inputs['Specular IOR Level'].default_value=.25; b.inputs['Diffuse Roughness'].default_value=.6
    if feather:                                                          # sand thins out grain by grain instead of ending on a polygon edge
        th=g.n('ShaderNodeAttribute',attribute_name='sand_h').outputs['Fac']; gr=g.math('MULTIPLY',g.math('SUBTRACT',g.noise(pos,55,3,.7),.5),feather*2.2)
        cov=g.ramp(g.math('ADD',th,gr),0,feather); tr=g.n('ShaderNodeBsdfTransparent'); mx=g.n('ShaderNodeMixShader'); g.set(mx.inputs[0],cov); L=m.node_tree.links.new; L(tr.outputs[0],mx.inputs[1]); L(b.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs['Surface'])
    return m

def flat(name, col, rough=.9, emit=None, strength=0.0, metallic=0.0):
    m=bpy.data.materials.new(name); b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metallic
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=strength
    return m

def volume_mat(name, density, color, aniso, grid=False, glow=None):
    m=bpy.data.materials.new(name); g=G(m.node_tree); m.node_tree.nodes.clear(); out=g.n('ShaderNodeOutputMaterial'); p=g.n('ShaderNodeVolumePrincipled')
    p.inputs['Color'].default_value=(*color,1); p.inputs['Anisotropy'].default_value=aniso; p.inputs['Density'].default_value=density
    p.inputs['Density Attribute'].default_value='density' if grid else ''
    if glow:                                                             # density-coupled lift: stands in for the high-order scattering we do not pay for
        vi=g.n('ShaderNodeVolumeInfo'); g.set(p.inputs['Emission Strength'],g.math('MULTIPLY',vi.outputs['Density'],density*glow[0])); p.inputs['Emission Color'].default_value=(*glow[1],1)
    m.node_tree.links.new(p.outputs[0],out.inputs['Volume']); return m
```

### `city.py`

<!-- file: city.py -->
```python
import bpy, math, random
import numpy as np
from kernel import *
from mats import G, S

def prototypes(col, M):
    rng=random.Random(7); P=[]
    def mk(name, tiers, extra=None):
        mb=MB()
        for t in tiers: tier(mb,*t)
        if extra: extra(mb)
        o=mb.build(name,M,col); o['h']=max(v[2] for v in mb.v); o['w']=max(v[0] for v in mb.v)-min(v[0] for v in mb.v); o['d']=max(v[1] for v in mb.v)-min(v[1] for v in mb.v); P.append(o); return o
    F=lambda **k: city_facade(rng,**k); blind=dict(skip=.8)
    def clutter(n,x,y,z,sx,sy):
        def f(mb):
            for _ in range(n):
                w,d,h=rng.uniform(1.2,4),rng.uniform(1.2,4),rng.uniform(.8,2.8); tier(mb,(x+rng.uniform(-sx,sx),y+rng.uniform(-sy,sy)),w,d,z-.2,z+h,.02,plain,(.25,.25))
        return f
    mk('P01_LowCourt',[((0,0),24,20,-6,9,.03,F()),((-7,4),8,10,8,13,.03,F())],clutter(5,3,-2,8,7,5))
    mk('P02_TwoStep',[((0,0),20,18,-6,11,.04,F()),((2,1),13,12,10,18,.04,F())],clutter(4,2,1,17,4,3))
    mk('P03_LongSlab',[((0,0),38,14,-6,13,.05,F(bay=3.0)),((-10,0),12,10,12,18,.05,F())],clutter(6,8,0,12,8,3))
    mk('P04_CourtRing',[((0,-11),32,9,-6,12,.03,F()),((0,11),32,9,-6,14,.03,F()),((-12,0),8,14,-6,11,.02,F()),((12,0),8,14,-6,12,.02,F()),((0,0),17,14,-6,1,0,plain)],clutter(4,0,11,13,12,2))
    mk('P05_Terraces',[((0,0),30,28,-6,8,.12,F()),((0,0),23,21,7,15,.12,F()),((0,0),16,14,14,22,.12,F()),((0,0),9,8,21,27,.10,F(**blind))])
    mk('P06_TwinPylon',[((-8,0),11,18,-6,44,.075,F(floor=5,slit=(.7,3),skip=.55)),((8,0),11,18,-6,47,.075,F(floor=5,slit=(.7,3),skip=.55)),((0,1),9,13,-6,38,.03,F(skip=.2)),((0,0),34,26,-6,7,.10,F(**blind))])
    mk('P07_GateBlock',[((-9.5,0),16,24,-6,40,(.15,0,.13,.13),F(bay=5,skip=.7)),((9.5,0),16,24,-6,40,(0,.15,.13,.13),F(bay=5,skip=.7)),((0,2),9,18,-6,37,.05,F(skip=.1,lit=.12)),((0,0),25,16,39,43,-.03,F(cornice=False,skip=1))])
    mk('P08_Colonnade',[((0,0),44,20,-6,5,.02,plain),((0,0),40,16,4,15,.0,F(floor=9,bay=2.6,slit=(.6,5.5),skip=0,lit=.03,colonnade=True)),((0,0),43,19,14.5,17,0,plain)],clutter(5,0,0,16.5,17,6))
    mk('P09_Granary',[((x*9,y*8.5),8.6,8,-6,h,.05,F(**blind)) for x,y,h in [(-1,-1,9),(0,-1,12),(1,-1,8),(-1,0,13),(0,0,17),(1,0,11),(-1,1,8),(0,1,11),(1,1,15)]])
    mk('P10_Mastaba',[((0,0),56,46,-6,15,.18,F(bay=5.5,skip=.75)),((0,0),44,35,14,27,.18,F(bay=4.4,skip=.5)),((0,0),35,27,26,29,-.05,plain),((0,0),26,19,28.5,35,.05,F()),((0,0),29,22,34.5,37,0,plain)],clutter(6,0,0,36,10,7))
    return P

def canyon_half(y): return np.interp(y,[60,300,520,760,1150,1700,2400,3000],[150,125,104,185,360,600,860,1080])
def canyon_mid(y): return 42*math.sin(y*.0021)+.02*y
def basin_z(y): return max(0.,(y-900)*.028)

LANDMARKS=((-.66,600,9,1.35),(.46,700,6,1.55),(-.62,900,9,1.7),(.12,990,5,1.7),(.66,1180,9,1.9),(-.25,1290,5,2.0),(.42,1520,6,2.3),(-.60,1640,9,2.3),(-.10,1900,5,2.3),(.62,2050,6,2.5))   # (x as fraction of canyon half width, y, prototype, scale)
def avenue(y): return canyon_mid(y)+.10*float(canyon_half(y))*math.sin(y*.0031+.6)      # one clear street leading the eye to the Citadel

def layout(P, seed=2026, ymax=3000):
    """Shelf-packed districts (touching buildings, 2.5-6 m alleys) instead of random scatter with holes."""
    rng=random.Random(seed); dims=[(o['w'],o['d'],o['h']) for o in P]; pts=[]; keepout=[]
    for fx,ly,i,s in LANDMARKS:                                          # hierarchy: a few big reads, thousands of small ones
        lx=canyon_mid(ly)+fx*float(canyon_half(ly)); pts.append((lx,ly,basin_z(ly),i,rng.uniform(-.12,.12),s,s*1.15,rng.uniform(0,.35),dims[i][2]*s*1.15)); keepout.append((lx,ly,dims[i][0]*s/2+9,dims[i][1]*s/2+9))
    base=[14,14,10,9,7,.0,.0,4,11,.6]; y=70.0
    while y<ymax:
        hw=float(canyon_half(y)); mid=canyon_mid(y); x=mid-hw; near=y<420; rowd=0
        ang=.10*math.sin(y*.004)
        while x<mid+hw:
            w=base[:]
            if y>380: w[5]=.9; w[6]=1.1; w[9]=2.2
            i=rng.choices(range(10),w)[0]; rot90=rng.random()<.35; dw,dd,h=dims[i]; fw,fd=(dd,dw) if rot90 else (dw,dd)
            s=rng.uniform(.56,.82); sz=s*rng.uniform(1.10,1.55)
            px,py=x+fw*s/2-240,y-3200; c,q=math.cos(math.radians(34)),math.sin(math.radians(34)); in_plinth=abs(px*c+py*q)<590 and abs(-px*q+py*c)<455
            bx=x+fw*s/2; blocked=abs(bx-avenue(y))<fw*s/2+6 or any(abs(bx-kx)<kw+fw*s/2 and abs(y-ky)<kd+fd*s/2 for kx,ky,kw,kd in keepout)
            if rng.random()>.035 and not in_plinth and not blocked: pts.append((x+fw*s/2, y+rng.uniform(-3,3)+ang*(x-mid), basin_z(y), i, (math.pi/2 if rot90 else 0)+rng.choice((0,math.pi))+ang+rng.uniform(-.03,.03), s, sz, rng.random(), h*sz))
            x+=fw*s+(rng.uniform(1.2,3.5) if rng.random()>.10 else rng.uniform(7,15)); rowd=max(rowd,min(fd*s,30))
        y+=rowd*.86+(2.0 if rng.random()>.16 else 11)
    return np.array(pts)

def instancer(pts, proto_col, col, f0_prop='city_build_override', dur=20, spread=32):
    me=bpy.data.meshes.new('City_Points'); me.from_pydata(pts[:,:3].tolist(),[],[]); n=len(pts)
    def at(nm,ty,vals): a=me.attributes.new(nm,ty,'POINT'); a.data.foreach_set('vector' if ty=='FLOAT_VECTOR' else 'value',np.asarray(vals).ravel())
    at('proto','INT',pts[:,3].astype(np.int32)); at('rot','FLOAT',pts[:,4]); at('scl','FLOAT_VECTOR',np.stack([pts[:,5],pts[:,5],pts[:,6]],1).astype(np.float32)); at('seed','FLOAT',pts[:,7]); at('hgt','FLOAT',pts[:,8])
    d=(pts[:,1]-pts[:,1].min())/np.ptp(pts[:,1]); at('delay','FLOAT',np.clip(d*.82+.18*pts[:,7],0,1))
    ob=bpy.data.objects.new('City_Instances',me); col.objects.link(ob)
    ng=bpy.data.node_groups.new('GN_City_Rise','GeometryNodeTree'); I=ng.interface
    I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); sb=I.new_socket('Build Start',in_out='INPUT',socket_type='NodeSocketFloat'); sb.default_value=-1000; I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g=G(ng); gi=g.n('NodeGroupInput'); go=g.n('NodeGroupOutput'); L=ng.links.new
    def named(nm,ty): x=g.n('GeometryNodeInputNamedAttribute',data_type=ty); x.inputs['Name'].default_value=nm; return x.outputs['Attribute']
    ci=g.n('GeometryNodeCollectionInfo',transform_space='ORIGINAL'); ci.inputs['Collection'].default_value=proto_col; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    iop=g.n('GeometryNodeInstanceOnPoints'); L(gi.outputs['Geometry'],iop.inputs['Points']); L(ci.outputs[0],iop.inputs['Instance']); iop.inputs['Pick Instance'].default_value=True; L(named('proto','INT'),iop.inputs['Instance Index'])
    cx=g.n('ShaderNodeCombineXYZ'); L(named('rot','FLOAT'),cx.inputs[2]); e2r=g.n('FunctionNodeEulerToRotation'); L(cx.outputs[0],e2r.inputs[0]); L(e2r.outputs[0],iop.inputs['Rotation']); L(named('scl','FLOAT_VECTOR'),iop.inputs['Scale'])
    fr=g.n('GeometryNodeInputSceneTime').outputs['Frame']
    t=g.math('DIVIDE',g.math('SUBTRACT',g.math('SUBTRACT',fr,gi.outputs['Build Start']),g.math('MULTIPLY',named('delay','FLOAT'),spread)),dur,True)
    ease=g.math('POWER',g.math('SUBTRACT',1.0,t),3.0); dz=g.math('MULTIPLY',ease,g.math('MULTIPLY',g.math('ADD',named('hgt','FLOAT'),12.0),-1.0))
    tz=g.n('ShaderNodeCombineXYZ'); g.set(tz.inputs[2],dz); tr=g.n('GeometryNodeTranslateInstances'); L(iop.outputs[0],tr.inputs['Instances']); L(tz.outputs[0],tr.inputs['Translation']); tr.inputs['Local Space'].default_value=False
    st=g.n('GeometryNodeStoreNamedAttribute',data_type='FLOAT',domain='INSTANCE'); L(tr.outputs[0],st.inputs['Geometry']); st.inputs['Name'].default_value='b_seed'; L(named('seed','FLOAT'),st.inputs['Value']); L(st.outputs[0],go.inputs[0])
    md=ob.modifiers.new('CityRise','NODES'); md.node_group=ng; getattr(md.properties.inputs,sb.identifier).value=-1000.0
    fc=ob.driver_add(f'modifiers["CityRise"].properties.inputs.{sb.identifier}.value'); dr=fc.driver; dr.type='AVERAGE'; v=dr.variables.new(); v.type='SINGLE_PROP'; tg=v.targets[0]; tg.id_type='SCENE'; tg.id=bpy.context.scene; tg.data_path=f'["{f0_prop}"]'; tg.use_fallback_value=True; tg.fallback_value=-1000.0
    return ob
```

### `scene.py`

<!-- file: scene.py -->
```python
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
from kernel import *; from mats import *; import city

# ---------------- citadel ----------------
def citadel(col, M, loc=(240,3200,45), yaw=math.radians(34), H=1360.0):
    rng=random.Random(11); mb=MB()
    def face(style):
        def f(L,h,side):
            uc={0.0,L}; zc={0.0,h}; R=[]                         # R = (u0,u1,z0,z1,depth,mat), later wins
            def add(u0,u1,z0,z1,d,m=0):
                u0,u1,z0,z1=max(0,u0),min(L,u1),max(0,z0),min(h,z1)
                if u1-u0>.5 and z1-z0>.5: R.append((u0,u1,z0,z1,d,m)); uc.update((u0,u1)); zc.update((z0,z1))
            e=L*.035
            cols=[e]; 
            while cols[-1]<L-e-50: cols.append(cols[-1]+rng.choice((70,95,150,210))*rng.uniform(.85,1.15))
            cols[-1]=L-e
            z=14.0
            while z<h-20:                                         # panel courses 38-85 m tall, random relief
                dz=rng.choice((70,105,160,230))*rng.uniform(.85,1.15)
                for a,b in zip(cols[:-1],cols[1:]):
                    add(a+1.4,b-1.4,z+1.6,min(z+dz-1.6,h-14),-rng.choice((0,1.0,2.4,5.0,9.0)))
                    if rng.random()<.45: q=rng.uniform(.3,.7); add(a+1.4,b-1.4,z+dz*q-1.1,z+dz*q+1.1,-3.2)
                    if rng.random()<.30: zz=z+dz*rng.uniform(.15,.6); add(a+(b-a)*rng.uniform(.1,.5),a+(b-a)*rng.uniform(.55,.9),zz,zz+dz*.22,-13,0)
                add(0+e,L-e,z+dz-1.6,z+dz+1.6,-5.5,0); z+=dz
            for a in cols[1:-1]: add(a-1.5,a+1.5,10,h-14,-6.0,0)       # vertical seams
            for fz in style.get('ribs',()):                        # structural scale ribs: tight stacked bands
                for k in range(7): add(e*2,L-e*2,h*fz+k*9,h*fz+k*9+4.5,-7.5,1 if k%2 else 0)
            for fu,w,d in style.get('flutes',()): add(L*fu-w/2,L*fu+w/2,0 if style.get('through') else 26,h-10,-d,0); add(L*fu-w*.17,L*fu+w*.17,30,h-24,-d-14,1)
            for fu,fz,w,hh in style.get('gates',()):
                add(L*fu-w/2-10,L*fu+w/2+10,h*fz-8,h*fz+hh+16,-16,0); add(L*fu-w/2,L*fu+w/2,h*fz,h*fz+hh,-70,1)
                for k in range(5): add(L*fu-w/2+w*(k+.35)/5,L*fu-w/2+w*(k+.55)/5,h*fz+hh*.30,h*fz+hh*.36,-69,2)
            for _ in range(style.get('slits',0)):
                u,zz=rng.uniform(.08,.9)*L,rng.uniform(.06,.9)*h; add(u,u+rng.uniform(3,5),zz,zz+rng.uniform(14,34),-9,1)
            uc,zc=sorted(uc),sorted(zc); uc=[u for i,u in enumerate(uc) if i==0 or u-uc[i-1]>.3]; zc=[u for i,u in enumerate(zc) if i==0 or u-zc[i-1]>.3]
            U=np.array(uc); Z=np.array(zc); cu=(U[1:]+U[:-1])/2; cz=(Z[1:]+Z[:-1])/2; D=np.zeros((len(cu),len(cz))); MM=np.zeros_like(D)
            for u0,u1,z0,z1,d,m in R:
                k=np.ix_((cu>u0)&(cu<u1),(cz>z0)&(cz<z1)); D[k]=d; MM[k]=m
            return list(U),list(Z),D,MM
        return f
    # plan is in Citadel space; near corner points at camera after yaw. (centre),(w,d),z0,z1,batter
    # D1 read: leaning mass, twin lit slabs split by one deep flute, broad shaded flank, black waist, flared plinth, flat crown
    tier(mb,(0,0),1150,880,-60,238,(.30,.30,.30,.30),face(dict(flutes=[(.30,58,60),(.72,44,50)],gates=[(.50,.12,110,95)],ribs=(.70,),slits=10)),(10,14),0)
    tier(mb,(0,0),965,700,214,266,0.0,face(dict(ribs=(.12,))),(6,10),1)
    tier(mb,(40,30),960,690,258,1240,(.20,.27,.16,.16),face(dict(flutes=[(.40,46,75),(.80,34,55)],gates=[(.60,.02,80,120)],ribs=(.34,.655),slits=26)),(12,16),0)
    tier(mb,(-330,-190),330,360,240,1300,(.215,-.10,.165,-.05),face(dict(flutes=[(.72,26,45)],ribs=(.655,),slits=8)),(12,12),0)
    tier(mb,(-330,215),330,330,240,1270,(.215,-.10,-.05,.165),face(dict(ribs=(.655,),slits=8)),(12,12),0)
    tier(mb,(95,-120),400,460,252,1360,(.03,.20,.185,.02),face(dict(flutes=[(.66,30,50)],gates=[(.30,.02,52,86)],ribs=(.50,.80),slits=14)),(14,14),0)
    tier(mb,(120,150),300,300,1180,1335,(.05,.22,.0,.1),face(dict(slits=3)),(10,12),0)
    for k,(x,y,w,d,h) in enumerate([(-600,-430,150,120,150),(560,-440,170,130,190),(-120,-520,260,90,120),(300,-540,120,80,95),(-640,60,130,260,170)]): tier(mb,(x,y),w,d,-60,h,.16,face(dict(slits=5)),(5,7),3)
    o=mb.build('Citadel',M,col); o.location=loc; o.rotation_euler=(0,0,yaw); return o

# ---------------- stratified canyon butte ----------------
def butte(name, col, mat, R=(120,80), H=150, seed=0, nt=520, nz=210):
    rng=np.random.default_rng(seed); th=np.linspace(0,2*np.pi,nt,endpoint=False); zz=np.linspace(0,1,nz)
    edges=np.sort(rng.beta(1.1,1.0,38)); hard=rng.normal(0,.7,39)
    T,Z=np.meshgrid(th,zz,indexing='ij'); c=np.stack([np.cos(T).ravel(),np.sin(T).ravel(),Z.ravel()],1)
    lay=Z.ravel()+.018*fbm(c*np.array([2,2,1]),1.3,3,seed); k=np.searchsorted(edges,lay)
    lo=np.concatenate([[0],edges])[k]; hi=np.concatenate([edges,[1]])[k]; f=np.clip((lay-lo)/np.maximum(hi-lo,1e-3),0,1); lens=np.sin(np.pi*f)**.45
    ledge=hard[k]*1.5+lens*1.15                                           # rounded, differentially eroded beds
    base=1+.20*fbm(c*np.array([1,1,0]),1.15,3,seed+1); fins=np.abs(fbm(np.stack([c[:,0]*2.3,c[:,1]*2.3,c[:,2]*.28],1),1.0,4,seed+2)); fins=(.5-np.minimum(fins*1.9,.5))   # deep vertical clefts
    crv=np.abs(fbm(np.stack([c[:,0]*6.5,c[:,1]*6.5,c[:,2]*.7],1),1.0,3,seed+8)); r0=base-.24*smooth(.18,.5,fins)*(1-.45*Z.ravel())-.055*smooth(.10,0,crv); talus=.34*(1-smooth(0,.30,Z.ravel()))**1.6; round_top=.22*smooth(.80,1,Z.ravel())**2
    P=np.stack([np.cos(T).ravel()*R[0],np.sin(T).ravel()*R[1],Z.ravel()*H],1); s=(r0+talus-round_top-.10*Z.ravel())
    P[:,:2]*=s[:,None]; n=np.stack([np.cos(T).ravel(),np.sin(T).ravel()],1); wall=smooth(.12,.30,Z.ravel())
    P[:,:2]+=n*((ledge*wall+3.2*fbm(P,.05,4,seed+3)+2.0*fbm(P*np.array([1,1,1.7]),.13,5,seed+4))[:,None]); P[:,2]+=1.6*fbm(P,.04,3,seed+5)
    i=np.arange(nt)[:,None]*nz+np.arange(nz-1)[None,:]; j=((np.arange(nt)+1)%nt)[:,None]*nz+np.arange(nz-1)[None,:]
    F=np.stack([i,j,j+1,i+1],-1).reshape(-1,4); top=P.reshape(nt,nz,3)[:,-1]; cen=top.mean(0); V=[P]; rings=9; off=len(P); prev=np.arange(nt)*nz+nz-1; FF=[F]
    for q in range(1,rings+1):
        t=q/rings; ring=top*(1-t*.985)+cen*(t*.985); ring[:,2]+=3.0*math.sin(t*1.57)+1.3*fbm(ring,.06,3,seed+6); V.append(ring); cur=np.arange(nt)+off; off+=nt
        a=np.arange(nt); b=(a+1)%nt; FF.append(np.stack([prev[a],prev[b],cur[b],cur[a]],1)); prev=cur
    return mesh_obj(name,np.concatenate(V),np.concatenate(FF),[mat],col,None,True)

# ---------------- terrace ----------------
PAR=(math.radians(-14),(2.0,2.5))
def par_local(x,y):
    a,(cx,cy)=PAR; dx,dy=x-cx,y-cy; return dx*math.cos(a)+dy*math.sin(a), -dx*math.sin(a)+dy*math.cos(a)
def terrace(col, M_stone, M_sand, M_floor, z=160.0, sand_res=.045):
    rng=random.Random(5); a,(cx,cy)=PAR; W=lambda u,v:(cx+u*math.cos(a)-v*math.sin(a), cy+u*math.sin(a)+v*math.cos(a))
    u=-14.2; i=0; posts=(-5.6,3.9)
    while u<15:
        post=any(abs(u-p)<.9 for p in posts); L=1.5 if post else rng.uniform(2.7,3.9)
        nxt=min([p for p in posts if p>u+.9] or [99]); L=nxt-u if (not post and u+L>nxt-1.2) else L
        h=1.42 if post else 1.12+rng.uniform(-.03,.03); d=1.5 if post else 1.12; x,y=W(u+L/2,.0)
        worn_block(f'Parapet_{i:02d}',(L-rng.uniform(.012,.035),d,h+.3),[M_stone],col,(x,y,z+h/2-.15),a+rng.uniform(-.008,.008),.03,(.010,.032),.10,.009,seed=i); u+=L; i+=1
    k=0
    for r in range(8):
        u=-14+rng.uniform(-1,0)
        while u<14:
            L=rng.uniform(1.7,3.3); x,y=W(u+L/2,-1.75-r*2.15)
            if not (3.0<x<8.2 and -7.2<y<-2.6):
                o=worn_block(f'Slab_{k:03d}',(L-.02,2.13,.35),[M_floor],col,(x,y,z-.175+rng.uniform(-.012,.012)),a,.07,(.008,.022),.045,.004,seed=100+k); o.rotation_euler[0]=rng.uniform(-.004,.004)
            u+=L; k+=1
    for q in range(9):                                                                  # stair flight dropping away to camera-right, D1 bottom-right
        worn_block(f'Stair_{q}',(.44,3.1,.36),[M_stone],col,(3.55+q*.42,-3.9-q*.10,z-.10-q*.17),a,.04,(.02,.05),.10,seed=300+q)
    for q,(px,py,sx,sy,sz,rr) in enumerate([(2.55,-4.6,1.15,2.6,.78,-.24),(-5.2,-3.9,1.3,2.9,1.02,-.24),(-7.4,-5.6,3.6,1.05,.95,-.24),(.2,-6.6,4.0,1.0,.80,-.34),(-3.3,-5.7,3.2,1.0,.80,-.12)]): worn_block(f'InnerWall_{q}',(sx,sy,sz),[M_stone],col,(px,py,z+sz/2-.05),rr,.04,(.02,.07),.13,seed=400+q)
    # under-structure so the camera never sees a floating slab
    mb=MB(); tier(mb,(0,-9),40,22.5,0,z-.36,.05,plain,(.1,.5),0); mb.build('Rampart_Mass',[M_stone],col)
    # packed dust 3 cm down in the joints: open 35 cm slots rendered as black sticks lying on the floor. Leaves the stairwell clear.
    jb=MB()
    for u0,u1,v0,v1 in((-15,2.1,-19,-.4),(2.1,13,-3.3,-.4)): jb.quad(*[(*W(u,v),z-.028) for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))],0)
    jb.build('Joint_Dust',[M_floor],col)
    # wind-packed sand: drift against the lee of the parapet, tongues on paving, real ripples where deep
    X,Y=np.meshgrid(np.arange(-13,13,sand_res),np.arange(-15,3.6,sand_res),indexing='ij'); P=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],1)
    lu,lv=par_local(P[:,0],P[:,1]); dist=np.maximum(-lv-.55,0); n1=fbm(P,.28,4,21); n2=fbm(P*np.array([1,.55,1]),.75,4,22)
    # tongues follow the wind (long along it, thin across it); isotropic noise gave star-shaped puddles
    wa=P[:,0]*.94+P[:,1]*.34; wc=-P[:,0]*.34+P[:,1]*.94; n3=fbm(np.stack([wa*.20,wc*.95,0*wa],1),1.0,4,23)
    # main drift starts right of the figure: the 4.5 m shadow climbing a dune read as a tentacle
    h=(.13+.46*smooth(.9,2.9,lu)+.36*smooth(-3.2,-4.6,lu))*np.exp(-dist/1.15)*smooth(-.45,.30,n1+.25*np.sin(lu*.55+1.0))+.13*smooth(-.10,.42,n3+.25*n1)*np.exp(-dist/7)+.20*smooth(4,9,P[:,0]-.25*P[:,1])*smooth(-.5,.3,n2)-.022
    deep=smooth(.02,.12,h); wp=P[:,0]*.94+P[:,1]*.34+.22*fbm(P,.8,3,31)+.05*fbm(P,3.1,2,32); ph=wp/.155*2*np.pi; rip=(np.sin(ph)+.32*np.sin(2*ph+.9))*.0115*(.55+.45*fbm(P,.6,2,33)); h=h+rip*deep+.012*fbm(P,2.2,3,34)*deep
    P[:,2]=h; nx,ny=X.shape; idx=np.arange(nx*ny).reshape(nx,ny); Q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); keep=(h[Q].max(1)>-.006); Q=Q[keep]
    used=np.unique(Q); re=np.full(nx*ny,-1); re[used]=np.arange(len(used)); o=mesh_obj('Sand_Drifts',P[used],re[Q],[M_sand],col,None,True); o.location.z=z
    at=o.data.attributes.new('sand_h','FLOAT','POINT'); at.data.foreach_set('value',h[used].astype(np.float32)); return o     # thickness drives the feathered edge

# ---------------- ships ----------------
def ship(name, col, M, kind, L):
    mb=MB(); 
    def box(x,y,z,l,w,h,b=.12,m=0):
        bx,by=min(b,.35*l/h),min(b,.35*w/h); p=min(h*.06,w*.08,l*.08); tier(mb,(x,y),l,w,z,z+h,(bx,bx,by,by),plain,(p,p),m)
    def loft(prof, n=20):
        R=[]; 
        for x,ry,rz,zc in prof: R.append([(x*L,ry*L*math.copysign(abs(math.cos(t))**.75,math.cos(t)),zc*L+rz*L*math.copysign(abs(math.sin(t))**.9,math.sin(t))) for t in np.linspace(0,2*np.pi,n,endpoint=False)])
        for a,b in zip(R[:-1],R[1:]):
            for i in range(n): j=(i+1)%n; mb.quad(a[i],b[i],b[j],a[j],0)
    if kind=='lighter':
        loft([(-.5,.004,.004,.01),(-.47,.07,.03,.01),(-.36,.13,.065,.005),(-.05,.165,.085,0),(.25,.15,.075,0),(.42,.09,.05,-.005),(.5,.02,.015,-.01)])
        box(-.02*L,0,-.125*L,.52*L,.13*L,.055*L); 
        for i in range(5): box((-.24+i*.11)*L,0,-.150*L,.06*L,.20*L,.022*L,.05,1)
        for s in(-1,1): box(-.33*L,s*.17*L,-.03*L,.17*L,.05*L,.05*L); box(-.42*L,s*.17*L,-.02*L,.03*L,.036*L,.03*L,0,1)
        box(-.40*L,0,.05*L,.13*L,.016*L,.095*L,.25); box(.22*L,0,.066*L,.09*L,.07*L,.022*L,.3,1)
    else:
        loft([(-.62,.006,.008,.03),(-.30,.022,.024,.02),(-.05,.075,.075,0),(.18,.095,.085,-.005),(.33,.07,.06,-.02),(.42,.012,.012,-.035)],14)
        for s in(-1,1): box(0,s*.10*L,.02*L,.14*L,.05*L,.05*L,.1); box(.05*L,s*.07*L,-.12*L,.012*L,.012*L,.09*L,0); box(-.58*L,s*.05*L,.03*L,.07*L,.09*L,.006*L,0)
        for s in(-1,1):
            for q,sw in enumerate((-.42,-.14,.12,.36)):
                r=Vector((.03*L-q*.022*L,s*.11*L,.06*L)); t=r+Vector((math.sin(sw)*.62*L,s*math.cos(sw)*.62*L,(.05+.03*q)*L)); w=Vector((math.cos(sw),-s*math.sin(sw),0))*.017*L
                mb.quad(tuple(r-w),tuple(t-w*.5),tuple(t+w*.5),tuple(r+w),1)
    return mb.build(name,M,col)

# ---------------- light, sky, air ----------------
def light_rig(s, el=22.0, az=-58.0, energy=4.6, angle=.53, sky=.10, aerosol=4.0, air=1.0, ozone=1.0, alt=300, tint=(1.0,.93,.82), fill_tint=(1.0,.86,.70), cam_sat=.42, cam_gain=1.7, horizon=(1.65,1.45,1.12), col=None):
    d=bpy.data.lights.new('DesertSun','SUN'); d.energy=energy; d.angle=math.radians(angle); d.color=(1.0,.80,.58); o=bpy.data.objects.new('DesertSun',d); (col or s.collection).objects.link(o)
    o.rotation_euler=(math.radians(90-el),0,math.radians(az)); bpy.context.view_layer.update(); L=(o.rotation_euler.to_matrix()@Vector((0,0,-1))).normalized()
    w=bpy.data.worlds.new('Arrakeen_Sky'); s.world=w; g=G(w.node_tree); w.node_tree.nodes.clear(); out=g.n('ShaderNodeOutputWorld'); sk=g.n('ShaderNodeTexSky'); sk.sky_type='MULTIPLE_SCATTERING'
    sk.sun_disc=False; sk.sun_elevation=math.radians(el); sk.sun_rotation=math.atan2(-L.x,-L.y)%(2*math.pi)   # derive from lamp, never type twice
    sk.altitude=alt; sk.air_density=air; sk.aerosol_density=aerosol; sk.ozone_density=ozone
    lp=g.n('ShaderNodeLightPath'); hs=g.n('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=cam_sat; hs.inputs['Value'].default_value=cam_gain; g.set(hs.inputs['Color'],sk.outputs[0]); sz=g.n('ShaderNodeSeparateXYZ'); g.set(sz.inputs[0],g.n('ShaderNodeTexCoord').outputs['Generated']); cam=g.mix(1.0,g.mix(1.0,hs.outputs[0],(*tint,1),'MULTIPLY'),g.mix(g.ramp(sz.outputs[2],0,.42),(*horizon,1),(1,1,1,1)),'MULTIPLY'); fil=g.mix(1.0,sk.outputs[0],(*fill_tint,1),'MULTIPLY'); c=g.mix(lp.outputs['Is Camera Ray'],fil,cam)
    b=g.n('ShaderNodeBackground'); g.set(b.inputs['Color'],c); b.inputs['Strength'].default_value=sky; w.node_tree.links.new(b.outputs[0],out.inputs['Surface']); return o,L

def gobo(col, L, h, keys, size=(2600,2600), cover=.5, soft=.16, scale=.0011, seed=0):
    """Plane at height h. keys={frame:(x,y,z)} = where the SHADOW centre must land; back-projected up the sun ray."""
    me=bpy.data.meshes.new('Cloud_Gobo'); a,b=size[0]/2,size[1]/2; me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('Cloud_Gobo',me); col.objects.link(o)
    m=bpy.data.materials.new('M_Gobo'); g=G(m.node_tree); m.node_tree.nodes.clear(); out=g.n('ShaderNodeOutputMaterial'); tr=g.n('ShaderNodeBsdfTransparent'); tc=g.n('ShaderNodeTexCoord').outputs['Object']
    n=g.noise(g.vmul(tc,(1,1,1),(seed*13.1,seed*7.7,0)),scale,5,.52); ln=g.n('ShaderNodeVectorMath',operation='LENGTH'); g.set(ln.inputs[0],g.vmul(tc,(1/a,1/b,1))); edge=g.ramp(ln.outputs['Value'],.55,.98,1,0)
    k=g.math('MULTIPLY',g.ramp(n,cover-soft,cover+soft),edge); t=g.math('SUBTRACT',1.0,g.math('MULTIPLY',k,.86)); cc=g.n('ShaderNodeCombineColor'); [g.set(cc.inputs[i],t) for i in range(3)]
    g.set(tr.inputs['Color'],cc.outputs[0]); m.node_tree.links.new(tr.outputs[0],out.inputs['Surface']); me.materials.append(m)
    o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_volume_scatter=False; o['cinema_is_atmosphere']=True
    for f,p in keys.items(): o.location=Vector(p)-L*((h-p[2])/-L.z); o.keyframe_insert('location',frame=f)
    return o
def linear(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'

def vdb(name, col, path, loc, width, mat, rotz=0, squash=1.0, drift=None):
    # loc is an anchor, NOT the visible centre: each CloudPack grid has its own origin. Check bound_box before moving one.
    v=bpy.data.volumes.new(name); v.filepath=path; v.materials.append(mat); o=bpy.data.objects.new(name,v); col.objects.link(o); k=width/500.0   # pack: ~300 x 470 x 165 voxels at 1 m
    ctr=Vector((205,340,95)); R=Matrix.Rotation(rotz,4,'Z')@Matrix.Diagonal((k,k,k*squash,1)); o.matrix_world=Matrix.Translation(Vector(loc))@R@Matrix.Translation(-ctr); o['cinema_is_atmosphere']=True
    if drift:
        o.keyframe_insert('location',frame=1); o.location=o.location+Vector(drift); o.keyframe_insert('location',frame=240); linear(o)
    return o
def haze_box(name, col, mat, c, size):
    mb=MB(); x,y,z=[q/2 for q in size]; p=[(sx*x,sy*y,sz*z) for sz in(-1,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    for q in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): mb.quad(*[p[i] for i in q])
    o=mb.build(name,[mat],col); o.location=c; o['cinema_is_atmosphere']=True; return o

def basin(col, mat):
    ys=np.concatenate([np.arange(-400,3400,14),np.geomspace(3400,26000,60)]); xs=np.concatenate([-np.geomspace(1500,14000,26)[::-1],np.arange(-1490,1500,14),np.geomspace(1500,14000,26)])
    X,Y=np.meshgrid(xs,ys,indexing='ij'); P=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],1); P[:,2]=np.where(P[:,1]<3300,np.maximum(0,(P[:,1]-900)*.028),67)
    hw=np.interp(P[:,1],[60,300,520,760,1150,1700,2400,3000],[150,125,104,185,360,600,860,1080]); out=smooth(1.0,1.5,np.abs(P[:,0]-.02*P[:,1])/hw); far=smooth(3800,9000,P[:,1])
    P[:,2]+=out*(10*fbm(P,.004,4,51)+4*fbm(P,.02,3,52))+far*(34*np.maximum(0,fbm(P*np.array([1,.5,1]),.0011,4,53)))
    n0,n1=X.shape; i=np.arange(n0*n1).reshape(n0,n1); return mesh_obj('Basin_Floor',P,np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4),[mat],col,None,True)
```

### `figure.py`

<!-- file: figure.py -->
```python
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))   # Blender does not add the script folder, so a standalone bake could not find kernel.py
import bpy, math, struct, time
import numpy as np
from kernel import *
def _capsule(a,b,r0,r1,n=20,m=10):
    a,b=np.array(a,float),np.array(b,float); ax=b-a; L=np.linalg.norm(ax); w=ax/L; u=np.cross(w,[0,1,0] if abs(w[1])<.9 else [1,0,0]); u/=np.linalg.norm(u); v=np.cross(w,u); rows=[]
    for t in np.linspace(-math.pi/2,0,m): rows.append((a+w*math.sin(t)*r0, r0*math.cos(t)))
    for t in np.linspace(0,math.pi/2,m): rows.append((b+w*math.sin(t)*r1, r1*math.cos(t)))
    th=np.linspace(0,2*np.pi,n,endpoint=False); V=np.concatenate([c+np.outer(np.cos(th),u)*max(r,1e-4)+np.outer(np.sin(th),v)*max(r,1e-4) for c,r in rows]); k=len(rows)
    i=np.arange(k-1)[:,None]*n+np.arange(n)[None,:]; j=np.arange(k-1)[:,None]*n+(np.arange(n)+1)[None,:]%n; return V,np.stack([i,j,j+n,i+n],-1).reshape(-1,4)
def _body(col):
    parts=[((-.10,.0,.10),(-.095,0,.88),.062,.085),((.11,.05,.10),(.095,0,.88),.062,.085),((0,0,.90),(0,-.01,1.33),.150,.165),((-.17,-.01,1.40),(.17,-.01,1.40),.075,.075),((0,.005,1.45),(0,.015,1.56),.060,.060),((0,.02,1.655),(0,.028,1.70),.098,.100),
           ((-.21,-.01,1.38),(-.255,.02,1.10),.058,.048),((.21,-.01,1.38),(.265,.03,1.10),.058,.048),((-.255,.02,1.10),(-.215,.13,.90),.046,.038),((.265,.03,1.10),(.235,.12,.88),.046,.038)]
    V,F,o=[],[],0
    for p in parts: v,f=_capsule(*p); V.append(v); F.append(f+o); o+=len(v)
    b=mesh_obj('Fig_Body',np.concatenate(V),np.concatenate(F),[],col,None,True); md=b.modifiers.new('vox','REMESH'); md.mode='VOXEL'; md.voxel_size=.026; return b
def _sheet(name,prof,col,nt=112,pleat=0,npl=17,slit=None,seed=0):
    """prof: list of (z, rx, ry, yoff). Pleats add real circumference -> the solver turns it into folds."""
    P=np.array(prof,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))]); ns=int(s[-1]/.021); q=np.linspace(0,s[-1],ns); Z,RX,RY,YO=[np.interp(q,s,P[:,i]) for i in range(4)]
    th=np.linspace(0,2*np.pi,nt,endpoint=False); T,I=np.meshgrid(th,np.arange(ns)); fl=smooth(0.05,.45,q/s[-1])[I]; rng=np.random.default_rng(seed); ph=rng.uniform(0,6.28,4)
    k=1+pleat*fl*(np.sin(npl*T+ph[0]+.8*np.sin(3*T+ph[1]))+.45*np.sin((npl*1.7//1)*T+ph[2])); V=np.stack([np.cos(T)*RX[I]*k,np.sin(T)*RY[I]*k+YO[I],Z[I]],-1).reshape(-1,3)
    i=np.arange(ns-1)[:,None]*nt+np.arange(nt)[None,:]; j=np.arange(ns-1)[:,None]*nt+(np.arange(nt)+1)[None,:]%nt; F=np.stack([i+nt,j+nt,j,i],-1).reshape(-1,4)
    return mesh_obj(name,V,F,[],col,None,True),Z[I].ravel()
def simulate(out_dir, preroll=70, frames=240, wind=9.0, seed=3):
    s=bpy.context.scene; s.render.fps=24; col=bpy.data.collections.new('FigSim'); s.collection.children.link(col); b=_body(col); b.modifiers.new('c','COLLISION'); b.collision.thickness_outer=.008; b.collision.cloth_friction=18
    robe,zr=_sheet('Fig_Robe',[(1.47,.085,.075,.0),(1.43,.17,.105,-.005),(1.37,.240,.135,-.005),(1.10,.265,.175,0),(.70,.295,.235,0),(.055,.36,.34,-.03)],col,pleat=.075,npl=15,seed=1)
    cowl,zc=_sheet('Fig_Cowl',[(1.822,.004,.004,.0),(1.812,.055,.065,.005),(1.765,.112,.125,.005),(1.68,.132,.145,.0),(1.58,.122,.130,-.012),(1.50,.128,.112,-.018),(1.455,.195,.138,-.015),(1.39,.275,.182,-.01),(1.15,.315,.235,-.02),(.62,.36,.33,-.07)],col,pleat=.06,npl=13,seed=2)
    for o,z,pin in((robe,zr,(1.36,1.41)),(cowl,zc,(1.50,1.60))):
        vg=o.vertex_groups.new(name='pin'); w=smooth(*pin,z)
        for i,x in enumerate(w):
            if x>.001: vg.add([i],float(x),'REPLACE')
        c=o.modifiers.new('cloth','CLOTH'); q=c.settings; q.quality=5; q.mass=.30; q.tension_stiffness=q.compression_stiffness=18; q.shear_stiffness=6; q.bending_stiffness=.22; q.tension_damping=q.compression_damping=6; q.air_damping=1.4; q.vertex_group_mass='pin'
        cs=c.collision_settings; cs.use_collision=True; cs.distance_min=.006; cs.collision_quality=2; cs.use_self_collision=False; cs.self_distance_min=.004; c.point_cache.frame_start=1; c.point_cache.frame_end=preroll+frames+2
    for nm,ty,st,lo in(('W','WIND',wind,(-3,-2,1.0)),('Tu','TURBULENCE',wind*.55,(0,0,1))):
        e=bpy.data.objects.new(nm,None); col.objects.link(e); e.location=lo; e.rotation_euler=(math.radians(90),0,math.radians(-62)); bpy.context.view_layer.objects.active=e; bpy.context.view_layer.update()
        with bpy.context.temp_override(object=e,active_object=e): bpy.ops.object.forcefield_toggle()
        e.field.type=ty; e.field.strength=st; e.field.noise=1.2; 
        if ty=='TURBULENCE': e.field.size=.7; e.field.flow=.4
        else: e.field.strength=st; [ (setattr(e.field,'strength',v),e.field.keyframe_insert('strength',frame=f)) for f,v in((1,.1),(preroll-10,wind*.5),(preroll+60,wind*1.15),(preroll+130,wind*.55),(preroll+200,wind*1.3),(preroll+240,wind*.8)) ]
    s.frame_start,s.frame_end=1,preroll+frames+2; data={robe.name:[],cowl.name:[]}; t=time.time()
    for f in range(1,preroll+frames+3):
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
        if f%20==0: print('T frame',f,'%.0fs'%(time.time()-t),flush=True)
        if f>=preroll:
            for o in(robe,cowl): me=o.evaluated_get(dg).data; a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); data[o.name].append(a.reshape(-1,3).copy())
    import os; os.makedirs(out_dir,exist_ok=True)
    for o in(robe,cowl):
        D=np.stack(data[o.name]); np.savez_compressed(f'{out_dir}/{o.name}.npz',rest=D[0],faces=np.array([p.vertices[:] for p in o.data.polygons]))
        with open(f'{out_dir}/{o.name}.pc2','wb') as fh: fh.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,D.shape[1],0.0,1.0,D.shape[0])); fh.write(D.astype('<f4').tobytes())
        print('T cloth',o.name,D.shape,'max step mm %.1f'%(np.abs(np.diff(D,axis=0)).max()*1000),'z range',D[...,2].min().round(3),D[...,2].max().round(3))
    dg=bpy.context.evaluated_depsgraph_get(); bm=b.evaluated_get(dg).data; np.savez_compressed(f'{out_dir}/Fig_Body.npz',rest=np.array([v.co[:] for v in bm.vertices]),faces=np.array([list(p.vertices)+([p.vertices[-1]] if len(p.vertices)==3 else []) for p in bm.polygons]))
    print('T sim %.1fs'%(time.time()-t))
def place(out_dir, col, M_robe, M_cowl, M_dark, loc, rot):
    e=bpy.data.objects.new('Hero_Figure',None); col.objects.link(e); e.location=loc; e.rotation_euler=(0,0,rot)
    for n,m in(('Fig_Robe',M_robe),('Fig_Cowl',M_cowl),('Fig_Body',M_dark)):
        d=np.load(f'{out_dir}/{n}.npz'); o=mesh_obj(n,d['rest'],d['faces'],[m],col,None,True); o.parent=e
        if n=='Fig_Robe': vg=o.vertex_groups.new(name='show'); vg.add([i for i,v in enumerate(d['rest']) if v[2]<.80],1.0,'REPLACE')
        if n!='Fig_Body':
            c=o.modifiers.new('Cache','MESH_CACHE'); c.cache_format='PC2'; c.filepath=f'{out_dir}/{n}.pc2'; c.frame_start=1; c.frame_scale=1; c.interpolation='LINEAR'
            
            if n=='Fig_Robe': mk=o.modifiers.new('HideTop','MASK'); mk.vertex_group='show'
            k=o.modifiers.new('Thick','SOLIDIFY'); k.thickness=.006; k.offset=0; u=o.modifiers.new('Sub','SUBSURF'); u.levels=u.render_levels=1
    for sx,ry in((-.10,.0),(.11,.05)): b=worn_block(f'Boot_{sx}',(.105,.29,.11),[M_dark],col,(0,0,0),0,.012,(.03,.045),0,.002,seed=9); b.parent=e; b.location=(sx,ry+.05,.055)
    return e
if __name__=='__main__':
    import os, sys
    bpy.ops.wm.read_factory_settings(use_empty=True); simulate(sys.argv[-1], frames=int(os.environ.get('FR','240')))
```

### `build_hero_arrakeen.py`

<!-- file: build_hero_arrakeen.py -->
```python
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import bpy, json, math, time, random, argparse
from kernel import *; from mats import *; import city; from scene import *
A=argparse.ArgumentParser(); A.add_argument('--out',default=str(SHOT/'shot_01_arrakeen_hero.blend')); A.add_argument('--fig-cache',default=str(RAW/'fig_cache')); A.add_argument('--camera',default='cam_a_crane_rise'); A.add_argument('--no-vol',action='store_true'); A.add_argument('--sandres',type=float,default=.06); a=A.parse_args(sys.argv[sys.argv.index('--')+1:])
import figure
T0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'
man=json.loads((SHOT/'shot_manifest.json').read_text())
names=['00_Cameras_Lights','01_Rampart_Figure','02_Canyon_Cliffs','03_City_Prototypes','03_City_Instances','04_Citadel_Ships','05_Materials_4K_PBR','06_Atmosphere_Volumes_Clouds','07_Film_Compositor']; C={}
for n in names: C[n]=bpy.data.collections.new(n); s.collection.children.link(C[n])
s['city_build_override']=-1000.0
WARM=(1.06,.98,.86)
m_ramp=stone('Stone_Rampart','Concrete012',2.6,.36,WARM,.30,(.35,.30),.22,0,normal=1.0,bump_dist=.008,seed=False,rough=(.72,.95))
m_floor=stone('Stone_Paving','concrete_wall_007',3.2,.46,WARM,.35,(.5,.28),0,.12,normal=.9,bump_dist=.006,seed=False,sand_col=(.50,.34,.19,1))
m_sand=stone('Sand_Drift','Ground097',2.4,.36,(1.02,.96,.66),.45,(.4,.18),0,0,normal=.55,bump_dist=.004,seed=False,rough=(.9,1),feather=.016)
m_city=stone('Stone_City','concrete_wall_007',11,.30,WARM,.45,(.011,.30),.32,.35,normal=.9,bump_dist=.06)
m_cit=stone('Stone_Citadel','Concrete012',210,.175,WARM,.40,(.0035,.30),.34,.12,normal=.7,bump_dist=1.6,seed=False,tile2=47)
m_cliff=stone('Rock_RedSandstone','Rock029',26,.19,(1.10,.95,.84),.40,(.02,.35),.34,.50,normal=1.2,bump_dist=.5,seed=False,tile2=7,strata=.34)
m_basin=stone('Basin_Ground','Ground096B',28,.36,(1.10,.95,.74),.55,(.004,.30),0,0,normal=.7,bump_dist=.15,seed=False,tile2=190)
m_dark=flat('Reveal_Dark',(.045,.034,.025)); m_warm=flat('Interior_Warm',(.10,.06,.03),emit=(1.0,.50,.20),strength=4.0); m_roof=stone('Roof_Sand','sand_01',7,.36,(1.10,.95,.74),.5,(.05,.30),0,0,normal=.6,bump_dist=.03)
m_ship=flat('Ship_Hull',(.085,.075,.062),.55,metallic=.35); m_ship2=flat('Ship_Dark',(.03,.027,.024),.5)
m_robe=stone('Cloth_Robe','Fabric061',.42,.13,(1.05,.86,.62),.45,(1.1,.25),0,0,normal=.8,bump_dist=.0015,seed=False,rough=(.85,1)); m_cowl=stone('Cloth_Cowl','Fabric061',.36,.16,(1.08,.88,.64),.40,(1.3,.28),0,0,normal=.8,bump_dist=.0015,seed=False,rough=(.85,1)); m_boot=flat('Leather',(.045,.033,.024),.6)
figure.place(a.fig_cache,C[names[1]],m_robe,m_cowl,m_boot,(-1.75,1.05,160.0),math.radians(-9))
t=time.time(); terrace(C[names[1]],m_ramp,m_sand,m_floor,160.0,a.sandres); print('T terrace %.1f'%(time.time()-t)); t=time.time()
P=city.prototypes(C[names[3]],[m_city,m_dark,m_warm,m_roof]); pts=city.layout(P); city.instancer(pts,C[names[3]],C[names[4]]); s['city_count']=len(pts); print('T protos',[(round(o['w']),round(o['d']),round(o['h'])) for o in P]); print('T city',len(pts),'%.1f'%(time.time()-t)); t=time.time()
for lc in s.view_layers[0].layer_collection.children:
    if lc.name=='03_City_Prototypes': lc.exclude=False
for i,p in enumerate(P): p.location=(i*80,-4000,-900)
basin(C[names[2]],m_basin); BU=[butte(f'Butte_{i}',C[names[2]],m_cliff,R,H,i*10+1) for i,(R,H) in enumerate([((85,120),150),((120,95),138),((150,110),122),((110,160),146)])]
rng=random.Random(3); slots=[]
for sd,ys in((-1,(600,900,1240,1650,2080,2520,2900)),(1,(470,640,250,980,1330,1720,2150,2560))):
    for y in ys: slots.append((sd,y))
for q,(sd,y) in enumerate(slots):
    b=BU[q%4]; o=b if q<4 else bpy.data.objects.new(f'Butte_i{q}',b.data); 
    if q>=4: C[names[2]].objects.link(o)
    sc=1+.55*(y/2400); x=city.canyon_mid(y)+sd*(float(city.canyon_half(y))+(78 if sd<0 else 118)*sc+rng.uniform(-14,22)); o.location=(x,y,city.basin_z(y)-6); o.rotation_euler=(0,0,rng.uniform(0,6.28)); o.scale=(sc,sc,min(1.0,.86+.10*rng.random()))
for i in range(11): 
    o=bpy.data.objects.new(f'HorizonMesa_{i}',BU[i%4].data); C[names[2]].objects.link(o); o.location=(-5200+i*1020+rng.uniform(-250,250),rng.uniform(6500,10500),40); o.rotation_euler=(0,0,rng.uniform(0,6)); o.scale=(rng.uniform(5,9),rng.uniform(3,5),rng.uniform(1.6,3.0))
print('T cliffs %.1f'%(time.time()-t)); t=time.time()
cit=citadel(C[names[5]],[m_cit,m_dark,m_warm,m_roof]); print('T citadel polys',len(cit.data.polygons),'%.1f'%(time.time()-t))
for i,(p0,p1,k,L) in enumerate([((-520,1650,560),(-160,1740,590),'lighter',64),((480,1450,460),(180,1540,480),'thopter',34),((-260,2150,740),(90,2220,760),'lighter',88),((-320,1200,390),(-80,1280,410),'thopter',26),((280,1980,920),(520,2060,945),'lighter',72),((-650,2350,680),(-340,2400,700),'thopter',40)]):
    o=ship(f'Ship_{i}',C[names[5]],[m_ship,m_ship2,m_ship2,m_ship2],k,L); o.location=p0; o.rotation_euler=(0,math.radians(-2),math.atan2(p1[1]-p0[1],p1[0]-p0[0])); o.keyframe_insert('location',frame=1); o.location=p1; o.keyframe_insert('location',frame=240); linear(o)
lt=man['lighting_event']; sun,L=light_rig(s,lt['sun_elevation_deg'],lt['sun_azimuth_deg'],energy=12.0,sky=.095,aerosol=5.0,air=.8,ozone=.6,tint=(1.09,.99,.84),cam_sat=.78,cam_gain=4.4,fill_tint=(1.06,.88,.68),horizon=(2.15,1.90,1.48),col=C[names[0]])
AT=C[names[7]]; VD=str(RAW/'vdbs/CloudPack/CloudPackVDB/cloud_%02d_variant_0000.vdb')
g=gobo(AT,L,1750,{1:(420,3150,700),60:(450,3150,700),205:(1190,3150,700),240:(1260,3150,700)},size=(2300,2100),cover=.36,soft=.10)
if not a.no_vol:
    haze_box('Haze_Basin',AT,volume_mat('V_HazeBasin',1.25e-4,(1,.93,.80),.6),(0,5000,560),(16000,13000,1300))
    haze_box('Haze_Low',AT,volume_mat('V_HazeLow',1.6e-4,(1,.86,.66),.5),(0,2300,65),(5200,4400,150))
    vc=volume_mat('V_Cloud',.14,(1,.992,.975),.30,True,glow=(.42,(1,.91,.78)))
    vh=volume_mat('V_CloudHero',.24,(1,.992,.975),.30,True,glow=(.34,(1,.91,.78)))   # denser left bank: D1 has bright tops over dark bellies
    vd=volume_mat('V_Dust',.012,(1,.86,.66),.45,True,glow=(.35,(1,.80,.58)))
    for i,(n,loc,w,rz,sq,dr) in enumerate([(4,(-60,1500,70),620,1.5,.32,(26,6,3)),(6,(420,2350,130),900,1.3,.42,(26,6,5)),(8,(-420,2500,120),800,1.8,.34,(26,6,3)),(10,(90,820,40),340,1.4,.30,(20,5,2))]): vdb(f'DustPlume_{i}',AT,VD%n,loc,w,vd,rz,sq,dr)
    for i,(n,loc,w,rz,sq,dr) in enumerate([(1,(-630,2850,790),1500,1.45,.36,(40,8,0)),(3,(-1560,2640,690),1250,1.7,.21,(40,8,0)),(5,(1080,2900,820),900,1.2,.5,(36,8,0)),(7,(900,3500,1120),900,.7,.6,(36,8,4)),(2,(-2300,5200,1250),2600,1.5,.5,(40,0,0)),(9,(-700,7200,1500),3000,1.6,.45,(40,0,0))]): vdb(f'CloudDeck_{i}',AT,VD%n,loc,w,vh if n==1 else vc,rz,sq,dr)
for vlc,gname in((C[names[3]],'LG_Interiors'),(C[names[5]],'LG_Interiors')):
    for o in vlc.objects: o.lightgroup=gname
sun.lightgroup='LG_Sun'; s.world.lightgroup='LG_Sky'
for o in AT.objects: o.lightgroup='LG_Air'
for n in('LG_Sun','LG_Sky','LG_Interiors','LG_Air'): s.view_layers[0].lightgroups.add(name=n)
sp=next(c for c in man['cameras'] if c['id']=='cam_a_crane_rise')
def cam(cid,lens,keys):
    d=bpy.data.cameras.new(cid); d.lens=lens; d.clip_start=.3; d.clip_end=40000; o=bpy.data.objects.new(cid,d); tg=bpy.data.objects.new(cid+'_Target',None); C[names[0]].objects.link(o); C[names[0]].objects.link(tg); c=o.constraints.new('TRACK_TO'); c.target=tg; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
    for f,(p,q) in keys.items(): o.location=p; tg.location=q; o.keyframe_insert('location',frame=f); tg.keyframe_insert('location',frame=f)
    return o
cam('cam_a3_hold_figure',34.0,{1:((-.6,-12.6,163.4),(20,1500,111)),240:((-.15,-15.4,167.2),(5,1500,48))})
cam('cam_a_crane_rise',34.0,{1:(sp['loc_start'],sp['target_start']),240:(sp['loc_end'],sp['target_end'])})
dc=bpy.data.cameras.new('dbg_fig'); dc.lens=85; do=bpy.data.objects.new('dbg_fig',dc); C[names[0]].objects.link(do); do.location=(-3.6,-3.6,161.9); do.rotation_euler=(math.radians(83),0,math.radians(-21))
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=-.75
s.camera=bpy.data.objects[a.camera]; s.frame_start,s.frame_end=1,240; s.render.fps=24; bpy.ops.wm.save_as_mainfile(filepath=a.out); print('T total %.1f'%(time.time()-T0))
```

## Appendix B: tested stage plan

<!-- file: stage_plan_world_build.json -->
```json
{
 "hook_sec": 1.5,
 "hook_frame_start": 196,
 "hook_title": "CITY OF 20 MILLION",
 "hook_subtitle": "fan-made · built in Blender",
 "transition_frames": 10,
 "managed_collections": [
  "01_Rampart_Figure",
  "02_Canyon_Cliffs",
  "03_City_Instances",
  "04_Citadel_Ships",
  "06_Atmosphere_Volumes_Clouds"
 ],
 "always_keep_collections": [
  "00_Cameras_Lights"
 ],
 "stages": [
  {
   "dir": "01_rampart",
   "title": "THE RAMPART",
   "subtitle": "one figure, one wall, wind-packed sand",
   "collections": [
    "01_Rampart_Figure"
   ],
   "play_start": 1,
   "play_end": 34,
   "frame_start": 1,
   "frame_end": 34,
   "transition": "wipe",
   "use_clay": true,
   "samples": 32
  },
  {
   "dir": "02_canyon",
   "title": "THE CANYON",
   "subtitle": "four eroded buttes, re-used",
   "collections": [
    "01_Rampart_Figure",
    "02_Canyon_Cliffs"
   ],
   "play_start": 35,
   "play_end": 62,
   "frame_start": 25,
   "frame_end": 62,
   "transition": "wipe",
   "use_clay": true,
   "samples": 32
  },
  {
   "dir": "03_city",
   "title": "THE CITY",
   "subtitle": "10 buildings, instanced",
   "collections": [
    "01_Rampart_Figure",
    "02_Canyon_Cliffs",
    "03_City_Instances"
   ],
   "play_start": 63,
   "play_end": 124,
   "frame_start": 53,
   "frame_end": 124,
   "transition": "wipe",
   "use_clay": true,
   "samples": 32,
   "city_build_factor": 66.0
  },
  {
   "dir": "04_citadel",
   "title": "THE CITADEL",
   "subtitle": "1,360 m tall",
   "collections": [
    "01_Rampart_Figure",
    "02_Canyon_Cliffs",
    "03_City_Instances",
    "04_Citadel_Ships"
   ],
   "play_start": 125,
   "play_end": 152,
   "frame_start": 115,
   "frame_end": 152,
   "transition": "wipe",
   "use_clay": true,
   "samples": 32
  },
  {
   "dir": "05_materials",
   "title": "STONE, SAND, CLOTH",
   "subtitle": "scanned CC0 surfaces, one sun",
   "collections": [
    "01_Rampart_Figure",
    "02_Canyon_Cliffs",
    "03_City_Instances",
    "04_Citadel_Ships"
   ],
   "play_start": 153,
   "play_end": 182,
   "frame_start": 143,
   "frame_end": 182,
   "transition": "fade",
   "hide_atmosphere": true,
   "samples": 96
  },
  {
   "dir": "06_atmosphere",
   "title": "AIR",
   "subtitle": "10 volume clouds, desert haze, a moving shadow",
   "collections": [
    "01_Rampart_Figure",
    "02_Canyon_Cliffs",
    "03_City_Instances",
    "04_Citadel_Ships",
    "06_Atmosphere_Volumes_Clouds"
   ],
   "play_start": 183,
   "play_end": 212,
   "frame_start": 173,
   "frame_end": 212,
   "transition": "wipe",
   "samples": 160
  },
  {
   "dir": "99_final_grade",
   "title": "FINAL GRADE",
   "subtitle": "bloom, halation, lens",
   "use_hero_final": true,
   "play_start": 213,
   "play_end": 240,
   "frame_start": 1,
   "frame_end": 240,
   "climax_replay_start": 121,
   "climax_replay_end": 240
  }
 ]
}
```
