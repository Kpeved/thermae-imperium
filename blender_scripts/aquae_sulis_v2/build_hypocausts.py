#!/usr/bin/env python3
"""
aquae_sulis_v2/build_hypocausts.py — Museum-Grade 1:1 4th-Century AD Blender 4.0 Builder
for the Dual Subterranean Hypocausts (West & East), SW & NE Praefurnium Furnaces,
Vaulted Subterranean Service Corridor & Roman Great Drain, and All Three Walkable
Stone Staff Staircases at Aquae Sulis (Bath).

Directly matches:
  - aquae_sulis_v2/spec.py (Single Source of Truth coordinates & SUB_Y = -4.0)
  - src/world/blueprint.ts (praefurnium, tunnel, and Staff Stairs A, B, C!)

Exports:
  /home/antigravity/Kpeved/thermae-imperium/public/assets/models/as_subterranean_hypocausts.glb

Run standalone:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/aquae_sulis_v2/build_hypocausts.py
"""

import math
import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS_DIR = os.path.dirname(_THIS_DIR)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import bmesh
from mathutils import Vector

from aquae_sulis_v2.spec import (
    MAT_BRONZE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_SINTER,
    MAT_SOOT_BRICK,
    MAT_WEATHERED,
    MAT_WOOD,
    SUB_Y,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_lathe,
    export_objects_glb,
    finalize_wing_v2,
    merge_bm,
    reset_scene,
    tj,
)
from wings.bath_common import (
    add_tj_barrel_vault_solid,
    add_tj_ramp_corridor,
    add_tj_sloped_roof_x,
    add_tj_vault_rib,
)


# ==============================================================================
# Subterranean Roman Hypocaust, Furnace & Plumbing Primitives
# ==============================================================================

def _add_horizontal_cyl(bm, p0, p1, radius, segs=12, mat_idx=MAT_LEAD):
    """Watertight capped cylinder connecting arbitrary 3D Three.js points p0 -> p1."""
    v0 = tj(*p0)
    v1 = tj(*p1)
    d = v1 - v0
    length = d.length
    if length < 1e-4:
        return
    fwd = d / length
    ref = Vector((0.0, 0.0, 1.0)) if abs(fwd.z) < 0.96 else Vector((1.0, 0.0, 0.0))
    u_vec = fwd.cross(ref).normalized() * radius
    v_vec = fwd.cross(u_vec).normalized() * radius

    bm_c = bmesh.new()
    r0, r1 = [], []
    for i in range(segs):
        ang = 2.0 * math.pi * (i / segs)
        off = u_vec * math.cos(ang) + v_vec * math.sin(ang)
        r0.append(bm_c.verts.new(v0 + off))
        r1.append(bm_c.verts.new(v1 + off))
    for i in range(segs):
        ni = (i + 1) % segs
        bm_c.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    bm_c.faces.new(list(reversed(r0)))
    bm_c.faces.new(r1)
    merge_bm(bm, bm_c, mat_idx)


def _add_bessales_brick_pila(bm, px, pz, y_floor, h_total):
    """
    Historically authentic Roman Hypocaust Brick Pila Stack:
      - Broad square pedalis base tile (0.58m x 0.58m),
      - 8 staggered slightly irregular individual square terracotta bessales bricks
        (~0.38m x 0.19m) with recessed dark mortar shadow joints between courses,
      - Stepped corbelled bridging bipedalis capital (0.52m -> 0.66m) supporting the suspensura!
    """
    # 1. Broad square pedalis base tile
    add_tj_box(bm, px - 0.29, px + 0.29, y_floor, y_floor + 0.14, pz - 0.29, pz + 0.29, MAT_WEATHERED, bevel=0.008)

    # 2. Central recessed mortar core spine tying all 8 brick courses cleanly
    y_stack0 = y_floor + 0.14
    y_stack1 = y_floor + h_total - 0.36
    add_tj_box(bm, px - 0.145, px + 0.145, y_stack0, y_stack1, pz - 0.145, pz + 0.145, MAT_SOOT_BRICK)

    # 8 staggered individual square terracotta bessales bricks
    n_bricks = 8
    pitch = (y_stack1 - y_stack0) / n_bricks
    seed_base = int(round((px * 37.0 + pz * 53.0) * 10.0))
    for i in range(n_bricks):
        ox = math.sin(seed_base * 0.73 + i * 2.17) * 0.015
        oz = math.cos(seed_base * 1.13 + i * 3.41) * 0.015
        hw = 0.192 + (0.008 if (i % 2 == 0) else -0.006)
        by0 = y_stack0 + i * pitch + 0.028
        by1 = y_stack0 + (i + 1) * pitch - 0.028
        b_mat = MAT_SOOT_BRICK if (i % 3 != 1) else MAT_OPUS_RED
        add_tj_box(bm, px + ox - hw, px + ox + hw, by0, by1, pz + oz - hw, pz + oz + hw, b_mat)

    # 3. Stepped corbelled bipedalis capital supporting the suspensura slab
    add_tj_box(bm, px - 0.26, px + 0.26, y_stack1, y_stack1 + 0.16, pz - 0.26, pz + 0.26, MAT_SOOT_BRICK, bevel=0.006)
    add_tj_box(bm, px - 0.33, px + 0.33, y_stack1 + 0.16, y_floor + h_total, pz - 0.33, pz + 0.33, MAT_WEATHERED, bevel=0.008)


def _add_stone_drum_pila(bm, px, pz, y_floor, h_total):
    """
    Carved Bath-Stone Column Drum Pila (historically unique to Aquae Sulis hypocausts!):
      - Broad square stone plinth + Attic torus collar,
      - 4 stacked cylindrical weathered Bath-stone drums with mortar bed-joints,
      - Turned echinus collar + wide Bath-stone abacus capital meeting the suspensura.
    """
    add_tj_box(bm, px - 0.31, px + 0.31, y_floor, y_floor + 0.15, pz - 0.31, pz + 0.31, MAT_WEATHERED, bevel=0.010)
    add_tj_lathe(
        bm, px, pz,
        [
            (0.280, y_floor + 0.15),
            (0.290, y_floor + 0.20),
            (0.250, y_floor + 0.26),
            (0.232, y_floor + 0.30),
        ],
        segs=12, mat_idx=MAT_WEATHERED,
    )

    y_d0 = y_floor + 0.30
    y_d1 = y_floor + h_total - 0.30
    n_drums = 4
    drum_h = (y_d1 - y_d0) / n_drums
    add_tj_cyl(bm, px, y_d0, y_d1, pz, 0.188, 0.188, 10, MAT_SOOT_BRICK)
    for d in range(n_drums):
        dy0 = y_d0 + d * drum_h + 0.015
        dy1 = y_d0 + (d + 1) * drum_h - 0.015
        r_b = 0.238 - d * 0.006 + (0.005 if d % 2 == 0 else -0.004)
        ox = math.sin(px * 13.0 + d * 2.1) * 0.007
        oz = math.cos(pz * 17.0 + d * 1.7) * 0.007
        add_tj_cyl(bm, px + ox, dy0, dy1, pz + oz, r_b, r_b - 0.004, 12, MAT_WEATHERED if (d % 2 == 0) else MAT_LIMESTONE)

    add_tj_lathe(
        bm, px, pz,
        [(0.215, y_d1), (0.260, y_d1 + 0.08), (0.290, y_d1 + 0.13)],
        segs=12, mat_idx=MAT_LIMESTONE,
    )
    add_tj_box(bm, px - 0.33, px + 0.33, y_d1 + 0.13, y_floor + h_total, pz - 0.33, pz + 0.33, MAT_WEATHERED, bevel=0.010)


