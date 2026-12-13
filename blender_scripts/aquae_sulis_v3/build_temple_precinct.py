#!/usr/bin/env python3
"""
aquae_sulis_v3/build_temple_precinct.py — Stage 1 (Open-Top Architectural Floor-Level
+ Cutaway Walls Preview) of the TRUE 1:1 Metric Temple Sanctuary of Sulis Minerva at
Aquae Sulis (Bath).

Strictly imports every coordinate, elevation, doorway, and helper from
`aquae_sulis_v3/spec.py` (Single Source of Truth):
  - Elevated Temple Sanctuary Precinct (`TP_X0..X1 = -56.0..-12.3`,
    `TP_Z0..Z1 = -56.0..-24.6`, `Y_TEMPLE_COURT = +1.15 m`, thick stone plinth skirt
    dropping to `Y = -0.25 m`)
  - Outer U-Peristyle Perimeter Walls (North `Z = -56.0`, West `X = -56.0`, South
    `Z = -24.6` West of Sacred Spring `X = -56.0..-33.7`), 100% SEALED from Bath House!
  - Outer U-Peristyle Colonnade (inward offset `TP_PORTICO_W = 4.6 m`: stylobate kerb
    + fluted Corinthian column bases & cutaway shafts along North `Z = -51.4`, West
    `X = -51.4`, South `Z = -29.2`)
  - East Boundary Wall (`X = -12.3`) pierced ONLY by Monumental East Precinct Gateway
    `T1_tp_east_gate` (`Z = -40.0..-36.0`) with flanking classical gateway piers
  - Temple of Sulis Minerva (`TEMPLE_POD_X0..X1 = -45.0..-32.0`,
    `TEMPLE_POD_Z0..Z1 = -44.0..-32.0`):
      * Elevated `+2.20 m` masonry podium (`Y = +1.15 -> +3.35 m`) with base plinth & cornice
      * Full-width 10-step Bath-stone East stairway (`X = -32.0..-28.5`, `Z = -42.4..-33.6`)
        flanked by classical cheek walls
      * 4 large fluted Corinthian pronaos front columns (`X = -32.6`) + 2 side return columns
      * Windowless Temple Cella cutaway walls (`X = -44.2..-34.8`, `Z = -42.2..-33.8`,
        `Y = +3.35 -> +6.30 m`) pierced ONLY by Priest-Only Doorway `P0_temple_cella`
        (`X = -34.8`, `Z = -39.2..-36.8`), housing sculpted gilded cult statue of Sulis Minerva
  - North & South Flanking Chapels (`N_CHAPEL`, `S_CHAPEL`): 3-sided cutaway walls open
    on their East face with twin fluted column shafts
  - Great Sacrificial Altar (`ALTAR_CX = -22.0, ALTAR_CZ = -38.0`): `3.0 m x 3.0 m` stepped
    stone plinth, 4-sided sculpted relief block & bronze coal-fire basin (Solinus's perpetual fire)
  - Carved stone roof-drip `GUTTER` channel running E-W just North of Sacred Spring North
    wall (`Z ~ -25.25, X = -33.5..-13.0`) with stone stepping bridge aligned with Door `P1`

Exports:
  /home/antigravity/Kpeved/thermae-imperium/public/assets/models/as_temple_precinct.glb

Run:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/aquae_sulis_v3/build_temple_precinct.py
"""

import math
import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS_DIR = os.path.dirname(_THIS_DIR)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import bpy
import bmesh
from mathutils import Euler, Vector

from aquae_sulis_v3.spec import (
    ALTAR_CX,
    ALTAR_CZ,
    CAP_H,
    CUTAWAY_MODE,
    CUT_WALL_H,
    DOORWAYS,
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_SOOT_BRICK,
    MAT_WEATHERED,
    N_CHAPEL,
    S_CHAPEL,
    SS_X0,
    TEMPLE_CZ,
    TEMPLE_POD_X0,
    TEMPLE_POD_X1,
    TEMPLE_POD_Z0,
    TEMPLE_POD_Z1,
    TEMPLE_STEPS_X1,
    TP_PORTICO_W,
    TP_X0,
    TP_X1,
    TP_Z0,
    TP_Z1,
    Y_TEMPLE_COURT,
    Y_TEMPLE_PODIUM,
    add_cutaway_wall,
    add_stone_steps,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_fluted_column,
    add_tj_lathe,
    add_tj_molded_cornice,
    export_objects_glb,
    get_or_create_materials_v2,
    merge_bm,
    reset_scene,
    tj,
    verify_watertight_mesh,
)


# ==============================================================================
# Watertight Cutaway Column & Sculpting Primitives (0 Open / 0 Non-Manifold)
# ==============================================================================

def _add_cutaway_fluted_column(
    dst,
    cx: float,
    y_base: float,
    cz: float,
    y_cut: float,
    r_bot: float = 0.30,
    r_top: float = 0.27,
    flutes: int = 16,
    mat_idx=MAT_LIMESTONE,
    base_mat=MAT_WEATHERED,
    cap_mat=MAT_FRIEZE,
):
    """
    Watertight Stage 1 architectural cutaway Corinthian column:
      - Stepped square Bath-stone plinth
      - Double Attic torus / scotia classical lathe base
      - Fluted classical entasis column shaft cleanly sectioned at `y_cut`
      - Crisp `MAT_FRIEZE` architectural section-cut cap (`y_cut .. y_cut + CAP_H`)
    In Stage 2 (`CUTAWAY_MODE = False`), delegates to full Corinthian `add_tj_fluted_column`.
    """
    height = y_cut - y_base
    if height < 0.30:
        return
    if not CUTAWAY_MODE:
        add_tj_fluted_column(
            dst, cx, y_base, cz, height, r_bot=r_bot, r_top=r_top,
            mat_idx=mat_idx, base_mat=base_mat, mat_cap=cap_mat, flutes=flutes,
        )
        return

    scale = max(0.45, r_bot / 0.38)
    plinth_h = min(0.22 * scale, height * 0.12)
    attic_h = min(0.32 * scale, height * 0.14)
    shaft_y0 = y_base + plinth_h + attic_h
    shaft_y1 = y_cut

    # 1. Stepped square plinth (watertight boxes)
    pw = r_bot * 1.34
    add_tj_box(dst, cx - pw, cx + pw, y_base, y_base + plinth_h * 0.72, cz - pw, cz + pw, base_mat, bevel=0.008)
    add_tj_box(
        dst,
        cx - pw * 0.92, cx + pw * 0.92,
        y_base + plinth_h * 0.72, y_base + plinth_h,
        cz - pw * 0.92, cz + pw * 0.92,
        base_mat,
    )

    # 2. Double Attic torus / scotia lathe base
    ay0 = y_base + plinth_h
    attic_profile = [
        (r_bot * 1.26, ay0),
        (r_bot * 1.30, ay0 + attic_h * 0.18),
        (r_bot * 1.20, ay0 + attic_h * 0.36),
        (r_bot * 1.07, ay0 + attic_h * 0.54),
        (r_bot * 1.18, ay0 + attic_h * 0.76),
        (r_bot * 1.10, ay0 + attic_h * 0.90),
        (r_bot * 1.02, shaft_y0),
    ]
    add_tj_lathe(dst, cx, cz, attic_profile, segs=16, mat_idx=base_mat)

    # 3. Fluted classical entasis shaft cleanly cut at `shaft_y1`
    n_rad = flutes * 2
    bm = bmesh.new()
    v_rings = []
    for k in range(4):
        t = k / 3.0
        y = shaft_y0 + (shaft_y1 - shaft_y0) * t
        entasis = 1.0 + 0.025 * math.sin(t * math.pi * 0.85)
        r_mid = (r_bot + (r_top - r_bot) * t) * entasis
        ring = []
        for i in range(n_rad):
            ang = 2.0 * math.pi * i / n_rad
            r = r_mid if (i % 2 == 0) else r_mid * 0.915
            ring.append(bm.verts.new(tj(cx + r * math.cos(ang), y, cz + r * math.sin(ang))))
        v_rings.append(ring)
    for k in range(len(v_rings) - 1):
        for i in range(n_rad):
            ni = (i + 1) % n_rad
            bm.faces.new((v_rings[k][i], v_rings[k][ni], v_rings[k + 1][ni], v_rings[k + 1][i]))
    bm.faces.new(list(reversed(v_rings[0])))
    bm.faces.new(v_rings[-1])
    merge_bm(dst, bm, mat_idx)

    # 4. Crisp architectural section-cut cap ring (`y_cut .. y_cut + CAP_H`)
    r_cap = r_top * 1.04
    add_tj_cyl(dst, cx, y_cut, y_cut + CAP_H, cz, r_cap, r_cap * 0.98, segs=flutes, mat_idx=cap_mat)


