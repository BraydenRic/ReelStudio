# Shot 01 V2 lookdev report

**Result:** the V2 scene builds with no errors and no missing files, and three critique-and-upgrade passes are rendered. V1 (`hero/`) is untouched.
**Not done:** no full 1440x2560 frame, no ultra-quality render and no full-length playback. See "Not tested".

All paths are relative to `/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen/`.

## Score

| | V1 | V2 pass 3 | *Dune: Part Two* |
|---|---|---|---|
| Realism, my own judgement | 4/10 | 8/10 | 10/10 |

What still separates V2 from the film, worst first:
1. **Citadel surface.** It has pour lines, windows, pads and hangars, but the mid-height walls are still sparse for something 1.36 km tall.
2. **Cloud band.** It is thin and fairly straight. The D1 moodboard has fuller, sunlit cloud bodies.
3. **Sand in shadow.** It goes slightly smooth at the bottom of frame, most visibly at frame 1.
4. **Figure.** Around frame 60 the cloak gathers to the middle and shows the tunic. The boot wraps look like stacked rings up close.
5. **Utility box.** It is a real scan but reads as a plain steel cabinet.

## Stills (`renders/v2_lookdev/`)

Final set is pass 3. Passes 1 and 2 have the same four files.

- `v2_pass3_f0120_full.png`: 900x1600, 96 samples
- `v2_pass3_f0120_crop_fg.png`: bottom 30% of the 1440x2560 frame at 100%, 80 samples
- `v2_pass3_f0120_crop_city.png`: middle 32% of the 1440x2560 frame at 100%, 80 samples
- `v2_pass3_sidebyside_vs_v1.jpg`
- `shot_01_arrakeen_v2.blend`: 137 MB, local quality

## What each pass fixed

| Pass | Problems I found | Fix |
|---|---|---|
| 1 | Hollow rock shards on the left mesa; Citadel wider than its foot; muddy light; clay-looking front block; one stray footprint; pink stones; early figure | Changes went into pass 2 |
| 2 | Haze lit the Citadel's shaded face almost as bright as its sunlit face | Changes went into pass 3 |
| 3 | Items listed under "Score" | Left open |

- **Pass 1 to 2:** dropped rock sheets seen from behind, widened the Citadel's feet, raised the sun and lowered the sky fill, swapped the front block for scanned boulders, laid a drift that holds a footprint trail, bleached the stones, added valley smog, and installed the final cloth-simulated figure.
- **Pass 2 to 3:** cut the upper air density by about two thirds and gave the valley smog a sharper top. The base still dissolves and the upper Citadel now has real light and shade.

## Numbers

| | Local | Ultra |
|---|---|---|
| Unique polygons | 3,165,617 | 8,116,850 |
| Polygons with instances | 160,524,508 | 473,912,980 |
| Build time | 46 s | 119 s |
| Build RAM | 1.6 GB | 2.5 GB |
| Peak VRAM while rendering | 4,227 MiB (pass 1); 3,839 MiB (pass 3) | not rendered |
| Peak RAM while rendering | 6.6 GB of 7.8 GB | not rendered |

- Counts are before render-time displacement, which adds more on the parapet and low walls.
- City: 4,114 blocks from 23 prototypes. Terrace: 1,500 stones plus 6,579 grit pieces. Figure: 119,038 polygons.
- Render time on the RTX 3070: 89 s for the 900x1600 still.
- RAM is the tight limit on this PC, not VRAM. Run one Blender at a time.

## Checks

| Check | Result |
|---|---|
| `city_build_override = 66` | Plain empty at f66, half built at f90, complete at f118; f118 matches the normal scene (mean difference 0.007 of 255) |
| `ARK_SHOT_DIR` | Built from a copied folder: 147 images and 11 volumes found, no laptop paths. Simulated on this PC, not run on Colab |
| Ultra build | Builds with no missing files |
| Frames 1, 60, 120, 180, 240 | Rendered and inspected |
| Flicker | 12 consecutive frames (150-161): steady brightness, no popping seen |
| Render driver, contact sheet mode | Works at 30% size |
| Render driver, V2 stage plan, one frame per stage | Five of six rendered stages work; `01_wireframe` runs out of memory |

## Needs a decision or a fix outside `hero_v2/`

I did not edit the driver.

1. **`01_wireframe` runs out of memory on this PC.** The driver's wireframe material glows, so Cycles treats every triangle as a lamp. Adding `mat.cycles.emission_sampling = "NONE"` in `make_wireframe_clay_material` fixed it in a scratch copy: from being killed near 7 GB to 3.3 GB.
2. **The wireframe also looks wrong on V2.** The mesh is so dense that the lines merge into solid cream across the foreground. I saw this at 30% size. It needs a coarser grid or thinner lines.
3. **The driver replaces my film finish with its own.** `finish.py` applies only to stills from `render_lookdev_v2.py`. To use it in the final render, the driver would call `finish.film_finish(tree, image_socket)`.

## Not tested

- A full 1440x2560 frame. Locally it may run out of RAM, so I rendered native-size crops instead.
- Any ultra-quality render.
- Continuous playback of all 240 frames.
- A fresh figure bake from the final defaults. The shipped cache is a saved solve plus the smoothing and lean now built into `bake()`.

## Differences from the brief

- `modular_fort_01` is used in the city only. It is a low-polygon kit, not a scan, and does not hold up near the lens. The terrace uses scanned barriers and boulders.
- The sashes are calculated motion, not simulated cloth.
- `05_Materials_4K_PBR` and `07_Film_Compositor` exist so the layer toggles keep working, but they hold no objects.

## Scripts (`hero_v2/`)

```
blender -b --factory-startup -P hero_v2/build_hero_arrakeen_v2.py -- --quality local|ultra --out scene.blend --camera cam_a3_hold_figure
blender -b scene.blend -P hero_v2/render_lookdev_v2.py -- --out still_####.png --frame 120 --res 900x1600 --spp 96
```

| File | Purpose |
|---|---|
| `build_hero_arrakeen_v2.py` | Entry point |
| `render_lookdev_v2.py` | Stills and crops with the film finish |
| `config.py` | Sun, exposure, colours, quality tiers, paths |
| `kernel.py`, `mats.py`, `assets.py` | Shared geometry, materials, scan loading |
| `camera.py` | 70 mm wide sensor, 66 mm lens, f/5.0, 1.6 oval bokeh, handheld drift |
| `atmos.py` | Sun, sky, haze, smog, clouds, blowing sand |
| `terrace.py`, `figure.py` | Foreground and hero figure |
| `cliffs.py`, `city.py`, `citadel.py` | Canyon and horizon, city, Citadel and ships |
| `finish.py` | Film finish |

Caches the build needs: `assets_v2/fig_cache/` (47 MB) and `assets_v2/vdb_cache/`.
The `blender_tx/` folders beside the textures (about 2.6 GB) are Blender's own cache. Leave them out of the Colab upload; Blender rebuilds them.
`hero_v2/velqaran/` belongs to another session and I left it alone.
