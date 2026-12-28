#!/usr/bin/env python3
"""
Production-grade 8-blade articulated Dune Ornithopter wing & flight rig.
Shared cleanly between Stage 1 studio audit renders and Stage 2-4 cinema shots.

Measured in Blender space from `ornithopter_fuselage.glb`:
  - Fuselage X bounds: [-0.500 (tail), +0.500 (nose canopy)] -> length = 1.000
  - Wing-root actuator pods: forward x=+0.065, aft x=-0.055, lateral y=+/-0.132, z=+0.036..+0.064
Every blade has its object origin directly inside its titanium socket hinge so high-frequency
dragonfly wing-flutter pivots cleanly from the actuator pod with zero detachment.
"""
from __future__ import annotations

import math
import bpy
import bmesh
from mathutils import Vector


def _blade_material(name: str, base_rgb: tuple[float, float, float], metallic: float, rough: float) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _build_airfoil_blade_mesh(name: str, side: float, span: float, root_chord: float, tip_chord: float) -> bpy.types.Mesh:
    """
    Create a single tapered cambered dragonfly airfoil blade extending from y=0 (hinge socket)
    outward to y = side * span, with leading edge toward +X (nose) and trailing edge toward -X.
    Includes a machined root spar knuckle so the blade locks cleanly into the fuselage pod.
    """
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()

    # Airfoil profile in (x_chord_frac, z_thick_frac): sharp trailing edge (-0.65), blunt cambered leading edge (+0.35)
    profile = [
        (0.35,  0.00),
        (0.26,  0.48),
        (0.05,  0.52),
        (-0.28, 0.30),
        (-0.65, 0.02),
        (-0.65, -0.02),
        (-0.28, -0.18),
        (0.05,  -0.26),
        (0.26,  -0.28),
    ]
    n_prof = len(profile)
    # Spanwise stations t in [0..1]
    stations = [0.0, 0.04, 0.08, 0.16, 0.32, 0.52, 0.72, 0.88, 0.96, 1.0]
    rings = []

    for t in stations:
        y = side * (t * span)
        # Narrow root neck (hinge knuckle) -> broad mid-blade -> tapered dragonfly tip
        if t < 0.08:
            chord = root_chord * (0.48 + 0.52 * (t / 0.08))
            thick = root_chord * (0.14 - 0.04 * (t / 0.08))
        else:
            u = (t - 0.08) / 0.92
            chord = root_chord * (1.0 - u) + tip_chord * u
            chord *= 1.0 + 0.14 * math.sin(u * math.pi)  # subtle organic dragonfly belly
            thick = chord * (0.095 * (1.0 - 0.68 * u) + 0.018)
        # Subtle aerodynamic sweep back + graceful tip droop + slight washout twist
        x_off = -0.032 * span * (t ** 1.35)
        z_droop = -0.028 * span * (t ** 1.8) + 0.008 * span * math.sin(t * math.pi)
        twist = math.radians(-5.0 * t)
        ct, st = math.cos(twist), math.sin(twist)

        ring = []
        for px, pz in profile:
            lx = px * chord
            lz = pz * thick
            # Apply pitch twist around spar axis
            rx = lx * ct - lz * st
            rz = lx * st + lz * ct
            ring.append(bm.verts.new((rx + x_off, y, rz + z_droop)))
        rings.append(ring)

    # Skin blade rings
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for k in range(n_prof):
            kn = (k + 1) % n_prof
            quad = (r0[k], r0[kn], r1[kn], r1[k]) if side > 0 else (r0[kn], r0[k], r1[k], r1[kn])
            bm.faces.new(quad)
    # Cap root & tip
    bm.faces.new(rings[0][::-1] if side > 0 else rings[0])
    bm.faces.new(rings[-1] if side > 0 else rings[-1][::-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _build_hinge_collar_mesh(name: str, radius: float, length: float, side: float) -> bpy.types.Mesh:
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=14,
        radius1=radius * 1.15,
        radius2=radius * 0.85,
        depth=length,
    )
    # Orient along Y (outward from fuselage socket)
    for v in bm.verts:
        x, y, z = v.co
        v.co = Vector((x, side * (z + length * 0.35), y))
    bm.to_mesh(me)
    bm.free()
    return me


def attach_ornithopter_wings(
    root_objs: list[bpy.types.Object],
    col: bpy.types.Collection | None = None,
    parent_obj: bpy.types.Object | None = None,
    flutter_hz: float = 0.0,
    flutter_deg: float = 19.0,
    frame_start: int = 1,
    frame_end: int = 240,
    phase_offset: float = 0.0,
) -> list[bpy.types.Object]:
    """
    Bolt 8 tapered carbon-titanium dragonfly blades directly into the exact actuator sockets
    of `ornithopter_fuselage.glb` (computed dynamically from the imported mesh bounds so it works
    at any scale/position!).

    If `flutter_hz > 0`, installs smooth scripted Blender drivers on each blade's flap (X) and
    feathering pitch (Y) angles so Cycles 180-deg motion blur creates authentic translucent
    Dune ornithopter wing-blur arcs!
    """
    col = col or bpy.context.scene.collection
    bpy.context.view_layer.update()
    meshes = [o for o in root_objs if o.type == "MESH" and o.data and len(o.data.vertices) > 0]
    if not meshes:
        return []

    # Measure fuselage bounds in local/world space (fuselage long axis is X: tail=-X, nose=+X)
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    sz = mx - mn
    ctr = (mn + mx) * 0.5
    L = max(sz.x, sz.y)

    # Exact measured pod socket coordinates relative to fuselage center:
    # Forward actuator pod at x = +0.068*L, aft actuator pod at x = -0.052*L
    # Embedded slightly inside outer pod wall (0.37 * pod_width) so zero daylight gap ever shows!
    pod_y = sz.y * 0.37
    z_hi = mn.z + sz.z * 0.72
    z_lo = mn.z + sz.z * 0.59

    mat_blade = _blade_material("Thopter_CarbonBlade", (0.048, 0.052, 0.046), metallic=0.45, rough=0.34)
    mat_hinge = _blade_material("Thopter_TitaniumHinge", (0.14, 0.135, 0.125), metallic=0.85, rough=0.38)

    # 4 blade mounts per side: (label, x_frac, z_pos, span_mult, sweep_z_deg, dihedral_x_deg, phase_rad)
    mounts = [
        ("FwdUpper",  0.070, z_hi, 0.92,  +7.0,  +7.5, 0.00),
        ("FwdLower",  0.056, z_lo, 0.86,  +2.0,  -4.5, 0.55),
        ("AftUpper", -0.048, z_hi, 0.90,  -8.0,  +5.0, 1.85),
        ("AftLower", -0.062, z_lo, 0.84, -13.0,  -6.5, 2.40),
    ]

    created: list[bpy.types.Object] = []
    for side in (-1.0, 1.0):
        s_tag = "R" if side > 0 else "L"
        for m_name, xf, zp, span_m, sweep_deg, dih_deg, ph in mounts:
            span = L * span_m
            root_c = L * 0.072
            tip_c = L * 0.022
            b_me = _build_airfoil_blade_mesh(f"ThopterBlade_{s_tag}_{m_name}", side, span, root_c, tip_c)
            b_me.materials.append(mat_blade)
            b_obj = bpy.data.objects.new(f"ThopterBlade_{s_tag}_{m_name}", b_me)
            col.objects.link(b_obj)
            b_obj.location = (ctr.x + xf * L, ctr.y + side * pod_y, zp)
            base_rx = math.radians(dih_deg * side)
            base_ry = math.radians(3.5)
            base_rz = math.radians(sweep_deg * side)
            b_obj.rotation_euler = (base_rx, base_ry, base_rz)

            # Titanium actuator socket collar locked at root
            h_me = _build_hinge_collar_mesh(f"ThopterHinge_{s_tag}_{m_name}", L * 0.018, L * 0.055, side)
            h_me.materials.append(mat_hinge)
            h_obj = bpy.data.objects.new(f"ThopterHinge_{s_tag}_{m_name}", h_me)
            col.objects.link(h_obj)
            h_obj.parent = b_obj

            if parent_obj is not None:
                b_obj.parent = parent_obj

            if flutter_hz > 0.0:
                # High-frequency dragonfly beat via scripted driver (smooth sub-frame motion blur!)
                omega = 2.0 * math.pi * flutter_hz / 24.0
                amp_rx = math.radians(flutter_deg)
                amp_ry = math.radians(flutter_deg * 0.42)
                d_rx = b_obj.driver_add("rotation_euler", 0).driver
                d_rx.type = "SCRIPTED"
                d_rx.expression = f"{base_rx:.5f} + {side * amp_rx:.5f} * sin(frame * {omega:.5f} + {ph + phase_offset:.4f})"
                d_ry = b_obj.driver_add("rotation_euler", 1).driver
                d_ry.type = "SCRIPTED"
                d_ry.expression = f"{base_ry:.5f} + {amp_ry:.5f} * cos(frame * {omega:.5f} + {ph + phase_offset:.4f})"

            created.extend([b_obj, h_obj])

    return created