def _sample_catmull_rom(ctrl_pts_r, segs_per_span: int = 2):
    """Smoothly subdivides a 4D control polyline [(x, y, z, r), ...] via Catmull-Rom."""
    n = len(ctrl_pts_r)
    if n < 3 or segs_per_span <= 1:
        return list(ctrl_pts_r)
    ext = [ctrl_pts_r[0]] + list(ctrl_pts_r) + [ctrl_pts_r[-1]]
    out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        steps = segs_per_span if i < n - 2 else segs_per_span + 1
        for k in range(steps):
            t = k / segs_per_span
            t2 = t * t
            t3 = t2 * t
            res = []
            for c in range(4):
                v = 0.5 * (
                    (2.0 * p1[c])
                    + (-p0[c] + p2[c]) * t
                    + (2.0 * p0[c] - 5.0 * p1[c] + 4.0 * p2[c] - p3[c]) * t2
                    + (-p0[c] + 3.0 * p1[c] - 3.0 * p2[c] + p3[c]) * t3
                )
                res.append(v)
            res[3] = max(0.005, res[3])
            out.append(tuple(res))
    return out


def _add_tj_ellipsoid(
    dst,
    cx: float,
    cy: float,
    cz: float,
    rx: float,
    ry: float,
    rz: float,
    u_segs: int = 8,
    v_segs: int = 4,
    rot_xyz=(0.0, 0.0, 0.0),
    mat_idx=MAT_GOLD,
):
    """Watertight manifold ellipsoid centered at Three.js (cx, cy, cz)."""
    if rx < 1e-4 or ry < 1e-4 or rz < 1e-4:
        return
    u_segs = max(4, u_segs)
    v_segs = max(2, v_segs)
    rot_mat = Euler(rot_xyz, "XYZ").to_matrix()

    def to_b(lx: float, ly: float, lz: float) -> Vector:
        v = rot_mat @ Vector((lx, ly, lz))
        return tj(cx + v.x, cy + v.y, cz + v.z)

    bm = bmesh.new()
    south_pole = bm.verts.new(to_b(0.0, -ry, 0.0))
    north_pole = bm.verts.new(to_b(0.0, +ry, 0.0))
    rings = []
    for vi in range(1, v_segs):
        phi = -0.5 * math.pi + math.pi * (vi / v_segs)
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for ui in range(u_segs):
            th = 2.0 * math.pi * ui / u_segs
            ring.append(bm.verts.new(to_b(rx * cp * math.cos(th), ry * sp, rz * cp * math.sin(th))))
        rings.append(ring)

    for ui in range(u_segs):
        nu = (ui + 1) % u_segs
        bm.faces.new((south_pole, rings[0][nu], rings[0][ui]))
    for r_idx in range(len(rings) - 1):
        r0, r1 = rings[r_idx], rings[r_idx + 1]
        for ui in range(u_segs):
            nu = (ui + 1) % u_segs
            bm.faces.new((r0[ui], r0[nu], r1[nu], r1[ui]))
    last_r = rings[-1]
    for ui in range(u_segs):
        nu = (ui + 1) % u_segs
        bm.faces.new((last_r[ui], last_r[nu], north_pole))

    merge_bm(dst, bm, mat_idx)


def _add_tj_tube_curve(dst, pts_r, segs: int = 5, mat_idx=MAT_GOLD, closed_loop: bool = False):
    """Watertight tapered 3D tube swept along [(x, y, z, r), ...]."""
    if len(pts_r) < 2:
        return
    segs = max(4, segs)
    pts = [Vector((p[0], p[1], p[2])) for p in pts_r]
    rads = [max(0.005, p[3]) for p in pts_r]
    n = len(pts)

    tangents = []
    for i in range(n):
        if closed_loop:
            d = pts[(i + 1) % n] - pts[(i - 1) % n]
        elif i == 0:
            d = pts[1] - pts[0]
        elif i == n - 1:
            d = pts[-1] - pts[-2]
        else:
            d = pts[i + 1] - pts[i - 1]
        if d.length < 1e-6:
            d = Vector((0.0, 1.0, 0.0))
        tangents.append(d.normalized())

    t0 = tangents[0]
    ref = Vector((1.0, 0.0, 0.0)) if abs(t0.x) < 0.90 else Vector((0.0, 1.0, 0.0))
    n_vec = (ref - t0 * ref.dot(t0)).normalized()
    b_vec = t0.cross(n_vec).normalized()

    frames = [(n_vec, b_vec)]
    for i in range(1, n):
        ti = tangents[i]
        n_proj = n_vec - ti * n_vec.dot(ti)
        if n_proj.length < 1e-5:
            ref_i = Vector((1.0, 0.0, 0.0)) if abs(ti.x) < 0.90 else Vector((0.0, 1.0, 0.0))
            n_vec = (ref_i - ti * ref_i.dot(ti)).normalized()
        else:
            n_vec = n_proj.normalized()
        b_vec = ti.cross(n_vec).normalized()
        frames.append((n_vec, b_vec))

    bm = bmesh.new()
    rings = []
    for i in range(n):
        c, r = pts[i], rads[i]
        nv, bv = frames[i]
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            p_tj = c + (nv * math.cos(ang) + bv * math.sin(ang)) * r
            ring.append(bm.verts.new(tj(p_tj.x, p_tj.y, p_tj.z)))
        rings.append(ring)

    band_count = n if closed_loop else (n - 1)
    for i in range(band_count):
        r0 = rings[i]
        r1 = rings[(i + 1) % n]
        for s in range(segs):
            ns = (s + 1) % segs
            try:
                bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
            except ValueError:
                pass

    if not closed_loop:
        c_start = pts[0] - tangents[0] * (rads[0] * 0.45)
        c_end = pts[-1] + tangents[-1] * (rads[-1] * 0.45)
        v_s = bm.verts.new(tj(c_start.x, c_start.y, c_start.z))
        v_e = bm.verts.new(tj(c_end.x, c_end.y, c_end.z))
        for s in range(segs):
            ns = (s + 1) % segs
            try:
                bm.faces.new((v_s, rings[0][ns], rings[0][s]))
                bm.faces.new((rings[-1][s], rings[-1][ns], v_e))
            except ValueError:
                pass

    merge_bm(dst, bm, mat_idx)


def _add_spear_blade(dst, p_base, p_tip, half_w: float = 0.065, thick: float = 0.025, mat_idx=MAT_GOLD):
    """Watertight diamond-section leaf spear blade from p_base to p_tip (along +Y)."""
    bx, by, bz = p_base
    tx, ty, tz = p_tip
    my = by + (ty - by) * 0.36
    bm = bmesh.new()
    v_b = bm.verts.new(tj(bx, by, bz))
    v_t = bm.verts.new(tj(tx, ty, tz))
    v_l = bm.verts.new(tj(bx, my, bz - half_w))
    v_r = bm.verts.new(tj(bx, my, bz + half_w))
    v_f = bm.verts.new(tj(bx + thick, my, bz))
    v_k = bm.verts.new(tj(bx - thick, my, bz))
    ring = [v_f, v_r, v_k, v_l]
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v_b, ring[ni], ring[i]))
        bm.faces.new((ring[i], ring[ni], v_t))
    merge_bm(dst, bm, mat_idx)


# ==============================================================================
# 1. CULT STATUE OF SULIS MINERVA (Gilded Bronze inside Temple Cella)
# ==============================================================================

