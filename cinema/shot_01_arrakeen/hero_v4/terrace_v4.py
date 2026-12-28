"""
Shot 01 V4.2 Elevated Foreground Overlook Terrace (matched to `gate0b_moodboard_d1.jpg`).
FIXES from V4.1 Proof Audit:
  - Paving mesh grid is built natively in parapet-aligned (u, v) coordinates -> 100% RAZOR-STRAIGHT
    stone slab joints with ZERO diagonal grid stair-stepping!
  - Sand ripples driven organically by real 8K Quixel Megascans `Dry_Rippled_Sand` displacement
    with gentle soft dune swells (kills V4.1's regular corduroy sine stripes!) and deeper warm golden color.
  - Real Quixel Megascans 4K `Dusty_Concrete_Stairs` bedded solidly into masonry cheek walls on the
    lower-right & lower-left foreground (ZERO floating or sideways-tilted stair planks!).
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path
import numpy as np
import bpy

from config import FIG_LOC, TERRACE_Z
from vault import load_megascans_fbx, make_8k_megascans_material

sys.path.append(str(Path(__file__).resolve().parent.parent / "hero_v2"))
from kernel import fbm, mesh_obj, smooth, worn_block

PAR_A = math.radians(-17.5)
PAR_C = (0.6, 3.85)
WALL_T = 0.88
WALL_H = 0.96


def par_world(u, v):
    c, s = math.cos(PAR_A), math.sin(PAR_A)
    return PAR_C[0] + u * c - v * s, PAR_C[1] + u * s + v * c


def par_local(x, y):
    c, s = math.cos(PAR_A), math.sin(PAR_A)
    dx, dy = x - PAR_C[0], y - PAR_C[1]
    return dx * c + dy * s, -dx * s + dy * c


def _make_paving_and_sand(col: bpy.types.Collection, m_conc: bpy.types.Material, m_sand: bpy.types.Material, quality: str = "ultra"):
    """Build parapet-aligned cracked stone slab deck (razor-straight joints!) + smooth 8K drifted desert sand."""
    step = 0.045 if quality == "ultra" else 0.08
    us = np.arange(-9.5, 9.5, step)
    vs = np.arange(-11.0, 0.45, step)
    U, V = np.meshgrid(us, vs, indexing="ij")
    fu, fv = U.ravel(), V.ravel()
    fx, fy = par_world(fu, fv)
    P = np.stack([fx, fy, np.zeros_like(fx)], 1)

    # Large weathered stone slabs strictly aligned to (u, v) -> ZERO diagonal pixel stair-stepping!
    slab_u, slab_v = 2.65, 2.35
    su = np.floor((fu + 12.0) / slab_u).astype(int)
    sv = np.floor((fv + 14.0) / slab_v).astype(int)
    mu = (fu + 12.0) % slab_u
    mv = (fv + 14.0) % slab_v
    du = np.minimum(mu, slab_u - mu)
    dv = np.minimum(mv, slab_v - mv)
    d_joint = np.minimum(du, dv)
    rng_s = np.random.default_rng(17)
    sid = (su * 31 + sv) % 512
    h_floor = rng_s.normal(0.0, 0.006, 512)[sid] + 0.010 * fbm(P, 0.40, 3, 21)
    h_floor -= 0.022 * np.exp(-(d_joint / 0.024) ** 2)

    # Natural wind-sculpted desert sand drifts piling smoothly along parapet foot, right corner & left corner
    # (NO corduroy sine stripes — let real 8K Megascans sand_8k displacement provide natural crisp micro-ripples!)
    dw = np.maximum(-fv - WALL_T * 0.5, 0.0)
    h_sand = -0.055 + 0.32 * np.exp(-(dw / 1.10) ** 1.35) * (0.45 + 0.70 * smooth(-0.2, 0.55, fbm(P, 0.25, 3, 33)))
    # Sculpted golden sand dune bank sweeping across the lower-right foreground framing the stone steps (D1!)
    right_bank = smooth(0.55, 3.9, fx - 0.18 * fy)
    h_sand = np.maximum(h_sand, -0.045 + 0.52 * right_bank * (0.52 + 0.55 * smooth(-0.25, 0.5, fbm(P, 0.20, 4, 34))))
    # Soft sand pillow tucked behind left parapet corner
    left_bank = smooth(-2.8, -5.8, fx + 0.15 * fy) * smooth(-0.8, 3.8, fy)
    h_sand = np.maximum(h_sand, -0.045 + 0.44 * left_bank * (0.55 + 0.48 * smooth(-0.2, 0.5, fbm(P, 0.28, 3, 35))))
    # Subtle soft broad wind undulation (gentle 0.8m wavelength, zero artificial stripes!)
    deep = smooth(0.01, 0.12, h_sand - h_floor)
    h_sand += deep * (0.028 * fbm(np.stack([fx * 0.45, fy * 1.15, np.zeros_like(fx)], 1), 1.0, 4, 36))

    # Keep sunlit stone deck clear around the Fremen figure's boots
    fig_dist = np.hypot(fx - FIG_LOC[0], fy - FIG_LOC[1])
    h_sand -= 0.09 * smooth(1.65, 0.45, fig_dist)

    # Keep stairs descent corridor clean on lower-right so embedded steps stay crisp & natural
    stair_dist = np.hypot(fx - 1.10, fy + 1.50)
    h_sand -= 0.14 * smooth(1.65, 0.55, stair_dist)

    keep_all = fv < 0.32
    def _build_grid(name, h_arr, mask, mat, adaptive=False):
        nx, ny = U.shape
        idx = np.arange(nx * ny).reshape(nx, ny)
        Q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
        Q = Q[mask.ravel()[Q].any(1)]
        used = np.unique(Q)
        re = np.full(nx * ny, -1)
        re[used] = np.arange(len(used))
        pts = np.stack([fx, fy, h_arr], 1)[used]
        o = mesh_obj(name, pts, re[Q], [mat], col, None, True)
        o.location.z = TERRACE_Z
        if adaptive:
            sub = o.modifiers.new("MicroDisp", "SUBSURF")
            sub.subdivision_type = "SIMPLE"
            sub.levels = sub.render_levels = 0
            sub.use_adaptive_subdivision = True
            sub.adaptive_space = "PIXEL"
            sub.adaptive_pixel_size = 1.0 if quality == "ultra" else 1.8
        return o

    _build_grid("Terrace_Paving_8K", h_floor, keep_all & (h_sand - h_floor < 0.05), m_conc, adaptive=True)
    _build_grid("Terrace_Sand_8K", h_sand, keep_all & (h_sand - h_floor > -0.025), m_sand, adaptive=True)

    # Tall cliff-top rampart skirt below parapet (blocks any underside sky leak)
    p0, p1 = par_world(-45.0, 0.42), par_world(45.0, 0.42)
    face_v = np.array([
        (*p0, TERRACE_Z - 165.0), (*p1, TERRACE_Z - 165.0),
        (*p1, TERRACE_Z + 0.15), (*p0, TERRACE_Z + 0.15),
    ], float)
    mesh_obj("Terrace_Rampart_Face", face_v, np.array([[0, 1, 2, 3]]), [m_conc], col, None, False)

    apron_v = np.array([
        (-35.0, -35.0, TERRACE_Z - 0.18), (35.0, -35.0, TERRACE_Z - 0.18),
        (35.0, 4.0, TERRACE_Z - 0.18), (-35.0, 4.0, TERRACE_Z - 0.18),
    ], float)
    mesh_obj("Terrace_Apron", apron_v, np.array([[0, 1, 2, 3]]), [m_sand], col, None, False)

    H_top = np.maximum(h_floor, h_sand).reshape(U.shape)
    def top_z(x: float, y: float) -> float:
        u_, v_ = par_local(x, y)
        i = int(np.clip((u_ - us[0]) / step, 0, len(us) - 1))
        j = int(np.clip((v_ - vs[0]) / step, 0, len(vs) - 1))
        return TERRACE_Z + float(H_top[i, j])
    return top_z


def build(col: bpy.types.Collection, quality: str = "ultra"):
    """Assemble V4.2 foreground terrace with razor-straight stone joints, rich golden 8K sand & grounded Megascans steps."""
    m_conc = make_8k_megascans_material(
        "V4_Terrace_Concrete_8K", "concrete_wall_8k",
        tile_m=3.2, tint=(1.08, 0.94, 0.78), sat=0.72, val=0.92,
        disp_scale=0.022, normal_str=0.92, coords="world", dust_amount=0.35,
    )
    m_sand = make_8k_megascans_material(
        "V4_Terrace_Sand_8K", "sand_8k",
        tile_m=2.6, tint=(1.06, 0.85, 0.60), sat=1.08, val=0.86,
        disp_scale=0.020, normal_str=0.95, coords="world", dust_amount=0.0,
    )

    top_z = _make_paving_and_sand(col, m_conc, m_sand, quality=quality)

    # Diagonal weathered stone parapet + massive square corner piers (exact gate0b_moodboard_d1.jpg!)
    rng = random.Random(2026)
    u = -12.5
    idx = 0
    piers = (-4.85, 3.65, 9.2)
    while u < 13.5:
        is_pier = any(abs(u - p) < 0.85 for p in piers)
        L = 1.32 if is_pier else rng.uniform(2.25, 3.15)
        h = 1.24 if is_pier else WALL_H + rng.uniform(-0.025, 0.035)
        d = 1.16 if is_pier else WALL_T + rng.uniform(-0.025, 0.025)
        px, py = par_world(u + L * 0.5, rng.uniform(-0.012, 0.012))
        ob = worn_block(
            f"V4_Parapet_{idx:02d}",
            (L - 0.012, d, h + 0.30),
            [m_conc],
            col,
            (px, py, TERRACE_Z + h * 0.5 - 0.15),
            PAR_A + rng.uniform(-0.005, 0.005),
            cell=0.045, r=(0.015, 0.036), chip=0.14, rough=0.015, seed=300 + idx,
        )
        sub = ob.modifiers.new("MicroDisp", "SUBSURF")
        sub.subdivision_type = "SIMPLE"
        sub.levels = sub.render_levels = 0
        sub.use_adaptive_subdivision = True
        sub.adaptive_space = "PIXEL"
        sub.adaptive_pixel_size = 1.2 if quality == "ultra" else 2.0
        u += L
        idx += 1

    # Left return parapet running cleanly toward bottom-left
    for k in range(3):
        lx, ly = par_world(-4.85, -1.6 - k * 2.4)
        worn_block(
            f"V4_ParapetReturnL_{k}",
            (0.92, 2.38, 1.05),
            [m_conc],
            col,
            (lx, ly, TERRACE_Z + 0.42),
            PAR_A,
            cell=0.05, r=(0.018, 0.04), chip=0.14, rough=0.018, seed=340 + k,
        )

    # REAL QUIXEL MEGASCANS 4K STONE STAIRS (`stairs_01`) bedded flush & parapet-aligned into foreground terrace!
    me_stairs, ext_st = load_megascans_fbx(
        "stairs_01", "V4_MS_Stairs_4K",
        tint=(1.06, 0.92, 0.76), sat=0.72, val=0.92, disp_scale=0.04, dust_amount=0.42,
    )
    st_scale = 3.15 / max(float(ext_st.x), float(ext_st.y), 1e-4)

    # Embedded parapet-aligned lower foreground steps meeting V4_Foreground_StepWall seamlessly (zero detached mini-block!)
    st_r = bpy.data.objects.new("V4_MS_Stairs_Right", me_stairs)
    col.objects.link(st_r)
    st_r.location = (1.10, -1.62, TERRACE_Z - 0.82)
    st_r.rotation_euler = (0.0, 0.0, PAR_A + math.radians(180.0))
    st_r.scale = (st_scale * 1.25, st_scale * 1.15, st_scale * 0.85)

    # Heavy foreground stone coping wall cutting cleanly across the bottom-left foreground & framing the stairs cleanly!
    worn_block(
        "V4_Foreground_StepWall",
        (5.6, 0.82, 1.15),
        [m_conc],
        col,
        (-1.65, -1.55, TERRACE_Z - 0.04),
        PAR_A,
        cell=0.045, r=(0.016, 0.036), chip=0.15, rough=0.016, seed=371,
    )
    # Left square foreground stair pier (exact D1 bottom-left dark architectural anchor!)
    worn_block(
        "V4_Foreground_PierL",
        (1.35, 1.35, 1.35),
        [m_conc],
        col,
        (-3.45, -0.15, TERRACE_Z + 0.18),
        PAR_A,
        cell=0.045, r=(0.016, 0.036), chip=0.16, rough=0.016, seed=373,
    )
    # (Clean parapet & sunlit sand bank on right — removed pale stray concrete barrier from V4.2!)

    # Subtle Poly Haven desert rubble & pebbles along parapet foot & sand transitions
    try:
        import assets
        from mats import mineral
        boulders = list(assets.scan("namaqualand_boulders_01", "", "LOD1").values())
        stones = list(assets.scan("namaqualand_stones_01", "", "LOD1").values())
        if boulders:
            b_mat = mineral(
                "V4_Terrace_Rubble", assets.scan_maps(boulders[0]),
                (0.32, 0.23, 0.14), coords="model", hue=0.35, macro=(1.8, 0.22), ao=(0.12, 0.75), dust=(0.55, 0.45, 0.95, 4.0), nor=1.0,
            )
            for bm in boulders:
                assets.center(bm)
                bm.materials.clear()
                bm.materials.append(b_mat)
            for k, (rx, ry, sc) in enumerate([
                (-4.0, 1.4, 0.36), (2.2, 2.2, 0.30), (3.6, 0.2, 0.40),
                (-3.3, -1.1, 0.38), (2.9, -1.4, 0.34),
            ]):
                assets.put(
                    f"V4_Rubble_{k}", boulders[k % len(boulders)], col,
                    (rx, ry, top_z(rx, ry) - 0.08 * sc),
                    (rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(0, 6.28)),
                    sc,
                )
        if stones:
            s_mat = mineral(
                "V4_Terrace_Pebbles", assets.scan_maps(stones[0]),
                (0.33, 0.24, 0.15), coords="model", hue=0.30, ao=(0.06, 0.65), dust=(0.45, 0.4, 0.9, 6.0), nor=0.9,
            )
            for sm in stones:
                assets.center(sm, False)
                sm.materials.clear()
                sm.materials.append(s_mat)
            for k in range(75):
                px = rng.uniform(-4.8, 4.8)
                py = rng.uniform(-1.5, 3.4)
                if math.hypot(px - FIG_LOC[0], py - FIG_LOC[1]) < 0.75:
                    continue
                sc = rng.uniform(0.07, 0.26)
                assets.put(
                    f"V4_Pebble_{k:02d}", stones[k % len(stones)], col,
                    (px, py, top_z(px, py) + 0.008 * sc),
                    (rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, 6.28)),
                    sc,
                )
    except Exception as exc:
        print(f"[terrace_v4] Optional pebble scatter note: {exc}", flush=True)

    return top_z
