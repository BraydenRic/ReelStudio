"""
Shot 01 V4 Hero Camera — Elevated `gate0b_moodboard_d1.jpg` IMAX 65mm Overlook.
CRITICAL V4 OPTICS FIXES vs V3:
  - f/14.0 deep focus (hyperfocal 55m) -> foreground stairs, Fremen figure, canyon megacity,
    red sandstone cliffs, ships, and 1.36 km Citadel are ALL tack-sharp at native 4K (2160x3840)!
  - Elevated high-angle POV looking down across the cracked Megascans stairs & figure into the
    sprawling sunlit canyon city, rising heroically up the Citadel into the sunlit cumulus cloud band.
"""
from __future__ import annotations

import math
import numpy as np
import bpy
from mathutils import Euler, Vector

from config import FRAME_END, FRAME_START, HERO_FRAME, TERRACE_Z

# Elevated overlook crane reveal (slow, majestic, locked IMAX weight):
# Frame 1:   closer & slightly higher over the foreground steps + lone Fremen figure
# Frame 120: exact `gate0b_moodboard_d1.jpg` iconic composition
# Frame 240: gentle majestic crane pull-back & tilt reveal widening the canyon megacity & Citadel sky
PATH = {
    1:   ((0.95, -12.0, TERRACE_Z + 5.15), (150.0, 1850.0, 215.0)),
    240: ((-0.35, -13.9, TERRACE_Z + 6.45), (185.0, 1850.0, 275.0)),
}


def _drift(f, seed: int, amp: float):
    """Ultra-smooth low-frequency crane breathing (zero jitter at 24fps)."""
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 2 * np.pi, 5)
    fr = np.array([0.09, 0.16, 0.27, 0.44, 0.72]) * r.uniform(0.85, 1.15, 5)
    w = np.array([1.0, 0.75, 0.45, 0.20, 0.08])
    t = np.asarray(f, float) / 24.0
    return amp * (np.sin(2 * np.pi * fr[:, None] * t + ph[:, None]) * w[:, None]).sum(0) / w.sum()


def add(
    s: bpy.types.Scene,
    col: bpy.types.Collection,
    cid: str = "cam_v4_elevated_imax",
    path: dict = PATH,
    fstop: float = 14.0,
    focus: float = 55.0,
    lens_35mm_equiv: float = 31.0,
    start: int = FRAME_START,
    end: int = FRAME_END,
) -> bpy.types.Object:
    d = bpy.data.cameras.new(cid)
    o = bpy.data.objects.new(cid, d)
    col.objects.link(o)

    # 70mm IMAX vertical portrait sensor framing (exact match to gate0b_moodboard_d1.jpg FOV)
    d.sensor_width = 70.0
    d.lens = lens_35mm_equiv * 70.0 / 36.0
    d.clip_start = 0.25
    d.clip_end = 65000.0

    # Deep razor-sharp f/14 focus (NO blurry background city/Citadel!)
    d.dof.use_dof = True
    d.dof.aperture_fstop = fstop
    d.dof.aperture_ratio = 1.0
    d.dof.aperture_blades = 9
    d.dof.focus_distance = focus

    F = np.arange(start - 2, end + 3)
    (p0, q0), (p1, q1) = path[start], path[end]
    t = np.clip((F - start) / max(1, end - start), 0.0, 1.0)
    e = t + (t * t * (3.0 - 2.0 * t) - t) * 0.70

    P = np.outer(1.0 - e, p0) + np.outer(e, p1)
    Q = np.outer(1.0 - e, q0) + np.outer(e, q1)
    P += np.stack([_drift(F, 11, 0.032), _drift(F, 12, 0.024), _drift(F, 13, 0.020)], 1)
    yaw = _drift(F, 14, math.radians(0.10))
    pitch = _drift(F, 15, math.radians(0.08))
    roll = _drift(F, 16, math.radians(0.07))

    o.rotation_mode = "QUATERNION"
    last = None
    for i, fr in enumerate(F):
        q = Vector(Q[i] - P[i]).to_track_quat("-Z", "Y") @ Euler((pitch[i], yaw[i], roll[i])).to_quaternion()
        if last is not None and last.dot(q) < 0:
            q.negate()
        last = q
        o.location = P[i]
        o.rotation_quaternion = q
        o.keyframe_insert("location", frame=int(fr))
        o.keyframe_insert("rotation_quaternion", frame=int(fr))

    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
    return o


def dicing(s: bpy.types.Scene, col: bpy.types.Collection, cam: bpy.types.Object, frame: int = HERO_FRAME) -> bpy.types.Object:
    """Frozen dicing camera so adaptive 8K Megascans displacement never swims between frames."""
    s.frame_set(frame)
    o = bpy.data.objects.new("dicing_cam_v4", cam.data.copy())
    col.objects.link(o)
    o.matrix_world = cam.matrix_world.copy()
    o.data.lens *= 0.85
    s.cycles.dicing_camera = o
    return o
