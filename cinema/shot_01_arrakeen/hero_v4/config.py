"""Shot 01 V4 ("Arrakeen: True 4K Studio Rebuild") — master constants & paths."""
from __future__ import annotations

import math
import os
from pathlib import Path

# ARK_SHOT_DIR re-roots the whole shot transparently on Colab G4/L4 or local workstation
SHOT = Path(os.environ.get("ARK_SHOT_DIR") or Path(__file__).resolve().parent.parent)
VAULT = SHOT / "assets_v4_studio"
RAW = SHOT / "assets_raw"
V2 = SHOT / "assets_v2"
FIG_CACHE = V2 / "fig_cache"
TRELLIS_DIR = VAULT / "trellis2_meshes"
MEGASCANS_DIR = VAULT / "megascans"

# Native 4K 9:16 Cinema Portrait
RES_4K = (2160, 3840)
FPS = 24
FRAME_START = 1
FRAME_END = 240
HERO_FRAME = 120

# Golden desert afternoon key sun from camera-left (matches gate0b_moodboard_d1.jpg luminous warm cinema palette!)
SUN_EL = 15.8
SUN_AZ = -85.0
SUN_COLOR = (1.0, 0.795, 0.545)
SUN_ENERGY = 22.0
SKY_FILL = 0.82
EXPOSURE = 0.06        # AgX Medium High Contrast — warm sunlit Arrakis sky, rich readable canyon shadows

# World elevation & hero coordinates (exact frustum trig matched to gate0b_moodboard_d1.jpg)
TERRACE_Z = 160.0
FIG_LOC = (-2.12, 3.72, TERRACE_Z)
FIG_ROT = math.radians(-16.0)

# Monumental 1.58 km sculpted TRELLIS.2 Citadel pushed subtly right for D1's iconic asymmetric sky corridor!
CIT_LOC = (430.0, 3020.0, 38.0)
CIT_YAW = math.radians(24.0)
CIT_HEIGHT = 1580.0

# Linear desert mineral palette (matches gate0b_moodboard_d1.jpg warm bleached limestone + Wadi Rum iron-oxide red cliffs)
OCHRE = (0.320, 0.178, 0.098)
SAND = (0.455, 0.318, 0.185)
CONCRETE = (0.375, 0.322, 0.258)
DUST = (0.440, 0.312, 0.195)
