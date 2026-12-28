"""
Shot 01 V4.3 Sprawling Arrakeen Canyon Megacity — Dense Interlocking Real Sculpted Architecture.
FIXES from V4.2 Proof Audit:
  - KILLS the wide bare-sand bald alley in the foreground/midground! Packs low/mid-rise sculpted
    Arrakeen blocks (`city_market`, `city_residential`, `city_palace`) tightly shoulder-to-shoulder
    into a continuous wall-to-wall sprawling megacity with narrow organic shadowed streets!
  - Drops repetitive tall spires from 18% down to 1.2% in regular fabric, letting our 11 curated
    hero canyon-flank ziggurat & bastion monoliths anchor the skyline just like `gate0b_moodboard_d1.jpg`!
  - Adds subtle non-uniform X/Y aspect jitter (±16%) so no two neighboring blocks read as clones!
"""
from __future__ import annotations

import math
import random
import numpy as np
import bpy

from config import CIT_LOC, CIT_YAW
from cliffs_v4 import basin_z, canyon_half, canyon_mid
from vault import enhance_trellis_architecture, load_trellis_glb

ARCHETYPES = [
    ("city_market",      42.0, 4.0,  9.5),   # 0: dense low-rise walled desert bazaar quarter
    ("city_residential", 34.0, 4.0,  9.0),   # 1: medium-tall stepped courtyard compound
    ("city_palace",      48.0, 5.0, 11.0),   # 2: monumental wide colonnade civic hall
    ("city_ziggurat",    36.0, 6.0, 12.0),   # 3: towering stepped Arrakeen ziggurat monolith
    ("city_bastion",     28.0, 6.0, 10.5),   # 4: tall moisture-condenser bastion spire
]


def load_city_prototypes(proto_col: bpy.types.Collection) -> list[dict]:
    protos = []
    for idx, (name, tgt_w, sink, tile_m) in enumerate(ARCHETYPES):
        me, ext = load_trellis_glb(name, target_width=tgt_w, center_base=True, sink_base=sink)
        for m in me.materials:
            if m is not None:
                m.name = f"V4_CityMat_{name}"
                enhance_trellis_architecture(
                    m,
                    micro_tile_m=tile_m,
                    bump_dist=0.35,
                    dust_strength=0.40,
                    streak_strength=0.32,
                    use_instancer_seed=True,
                    warm_tint=(1.06, 0.96, 0.84),
                    value_mult=1.02,
                    ao_dist=14.0,
                    recessed_glow=0.35,
                )
        ob = bpy.data.objects.new(f"V4_Proto_{idx}_{name}", me)
        proto_col.objects.link(ob)
        ob.location = (idx * 120.0, -5000.0, -1000.0)
        protos.append({
            "idx": idx, "name": name, "obj": ob,
            "w": float(ext.x), "d": float(ext.y), "h": float(ext.z),
        })
        print(f"[city_v4] Prototype {idx} ({name}): {ext.x:.1f}x{ext.y:.1f}x{ext.z:.1f}m | {len(me.polygons):,} tris", flush=True)
    return protos