def _add_wall_relieving_arch(bm, cx, cz, axis, span_w, y_floor, h_total, wall_in_sgn):
    """Blind brick relieving arch + engaged impost piers articulating subterranean walls."""
    hw = span_w * 0.5
    spring_y = y_floor + h_total - hw * 0.85 - 0.18
    depth_p = 0.12
    for sgn in (-1.0, 1.0):
        u_c = sgn * (hw + 0.14)
        if axis == "x":
            z0, z1 = min(cz, cz + wall_in_sgn * depth_p), max(cz, cz + wall_in_sgn * depth_p)
            add_tj_box(bm, cx + u_c - 0.14, cx + u_c + 0.14, y_floor, spring_y, z0, z1, MAT_SOOT_BRICK)
            add_tj_box(bm, cx + u_c - 0.17, cx + u_c + 0.17, spring_y - 0.08, spring_y + 0.04,
                       min(cz, cz + wall_in_sgn * (depth_p + 0.04)), max(cz, cz + wall_in_sgn * (depth_p + 0.04)), MAT_WEATHERED)
        else:
            x0, x1 = min(cx, cx + wall_in_sgn * depth_p), max(cx, cx + wall_in_sgn * depth_p)
            add_tj_box(bm, x0, x1, y_floor, spring_y, cz + u_c - 0.14, cz + u_c + 0.14, MAT_SOOT_BRICK)
            add_tj_box(bm, min(cx, cx + wall_in_sgn * (depth_p + 0.04)), max(cx, cx + wall_in_sgn * (depth_p + 0.04)),
                       spring_y - 0.08, spring_y + 0.04, cz + u_c - 0.17, cz + u_c + 0.17, MAT_WEATHERED)

    arch_c = cz + wall_in_sgn * (depth_p * 0.5) if axis == "x" else cx + wall_in_sgn * (depth_p * 0.5)
    add_tj_arch_bay(
        bm,
        cx if axis == "x" else arch_c,
        arch_c if axis == "x" else cz,
        axis,
        span_clear=span_w,
        thickness=depth_p,
        spring_y=spring_y,
        top_y=y_floor + h_total,
        segs=7,
        mat_spandrel=MAT_SOOT_BRICK,
        mat_voussoir=MAT_OPUS_RED,
        with_keystone=True,
        with_archivolt=False,
        arch_depth=0.20,
    )


def _add_tunnel_portal_arch(bm, cx, cz, axis, clear_w, y_floor, h_total, thickness=0.34, mat_v=MAT_WEATHERED):
    """Arched brick & stone tunnel portal framing subterranean chamber openings & bends."""
    hw = clear_w * 0.5
    spring_y = y_floor + h_total - hw - 0.06
    for sgn in (-1.0, 1.0):
        u_c = sgn * (hw + 0.12)
        if axis == "x":
            add_tj_box(bm, cx + u_c - 0.12, cx + u_c + 0.12, y_floor, spring_y, cz - thickness * 0.5, cz + thickness * 0.5, MAT_SOOT_BRICK)
            add_tj_box(bm, cx + u_c - 0.15, cx + u_c + 0.15, spring_y - 0.07, spring_y + 0.04, cz - thickness * 0.56, cz + thickness * 0.56, mat_v)
        else:
            add_tj_box(bm, cx - thickness * 0.5, cx + thickness * 0.5, y_floor, spring_y, cz + u_c - 0.12, cz + u_c + 0.12, MAT_SOOT_BRICK)
            add_tj_box(bm, cx - thickness * 0.56, cx + thickness * 0.56, spring_y - 0.07, spring_y + 0.04, cz + u_c - 0.15, cz + u_c + 0.15, mat_v)
    add_tj_arch_bay(
        bm, cx, cz, axis,
        span_clear=clear_w, thickness=thickness,
        spring_y=spring_y, top_y=y_floor + h_total,
        segs=7, mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=mat_v,
        with_keystone=True, with_archivolt=False, arch_depth=0.22,
    )


def _add_pipe_flange_and_stopcock(bm, fx, py_pipe, fz, pr, y_ceil, axis="x", with_stopcock=True):
    """Cast-bronze pipe collar flange, ceiling suspension strap, and optional rotary T-handle stopcock."""
    if axis == "x":
        _add_horizontal_cyl(bm, (fx - 0.045, py_pipe, fz), (fx + 0.045, py_pipe, fz), pr + 0.036, segs=10, mat_idx=MAT_BRONZE)
    else:
        _add_horizontal_cyl(bm, (fx, py_pipe, fz - 0.045), (fx, py_pipe, fz + 0.045), pr + 0.036, segs=10, mat_idx=MAT_BRONZE)
    # Ceiling bronze strap hanger
    add_tj_box(bm, fx - 0.03, fx + 0.03, py_pipe + pr * 0.4, y_ceil + 0.01, fz - 0.03, fz + 0.03, MAT_BRONZE)
    if with_stopcock:
        add_tj_cyl(bm, fx, py_pipe - pr - 0.16, py_pipe - pr + 0.02, fz, 0.032, 0.042, 8, MAT_BRONZE)
        if axis == "x":
            add_tj_box(bm, fx - 0.14, fx + 0.14, py_pipe - pr - 0.18, py_pipe - pr - 0.13, fz - 0.024, fz + 0.024, MAT_BRONZE)
        else:
            add_tj_box(bm, fx - 0.024, fx + 0.024, py_pipe - pr - 0.18, py_pipe - pr - 0.13, fz - 0.14, fz + 0.14, MAT_BRONZE)