def _build_sulis_minerva_statue(bm, sx: float, floor_y: float, sz: float):
    """
    Sculpted gilt-bronze cult statue of Sulis Minerva on a carved limestone pedestal
    inside the Temple Cella, facing East (+X) directly through doorway `P0_temple_cella`.
    """
    # A. Carved Stepped Limestone Pedestal (floor_y .. floor_y + 0.98)
    add_tj_box(bm, sx - 0.72, sx + 0.72, floor_y, floor_y + 0.16, sz - 0.72, sz + 0.72, MAT_WEATHERED)
    add_tj_box(bm, sx - 0.62, sx + 0.62, floor_y + 0.16, floor_y + 0.30, sz - 0.62, sz + 0.62, MAT_FRIEZE)
    add_tj_box(bm, sx - 0.54, sx + 0.54, floor_y + 0.30, floor_y + 0.84, sz - 0.54, sz + 0.54, MAT_LIMESTONE)
    for dx in (-0.50, 0.50):
        for dz in (-0.50, 0.50):
            add_tj_box(bm, sx + dx - 0.08, sx + dx + 0.08, floor_y + 0.30, floor_y + 0.84, sz + dz - 0.08, sz + dz + 0.08, MAT_FRIEZE)
    # East dedication tablet facing the cella doorway
    add_tj_box(bm, sx + 0.53, sx + 0.59, floor_y + 0.38, floor_y + 0.76, sz - 0.34, sz + 0.34, MAT_FRIEZE)
    add_tj_box(bm, sx - 0.64, sx + 0.64, floor_y + 0.84, floor_y + 0.98, sz - 0.64, sz + 0.64, MAT_FRIEZE)

    ped_y = floor_y + 0.98
    add_tj_lathe(bm, sx, sz, [(0.44, ped_y), (0.42, ped_y + 0.05), (0.38, ped_y + 0.08)], segs=14, mat_idx=MAT_BRONZE)
    base_y = ped_y + 0.08

    # B. Flowing Draped Classical Chiton & Peplos Robe (gilded bronze)
    n_rad = 16
    robe_sections = [
        (0.00, 0.32, 0.34, 0.032, 8,  0.00, 0.00, 0.02),
        (0.26, 0.27, 0.30, 0.034, 8,  0.01, 0.01, 0.04),
        (0.52, 0.24, 0.27, 0.030, 8,  0.02, 0.01, 0.05),
        (0.78, 0.24, 0.28, 0.024, 8,  0.00, 0.02, 0.01),
        (0.96, 0.27, 0.30, 0.024, 8,  0.00, 0.02, 0.00),
        (1.14, 0.17, 0.20, 0.009, 8,  0.00, 0.00, 0.00),
        (1.32, 0.20, 0.24, 0.007, 8,  0.02, 0.00, 0.00),
        (1.48, 0.22, 0.27, 0.005, 6,  0.02, 0.00, 0.00),
        (1.62, 0.17, 0.29, 0.004, 6,  0.00, 0.00, 0.00),
        (1.72, 0.10, 0.14, 0.002, 6,  0.00, 0.00, 0.00),
    ]
    bm_robe = bmesh.new()
    rings = []
    for (dy, rx, rz, f_amp, nf, dx_s, dz_s, k_bulge) in robe_sections:
        ring = []
        y = base_y + dy
        for i in range(n_rad):
            ang = 2.0 * math.pi * i / n_rad
            ca, sa = math.cos(ang), math.sin(ang)
            fold = math.cos(nf * ang + dy * 1.1)
            fold_wave = f_amp * (0.68 * fold + 0.32 * (fold * fold - 0.5))
            knee_push = k_bulge * max(0.0, math.cos(ang + 0.48)) ** 3
            ring.append(bm_robe.verts.new(tj(sx + dx_s + (rx + fold_wave + knee_push) * ca, y, sz + dz_s + (rz + fold_wave) * sa)))
        rings.append(ring)

    v_bot = bm_robe.verts.new(tj(sx, base_y, sz))
    v_top = bm_robe.verts.new(tj(sx, base_y + 1.74, sz))
    for i in range(n_rad):
        ni = (i + 1) % n_rad
        bm_robe.faces.new((v_bot, rings[0][ni], rings[0][i]))
        bm_robe.faces.new((rings[-1][i], rings[-1][ni], v_top))
    for k in range(len(rings) - 1):
        for i in range(n_rad):
            ni = (i + 1) % n_rad
            bm_robe.faces.new((rings[k][i], rings[k][ni], rings[k + 1][ni], rings[k + 1][i]))
    merge_bm(bm, bm_robe, MAT_GOLD)

    # Sandals, bronze waist girdle & sculpted breastplate aegis with Gorgoneion boss
    _add_tj_ellipsoid(bm, sx + 0.27, base_y + 0.04, sz + 0.12, 0.10, 0.04, 0.06, u_segs=6, v_segs=3, mat_idx=MAT_BRONZE)
    _add_tj_ellipsoid(bm, sx + 0.30, base_y + 0.04, sz - 0.13, 0.10, 0.04, 0.06, u_segs=6, v_segs=3, mat_idx=MAT_BRONZE)
    girdle_pts = [(sx + 0.195 * math.cos(2.0 * math.pi * i / 12.0), base_y + 1.14, sz + 0.22 * math.sin(2.0 * math.pi * i / 12.0), 0.022) for i in range(12)]
    _add_tj_tube_curve(bm, girdle_pts, segs=4, mat_idx=MAT_BRONZE, closed_loop=True)

    _add_tj_ellipsoid(bm, sx + 0.04, base_y + 1.46, sz, 0.23, 0.21, 0.28, u_segs=10, v_segs=4, mat_idx=MAT_BRONZE)
    _add_tj_ellipsoid(bm, sx + 0.26, base_y + 1.47, sz, 0.044, 0.082, 0.082, u_segs=8, v_segs=4, mat_idx=MAT_GOLD)

    # Flowing himation cloak draped behind left shoulder
    cloak_ctrl = [
        (sx + 0.04, base_y + 1.66, sz - 0.22, 0.060),
        (sx - 0.15, base_y + 1.42, sz - 0.29, 0.075),
        (sx - 0.26, base_y + 0.90, sz - 0.32, 0.088),
        (sx - 0.30, base_y + 0.12, sz - 0.32, 0.078),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(cloak_ctrl, 2), segs=5, mat_idx=MAT_GOLD)

    # C. Articulated Arms, Raised Gilded Spear & Embossed Corinthian Shield
    _add_tj_ellipsoid(bm, sx + 0.02, base_y + 1.56, sz + 0.26, 0.095, 0.085, 0.105, u_segs=8, v_segs=4, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, sx + 0.02, base_y + 1.56, sz - 0.26, 0.095, 0.085, 0.105, u_segs=8, v_segs=4, mat_idx=MAT_GOLD)

    spear_x, spear_z = sx + 0.36, sz + 0.56
    r_arm_ctrl = [
        (sx + 0.02, base_y + 1.57, sz + 0.25, 0.072),
        (sx + 0.08, base_y + 1.34, sz + 0.42, 0.058),
        (sx + 0.16, base_y + 1.24, sz + 0.52, 0.052),
        (spear_x - 0.02, base_y + 1.68, spear_z, 0.044),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(r_arm_ctrl, 2), segs=6, mat_idx=MAT_GOLD)
    add_tj_cyl(bm, spear_x, ped_y + 0.12, base_y + 2.48, spear_z, 0.022, 0.020, 8, MAT_GOLD)
    _add_spear_blade(bm, (spear_x, base_y + 2.46, spear_z), (spear_x, base_y + 2.82, spear_z), mat_idx=MAT_GOLD)

    sh_cx, sh_cy, sh_cz = sx + 0.18, ped_y + 0.46, sz - 0.48
    sh_r = 0.44
    l_arm_ctrl = [
        (sx + 0.02, base_y + 1.57, sz - 0.25, 0.072),
        (sx + 0.06, base_y + 1.30, sz - 0.39, 0.058),
        (sx + 0.13, base_y + 1.02, sz - 0.47, 0.048),
        (sh_cx, sh_cy + sh_r - 0.01, sh_cz, 0.044),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(l_arm_ctrl, 2), segs=6, mat_idx=MAT_GOLD)

    sh_yaw = -0.35
    snx, snz = math.cos(sh_yaw), math.sin(sh_yaw)
    stx, stz = -math.sin(sh_yaw), math.cos(sh_yaw)
    _add_tj_ellipsoid(bm, sh_cx, sh_cy, sh_cz, 0.08, sh_r, sh_r, u_segs=14, v_segs=5, rot_xyz=(0.0, -sh_yaw, 0.0), mat_idx=MAT_BRONZE)
    rim_pts = [
        (
            sh_cx + stx * (sh_r * math.cos(2.0 * math.pi * i / 14.0)) + snx * 0.02,
            sh_cy + sh_r * math.sin(2.0 * math.pi * i / 14.0),
            sh_cz + stz * (sh_r * math.cos(2.0 * math.pi * i / 14.0)) + snz * 0.02,
            0.038,
        )
        for i in range(14)
    ]
    _add_tj_tube_curve(bm, rim_pts, segs=5, mat_idx=MAT_GOLD, closed_loop=True)
    _add_tj_ellipsoid(bm, sh_cx + snx * 0.08, sh_cy, sh_cz + snz * 0.08, 0.05, 0.13, 0.13, u_segs=8, v_segs=4, rot_xyz=(0.0, -sh_yaw, 0.0), mat_idx=MAT_GOLD)

    # D. Neck, Classical Gilt-Bronze Head & Crested Corinthian Minerva Helmet
    add_tj_cyl(bm, sx + 0.01, base_y + 1.66, base_y + 1.85, sz, 0.078, 0.068, 8, MAT_GOLD)
    head_x, head_y, head_z = sx + 0.04, base_y + 1.98, sz
    _add_tj_ellipsoid(bm, head_x, head_y, head_z, 0.135, 0.155, 0.125, u_segs=10, v_segs=5, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x - 0.02, head_y + 0.10, head_z, 0.165, 0.155, 0.145, u_segs=10, v_segs=5, rot_xyz=(0.0, 0.0, 0.24), mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.12, head_y + 0.16, head_z, 0.088, 0.075, 0.125, u_segs=6, v_segs=4, rot_xyz=(0.0, 0.0, -0.42), mat_idx=MAT_GOLD)
    plume_ctrl = [
        (head_x + 0.16, head_y + 0.30, head_z, 0.044),
        (head_x + 0.04, head_y + 0.44, head_z, 0.068),
        (head_x - 0.14, head_y + 0.45, head_z, 0.076),
        (head_x - 0.30, head_y + 0.28, head_z, 0.064),
        (head_x - 0.38, head_y - 0.06, head_z, 0.042),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(plume_ctrl, 2), segs=6, mat_idx=MAT_GOLD)


