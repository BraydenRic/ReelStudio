"""Shot-wide constants and quality tiers. Every module imports from here so light, scale and paths are typed once."""
import math, os
from pathlib import Path

# ARK_SHOT_DIR re-roots the whole shot on Colab; the fallback is derived from this file, never a laptop path.
SHOT = Path(os.environ.get('ARK_SHOT_DIR') or Path(__file__).resolve().parent.parent)
RAW, V2 = SHOT / 'assets_raw', SHOT / 'assets_v2'
FIG_CACHE = V2 / 'fig_cache'

# Low golden-hour sun from camera-left: rakes the parapet, rims the figure, splits the Citadel into dramatic lit/shaded flanks (D1 Greig Fraser ratio).
SUN_EL, SUN_AZ = 12.2, -94.0
SUN_COLOR, SUN_ENERGY = (1.0, 0.740, 0.465), 25.5
TERRACE_Z = 160.0
FIG_LOC, FIG_ROT = (-1.75, 0.55, 160.0), math.radians(-14)
CIT_LOC, CIT_YAW, CIT_H = (240.0, 3200.0, 45.0), math.radians(34), 1360.0

# Linear albedos. Iron-oxide Wadi Rum sandstone, bleached lime concrete, quartz sand.
OCHRE   = (0.300, 0.168, 0.092)
SAND    = (0.420, 0.285, 0.165)
CONCRETE= (0.330, 0.285, 0.232)
DUST    = (0.400, 0.280, 0.170)

# LOD = suffix used when appending Poly Haven scans. dice = true-displacement edge length in metres (OBJECT space, so it
# never swims with the camera) or pixels (PIXEL space, dicing camera locked) for ultra.
QUALITY = {
    'local': dict(cliff_lod='LOD2', coastal_lod='LOD3', near_lod='LOD1', pebble_lod='LOD2', far_lod='LOD3', floor_cell=.022, sand_cell=.020,
                  dice_space='OBJECT', dice_edge=.013, dice_px=1.5, dem_step=2, cit_cell=5.0, pebbles=1500, tex_limit='2048'),
    'ultra': dict(cliff_lod='LOD0', coastal_lod='LOD1', near_lod='LOD0', pebble_lod='LOD1', far_lod='LOD1', floor_cell=.011, sand_cell=.010,
                  dice_space='PIXEL', dice_edge=.005, dice_px=.75, dem_step=1, cit_cell=2.5, pebbles=2000, tex_limit='OFF'),
}
EXPOSURE = .10                                                              # AgX stops; slightly deeper shadows with punchier 25.5 sun key
SKY_FILL = .47                                                              # deeper D1 canyon shadows & golden rim contrast