def _add_praefurnium_furnace_assembly(bm, cx, cz, facing: str, y_floor, h_total):
    """
    Monumental Brick-Arched Roman Praefurnium Furnace (`F`):
      - Rusticated Bath-stone & terracotta brick cheek piers + molded stone impost blocks,
      - Deep semicircular brick-arched firebox with proud sculpted limestone keystone & archivolt,
      - Raised brick hearth + sculpted glowing ember coal mound (MAT_SINTER / MAT_OPUS_RED / MAT_GOLD),
      - Heavy forged iron/lead firebox grate bars + arched firebox iron collar + stacked cedar firewood,
      - Overhead Cast-Bronze *Testudo* Hot-Water Boiler Tank (MAT_BRONZE) cradled on stepped masonry corbels!

    (cx, cz) is the center of the firebox mouth; `facing` is '+x' (SW Furnace) or '+z' (NE Furnace).
    """
    if facing == "+x":
        fx, fz, tx, tz = 1.0, 0.0, 0.0, 1.0
        arch_axis = "z"
    else:  # '+z'
        fx, fz, tx, tz = 0.0, 1.0, 1.0, 0.0
        arch_axis = "x"

    def pt_w(u_lat, y_val, d_fwd):
        return (cx + tx * u_lat + fx * d_fwd, y_val, cz + tz * u_lat + fz * d_fwd)

    def local_box(u0, u1, ay0, ay1, d0, d1, mat_i, bevel=0.0):
        x0, _, z0 = pt_w(u0, ay0, d0)
        x1, _, z1 = pt_w(u1, ay1, d1)
        add_tj_box(bm, min(x0, x1), max(x0, x1), ay0, ay1, min(z0, z1), max(z0, z1), mat_i, bevel=bevel)

    # 1. Twin Rusticated Bath-Stone & Brick Furnace Cheek Piers (flanking clear 1.90m firebox mouth)
    #    Depth runs from d = -1.35 (back flue wall) forward to d = +0.55 (front face!)
    for sgn in (-1.0, 1.0):
        u_in = sgn * 0.95
        u_out = sgn * 1.85
        ulo, uhi = min(u_in, u_out), max(u_in, u_out)
        # Base plinth + main masonry cheek pier
        local_box(ulo - 0.05, uhi + 0.05, y_floor, y_floor + 0.22, -1.35, 0.62, MAT_WEATHERED, bevel=0.012)
        local_box(ulo, uhi, y_floor + 0.22, y_floor + h_total, -1.35, 0.55, MAT_SOOT_BRICK)
        # Rusticated limestone quoin blocks on front face
        for qy in (0.38, 0.84, 1.56, 2.04):
            local_box(ulo + 0.04, uhi - 0.04, y_floor + qy, y_floor + qy + 0.24, 0.53, 0.62, MAT_LIMESTONE)
        # Carved Bath-stone impost cap carrying the furnace arch springing at y_floor + 1.26
        local_box(ulo - 0.06, uhi + 0.06, y_floor + 1.16, y_floor + 1.32, -1.35, 0.66, MAT_FRIEZE, bevel=0.010)

    # Back brick fire-wall & recessed flue chimney shaft behind the firebox (d = -1.40 .. -1.05)
    local_box(-1.85, 1.85, y_floor, y_floor + h_total, -1.40, -1.02, MAT_SOOT_BRICK)
    # Tapered inner heat-baffle firebrick lining along sides of firebox
    local_box(-0.96, -0.82, y_floor, y_floor + 1.24, -1.02, 0.48, MAT_OPUS_RED)
    local_box( 0.82,  0.96, y_floor, y_floor + 1.24, -1.02, 0.48, MAT_OPUS_RED)

    # 2. Deep Brick-Arched Firebox Tunnel & Proud Sculpted Front Stone Voussoir Arch!
    arch_x, _, arch_z = pt_w(0.0, y_floor, 0.05)
    add_tj_arch_bay(
        bm, arch_x, arch_z, arch_axis,
        span_clear=1.90, thickness=1.02,
        spring_y=y_floor + 1.26, top_y=y_floor + h_total,
        segs=11, mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_LIMESTONE,
        with_keystone=True, with_archivolt=True, arch_depth=0.30,
    )
    # Recessed inner brick barrel vault over the rear firebox depth (d = -1.02 .. -0.45)
    rear_x, _, rear_z = pt_w(0.0, y_floor, -0.74)
    add_tj_arch_bay(
        bm, rear_x, rear_z, arch_axis,
        span_clear=1.68, thickness=0.60,
        spring_y=y_floor + 1.18, top_y=y_floor + h_total,
        segs=9, mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_OPUS_RED,
        with_keystone=False, with_archivolt=False, arch_depth=0.22,
    )

    # 3. Raised Brick Ash-Pit Hearth, Forged Iron Grate Bars & Glowing Ember Coal Bed!
    # Ash pit curb & lower ash chamber
    local_box(-0.88, 0.88, y_floor, y_floor + 0.14, -1.00, 0.72, MAT_WEATHERED, bevel=0.010)
    local_box(-0.86, 0.86, y_floor + 0.14, y_floor + 0.34, -1.00, 0.38, MAT_SOOT_BRICK)
    # Forged dark-iron/lead grate frame & 9 grate bars spanning across the hearth mouth!
    local_box(-0.84, 0.84, y_floor + 0.34, y_floor + 0.41, 0.32, 0.44, MAT_LEAD)
    local_box(-0.84, 0.84, y_floor + 0.34, y_floor + 0.41, -0.94, -0.82, MAT_LEAD)
    for i in range(9):
        u_bar = -0.72 + i * 0.18
        local_box(u_bar - 0.025, u_bar + 0.025, y_floor + 0.36, y_floor + 0.42, -0.86, 0.38, MAT_LEAD)
    # Vertical iron firebox guard bars flanking the mouth
    for sgn in (-1.0, 1.0):
        local_box(sgn * 0.84 - 0.03, sgn * 0.84 + 0.03, y_floor + 0.14, y_floor + 1.24, 0.42, 0.50, MAT_LEAD)

    # Sculpted Glowing Ember Hearth Bed (layered faceted glowing coal mound!)
    local_box(-0.76, 0.76, y_floor + 0.42, y_floor + 0.58, -0.90, 0.24, MAT_SINTER, bevel=0.04)
    local_box(-0.56, 0.56, y_floor + 0.54, y_floor + 0.72, -0.76, 0.10, MAT_OPUS_RED, bevel=0.05)
    # Bright glowing golden-orange coal core nuggets & charred log stubs on the ember bed
    for (eu, ey, ed, er) in [
        (-0.34, 0.68, -0.25, 0.11),
        ( 0.02, 0.74, -0.32, 0.13),
        ( 0.32, 0.67, -0.20, 0.10),
        (-0.15, 0.64,  0.04, 0.09),
        ( 0.20, 0.63,  0.06, 0.09),
    ]:
        local_box(eu - er, eu + er, y_floor + ey - er * 0.55, y_floor + ey + er * 0.55, ed - er, ed + er, MAT_GOLD, bevel=er * 0.30)
    # Two half-charred cedar logs crossed over the glowing embers!
    add_tj_beam_3d(bm, pt_w(-0.48, y_floor + 0.62, 0.14), pt_w(0.36, y_floor + 0.76, -0.42), 0.052, 0.048, MAT_WOOD)
    add_tj_beam_3d(bm, pt_w( 0.44, y_floor + 0.62, 0.10), pt_w(-0.30, y_floor + 0.78, -0.48), 0.048, 0.046, MAT_WOOD)

    # Neat stack of split Roman cedar firewood logs stacked beside the outer cheek pier (d = +0.10..+0.95)
    for row in range(3):
        n_logs = 4 - row
        for j in range(n_logs):
            lu = 1.98 + (j + row * 0.5) * 0.16
            ly = y_floor + 0.075 + row * 0.135
            _add_horizontal_cyl(bm, pt_w(lu, ly, -0.15), pt_w(lu, ly, 0.85), 0.068, segs=8, mat_idx=MAT_WOOD)

    # 4. Overhead Cast-Bronze *Testudo* Hot-Water Boiler Tank (MAT_BRONZE) on Stepped Stone Corbels!
    #    Centered cleanly forward of the arch crown at d = +0.80, Y = y_floor + 2.18, spanning u = -1.04..+1.04!
    for sgn in (-1.0, 1.0):
        u_in = sgn * 0.96
        u_out = sgn * 1.38
        ulo, uhi = min(u_in, u_out), max(u_in, u_out)
        # Stepped stone corbel brackets projecting forward from the cheek piers
        local_box(ulo, uhi, y_floor + 1.62, y_floor + 1.84, 0.45, 0.95, MAT_WEATHERED)
        local_box(ulo, uhi, y_floor + 1.84, y_floor + 2.08, 0.45, 1.24, MAT_LIMESTONE, bevel=0.010)

    boiler_d = 0.84
    boiler_y = y_floor + 2.22
    boiler_r = 0.25
    p_b0 = pt_w(-1.02, boiler_y, boiler_d)
    p_b1 = pt_w(+1.02, boiler_y, boiler_d)
    _add_horizontal_cyl(bm, p_b0, p_b1, boiler_r, segs=16, mat_idx=MAT_BRONZE)
    # Bolted bronze end-flanges & domed caps
    for sgn in (-1.0, 1.0):
        _add_horizontal_cyl(bm, pt_w(sgn * 0.98, boiler_y, boiler_d), pt_w(sgn * 1.06, boiler_y, boiler_d), boiler_r + 0.032, segs=16, mat_idx=MAT_BRONZE)
        _add_horizontal_cyl(bm, pt_w(sgn * 1.06, boiler_y, boiler_d), pt_w(sgn * 1.15, boiler_y, boiler_d), boiler_r * 0.70, segs=12, mat_idx=MAT_BRONZE)
    # 4 Forged-bronze barrel reinforcement hoops
    for bu in (-0.72, -0.24, 0.24, 0.72):
        _add_horizontal_cyl(bm, pt_w(bu - 0.03, boiler_y, boiler_d), pt_w(bu + 0.03, boiler_y, boiler_d), boiler_r + 0.022, segs=16, mat_idx=MAT_BRONZE)
    # Vertical bronze steam-expansion dome rising cleanly into the suspensura ceiling + rear heat flue pipe
    bx_c, _, bz_c = pt_w(0.0, boiler_y, boiler_d)
    add_tj_cyl(bm, bx_c, boiler_y + boiler_r - 0.04, y_floor + h_total + 0.02, bz_c, 0.15, 0.18, 12, MAT_BRONZE)
    add_tj_cyl(bm, bx_c, y_floor + h_total - 0.08, y_floor + h_total, bz_c, 0.24, 0.24, 12, MAT_BRONZE)
    _add_horizontal_cyl(bm, pt_w(0.0, boiler_y, 0.45), pt_w(0.0, boiler_y, boiler_d - boiler_r + 0.04), 0.13, segs=10, mat_idx=MAT_BRONZE)
    # Riveted front bronze inspection hatch boss catching firelight!
    _add_horizontal_cyl(bm, pt_w(0.0, boiler_y, boiler_d + boiler_r - 0.03), pt_w(0.0, boiler_y, boiler_d + boiler_r + 0.06), 0.13, segs=10, mat_idx=MAT_BRONZE)

    return pt_w(0.0, boiler_y, boiler_d)


