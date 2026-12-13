#!/usr/bin/env python3
"""
aquae_sulis_v2/build_west_baths.py — Men's West Baths & Circular Laconicum v2 Builder.

1:1 Museum-Grade 4th-Century AD Roman Baths at Bath (Aquae Sulis) rebuild directly
matching W.H. Knowles (1923/1926) Plate I & the 4th-century Roman Baths Museum scale model.

Builds all SIX authentic Men's West Suite chambers and exports `as_west_baths_mens.glb`:
  1. Circular Bath (Frigidarium)              : X[-24.6..-14.0], Z[-8.4..+4.8], N-S exposed vault + twin Diocletian windows
  2. NW Oblong Hot Bath & Boiler Chamber      : X[-32.6..-24.6], Z[-8.4..-1.4] + Boiler/Plunge bay Z[-11.0..-8.4], E-W exposed vault
  3. Room L — Men's West Tepidarium           : X[-32.6..-24.6], Z[-1.4..+5.4], parallel E-W exposed vault + tubuli + benches
  4. Room M — Circular Domed Laconicum        : cx=-29.0, cz=+8.8, R=2.85, smooth dome w/ 0.72m oculus + Preserved Roman Doorway
  5. Rooms O & P — Men's West Caldarium & SW Furnace : X[-39.6..-32.6], Z[+4.2..+12.2], N-S exposed vault + twin apsidal plunges + chimney
  6. Room N (Ante) & Far-West WEST BATH       : N: X[-36.8..-32.6], Z[-3.2..+4.2] (N-S vault); WEST BATH: X[-43.4..-36.8], Z[-4.2..+4.2] (gabled)

Run standalone:
  blender --background --python blender_scripts/aquae_sulis_v2/build_west_baths.py
"""

