"""cam_a3_hold_figure: V1's approved path and field of view, re-shot on a virtual 65 mm IMAX back with an operator's hand on it."""
import bpy, math
import numpy as np
from mathutils import Vector
from config import *

PATH = {1: ((-.6, -12.6, 163.4), (20, 1500, 111)), 240: ((-.15, -15.4, 167.2), (5, 1500, 48))}      # V1 end poses, unchanged

def _drift(f, seed, amp):
    """Sum of incommensurate slow sines = crane sway + breathing. No white noise: jitter at 24 fps reads as a tracking error."""
    r = np.random.default_rng(seed); ph = r.uniform(0, 2 * np.pi, 5); fr = np.array([.11, .19, .31, .53, .87]) * r.uniform(.85, 1.15, 5); w = np.array([1, .8, .5, .22, .10])
    t = np.asarray(f) / 24.0; return amp * (np.sin(2 * np.pi * fr[:, None] * t + ph[:, None]) * w[:, None]).sum(0) / w.sum()

def add(s, col, cid='cam_a3_hold_figure', path=PATH, fstop=5.0, focus=21.0, start=1, end=240):
    d = bpy.data.cameras.new(cid); o = bpy.data.objects.new(cid, d); col.objects.link(o)
    d.sensor_width = 70.0; d.lens = 34.0 * 70.0 / 36.0                                                # identical framing to V1's 34 mm / 36 mm, but with 65 mm depth of field
    d.clip_start = .3; d.clip_end = 60000
    d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.aperture_ratio = 1.6; d.dof.aperture_blades = 0
    d.dof.focus_distance = focus                                                                       # just past the figure: hero and city stay crisp, the nearest coping stone melts
    F = np.arange(start - 2, end + 3); (p0, q0), (p1, q1) = path[start], path[end]; t = np.clip((F - start) / (end - start), 0, 1); e = t + (t * t * (3 - 2 * t) - t) * .65   # crane eases in and out
    P = np.outer(1 - e, p0) + np.outer(e, p1); Q = np.outer(1 - e, q0) + np.outer(e, q1)
    P += np.stack([_drift(F, 1, .050), _drift(F, 2, .035), _drift(F, 3, .030)], 1); yaw, pitch, roll = _drift(F, 4, math.radians(.16)), _drift(F, 5, math.radians(.12)), _drift(F, 6, math.radians(.14))
    o.rotation_mode = 'QUATERNION'; last = None
    from mathutils import Euler
    for i, f in enumerate(F):
        q = Vector(Q[i] - P[i]).to_track_quat('-Z', 'Y') @ Euler((pitch[i], yaw[i], roll[i])).to_quaternion()
        if last and last.dot(q) < 0: q.negate()
        last = q; o.location = P[i]; o.rotation_quaternion = q; o.keyframe_insert('location', frame=int(f)); o.keyframe_insert('rotation_quaternion', frame=int(f))
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'LINEAR'                              # already sampled every frame; linear keeps sub-frame motion blur honest
    return o

def dicing(s, col, cam, frame=120):
    """Frozen copy of the hero camera for adaptive subdivision, so tessellation is constant across the shot."""
    s.frame_set(frame); o = bpy.data.objects.new('dicing_cam', cam.data.copy()); col.objects.link(o); o.matrix_world = cam.matrix_world.copy(); o.data.lens *= .80; s.cycles.dicing_camera = o; return o