def _add_inset_stone_stair_flight(
    bm,
    x_top: float,
    x_bot: float,
    z0: float,
    z1: float,
    y_top: float,
    y_bot: float,
    steps: int = 16,
    headroom: float = 2.55,
    ceil_cap_y: float = -1.20,
):
    """
    Walkable 16-step Bath-stone staff staircase descending along X inside the North lane
    (z0..z1) of the Vaulted Service Corridor, with:
      - Solid individual stepped Bath-stone treads resting on a sloped brick spine,
      - Stepped brick/stone parapet balustrade along the South edge (z1),
      - Sloped vaulted brick stairwell ceiling riding `headroom` above the steps wherever
        needed (joining smoothly into the Service Corridor vault without any headroom clash!).
    """
    dx = x_bot - x_top
    dy = y_bot - y_top
    x_lo, x_hi = min(x_top, x_bot), max(x_top, x_bot)

    # 1. Sloped brick supporting spine beneath the steps (thick 0.34m solid ramp)
    y_xlo = y_top if x_top < x_bot else y_bot
    y_xhi = y_bot if x_top < x_bot else y_top
    add_tj_sloped_roof_x(bm, x_lo, x_hi, z0, z1, y_xlo - 0.04, y_xhi - 0.04, thickness=0.34, mat_idx=MAT_SOOT_BRICK)

    # 2. Individual walkable Bath-stone stair treads + solid masonry riser fill down to floor
    for i in range(steps):
        t0 = i / steps
        t1 = (i + 1) / steps
        sx0 = x_top + dx * t0
        sx1 = x_top + dx * t1
        sy = y_top + dy * (0.5 * (t0 + t1))
        lo_x, hi_x = min(sx0, sx1), max(sx0, sx1)
        # Solid masonry riser & under-step support down to floor (strictly below limestone tread!)
        add_tj_box(bm, lo_x + 0.012, hi_x - 0.012, max(y_bot, sy - 0.26), sy - 0.042, z0 + 0.015, z1 - 0.015, MAT_WEATHERED)
        if sy - 0.26 > y_bot + 0.02:
            add_tj_box(bm, lo_x + 0.015, hi_x - 0.015, y_bot, sy - 0.258, z0, z1, MAT_SOOT_BRICK)
        # Crisp proud Bath-limestone walking tread slab (zero coplanar overlap!)
        add_tj_box(bm, lo_x - 0.008, hi_x + 0.008, sy - 0.040, sy + 0.020, z0 + 0.010, z1 - 0.010, MAT_LIMESTONE, bevel=0.005)

    # 3. South parapet handrail wall (z1 .. z1 + 0.14) rising ~0.85m above the steps (or meeting vault crown)
    add_tj_sloped_roof_x(bm, x_lo, x_hi, z1 - 0.02, z1 + 0.14, y_xlo + 0.85, y_xhi + 0.85, thickness=0.95, mat_idx=MAT_SOOT_BRICK)
    add_tj_sloped_roof_x(bm, x_lo, x_hi, z1 - 0.04, z1 + 0.16, y_xlo + 0.92, y_xhi + 0.92, thickness=0.09, mat_idx=MAT_LIMESTONE)

    # 4. Sloped brick stairwell ceiling riding smoothly `headroom` above the steps + enclosing cheek walls!
    cy_xlo = max(ceil_cap_y, y_xlo + headroom)
    cy_xhi = max(ceil_cap_y, y_xhi + headroom)
    add_tj_sloped_roof_x(bm, x_lo - 0.15, x_hi + 0.15, z0 - 0.28, z1 + 0.22, cy_xlo + 0.28, cy_xhi + 0.28, thickness=0.30, mat_idx=MAT_SOOT_BRICK)
    # North stairwell cheek wall rising from SUB_Y up to sloped stairwell ceiling
    add_tj_sloped_roof_x(bm, x_lo - 0.15, x_hi + 0.15, z0 - 0.30, z0, cy_xlo + 0.10, cy_xhi + 0.10, thickness=(max(cy_xlo, cy_xhi) - y_bot + 0.20), mat_idx=MAT_SOOT_BRICK)
    # South upper stairwell enclosure wall (from vault crown Y = ceil_cap_y - 0.06 up to sloped stairwell ceiling!)
    if max(cy_xlo, cy_xhi) > ceil_cap_y + 0.05:
        y_wall_bot = ceil_cap_y - 0.16
        # Step-free watertight quadrilateral spandrel curtain along z1 .. z1 + 0.18
        bm_sp = bmesh.new()
        zb0, zb1 = z1 - 0.02, z1 + 0.18
        v_bl0 = bm_sp.verts.new(tj(x_lo, y_wall_bot, zb0))
        v_bl1 = bm_sp.verts.new(tj(x_hi, y_wall_bot, zb0))
        v_tl0 = bm_sp.verts.new(tj(x_lo, max(y_wall_bot + 0.05, cy_xlo + 0.08), zb0))
        v_tl1 = bm_sp.verts.new(tj(x_hi, max(y_wall_bot + 0.05, cy_xhi + 0.08), zb0))
        v_br0 = bm_sp.verts.new(tj(x_lo, y_wall_bot, zb1))
        v_br1 = bm_sp.verts.new(tj(x_hi, y_wall_bot, zb1))
        v_tr0 = bm_sp.verts.new(tj(x_lo, max(y_wall_bot + 0.05, cy_xlo + 0.08), zb1))
        v_tr1 = bm_sp.verts.new(tj(x_hi, max(y_wall_bot + 0.05, cy_xhi + 0.08), zb1))
        for q in [
            (v_bl0, v_bl1, v_tl1, v_tl0),
            (v_br1, v_br0, v_tr0, v_tr1),
            (v_bl0, v_br0, v_br1, v_bl1),
            (v_tl0, v_tl1, v_tr1, v_tr0),
            (v_bl0, v_tl0, v_tr0, v_br0),
            (v_bl1, v_br1, v_tr1, v_tl1),
        ]:
            try:
                bm_sp.faces.new(q)
            except ValueError:
                pass
        merge_bm(bm, bm_sp, MAT_SOOT_BRICK)


# ==============================================================================
# MAIN WING BUILDER: DUAL SUBTERRANEAN HYPOCAUSTS, PRAEFURNIA & GREAT DRAIN
# ==============================================================================