# ==============================================================================
# 2. GREAT SACRIFICIAL ALTAR (ALTAR_CX = -22.0, ALTAR_CZ = -38.0, Y = +1.15 m)
# ==============================================================================

def _build_sacrificial_altar(bm, ax: float, az: float, y_floor: float):
    """
    Great Sacrificial Altar of Sulis Minerva:
      - Stepped stone altar plinth (`3.0 m x 3.0 m`, 3 crisp steps)
      - Sculpted 4-sided deity relief block (Apollo, Jupiter, Hercules, Minerva)
      - Molded dentilled cornice, twin scroll bolsters (pulvini) & bronze coal-fire basin
        (representing Solinus's perpetual coal fire!)
    """
    # 3.0 m x 3.0 m stepped stone plinth (y_floor .. y_floor + 0.48)
    add_tj_box(bm, ax - 1.50, ax + 1.50, y_floor,        y_floor + 0.16, az - 1.50, az + 1.50, MAT_WEATHERED)
    add_tj_box(bm, ax - 1.26, ax + 1.26, y_floor + 0.16, y_floor + 0.32, az - 1.26, az + 1.26, MAT_WEATHERED)
    add_tj_box(bm, ax - 1.02, ax + 1.02, y_floor + 0.32, y_floor + 0.48, az - 1.02, az + 1.02, MAT_LIMESTONE)

    # Molded base & main sculpted relief block
    add_tj_box(bm, ax - 0.90, ax + 0.90, y_floor + 0.48, y_floor + 0.62, az - 0.90, az + 0.90, MAT_FRIEZE)
    add_tj_box(bm, ax - 0.78, ax + 0.78, y_floor + 0.62, y_floor + 1.58, az - 0.78, az + 0.78, MAT_LIMESTONE)

    # Corner carved pilasters
    for dx in (-0.74, 0.74):
        for dz in (-0.74, 0.74):
            add_tj_box(bm, ax + dx - 0.10, ax + dx + 0.10, y_floor + 0.62, y_floor + 1.58, az + dz - 0.10, az + dz + 0.10, MAT_FRIEZE)

    # Four-Gods classical relief niches & sculpted deity figures on all 4 faces
    sides = [(1.0, 0.0, 0.0, 1.0), (-1.0, 0.0, 0.0, -1.0), (0.0, 1.0, -1.0, 0.0), (0.0, -1.0, 1.0, 0.0)]
    for idx_s, (nx, nz, tx, tz) in enumerate(sides):
        def sbox(u0, u1, dy0, dy1, d0, d1, mat_i):
            x0, x1 = ax + nx * d0 + tx * u0, ax + nx * d1 + tx * u1
            z0, z1 = az + nz * d0 + tz * u0, az + nz * d1 + tz * u1
            add_tj_box(bm, min(x0, x1), max(x0, x1), y_floor + dy0, y_floor + dy1, min(z0, z1), max(z0, z1), mat_i)

        sbox(-0.46,  0.46, 0.68, 0.75, 0.78, 0.85, MAT_FRIEZE)
        sbox(-0.46, -0.37, 0.75, 1.46, 0.78, 0.84, MAT_FRIEZE)
        sbox( 0.37,  0.46, 0.75, 1.46, 0.78, 0.84, MAT_FRIEZE)
        sbox(-0.46,  0.46, 1.44, 1.52, 0.78, 0.85, MAT_FRIEZE)
        sbox(-0.37,  0.37, 0.75, 1.44, 0.785, 0.81, MAT_WEATHERED)

        def rpt(u, dy, d):
            return (ax + nx * d + tx * u, y_floor + dy, az + nz * d + tz * u)

        _add_tj_tube_curve(bm, [(*rpt(0.0, 0.80, 0.835), 0.11), (*rpt(0.0, 1.20, 0.845), 0.092)], segs=5, mat_idx=MAT_FRIEZE)
        hx, hy, hz = rpt(0.0, 1.32, 0.845)
        _add_tj_ellipsoid(
            bm, hx, hy, hz,
            0.056 if abs(nx) < 0.5 else 0.042, 0.068, 0.056 if abs(nz) < 0.5 else 0.042,
            u_segs=6, v_segs=3, mat_idx=MAT_FRIEZE,
        )
        s_u = 0.20 if (idx_s % 2 == 0) else -0.20
        add_tj_beam_3d(bm, rpt(s_u, 0.78, 0.84), rpt(s_u, 1.38, 0.84), 0.018, 0.018, MAT_FRIEZE)

    # Molded dentilled altar cornice & stone table cap
    add_tj_molded_cornice(bm, "x", az - 0.78, ax - 0.82, ax + 0.82, y_floor + 1.58, 0.24, proj_dir=-1, depth=0.22, with_dentils=True, dentil_spacing=0.44)
    add_tj_molded_cornice(bm, "x", az + 0.78, ax - 0.82, ax + 0.82, y_floor + 1.58, 0.24, proj_dir=+1, depth=0.22, with_dentils=True, dentil_spacing=0.44)
    add_tj_molded_cornice(bm, "z", ax - 0.78, az - 0.82, az + 0.82, y_floor + 1.58, 0.24, proj_dir=-1, depth=0.22, with_dentils=True, dentil_spacing=0.44)
    add_tj_molded_cornice(bm, "z", ax + 0.78, az - 0.82, az + 0.82, y_floor + 1.58, 0.24, proj_dir=+1, depth=0.22, with_dentils=True, dentil_spacing=0.44)
    add_tj_box(bm, ax - 0.98, ax + 0.98, y_floor + 1.76, y_floor + 1.84, az - 0.98, az + 0.98, MAT_LIMESTONE)

    # Twin carved scroll bolsters (pulvini) with bronze rosette bosses
    for sgn_z in (-1.0, 1.0):
        pz = az + sgn_z * 0.76
        py = y_floor + 1.95
        _add_tj_tube_curve(bm, [(ax - 0.90, py, pz, 0.125), (ax, py, pz, 0.105), (ax + 0.90, py, pz, 0.125)], segs=6, mat_idx=MAT_FRIEZE)
        add_tj_box(bm, ax - 0.10, ax + 0.10, y_floor + 1.83, y_floor + 2.07, pz - 0.125, pz + 0.125, MAT_LIMESTONE)
        for sgn_x in (-1.0, 1.0):
            _add_tj_ellipsoid(bm, ax + sgn_x * 0.93, py, pz, 0.044, 0.112, 0.112, u_segs=6, v_segs=3, mat_idx=MAT_BRONZE)

    # Bronze coal-fire basin (Solinus's perpetual Somerset coal fire!)
    basin_profile = [
        (0.38, y_floor + 1.84),
        (0.46, y_floor + 1.90),
        (0.60, y_floor + 2.00),
        (0.64, y_floor + 2.04),
        (0.56, y_floor + 2.05),
        (0.44, y_floor + 1.97),
        (0.24, y_floor + 1.93),
        (0.01, y_floor + 1.97),
    ]
    add_tj_lathe(bm, ax, az, basin_profile, segs=16, mat_idx=MAT_BRONZE)
    # Heaped coal bed inside the bronze fire-basin
    _add_tj_ellipsoid(bm, ax, y_floor + 2.00, az, 0.42, 0.12, 0.42, u_segs=10, v_segs=4, mat_idx=MAT_SOOT_BRICK)
    for (cx_o, cz_o, r_c, m_c) in (
        (-0.14, -0.10, 0.09, MAT_SOOT_BRICK),
        ( 0.15,  0.08, 0.08, MAT_SOOT_BRICK),
        ( 0.02, -0.16, 0.07, MAT_GOLD),
        (-0.08,  0.14, 0.07, MAT_GOLD),
        ( 0.00,  0.00, 0.10, MAT_GOLD),
    ):
        _add_tj_ellipsoid(bm, ax + cx_o, y_floor + 2.08, az + cz_o, r_c, r_c * 0.65, r_c, u_segs=6, v_segs=3, mat_idx=m_c)


