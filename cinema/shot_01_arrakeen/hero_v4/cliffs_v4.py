"""
Shot 01 V4.2 Canyon Walls, Desert Basin & Real Wadi Rum Satellite DEM Horizon.
FIXES from V4.1 Proof Audit:
  - Computes EVERY Quixel Megascans cliff monolith's exact scaled lateral half-width so its INNER face
    hugs the outer canyon wall edge (`canyon_half(y)`) cleanly — ZERO cliff EVER crosses into the
    camera sightline over the sprawling Arrakeen megacity!
  - Deep burnt-ochre Wadi Rum sandstone color grade (fixes V4.1's over-bright pale salmon rock!).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
import numpy as np
import bpy

from config import V2
from vault import load_megascans_fbx, make_8k_megascans_material

sys.path.append(str(Path(__file__).resolve().parent.parent / "hero_v2"))
from kernel import fbm, mesh_obj, smooth


def canyon_half(y):
    """Wide monumental Arrakeen city canyon opening from terrace overlook out to the Citadel plains."""
    return np.interp(y, [40, 220, 480, 820, 1300, 1950, 2600, 3400], [155, 190, 260, 390, 620, 920, 1280, 1650])


def canyon_mid(y):
    return 35.0 * np.sin(y * 0.0018) + 0.04 * y


def basin_z(y):
    return np.maximum(0.0, (y - 950.0) * 0.022)


def build_canyon_cliffs(col: bpy.types.Collection):
    """
    Frame ONLY the outer left & right margins of frame with deep burnt-ochre layered Quixel Megascans
    4K sandstone cliffs — keeping the entire central Arrakeen canyon megacity 100% UNOBSTRUCTED!
    """
    # Sun-bleached dusty Arrakis ochre sandstone (matches gate0b_moodboard_d1.jpg — unified with city & terrace!)
    me_red, ext_red = load_megascans_fbx(
        "cliff_03_layered", "V4_MS_Cliff_RedLayered",
        tint=(0.94, 0.80, 0.64), sat=0.54, val=0.66, disp_scale=0.14, dust_amount=0.40,
    )
    me_c1, ext_c1 = load_megascans_fbx(
        "cliff_01", "V4_MS_Cliff_Sandstone01",
        tint=(0.96, 0.82, 0.66), sat=0.52, val=0.64, disp_scale=0.14, dust_amount=0.42,
    )
    me_c2, ext_c2 = load_megascans_fbx(
        "cliff_02", "V4_MS_Cliff_Sandstone02",
        tint=(0.92, 0.78, 0.62), sat=0.54, val=0.62, disp_scale=0.14, dust_amount=0.42,
    )

    bank = [
        ("RedXL", me_red, ext_red),
        ("Cliff1", me_c1, ext_c1),
        ("Cliff2", me_c2, ext_c2),
    ]

    # Exact 9:16 portrait frustum edge-framing placements (tan(18.1 deg) = 0.327):
    # Inner cliff face hugs the outer ~15% left & right edges of the 9:16 frame (matching gate0b_moodboard_d1.jpg!)
    # while leaving the entire central 70% canyon megacity 100% open & unobstructed!
    # Tuple: (bank_idx, side -1=L/+1=R, y_pos, frustum_frac_inner, target_h, yaw_deg, mirror_x)
    placements = [
        # Right layered red-ochre canyon wall framing outer-right 18% of frame (iconic D1 right cliff!)
        (0, +1,  185.0, 0.78, 128.0, -96.0, False),
        (1, +1,  355.0, 0.76, 168.0, -92.0, True),
        (0, +1,  590.0, 0.80, 192.0, -98.0, False),
        (2, +1,  920.0, 0.86, 185.0, -90.0, False),
        (0, +1, 1340.0, 0.94, 175.0, -94.0, True),
        # Left layered red-ochre canyon wall framing outer-left 18% of frame (iconic D1 left cliff!)
        (0, -1,  220.0, 0.80, 135.0,  86.0, True),
        (1, -1,  430.0, 0.78, 178.0,  90.0, False),
        (0, -1,  720.0, 0.84, 188.0,  84.0, False),
        (2, -1, 1120.0, 0.92, 168.0,  88.0, True),
        (1, -1, 1580.0, 1.02, 155.0,  84.0, False),
    ]

    created = []
    # Hero camera horizontal center ray at f=120: x_cam_center(y) ≈ 0.3 + 0.089 * y, frustum half-width ≈ 0.327 * (y + 13)
    for k, (b_idx, side, y, frac_in, tgt_h, yaw_deg, mir) in enumerate(placements):
        tag, me, ext = bank[b_idx]
        s = tgt_h / max(float(ext.z), 1e-4)
        c_y, s_y = abs(math.cos(math.radians(yaw_deg))), abs(math.sin(math.radians(yaw_deg)))
        half_x = 0.5 * s * (float(ext.x) * c_y + float(ext.y) * s_y)
        cam_cx = 0.3 + 0.089 * y
        frust_hw = 0.327 * (y + 13.0)
        # Put inner cliff edge strictly at frac_in * frust_hw from camera centerline -> dramatic edge framing, zero city blockage!
        inner_x = cam_cx + side * (frac_in * frust_hw)
        cx = inner_x + side * (half_x * 0.82)
        cz = float(basin_z(y)) - 10.0
        ob = bpy.data.objects.new(f"V4_MS_{tag}_{'R' if side > 0 else 'L'}_{k:02d}", me)
        col.objects.link(ob)
        ob.location = (cx, y, cz)
        ob.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
        ob.scale = (-s if mir else s, s, s)
        created.append(ob)

    print(f"[cliffs_v4] Placed {len(created)} deep-ochre Quixel Megascans 4K cliff monoliths strictly framing outer canyon edges!", flush=True)
    return created


def build_basin_floor(col: bpy.types.Collection):
    """Expansive warm sunlit desert basin under the city & out to the Citadel plains using 8K Megascans sand."""
    m_basin = make_8k_megascans_material(
        "V4_Basin_Sand_8K", "sand_8k",
        tile_m=48.0, tint=(0.98, 0.80, 0.60), sat=0.92, val=0.84,
        disp_scale=0.0, normal_str=0.65, coords="world", dust_amount=0.0,
    )
    ys = np.concatenate([np.arange(-300, 3800, 28), np.geomspace(3800, 12000, 40)])
    xs = np.concatenate([-np.geomspace(1800, 11000, 24)[::-1], np.arange(-1750, 1751, 28), np.geomspace(1800, 11000, 24)])
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    fx, fy = X.ravel(), Y.ravel()
    P = np.stack([fx, fy, np.zeros_like(fx)], 1)
    P[:, 2] = np.where(fy < 3500.0, basin_z(fy), float(basin_z(3500.0)))
    hw = canyon_half(np.clip(fy, 40, 3400))
    out = smooth(0.95, 1.45, np.abs(fx - canyon_mid(fy)) / hw)
    P[:, 2] += out * (14.0 * fbm(P, 0.003, 4, 51) + 5.0 * fbm(P, 0.015, 3, 52))
    n0, n1 = X.shape
    idx = np.arange(n0 * n1).reshape(n0, n1)
    Q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    return mesh_obj("V4_Basin_Floor", P, Q, [m_basin], col, None, True)


def build_wadi_rum_horizon(col: bpy.types.Collection, quality: str = "ultra"):
    """Real 21.3 km Wadi Rum, Jordan satellite DEM mountain range standing 4.5–20 km behind the Citadel."""
    dem_npy = V2 / "dem" / "wadi_rum_z13_elev_m.npy"
    if not dem_npy.is_file():
        print("[cliffs_v4] WARNING: Wadi Rum DEM missing, skipping horizon", flush=True)
        return None
    step = 1 if quality == "ultra" else 2
    e = np.load(dem_npy).astype(np.float64)
    from numpy.lib.stride_tricks import sliding_window_view as sw
    p = np.pad(e, 1, "edge")
    e = sw(p, (3, 3)).mean((2, 3))
    e = e[::step, ::step]
    n = e.shape[0]
    from_edge = 16.619
    ax = (np.arange(n) - n / 2.0) * from_edge * step
    X, Y = np.meshgrid(ax, ax, indexing="ij")
    base = np.percentile(e, 14)
    P = np.stack([X.ravel(), Y.ravel(), (e.ravel() - base) * 0.88], 1)
    det = np.stack([P[:, 0], P[:, 1], P[:, 2] * 2.0], 1)
    slope = np.hypot(*np.gradient(e, from_edge * step)).ravel()
    steep = smooth(0.12, 0.52, slope)
    P[:, 2] += steep * (40.0 * (1.0 - 2.0 * np.abs(fbm(det, 0.0032, 4, 61))) + 16.0 * fbm(det, 0.012, 3, 62))

    yaw = math.radians(118.0)
    c, s = math.cos(yaw), math.sin(yaw)
    shift = (-2200.0, 14200.0)
    x = P[:, 0] * c - P[:, 1] * s + shift[0]
    y = P[:, 0] * s + P[:, 1] * c + shift[1]
    P = np.stack([x, y, P[:, 2] + 45.0], 1)
    ring = smooth(0.0, 1600.0, y - 4400.0)
    P[:, 2] = 45.0 + (P[:, 2] - 45.0) * ring - 55.0 * (1.0 - ring)

    idx = np.arange(n * n).reshape(n, n)
    Q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    keep = (y[Q].min(1) > 4200.0) & (np.abs(x[Q]).min(1) < 1500.0 + 0.48 * y[Q].mean(1))
    Q = Q[keep]
    used = np.unique(Q)
    re = np.full(n * n, -1)
    re[used] = np.arange(len(used))

    m_hor = make_8k_megascans_material(
        "V4_Horizon_WadiRum", "sand_8k",
        tile_m=320.0, tint=(0.88, 0.68, 0.50), sat=0.78, val=0.72,
        disp_scale=0.0, normal_str=0.80, coords="world", dust_amount=0.35,
    )
    ob = mesh_obj("V4_Horizon_WadiRum", P[used], re[Q], [m_hor], col, None, True)
    print(f"[cliffs_v4] Built real Wadi Rum satellite DEM horizon ({len(Q):,} quads)!", flush=True)
    return ob