def generate_city_layout(protos: list[dict], seed: int = 4043) -> np.ndarray:
    """
    Wall-to-wall dense Arrakeen megacity matching `gate0b_moodboard_d1.jpg`:
      - 98.5% tight interlocking low/mid-rise `city_market` + `city_residential` + `city_palace`
      - 11 curated hero flank/avenue landmark monoliths (`city_ziggurat` & `city_bastion`)
      - Non-uniform (sx, sy, sz) per block for organic handcrafted skyline diversity!
    Returns rows: [x, y, z, proto_idx, rot_z, sx, sy, sz, b_seed]
    """
    rng = random.Random(seed)
    pts = []
    keepout = []  # (cx, cy, r)

    # 11 Curated Hero Landmarks placed cleanly along the canyon flanks & far terrace (matches D1 rhythm!)
    # (x_world, y_world, proto_idx, sx, sy, sz, yaw_deg)
    landmarks = [
        # Near-left heavy stepped ziggurat anchoring foreground left canyon (exact D1!)
        ( -42.0,  125.0, 3, 1.35, 1.30, 1.45,  14.0),
        # Mid-right monumental tall ziggurat pylon rising beside the right cliffs (exact D1 right hero tower!)
        ( 108.0,  295.0, 3, 1.55, 1.45, 2.05, -12.0),
        # Near-right terraced civic palace stepping down into the gorge
        (  82.0,  168.0, 2, 1.30, 1.25, 1.35, -16.0),
        # Mid-left canyon bastion monolith
        (-135.0,  465.0, 4, 1.45, 1.45, 1.95,  10.0),
        # Mid-far flanking monoliths framing the approach to the Citadel plinth (never cluttering center!)
        (-215.0,  890.0, 3, 1.75, 1.65, 2.10,  16.0),
        ( 265.0,  940.0, 2, 1.85, 1.70, 1.85, -14.0),
        (-285.0, 1420.0, 4, 1.90, 1.90, 2.30,   8.0),
        ( 390.0, 1510.0, 3, 2.05, 1.95, 2.35, -18.0),
        (-440.0, 2050.0, 3, 2.25, 2.15, 2.45,  12.0),
        (-180.0, 2180.0, 2, 2.35, 2.20, 2.05,   5.0),
        ( 520.0, 2080.0, 4, 2.15, 2.15, 2.55, -10.0),
    ]
    for lx, ly, pidx, sx, sy, sz, ydeg in landmarks:
        p = protos[pidx]
        lz = float(basin_z(ly))
        pts.append((lx, ly, lz, pidx, math.radians(ydeg), sx, sy, sz, rng.random()))
        keepout.append((lx, ly, max(p["w"] * sx, p["d"] * sy) * 0.46))

    # Dense wall-to-wall interlocking low/mid-rise city fabric (y = 32m .. 2750m!)
    y = 32.0
    cit_c, cit_s = math.cos(CIT_YAW), math.sin(CIT_YAW)
    while y < 2760.0:
        hw = float(canyon_half(y)) * 1.05
        mid = float(canyon_mid(y))
        dist_scale = float(np.interp(y, [35, 350, 1100, 2500], [0.78, 1.02, 1.38, 1.95]))
        ang_row = 0.06 * math.sin(y * 0.0032)
        x = mid - hw
        row_depth = 16.0

        while x < mid + hw:
            # 98.5% dense low/mid-rise interlocking market + residential + palace blocks!
            if y < 380.0:
                pidx = rng.choices([0, 1, 2, 3, 4], weights=[50, 36, 13.5, 0.3, 0.2])[0]
            else:
                pidx = rng.choices([0, 1, 2, 3, 4], weights=[46, 38, 14.5, 0.9, 0.6])[0]

            p = protos[pidx]
            s_base = dist_scale * rng.uniform(0.86, 1.18)
            sx = s_base * rng.uniform(0.86, 1.16)
            sy = s_base * rng.uniform(0.86, 1.16)
            # Keep heights rich & terraced (low market blocks vs slightly taller courtyard blocks)
            sz = s_base * rng.uniform(0.82, 1.32)
            if pidx == 0:
                sz *= rng.uniform(0.95, 1.35)
            elif pidx in (3, 4):
                sz *= rng.uniform(0.95, 1.25)
            if y > 1750.0:
                sz *= float(np.interp(y, [1750, 2750], [1.0, 0.72]))

            rot_q = rng.choice((0.0, math.pi * 0.5, math.pi, -math.pi * 0.5))
            rot = rot_q + ang_row + rng.uniform(-0.08, 0.08)
            fw = (p["d"] * sy if abs(rot_q) == math.pi * 0.5 else p["w"] * sx)
            fd = (p["w"] * sx if abs(rot_q) == math.pi * 0.5 else p["d"] * sy)
            bx = x + fw * 0.5
            by = y + rng.uniform(-2.5, 2.5) + ang_row * (bx - mid)
            rad = max(fw, fd) * 0.42

            # Keep clear ONLY of the sculpted Citadel's own footprint (let city crowd right up to its massive base!)
            dx_c, dy_c = bx - CIT_LOC[0], by - CIT_LOC[1]
            in_cit = abs(dx_c * cit_c + dy_c * cit_s) < 650.0 and abs(-dx_c * cit_s + dy_c * cit_c) < 510.0
            hit_lm = any((bx - kx) ** 2 + (by - ky) ** 2 < (kr + rad) ** 2 for kx, ky, kr in keepout)

            if not in_cit and not hit_lm:
                # Subtle organic ground-elevation step so rooflines undulate naturally like a real desert basin!
                bz = float(basin_z(by)) + rng.uniform(-1.5, 2.2)
                pts.append((bx, by, bz, pidx, rot, sx, sy, sz, rng.random()))

            # Tight interlocking alleys (-1.5m slight wall overlap to +2.8m narrow shadowed lanes — ZERO bald sand flats!)
            gap = rng.uniform(-1.6, 2.4) * dist_scale if rng.random() > 0.08 else rng.uniform(4.5, 8.5) * dist_scale
            x += max(fw * 0.72, fw + gap)
            row_depth = max(row_depth, min(fd, 42.0 * dist_scale))

        y += row_depth * 0.72 + (1.2 if rng.random() > 0.12 else 5.0) * dist_scale

    arr = np.array(pts, dtype=np.float64)
    print(f"[city_v4] Generated {len(arr):,} wall-to-wall sculpted Arrakeen city blocks across 2.75 km canyon!", flush=True)
    return arr