# ==============================================================================
# 3. FLANKING SIDE CHAPELS (N_CHAPEL & S_CHAPEL, Cutaway Stage 1)
# ==============================================================================

def _build_flanking_chapel(bm, chapel_rect, side_sgn: float, y_floor: float):
    """
    Flanking side chapel (`N_CHAPEL` with side_sgn=-1, `S_CHAPEL` with side_sgn=+1):
      - Raised stone plinth cleanly notched around Temple Podium corner (`X <= TEMPLE_POD_X1`)
      - Cutaway 3-sided Bath limestone walls (`Y = plinth -> y_floor + CUT_WALL_H`) with coping cap
      - Open East face framed by twin fluted Corinthian cutaway column shafts
      - Interior opus signinum back panel & small carved votive altar
    """
    x0, x1, z0, z1 = chapel_rect
    cz = 0.5 * (z0 + z1)
    plinth_top = y_floor + 0.30
    wall_top = y_floor + CUT_WALL_H
    wt = 0.44
    t2 = wt * 0.5

    # 1. Stepped Base Plinth notched cleanly around Temple Podium (X[-45..-32], Z[-44..-32])
    if side_sgn < 0:
        # North chapel: Z = -47.0..-43.5; podium overlaps X[-32.5..-32.0], Z[-44.0..-43.5]
        add_tj_box(bm, TEMPLE_POD_X1 + 0.02, x1, y_floor, y_floor + 0.15, z0 - 0.04, z1 + 0.02, MAT_WEATHERED)
        add_tj_box(bm, TEMPLE_POD_X1 + 0.02, x1 - 0.04, y_floor + 0.15, plinth_top, z0, z1, MAT_LIMESTONE)
        add_tj_box(bm, x0, TEMPLE_POD_X1 - 0.02, y_floor, y_floor + 0.15, z0 - 0.04, TEMPLE_POD_Z0 - 0.04, MAT_WEATHERED)
        add_tj_box(bm, x0, TEMPLE_POD_X1 - 0.02, y_floor + 0.15, plinth_top, z0, TEMPLE_POD_Z0 - 0.04, MAT_LIMESTONE)
    else:
        # South chapel: Z = -32.5..-29.0; podium overlaps X[-32.5..-32.0], Z[-32.5..-32.0]
        add_tj_box(bm, TEMPLE_POD_X1 + 0.02, x1, y_floor, y_floor + 0.15, z0 - 0.02, z1 + 0.04, MAT_WEATHERED)
        add_tj_box(bm, TEMPLE_POD_X1 + 0.02, x1 - 0.04, y_floor + 0.15, plinth_top, z0, z1, MAT_LIMESTONE)
        add_tj_box(bm, x0, TEMPLE_POD_X1 - 0.02, y_floor, y_floor + 0.15, TEMPLE_POD_Z1 + 0.04, z1 + 0.04, MAT_WEATHERED)
        add_tj_box(bm, x0, TEMPLE_POD_X1 - 0.02, y_floor + 0.15, plinth_top, TEMPLE_POD_Z1 + 0.04, z1, MAT_LIMESTONE)

    # 2 East entry steps leading up onto chapel plinth
    add_tj_box(bm, x1 - 0.02, x1 + 0.28, y_floor, y_floor + 0.20, cz - 1.15, cz + 1.15, MAT_FRIEZE)
    add_tj_box(bm, x1 + 0.28, x1 + 0.56, y_floor, y_floor + 0.10, cz - 1.15, cz + 1.15, MAT_WEATHERED)

    # 2. Cutaway 3-Sided Chapel Walls (West back wall + North & South side walls, open East face!)
    side_x1 = x1 - 0.72  # walls frame the shrine interior, leaving front East portico bay open
    wall_h_local = wall_top - plinth_top

    if side_sgn < 0:
        # North outer wall (full run along z0 + t2)
        add_cutaway_wall(bm, "x", z0 + t2, x0 + wt, side_x1, plinth_top, wall_h=wall_h_local, thickness=wt, skirt_depth=0.05)
        # South inner wall (starts cleanly East of Temple Podium at X = TEMPLE_POD_X1 + 0.04)
        add_cutaway_wall(bm, "x", z1 - t2, TEMPLE_POD_X1 + 0.04, side_x1, plinth_top, wall_h=wall_h_local, thickness=wt, skirt_depth=0.05)
        # West back wall (cleanly stops North of Temple Podium at TEMPLE_POD_Z0 - 0.04)
        add_cutaway_wall(bm, "z", x0 + t2, z0, TEMPLE_POD_Z0 - 0.04, plinth_top, wall_h=wall_h_local, thickness=wt, skirt_depth=0.05)
    else:
        # South outer wall (full run along z1 - t2)
        add_cutaway_wall(bm, "x", z1 - t2, x0 + wt, side_x1, plinth_top, wall_h=wall_h_local, thickness=wt, skirt_depth=0.05)
        # North inner wall (starts cleanly East of Temple Podium at X = TEMPLE_POD_X1 + 0.04)
        add_cutaway_wall(bm, "x", z0 + t2, TEMPLE_POD_X1 + 0.04, side_x1, plinth_top, wall_h=wall_h_local, thickness=wt, skirt_depth=0.05)
        # West back wall (cleanly starts South of Temple Podium at TEMPLE_POD_Z1 + 0.04)
        add_cutaway_wall(bm, "z", x0 + t2, TEMPLE_POD_Z1 + 0.04, z1, plinth_top, wall_h=wall_h_local, thickness=wt, skirt_depth=0.05)

    # Interior opus signinum back shrine accent & small votive altar
    alt_x = TEMPLE_POD_X1 + 1.05
    add_tj_box(bm, alt_x - 0.34, alt_x + 0.34, plinth_top, plinth_top + 0.14, cz - 0.34, cz + 0.34, MAT_WEATHERED)
    add_tj_box(bm, alt_x - 0.26, alt_x + 0.26, plinth_top + 0.14, plinth_top + 0.86, cz - 0.26, cz + 0.26, MAT_FRIEZE)
    add_tj_box(bm, alt_x - 0.32, alt_x + 0.32, plinth_top + 0.86, plinth_top + 0.96, cz - 0.32, cz + 0.32, MAT_LIMESTONE)
    add_tj_lathe(bm, alt_x, cz, [(0.16, plinth_top + 0.96), (0.22, plinth_top + 1.04), (0.12, plinth_top + 1.01), (0.01, plinth_top + 1.02)], segs=12, mat_idx=MAT_BRONZE)

    # 3. Open East Face with Twin Fluted Corinthian Cutaway Column Shafts
    col_x = x1 - 0.34
    for col_z in (cz - 0.94, cz + 0.94):
        _add_cutaway_fluted_column(bm, col_x, plinth_top, col_z, wall_top, r_bot=0.22, r_top=0.19, flutes=14)


# ==============================================================================
# 4. CLEAN WATERTIGHT FINALIZER (ZERO GLOBAL WELDING ACROSS INDEPENDENT SOLIDS)
# ==============================================================================