import math
import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS_DIR = os.path.dirname(_THIS_DIR)
for _p in (_THIS_DIR, _SCRIPTS_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bpy
import bmesh
from mathutils import Vector

from aquae_sulis_v2.spec import (
    OUT_DIR,
    MAT_LIMESTONE,
    MAT_WEATHERED,
    MAT_FLAGSTONE,
    MAT_LEAD,
    MAT_OPUS_RED,
    MAT_SINTER,
    MAT_VAULT,
    MAT_ROOF_TILE,
    MAT_FRIEZE,
    MAT_SOOT_BRICK,
    MAT_BRONZE,
    MAT_GOLD,
    MAT_WOOD,
    MAT_VAULT_PLASTER,
    # Spatial constants
    CB_X0, CB_X1, CB_Z0, CB_Z1,
    CB_POOL_CX, CB_POOL_CZ, CB_POOL_R,
    OBLONG_X0, OBLONG_X1, OBLONG_Z0, OBLONG_Z1,
    BOILER_Z0, BOILER_Z1,
    W_TEP_X0, W_TEP_X1, W_TEP_Z0, W_TEP_Z1,
    LAC_CX, LAC_CZ, LAC_R,
    LAC_X0, LAC_X1, LAC_Z0, LAC_Z1,
    W_CALD_X0, W_CALD_X1, W_CALD_Z0, W_CALD_Z1,
    W_ANTE_X0, W_ANTE_X1, W_ANTE_Z0, W_ANTE_Z1,
    W_BATH_X0, W_BATH_X1, W_BATH_Z0, W_BATH_Z1,
    DOORWAYS,
    # Primitives & v2 exposed vault builders
    reset_scene,
    tj,
    merge_bm,
    merge_bm_multimat,
    add_tj_box,
    add_tj_quad_prism,
    add_tj_cyl,
    add_tj_lathe,
    add_tj_beam_3d,
    add_tj_molded_cornice,
    add_tj_arch_bay,
    add_tj_tiled_roof_slope,
    add_tj_wall_niche,
    add_tj_annular_ring,
    add_tj_wall_with_openings,
    add_tj_exposed_barrel_vault,
    add_tj_diocletian_end_gable,
    add_tj_exposed_dome,
    finalize_wing_v2,
    export_objects_glb,
)


# ==============================================================================
# WATERTIGHT GEOMETRIC & ARCHITECTURAL HELPERS
# ==============================================================================

def _add_circular_cutout_floor(bm, cx, cz, x0, x1, z0, z1, r_hole, y0, y1, segs=36, mat_idx=MAT_FLAGSTONE):
    """Watertight rectangular floor slab [x0..x1] x [z0..z1] x [y0..y1] with exact circular cutout."""
    angles = [2.0 * math.pi * i / segs for i in range(segs)]
    for (kx, kz) in [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]:
        angles.append(math.atan2(kz - cz, kx - cx) % (2.0 * math.pi))
    angles.sort()

    dedup = []
    for a in angles:
        if not dedup or (a - dedup[-1]) > 1e-3:
            dedup.append(a)
    if len(dedup) > 1 and (2.0 * math.pi - dedup[-1] + dedup[0]) < 1e-3:
        dedup.pop()

    def ray_to_rect(ang):
        ca, sa = math.cos(ang), math.sin(ang)
        ts = []
        if ca > 1e-6:
            ts.append((x1 - cx) / ca)
        elif ca < -1e-6:
            ts.append((x0 - cx) / ca)
        if sa > 1e-6:
            ts.append((z1 - cz) / sa)
        elif sa < -1e-6:
            ts.append((z0 - cz) / sa)
        t_min = min(t for t in ts if t > 0.0)
        return cx + t_min * ca, cz + t_min * sa

    bm_f = bmesh.new()
    in_b, in_t, out_b, out_t = [], [], [], []
    for ang in dedup:
        ca, sa = math.cos(ang), math.sin(ang)
        ix, iz = cx + r_hole * ca, cz + r_hole * sa
        ox, oz = ray_to_rect(ang)
        in_b.append(bm_f.verts.new(tj(ix, y0, iz)))
        in_t.append(bm_f.verts.new(tj(ix, y1, iz)))
        out_b.append(bm_f.verts.new(tj(ox, y0, oz)))
        out_t.append(bm_f.verts.new(tj(ox, y1, oz)))

    n = len(dedup)
    for i in range(n):
        ni = (i + 1) % n
        bm_f.faces.new((in_t[i], out_t[i], out_t[ni], in_t[ni]))
        bm_f.faces.new((out_b[i], in_b[i], in_b[ni], out_b[ni]))
        bm_f.faces.new((out_b[i], out_b[ni], out_t[ni], out_t[i]))
        bm_f.faces.new((in_b[ni], in_b[i], in_t[i], in_t[ni]))
    merge_bm(bm, bm_f, mat_idx)


def _add_circular_cutout_sloped_roof(
    bm, cx, cz, x0, x1, z0, z1, r_hole, y_in, y_out, thickness=0.24, segs=32, mat_idx=MAT_ROOF_TILE
):
    """
    Watertight rectangular terracotta roof apron with a smooth circular cutout around a dome base,
    sloping gently downward from `y_in` at `r_hole` to `y_out` along the outer square perimeter.
    Matches the Bath Museum scale model's Laconicum corner roofs (`step_58_shot_1.png`)!
    """
    angles = [2.0 * math.pi * i / segs for i in range(segs)]
    for (kx, kz) in [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]:
        angles.append(math.atan2(kz - cz, kx - cx) % (2.0 * math.pi))
    angles.sort()

    dedup = []
    for a in angles:
        if not dedup or (a - dedup[-1]) > 1e-3:
            dedup.append(a)
    if len(dedup) > 1 and (2.0 * math.pi - dedup[-1] + dedup[0]) < 1e-3:
        dedup.pop()

    def ray_to_rect(ang):
        ca, sa = math.cos(ang), math.sin(ang)
        ts = []
        if ca > 1e-6:
            ts.append((x1 - cx) / ca)
        elif ca < -1e-6:
            ts.append((x0 - cx) / ca)
        if sa > 1e-6:
            ts.append((z1 - cz) / sa)
        elif sa < -1e-6:
            ts.append((z0 - cz) / sa)
        t_min = min(t for t in ts if t > 0.0)
        return cx + t_min * ca, cz + t_min * sa

    bm_r = bmesh.new()
    in_b, in_t, out_b, out_t = [], [], [], []
    for ang in dedup:
        ca, sa = math.cos(ang), math.sin(ang)
        ix, iz = cx + r_hole * ca, cz + r_hole * sa
        ox, oz = ray_to_rect(ang)
        in_b.append(bm_r.verts.new(tj(ix, y_in - thickness, iz)))
        in_t.append(bm_r.verts.new(tj(ix, y_in, iz)))
        out_b.append(bm_r.verts.new(tj(ox, y_out - thickness, oz)))
        out_t.append(bm_r.verts.new(tj(ox, y_out, oz)))

    n = len(dedup)
    for i in range(n):
        ni = (i + 1) % n
        bm_r.faces.new((in_t[i], out_t[i], out_t[ni], in_t[ni]))
        bm_r.faces.new((out_b[i], in_b[i], in_b[ni], out_b[ni]))
        bm_r.faces.new((out_b[i], out_b[ni], out_t[ni], out_t[i]))
        bm_r.faces.new((in_b[ni], in_b[i], in_t[i], in_t[ni]))
    merge_bm(bm, bm_r, mat_idx)

    # Raised 3D terracotta imbrex tile ribs radiating across the apron roof slopes
    for i in range(16):
        ang = 2.0 * math.pi * (i + 0.5) / 16.0
        ca, sa = math.cos(ang), math.sin(ang)
        ox, oz = ray_to_rect(ang)
        dist = math.hypot(ox - cx, oz - cz)
        if dist - r_hole < 0.35:
            continue
        p0 = (cx + (r_hole + 0.04) * ca, y_in + 0.03, cz + (r_hole + 0.04) * sa)
        p1 = (ox - 0.04 * ca, y_out + 0.03, oz - 0.04 * sa)
        add_tj_beam_3d(bm, p0, p1, 0.065, 0.055, mat_idx)


def _stadium_pts(x_west_c, x_east_c, cz, r, segs_end=14):
    """Returns ordered 2D (x, z) boundary points of an E-W stadium/apsidal pool."""
    pts = []
    # East semicircle: -pi/2 -> +pi/2
    for i in range(segs_end + 1):
        a = -0.5 * math.pi + math.pi * (i / segs_end)
        pts.append((x_east_c + r * math.cos(a), cz + r * math.sin(a)))
    # West semicircle: +pi/2 -> +3*pi/2
    for i in range(segs_end + 1):
        a = 0.5 * math.pi + math.pi * (i / segs_end)
        pts.append((x_west_c + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def _add_stadium_cutout_floor(bm, x_west_c, x_east_c, cz, r_hole, x0, x1, z0, z1, y0, y1, mat_idx=MAT_FLAGSTONE):
    """
    Watertight rectangular floor slab [x0..x1] x [z0..z1] x [y0..y1] with a smooth E-W apsidal
    stadium cutout (convex/star-shaped around its center). Zero z-fighting, zero open edges.
    """
    cx = 0.5 * (x_west_c + x_east_c)

    def ray_to_stadium(ang):
        ca, sa = math.cos(ang), math.sin(ang)
        # Binary-search exact boundary radius from (cx, cz) along direction (ca, sa)
        lo, hi = 0.0, max(abs(x_east_c - x_west_c) + r_hole + 2.0, r_hole + 2.0)
        for _ in range(28):
            mid = 0.5 * (lo + hi)
            px = cx + mid * ca
            pz = cz + mid * sa
            clamped_x = max(x_west_c, min(x_east_c, px))
            if math.hypot(px - clamped_x, pz - cz) <= r_hole:
                lo = mid
            else:
                hi = mid
        return cx + lo * ca, cz + lo * sa

    def ray_to_rect(ang):
        ca, sa = math.cos(ang), math.sin(ang)
        ts = []
        if ca > 1e-6:
            ts.append((x1 - cx) / ca)
        elif ca < -1e-6:
            ts.append((x0 - cx) / ca)
        if sa > 1e-6:
            ts.append((z1 - cz) / sa)
        elif sa < -1e-6:
            ts.append((z0 - cz) / sa)
        t_min = min(t for t in ts if t > 0.0)
        return cx + t_min * ca, cz + t_min * sa

    angles = [2.0 * math.pi * i / 40 for i in range(40)]
    for (kx, kz) in [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]:
        angles.append(math.atan2(kz - cz, kx - cx) % (2.0 * math.pi))
    angles.sort()

    dedup = []
    for a in angles:
        if not dedup or (a - dedup[-1]) > 1e-3:
            dedup.append(a)
    if len(dedup) > 1 and (2.0 * math.pi - dedup[-1] + dedup[0]) < 1e-3:
        dedup.pop()

    bm_f = bmesh.new()
    in_b, in_t, out_b, out_t = [], [], [], []
    for ang in dedup:
        ix, iz = ray_to_stadium(ang)
        ox, oz = ray_to_rect(ang)
        in_b.append(bm_f.verts.new(tj(ix, y0, iz)))
        in_t.append(bm_f.verts.new(tj(ix, y1, iz)))
        out_b.append(bm_f.verts.new(tj(ox, y0, oz)))
        out_t.append(bm_f.verts.new(tj(ox, y1, oz)))

    n = len(dedup)
    for i in range(n):
        ni = (i + 1) % n
        bm_f.faces.new((in_t[i], out_t[i], out_t[ni], in_t[ni]))
        bm_f.faces.new((out_b[i], in_b[i], in_b[ni], out_b[ni]))
        bm_f.faces.new((out_b[i], out_b[ni], out_t[ni], out_t[i]))
        bm_f.faces.new((in_b[ni], in_b[i], in_t[i], in_t[ni]))
    merge_bm(bm, bm_f, mat_idx)


def _add_stadium_ring(bm, x_west_c, x_east_c, cz, r_in, r_out, y0, y1, segs_end=14, mat_idx=MAT_LIMESTONE):
    """Watertight extruded stadium-shaped curb/wall ring between `r_in` and `r_out`."""
    pts_in = _stadium_pts(x_west_c, x_east_c, cz, r_in, segs_end=segs_end)
    pts_out = _stadium_pts(x_west_c, x_east_c, cz, r_out, segs_end=segs_end)
    n = len(pts_in)
    bm_s = bmesh.new()
    ib, it, ob, ot = [], [], [], []
    for i in range(n):
        ix, iz = pts_in[i]
        ox, oz = pts_out[i]
        ib.append(bm_s.verts.new(tj(ix, y0, iz)))
        it.append(bm_s.verts.new(tj(ix, y1, iz)))
        ob.append(bm_s.verts.new(tj(ox, y0, oz)))
        ot.append(bm_s.verts.new(tj(ox, y1, oz)))
    for i in range(n):
        ni = (i + 1) % n
        bm_s.faces.new((it[i], ot[i], ot[ni], it[ni]))
        bm_s.faces.new((ob[i], ib[i], ib[ni], ob[ni]))
        bm_s.faces.new((ob[i], ob[ni], ot[ni], ot[i]))
        bm_s.faces.new((ib[ni], ib[i], it[i], it[ni]))
    merge_bm(bm, bm_s, mat_idx)


def _add_engaged_pilaster(bm, x, z, y0, y1, face_dir, half_w=0.22, depth=0.14, flutes=2):
    """Engaged Roman fluted Bath-stone wall pilaster with Attic base, flutes & carved capital."""
    if face_dir == "+z":
        fx, fz, tx, tz = 0.0, 1.0, 1.0, 0.0
    elif face_dir == "-z":
        fx, fz, tx, tz = 0.0, -1.0, 1.0, 0.0
    elif face_dir == "+x":
        fx, fz, tx, tz = 1.0, 0.0, 0.0, 1.0
    else:
        fx, fz, tx, tz = -1.0, 0.0, 0.0, 1.0

    def pbox(u0, u1, ay0, ay1, d0, d1, mat_i):
        cx0 = x + tx * u0 + fx * d0
        cx1 = x + tx * u1 + fx * d1
        cz0 = z + tz * u0 + fz * d0
        cz1 = z + tz * u1 + fz * d1
        add_tj_box(bm, min(cx0, cx1), max(cx0, cx1), ay0, ay1, min(cz0, cz1), max(cz0, cz1), mat_i)

    base_top = min(y0 + 0.52, y0 + (y1 - y0) * 0.14)
    cap_bot = max(base_top + 0.25, y1 - 0.38)
    pbox(-half_w - 0.04, half_w + 0.04, y0, y0 + 0.22, -0.02, depth + 0.04, MAT_WEATHERED)
    pbox(-half_w - 0.02, half_w + 0.02, y0 + 0.22, base_top, -0.02, depth + 0.02, MAT_WEATHERED)
    pbox(-half_w, half_w, base_top, cap_bot, -0.02, depth - 0.028, MAT_LIMESTONE)
    if flutes >= 2:
        n_ribs = flutes + 1
        rib_hw = (2.0 * half_w) / (n_ribs * 3.1)
        for i in range(n_ribs):
            u = -half_w + rib_hw + (2.0 * half_w - 2.0 * rib_hw) * (i / (n_ribs - 1))
            pbox(u - rib_hw, u + rib_hw, base_top + 0.04, cap_bot - 0.04, depth - 0.03, depth + 0.004, MAT_LIMESTONE)
    pbox(-half_w - 0.02, half_w + 0.02, cap_bot, cap_bot + 0.08, -0.02, depth + 0.02, MAT_FRIEZE)
    pbox(-half_w - 0.05, half_w + 0.05, cap_bot + 0.08, y1 - 0.12, -0.02, depth + 0.05, MAT_FRIEZE)
    pbox(-half_w - 0.08, half_w + 0.08, y1 - 0.12, y1, -0.02, depth + 0.09, MAT_FRIEZE)


def _add_stone_bench(bm, x0, x1, z0, z1, y0=0.0, seat_h=0.48, with_strigil_tray=False):
    """Carved Roman marble/Bath-stone bench with console legs, molded seat lip & optional oil/strigil tray."""
    ax0, ax1 = min(x0, x1), max(x0, x1)
    az0, az1 = min(z0, z1), max(z0, z1)
    dx, dz = ax1 - ax0, az1 - az0
    # Overhanging beveled seat slab
    add_tj_box(bm, ax0, ax1, y0 + seat_h - 0.09, y0 + seat_h, az0, az1, MAT_FRIEZE, bevel=0.015)
    add_tj_box(bm, ax0 + 0.03, ax1 - 0.03, y0 + seat_h - 0.14, y0 + seat_h - 0.09, az0 + 0.03, az1 - 0.03, MAT_LIMESTONE)
    # Console legs along longer axis
    if dx >= dz:
        n_legs = max(2, int(dx / 0.85) + 1)
        for i in range(n_legs):
            lx = ax0 + 0.14 + (dx - 0.28) * (i / max(1, n_legs - 1))
            add_tj_box(bm, lx - 0.08, lx + 0.08, y0, y0 + 0.11, az0 + 0.04, az1 - 0.04, MAT_WEATHERED)
            add_tj_box(bm, lx - 0.06, lx + 0.06, y0 + 0.11, y0 + seat_h - 0.14, az0 + 0.06, az1 - 0.06, MAT_LIMESTONE)
    else:
        n_legs = max(2, int(dz / 0.85) + 1)
        for i in range(n_legs):
            lz = az0 + 0.14 + (dz - 0.28) * (i / max(1, n_legs - 1))
            add_tj_box(bm, ax0 + 0.04, ax1 - 0.04, y0, y0 + 0.11, lz - 0.08, lz + 0.08, MAT_WEATHERED)
            add_tj_box(bm, ax0 + 0.06, ax1 - 0.06, y0 + 0.11, y0 + seat_h - 0.14, lz - 0.06, lz + 0.06, MAT_LIMESTONE)

    if with_strigil_tray:
        mx, mz = 0.5 * (ax0 + ax1), 0.5 * (az0 + az1)
        ty = y0 + seat_h
        # Bronze olive-oil tray + aryballos oil flask + curved bronze strigil
        add_tj_box(bm, mx - 0.18, mx + 0.18, ty, ty + 0.024, mz - 0.12, mz + 0.12, MAT_BRONZE, bevel=0.005)
        add_tj_lathe(
            bm, mx - 0.07, mz,
            [(0.045, ty + 0.024), (0.068, ty + 0.09), (0.058, ty + 0.15), (0.024, ty + 0.19), (0.036, ty + 0.22), (0.012, ty + 0.23)],
            segs=10, mat_idx=MAT_BRONZE,
        )
        add_tj_beam_3d(bm, (mx + 0.04, ty + 0.035, mz - 0.07), (mx + 0.11, ty + 0.055, mz + 0.05), 0.014, 0.010, MAT_BRONZE)


def _add_tubuli_stack(bm, wall_coord, along_c, axis="z", dir_sign=1.0, y_bot=0.22, y_top=4.30, skip_range=None):
    """
    True 3D Hollow Terracotta Wall Box-Flue Stack (Roman Tubuli) with recessed mortar bed-joints,
    hollow terracotta box-flue rims, bronze T-cramps (clavi), and slotted bronze top exhaust vent!
      - axis == 'z': wall runs along Z at fixed X = wall_coord; flue projects in X by `dir_sign` (+1 or -1).
      - axis == 'x': wall runs along X at fixed Z = wall_coord; flue projects in Z by `dir_sign` (+1 or -1).
    """
    n_tiles = 9
    step_h = (y_top - y_bot) / n_tiles
    tile_w = 0.48
    hw = tile_w * 0.5
    depth_tile = 0.16

    def tbox(d0, d1, ay0, ay1, u0, u1, mat_i, bevel=0.0):
        c0 = wall_coord + dir_sign * d0
        c1 = wall_coord + dir_sign * d1
        clo, chi = min(c0, c1), max(c0, c1)
        ulo, uhi = along_c + min(u0, u1), along_c + max(u0, u1)
        if axis == "z":
            add_tj_box(bm, clo, chi, ay0, ay1, ulo, uhi, mat_i, bevel=bevel)
        else:
            add_tj_box(bm, ulo, uhi, ay0, ay1, clo, chi, mat_i, bevel=bevel)

    # Flush recessed soot-brick flue backing
    tbox(-0.02, 0.08, y_bot, y_top + 0.46, -hw + 0.04, hw - 0.04, MAT_SOOT_BRICK)

    for i in range(n_tiles):
        ty0 = y_bot + i * step_h + 0.014
        ty1 = y_bot + (i + 1) * step_h - 0.014
        tmid = 0.5 * (ty0 + ty1)
        if skip_range is not None and (skip_range[0] <= tmid <= skip_range[1]):
            continue
        d_out = depth_tile + (0.008 if (i % 2 == 0) else 0.0)
        tbox(0.0, d_out - 0.035, ty0, ty1, -hw, hw, MAT_SOOT_BRICK, bevel=0.008)
        rim = 0.055
        tbox(d_out - 0.04, d_out, ty0, ty1, -hw, -hw + rim, MAT_OPUS_RED)
        tbox(d_out - 0.04, d_out, ty0, ty1, hw - rim, hw, MAT_OPUS_RED)
        tbox(d_out - 0.04, d_out, ty0, ty0 + 0.048, -hw + rim, hw - rim, MAT_OPUS_RED)
        tbox(d_out - 0.04, d_out, ty1 - 0.048, ty1, -hw + rim, hw - rim, MAT_OPUS_RED)
        if i % 2 == 1:
            for sgn in (-1.0, 1.0):
                tbox(-0.01, d_out - 0.01, tmid - 0.016, tmid + 0.016, sgn * hw, sgn * (hw + 0.055), MAT_BRONZE)
                tbox(d_out - 0.03, d_out + 0.012, tmid - 0.044, tmid + 0.044, sgn * (hw - 0.03), sgn * (hw + 0.035), MAT_BRONZE)

    # Upper bronze slotted steam vent grille
    gy0, gy1 = y_top + 0.02, y_top + 0.44
    gd = depth_tile + 0.015
    tbox(0.0, gd, gy0, gy0 + 0.048, -hw - 0.015, hw + 0.015, MAT_BRONZE)
    tbox(0.0, gd, gy1 - 0.048, gy1, -hw - 0.015, hw + 0.015, MAT_BRONZE)
    tbox(0.0, gd, gy0, gy1, -hw - 0.015, -hw + 0.035, MAT_BRONZE)
    tbox(0.0, gd, gy0, gy1, hw - 0.035, hw + 0.015, MAT_BRONZE)
    for k in range(4):
        u = -hw + 0.08 + k * ((tile_w - 0.16) / 3.0)
        tbox(gd - 0.04, gd - 0.004, gy0 + 0.04, gy1 - 0.04, u - 0.014, u + 0.014, MAT_BRONZE)


def _add_steam_damper(bm, wall_coord, along_c, y_c=1.65, axis="z", dir_sign=1.0):
    """Sculpted cast-bronze Roman caldarium steam damper plate with sliding frame & ratchet handle."""
    def dbox(d0, d1, ay0, ay1, u0, u1, mat_i, bevel=0.0):
        c0 = wall_coord + dir_sign * d0
        c1 = wall_coord + dir_sign * d1
        clo, chi = min(c0, c1), max(c0, c1)
        ulo, uhi = along_c + min(u0, u1), along_c + max(u0, u1)
        if axis == "z":
            add_tj_box(bm, clo, chi, ay0, ay1, ulo, uhi, mat_i, bevel=bevel)
        else:
            add_tj_box(bm, ulo, uhi, ay0, ay1, clo, chi, mat_i, bevel=bevel)

    # Weathered stone mounting bezel
    dbox(-0.02, 0.08, y_c - 0.42, y_c + 0.42, -0.36, 0.36, MAT_WEATHERED, bevel=0.01)
    # Cast-bronze frame & louvred vent plate
    dbox(0.08, 0.15, y_c - 0.34, y_c - 0.27, -0.28, 0.28, MAT_BRONZE)
    dbox(0.08, 0.15, y_c + 0.27, y_c + 0.34, -0.28, 0.28, MAT_BRONZE)
    dbox(0.08, 0.15, y_c - 0.27, y_c + 0.27, -0.28, -0.21, MAT_BRONZE)
    dbox(0.08, 0.15, y_c - 0.27, y_c + 0.27, 0.21, 0.28, MAT_BRONZE)
    dbox(0.06, 0.11, y_c - 0.27, y_c + 0.27, -0.21, 0.21, MAT_SOOT_BRICK)
    for k in range(-2, 3):
        yy = y_c + k * 0.095
        dbox(0.11, 0.15, yy - 0.02, yy + 0.02, -0.21, 0.21, MAT_BRONZE)
    # Sliding bronze damper lever handle
    dbox(0.14, 0.24, y_c - 0.04, y_c + 0.04, -0.04, 0.04, MAT_BRONZE)
    dbox(0.22, 0.27, y_c - 0.16, y_c + 0.16, -0.028, 0.028, MAT_GOLD, bevel=0.008)


def _add_interior_dado_and_rail(bm, axis, wall_face, span0, span1, normal_dir, y_dado=2.20, openings=None):
    """Applies a clean red opus signinum dado band + weathered plinth + carved frieze chair rail with openings."""
    s0, s1 = min(span0, span1), max(span0, span1)
    ops = sorted([(max(s0, min(o[0], o[1])), min(s1, max(o[0], o[1]))) for o in (openings or [])], key=lambda o: o[0])

    def emit(p0, p1):
        if p1 - p0 < 0.12:
            return
        c_pl0 = wall_face
        c_pl1 = wall_face + normal_dir * 0.055
        c_da1 = wall_face + normal_dir * 0.038
        c_rl1 = wall_face + normal_dir * 0.085
        if axis == "x":
            add_tj_box(bm, p0, p1, 0.0, 0.36, min(c_pl0, c_pl1), max(c_pl0, c_pl1), MAT_WEATHERED)
            add_tj_box(bm, p0, p1, 0.36, y_dado, min(c_pl0, c_da1), max(c_pl0, c_da1), MAT_OPUS_RED)
            add_tj_box(bm, p0, p1, y_dado, y_dado + 0.13, min(c_pl0, c_rl1), max(c_pl0, c_rl1), MAT_FRIEZE)
        else:
            add_tj_box(bm, min(c_pl0, c_pl1), max(c_pl0, c_pl1), 0.0, 0.36, p0, p1, MAT_WEATHERED)
            add_tj_box(bm, min(c_pl0, c_da1), max(c_pl0, c_da1), 0.36, y_dado, p0, p1, MAT_OPUS_RED)
            add_tj_box(bm, min(c_pl0, c_rl1), max(c_pl0, c_rl1), y_dado, y_dado + 0.13, p0, p1, MAT_FRIEZE)

    cur = s0
    for (o0, o1) in ops:
        if o0 > cur + 0.12:
            emit(cur, o0)
        cur = max(cur, o1)
    if s1 > cur + 0.12:
        emit(cur, s1)


def _add_gable_triangle_z(bm, z0, z1, x_c, x_half, y_eave, y_ridge, mat_idx=MAT_LIMESTONE):
    """Watertight triangular limestone gable tympanum spanning Z[z0..z1] across X[x_c-x_half..x_c+x_half]."""
    az0, az1 = min(z0, z1), max(z0, z1)
    bm_g = bmesh.new()
    a0 = bm_g.verts.new(tj(x_c - x_half, y_eave, az0))
    a1 = bm_g.verts.new(tj(x_c + x_half, y_eave, az0))
    a2 = bm_g.verts.new(tj(x_c,          y_ridge, az0))
    b0 = bm_g.verts.new(tj(x_c - x_half, y_eave, az1))
    b1 = bm_g.verts.new(tj(x_c + x_half, y_eave, az1))
    b2 = bm_g.verts.new(tj(x_c,          y_ridge, az1))
    for poly in [
        (a0, a1, a2),
        (b1, b0, b2),
        (a0, b0, b1, a1),
        (a1, b1, b2, a2),
        (a2, b2, b0, a0),
    ]:
        try:
            bm_g.faces.new(poly)
        except ValueError:
            pass
    merge_bm(bm, bm_g, mat_idx)


def _add_acroterion(bm, x, y_base, z, scale=0.80):
    """Turned Bath-stone classical gable acroterion ornament."""
    pw = 0.20 * scale
    add_tj_box(bm, x - pw, x + pw, y_base, y_base + 0.14 * scale, z - pw, z + pw, MAT_WEATHERED)
    add_tj_lathe(
        bm, x, z,
        [
            (0.16 * scale, y_base + 0.14 * scale),
            (0.10 * scale, y_base + 0.34 * scale),
            (0.18 * scale, y_base + 0.52 * scale),
            (0.09 * scale, y_base + 0.72 * scale),
            (0.01 * scale, y_base + 0.88 * scale),
        ],
        segs=8, mat_idx=MAT_FRIEZE,
    )


def _add_bronze_floor_drain(bm, cx, cz, floor_y, r_ring=0.38):
    """Mendip-lead collar + cast-bronze slotted circular floor drain grate."""
    add_tj_annular_ring(bm, cx, cz, floor_y, floor_y + 0.08, r_ring, r_ring + 0.16, 16, 0.0, 2.0 * math.pi, MAT_LEAD)
    add_tj_annular_ring(bm, cx, cz, floor_y + 0.05, floor_y + 0.095, r_ring - 0.05, r_ring + 0.02, 14, 0.0, 2.0 * math.pi, MAT_BRONZE)
    add_tj_cyl(bm, cx, floor_y, floor_y + 0.03, cz, r_ring, r_ring, 14, MAT_LEAD)
    for k in range(-2, 3):
        off = k * (r_ring * 0.32)
        hl = math.sqrt(max(0.01, (r_ring - 0.03) ** 2 - off * off))
        add_tj_box(bm, cx - hl, cx + hl, floor_y + 0.055, floor_y + 0.088, cz + off - 0.015, cz + off + 0.015, MAT_BRONZE)
    add_tj_box(bm, cx - 0.018, cx + 0.018, floor_y + 0.055, floor_y + 0.09, cz - (r_ring - 0.03), cz + (r_ring - 0.03), MAT_BRONZE)


def _add_chimney_cowl(bm, cx, cz, y_top, half_x, half_z):
    """Authentic Roman furnace flue crown: cornice lip, 4 corner stone piers, open soot vents & terracotta rain cowl."""
    add_tj_box(bm, cx - half_x - 0.10, cx + half_x + 0.10, y_top - 0.06, y_top + 0.14, cz - half_z - 0.10, cz + half_z + 0.10, MAT_FRIEZE, bevel=0.015)
    # 4 slender stone corner piers supporting the raised terracotta rain cowl (creating real open smoke louvres!)
    pw = min(0.14, half_x * 0.28)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            px = cx + sx * (half_x - pw * 0.5)
            pz = cz + sz * (half_z - pw * 0.5)
            add_tj_box(bm, px - pw * 0.5, px + pw * 0.5, y_top + 0.14, y_top + 0.50, pz - pw * 0.5, pz + pw * 0.5, MAT_WEATHERED)
    # Recessed dark inner flue throat
    add_tj_box(bm, cx - half_x * 0.55, cx + half_x * 0.55, y_top + 0.12, y_top + 0.18, cz - half_z * 0.55, cz + half_z * 0.55, MAT_SOOT_BRICK)
    # Stepped pyramidal terracotta rain-hood cowl
    add_tj_box(bm, cx - half_x - 0.12, cx + half_x + 0.12, y_top + 0.50, y_top + 0.62, cz - half_z - 0.12, cz + half_z + 0.12, MAT_ROOF_TILE, bevel=0.02)
    add_tj_box(bm, cx - half_x * 0.62, cx + half_x * 0.62, y_top + 0.62, y_top + 0.74, cz - half_z * 0.62, cz + half_z * 0.62, MAT_ROOF_TILE, bevel=0.02)


# ==============================================================================
# CHAMBER 1: CIRCULAR BATH (FRIGIDARIUM) — X[-24.6..-14.0], Z[-8.4..+4.8]
# ==============================================================================

def _build_circular_bath(bm):
    cx, cz, r = CB_POOL_CX, CB_POOL_CZ, CB_POOL_R  # -19.3, -1.4, 3.45
    pool_y = -1.40
    spring_y = 6.80

    # 1. Seamless watertight flagstone floor with smooth circular plunge cutout
    _add_circular_cutout_floor(bm, cx, cz, CB_X0, CB_X1, CB_Z0, CB_Z1, r + 0.02, -0.35, 0.0, segs=36, mat_idx=MAT_FLAGSTONE)

    # Perimeter stone drainage channel ring around coping + 4 bronze corner floor grates
    add_tj_annular_ring(bm, cx, cz, -0.008, 0.015, r + 0.38, r + 0.54, 28, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    for deg in (45.0, 135.0, 225.0, 315.0):
        ang = math.radians(deg)
        add_tj_cyl(bm, cx + (r + 0.46) * math.cos(ang), 0.006, 0.022, cz + (r + 0.46) * math.sin(ang), 0.085, 0.085, 8, MAT_BRONZE)

    # 2. 1.6m deep circular cold plunge basin (floor Y=-1.40 + 0.20m coping curb = 1.60m depth!)
    add_tj_cyl(bm, cx, pool_y - 0.28, pool_y, cz, r + 0.36, r + 0.36, 32, MAT_WEATHERED)
    add_tj_annular_ring(bm, cx, cz, pool_y - 0.005, pool_y + 0.025, r - 0.12, r + 0.02, 28, 0.0, 2.0 * math.pi, MAT_LEAD)
    add_tj_annular_ring(bm, cx, cz, pool_y, 0.0, r, r + 0.36, 32, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    # Molded two-step overhanging Bath-stone coping rim (Y = 0.0..0.20)
    add_tj_annular_ring(bm, cx, cz, 0.0, 0.10, r - 0.01, r + 0.38, 32, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    add_tj_annular_ring(bm, cx, cz, 0.10, 0.20, r - 0.045, r + 0.34, 32, 0.0, 2.0 * math.pi, MAT_LIMESTONE)

    # Concentric semicircular steps on the East & North arc (ang: -1.65 rad [N] -> +0.55 rad [E])
    for s in range(5):
        sr_out = r - s * 0.24
        sr_in = sr_out - 0.24
        sy_top = -(s + 1) * (abs(pool_y) / 5.4)
        add_tj_annular_ring(bm, cx, cz, pool_y, sy_top - 0.045, sr_in, sr_out, 18, -1.65, 0.55, MAT_WEATHERED)
        add_tj_annular_ring(bm, cx, cz, sy_top - 0.045, sy_top, sr_in - 0.025, sr_out + 0.01, 18, -1.67, 0.57, MAT_LIMESTONE)

    # Mendip-lead floor drain with bronze grate
    _add_bronze_floor_drain(bm, cx + 0.25, cz + 0.55, pool_y, r_ring=0.40)

    # Underwater fountain plinth inside West side of plunge (rises from Y=-1.40 to Y=+0.95 with bronze lion spout!)
    fx, fz = cx - 2.35, cz
    add_tj_cyl(bm, fx, pool_y, pool_y + 0.28, fz, 0.62, 0.58, 12, MAT_WEATHERED)
    add_tj_cyl(bm, fx, pool_y + 0.28, -0.05, fz, 0.48, 0.44, 12, MAT_WEATHERED)
    add_tj_lathe(
        bm, fx, fz,
        [
            (0.46, -0.05), (0.38, 0.12), (0.32, 0.52), (0.44, 0.68),
            (0.56, 0.78), (0.50, 0.86), (0.28, 0.84), (0.16, 0.96), (0.01, 1.06),
        ],
        segs=14, mat_idx=MAT_FRIEZE,
    )
    add_tj_beam_3d(bm, (fx + 0.22, 0.62, fz), (fx + 0.64, 0.52, fz), 0.045, 0.045, MAT_BRONZE)

    # 3. Four Corner Bath-Stone Benches (NW, SW, SE, and North-West of NE portal)
    _add_stone_bench(bm, -24.18, -22.25, -7.85, -7.15, seat_h=0.48)
    _add_stone_bench(bm, -24.18, -22.25,  3.55,  4.25, seat_h=0.48, with_strigil_tray=True)
    _add_stone_bench(bm, -16.45, -14.55,  3.55,  4.25, seat_h=0.48)
    _add_stone_bench(bm, -16.60, -14.60, -5.85, -5.20, seat_h=0.48)

    # 4. Circular Bath Perimeter Walls (zero overlap on shared neighbor boundaries!)
    # East wall (X = -14.34..-14.02, strictly on West side of X=-14.0 shared with Great Bath!)
    # Openings: gb_to_cb (Z=-2.0..+2.0, h=4.6) & gb_to_ss_pass (Z=-8.2..-6.4, h=3.4)
    add_tj_wall_with_openings(
        bm, "z", -14.18, CB_Z0, CB_Z1, 0.0, spring_y, 0.32,
        openings=[(-8.2, -6.4, 0.0, 3.4), (-2.0, 2.0, 0.0, 4.6)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )
    # Sculpted semicircular arch voissoirs crowning the grand East portal (Z=-2.0..+2.0, spring 2.60 -> crown 4.60)
    add_tj_arch_bay(bm, -14.18, 0.0, "z", span_clear=4.0, thickness=0.38, spring_y=2.60, top_y=4.85, segs=11)

    # North wall (Z = -8.38..-8.04, strictly on South side of Z=-8.4 shared with Sacred Spring Passage!)
    # Opening: ss_to_cb (X=-21.0..-17.6, h=4.0)
    add_tj_wall_with_openings(
        bm, "x", -8.21, CB_X0, CB_X1, 0.0, spring_y, 0.34,
        openings=[(-21.0, -17.6, 0.0, 4.0)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )
    add_tj_arch_bay(bm, -19.3, -8.21, "x", span_clear=3.4, thickness=0.40, spring_y=2.30, top_y=4.25, segs=9)

    # South wall (Z = +4.46..+4.78, strictly on North side of Z=+4.8 shared with South Vestibule!)
    # Opening: cb_to_vest (X=-21.2..-17.4, h=3.8)
    add_tj_wall_with_openings(
        bm, "x", 4.62, CB_X0, CB_X1, 0.0, spring_y, 0.32,
        openings=[(-21.2, -17.4, 0.0, 3.8)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )
    # Grand sculpted entablature over South portal
    add_tj_box(bm, -21.55, -17.05, 3.80, 4.18, 4.38, 4.80, MAT_FRIEZE, bevel=0.015)

    # West dividing wall (shared with Oblong Bath & Room L at X = -24.6, thickness 0.56 -> -24.88..-24.32)
    # Circular Bath section (Z=-8.4..+4.8) rises to Y=6.80; Room L SE continuation (Z=+4.8..+5.4) stops cleanly at Y=5.60!
    # Opening: cb_to_wtep (Z=+0.8..+2.8, h=3.0)
    add_tj_wall_with_openings(
        bm, "z", CB_X0, CB_Z0, CB_Z1, 0.0, spring_y, 0.56,
        openings=[(0.8, 2.8, 0.0, 3.0)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )
    add_tj_box(bm, CB_X0 - 0.28, CB_X0 + 0.28, 0.0, 5.60, CB_Z1, W_TEP_Z1, MAT_LIMESTONE)

    # 5. Red opus signinum dado, carved wall niches, engaged pilasters & dentilled interior cornices
    _add_interior_dado_and_rail(bm, "z", -14.34, CB_Z0 + 0.36, CB_Z1 - 0.36, -1.0, y_dado=2.35, openings=[(-8.3, -6.3), (-2.2, 2.2)])
    _add_interior_dado_and_rail(bm, "z", -24.32, CB_Z0 + 0.36, CB_Z1 - 0.36, +1.0, y_dado=2.35, openings=[(0.6, 3.0)])
    _add_interior_dado_and_rail(bm, "x", -8.04, CB_X0 + 0.30, CB_X1 - 0.36, +1.0, y_dado=2.35, openings=[(-21.2, -17.4)])
    _add_interior_dado_and_rail(bm, "x",  4.46, CB_X0 + 0.30, CB_X1 - 0.36, -1.0, y_dado=2.35, openings=[(-21.4, -17.2)])

    # Sculpted classical aedicula wall niches (strictly clear of all 5 portals!)
    add_tj_wall_niche(bm, -24.32, 0.42, -4.60, "+x", w=1.35, h=2.70, d=0.30)
    add_tj_wall_niche(bm, -24.32, 0.42, -1.40, "+x", w=1.35, h=2.70, d=0.30)
    add_tj_wall_niche(bm, -14.34, 0.42, -4.20, "-x", w=1.35, h=2.70, d=0.30)
    add_tj_wall_niche(bm, -14.34, 0.42,  3.35, "-x", w=1.20, h=2.55, d=0.28)
    add_tj_wall_niche(bm, -22.70, 0.76, -8.04, "+z", w=1.20, h=2.45, d=0.28)
    add_tj_wall_niche(bm, -15.80, 0.76,  4.46, "-z", w=1.20, h=2.45, d=0.28)

    # Engaged fluted pilasters articulating the Circular Bath walls
    for pz in (-6.0, -3.0, 0.0, 3.8):
        if abs(pz - 1.8) > 1.25:
            _add_engaged_pilaster(bm, -24.32, pz, 0.0, 6.26, "+x", half_w=0.22, depth=0.14, flutes=2)
    for pz in (-5.6, -2.5, 2.5):
        _add_engaged_pilaster(bm, -14.34, pz, 0.0, 6.26, "-x", half_w=0.22, depth=0.14, flutes=2)
    for px in (-21.6, -17.0):
        _add_engaged_pilaster(bm, px, -8.04, 0.0, 6.26, "+z", half_w=0.22, depth=0.14, flutes=2)
        _add_engaged_pilaster(bm, px,  4.46, 0.0, 6.26, "-z", half_w=0.22, depth=0.14, flutes=2)

    # Continuous dentilled interior cornice around Circular Bath at vault springing (Y = 6.26..6.80)
    add_tj_molded_cornice(bm, "z", -24.32, CB_Z0 + 0.36, CB_Z1 - 0.36, 6.26, 0.54, proj_dir=+1, depth=0.36, with_dentils=True, dentil_spacing=0.52)
    add_tj_molded_cornice(bm, "z", -14.34, CB_Z0 + 0.36, CB_Z1 - 0.36, 6.26, 0.54, proj_dir=-1, depth=0.36, with_dentils=True, dentil_spacing=0.52)
    add_tj_molded_cornice(bm, "x", -8.04, CB_X0 + 0.28, CB_X1 - 0.34, 6.26, 0.54, proj_dir=+1, depth=0.34, with_dentils=True, dentil_spacing=0.52)
    add_tj_molded_cornice(bm, "x",  4.46, CB_X0 + 0.28, CB_X1 - 0.34, 6.26, 0.54, proj_dir=-1, depth=0.34, with_dentils=True, dentil_spacing=0.52)

    # 6. Iconic Exposed Pale-Plaster N-S Barrel Vault + Terracotta Ridge Spine + Twin Diocletian Windows!
    add_tj_exposed_barrel_vault(
        bm,
        axis="z",
        length0=CB_Z0,
        length1=CB_Z1,
        center_perp=CB_POOL_CX,
        spring_y=spring_y,
        inner_r=5.0,
        thickness=0.32,
        segs=22,
        bays=4,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=("both",),
        mullions=5,
    )


# ==============================================================================
# CHAMBER 2: NW OBLONG HOT IMMERSION BATH & BOILER CHAMBER
#            X[-32.6..-24.6], Z[-8.4..-1.4] + Boiler/Plunge Bay Z[-11.0..-8.4]
# ==============================================================================

def _build_oblong_bath_and_boiler(bm):
    spring_y = 5.60
    pool_y = -1.05
    # Apsidal-ended Oblong Bath: X[-31.2..-25.8], Z[-6.8..-2.8] -> R=2.0, centers (-29.2, -4.8) & (-27.8, -4.8)
    xw_c, xe_c, p_cz, p_r = -29.2, -27.8, -4.8, 2.0

    # 1. Watertight flagstone floor with smooth stadium cutout
    _add_stadium_cutout_floor(bm, xw_c, xe_c, p_cz, p_r + 0.02, OBLONG_X0, OBLONG_X1, OBLONG_Z0, OBLONG_Z1, -0.35, 0.0, MAT_FLAGSTONE)

    # 2. Apsidal-ended Oblong Hot Bath basin (floor Y=-1.05) + Mendip lead floor + stone coping + curved steps + bronze spout
    lead_pts = _stadium_pts(xw_c, xe_c, p_cz, p_r + 0.22, segs_end=14)
    add_tj_quad_prism(bm, lead_pts, pool_y - 0.25, pool_y, MAT_LEAD)
    # Raised lead sheet weld seams on basin floor
    for sx in (-29.6, -28.5, -27.4):
        add_tj_box(bm, sx - 0.02, sx + 0.02, pool_y - 0.005, pool_y + 0.02, p_cz - p_r + 0.25, p_cz + p_r - 0.25, MAT_LEAD)
    _add_bronze_floor_drain(bm, -28.5, p_cz, pool_y, r_ring=0.34)

    # Stadium basin walls & overhanging molded Bath-stone coping curb
    _add_stadium_ring(bm, xw_c, xe_c, p_cz, p_r, p_r + 0.30, pool_y, 0.0, segs_end=14, mat_idx=MAT_WEATHERED)
    _add_stadium_ring(bm, xw_c, xe_c, p_cz, p_r - 0.01, p_r + 0.32, 0.0, 0.08, segs_end=14, mat_idx=MAT_WEATHERED)
    _add_stadium_ring(bm, xw_c, xe_c, p_cz, p_r - 0.04, p_r + 0.29, 0.08, 0.16, segs_end=14, mat_idx=MAT_LIMESTONE)

    # 4 Curved Bath-stone entry steps descending inside the East apse (centered at xe_c=-27.8, p_cz=-4.8)
    for s in range(4):
        sr_out = p_r - s * 0.24
        sr_in = sr_out - 0.24
        sy_top = -(s + 1) * (abs(pool_y) / 4.4)
        add_tj_annular_ring(bm, xe_c, p_cz, pool_y, sy_top - 0.04, sr_in, sr_out, 12, -1.10, 1.10, MAT_WEATHERED)
        add_tj_annular_ring(bm, xe_c, p_cz, sy_top - 0.04, sy_top, sr_in - 0.022, sr_out + 0.01, 12, -1.12, 1.12, MAT_LIMESTONE)

    # Hot water bronze spout & carved fountain plinth on West apse curb (X=-31.55, Z=-4.8)
    add_tj_box(bm, -31.88, -31.46, 0.0, 0.18, p_cz - 0.42, p_cz + 0.42, MAT_WEATHERED)
    add_tj_box(bm, -31.82, -31.48, 0.18, 0.92, p_cz - 0.36, p_cz + 0.36, MAT_LIMESTONE, bevel=0.012)
    add_tj_box(bm, -31.88, -31.42, 0.92, 1.06, p_cz - 0.44, p_cz + 0.44, MAT_FRIEZE)
    add_tj_beam_3d(bm, (-31.50, 0.64, p_cz), (-31.02, 0.52, p_cz), 0.042, 0.042, MAT_BRONZE)
    # Cast-bronze hot feed pipe running from northern Boiler chamber into the spout plinth
    add_tj_beam_3d(bm, (-31.65, 0.55, -8.35), (-31.65, 0.55, p_cz), 0.065, 0.065, MAT_BRONZE)

    # 3. Oblong Bath Walls
    # North wall (Z = -8.4, thickness 0.52) with two portals into the northern Boiler & Small Plunge Bay:
    #   - Small North Plunge alcove opening: X = -28.2..-26.4, Y = 0..2.8
    #   - Boiler inspection service archway: X = -31.8..-30.4, Y = 0..2.4
    add_tj_wall_with_openings(
        bm, "x", OBLONG_Z0, OBLONG_X0, OBLONG_X1, 0.0, spring_y, 0.52,
        openings=[(-31.8, -30.4, 0.0, 2.4), (-28.2, -26.4, 0.0, 2.8)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )
    add_tj_arch_bay(bm, -27.3, OBLONG_Z0, "x", span_clear=1.8, thickness=0.56, spring_y=2.0, top_y=3.05, segs=7)

    # South dividing wall shared with Room L (Z = -1.4, thickness 0.52)
    # Exact portal wtep_to_oblong: X = -29.6..-27.4, Y = 0..3.2
    add_tj_wall_with_openings(
        bm, "x", OBLONG_Z1, OBLONG_X0, OBLONG_X1, 0.0, spring_y, 0.52,
        openings=[(-29.6, -27.4, 0.0, 3.2)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )

    # West wall (X = -32.6, Z = -8.4..-1.4, thickness 0.52) — continuous down to Room L below
    add_tj_wall_with_openings(
        bm, "z", OBLONG_X0, OBLONG_Z0, OBLONG_Z1, 0.0, spring_y, 0.52,
        openings=[],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )

    # Interior opus signinum dado, wall niche & dentilled cornice
    _add_interior_dado_and_rail(bm, "z", -24.88, OBLONG_Z0 + 0.28, OBLONG_Z1 - 0.28, -1.0, y_dado=2.20)
    _add_interior_dado_and_rail(bm, "z", -32.34, OBLONG_Z0 + 0.28, OBLONG_Z1 - 0.28, +1.0, y_dado=2.20)
    _add_interior_dado_and_rail(bm, "x", -8.14, OBLONG_X0 + 0.28, OBLONG_X1 - 0.28, +1.0, y_dado=2.20, openings=[(-31.9, -30.3), (-28.3, -26.3)])
    _add_interior_dado_and_rail(bm, "x", -1.66, OBLONG_X0 + 0.28, OBLONG_X1 - 0.28, -1.0, y_dado=2.20, openings=[(-29.8, -27.2)])

    add_tj_wall_niche(bm, -24.88, 0.42, p_cz, "-x", w=1.25, h=2.55, d=0.28)
    for px in (-30.2, -26.8):
        _add_engaged_pilaster(bm, px, -1.66, 0.0, 5.10, "-z", half_w=0.20, depth=0.12, flutes=2)
    add_tj_molded_cornice(bm, "x", -8.14, OBLONG_X0 + 0.28, OBLONG_X1 - 0.28, 5.10, 0.50, proj_dir=+1, depth=0.32, with_dentils=True, dentil_spacing=0.50)
    add_tj_molded_cornice(bm, "x", -1.66, OBLONG_X0 + 0.28, OBLONG_X1 - 0.28, 5.10, 0.50, proj_dir=-1, depth=0.32, with_dentils=True, dentil_spacing=0.50)

    # 4. Exposed Pale-Plaster E-W Barrel Vault (springing Y=5.6, inner_r=3.3, terracotta ridge spine & West Diocletian window!)
    add_tj_exposed_barrel_vault(
        bm,
        axis="x",
        length0=OBLONG_X0,
        length1=OBLONG_X1,
        center_perp=-4.90,
        spring_y=spring_y,
        inner_r=3.30,
        thickness=0.28,
        segs=20,
        bays=3,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=("start",),
        mullions=5,
    )
    # Solid pale-plaster closure lunette at East end where vault abuts Circular Bath West wall
    add_tj_diocletian_end_gable(bm, "x", OBLONG_X1 - 0.24, -4.90, spring_y, 3.30, solid_tympanum=True)

    # 5. Projecting Northern Boiler & Small Plunge Bay (Z = -11.0..-8.4, X = -32.6..-25.2)
    # Floor slabs around small plunge (plunge X=-28.3..-26.3, Z=-10.5..-8.8, floor Y=-0.95)
    add_tj_box(bm, -32.60, -28.30, -0.35, 0.0, BOILER_Z0, BOILER_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, -26.30, -25.20, -0.35, 0.0, BOILER_Z0, BOILER_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, -28.30, -26.30, -0.35, 0.0, -8.80, BOILER_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, -28.30, -26.30, -0.35, 0.0, BOILER_Z0, -10.50, MAT_FLAGSTONE)

    # Small North Plunge basin (BATH on Knowles Plate I)
    add_tj_box(bm, -28.45, -26.15, -1.20, -0.95, -10.65, -8.65, MAT_LEAD)
    for (cx0, cx1, cz0, cz1) in [
        (-28.45, -26.15, -10.68, -10.48),
        (-28.45, -26.15, -8.82, -8.62),
        (-28.48, -28.28, -10.48, -8.82),
        (-26.32, -26.12, -10.48, -8.82),
    ]:
        add_tj_box(bm, cx0, cx1, -0.95, 0.08, cz0, cz1, MAT_WEATHERED)
        add_tj_box(bm, cx0 - 0.015, cx1 + 0.015, 0.08, 0.14, cz0 - 0.015, cz1 + 0.015, MAT_LIMESTONE)
    # Two stone entry steps on South rim of small plunge
    for s in range(2):
        sy = -(s + 1) * 0.34
        sz0 = -8.82 - (s + 1) * 0.28
        sz1 = -8.82 - s * 0.28
        add_tj_box(bm, -28.15, -26.45, -0.95, sy - 0.04, sz0, sz1, MAT_WEATHERED)
        add_tj_box(bm, -28.15, -26.45, sy - 0.04, sy, sz0 - 0.015, sz1 + 0.01, MAT_LIMESTONE)

    # Exterior enclosing masonry walls of Boiler & Small Plunge bay (cleanly tucked beneath sloped lean-to roof!)
    bay_x0, bay_x1 = -32.60, -25.40
    # Full-width North exterior wall spanning outer corners cleanly (zero corner gap!)
    add_tj_box(bm, bay_x0 - 0.24, bay_x1 + 0.24, 0.0, 3.74, BOILER_Z0 - 0.24, BOILER_Z0 + 0.24, MAT_LIMESTONE)
    add_tj_box(bm, bay_x0 - 0.28, bay_x1 + 0.28, 0.0, 0.44, BOILER_Z0 - 0.28, BOILER_Z0 + 0.28, MAT_WEATHERED)
    # West & East side walls up to low eave height (3.74) + watertight sloped triangular cheek wedges matching roof pitch!
    for wx in (bay_x0, bay_x1):
        add_tj_box(bm, wx - 0.24, wx + 0.24, 0.0, 3.74, BOILER_Z0 + 0.24, BOILER_Z1, MAT_LIMESTONE)
        bm_w = bmesh.new()
        v0 = bm_w.verts.new(tj(wx - 0.24, 3.72, BOILER_Z0))
        v1 = bm_w.verts.new(tj(wx - 0.24, 3.72, BOILER_Z1))
        v2 = bm_w.verts.new(tj(wx - 0.24, 5.02, BOILER_Z1))
        u0 = bm_w.verts.new(tj(wx + 0.24, 3.72, BOILER_Z0))
        u1 = bm_w.verts.new(tj(wx + 0.24, 3.72, BOILER_Z1))
        u2 = bm_w.verts.new(tj(wx + 0.24, 5.02, BOILER_Z1))
        for q in [(v0, v1, v2), (u2, u1, u0), (v0, u0, u1, v1), (v1, u1, u2, v2), (v2, u2, u0, v0)]:
            bm_w.faces.new(q)
        merge_bm(bm, bm_w, MAT_LIMESTONE)
    # Dividing brick partition between Boiler (West) and Small Plunge (East) kept cleanly below roof deck (Y=3.70)
    add_tj_box(bm, -28.95, -28.55, 0.0, 3.70, BOILER_Z0 + 0.20, BOILER_Z1 - 0.22, MAT_SOOT_BRICK)

    # Cast-Bronze Cylindrical Roman Boiler Tank ("BOILER 6'3" W" = 1.90m diameter!)
    bx, bz = -30.55, -9.70
    # Circular soot-brick firebox hearth plinth beneath boiler
    add_tj_cyl(bm, bx, 0.0, 0.85, bz, 1.06, 1.02, 20, MAT_SOOT_BRICK)
    add_tj_annular_ring(bm, bx, bz, 0.85, 0.96, 0.92, 1.08, 20, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    # Glowing firebox stoke opening on West/North side
    add_tj_box(bm, bx - 1.12, bx - 0.72, 0.08, 0.56, bz - 0.28, bz + 0.28, MAT_SINTER)
    # Heavy cast-bronze cylindrical boiler tank (r = 0.92m -> D = 1.84m ~ 6'3")
    add_tj_cyl(bm, bx, 0.92, 2.38, bz, 0.92, 0.92, 22, MAT_BRONZE)
    # Riveted reinforcement bronze hoop bands + domed boiler cap + central pressure finial
    for hy in (1.15, 1.65, 2.18):
        add_tj_annular_ring(bm, bx, bz, hy - 0.045, hy + 0.045, 0.91, 0.96, 22, 0.0, 2.0 * math.pi, MAT_GOLD)
    add_tj_lathe(
        bm, bx, bz,
        [(0.94, 2.38), (0.86, 2.54), (0.64, 2.70), (0.34, 2.80), (0.14, 2.86), (0.16, 2.98), (0.02, 3.04)],
        segs=20, mat_idx=MAT_BRONZE,
    )
    # Heavy bronze hot-water manifold connecting boiler to Oblong Bath spout
    add_tj_beam_3d(bm, (bx - 0.55, 1.25, bz + 0.72), (-31.65, 0.55, -8.35), 0.075, 0.075, MAT_BRONZE)
    add_tj_beam_3d(bm, (bx + 0.65, 1.40, bz + 0.55), (-28.30, 1.15, -9.20), 0.060, 0.060, MAT_BRONZE)

    # Vertical Roman Brick Boiler Flue Chimney rising at NW corner of Boiler chamber
    ch_x, ch_z = -32.20, -10.55
    add_tj_box(bm, ch_x - 0.56, ch_x + 0.56, 0.0, 5.20, ch_z - 0.56, ch_z + 0.56, MAT_SOOT_BRICK)
    add_tj_box(bm, ch_x - 0.46, ch_x + 0.46, 5.20, 7.10, ch_z - 0.46, ch_z + 0.46, MAT_SOOT_BRICK)
    _add_chimney_cowl(bm, ch_x, ch_z, 7.10, 0.46, 0.46)

    # Terracotta-tiled lean-to roof covering Boiler & Small Plunge Bay (sloping North)
    add_tj_tiled_roof_slope(
        bm, bay_x0 - 0.34, bay_x1 + 0.34, BOILER_Z0 - 0.45, BOILER_Z1 + 0.05,
        y0=3.95, y1=5.25, slope_axis="z", thickness=0.22, imbrex_spacing=0.58,
        with_rafters=True, rafter_spacing=1.20, with_eaves=True, with_ridge=False,
    )


# ==============================================================================
# CHAMBER 3: ROOM L — MEN'S WEST TEPIDARIUM — X[-32.6..-24.6], Z[-1.4..+5.4]
# ==============================================================================

def _build_west_tepidarium_L(bm):
    spring_y = 5.60

    # 1. Warm flagstone floor over hypocaust (Y = -0.35..0.0) + clean inlaid border band
    add_tj_box(bm, W_TEP_X0, W_TEP_X1, -0.35, 0.0, W_TEP_Z0, W_TEP_Z1, MAT_FLAGSTONE)
    # Subtle raised floor hearth stone border (non-blocking 1cm decorative border)
    for (fx0, fx1, fz0, fz1) in [
        (-31.2, -26.0, -0.35, -0.15),
        (-31.2, -26.0,  4.15,  4.35),
        (-31.2, -31.0, -0.15,  4.15),
        (-26.2, -26.0, -0.15,  4.15),
    ]:
        add_tj_box(bm, fx0, fx1, -0.005, 0.012, fz0, fz1, MAT_WEATHERED)

    # 2. Room L South & West Walls (North wall Z=-1.4 built by Oblong Bath; East wall X=-24.6 built by Circular Bath!)
    # South wall shared with Circular Laconicum M (Z = +5.4, thickness 0.52)
    # Exact portal wtep_to_lac: X = -30.0..-28.0, Y = 0..3.0
    add_tj_wall_with_openings(
        bm, "x", W_TEP_Z1, W_TEP_X0, W_TEP_X1, 0.0, spring_y, 0.52,
        openings=[(-30.0, -28.0, 0.0, 3.0)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )

    # West dividing wall shared with Ante Room N (X = -32.6, Z = -1.4..+5.4, thickness 0.52)
    # Exact portal wtep_to_ante: Z = +0.4..+2.4, Y = 0..3.0
    add_tj_wall_with_openings(
        bm, "z", W_TEP_X0, W_TEP_Z0, W_TEP_Z1, 0.0, spring_y, 0.52,
        openings=[(0.4, 2.4, 0.0, 3.0)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )

    # 3. Red opus signinum dado, chair rail & dentilled interior cornices
    _add_interior_dado_and_rail(bm, "z", -24.88, W_TEP_Z0 + 0.28, W_TEP_Z1 - 0.28, -1.0, y_dado=2.20, openings=[(0.6, 3.0)])
    _add_interior_dado_and_rail(bm, "z", -32.34, W_TEP_Z0 + 0.28, W_TEP_Z1 - 0.28, +1.0, y_dado=2.20, openings=[(0.2, 2.6)])
    _add_interior_dado_and_rail(bm, "x", -1.14,  W_TEP_X0 + 0.28, W_TEP_X1 - 0.28, +1.0, y_dado=2.20, openings=[(-29.8, -27.2)])
    _add_interior_dado_and_rail(bm, "x",  5.14,  W_TEP_X0 + 0.28, W_TEP_X1 - 0.28, -1.0, y_dado=2.20, openings=[(-30.2, -27.8)])

    # 4. 3D Terracotta Wall Tubuli Box-Flue Stacks (clear of all 4 portals!)
    for tx in (-31.35, -30.55, -26.45, -25.65):
        _add_tubuli_stack(bm, -1.14, tx, axis="x", dir_sign=+1.0, y_bot=0.22, y_top=4.35)
    for tx in (-31.35, -26.85, -25.85):
        _add_tubuli_stack(bm,  5.14, tx, axis="x", dir_sign=-1.0, y_bot=0.22, y_top=4.35)

    # 5. Marble Oil / Strigil Benches along West & North walls (strictly clear of portals & tubuli!)
    # West wall South of wtep_to_ante (Z = +3.05..+4.75)
    _add_stone_bench(bm, -32.25, -31.55, 3.05, 4.75, seat_h=0.48, with_strigil_tray=True)
    # West wall North of wtep_to_ante (Z = -0.75..+0.15)
    _add_stone_bench(bm, -32.25, -31.55, -0.75, 0.15, seat_h=0.48)
    # North wall East of wtep_to_oblong (X = -27.0..-25.3, stepped slightly forward of tubuli)
    _add_stone_bench(bm, -27.05, -25.25, -0.88, -0.22, seat_h=0.48, with_strigil_tray=True)
    # Wall niche on East wall North of cb_to_wtep
    add_tj_wall_niche(bm, -24.88, 0.42, -0.25, "-x", w=1.10, h=2.40, d=0.26)

    # Engaged pilasters & dentilled cornice at springing (Y = 5.10..5.60)
    for px in (-30.15, -27.25):
        _add_engaged_pilaster(bm, px, -1.14, 0.0, 5.10, "+z", half_w=0.20, depth=0.12, flutes=2)
    for px in (-30.45, -27.55):
        _add_engaged_pilaster(bm, px,  5.14, 0.0, 5.10, "-z", half_w=0.20, depth=0.12, flutes=2)
    add_tj_molded_cornice(bm, "x", -1.14, W_TEP_X0 + 0.28, W_TEP_X1 - 0.28, 5.10, 0.50, proj_dir=+1, depth=0.32, with_dentils=True, dentil_spacing=0.50)
    add_tj_molded_cornice(bm, "x",  5.14, W_TEP_X0 + 0.28, W_TEP_X1 - 0.28, 5.10, 0.50, proj_dir=-1, depth=0.32, with_dentils=True, dentil_spacing=0.50)

    # 6. Parallel Exposed Pale-Plaster E-W Barrel Vault (springing Y=5.6, inner_r=3.2, terracotta ridge & West Diocletian window!)
    add_tj_exposed_barrel_vault(
        bm,
        axis="x",
        length0=W_TEP_X0,
        length1=W_TEP_X1,
        center_perp=2.00,
        spring_y=spring_y,
        inner_r=3.20,
        thickness=0.28,
        segs=20,
        bays=3,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=("start",),
        mullions=5,
    )
    # Solid pale-plaster closure lunette at East end abutting Circular Bath
    add_tj_diocletian_end_gable(bm, "x", W_TEP_X1 - 0.24, 2.00, spring_y, 3.20, solid_tympanum=True)


# ==============================================================================
# CHAMBER 4: ROOM M — CIRCULAR DOMED LACONICUM (SW DRY SAUNA)
#            cx=-29.0, cz=+8.8, R=2.85, outer jacket X[-32.6..-25.4], Z[+5.4..+12.2]
#            + Preserved Roman Doorway porch X[-25.4..-24.6], Z[+6.4..+8.4]
# ==============================================================================

def _build_circular_laconicum_M(bm):
    cx, cz, r = LAC_CX, LAC_CZ, LAC_R  # -29.0, 8.8, 2.85
    spring_y = 4.60

    # 1. Seamless Flagstone Floor spanning Laconicum & Preserved Roman Doorway porch (X[-32.6..-24.6], Z[+5.4..+12.2])
    add_tj_box(bm, LAC_X0, -24.60, -0.35, 0.0, LAC_Z0, LAC_Z1, MAT_FLAGSTONE)
    # Concentric inlaid stone rings centered in rotunda
    add_tj_annular_ring(bm, cx, cz, -0.004, 0.012, 0.84, 1.02, 24, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    add_tj_annular_ring(bm, cx, cz, -0.004, 0.012, 2.05, 2.18, 24, 0.0, 2.0 * math.pi, MAT_FRIEZE)

    # 2. Inner Circular Drum (R=2.85..3.15) with exact 3 portal cutouts (Y = 0..3.0):
    #    - West portal  (Z=7.8..9.8):  cut gap [2.75 .. 3.53] rad
    #    - North portal (X=-30..-28):  cut gap [4.32 .. 5.08] rad
    #    - East portal  (Z=6.4..8.4):  cut gap [5.27 .. 6.17] rad  (i.e. -1.01 .. -0.11 rad)
    solid_arcs = [
        (-0.11, 2.75, 22),  # Sweeping South 162-deg semicircle
        (3.53,  4.32,  8),  # NW arc
        (5.08,  5.27,  3),  # NE pier between North & East portals
    ]
    for (a0, a1, nseg) in solid_arcs:
        add_tj_annular_ring(bm, cx, cz, 0.0,  0.44, r, r + 0.30, nseg, a0, a1, MAT_WEATHERED)
        add_tj_annular_ring(bm, cx, cz, 0.44, 2.22, r, r + 0.30, nseg, a0, a1, MAT_OPUS_RED)
        add_tj_annular_ring(bm, cx, cz, 2.22, 2.35, r - 0.045, r + 0.30, nseg, a0, a1, MAT_FRIEZE)
        add_tj_annular_ring(bm, cx, cz, 2.35, 3.00, r, r + 0.30, nseg, a0, a1, MAT_LIMESTONE)

    # Full unbroken 360-deg upper drum above doorway lintels (Y = 3.00..4.60)
    add_tj_annular_ring(bm, cx, cz, 3.00, spring_y, r, r + 0.34, 28, 0.0, 2.0 * math.pi, MAT_LIMESTONE)

    # Engaged fluted pilasters around the circular drum on solid arcs
    pil_angles = [0.22, 0.78, 1.32, 1.88, 2.42, 3.92]
    for pa in pil_angles:
        add_tj_annular_ring(bm, cx, cz, 0.0,  0.46, r - 0.13, r + 0.02, 1, pa - 0.065, pa + 0.065, MAT_WEATHERED)
        add_tj_annular_ring(bm, cx, cz, 0.46, 3.84, r - 0.09, r + 0.02, 1, pa - 0.054, pa + 0.054, MAT_LIMESTONE)
        # Fluting arrises
        add_tj_annular_ring(bm, cx, cz, 0.50, 3.80, r - 0.118, r - 0.088, 1, pa - 0.054, pa - 0.032, MAT_LIMESTONE)
        add_tj_annular_ring(bm, cx, cz, 0.50, 3.80, r - 0.118, r - 0.088, 1, pa + 0.032, pa + 0.054, MAT_LIMESTONE)
        add_tj_annular_ring(bm, cx, cz, 3.84, 4.06, r - 0.13, r + 0.02, 1, pa - 0.068, pa + 0.068, MAT_FRIEZE)
        add_tj_annular_ring(bm, cx, cz, 4.06, 4.18, r - 0.16, r + 0.02, 1, pa - 0.078, pa + 0.078, MAT_FRIEZE)

    # Continuous circular interior cornice with 3D dentils at dome springing (Y = 4.18..4.60)
    add_tj_annular_ring(bm, cx, cz, 4.18, 4.28, r - 0.10, r + 0.04, 28, 0.0, 2.0 * math.pi, MAT_FRIEZE)
    add_tj_annular_ring(bm, cx, cz, 4.28, 4.38, r - 0.08, r + 0.04, 28, 0.0, 2.0 * math.pi, MAT_LIMESTONE)
    for i in range(24):
        da = 2.0 * math.pi * ((i + 0.5) / 24.0)
        add_tj_annular_ring(bm, cx, cz, 4.29, 4.38, r - 0.17, r - 0.07, 1, da - 0.045, da + 0.045, MAT_FRIEZE)
    add_tj_annular_ring(bm, cx, cz, 4.38, 4.52, r - 0.22, r + 0.04, 28, 0.0, 2.0 * math.pi, MAT_LIMESTONE)
    add_tj_annular_ring(bm, cx, cz, 4.52, spring_y, r - 0.24, r + 0.04, 28, 0.0, 2.0 * math.pi, MAT_FRIEZE)

    # 3. Curved Bath-Stone Sweating Bench around perimeter (strictly clear of all 3 portals!)
    for (ba0, ba1, n_legs) in [(0.04, 2.60, 6), (3.64, 4.22, 2)]:
        add_tj_annular_ring(bm, cx, cz, 0.42, 0.52, r - 0.58, r - 0.01, 18 if n_legs > 2 else 6, ba0, ba1, MAT_LIMESTONE)
        add_tj_annular_ring(bm, cx, cz, 0.37, 0.42, r - 0.53, r - 0.01, 18 if n_legs > 2 else 6, ba0 + 0.01, ba1 - 0.01, MAT_FRIEZE)
        add_tj_annular_ring(bm, cx, cz, 0.0,  0.10, r - 0.48, r - 0.01, 18 if n_legs > 2 else 6, ba0 + 0.02, ba1 - 0.02, MAT_WEATHERED)
        for i in range(n_legs):
            la = ba0 + 0.08 + (ba1 - ba0 - 0.16) * (i / max(1, n_legs - 1))
            add_tj_annular_ring(bm, cx, cz, 0.10, 0.24, r - 0.54, r - 0.04, 1, la - 0.048, la + 0.048, MAT_WEATHERED)
            add_tj_annular_ring(bm, cx, cz, 0.24, 0.42, r - 0.48, r - 0.04, 1, la - 0.040, la + 0.040, MAT_FRIEZE)

    # 4. Central Glowing Bronze Brazier Pedestal at (cx=-29.0, cz=+8.8)
    # Stepped octagonal Bath-stone plinth + fluted pedestal + tripod bronze brazier bowl + glowing charcoal bed
    add_tj_cyl(bm, cx, 0.0, 0.14, cz, 0.72, 0.68, 8, MAT_WEATHERED)
    add_tj_cyl(bm, cx, 0.14, 0.26, cz, 0.58, 0.54, 8, MAT_LIMESTONE)
    add_tj_lathe(
        bm, cx, cz,
        [(0.42, 0.26), (0.32, 0.38), (0.28, 0.78), (0.38, 0.88), (0.46, 0.96)],
        segs=14, mat_idx=MAT_FRIEZE,
    )
    # Hammered Antique Bronze brazier dish + 4 sculpted bronze tripod scroll feet + glowing ember mound
    add_tj_lathe(
        bm, cx, cz,
        [(0.34, 0.96), (0.58, 1.06), (0.64, 1.24), (0.56, 1.26), (0.50, 1.12), (0.01, 1.10)],
        segs=18, mat_idx=MAT_BRONZE,
    )
    for k in range(4):
        ka = math.radians(45.0 + k * 90.0)
        add_tj_beam_3d(
            bm,
            (cx + 0.42 * math.cos(ka), 0.88, cz + 0.42 * math.sin(ka)),
            (cx + 0.60 * math.cos(ka), 1.18, cz + 0.60 * math.sin(ka)),
            0.035, 0.035, MAT_BRONZE,
        )
    # Glowing coal/ember crown inside the brazier
    add_tj_lathe(
        bm, cx, cz,
        [(0.48, 1.12), (0.44, 1.22), (0.30, 1.30), (0.14, 1.35), (0.01, 1.37)],
        segs=12, mat_idx=MAT_SINTER,
    )
    add_tj_lathe(
        bm, cx, cz,
        [(0.22, 1.26), (0.14, 1.33), (0.01, 1.39)],
        segs=10, mat_idx=MAT_GOLD,
    )

    # 5. Outer Square Masonry Jacket (X[-32.6..-25.4], Z[+5.4..+12.2]) & Preserved Roman Doorway Porch (X[-25.4..-24.6])
    # (North wall Z=+5.4 built by Room L; West wall X=-32.6 built by Caldarium O/P!)
    # South exterior wall (Z = +12.2, X = -32.6..-24.6, Y = 0..4.65)
    add_tj_wall_with_openings(
        bm, "x", LAC_Z1, LAC_X0, -24.60, 0.0, 4.65, 0.56,
        openings=[], mat_idx=MAT_LIMESTONE, dado_h=0.48, dado_mat=MAT_WEATHERED,
    )
    # Exterior pilasters & eaves cornice along South facade
    for px in (-31.6, -29.0, -26.4):
        add_tj_box(bm, px - 0.22, px + 0.22, 0.45, 4.35, LAC_Z1 + 0.24, LAC_Z1 + 0.36, MAT_WEATHERED)
    add_tj_molded_cornice(bm, "x", LAC_Z1 + 0.28, LAC_X0, -24.60, 4.24, 0.42, proj_dir=+1, depth=0.28, with_dentils=True, dentil_spacing=0.56)

    # East jacket wall at X = -25.4 (Z = +5.4..+12.2, opening Z = +6.4..+8.4, Y = 0..3.0)
    add_tj_wall_with_openings(
        bm, "z", LAC_X1, LAC_Z0, LAC_Z1, 0.0, 4.65, 0.52,
        openings=[(6.4, 8.4, 0.0, 3.0)],
        mat_idx=MAT_LIMESTONE, dado_h=0.42, dado_mat=MAT_WEATHERED,
    )

    # PRESERVED ROMAN DOORWAY (X = -25.4..-24.6, Z = +6.4..+8.4, Y = 0..3.0) with thick monolithic Bath-stone jambs & lintel!
    # Enclosing porch cheeks on North (Z = +5.4..+6.4) & South (Z = +8.4..+12.2) strictly on West side of X=-24.6
    add_tj_box(bm, -25.40, -24.62, 0.0, 4.65, LAC_Z0, 6.38, MAT_LIMESTONE)
    add_tj_box(bm, -25.40, -24.62, 0.0, 4.65, 8.42, LAC_Z1, MAT_LIMESTONE)
    add_tj_box(bm, -25.40, -24.62, 3.48, 4.65, 6.38, 8.42, MAT_LIMESTONE)
    # Thick monolithic Bath-stone jamb blocks lining the full 0.85m doorway depth (proud on Vestibule side!)
    for jz0, jz1 in [(6.20, 6.42), (8.38, 8.60)]:
        add_tj_box(bm, -25.48, -24.55, 0.0,  1.48, jz0, jz1, MAT_WEATHERED, bevel=0.020)
        add_tj_box(bm, -25.48, -24.55, 1.48, 3.02, jz0, jz1, MAT_LIMESTONE, bevel=0.020)
    # Massive monolithic carved Bath-stone lintel slab spanning the Preserved Roman Doorway!
    add_tj_box(bm, -25.54, -24.52, 3.00, 3.54, 6.10, 8.70, MAT_FRIEZE, bevel=0.028)
    # Worn Roman limestone threshold slab at floor level
    add_tj_box(bm, -25.48, -24.56, -0.02, 0.025, 6.38, 8.42, MAT_WEATHERED, bevel=0.008)

    # 6. Clean Doorway Reveal Tunnels connecting Square Jacket to Circular Drum (zero interior clipping!)
    # North tunnel (X=-30.0..-28.0, Z=5.55..6.15)
    add_tj_box(bm, -30.26, -30.00, 0.0, 3.05, 5.55, 6.18, MAT_LIMESTONE)
    add_tj_box(bm, -28.00, -27.74, 0.0, 3.05, 5.55, 6.18, MAT_LIMESTONE)
    add_tj_box(bm, -30.26, -27.74, 3.00, 3.28, 5.55, 6.12, MAT_FRIEZE)
    # West tunnel (Z=7.8..9.8, X=-32.45..-31.68)
    add_tj_box(bm, -32.45, -31.65, 0.0, 3.05, 7.54, 7.80, MAT_LIMESTONE)
    add_tj_box(bm, -32.45, -31.65, 0.0, 3.05, 9.80, 10.06, MAT_LIMESTONE)
    add_tj_box(bm, -32.45, -31.68, 3.00, 3.28, 7.54, 10.06, MAT_FRIEZE)
    # East tunnel (Z=6.4..8.4, trapezoid strictly outside R=2.85!)
    add_tj_box(bm, -27.44, -25.40, 0.0, 3.05, 6.16, 6.40, MAT_LIMESTONE)
    add_tj_box(bm, -26.16, -25.40, 0.0, 3.05, 8.40, 8.64, MAT_LIMESTONE)
    east_ceil_pts = [(-27.42, 6.36), (-25.40, 6.36), (-25.40, 8.44), (-26.14, 8.44)]
    add_tj_quad_prism(bm, east_ceil_pts, 3.00, 3.28, MAT_FRIEZE)

    # 7. Smooth Pale-Plaster Hemispherical Dome (springing Y=4.6, inner_r=2.85, central 0.72m daylight oculus!)
    add_tj_exposed_dome(
        bm,
        cx=cx,
        cz=cz,
        inner_r=r,
        y_spring=spring_y,
        thickness=0.40,
        oculus_r=0.72,
        segs=28,
        rings=12,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
    )
    # Subtle interior coffered ring bands inside the dome (exterior stays 100% smooth pale cream plaster!)
    phi_max = math.pi * 0.5 - math.asin(min(0.85, 0.72 / r))
    for p_frac in (0.35, 0.70):
        phi = phi_max * p_frac
        ry = spring_y + r * math.sin(phi)
        rr = r * math.cos(phi)
        add_tj_annular_ring(bm, cx, cz, ry - 0.045, ry + 0.045, rr - 0.07, rr + 0.03, 24, 0.0, 2.0 * math.pi, MAT_FRIEZE)

    # Carved Bath-stone & cast-bronze daylight oculus collar at top of dome
    oc_y_in = spring_y + r * math.sin(phi_max)
    oc_y_out = spring_y + (r + 0.40) * math.sin(phi_max)
    r_oc_in = r * math.cos(phi_max)
    r_oc_out = (r + 0.40) * math.cos(phi_max)
    add_tj_annular_ring(bm, cx, cz, oc_y_in - 0.04, oc_y_in + 0.08, r_oc_in - 0.03, r_oc_in + 0.04, 24, 0.0, 2.0 * math.pi, MAT_BRONZE)
    add_tj_annular_ring(bm, cx, cz, oc_y_out - 0.06, oc_y_out + 0.12, r_oc_in, r_oc_out + 0.14, 24, 0.0, 2.0 * math.pi, MAT_FRIEZE)

    # 8. Low Terracotta-Tiled Corner Apron Roofs framing the dome & covering the East Preserved Doorway porch!
    _add_circular_cutout_sloped_roof(
        bm, cx, cz,
        x0=LAC_X0 - 0.04, x1=-24.56,
        z0=LAC_Z0 + 0.02, z1=LAC_Z1 + 0.34,
        r_hole=r + 0.31,  # 3.16m -> tucks snugly into dome outer base (r=3.25) with zero clipping!
        y_in=5.22,
        y_out=4.68,
        thickness=0.22,
        segs=32,
        mat_idx=MAT_ROOF_TILE,
    )


# ==============================================================================
# CHAMBER 5: ROOMS O & P — MEN'S WEST CALDARIUM & SW FURNACE CHIMNEY
#            X[-39.6..-32.6], Z[+4.2..+12.2]
# ==============================================================================

def _build_west_caldarium_OP(bm):
    spring_y = 5.40
    pool_y = -0.95

    # 1. Warm flagstone floor over hypocaust (X[-39.6..-32.6], Z[+4.2..+12.2])
    add_tj_box(bm, W_CALD_X0, W_CALD_X1, -0.35, 0.0, W_CALD_Z0, W_CALD_Z1, MAT_FLAGSTONE)

    # 2. Caldarium Perimeter Walls
    # North dividing wall shared with Ante Room N (Z = +4.2, X = -39.6..-32.6, thickness 0.52)
    # Exact portal ante_to_wcald: X = -35.8..-33.6, Y = 0..3.0
    add_tj_wall_with_openings(
        bm, "x", W_CALD_Z0, W_CALD_X0, W_CALD_X1, 0.0, spring_y, 0.52,
        openings=[(-35.8, -33.6, 0.0, 3.0)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )

    # East dividing wall shared with Laconicum M (X = -32.6, Z = +4.2..+12.2, thickness 0.52)
    # Exact portal wcald_to_lac: Z = +7.8..+9.8, Y = 0..3.0
    add_tj_wall_with_openings(
        bm, "z", W_CALD_X1, W_CALD_Z0, W_CALD_Z1, 0.0, spring_y, 0.52,
        openings=[(7.8, 9.8, 0.0, 3.0)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )

    # South exterior wall (Z = +12.2, X = -39.6..-32.6, thickness 0.56)
    # Exact portal Staff Stair C: X = -34.8..-33.2, Y = 0..2.8
    add_tj_wall_with_openings(
        bm, "x", W_CALD_Z1, W_CALD_X0, W_CALD_X1, 0.0, spring_y, 0.56,
        openings=[(-34.8, -33.2, 0.0, 2.8)],
        mat_idx=MAT_LIMESTONE, dado_h=0.46, dado_mat=MAT_WEATHERED,
    )
    # Two small Roman ground-level hypocaust vent slits on South exterior facade (matching step_58_shot_1.png!)
    for vx in (-38.2, -36.5):
        add_tj_box(bm, vx - 0.24, vx + 0.24, 1.35, 1.85, W_CALD_Z1 + 0.16, W_CALD_Z1 + 0.30, MAT_SOOT_BRICK)
        add_tj_box(bm, vx - 0.28, vx + 0.28, 1.85, 1.98, W_CALD_Z1 + 0.16, W_CALD_Z1 + 0.33, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "x", W_CALD_Z1 + 0.28, W_CALD_X0, W_CALD_X1, 5.00, 0.40, proj_dir=+1, depth=0.28, with_dentils=True, dentil_spacing=0.56)

    # West wall (X = -39.6, Z = +4.2..+12.2, thickness 0.52) with TWO grand arched openings into Twin Apsidal Hot-Plunge Basins!
    # Basin O (North): Z = +4.9..+7.5, Basin P (South): Z = +8.9..+11.5 (height 3.10)
    add_tj_wall_with_openings(
        bm, "z", W_CALD_X0, W_CALD_Z0, W_CALD_Z1, 0.0, spring_y, 0.52,
        openings=[(4.9, 7.5, 0.0, 3.10), (8.9, 11.5, 0.0, 3.10)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )
    add_tj_arch_bay(bm, W_CALD_X0,  6.20, "z", span_clear=2.60, thickness=0.56, spring_y=2.00, top_y=3.40, segs=9)
    add_tj_arch_bay(bm, W_CALD_X0, 10.20, "z", span_clear=2.60, thickness=0.56, spring_y=2.00, top_y=3.40, segs=9)

    # 3. Twin Recessed Apsidal Hot-Plunge Basins projecting West of X=-39.6 (Room O at Z=6.2, Room P at Z=10.2!)
    for bz in (6.20, 10.20):
        apse_cx = -40.15
        apse_r = 1.28
        # Semicircular apsidal + front-rect hammered Mendip-lead basin floor (Y = -0.95)
        b_pts = [(-39.55, bz - apse_r), (-39.55, bz + apse_r)]
        for i in range(13):
            a = 0.5 * math.pi + math.pi * (i / 12.0)  # +pi/2 (South) -> +3*pi/2 (North), bulging West (-X)!
            b_pts.append((apse_cx + apse_r * math.cos(a), bz + apse_r * math.sin(a)))
        add_tj_quad_prism(bm, b_pts, pool_y - 0.24, pool_y, MAT_LEAD)
        _add_bronze_floor_drain(bm, apse_cx - 0.15, bz, pool_y, r_ring=0.26)

        # Curved apsidal outer drum wall (Y = -0.95 .. 3.52, tucked strictly under lean-to roof!) + interior opus signinum lining
        a0, a1 = 0.5 * math.pi, 1.5 * math.pi
        add_tj_annular_ring(bm, apse_cx, bz, pool_y, 0.14, apse_r, apse_r + 0.42, 14, a0, a1, MAT_WEATHERED)
        add_tj_annular_ring(bm, apse_cx, bz, 0.14, 3.52, apse_r + 0.04, apse_r + 0.42, 14, a0, a1, MAT_LIMESTONE)
        add_tj_annular_ring(bm, apse_cx, bz, 0.0,  2.20, apse_r - 0.04, apse_r + 0.06, 14, a0, a1, MAT_OPUS_RED)
        # Front cheek walls connecting apse (-40.15) to West wall (-39.6)
        for sgn in (-1.0, 1.0):
            cz0 = bz + sgn * apse_r
            cz1 = bz + sgn * (apse_r + 0.42)
            add_tj_box(bm, apse_cx, -39.55, pool_y, 3.52, min(cz0, cz1), max(cz0, cz1), MAT_LIMESTONE)
        # Front coping curb & 2 beveled stone entry steps at East entrance of plunge
        add_tj_box(bm, -39.72, -39.42, pool_y, 0.08, bz - apse_r, bz + apse_r, MAT_WEATHERED)
        add_tj_box(bm, -39.75, -39.38, 0.08, 0.16, bz - apse_r - 0.04, bz + apse_r + 0.04, MAT_LIMESTONE, bevel=0.012)
        for s in range(2):
            sy = -(s + 1) * 0.34
            sx0 = -39.72 - (s + 1) * 0.28
            sx1 = -39.72 - s * 0.28
            add_tj_box(bm, sx0, sx1, pool_y, sy - 0.04, bz - 0.92, bz + 0.92, MAT_WEATHERED)
            add_tj_box(bm, sx0 - 0.02, sx1 + 0.01, sy - 0.04, sy, bz - 0.94, bz + 0.94, MAT_LIMESTONE)
        # Bronze hot-water spout at back center of apsidal plunge
        add_tj_box(bm, apse_cx - apse_r - 0.04, apse_cx - apse_r + 0.18, 0.14, 0.50, bz - 0.22, bz + 0.22, MAT_FRIEZE)
        add_tj_beam_3d(bm, (apse_cx - apse_r + 0.12, 0.34, bz), (apse_cx - apse_r + 0.48, 0.24, bz), 0.036, 0.036, MAT_BRONZE)

    # Continuous terracotta-tiled lean-to roof covering both West apsidal hot-plunge basins (matching step_58_shot_1.png!)
    add_tj_box(bm, -41.78, -39.65, 0.0, 3.56, 4.45, 4.88, MAT_LIMESTONE)
    add_tj_box(bm, -41.78, -39.65, 0.0, 3.56, 7.52, 8.88, MAT_LIMESTONE)
    add_tj_box(bm, -41.78, -39.65, 0.0, 3.56, 11.52, 12.15, MAT_LIMESTONE)
    add_tj_box(bm, -41.82, -41.40, 0.0, 3.56, 4.45, 12.15, MAT_LIMESTONE)
    add_tj_tiled_roof_slope(
        bm, -42.08, -39.50, 4.35, 12.30,
        y0=3.85, y1=5.08, slope_axis="x", thickness=0.22, imbrex_spacing=0.58,
        with_rafters=True, rafter_spacing=1.20, with_eaves=True, with_ridge=False,
    )

    # 4. SW Furnace Chimney (F) at SW corner (X[-41.8..-39.6], Z[+11.2..+12.8])
    fx0, fx1, fz0, fz1 = -41.75, -39.85, 11.25, 12.75
    add_tj_box(bm, fx0, fx1, 0.0, 4.40, fz0, fz1, MAT_SOOT_BRICK)
    add_tj_box(bm, fx0 - 0.06, fx1 + 0.06, 0.0, 0.48, fz0 - 0.06, fz1 + 0.06, MAT_WEATHERED)
    # Glowing recessed arched furnace firebox stoke-mouth on South/West face
    add_tj_box(bm, fx0 + 0.35, fx1 - 0.35, 0.10, 1.25, fz1 - 0.08, fz1 + 0.06, MAT_SINTER)
    add_tj_box(bm, fx0 + 0.25, fx1 - 0.25, 1.25, 1.48, fz1 - 0.10, fz1 + 0.12, MAT_FRIEZE)
    # Tapered brick flue chimney rising cleanly above the roof to Y = 8.40
    add_tj_box(bm, fx0 + 0.24, fx1 - 0.24, 4.40, 7.80, fz0 + 0.18, fz1 - 0.18, MAT_SOOT_BRICK)
    _add_chimney_cowl(bm, 0.5 * (fx0 + fx1), 0.5 * (fz0 + fz1), 7.80, 0.5 * (fx1 - fx0) - 0.24, 0.5 * (fz1 - fz0) - 0.18)

    # 5. Interior Red Opus Signinum Dado, O/P Dividing Pier Spur, Dense 3D Tubuli Stacks & Bronze Steam Dampers!
    _add_interior_dado_and_rail(bm, "z", -32.86, W_CALD_Z0 + 0.28, W_CALD_Z1 - 0.28, -1.0, y_dado=2.20, openings=[(7.6, 10.0)])
    _add_interior_dado_and_rail(bm, "z", -39.34, W_CALD_Z0 + 0.28, W_CALD_Z1 - 0.28, +1.0, y_dado=2.20, openings=[(4.7, 7.7), (8.7, 11.7)])
    _add_interior_dado_and_rail(bm, "x",  4.46,  W_CALD_X0 + 0.28, W_CALD_X1 - 0.28, +1.0, y_dado=2.20, openings=[(-36.0, -33.4)])
    _add_interior_dado_and_rail(bm, "x", 11.92,  W_CALD_X0 + 0.28, W_CALD_X1 - 0.28, -1.0, y_dado=2.20, openings=[(-35.0, -33.0)])

    # Dense 3D terracotta wall tubuli box-flue stacks along East, North & central West piers
    for tz in (5.05, 5.85, 6.65, 10.75, 11.45):
        skip = (1.18, 2.12) if abs(tz - 5.85) < 0.1 else None
        _add_tubuli_stack(bm, -32.86, tz, axis="z", dir_sign=-1.0, y_bot=0.22, y_top=4.35, skip_range=skip)
    for tx in (-38.55, -37.75, -36.95):
        _add_tubuli_stack(bm, 4.46, tx, axis="x", dir_sign=+1.0, y_bot=0.22, y_top=4.35)
    for tx in (-38.55, -37.75, -36.55):
        _add_tubuli_stack(bm, 11.92, tx, axis="x", dir_sign=-1.0, y_bot=0.22, y_top=4.35)
    # Central West pier between Basin O & Basin P (Z = 8.20) with tubuli + sculpted bronze steam damper!
    _add_tubuli_stack(bm, -39.34, 8.20, axis="z", dir_sign=+1.0, y_bot=0.22, y_top=4.35, skip_range=(1.18, 2.12))

    # Twin Cast-Bronze Steam Dampers (on central West pier & East heated wall!)
    _add_steam_damper(bm, -39.34, 8.20, y_c=1.65, axis="z", dir_sign=+1.0)
    _add_steam_damper(bm, -32.86, 5.85, y_c=1.65, axis="z", dir_sign=-1.0)

    # Engaged pilasters marking the O / P chamber bay line (Z = 8.20) & dentilled interior cornices
    _add_engaged_pilaster(bm, -32.86, 7.35, 0.0, 4.90, "-x", half_w=0.20, depth=0.14, flutes=2)
    _add_engaged_pilaster(bm, -32.86, 10.15, 0.0, 4.90, "-x", half_w=0.20, depth=0.14, flutes=2)
    add_tj_molded_cornice(bm, "z", -39.34, W_CALD_Z0 + 0.28, W_CALD_Z1 - 0.28, 4.90, 0.50, proj_dir=+1, depth=0.32, with_dentils=True, dentil_spacing=0.50)
    add_tj_molded_cornice(bm, "z", -32.86, W_CALD_Z0 + 0.28, W_CALD_Z1 - 0.28, 4.90, 0.50, proj_dir=-1, depth=0.32, with_dentils=True, dentil_spacing=0.50)

    # 6. Exposed Pale-Plaster N-S Barrel Vault (springing Y=5.4, inner_r=3.3, terracotta ridge spine & South Diocletian window!)
    add_tj_exposed_barrel_vault(
        bm,
        axis="z",
        length0=W_CALD_Z0,
        length1=W_CALD_Z1,
        center_perp=-36.10,
        spring_y=spring_y,
        inner_r=3.30,
        thickness=0.28,
        segs=20,
        bays=3,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=("end",),
        mullions=5,
    )
    # Solid pale-plaster lunette sealing North end of O/P above Room N
    add_tj_diocletian_end_gable(bm, "z", W_CALD_Z0 + 0.24, -36.10, spring_y, 3.30, solid_tympanum=True)


# ==============================================================================
# CHAMBER 6: ROOM N (ANTE) & FAR-WEST RECTANGULAR WEST BATH
#            N: X[-36.8..-32.6], Z[-3.2..+4.2] (exposed N-S vault)
#            WEST BATH: X[-43.4..-36.8], Z[-4.2..+4.2] (terracotta gabled hall)
# ==============================================================================

def _build_ante_N_and_west_bath(bm):
    # --------------------------------------------------------------------------
    # PART 6A: ROOM N (ANTE ROOM) — X[-36.8..-32.6], Z[-3.2..+4.2]
    # --------------------------------------------------------------------------
    n_spring_y = 5.20

    # 1. Flagstone floor
    add_tj_box(bm, W_ANTE_X0, W_ANTE_X1, -0.35, 0.0, W_ANTE_Z0, W_ANTE_Z1, MAT_FLAGSTONE)

    # 2. North exterior wall of Room N (Z = -3.2, X = -36.8..-32.6, thickness 0.52)
    # (East wall X=-32.6 already built by Oblong Bath + Room L; South wall Z=+4.2 already built by Caldarium O/P!)
    add_tj_wall_with_openings(
        bm, "x", W_ANTE_Z0, W_ANTE_X0, W_ANTE_X1, 0.0, n_spring_y, 0.52,
        openings=[], mat_idx=MAT_LIMESTONE, dado_h=0.44, dado_mat=MAT_WEATHERED,
    )
    add_tj_molded_cornice(bm, "x", W_ANTE_Z0 - 0.26, W_ANTE_X0, W_ANTE_X1, 4.82, 0.38, proj_dir=-1, depth=0.26, with_dentils=True, dentil_spacing=0.52)

    # West dividing wall shared between Room N & WEST BATH (X = -36.8, Z = -4.2..+4.2, thickness 0.52)
    # Note: extends to Z=-4.2..+4.2 to close WEST BATH's full East side!
    # Exact portal ante_to_wbath: Z = -0.8..+1.2, Y = 0..3.2
    add_tj_wall_with_openings(
        bm, "z", W_ANTE_X0, W_BATH_Z0, W_BATH_Z1, 0.0, n_spring_y, 0.52,
        openings=[(-0.8, 1.2, 0.0, 3.2)],
        mat_idx=MAT_LIMESTONE, dado_h=0.36, dado_mat=MAT_WEATHERED,
    )

    # 3. Room N Interior details: red opus signinum dado, waiting bench on North wall, aedicula niche & dentilled cornices
    _add_interior_dado_and_rail(bm, "z", -32.86, W_ANTE_Z0 + 0.28, W_ANTE_Z1 - 0.28, -1.0, y_dado=2.15, openings=[(0.2, 2.6)])
    _add_interior_dado_and_rail(bm, "z", -36.54, W_ANTE_Z0 + 0.28, W_ANTE_Z1 - 0.28, +1.0, y_dado=2.15, openings=[(-1.0, 1.4)])
    _add_interior_dado_and_rail(bm, "x", -2.94,  W_ANTE_X0 + 0.28, W_ANTE_X1 - 0.28, +1.0, y_dado=2.15)
    _add_interior_dado_and_rail(bm, "x",  3.94,  W_ANTE_X0 + 0.28, W_ANTE_X1 - 0.28, -1.0, y_dado=2.15, openings=[(-36.0, -33.4)])

    _add_stone_bench(bm, -35.85, -33.55, -2.88, -2.28, seat_h=0.48, with_strigil_tray=True)
    add_tj_wall_niche(bm, -34.70, 0.72, -2.94, "+z", w=1.18, h=2.35, d=0.26)

    for pz in (-1.2, 2.8):
        _add_engaged_pilaster(bm, -36.54, pz, 0.0, 4.76, "+x", half_w=0.18, depth=0.12, flutes=2)
    add_tj_molded_cornice(bm, "z", -36.54, W_ANTE_Z0 + 0.28, W_ANTE_Z1 - 0.28, 4.76, 0.44, proj_dir=+1, depth=0.28, with_dentils=True, dentil_spacing=0.48)
    add_tj_molded_cornice(bm, "z", -32.86, W_ANTE_Z0 + 0.28, W_ANTE_Z1 - 0.28, 4.76, 0.44, proj_dir=-1, depth=0.28, with_dentils=True, dentil_spacing=0.48)

    # 4. Exposed Pale-Plaster N-S Barrel Vault (springing Y=5.2, inner_r=2.0, custom ridge spine avoiding eaves clip into Room L!)
    add_tj_exposed_barrel_vault(
        bm,
        axis="z",
        length0=W_ANTE_Z0,
        length1=W_ANTE_Z1,
        center_perp=-34.70,
        spring_y=n_spring_y,
        inner_r=2.00,
        thickness=0.24,
        segs=18,
        bays=3,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=False,
        end_windows=("start",),
        mullions=3,
    )
    # Terracotta ridge spine crowning Room N barrel vault
    n_r_out = 2.24
    add_tj_box(bm, -34.92, -34.48, n_spring_y + n_r_out - 0.04, n_spring_y + n_r_out + 0.15, W_ANTE_Z0 - 0.06, W_ANTE_Z1 + 0.06, MAT_ROOF_TILE, bevel=0.04)
    # Solid pale-plaster closure lunette at South end meeting Caldarium O/P
    add_tj_diocletian_end_gable(bm, "z", W_ANTE_Z1 - 0.24, -34.70, n_spring_y, 2.00, solid_tympanum=True)

    # --------------------------------------------------------------------------
    # PART 6B: FAR-WEST RECTANGULAR `WEST BATH` — X[-43.4..-36.8], Z[-4.2..+4.2]
    #          Terracotta-Tiled Gabled West Hall (matching ref_model_west_temple.png!)
    # --------------------------------------------------------------------------
    wb_wall_h = 4.60
    wb_ridge_y = 6.55
    wb_cx = 0.5 * (W_BATH_X0 + W_BATH_X1)  # -40.10
    px0, px1, pz0, pz1 = -42.0, -38.0, -2.8, 2.8
    pool_y = -1.10

    # 1. Disjoint watertight flagstone walkways surrounding the deep rectangular warm plunge (zero overlap!)
    add_tj_box(bm, W_BATH_X0, px0 - 0.02, -0.35, 0.0, W_BATH_Z0, W_BATH_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, px1 + 0.02, W_BATH_X1, -0.35, 0.0, W_BATH_Z0, W_BATH_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, px0 - 0.02, px1 + 0.02, -0.35, 0.0, W_BATH_Z0, pz0 - 0.02, MAT_FLAGSTONE)
    add_tj_box(bm, px0 - 0.02, px1 + 0.02, -0.35, 0.0, pz1 + 0.02, W_BATH_Z1, MAT_FLAGSTONE)

    # 2. Deep Stepped Rectangular Warm Plunge (X[-42.0..-38.0], Z[-2.8..+2.8], floor Y=-1.10)
    add_tj_box(bm, px0 - 0.22, px1 + 0.22, pool_y - 0.26, pool_y, pz0 - 0.22, pz1 + 0.22, MAT_LEAD)
    # Raised Mendip lead sheet weld seams + bronze floor drain
    for sx in (-41.0, -40.0, -39.0):
        add_tj_box(bm, sx - 0.02, sx + 0.02, pool_y - 0.005, pool_y + 0.02, pz0 + 0.15, pz1 - 0.15, MAT_LEAD)
    for sz in (-1.0, 1.0):
        add_tj_box(bm, px0 + 0.15, px1 - 0.15, pool_y - 0.005, pool_y + 0.02, sz - 0.02, sz + 0.02, MAT_LEAD)
    _add_bronze_floor_drain(bm, wb_cx, 0.40, pool_y, r_ring=0.36)

    # Basin walls & overhanging molded Bath-stone coping curb on all 4 sides
    for (cx0, cx1, cz0, cz1) in [
        (px0 - 0.26, px1 + 0.26, pz0 - 0.26, pz0),
        (px0 - 0.26, px1 + 0.26, pz1,        pz1 + 0.26),
        (px0 - 0.26, px0,        pz0,        pz1),
        (px1,        px1 + 0.26, pz0,        pz1),
    ]:
        add_tj_box(bm, cx0, cx1, pool_y, 0.07, cz0, cz1, MAT_WEATHERED)
        add_tj_box(bm, cx0 - 0.02, cx1 + 0.02, 0.07, 0.15, cz0 - 0.02, cz1 + 0.02, MAT_LIMESTONE, bevel=0.015)

    # Full-width beveled Bath-stone entry steps descending at North end (matching Knowles Plate I!)
    for s in range(4):
        sy = -(s + 1) * (abs(pool_y) / 4.4)
        sz0 = pz0 + s * 0.30
        sz1 = pz0 + (s + 1) * 0.30
        add_tj_box(bm, px0 + 0.02, px1 - 0.02, pool_y, sy - 0.042, sz0, sz1, MAT_WEATHERED)
        add_tj_box(bm, px0 + 0.01, px1 - 0.01, sy - 0.042, sy, sz0 - 0.01, sz1 + 0.022, MAT_LIMESTONE, bevel=0.010)

    # Warm-water bronze spout plinth on West rim
    add_tj_box(bm, -42.55, -42.18, 0.0, 0.18, -0.38, 0.38, MAT_WEATHERED)
    add_tj_box(bm, -42.50, -42.20, 0.18, 0.90, -0.32, 0.32, MAT_LIMESTONE, bevel=0.012)
    add_tj_box(bm, -42.56, -42.14, 0.90, 1.04, -0.40, 0.40, MAT_FRIEZE)
    add_tj_beam_3d(bm, (-42.20, 0.62, 0.0), (-41.78, 0.50, 0.0), 0.040, 0.040, MAT_BRONZE)

    # 3. WEST BATH Exterior Walls (West, North, South; East wall X=-36.8 built above!)
    # West wall (X = -43.4, Z = -4.2..+4.2) with 3 small square Roman upper windows (matching ref_model_west_temple.png!)
    add_tj_wall_with_openings(
        bm, "z", W_BATH_X0, W_BATH_Z0, W_BATH_Z1, 0.0, wb_wall_h, 0.56,
        openings=[(-2.65, -2.05, 2.55, 3.30), (-0.30, 0.30, 2.55, 3.30), (2.05, 2.65, 2.55, 3.30)],
        mat_idx=MAT_LIMESTONE, dado_h=0.48, dado_mat=MAT_WEATHERED,
    )
    # Bronze window grille bars inside the 3 West windows
    for wz in (-2.35, 0.0, 2.35):
        add_tj_box(bm, W_BATH_X0 - 0.04, W_BATH_X0 + 0.04, 2.55, 3.30, wz - 0.025, wz + 0.025, MAT_BRONZE)
        add_tj_box(bm, W_BATH_X0 - 0.04, W_BATH_X0 + 0.04, 2.90, 2.95, wz - 0.30, wz + 0.30, MAT_BRONZE)

    # North & South gable end walls (Z = -4.2 & Z = +4.2, X = -43.4..-36.8)
    add_tj_wall_with_openings(bm, "x", W_BATH_Z0, W_BATH_X0, W_BATH_X1, 0.0, wb_wall_h, 0.56, mat_idx=MAT_LIMESTONE, dado_h=0.48, dado_mat=MAT_WEATHERED)
    add_tj_wall_with_openings(bm, "x", W_BATH_Z1, W_BATH_X0, W_BATH_X1, 0.0, wb_wall_h, 0.56, mat_idx=MAT_LIMESTONE, dado_h=0.48, dado_mat=MAT_WEATHERED)

    # Interior opus signinum dado, pilasters, cornice & stone bench along South walkway
    _add_interior_dado_and_rail(bm, "z", -43.12, W_BATH_Z0 + 0.28, W_BATH_Z1 - 0.28, +1.0, y_dado=2.10)
    _add_interior_dado_and_rail(bm, "z", -37.06, W_BATH_Z0 + 0.28, W_BATH_Z1 - 0.28, -1.0, y_dado=2.10, openings=[(-1.0, 1.4)])
    _add_interior_dado_and_rail(bm, "x", -3.92,  W_BATH_X0 + 0.28, W_BATH_X1 - 0.28, +1.0, y_dado=2.10)
    _add_interior_dado_and_rail(bm, "x",  3.92,  W_BATH_X0 + 0.28, W_BATH_X1 - 0.28, -1.0, y_dado=2.10)

    _add_stone_bench(bm, -41.40, -38.80, 3.25, 3.85, seat_h=0.48)
    for pz in (-3.2, -1.1, 1.1, 3.2):
        _add_engaged_pilaster(bm, -43.12, pz, 0.0, 4.18, "+x", half_w=0.18, depth=0.12, flutes=2)
    add_tj_molded_cornice(bm, "z", -43.12, W_BATH_Z0 + 0.28, W_BATH_Z1 - 0.28, 4.18, 0.42, proj_dir=+1, depth=0.28, with_dentils=True, dentil_spacing=0.50)
    add_tj_molded_cornice(bm, "z", -37.06, W_BATH_Z0 + 0.28, W_BATH_Z1 - 0.28, 4.18, 0.42, proj_dir=-1, depth=0.28, with_dentils=True, dentil_spacing=0.50)

    # Exposed Roman cedar king-post roof trusses inside the gabled West Hall
    for tz in (-2.4, 0.0, 2.4):
        add_tj_beam_3d(bm, (-43.15, 4.48, tz), (-37.05, 4.48, tz), 0.11, 0.14, MAT_WOOD)  # tie beam
        add_tj_beam_3d(bm, (wb_cx, 4.52, tz), (wb_cx, wb_ridge_y - 0.25, tz), 0.10, 0.10, MAT_WOOD)  # king post
        add_tj_beam_3d(bm, (-43.15, 4.55, tz), (wb_cx, wb_ridge_y - 0.22, tz), 0.09, 0.11, MAT_WOOD)  # west rafter
        add_tj_beam_3d(bm, (-37.05, 4.55, tz), (wb_cx, wb_ridge_y - 0.22, tz), 0.09, 0.11, MAT_WOOD)  # east rafter

    # 4. Terracotta-Tiled Gabled West Hall Roof + Limestone Gable Tympanums + Pediment Cornices + Acroteria!
    # North & South triangular stone gable tympanums flush with outer wall faces
    _add_gable_triangle_z(bm, W_BATH_Z0 - 0.28, W_BATH_Z0 + 0.28, wb_cx, 3.58, wb_wall_h - 0.02, wb_ridge_y - 0.04, MAT_LIMESTONE)
    _add_gable_triangle_z(bm, W_BATH_Z1 - 0.28, W_BATH_Z1 + 0.28, wb_cx, 3.58, wb_wall_h - 0.02, wb_ridge_y - 0.04, MAT_LIMESTONE)

    # Exterior West cornice + classical horizontal pediment cornices at North & South gable bases
    add_tj_molded_cornice(bm, "z", W_BATH_X0 - 0.28, W_BATH_Z0 - 0.28, W_BATH_Z1 + 0.28, 4.22, 0.38, proj_dir=-1, depth=0.28, with_dentils=True, dentil_spacing=0.56)
    add_tj_molded_cornice(bm, "x", W_BATH_Z0 - 0.28, W_BATH_X0 - 0.28, W_BATH_X1 + 0.28, 4.30, 0.32, proj_dir=-1, depth=0.22, with_dentils=False)
    add_tj_molded_cornice(bm, "x", W_BATH_Z1 + 0.28, W_BATH_X0 - 0.28, -39.65,           4.30, 0.32, proj_dir=+1, depth=0.22, with_dentils=False)

    # Raking gable trims & acroteria (South end kept flush at Z=+4.28 clear of Caldarium O/P!)
    for (gz, x_hi) in [(W_BATH_Z0 - 0.34, W_BATH_X1 + 0.20), (W_BATH_Z1 + 0.28, -39.62)]:
        add_tj_beam_3d(bm, (W_BATH_X0 - 0.42, wb_wall_h, gz), (wb_cx, wb_ridge_y + 0.08, gz), 0.12, 0.11, MAT_FRIEZE)
        t_hi = max(0.15, (x_hi - wb_cx) / (W_BATH_X1 + 0.20 - wb_cx))
        y_hi = wb_ridge_y + 0.08 + (wb_wall_h - (wb_ridge_y + 0.08)) * t_hi
        add_tj_beam_3d(bm, (wb_cx, wb_ridge_y + 0.08, gz), (x_hi, y_hi, gz), 0.12, 0.11, MAT_FRIEZE)
        _add_acroterion(bm, wb_cx, wb_ridge_y + 0.06, gz, scale=0.72)

    # West & East pitched 3D tegulae + imbrices terracotta roof slopes (South overhang stops cleanly at Z=+4.28!)
    add_tj_tiled_roof_slope(
        bm, W_BATH_X0 - 0.48, wb_cx, W_BATH_Z0 - 0.42, W_BATH_Z1 + 0.28,
        y0=4.55, y1=wb_ridge_y, slope_axis="x", thickness=0.22, imbrex_spacing=0.56,
        with_rafters=True, rafter_spacing=1.20, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, wb_cx, W_BATH_X1 + 0.16, W_BATH_Z0 - 0.42, W_BATH_Z1 + 0.14,
        y0=wb_ridge_y, y1=4.55, slope_axis="x", thickness=0.22, imbrex_spacing=0.56,
        with_rafters=False, with_eaves=False, with_ridge=False,
    )


# ==============================================================================
# PUBLIC ENTRYPOINT: build_west_baths() -> Object + GLB Export + Mesh Audit
# ==============================================================================

def build_west_baths():
    """Builds the complete 6-chamber Men's West Baths & Circular Laconicum v2 wing object."""
    bm = bmesh.new()

    _build_circular_bath(bm)
    _build_oblong_bath_and_boiler(bm)
    _build_west_tepidarium_L(bm)
    _build_circular_laconicum_M(bm)
    _build_west_caldarium_OP(bm)
    _build_ante_N_and_west_bath(bm)

    return finalize_wing_v2(bm, "AS_WestBathsMens", uv_scale=0.24)


def audit_mesh(obj):
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj.data)
    open_edges = sum(1 for e in bm_chk.edges if len(e.link_faces) == 1)
    non_manif = sum(1 for e in bm_chk.edges if len(e.link_faces) > 2)
    bm_chk.free()
    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    print(f"[AUDIT] {obj.name:24s} | tris={tris:6d} | open_boundary_edges={open_edges} | non_manifold_edges={non_manif}")
    return tris, open_edges, non_manif


def _setup_preview_scene(samples=24, res=(1280, 720)):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.58, 0.72, 0.90, 1.0)
        bg.inputs["Strength"].default_value = 0.80

    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(-29.0, 0.0, -0.36))
    ground = bpy.context.active_object
    gmat = bpy.data.materials.new("PreviewGround")
    gmat.use_nodes = True
    gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.68, 0.61, 0.49, 1.0)
    gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    ground.data.materials.append(gmat)

    sun_data = bpy.data.lights.new(name="Sun", type="SUN")
    sun_data.energy = 3.8
    sun_data.color = (1.0, 0.94, 0.84)
    sun_obj = bpy.data.objects.new(name="Sun", object_data=sun_data)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(48.0), math.radians(15.0), math.radians(-130.0))

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return scene, cam_obj, cam_data, ground


def _snap_cam(scene, cam_obj, cam_data, pos_tj, target_tj, out_path, lens=36.0):
    cam_data.lens = lens
    cam_pos = tj(*pos_tj)
    target = tj(*target_tj)
    cam_obj.location = cam_pos
    cam_obj.rotation_euler = (target - cam_pos).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = out_path
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDERED] {out_path}")


def _render_cycles_preview(obj, out_path):
    """Renders crisp Cycles architectural preview (SW 3/4 overview) + optional diagnostic angles."""
    scene, cam_obj, cam_data, ground = _setup_preview_scene(samples=24, res=(1280, 720))
    _snap_cam(scene, cam_obj, cam_data, (-53.5, 22.5, 24.5), (-29.0, 3.5, 1.2), out_path, lens=36.0)

    extra_dir = os.environ.get("WEST_EXTRA_RENDERS")
    if extra_dir:
        scene.cycles.samples = 10
        scene.render.resolution_x = 800
        scene.render.resolution_y = 450
        # 1. NE/NW reverse exterior verifying fixed Boiler Bay roof & corners
        _snap_cam(scene, cam_obj, cam_data, (-38.0, 17.5, -26.0), (-25.5, 3.2, -3.5), os.path.join(extra_dir, "west_check_ne.png"), lens=34.0)
        # Lower preview ground plane below deepest pool floor (-1.40m) for interior verification shots
        ground.location.z = -1.85
        for (lx, ly, lz, energy) in [
            (-19.3, 4.5, -1.4, 900),   # Circular Bath
            (-28.5, 4.0, -4.8, 650),   # Oblong Bath
            (-29.0, 3.6,  8.8, 650),   # Laconicum M
            (-36.0, 3.8,  8.2, 650),   # Caldarium O/P
        ]:
            ld = bpy.data.lights.new("IntLight", type="POINT")
            ld.energy = energy
            ld.color = (1.0, 0.85, 0.65)
            lo = bpy.data.objects.new("IntLight", ld)
            scene.collection.objects.link(lo)
            lo.location = tj(lx, ly, lz)
        # 2. Circular Bath interior showing full 1.6m deep circular plunge, 5 steps, fountain plinth & raised niches
        _snap_cam(scene, cam_obj, cam_data, (-14.8, 2.3, 2.6), (-21.8, 0.5, -2.2), os.path.join(extra_dir, "west_check_int_cb.png"), lens=24.0)
        # 3. Laconicum M interior showing glowing bronze brazier, curved bench, fluted pilasters & circular oculus!
        _snap_cam(scene, cam_obj, cam_data, (-25.6, 1.8, 7.2), (-30.4, 2.1, 9.6), os.path.join(extra_dir, "west_check_int_lac.png"), lens=22.0)


if __name__ == "__main__":
    reset_scene()
    obj = build_west_baths()
    tris, open_edges, non_manif = audit_mesh(obj)
    export_objects_glb([obj], "as_west_baths_mens.glb")

    preview_path = os.environ.get("WEST_PREVIEW_PNG")
    if preview_path:
        _render_cycles_preview(obj, preview_path)