def build_city_instancer(pts: np.ndarray, proto_col: bpy.types.Collection, inst_col: bpy.types.Collection) -> bpy.types.Object:
    me = bpy.data.meshes.new("V4_City_Points")
    me.from_pydata(pts[:, :3].tolist(), [], [])

    def add_attr(nm: str, ty: str, vals):
        a = me.attributes.new(nm, ty, "POINT")
        a.data.foreach_set("vector" if ty == "FLOAT_VECTOR" else "value", np.asarray(vals).ravel())

    add_attr("proto", "INT", pts[:, 3].astype(np.int32))
    add_attr("rot", "FLOAT", pts[:, 4].astype(np.float32))
    add_attr("scl", "FLOAT_VECTOR", pts[:, 5:8].astype(np.float32))
    add_attr("seed", "FLOAT", pts[:, 8].astype(np.float32))

    ob = bpy.data.objects.new("V4_City_Instances", me)
    inst_col.objects.link(ob)

    ng = bpy.data.node_groups.new("GN_V4_City", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    L = ng.links.new
    gi = ng.nodes.new("NodeGroupInput")
    go = ng.nodes.new("NodeGroupOutput")

    def named(nm: str, ty: str):
        n = ng.nodes.new("GeometryNodeInputNamedAttribute")
        n.data_type = ty
        n.inputs["Name"].default_value = nm
        return n.outputs["Attribute"]

    ci = ng.nodes.new("GeometryNodeCollectionInfo")
    ci.transform_space = "ORIGINAL"
    ci.inputs["Collection"].default_value = proto_col
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True

    iop = ng.nodes.new("GeometryNodeInstanceOnPoints")
    L(gi.outputs["Geometry"], iop.inputs["Points"])
    L(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True
    L(named("proto", "INT"), iop.inputs["Instance Index"])

    cz = ng.nodes.new("ShaderNodeCombineXYZ")
    L(named("rot", "FLOAT"), cz.inputs[2])
    e2r = ng.nodes.new("FunctionNodeEulerToRotation")
    L(cz.outputs[0], e2r.inputs[0])
    L(e2r.outputs[0], iop.inputs["Rotation"])
    L(named("scl", "FLOAT_VECTOR"), iop.inputs["Scale"])

    st = ng.nodes.new("GeometryNodeStoreNamedAttribute")
    st.data_type = "FLOAT"
    st.domain = "INSTANCE"
    st.inputs["Name"].default_value = "b_seed"
    L(iop.outputs[0], st.inputs["Geometry"])
    L(named("seed", "FLOAT"), st.inputs["Value"])
    L(st.outputs[0], go.inputs[0])

    md = ob.modifiers.new("V4City", "NODES")
    md.node_group = ng
    return ob