def _finalize_watertight_wing(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.28):
    """
    Finalizes a multi-material Aquae Sulis v3 wing mesh with all 17 v2/v3 material slots,
    box-projected UVs, and sharp architectural shading WITHOUT globally welding touching
    independent watertight primitives (which guarantees open_edges=0 & non_manifold=0!).
    """
    bm.normal_update()
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co  # Blender coords (x, -z, y)
            if az >= ax and az >= ay:
                u, v = co.x * uv_scale, co.y * uv_scale
            elif ax >= ay and ax >= az:
                u, v = co.y * uv_scale, co.z * uv_scale
            else:
                u, v = co.x * uv_scale, co.z * uv_scale
            loop[uv_layer].uv = (u, v)

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    for m in get_or_create_materials_v2():
        mesh.materials.append(m)

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(38.0)
    mesh.validate(verbose=False)
    mesh.update()
    return obj


# ==============================================================================
# 5. MAIN TEMPLE PRECINCT STAGE 1 BUILDER
# ==============================================================================

def build_temple_precinct():
    bm = bmesh.new()

    y_court = Y_TEMPLE_COURT    # +1.15 m
    y_pod = Y_TEMPLE_PODIUM     # +3.35 m
    y_skirt = -0.25             # Thick stone plinth skirt dropping below Baths datum
    y_sub_top = y_court - 0.16  # +0.99 m

    # Inner colonnade lines (inward offset TP_PORTICO_W = 4.6 m)
    col_z_n = TP_Z0 + TP_PORTICO_W  # -51.4
    col_x_w = TP_X0 + TP_PORTICO_W  # -51.4
    col_z_s = TP_Z1 - TP_PORTICO_W  # -29.2

    # Roof-drip GUTTER bounds just North of Sacred Spring North wall (Z = -24.6)
    gut_x0, gut_x1 = -33.50, -13.00
    gut_z0, gut_z1 = -25.44, -25.06   # center Z = -25.25 (cleanly North of SS North wall at -24.96)
    kerb_n0 = gut_z0 - 0.08           # -25.52
    kerb_s1 = gut_z1 + 0.06           # -25.00

    # ==========================================================================
    # A. ELEVATED TEMPLE COURTYARD & OUTER U-PERISTYLE FLOOR + PLINTH SKIRT
    # ==========================================================================
    # Continuous thick stone terrace plinth skirt dropping down to Y = -0.25 m
    add_tj_box(bm, TP_X0, TP_X1, y_skirt, y_sub_top, TP_Z0, TP_Z1, MAT_WEATHERED)

    # Outer exposed terrace stringcourse trim highlighting the +1.15 m elevation step
    add_tj_box(bm, TP_X0 - 0.08, TP_X0, y_sub_top - 0.14, y_court + 0.02, TP_Z0 - 0.08, TP_Z1 + 0.08, MAT_FRIEZE)
    add_tj_box(bm, TP_X0, TP_X1, y_sub_top - 0.14, y_court + 0.02, TP_Z0 - 0.08, TP_Z0, MAT_FRIEZE)
    add_tj_box(bm, TP_X0, SS_X0, y_sub_top - 0.14, y_court + 0.02, TP_Z1, TP_Z1 + 0.08, MAT_FRIEZE)

    # Non-overlapping upper paving slabs (Y = +0.99 .. +1.15 m):
    # 1. Outer U-shaped Peristyle Ambulatory (Bath Limestone ashlar paving)
    add_tj_box(bm, TP_X0, TP_X1, y_sub_top, y_court, TP_Z0, col_z_n, MAT_LIMESTONE)         # North Portico
    add_tj_box(bm, TP_X0, col_x_w, y_sub_top, y_court, col_z_n, col_z_s, MAT_LIMESTONE)     # West Portico
    add_tj_box(bm, TP_X0, SS_X0, y_sub_top, y_court, col_z_s, TP_Z1, MAT_LIMESTONE)         # South-West Portico

    # 2. Inner Temple Courtyard (Bath Flagstone paving, cleanly partitioned around gutter!)
    add_tj_box(bm, col_x_w, TP_X1, y_sub_top, y_court, col_z_n, col_z_s, MAT_FLAGSTONE)     # Main Inner Court
    add_tj_box(bm, SS_X0, TP_X1, y_sub_top, y_court, col_z_s, kerb_n0, MAT_FLAGSTONE)       # SE Court North of gutter
    add_tj_box(bm, SS_X0, gut_x0, y_sub_top, y_court, kerb_n0, TP_Z1, MAT_FLAGSTONE)        # West of gutter
    add_tj_box(bm, gut_x1, TP_X1, y_sub_top, y_court, kerb_n0, TP_Z1, MAT_FLAGSTONE)        # East of gutter
    add_tj_box(bm, gut_x0, gut_x1, y_sub_top, y_court, kerb_s1, TP_Z1, MAT_FLAGSTONE)       # South strip under SS wall

    # 3. Carved Stone Roof-Drip GUTTER Channel + P1 Stepping Bridge (Z ~ -25.25, X = -33.5..-13.0)
    add_tj_box(bm, gut_x0, gut_x1, y_sub_top, y_court - 0.11, gut_z0, gut_z1, MAT_WEATHERED)  # Recessed trough floor
    add_tj_box(bm, gut_x0, gut_x1, y_sub_top, y_court + 0.02, kerb_n0, gut_z0, MAT_WEATHERED) # North stone kerb
    add_tj_box(bm, gut_x0, gut_x1, y_sub_top, y_court + 0.02, gut_z1, kerb_s1, MAT_WEATHERED) # South stone kerb
    # Stone stepping bridge aligned directly in front of Priest Door P1_spring_north (X = -24.0..-22.2)
    p1 = DOORWAYS["P1_spring_north"]
    add_tj_box(bm, p1["c0"], p1["c1"], y_court - 0.04, y_court + 0.035, kerb_n0 - 0.06, kerb_s1 + 0.04, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, p1["c0"] + 0.04, p1["c0"] + 0.24, y_court - 0.11, y_court - 0.04, gut_z0 + 0.02, gut_z1 - 0.02, MAT_WEATHERED)
    add_tj_box(bm, p1["c1"] - 0.24, p1["c1"] - 0.04, y_court - 0.11, y_court - 0.04, gut_z0 + 0.02, gut_z1 - 0.02, MAT_WEATHERED)

    # Subtle ceremonial processional paving border from East Gateway T1 -> Altar -> Temple Steps
    add_tj_box(bm, -20.2, -13.0, y_court, y_court + 0.015, TEMPLE_CZ - 1.85, TEMPLE_CZ - 1.65, MAT_WEATHERED)
    add_tj_box(bm, -20.2, -13.0, y_court, y_court + 0.015, TEMPLE_CZ + 1.65, TEMPLE_CZ + 1.85, MAT_WEATHERED)
    add_tj_box(bm, -28.4, -23.8, y_court, y_court + 0.015, TEMPLE_CZ - 1.85, TEMPLE_CZ - 1.65, MAT_WEATHERED)
    add_tj_box(bm, -28.4, -23.8, y_court, y_court + 0.015, TEMPLE_CZ + 1.65, TEMPLE_CZ + 1.85, MAT_WEATHERED)

    # ==========================================================================
    # B. OUTER U-PERISTYLE PERIMETER WALLS (100% SEALED FROM BATH HOUSE!)
    #    & EAST BOUNDARY WALL WITH MONUMENTAL GATEWAY T1_tp_east_gate
    # ==========================================================================
    wt = 0.72
    t2 = wt * 0.5
    skirt_d = y_court - y_skirt  # 1.40 m down to Y = -0.25

    # North Perimeter Wall (outer face flush with TP_Z0 = -56.0, center at -55.64)
    add_cutaway_wall(
        bm, "x", TP_Z0 + t2, TP_X0 + wt + 0.04, TP_X1 - t2 - 0.04,
        y_court, wall_h=CUT_WALL_H, thickness=wt, openings=None, skirt_depth=skirt_d,
    )
    # West Perimeter Wall (outer face flush with TP_X0 = -56.0, center at -55.64)
    add_cutaway_wall(
        bm, "z", TP_X0 + t2, TP_Z0 + wt + 0.04, TP_Z1 - t2 - 0.04,
        y_court, wall_h=CUT_WALL_H, thickness=wt, openings=None, skirt_depth=skirt_d,
    )
    # South Perimeter Wall West of Sacred Spring (Z = TP_Z1 = -24.6, X = -56.0 .. SS_X0 = -33.7)
    add_cutaway_wall(
        bm, "x", TP_Z1, TP_X0 + wt + 0.04, SS_X0 - 0.02,
        y_court, wall_h=CUT_WALL_H, thickness=wt, openings=None, skirt_depth=skirt_d,
    )

    # East Boundary Wall (X = TP_X1 = -12.3, pierced ONLY by T1_tp_east_gate!)
    # Stop wall cleanly inside the solid 1.05 m gateway piers so jamb faces at c0/c1 have ZERO coplanar overlap!
    t1 = DOORWAYS["T1_tp_east_gate"]
    add_cutaway_wall(
        bm, "z", t1["pos"], TP_Z0 + wt + 0.04, TP_Z1 - t2 - 0.04,
        y_court, wall_h=CUT_WALL_H, thickness=wt,
        openings=[(t1["c0"] - 0.90, t1["c1"] + 0.90, t1["y"], t1["y"] + t1["h"])],
        skirt_depth=skirt_d,
    )

    # Solid Classical Corner Ashlar Piers (NW, SW, NE) sealing wall joints cleanly
    wall_top = y_court + CUT_WALL_H
    for (px, pz) in (
        (TP_X0 + t2, TP_Z0 + t2),  # NW corner
        (TP_X0 + t2, TP_Z1),       # SW corner
        (TP_X1,      TP_Z0 + t2),  # NE corner
    ):
        add_tj_box(bm, px - 0.40, px + 0.40, y_skirt, y_court + 0.92, pz - 0.40, pz + 0.40, MAT_WEATHERED)
        add_tj_box(bm, px - 0.40, px + 0.40, y_court + 0.92, wall_top, pz - 0.40, pz + 0.40, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.44, px + 0.44, wall_top, wall_top + CAP_H + 0.02, pz - 0.44, pz + 0.44, MAT_FRIEZE)

    # Monumental Classical Gateway Piers flanking East Precinct Gateway `T1_tp_east_gate` (clear opening Z[-40.0..-36.0])
    gx = t1["pos"]
    for (gz0, gz1, is_north) in ((t1["c0"] - 1.05, t1["c0"], True), (t1["c1"], t1["c1"] + 1.05, False)):
        p_z0 = gz0 - (0.06 if is_north else 0.0)
        p_z1 = gz1 + (0.0 if is_north else 0.06)
        add_tj_box(bm, gx - 0.68, gx + 0.68, y_court, y_court + 0.42, p_z0, p_z1, MAT_WEATHERED)
        add_tj_box(bm, gx - 0.60, gx + 0.60, y_court + 0.42, wall_top + 0.06, gz0, gz1, MAT_LIMESTONE)
        # Engaged gateway pilasters on both East & West faces
        g_mid = 0.5 * (gz0 + gz1)
        for sx in (-0.64, 0.64):
            add_tj_box(bm, gx + sx - 0.08, gx + sx + 0.08, y_court + 0.42, wall_top + 0.06, g_mid - 0.26, g_mid + 0.26, MAT_FRIEZE)
        c_z0 = gz0 - (0.08 if is_north else 0.0)
        c_z1 = gz1 + (0.0 if is_north else 0.08)
        add_tj_box(bm, gx - 0.70, gx + 0.70, wall_top + 0.06, wall_top + 0.22, c_z0, c_z1, MAT_FRIEZE)

    # Ceremonial threshold slab across T1 gateway (strictly above add_cutaway_wall threshold)
    add_tj_box(bm, gx - 0.68, gx + 0.68, y_court + 0.002, y_court + 0.025, t1["c0"], t1["c1"], MAT_FRIEZE)

    # ==========================================================================
    # C. OUTER U-PERISTYLE COLONNADE (Stylobate Kerb + Fluted Cutaway Shafts)
    # ==========================================================================
    stylo_h = 0.16
    stylo_top = y_court + stylo_h
    sw = 0.43

    # Continuous U-shaped stone stylobate kerb (zero overlapping corners)
    add_tj_box(bm, col_x_w - sw, TP_X1 - t2 - 0.04, y_court, stylo_top, col_z_n - sw, col_z_n + sw, MAT_WEATHERED)
    add_tj_box(bm, col_x_w - sw, col_x_w + sw,      y_court, stylo_top, col_z_n + sw, col_z_s - sw, MAT_WEATHERED)
    add_tj_box(bm, col_x_w - sw, SS_X0 - 0.02,      y_court, stylo_top, col_z_s - sw, col_z_s + sw, MAT_WEATHERED)

    # North Colonnade (Z = -51.4, X = -51.4 .. -13.6, 13 columns)
    n_north = 12
    for i in range(n_north + 1):
        cx = col_x_w + (-13.6 - col_x_w) * (i / n_north)
        _add_cutaway_fluted_column(bm, cx, stylo_top, col_z_n, wall_top, r_bot=0.28, r_top=0.25, flutes=16)

    # West Colonnade (X = -51.4, Z = -51.4 .. -29.2, 6 interior + SW corner)
    n_west = 7
    for i in range(1, n_west + 1):
        cz = col_z_n + (col_z_s - col_z_n) * (i / n_west)
        _add_cutaway_fluted_column(bm, col_x_w, stylo_top, cz, wall_top, r_bot=0.28, r_top=0.25, flutes=16)

    # South Colonnade (Z = -29.2, X = -51.4 .. -34.0, 6 columns East of SW corner)
    n_south = 6
    for i in range(1, n_south + 1):
        cx = col_x_w + (-34.0 - col_x_w) * (i / n_south)
        _add_cutaway_fluted_column(bm, cx, stylo_top, col_z_s, wall_top, r_bot=0.28, r_top=0.25, flutes=16)

    # ==========================================================================
    # D. TEMPLE OF SULIS MINERVA (Podium, 10-Step East Stair, Pronaos & Cella)
    # ==========================================================================
    # D1. Elevated Masonry Podium (Y = +1.15 -> +3.35 m, +2.20 m tall)
    add_tj_box(bm, TEMPLE_POD_X0 - 0.30, TEMPLE_POD_X1, y_court,        y_court + 0.34, TEMPLE_POD_Z0 - 0.30, TEMPLE_POD_Z1 + 0.30, MAT_WEATHERED)
    add_tj_box(bm, TEMPLE_POD_X0 - 0.16, TEMPLE_POD_X1, y_court + 0.34, y_court + 0.48, TEMPLE_POD_Z0 - 0.16, TEMPLE_POD_Z1 + 0.16, MAT_FRIEZE)
    add_tj_box(bm, TEMPLE_POD_X0,        TEMPLE_POD_X1, y_court + 0.48, y_pod - 0.34,   TEMPLE_POD_Z0,        TEMPLE_POD_Z1,        MAT_LIMESTONE)
    add_tj_box(bm, TEMPLE_POD_X0,        TEMPLE_POD_X1, y_pod - 0.34,   y_pod,          TEMPLE_POD_Z0,        TEMPLE_POD_Z1,        MAT_FLAGSTONE)

    # Molded upper podium cornice around West, North, South & East stair-flank returns
    add_tj_molded_cornice(bm, "z", TEMPLE_POD_X0, TEMPLE_POD_Z0 - 0.08, TEMPLE_POD_Z1 + 0.08, y_pod - 0.34, 0.34, proj_dir=-1, depth=0.30, with_dentils=True, dentil_spacing=0.60)
    add_tj_molded_cornice(bm, "x", TEMPLE_POD_Z0, TEMPLE_POD_X0 - 0.08, TEMPLE_POD_X1 + 0.04, y_pod - 0.34, 0.34, proj_dir=-1, depth=0.30, with_dentils=True, dentil_spacing=0.60)
    add_tj_molded_cornice(bm, "x", TEMPLE_POD_Z1, TEMPLE_POD_X0 - 0.08, TEMPLE_POD_X1 + 0.04, y_pod - 0.34, 0.34, proj_dir=+1, depth=0.30, with_dentils=True, dentil_spacing=0.60)

    # D2. Full-Width 10-Step Bath-Stone East Stairway (X = -32.0..-28.5, Z = -42.4..-33.6) + Cheek Walls
    add_stone_steps(
        bm, "x", TEMPLE_STEPS_X1, TEMPLE_POD_X1, -42.40, -33.60,
        y_court, y_pod, num_steps=10, mat_idx=MAT_FRIEZE,
    )
    # Flanking Cheek Walls (Parotids) cleanly filling between stairs (-42.4..-33.6) and chapels (-43.5 / -32.5)
    for (cz0, cz1) in ((-43.46, -42.40), (-33.60, -32.54)):
        add_tj_box(bm, TEMPLE_POD_X1, TEMPLE_STEPS_X1 + 0.25, y_court,        y_court + 0.34, cz0 - 0.04, cz1 + 0.04, MAT_WEATHERED)
        add_tj_box(bm, TEMPLE_POD_X1, TEMPLE_STEPS_X1 + 0.20, y_court + 0.34, y_pod + 0.04,   cz0,        cz1,        MAT_LIMESTONE)
        add_tj_box(bm, TEMPLE_POD_X1, TEMPLE_STEPS_X1 + 0.26, y_pod + 0.04,   y_pod + 0.20,   cz0 - 0.05, cz1 + 0.05, MAT_FRIEZE)
        # Front cheek-wall terminal plinth pier at bottom of steps
        add_tj_box(bm, TEMPLE_STEPS_X1 - 0.05, TEMPLE_STEPS_X1 + 0.38, y_court, y_court + 1.15, cz0 - 0.06, cz1 + 0.06, MAT_LIMESTONE)
        add_tj_box(bm, TEMPLE_STEPS_X1 - 0.09, TEMPLE_STEPS_X1 + 0.42, y_court + 1.15, y_court + 1.30, cz0 - 0.10, cz1 + 0.10, MAT_FRIEZE)

    # D3. Pronaos Colonnade: 4 Large Front Fluted Corinthian Columns (X = -32.6) + 2 Side Return Columns
    cella_top = y_pod + CUT_WALL_H  # 3.35 + 2.95 = 6.30 m
    for col_z in (-42.5, -39.5, -36.5, -33.5):
        _add_cutaway_fluted_column(bm, -32.60, y_pod, col_z, cella_top, r_bot=0.42, r_top=0.38, flutes=18)
    for col_z in (-42.5, -33.5):
        _add_cutaway_fluted_column(bm, -33.75, y_pod, col_z, cella_top, r_bot=0.40, r_top=0.36, flutes=18)

    # D4. Windowless Temple Cella Cutaway Walls (X = -44.2..-34.8, Z = -42.2..-33.8, Y = 3.35 -> 6.30 m)
    cx0, cx1 = -44.20, -34.80
    cz0, cz1 = -42.20, -33.80
    cwt = 0.68
    ct2 = cwt * 0.5

    # West, North, South solid windowless cella walls
    add_cutaway_wall(bm, "z", cx0, cz0 + ct2 + 0.04, cz1 - ct2 - 0.04, y_pod, wall_h=CUT_WALL_H, thickness=cwt, openings=None, skirt_depth=0.05)
    add_cutaway_wall(bm, "x", cz0, cx0 + ct2 + 0.04, cx1 - ct2 - 0.04, y_pod, wall_h=CUT_WALL_H, thickness=cwt, openings=None, skirt_depth=0.05)
    add_cutaway_wall(bm, "x", cz1, cx0 + ct2 + 0.04, cx1 - ct2 - 0.04, y_pod, wall_h=CUT_WALL_H, thickness=cwt, openings=None, skirt_depth=0.05)

    # East Cella Wall pierced ONLY by Priest-Only Cella Doorway `P0_temple_cella` (Z = -39.2..-36.8)
    p0 = DOORWAYS["P0_temple_cella"]
    add_cutaway_wall(
        bm, "z", cx1, cz0 + ct2 + 0.04, cz1 - ct2 - 0.04,
        y_pod, wall_h=CUT_WALL_H, thickness=cwt,
        openings=[(p0["c0"], p0["c1"], p0["y"], p0["y"] + p0["h"])],
        skirt_depth=0.05,
    )

    # Four Classical Cella Corner Antae Piers sealing all 4 corners cleanly
    for (ax, az) in ((cx0, cz0), (cx0, cz1), (cx1, cz0), (cx1, cz1)):
        add_tj_box(bm, ax - 0.38, ax + 0.38, y_pod, y_pod + 0.92, az - 0.38, az + 0.38, MAT_WEATHERED)
        add_tj_box(bm, ax - 0.38, ax + 0.38, y_pod + 0.92, cella_top, az - 0.38, az + 0.38, MAT_LIMESTONE)
        add_tj_box(bm, ax - 0.42, ax + 0.42, cella_top, cella_top + CAP_H + 0.02, az - 0.42, az + 0.42, MAT_FRIEZE)

    # Engaged pseudo-peripteral exterior wall pilasters (cutaway height) along N, S & W cella flanks
    for px in (-41.8, -39.5, -37.2):
        add_tj_box(bm, px - 0.24, px + 0.24, y_pod, cella_top, cz0 - ct2 - 0.16, cz0 - ct2, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.27, px + 0.27, cella_top, cella_top + CAP_H, cz0 - ct2 - 0.19, cz0 - ct2, MAT_FRIEZE)
        add_tj_box(bm, px - 0.24, px + 0.24, y_pod, cella_top, cz1 + ct2, cz1 + ct2 + 0.16, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.27, px + 0.27, cella_top, cella_top + CAP_H, cz1 + ct2, cz1 + ct2 + 0.19, MAT_FRIEZE)
    for pz in (-39.6, -36.4):
        add_tj_box(bm, cx0 - ct2 - 0.16, cx0 - ct2, y_pod, cella_top, pz - 0.24, pz + 0.24, MAT_LIMESTONE)
        add_tj_box(bm, cx0 - ct2 - 0.19, cx0 - ct2, cella_top, cella_top + CAP_H, pz - 0.27, pz + 0.27, MAT_FRIEZE)

    # Bronze-trimmed monumental doorway threshold & jamb frames on `P0_temple_cella` (wide open to view statue!)
    add_tj_box(bm, cx1 - ct2 - 0.08, cx1 + ct2 + 0.08, y_pod + 0.016, y_pod + 0.042, p0["c0"], p0["c1"], MAT_FRIEZE)
    add_tj_box(bm, cx1 + ct2 + 0.005, cx1 + ct2 + 0.11, y_pod + 0.002, cella_top, p0["c0"] - 0.24, p0["c0"] - 0.01, MAT_BRONZE)
    add_tj_box(bm, cx1 + ct2 + 0.005, cx1 + ct2 + 0.11, y_pod + 0.002, cella_top, p0["c1"] + 0.01, p0["c1"] + 0.24, MAT_BRONZE)

    # Cella interior red Opus Signinum tessellated floor inlay
    add_tj_box(bm, cx0 + ct2 + 0.02, cx1 - ct2 - 0.02, y_pod + 0.002, y_pod + 0.04, cz0 + ct2 + 0.02, cz1 - ct2 - 0.02, MAT_OPUS_RED)

    # D5. Sculpted Gilt-Bronze Cult Statue of Sulis Minerva inside the Temple Cella!
    _build_sulis_minerva_statue(bm, -40.80, y_pod + 0.04, TEMPLE_CZ)

    # ==========================================================================
    # E. NORTH & SOUTH FLANKING CHAPELS (N_CHAPEL & S_CHAPEL)
    # ==========================================================================
    _build_flanking_chapel(bm, N_CHAPEL, side_sgn=-1.0, y_floor=y_court)
    _build_flanking_chapel(bm, S_CHAPEL, side_sgn=+1.0, y_floor=y_court)

    # ==========================================================================
    # F. GREAT SACRIFICIAL ALTAR (ALTAR_CX = -22.0, ALTAR_CZ = -38.0, Y = +1.15 m)
    # ==========================================================================
    _build_sacrificial_altar(bm, ALTAR_CX, ALTAR_CZ, y_court)

    obj = _finalize_watertight_wing(bm, "AsTemplePrecinct", uv_scale=0.30)
    return obj


def main():
    reset_scene()
    obj = build_temple_precinct()
    stats = verify_watertight_mesh(obj, "as_temple_precinct.glb")
    assert stats["open_edges"] == 0, f"FAILED: open_edges={stats['open_edges']}"
    assert stats["non_manifold"] == 0, f"FAILED: non_manifold={stats['non_manifold']}"
    export_objects_glb([obj], "as_temple_precinct.glb")


if __name__ == "__main__":
    main()