def build_hypocausts():
    bm = bmesh.new()
    H = 2.60  # SUB_Y = -4.0 -> suspensura ceiling underside Y = -1.40!
    Y_CEIL = SUB_Y + H  # -1.40

    # ==========================================================================
    # 1. WEST HYPOCAUST & SW PRAEFURNIUM (X: -39.6 .. -24.6, Z: -1.4 .. +12.2)
    # ==========================================================================
    WX0, WX1 = -39.6, -24.6
    WZ0, WZ1 = -1.4, 12.2

    # Soot-darkened brick floor + weathered stone furnace stoking hearth apron + brick suspensura ceiling
    add_tj_box(bm, WX0 - 0.35, WX1 + 0.35, SUB_Y - 0.32, SUB_Y, WZ0 - 0.35, WZ1 + 0.35, MAT_SOOT_BRICK)
    add_tj_box(bm, -37.20, -34.20, SUB_Y - 0.01, SUB_Y + 0.014, 6.60, 10.40, MAT_WEATHERED)
    add_tj_box(bm, WX0 - 0.35, WX1 + 0.35, Y_CEIL, Y_CEIL + 0.25, WZ0 - 0.35, WZ1 + 0.35, MAT_SOOT_BRICK)

    # Transverse brick suspensura support ribs across the West Hypocaust ceiling
    for rx in (-38.2, -35.8, -33.4, -31.0, -28.6, -26.2):
        add_tj_box(bm, rx - 0.20, rx + 0.20, Y_CEIL - 0.20, Y_CEIL, WZ0, WZ1, MAT_SOOT_BRICK)

    # Outer West Hypocaust brick perimeter walls
    # West wall (X = -39.6)
    add_tj_box(bm, WX0 - 0.38, WX0, SUB_Y, Y_CEIL, WZ0 - 0.38, WZ1 + 0.38, MAT_SOOT_BRICK)
    # North wall (Z = -1.4)
    add_tj_box(bm, WX0 - 0.38, WX1 + 0.38, SUB_Y, Y_CEIL, WZ0 - 0.38, WZ0, MAT_SOOT_BRICK)
    # East wall (X = -24.6) with WIDE arched opening into Vaulted Service Corridor (Z = +10.0..+12.2!)
    add_tj_box(bm, WX1, WX1 + 0.38, SUB_Y, Y_CEIL, WZ0 - 0.38, 10.00, MAT_SOOT_BRICK)
    # South wall (Z = +12.2) with WIDE arched opening into Staff Stair C vestibule (X = -27.2..-25.2!)
    add_tj_box(bm, WX0 - 0.38, -27.20, SUB_Y, Y_CEIL, WZ1, WZ1 + 0.38, MAT_SOOT_BRICK)
    add_tj_box(bm, -25.20, WX1 + 0.38, SUB_Y, Y_CEIL, WZ1, WZ1 + 0.38, MAT_SOOT_BRICK)

    # Framed arched portals at East Service Corridor entry & South Staff Stair C entry
    _add_tunnel_portal_arch(bm, WX1 + 0.16, 11.15, "z", clear_w=2.10, y_floor=SUB_Y, h_total=H, thickness=0.38, mat_v=MAT_WEATHERED)
    _add_tunnel_portal_arch(bm, -26.20, WZ1 + 0.16, "x", clear_w=1.96, y_floor=SUB_Y, h_total=H, thickness=0.38, mat_v=MAT_WEATHERED)

    # Blind brick relieving arches articulating the West Hypocaust soot walls
    for rx in (-36.8, -33.2, -29.6, -26.4):
        _add_wall_relieving_arch(bm, rx, WZ0, "x", span_w=2.20, y_floor=SUB_Y, h_total=H, wall_in_sgn=+1.0)
    for rz in (1.4, 4.6, 7.8):
        _add_wall_relieving_arch(bm, WX1, rz, "z", span_w=2.30, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)
    _add_wall_relieving_arch(bm, WX0, 2.0, "z", span_w=2.40, y_floor=SUB_Y, h_total=H, wall_in_sgn=+1.0)
    _add_wall_relieving_arch(bm, -31.8, WZ1, "x", span_w=2.40, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)

    # --- 1A. Grids of 8-Course Staggered Bessales Brick Pilae + Bath-Stone Support Drums ---
    # Keeping wide clear central aisles around X = -32..-26, Z = +2..+10 AND stoking lane X = -36.8..-31.5, Z = +6.8..+10.2!
    west_brick_pilae = [
        # North grid under Men's West Tepidarium L & Ante Room N (Z = -0.2, +1.2)
        (-38.2, -0.2), (-36.6, -0.2), (-35.0, -0.2), (-33.4, -0.2), (-31.8, -0.2),
        (-30.2, -0.2), (-28.6, -0.2), (-27.0, -0.2), (-25.6, -0.2),
        (-38.2,  1.2), (-36.6,  1.2), (-35.0,  1.2), (-33.4,  1.2), (-31.8,  1.2),
        (-30.2,  1.2), (-28.6,  1.2), (-27.0,  1.2), (-25.6,  1.2),
        # NW grid under Men's West Caldarium North (Z = +2.8, +4.4)
        (-38.2,  2.8), (-36.6,  2.8), (-35.0,  2.8), (-33.4,  2.8),
        (-38.2,  4.4), (-36.6,  4.4), (-35.0,  4.4), (-33.4,  4.4),
        # SW corner support beside furnace South wall
        (-35.4, 11.2),
    ]
    for (px, pz) in west_brick_pilae:
        _add_bessales_brick_pila(bm, px, pz, SUB_Y, H)

    # Brick suspensura bridging arches spanning between adjacent North & NW pilae!
    for pz in (-0.2, 1.2):
        for ax in (-37.4, -35.8, -34.2, -32.6, -31.0, -29.4, -27.8, -26.3):
            add_tj_arch_bay(
                bm, ax, pz, "x", span_clear=0.92, thickness=0.36,
                spring_y=Y_CEIL - 0.54, top_y=Y_CEIL, segs=5,
                mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_OPUS_RED,
                with_keystone=False, with_archivolt=False, arch_depth=0.14,
            )
    for pz in (2.8, 4.4):
        for ax in (-37.4, -35.8, -34.2):
            add_tj_arch_bay(
                bm, ax, pz, "x", span_clear=0.92, thickness=0.36,
                spring_y=Y_CEIL - 0.54, top_y=Y_CEIL, segs=5,
                mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_OPUS_RED,
                with_keystone=False, with_archivolt=False, arch_depth=0.14,
            )

    # Carved Bath-Stone Column Support Drums framing the wide central walking aisle!
    west_stone_drums = [
        (-31.6,  2.6), (-29.2,  2.6), (-26.8,  2.6),   # North flank of wide central aisle
        (-25.5,  5.0), (-25.5,  7.6),                   # East flank along East wall
        (-33.4,  5.8),                                  # Framing furnace approach North
        (-33.6, 11.1), (-31.4, 11.1), (-29.2, 11.1),    # South edge along Z=11.1
    ]
    for (px, pz) in west_stone_drums:
        _add_stone_drum_pila(bm, px, pz, SUB_Y, H)

    # --- 1B. Massive Brick-Arched SW Praefurnium Furnace (`F`) at X = -38.2, Z = +8.5 ---
    sw_boiler_pos = _add_praefurnium_furnace_assembly(bm, -38.20, 8.50, facing="+x", y_floor=SUB_Y, h_total=H)

    # --- 1C. West Hypocaust Ceiling Mendip-Lead Pipes & Cast-Bronze Stopcocks ---
    py_w = Y_CEIL - 0.18  # -1.58m cleanly tucked along ceiling joists!
    pr = 0.080
    # Branch W1: Northward from SW Boiler (X=-37.36, Z=7.4 -> +0.6) feeding West Caldarium / Far-West Bath
    _add_horizontal_cyl(bm, (sw_boiler_pos[0], py_w, 7.36), (sw_boiler_pos[0], py_w, 0.60), pr, segs=10, mat_idx=MAT_LEAD)
    add_tj_cyl(bm, sw_boiler_pos[0], py_w - 0.04, Y_CEIL + 0.04, 0.60, pr + 0.01, pr + 0.03, 10, MAT_LEAD)
    add_tj_cyl(bm, sw_boiler_pos[0], Y_CEIL - 0.07, Y_CEIL + 0.01, 0.60, pr + 0.06, pr + 0.06, 10, MAT_BRONZE)
    _add_pipe_flange_and_stopcock(bm, sw_boiler_pos[0], py_w, 5.20, pr, Y_CEIL, axis="z", with_stopcock=True)
    _add_pipe_flange_and_stopcock(bm, sw_boiler_pos[0], py_w, 2.20, pr, Y_CEIL, axis="z", with_stopcock=False)

    # Branch W2: Main East Hot-Water Distribution Line from Boiler East -> Service Corridor (X=-37.1..-24.4, Z=8.5 -> 11.3)!
    _add_horizontal_cyl(bm, (sw_boiler_pos[0] + 0.18, py_w, 8.50), (-29.00, py_w, 8.50), pr * 0.96, segs=10, mat_idx=MAT_LEAD)
    _add_horizontal_cyl(bm, (-29.00, py_w, 8.50), (-29.00, py_w, 10.45), pr * 0.96, segs=10, mat_idx=MAT_LEAD)
    _add_horizontal_cyl(bm, (-29.00, py_w, 10.45), (-24.50, py_w, 10.45), pr * 0.96, segs=10, mat_idx=MAT_LEAD)
    # Riser branch up into Circular Laconicum (X=-29.0, Z=8.5)
    add_tj_cyl(bm, -29.00, py_w - 0.04, Y_CEIL + 0.04, 8.50, pr + 0.01, pr + 0.03, 10, MAT_LEAD)
    add_tj_cyl(bm, -29.00, Y_CEIL - 0.07, Y_CEIL + 0.01, 8.50, pr + 0.06, pr + 0.06, 10, MAT_BRONZE)
    for fx in (-35.20, -32.00, -29.40):
        _add_pipe_flange_and_stopcock(bm, fx, py_w, 8.50, pr * 0.96, Y_CEIL, axis="x", with_stopcock=(abs(fx + 32.0) < 0.2))
    _add_pipe_flange_and_stopcock(bm, -26.50, py_w, 10.45, pr * 0.96, Y_CEIL, axis="x", with_stopcock=True)

    # ==========================================================================
    # 2. EAST HYPOCAUST & NE PRAEFURNIUM (X: +24.6 .. +36.4, Z: -10.0 .. +7.6)
    # ==========================================================================
    EX0, EX1 = 24.6, 36.4
    EZ0, EZ1 = -10.0, 7.6

    # Soot-darkened brick floor + furnace stoking hearth apron + brick suspensura ceiling
    add_tj_box(bm, EX0 - 0.35, EX1 + 0.35, SUB_Y - 0.32, SUB_Y, EZ0 - 0.35, EZ1 + 0.35, MAT_SOOT_BRICK)
    add_tj_box(bm, 28.80, 32.20, SUB_Y - 0.01, SUB_Y + 0.014, -8.30, -5.60, MAT_WEATHERED)
    add_tj_box(bm, EX0 - 0.35, EX1 + 0.35, Y_CEIL, Y_CEIL + 0.25, EZ0 - 0.35, EZ1 + 0.35, MAT_SOOT_BRICK)

    # Transverse brick suspensura ceiling joists spanning E-W across East Hypocaust
    for rz in (-8.4, -5.8, -3.2, -0.6, 2.0, 4.6, 6.8):
        add_tj_box(bm, EX0, EX1, Y_CEIL - 0.20, Y_CEIL, rz - 0.20, rz + 0.20, MAT_SOOT_BRICK)

    # Outer East Hypocaust brick walls
    # North wall (Z = -10.0) housing NE Praefurnium Furnace (`F`) at X = +30.5, Z = -9.2
    add_tj_box(bm, EX0 - 0.38, EX1 + 0.38, SUB_Y, Y_CEIL, EZ0 - 0.38, EZ0, MAT_SOOT_BRICK)
    # West wall (X = +24.6) & East wall (X = +36.4)
    add_tj_box(bm, EX0 - 0.38, EX0, SUB_Y, Y_CEIL, EZ0 - 0.38, EZ1 + 0.38, MAT_SOOT_BRICK)
    add_tj_box(bm, EX1, EX1 + 0.38, SUB_Y, Y_CEIL, EZ0 - 0.38, EZ1 + 0.38, MAT_SOOT_BRICK)
    # South wall (Z = +7.6) with WIDE arched opening into East N-S Connector Corridor (X = +25.0..+27.2!)
    add_tj_box(bm, EX0 - 0.38, 25.00, SUB_Y, Y_CEIL, EZ1, EZ1 + 0.38, MAT_SOOT_BRICK)
    add_tj_box(bm, 27.20, EX1 + 0.38, SUB_Y, Y_CEIL, EZ1, EZ1 + 0.38, MAT_SOOT_BRICK)

    _add_tunnel_portal_arch(bm, 26.10, EZ1 + 0.16, "x", clear_w=2.10, y_floor=SUB_Y, h_total=H, thickness=0.38, mat_v=MAT_WEATHERED)

    # Blind brick relieving arches articulating East Hypocaust walls
    for rz in (-6.6, -3.2, 0.2, 3.6):
        _add_wall_relieving_arch(bm, EX0, rz, "z", span_w=2.20, y_floor=SUB_Y, h_total=H, wall_in_sgn=+1.0)
        _add_wall_relieving_arch(bm, EX1, rz, "z", span_w=2.20, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)
    _add_wall_relieving_arch(bm, 30.8, EZ1, "x", span_w=2.50, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)

    # --- 2A. East Hypocaust 8-Course Staggered Bessales Brick Pilae + Stone Drums ---
    # Leaves wide clear central N-S stoking aisle (X = +28.4..+32.6, Z = -7.6..+6.8)
    # & South entry lane (X = +25.2..+29.0, Z = +3.8..+7.4)!
    east_brick_pilae = []
    for pz in (-8.2, -6.6, -5.0, -3.4, -1.8, -0.2, 1.4, 3.0):
        east_brick_pilae.append((25.8, pz))
        east_brick_pilae.append((27.4, pz))
    for pz in (-8.2, -6.6, -5.0, -3.4, -1.8, -0.2, 1.4, 3.0, 4.6, 6.2):
        east_brick_pilae.append((33.6, pz))
        east_brick_pilae.append((35.2, pz))
    for (px, pz) in east_brick_pilae:
        _add_bessales_brick_pila(bm, px, pz, SUB_Y, H)

    # Overhead brick bridging arches connecting paired pilae columns in East Hypocaust
    for pz in (-8.2, -6.6, -5.0, -3.4, -1.8, -0.2, 1.4, 3.0):
        add_tj_arch_bay(
            bm, 26.60, pz, "x", span_clear=0.92, thickness=0.36,
            spring_y=Y_CEIL - 0.54, top_y=Y_CEIL, segs=5,
            mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_OPUS_RED,
            with_keystone=False, with_archivolt=False, arch_depth=0.14,
        )
    for pz in (-8.2, -6.6, -5.0, -3.4, -1.8, -0.2, 1.4, 3.0, 4.6, 6.2):
        add_tj_arch_bay(
            bm, 34.40, pz, "x", span_clear=0.92, thickness=0.36,
            spring_y=Y_CEIL - 0.54, top_y=Y_CEIL, segs=5,
            mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_OPUS_RED,
            with_keystone=False, with_archivolt=False, arch_depth=0.14,
        )

    # Carved Bath-Stone Support Drums framing the Women's East Hypocaust central aisle
    for (px, pz) in [(28.8, 6.0), (31.6, 6.0), (28.6, -5.4), (32.4, -5.4)]:
        _add_stone_drum_pila(bm, px, pz, SUB_Y, H)

    # --- 2B. Brick-Arched NE Praefurnium Furnace (`F`) at X = +30.5, Z = -9.2 ---
    ne_boiler_pos = _add_praefurnium_furnace_assembly(bm, 30.50, -9.20, facing="+z", y_floor=SUB_Y, h_total=H)

    # --- 2C. East Hypocaust Ceiling Mendip-Lead Supply Pipes & Bronze Stopcocks ---
    # Branch E1: Westward from NE Boiler toward Women's NE Hot Plunge (X = +27.0, Z = -8.36)
    _add_horizontal_cyl(bm, (29.40, py_w, ne_boiler_pos[2]), (27.00, py_w, ne_boiler_pos[2]), pr, segs=10, mat_idx=MAT_LEAD)
    add_tj_cyl(bm, 27.00, py_w - 0.04, Y_CEIL + 0.04, ne_boiler_pos[2], pr + 0.01, pr + 0.03, 10, MAT_LEAD)
    add_tj_cyl(bm, 27.00, Y_CEIL - 0.07, Y_CEIL + 0.01, ne_boiler_pos[2], pr + 0.06, pr + 0.06, 10, MAT_BRONZE)
    _add_pipe_flange_and_stopcock(bm, 28.20, py_w, ne_boiler_pos[2], pr, Y_CEIL, axis="x", with_stopcock=True)

    # Branch E2: Southward main thermal riser line down Women's Caldarium F & Tepidarium E ceiling (X = +30.5, Z = -8.2 -> +5.2)
    _add_horizontal_cyl(bm, (30.50, py_w, ne_boiler_pos[2] + 0.16), (30.50, py_w, 5.20), pr * 0.96, segs=10, mat_idx=MAT_LEAD)
    add_tj_cyl(bm, 30.50, py_w - 0.04, Y_CEIL + 0.04, 5.20, pr + 0.01, pr + 0.03, 10, MAT_LEAD)
    add_tj_cyl(bm, 30.50, Y_CEIL - 0.07, Y_CEIL + 0.01, 5.20, pr + 0.06, pr + 0.06, 10, MAT_BRONZE)
    for fz in (-5.80, -1.60, 2.40):
        _add_pipe_flange_and_stopcock(bm, 30.50, py_w, fz, pr * 0.96, Y_CEIL, axis="z", with_stopcock=(abs(fz + 1.6) < 0.2))

    # ==========================================================================
    # 3. VAULTED SUBTERRANEAN SERVICE CORRIDOR & ROMAN GREAT DRAIN
    #    X: -24.6 .. +27.0, Z_inner: +10.00 .. +12.60 (center Z = +11.30, Y = -4.0)
    # ==========================================================================
    SC_X0, SC_X1 = -24.60, 27.00
    SC_Z0, SC_Z1 = 10.00, 12.60
    SC_ZC = 11.30
    SC_SPRING_Y = SUB_Y + 1.50  # -2.50
    SC_R_IN = 1.30              # inner crown Y = -1.20 (well below ground pavement Y = 0.0!)

    # --- 3A. Continuous Walkable Stone Floor + Sunken Roman Great Drain Water Channel ---
    # Walkable stone floor along North & center lane (Z: +10.00..+12.00)
    add_tj_box(bm, SC_X0, SC_X1, SUB_Y - 0.36, SUB_Y, SC_Z0, 12.02, MAT_WEATHERED)
    # Beveled Bath-stone curb edging the sunken Roman Great Drain channel (Z: +11.94..+12.06)
    add_tj_box(bm, SC_X0, SC_X1, SUB_Y - 0.05, SUB_Y + 0.025, 11.94, 12.06, MAT_LIMESTONE)
    # Sunken dark stone Great Drain culvert bed (Z: +12.04..+12.62, recessed 0.22m deep!)
    add_tj_box(bm, SC_X0, SC_X1, SUB_Y - 0.42, SUB_Y - 0.22, 12.02, SC_Z1 + 0.05, MAT_SINTER)
    # Shimmering dark lead-lined water flow bed at bottom of Great Drain channel
    add_tj_box(bm, SC_X0, SC_X1, SUB_Y - 0.225, SUB_Y - 0.195, 12.14, 12.50, MAT_LEAD)
    # Periodic flat Bath-stone inspection cross-slabs bridging the Great Drain every 4.0m
    for bx in range(-22, 26, 4):
        add_tj_box(bm, bx - 0.30, bx + 0.30, SUB_Y - 0.07, SUB_Y + 0.006, 12.00, 12.60, MAT_LIMESTONE)

    # --- 3B. Service Corridor Stone Lower Side Walls & Impost Ledges ---
    # South wall runs continuously from X = -24.6 .. +27.3
    add_tj_box(bm, SC_X0, SC_X1 + 0.35, SUB_Y - 0.25, SC_SPRING_Y + 0.05, SC_Z1, SC_Z1 + 0.34, MAT_WEATHERED)
    add_tj_box(bm, SC_X0, SC_X1 + 0.10, SC_SPRING_Y - 0.10, SC_SPRING_Y + 0.04, SC_Z1 - 0.10, SC_Z1 + 0.02, MAT_LIMESTONE)
    # North wall runs from X = -24.6 .. +24.8 (opens at X = +24.8..+27.2 into East Hypocaust N-S connector!)
    add_tj_box(bm, SC_X0, 24.85, SUB_Y - 0.25, SC_SPRING_Y + 0.05, SC_Z0 - 0.34, SC_Z0, MAT_WEATHERED)
    add_tj_box(bm, SC_X0, 24.85, SC_SPRING_Y - 0.10, SC_SPRING_Y + 0.04, SC_Z0 - 0.02, SC_Z0 + 0.10, MAT_LIMESTONE)
    # East closure wall capping the East end of the Service Corridor at X = +27.0..+27.35
    add_tj_box(bm, SC_X1, SC_X1 + 0.35, SUB_Y - 0.25, Y_CEIL + 0.25, 7.60, SC_Z1 + 0.34, MAT_SOOT_BRICK)

    # --- 3C. Segmented Barrel Vault Roof (Split cleanly over Staff Stair A & B for 100% Headroom!) ---
    # Section 1: West entry bay (-24.6 .. -20.6) -> Full 180-deg barrel vault
    add_tj_barrel_vault_solid(
        bm, "x", SC_ZC, SC_X0, -20.60,
        spring_y=SC_SPRING_Y, r_inner=SC_R_IN, thickness=0.28,
        theta0=0.0, theta1=math.pi, segs=14,
        mat_inner=MAT_WEATHERED, mat_outer=MAT_SOOT_BRICK,
    )
    # Section 2: Stair A Vault Bay (-20.6 .. -13.6) -> South 90-deg half-barrel vault (leaves North stair lane open upward!)
    add_tj_barrel_vault_solid(
        bm, "x", SC_ZC, -20.60, -13.60,
        spring_y=SC_SPRING_Y, r_inner=SC_R_IN, thickness=0.28,
        theta0=0.0, theta1=0.5 * math.pi, segs=8,
        mat_inner=MAT_WEATHERED, mat_outer=MAT_SOOT_BRICK,
    )
    # Section 3: Hero 32m Central Roman Great Drain Barrel Vault (-13.6 .. +18.2) -> Full 180-deg barrel vault!
    add_tj_barrel_vault_solid(
        bm, "x", SC_ZC, -13.60, 18.20,
        spring_y=SC_SPRING_Y, r_inner=SC_R_IN, thickness=0.28,
        theta0=0.0, theta1=math.pi, segs=14,
        mat_inner=MAT_WEATHERED, mat_outer=MAT_SOOT_BRICK,
    )
    # Section 4: Stair B Vault Bay (+18.2 .. +25.0) -> South 90-deg half-barrel vault (leaves North stair lane open upward!)
    add_tj_barrel_vault_solid(
        bm, "x", SC_ZC, 18.20, 25.00,
        spring_y=SC_SPRING_Y, r_inner=SC_R_IN, thickness=0.28,
        theta0=0.0, theta1=0.5 * math.pi, segs=8,
        mat_inner=MAT_WEATHERED, mat_outer=MAT_SOOT_BRICK,
    )

    # Rhythmic Stepped Bath-Stone Transverse Vault Ribs + Wall Pilasters along the Great Drain!
    for gx in (-22.6, -12.4, -9.0, -5.6, -2.2, 1.2, 4.6, 8.0, 11.4, 14.8, 17.8):
        add_tj_vault_rib(
            bm, "x", SC_ZC, gx,
            spring_y=SC_SPRING_Y, r_inner=SC_R_IN,
            rib_w=0.32, rib_d=0.14, theta0=0.0, theta1=math.pi,
            segs=10, mat_idx=MAT_LIMESTONE, stepped=True,
        )
        add_tj_box(bm, gx - 0.15, gx + 0.15, SUB_Y, SC_SPRING_Y - 0.08, SC_Z0, SC_Z0 + 0.11, MAT_LIMESTONE)
        add_tj_box(bm, gx - 0.15, gx + 0.15, SUB_Y, SC_SPRING_Y - 0.08, SC_Z1 - 0.11, SC_Z1, MAT_LIMESTONE)

    # Overhead Mendip-Lead Main Aqueduct Pipe hugging the South vault haunch (Z = +12.34, Y = -2.30)
    _add_horizontal_cyl(bm, (-24.50, -2.30, 12.32), (26.60, -2.30, 12.32), 0.072, segs=10, mat_idx=MAT_LEAD)
    for px_f in range(-20, 26, 6):
        _add_horizontal_cyl(bm, (px_f - 0.04, -2.30, 12.32), (px_f + 0.04, -2.30, 12.32), 0.105, segs=10, mat_idx=MAT_BRONZE)
        add_tj_box(bm, px_f - 0.03, px_f + 0.03, -2.34, -2.26, 12.36, 12.62, MAT_BRONZE)

    # --- 3D. East N-S Connector Corridor (X: +24.8..+27.0, Z: +7.6..+12.6, Y = -4.0..-1.40) ---
    # Connects East end of Vaulted Service Corridor directly North into East Hypocaust!
    add_tj_box(bm, 24.80, 27.05, SUB_Y - 0.36, SUB_Y, 7.60, 10.05, MAT_WEATHERED)
    add_tj_box(bm, 24.65, 27.35, Y_CEIL, Y_CEIL + 0.25, 7.60, SC_Z1 + 0.34, MAT_SOOT_BRICK)
    add_tj_box(bm, 24.55, 24.88, SUB_Y, Y_CEIL, 7.60, 10.05, MAT_SOOT_BRICK)
    for rz_rib in (8.60, 9.75):
        add_tj_vault_rib(
            bm, "z", 25.95, rz_rib, SUB_Y + 1.50, 1.05,
            rib_w=0.28, rib_d=0.14, theta0=0.0, theta1=math.pi,
            segs=10, mat_idx=MAT_LIMESTONE, stepped=False,
        )

    # ==========================================================================
    # 4. ALL THREE WALKABLE STONE STAFF STAIRCASES (MATCHING blueprint.ts!)
    # ==========================================================================

    # --- 4A. Staff Stair A: Great Bath SW (X: -13.5..-11.9, Z: +8.4..+12.0 -> ramp West X: -13.6..-21.4) ---
    # Upper vaulted brick landing directly South of door_staff_atrium (-12.7, 0.0, +9.0)
    add_tj_box(bm, -13.65, -11.75, -0.26, 0.0, 9.00, 11.70, MAT_WEATHERED)
    add_tj_box(bm, -13.65, -11.75, 2.55, 2.82, 9.00, 11.70, MAT_SOOT_BRICK)
    # Landing enclosing walls (North portal open at Z=9.0; West open onto stair flight Z=10.05..11.35!)
    add_tj_box(bm, -11.85, -11.55, -0.26, 2.82, 9.00, 11.80, MAT_SOOT_BRICK)   # East landing wall
    add_tj_box(bm, -13.65, -11.55, -0.26, 2.82, 11.50, 11.80, MAT_SOOT_BRICK)  # South landing wall
    add_tj_box(bm, -13.85, -13.55, -0.26, 2.82, 9.00, 10.05, MAT_SOOT_BRICK)   # West cheek North of stairs
    _add_tunnel_portal_arch(bm, -13.62, 10.70, "z", clear_w=1.30, y_floor=0.0, h_total=2.55, thickness=0.28, mat_v=MAT_WEATHERED)

    # Walkable 16-step stone flight descending West X: -13.6 -> -21.4 along North lane (Z = +10.05..+11.35)
    _add_inset_stone_stair_flight(
        bm,
        x_top=-13.60, x_bot=-21.40,
        z0=10.02, z1=11.36,
        y_top=0.0, y_bot=SUB_Y,
        steps=16, headroom=2.55, ceil_cap_y=-1.20,
    )

    # --- 4B. Staff Stair B: Women's East Room D (X: +25.4..+27.0, Z: +11.8..+13.4 -> ramp West X: +25.3..+17.6) ---
    # Upper vaulted brick landing directly at door_staff_tepidarium (+26.2, 0.0, +12.8), safely above lower tunnel ceiling (-1.15)!
    add_tj_box(bm, 25.25, 27.15, -0.26, 0.0, 10.00, 13.45, MAT_WEATHERED)
    add_tj_box(bm, 25.25, 27.15, 2.55, 2.82, 10.00, 13.45, MAT_SOOT_BRICK)
    # Landing enclosing walls (South portal open at Z=13.4 / X=25.4..27.0; West open onto stair flight Z=10.02..11.36!)
    add_tj_box(bm, 27.05, 27.35, -0.26, 2.82, 10.00, 13.55, MAT_SOOT_BRICK)    # East landing wall
    add_tj_box(bm, 25.25, 27.35, -0.26, 2.82, 9.72, 10.02, MAT_SOOT_BRICK)     # North landing wall
    add_tj_box(bm, 25.15, 25.42, -0.26, 2.82, 11.40, 13.45, MAT_SOOT_BRICK)    # West cheek South of stairs
    _add_tunnel_portal_arch(bm, 25.32, 10.70, "z", clear_w=1.30, y_floor=0.0, h_total=2.55, thickness=0.28, mat_v=MAT_WEATHERED)

    # Walkable 16-step stone flight descending West X: +25.3 -> +17.6 along North lane (Z = +10.02..+11.36)
    _add_inset_stone_stair_flight(
        bm,
        x_top=25.30, x_bot=17.60,
        z0=10.02, z1=11.36,
        y_top=0.0, y_bot=SUB_Y,
        steps=16, headroom=2.55, ceil_cap_y=-1.20,
    )

    # --- 4C. Staff Stair C: Men's West Caldarium S (X: -34.8..-33.2, Z: +11.6..+14.2 -> ramp East X: -33.1..-26.2) ---
    # Upper brick-vaulted landing directly South of door_staff_caldarium (-34.0, 0.0, +12.2)
    add_tj_box(bm, -34.95, -33.05, -0.26, 0.0, 12.10, 14.35, MAT_WEATHERED)
    add_tj_box(bm, -34.95, -33.05, 2.55, 2.82, 12.10, 14.35, MAT_SOOT_BRICK)
    add_tj_box(bm, -35.15, -34.85, -0.26, 2.82, 12.10, 14.45, MAT_SOOT_BRICK)  # West landing wall
    add_tj_box(bm, -35.15, -33.05, -0.26, 2.82, 14.25, 14.55, MAT_SOOT_BRICK)  # South landing wall
    add_tj_box(bm, -33.20, -32.95, -0.26, 2.82, 12.10, 12.50, MAT_SOOT_BRICK)  # Short East cheek North of stairs
    _add_tunnel_portal_arch(bm, -33.08, 13.40, "z", clear_w=1.76, y_floor=0.0, h_total=2.55, thickness=0.28, mat_v=MAT_WEATHERED)

    # Walkable 16-step brick-vaulted stair ramp descending East X: -33.1 -> -26.2 along Z = +12.50..+14.30!
    add_tj_ramp_corridor(bm, -33.10, -26.20, 13.40, 0.0, SUB_Y, width=1.80, height=2.55, steps=16)

    # Lower brick-vaulted vestibule at foot of Staff Stair C (X: -27.2..-25.2, Z: +12.2..+14.4, Y = -4.0)
    # Opens North directly through the arched portal into West Hypocaust!
    add_tj_box(bm, -27.25, -25.15, SUB_Y - 0.32, SUB_Y, 12.20, 14.40, MAT_WEATHERED)
    add_tj_box(bm, -27.25, -25.15, Y_CEIL, Y_CEIL + 0.25, 12.20, 14.40, MAT_SOOT_BRICK)
    add_tj_box(bm, -25.30, -24.98, SUB_Y, Y_CEIL + 0.25, 12.20, 14.55, MAT_SOOT_BRICK)  # East closure wall
    add_tj_box(bm, -27.25, -24.98, SUB_Y, Y_CEIL + 0.25, 14.25, 14.55, MAT_SOOT_BRICK)  # South closure wall
    _add_tunnel_portal_arch(bm, -26.22, 13.40, "z", clear_w=1.76, y_floor=SUB_Y, h_total=H, thickness=0.30, mat_v=MAT_WEATHERED)

    return finalize_wing_v2(bm, "AquaeSulisSubterraneanHypocausts")


def _audit_mesh(obj):
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj.data)
    open_edges = sum(1 for e in bm_chk.edges if len(e.link_faces) == 1)
    non_manif = sum(1 for e in bm_chk.edges if len(e.link_faces) > 2)
    bm_chk.free()
    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    print(f"[AUDIT] {obj.name:36s} | tris={tris:6d} | open_boundary_edges={open_edges} | non_manifold_edges={non_manif}")
    return tris, open_edges, non_manif


if __name__ == "__main__":
    reset_scene()
    obj = build_hypocausts()
    tris, open_edges, non_manif = _audit_mesh(obj)
    if open_edges > 0:
        raise RuntimeError(f"Watertightness failure: {open_edges} open boundary edges!")
    export_objects_glb([obj], "as_subterranean_hypocausts.glb")
