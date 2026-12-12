#!/usr/bin/env python3
"""
wings/wing_west_baths.py — Museum-Grade 3D Builder for the West Baths Wing (Aquae Sulis).

Includes three historically grounded Aquae Sulis thermal chambers with 100% blueprint.ts fidelity:
  1. Circular Bath Hall (Frigidarium):  X[-24.4..-14.0], Z[-5.6..+5.6], pool cx=-19.2, cz=0.0, R=3.35, floorY=-1.20
  2. West Caldarium (Hot Steam Hall):   X[-35.6..-24.4], Z[-6.2..+6.2], twin lead hot plunges + South Apse (-29.0, 6.2)
  3. Circular Domed Laconicum:          cx=-38.4, cz=+1.8, R=2.80, coffered dome with 0.92m open daylight oculus

Preserves exact doorways, colliders, pool cutouts & prop clearances:
  - Grand East open archway to Great Bath: X=-14.0, Z[-1.7..+1.7]
  - door_caldarium:                        (-24.4, 0.0, 0.0), clear width 1.68m, H=2.66m
  - door_staff_caldarium:                  (-26.0, 0.0, -6.2), clear width 1.64m, H=2.66m
  - Interactive steam_damper mount:        (-35.38, 1.65, -3.0), facing +X (flanked cleanly by 3D tubuli flues!)
  - Circular Bath marble statues:          (-19.2, 0.0, ±5.05) framed by recessed classical aedicula niches
  - Circular Bath cold lion spout:         (-22.62, 0.62, 0.0) backed by carved Bath-stone fountain plinth

Run standalone:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/wings/wing_west_baths.py
"""

import math
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

import bmesh
from mathutils import Vector

from wings.bath_common import (
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_SOOT_BRICK,
    MAT_VAULT,
    MAT_WEATHERED,
    MAT_WOOD,
    add_tj_annular_ring,
    add_tj_arch_bay,
    add_tj_barrel_vault_solid,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_coffered_barrel_vault,
    add_tj_cyl,
    add_tj_half_dome_apse,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_quad_prism,
    add_tj_tiled_roof_slope,
    add_tj_vault_rib,
    add_tj_wall_niche,
    export_objects_glb,
    finalize_wing,
    merge_bm,
    merge_bm_multimat,
    reset_scene,
    tj,
)


# ==============================================================================
# Wing-Specific Architectural Helpers
# ==============================================================================

def _add_circular_cutout_floor(bm, cx, cz, x0, x1, z0, z1, r_hole, y0, y1, segs=36, mat_idx=MAT_FLAGSTONE):
    """
    Builds a single watertight rectangular floor slab [x0..x1] x [z0..z1] x [y0..y1]
    with a smooth circular cutout of radius `r_hole` centered at (cx, cz).
    Zero overlapping faces and zero coplanar z-fighting!
    """
    # Collect regular circle angles plus the exact 4 corner angles of the bounding rectangle
    angles = [2.0 * math.pi * i / segs for i in range(segs)]
    for (kx, kz) in [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]:
        ang = math.atan2(kz - cz, kx - cx) % (2.0 * math.pi)
        angles.append(ang)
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


def _add_corner_pilaster(bm, cx, cz, y0, y1, half_w=0.38):
    """
    Monumental Roman corner pilaster with stepped weathered Attic base,
    recessed ashlar shaft panels & multi-tier carved Corinthian capital.
    """
    h = y1 - y0
    base_h = min(0.72, h * 0.14)
    cap_h = min(0.64, h * 0.12)
    shaft_y0 = y0 + base_h
    shaft_y1 = y1 - cap_h

    # 1. Molded Attic plinth & double-torus stepped base
    add_tj_box(bm, cx - half_w - 0.08, cx + half_w + 0.08, y0, y0 + 0.24, cz - half_w - 0.08, cz + half_w + 0.08, MAT_WEATHERED, bevel=0.012)
    add_tj_box(bm, cx - half_w - 0.05, cx + half_w + 0.05, y0 + 0.24, y0 + 0.44, cz - half_w - 0.05, cz + half_w + 0.05, MAT_WEATHERED, bevel=0.01)
    add_tj_box(bm, cx - half_w - 0.02, cx + half_w + 0.02, y0 + 0.44, y0 + 0.56, cz - half_w - 0.02, cz + half_w + 0.02, MAT_FRIEZE)
    add_tj_box(bm, cx - half_w - 0.04, cx + half_w + 0.04, y0 + 0.56, shaft_y0, cz - half_w - 0.04, cz + half_w + 0.04, MAT_WEATHERED)

    # 2. Recessed ashlar shaft core + raised perimeter framing stiles (carving recessed panels on all 4 faces!)
    core_w = half_w - 0.04
    add_tj_box(bm, cx - core_w, cx + core_w, shaft_y0, shaft_y1, cz - core_w, cz + core_w, MAT_WEATHERED)
    stile_w = 0.095
    # 4 corner framing stiles
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            ex = cx + sx * (half_w - stile_w * 0.5)
            ez = cz + sz * (half_w - stile_w * 0.5)
            add_tj_box(bm, ex - stile_w * 0.5, ex + stile_w * 0.5, shaft_y0, shaft_y1, ez - stile_w * 0.5, ez + stile_w * 0.5, MAT_LIMESTONE)
    # Horizontal molded transom rails dividing the recessed ashlar panel into 3 classical tiers
    for frac in (0.0, 0.34, 0.67, 1.0):
        ry = shaft_y0 + (shaft_y1 - shaft_y0) * frac
        ry0 = max(shaft_y0, ry - 0.055)
        ry1 = min(shaft_y1, ry + 0.055)
        add_tj_box(bm, cx - half_w, cx + half_w, ry0, ry1, cz - half_w, cz + half_w, MAT_LIMESTONE)

    # 3. Carved Corinthian pilaster capital: astragal necking, acanthus leaf tier, corner volute scrolls & abacus
    add_tj_box(bm, cx - half_w - 0.02, cx + half_w + 0.02, shaft_y1, shaft_y1 + 0.08, cz - half_w - 0.02, cz + half_w + 0.02, MAT_FRIEZE)
    add_tj_box(bm, cx - half_w - 0.04, cx + half_w + 0.04, shaft_y1 + 0.08, shaft_y1 + 0.30, cz - half_w - 0.04, cz + half_w + 0.04, MAT_FRIEZE)
    # 4 corner carved volute scroll blocks projecting at capital corners
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            vx = cx + sx * (half_w + 0.02)
            vz = cz + sz * (half_w + 0.02)
            add_tj_box(bm, vx - 0.09, vx + 0.09, shaft_y1 + 0.24, shaft_y1 + 0.46, vz - 0.09, vz + 0.09, MAT_FRIEZE, bevel=0.015)
    # Flared molded Corinthian abacus
    add_tj_box(bm, cx - half_w - 0.07, cx + half_w + 0.07, shaft_y1 + 0.38, shaft_y1 + 0.52, cz - half_w - 0.07, cz + half_w + 0.07, MAT_FRIEZE)
    add_tj_box(bm, cx - half_w - 0.11, cx + half_w + 0.11, shaft_y1 + 0.52, y1, cz - half_w - 0.11, cz + half_w + 0.11, MAT_FRIEZE, bevel=0.01)


def _add_engaged_pilaster(bm, x, z, y0, y1, face_dir, half_w=0.25, depth=0.16, flutes=3):
    """Engaged Roman fluted pilaster with molded Attic base, vertical flute arris ribs & carved capital."""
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

    base_top = min(y0 + 0.56, y0 + (y1 - y0) * 0.14)
    cap_bot = max(base_top + 0.25, y1 - 0.42)
    pbox(-half_w - 0.05, half_w + 0.05, y0, y0 + 0.24, -0.04, depth + 0.05, MAT_WEATHERED)
    pbox(-half_w - 0.025, half_w + 0.025, y0 + 0.24, base_top, -0.04, depth + 0.02, MAT_WEATHERED)
    pbox(-half_w, half_w, base_top, cap_bot, -0.04, depth - 0.032, MAT_LIMESTONE)
    if flutes >= 2:
        n_ribs = flutes + 1
        rib_hw = (2.0 * half_w) / (n_ribs * 3.1)
        for i in range(n_ribs):
            u = -half_w + rib_hw + (2.0 * half_w - 2.0 * rib_hw) * (i / (n_ribs - 1))
            pbox(u - rib_hw, u + rib_hw, base_top + 0.04, cap_bot - 0.04, depth - 0.035, depth + 0.004, MAT_LIMESTONE)
    pbox(-half_w - 0.02, half_w + 0.02, cap_bot, cap_bot + 0.08, -0.04, depth + 0.02, MAT_FRIEZE)
    pbox(-half_w - 0.05, half_w + 0.05, cap_bot + 0.08, y1 - 0.13, -0.04, depth + 0.055, MAT_FRIEZE)
    pbox(-half_w - 0.08, half_w + 0.08, y1 - 0.13, y1, -0.04, depth + 0.10, MAT_FRIEZE)


def _add_acroterion(bm, x, y_base, z, scale=0.90):
    """Turned Bath-stone classical gable acroterion ornament."""
    pw = 0.22 * scale
    add_tj_box(bm, x - pw, x + pw, y_base, y_base + 0.16 * scale, z - pw, z + pw, MAT_WEATHERED)
    add_tj_box(bm, x - pw * 0.84, x + pw * 0.84, y_base + 0.16 * scale, y_base + 0.36 * scale, z - pw * 0.84, z + pw * 0.84, MAT_LIMESTONE)
    add_tj_lathe(
        bm, x, z,
        [
            (0.18 * scale, y_base + 0.34 * scale),
            (0.12 * scale, y_base + 0.50 * scale),
            (0.20 * scale, y_base + 0.66 * scale),
            (0.11 * scale, y_base + 0.84 * scale),
            (0.01 * scale, y_base + 0.98 * scale),
        ],
        segs=8, mat_idx=MAT_FRIEZE,
    )


def _add_gable_triangle(bm, x0, x1, z_half, y_eave, y_ridge, mat_idx=MAT_LIMESTONE):
    """Watertight triangular stone gable tympanum prism spanning X[x0..x1], Z[-z_half..+z_half]."""
    ax0, ax1 = min(x0, x1), max(x0, x1)
    bm_g = bmesh.new()
    a0 = bm_g.verts.new(tj(ax0, y_eave, -z_half))
    a1 = bm_g.verts.new(tj(ax0, y_eave,  z_half))
    a2 = bm_g.verts.new(tj(ax0, y_ridge, 0.0))
    b0 = bm_g.verts.new(tj(ax1, y_eave, -z_half))
    b1 = bm_g.verts.new(tj(ax1, y_eave,  z_half))
    b2 = bm_g.verts.new(tj(ax1, y_ridge, 0.0))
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


def _add_skylight_lantern(bm, x0, x1, z_half, y_curb_bot, y_curb_top, n_mullions_x=3, n_mullions_z=3):
    """
    Framed stone skylight lantern coaming curb rising cleanly through the terracotta roof
    with cast-bronze structural skylight mullions and upper stone rain-drip cap!
    """
    ct = 0.28  # stone coaming curb thickness
    # 4 stone lantern coaming curb walls around open daylight aperture [x0..x1] x [-z_half..+z_half]
    add_tj_box(bm, x0 - ct, x1 + ct, y_curb_bot, y_curb_top, -z_half - ct, -z_half, MAT_LIMESTONE)
    add_tj_box(bm, x0 - ct, x1 + ct, y_curb_bot, y_curb_top,  z_half,  z_half + ct, MAT_LIMESTONE)
    add_tj_box(bm, x0 - ct, x0,      y_curb_bot, y_curb_top, -z_half,  z_half,      MAT_LIMESTONE)
    add_tj_box(bm, x1,      x1 + ct, y_curb_bot, y_curb_top, -z_half,  z_half,      MAT_LIMESTONE)

    # Molded overhanging carved stone lantern coping collar at top of coaming curb
    cap_y0, cap_y1 = y_curb_top, y_curb_top + 0.16
    ov = 0.09
    add_tj_box(bm, x0 - ct - ov, x1 + ct + ov, cap_y0, cap_y1, -z_half - ct - ov, -z_half + 0.03, MAT_FRIEZE, bevel=0.015)
    add_tj_box(bm, x0 - ct - ov, x1 + ct + ov, cap_y0, cap_y1,  z_half - 0.03,     z_half + ct + ov, MAT_FRIEZE, bevel=0.015)
    add_tj_box(bm, x0 - ct - ov, x0 + 0.03,    cap_y0, cap_y1, -z_half + 0.03,     z_half - 0.03, MAT_FRIEZE, bevel=0.015)
    add_tj_box(bm, x1 - 0.03,    x1 + ct + ov, cap_y0, cap_y1, -z_half + 0.03,     z_half - 0.03, MAT_FRIEZE, bevel=0.015)

    # Bronze perimeter skylight sash frame + slender bronze cross-mullions (casting crisp shadows below!)
    by = y_curb_top - 0.08
    add_tj_box(bm, x0, x1, by - 0.05, by + 0.05, -z_half, -z_half + 0.06, MAT_BRONZE)
    add_tj_box(bm, x0, x1, by - 0.05, by + 0.05,  z_half - 0.06, z_half,  MAT_BRONZE)
    add_tj_box(bm, x0, x0 + 0.06, by - 0.05, by + 0.05, -z_half, z_half,  MAT_BRONZE)
    add_tj_box(bm, x1 - 0.06, x1, by - 0.05, by + 0.05, -z_half, z_half,  MAT_BRONZE)

    # Transverse bronze mullion rafters spanning Z across the opening (slightly pitched up to a ridge spine!)
    ridge_y = by + 0.34
    add_tj_box(bm, x0, x1, ridge_y - 0.045, ridge_y + 0.045, -0.045, 0.045, MAT_BRONZE)
    for i in range(1, n_mullions_x + 1):
        mx = x0 + (x1 - x0) * (i / (n_mullions_x + 1))
        add_tj_beam_3d(bm, (mx, by, -z_half), (mx, ridge_y, 0.0), 0.036, 0.042, MAT_BRONZE)
        add_tj_beam_3d(bm, (mx, ridge_y, 0.0), (mx, by, z_half),  0.036, 0.042, MAT_BRONZE)
    for j in range(1, n_mullions_z + 1):
        frac = j / (n_mullions_z + 1)
        for sgn in (-1.0, 1.0):
            mz = sgn * z_half * frac
            my = ridge_y + (by - ridge_y) * frac
            add_tj_box(bm, x0, x1, my - 0.025, my + 0.025, mz - 0.025, mz + 0.025, MAT_BRONZE)


def _add_tubuli_column(bm, x_wall, z_c, y_bot=0.22, y_top=4.38, skip_range=None):
    """
    True 3D Hollow Terracotta Wall Box-Flue Stack (Roman Tubuli):
      - Individual rectangular chamfered terracotta flue tiles with recessed mortar bed-joints,
      - Recessed vertical terracotta flue-face channels,
      - 3D cast-bronze wall clamping T-cramps (clavi) every 2 courses,
      - Framed bronze slotted upper steam exhaust grille at top of stack!
    `skip_range = (ys0, ys1)` leaves a clean flush recessed collar for the interactive steam_damper.
    """
    n_tiles = 10
    step_h = (y_top - y_bot) / n_tiles
    tile_w = 0.52
    hw = tile_w * 0.5
    depth_tile = 0.18  # projects from x_wall into room (+X)

    # Flush recessed mortar & tile backing strip inside wall face
    add_tj_box(bm, x_wall - 0.03, x_wall + 0.09, y_bot, y_top + 0.52, z_c - hw + 0.04, z_c + hw - 0.04, MAT_SOOT_BRICK)

    for i in range(n_tiles):
        ty0 = y_bot + i * step_h + 0.014
        ty1 = y_bot + (i + 1) * step_h - 0.014
        tmid = 0.5 * (ty0 + ty1)
        if skip_range is not None and (tmid >= skip_range[0] and tmid <= skip_range[1]):
            continue

        # Individual chamfered terracotta box-flue tile body (subtle organic projection variation)
        dx_var = 0.008 if (i % 2 == 0) else 0.0
        tx1 = x_wall + depth_tile + dx_var
        # Outer box-tile perimeter walls framing a genuine shallow hollow terracotta face recess!
        add_tj_box(bm, x_wall, tx1 - 0.04, ty0, ty1, z_c - hw, z_c + hw, MAT_SOOT_BRICK, bevel=0.010)
        # Left & right raised vertical box-flue ribs + top/bottom rims creating recessed thermal face panel
        rim = 0.065
        add_tj_box(bm, tx1 - 0.045, tx1, ty0, ty1, z_c - hw, z_c - hw + rim, MAT_OPUS_RED)
        add_tj_box(bm, tx1 - 0.045, tx1, ty0, ty1, z_c + hw - rim, z_c + hw, MAT_OPUS_RED)
        add_tj_box(bm, tx1 - 0.045, tx1, ty0, ty0 + 0.055, z_c - hw + rim, z_c + hw - rim, MAT_OPUS_RED)
        add_tj_box(bm, tx1 - 0.045, tx1, ty1 - 0.055, ty1, z_c - hw + rim, z_c + hw - rim, MAT_OPUS_RED)

        # Bronze wall-clamping T-cramps on both sides of the flue tile every 2 courses
        if i % 2 == 1:
            for sgn in (-1.0, 1.0):
                cz_cl = z_c + sgn * (hw + 0.03)
                add_tj_box(bm, x_wall - 0.02, tx1 - 0.02, tmid - 0.018, tmid + 0.018, min(cz_cl, cz_cl + sgn * 0.06), max(cz_cl, cz_cl + sgn * 0.06), MAT_BRONZE)
                add_tj_box(bm, tx1 - 0.035, tx1 + 0.012, tmid - 0.052, tmid + 0.052, min(z_c + sgn * (hw - 0.04), cz_cl + sgn * 0.04), max(z_c + sgn * (hw - 0.04), cz_cl + sgn * 0.04), MAT_BRONZE)

    # Flush terracotta damper mounting bezel backing when skip_range is active (keeps X <= -35.40!)
    if skip_range is not None:
        ys0, ys1 = skip_range
        add_tj_box(bm, x_wall - 0.02, x_wall + 0.14, ys0 - 0.04, ys1 + 0.04, z_c - 0.42, z_c + 0.42, MAT_WEATHERED, bevel=0.01)

    # Upper cast-bronze slotted steam exhaust vent grille at top of tubuli stack (Y = y_top .. y_top + 0.50)
    gy0, gy1 = y_top + 0.02, y_top + 0.50
    gx1 = x_wall + depth_tile + 0.02
    add_tj_box(bm, x_wall, gx1, gy0, gy0 + 0.055, z_c - hw - 0.02, z_c + hw + 0.02, MAT_BRONZE)
    add_tj_box(bm, x_wall, gx1, gy1 - 0.055, gy1, z_c - hw - 0.02, z_c + hw + 0.02, MAT_BRONZE)
    add_tj_box(bm, x_wall, gx1, gy0, gy1, z_c - hw - 0.02, z_c - hw + 0.04, MAT_BRONZE)
    add_tj_box(bm, x_wall, gx1, gy0, gy1, z_c + hw - 0.04, z_c + hw + 0.02, MAT_BRONZE)
    for k in range(5):
        gz = z_c - hw + 0.09 + k * ((tile_w - 0.18) / 4.0)
        add_tj_box(bm, gx1 - 0.045, gx1 - 0.005, gy0 + 0.04, gy1 - 0.04, gz - 0.016, gz + 0.016, MAT_BRONZE)


def _add_coffered_laconicum_dome(bm, cx, cz, spring_y, r_in=2.70, r_oculus=0.92, coffer_depth=0.12, shell_t=0.28, x_clip_max=-35.56):
    """
    GENUINE 3D COFFERED HEMISPHERICAL DOME for the Laconicum Dry Sweat Rotunda:
      - Single watertight closed solid backing dome shell (r_back = r_in + coffer_depth .. r_out),
        strictly inward inner normals & outward outer normals, zero open boundary edges!
      - 12 radial 3D meridian ribs projecting inward to r_in,
      - 3 concentric 3D ring ribs (+ oculus collar band) carving 36 deep sunken coffers!
      - Clamps outer shell radially behind `x_clip_max` while keeping r_out_eff strictly > r_back everywhere!
    Returns `oc_y` (Y height of the open circular daylight oculus throat).
    """
    r_back = r_in + coffer_depth
    r_out = r_back + shell_t
    max_phi = math.acos(r_oculus / r_in)
    oc_y = spring_y + r_in * math.sin(max_phi)

    u_segs = 24
    v_steps = 6

    # 1. Single closed watertight thick annular dome shell (inner=MAT_VAULT, outer=MAT_LIMESTONE)
    bm_d = bmesh.new()
    in_grid, out_grid = [], []
    for v in range(v_steps + 1):
        phi = max_phi * (v / v_steps)
        cp, sp = math.cos(phi), math.sin(phi)
        row_i, row_o = [], []
        for u in range(u_segs):
            ua = 2.0 * math.pi * (u / u_segs)
            cu, su = math.cos(ua), math.sin(ua)
            r_out_eff = r_out
            if cp * cu > 1e-4:
                r_lim = (x_clip_max - cx) / (cp * cu)
                if r_lim < r_out_eff:
                    r_out_eff = max(r_back + 0.04, r_lim)
            row_i.append(bm_d.verts.new(tj(cx + r_back * cp * cu,    spring_y + r_back * sp,    cz + r_back * cp * su)))
            row_o.append(bm_d.verts.new(tj(cx + r_out_eff * cp * cu, spring_y + r_out_eff * sp, cz + r_out_eff * cp * su)))
        in_grid.append(row_i)
        out_grid.append(row_o)

    for v in range(v_steps):
        for u in range(u_segs):
            nu = (u + 1) % u_segs
            fi = bm_d.faces.new((in_grid[v][u], in_grid[v + 1][u], in_grid[v + 1][nu], in_grid[v][nu]))
            fi.material_index = MAT_VAULT
            fo = bm_d.faces.new((out_grid[v][u], out_grid[v][nu], out_grid[v + 1][nu], out_grid[v + 1][u]))
            fo.material_index = MAT_LIMESTONE

    # Bottom springing closure ring (phi = 0) & top oculus throat closure ring (phi = max_phi)
    for u in range(u_segs):
        nu = (u + 1) % u_segs
        fb = bm_d.faces.new((in_grid[0][u], in_grid[0][nu], out_grid[0][nu], out_grid[0][u]))
        fb.material_index = MAT_LIMESTONE
        ft = bm_d.faces.new((in_grid[v_steps][nu], in_grid[v_steps][u], out_grid[v_steps][u], out_grid[v_steps][nu]))
        ft.material_index = MAT_FRIEZE

    merge_bm_multimat(bm, bm_d)

    # 2. 12 Radial 3D Meridian Ribs projecting inward from r_back+0.02 down to r_in (carving deep coffers!)
    n_meridians = 12
    rib_half_w = 0.088
    r_rib_out = r_back + 0.02
    for m in range(n_meridians):
        ua = 2.0 * math.pi * (m / n_meridians)
        bm_r = bmesh.new()
        il, ir, ol, or_ = [], [], [], []
        for v in range(v_steps + 1):
            phi = max_phi * (v / v_steps)
            cp, sp = math.cos(phi), math.sin(phi)
            du = min(0.095, rib_half_w / max(0.88, r_in * cp))
            cl, sl = math.cos(ua - du), math.sin(ua - du)
            cr, sr = math.cos(ua + du), math.sin(ua + du)
            il.append(bm_r.verts.new(tj(cx + r_in * cp * cl,      spring_y + r_in * sp,      cz + r_in * cp * sl)))
            ir.append(bm_r.verts.new(tj(cx + r_in * cp * cr,      spring_y + r_in * sp,      cz + r_in * cp * sr)))
            ol.append(bm_r.verts.new(tj(cx + r_rib_out * cp * cl, spring_y + r_rib_out * sp, cz + r_rib_out * cp * sl)))
            or_.append(bm_r.verts.new(tj(cx + r_rib_out * cp * cr, spring_y + r_rib_out * sp, cz + r_rib_out * cp * sr)))

        for v in range(v_steps):
            for q in [
                (il[v], il[v + 1], ir[v + 1], ir[v]),
                (ol[v], or_[v], or_[v + 1], ol[v + 1]),
                (il[v], ol[v], ol[v + 1], il[v + 1]),
                (ir[v], ir[v + 1], or_[v + 1], or_[v]),
            ]:
                bm_r.faces.new(q)
        bm_r.faces.new((il[0], ir[0], or_[0], ol[0]))
        bm_r.faces.new((ir[-1], il[-1], ol[-1], or_[-1]))
        merge_bm(bm, bm_r, MAT_FRIEZE)

    # 3. 3 Concentric 3D Ring Ribs (+ oculus collar rim) completing the 36 sunken coffer pockets!
    ring_specs = [
        (0.28, 0.038, MAT_FRIEZE),  # concentric ring rib 1
        (0.58, 0.036, MAT_FRIEZE),  # concentric ring rib 2
        (0.86, 0.035, MAT_FRIEZE),  # concentric ring rib 3
        (0.97, 0.030, MAT_FRIEZE),  # oculus inner rim ring
    ]
    for (p_frac, dphi, r_mat) in ring_specs:
        p0 = max(0.0, max_phi * p_frac - dphi)
        p1 = min(max_phi, max_phi * p_frac + dphi)
        cp0, sp0 = math.cos(p0), math.sin(p0)
        cp1, sp1 = math.cos(p1), math.sin(p1)
        bm_ring = bmesh.new()
        v_ib, v_it, v_ob, v_ot = [], [], [], []
        for u in range(u_segs):
            ua = 2.0 * math.pi * (u / u_segs)
            cu, su = math.cos(ua), math.sin(ua)
            v_ib.append(bm_ring.verts.new(tj(cx + r_in * cp0 * cu,      spring_y + r_in * sp0,      cz + r_in * cp0 * su)))
            v_it.append(bm_ring.verts.new(tj(cx + r_in * cp1 * cu,      spring_y + r_in * sp1,      cz + r_in * cp1 * su)))
            v_ob.append(bm_ring.verts.new(tj(cx + r_rib_out * cp0 * cu, spring_y + r_rib_out * sp0, cz + r_rib_out * cp0 * su)))
            v_ot.append(bm_ring.verts.new(tj(cx + r_rib_out * cp1 * cu, spring_y + r_rib_out * sp1, cz + r_rib_out * cp1 * su)))
        for u in range(u_segs):
            nu = (u + 1) % u_segs
            for q in [
                (v_ib[u], v_it[u], v_it[nu], v_ib[nu]),
                (v_ob[u], v_ob[nu], v_ot[nu], v_ot[u]),
                (v_ib[u], v_ib[nu], v_ob[nu], v_ob[u]),
                (v_it[nu], v_it[u], v_ot[u], v_ot[nu]),
            ]:
                bm_ring.faces.new(q)
        merge_bm(bm, bm_ring, r_mat)

    return oc_y


def _add_conical_ring_roof(bm, cx, cz, r_outer, r_inner, y_eave, y_top, thickness=0.20, segs=24, n_imbrices=12, x_clip_max=-35.62):
    """
    Watertight conical terracotta drum roof with radiating 3D imbrex ridge ribs & exposed cedar rafter tails,
    cleanly flashed against the adjacent Caldarium West masonry wall at `x_clip_max`!
    """
    bm_c = bmesh.new()
    ot, ob, it, ib = [], [], [], []
    for i in range(segs):
        ang = 2.0 * math.pi * (i / segs)
        ca, sa = math.cos(ang), math.sin(ang)
        r_eff = r_outer
        if ca > 1e-4:
            r_lim = (x_clip_max - cx) / ca
            if r_lim < r_eff:
                r_eff = max(r_inner + 0.15, r_lim)
        t_eff = (r_outer - r_eff) / max(0.1, r_outer - r_inner)
        ye_eff = y_eave + (y_top - y_eave) * t_eff
        ot.append(bm_c.verts.new(tj(cx + r_eff * ca,   ye_eff,             cz + r_eff * sa)))
        ob.append(bm_c.verts.new(tj(cx + r_eff * ca,   ye_eff - thickness, cz + r_eff * sa)))
        it.append(bm_c.verts.new(tj(cx + r_inner * ca, y_top,              cz + r_inner * sa)))
        ib.append(bm_c.verts.new(tj(cx + r_inner * ca, y_top - thickness,  cz + r_inner * sa)))
    for i in range(segs):
        ni = (i + 1) % segs
        bm_c.faces.new((ot[i], ot[ni], it[ni], it[i]))
        bm_c.faces.new((ib[i], ib[ni], ob[ni], ob[i]))
        bm_c.faces.new((ob[i], ob[ni], ot[ni], ot[i]))
        bm_c.faces.new((it[i], it[ni], ib[ni], ib[i]))
    merge_bm(bm, bm_c, MAT_ROOF_TILE)

    # 12 Radiating 3D half-round imbrex tile ridges & exposed cedar rafter tails (clipped cleanly at x_clip_max!)
    for i in range(n_imbrices):
        ang = 2.0 * math.pi * (i / n_imbrices)
        ca, sa = math.cos(ang), math.sin(ang)
        r_eff = r_outer + 0.03
        if ca > 1e-4:
            r_lim = (x_clip_max - cx) / ca
            if r_lim < r_eff:
                r_eff = max(r_inner + 0.18, r_lim)
        t_eff = (r_outer - r_eff) / max(0.1, r_outer - r_inner)
        ye_eff = y_eave + (y_top - y_eave) * t_eff
        p_in = (cx + (r_inner + 0.04) * ca, y_top + 0.04, cz + (r_inner + 0.04) * sa)
        p_out = (cx + r_eff * ca, ye_eff + 0.04, cz + r_eff * sa)
        add_tj_beam_3d(bm, p_in, p_out, 0.062, 0.055, MAT_ROOF_TILE)

        # Exposed cedar rafter tail strictly on free exterior arc (clear of Caldarium wall!)
        if cx + (r_outer + 0.08) * ca < x_clip_max - 0.10:
            r_r0 = r_outer - 0.52
            r_r1 = r_outer + 0.08
            t0 = (r_outer - r_r0) / max(0.1, r_outer - r_inner)
            y_r0 = y_eave + (y_top - y_eave) * t0 - thickness - 0.06
            y_r1 = y_eave - thickness - 0.06
            add_tj_beam_3d(bm, (cx + r_r0 * ca, y_r0, cz + r_r0 * sa), (cx + r_r1 * ca, y_r1, cz + r_r1 * sa), 0.055, 0.068, MAT_WOOD)


# ==============================================================================
# MAIN WING BUILDER: WEST BATHS
# ==============================================================================

def build_west_baths():
    bm = bmesh.new()

    # ==========================================================================
    # PART A: CIRCULAR BATH HALL (FRIGIDARIUM) — X[-24.4..-14.0], Z[-5.6..+5.6]
    # ==========================================================================
    cb_cx, cb_cz = -19.2, 0.0
    cb_r = 3.35
    cb_floor = -1.20
    cb_h = 5.60

    # 1. Seamless watertight flagstone floor with smooth circular pool cutout (zero z-fighting!)
    _add_circular_cutout_floor(bm, cb_cx, cb_cz, -24.40, -13.95, -5.65, 5.65, cb_r + 0.02, -0.35, 0.0, segs=28, mat_idx=MAT_FLAGSTONE)

    # Carved stone perimeter drainage gutters + bronze slotted grates along North & South walls
    for sgn_z in (-1.0, 1.0):
        gz0 = sgn_z * 5.36
        gz1 = sgn_z * 5.52
        zlo, zhi = min(gz0, gz1), max(gz0, gz1)
        for (x0, x1) in [(-23.2, -20.25), (-18.15, -15.2)]:
            add_tj_box(bm, x0, x1, -0.01, 0.022, zlo, zhi, MAT_WEATHERED)
            mid_x = 0.5 * (x0 + x1)
            add_tj_box(bm, mid_x - 0.36, mid_x + 0.36, 0.012, 0.028, zlo + 0.025, zhi - 0.025, MAT_LEAD)
            for k in range(5):
                gx = mid_x - 0.28 + k * 0.14
                add_tj_box(bm, gx - 0.016, gx + 0.016, 0.020, 0.034, zlo + 0.02, zhi - 0.02, MAT_BRONZE)

    # Circular narrow perimeter stone drainage channel surrounding the pool coping curb
    add_tj_annular_ring(bm, cb_cx, cb_cz, -0.01, 0.016, cb_r + 0.36, cb_r + 0.52, 24, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    for deg in (45.0, 135.0, 225.0, 315.0):
        ang = math.radians(deg)
        gx = cb_cx + (cb_r + 0.44) * math.cos(ang)
        gz = cb_cz + (cb_r + 0.44) * math.sin(ang)
        add_tj_cyl(bm, gx, 0.008, 0.024, gz, 0.09, 0.09, 8, MAT_BRONZE)

    # 2. Circular Pool Basin (floorY = -1.20), Molded Overhanging Coping Rim, 4 East Steps & Lead Floor Drain
    add_tj_cyl(bm, cb_cx, cb_floor - 0.28, cb_floor, cb_cz, cb_r + 0.32, cb_r + 0.32, 24, MAT_WEATHERED)
    add_tj_annular_ring(bm, cb_cx, cb_cz, cb_floor - 0.005, cb_floor + 0.022, cb_r - 0.10, cb_r + 0.02, 24, 0.0, 2.0 * math.pi, MAT_LEAD)
    add_tj_annular_ring(bm, cb_cx, cb_cz, cb_floor, 0.0, cb_r, cb_r + 0.36, 24, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    add_tj_annular_ring(bm, cb_cx, cb_cz, 0.0, 0.075, cb_r - 0.01, cb_r + 0.38, 24, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    add_tj_annular_ring(bm, cb_cx, cb_cz, 0.075, 0.150, cb_r - 0.045, cb_r + 0.34, 24, 0.0, 2.0 * math.pi, MAT_LIMESTONE)

    # 4 Beveled Concentric East Entry Steps (weathered risers + proud overhanging limestone bullnose treads!)
    for s in range(4):
        sr_out = cb_r - s * 0.26
        sr_in = sr_out - 0.26
        sy_top = -(s + 1) * (abs(cb_floor) / 4.6)
        add_tj_annular_ring(bm, cb_cx, cb_cz, cb_floor, sy_top - 0.045, sr_in, sr_out, 12, -0.68, 0.68, MAT_WEATHERED)
        add_tj_annular_ring(bm, cb_cx, cb_cz, sy_top - 0.045, sy_top, sr_in - 0.025, sr_out + 0.01, 12, -0.70, 0.70, MAT_LIMESTONE)

    # Mendip-lead floor drain ring (MAT_LEAD) + 3D slotted bronze drain grate (MAT_BRONZE)!
    dr_x, dr_z = cb_cx - 0.55, cb_cz + 0.35
    add_tj_annular_ring(bm, dr_x, dr_z, cb_floor, cb_floor + 0.14, 0.42, 0.64, 16, 0.0, 2.0 * math.pi, MAT_LEAD)
    add_tj_annular_ring(bm, dr_x, dr_z, cb_floor + 0.09, cb_floor + 0.15, 0.36, 0.44, 14, 0.0, 2.0 * math.pi, MAT_BRONZE)
    add_tj_cyl(bm, dr_x, cb_floor, cb_floor + 0.05, dr_z, 0.42, 0.42, 14, MAT_LEAD)
    for k in range(-2, 3):
        off = k * 0.14
        half_len = math.sqrt(max(0.02, 0.38 * 0.38 - off * off))
        add_tj_box(bm, dr_x - half_len, dr_x + half_len, cb_floor + 0.095, cb_floor + 0.135, dr_z + off - 0.018, dr_z + off + 0.018, MAT_BRONZE)
    add_tj_box(bm, dr_x - 0.022, dr_x + 0.022, cb_floor + 0.095, cb_floor + 0.138, dr_z - 0.38, dr_z + 0.38, MAT_BRONZE)

    # Carved Bath-stone Fountain Pedestal framing the West cold lion_spout at (-22.62, 0.62, 0.0)
    add_tj_box(bm, -23.08, -22.64, 0.0, 0.16, -0.44, 0.44, MAT_WEATHERED)
    add_tj_box(bm, -23.02, -22.66, 0.16, 0.94, -0.38, 0.38, MAT_LIMESTONE, bevel=0.012)
    add_tj_box(bm, -23.08, -22.60, 0.94, 1.08, -0.45, 0.45, MAT_FRIEZE)
    add_tj_lathe(
        bm, -22.84, 0.0,
        [(0.18, 1.08), (0.12, 1.20), (0.16, 1.30), (0.01, 1.40)],
        segs=8, mat_idx=MAT_FRIEZE,
    )

    # 3. Circular Bath Walls, Recessed Statue Aedicula Niches, 4 Monumental Corner Pilasters & Dentilled Cornice
    for (sgn_z, face_in) in [(-1.0, "+z"), (1.0, "-z")]:
        z_in = sgn_z * 5.55
        z_out = sgn_z * 5.95
        zlo, zhi = min(z_in, z_out), max(z_in, z_out)
        add_tj_box(bm, -24.16, -20.00, 0.0, cb_h, zlo, zhi, MAT_LIMESTONE)
        add_tj_box(bm, -18.40, -14.12, 0.0, cb_h, zlo, zhi, MAT_LIMESTONE)
        add_tj_box(bm, -20.00, -18.40, 3.70, cb_h, zlo, zhi, MAT_LIMESTONE)
        zb0 = sgn_z * 5.82
        zb1 = sgn_z * 6.24
        add_tj_box(bm, -20.15, -18.25, 0.0, 4.10, min(zb0, zb1), max(zb0, zb1), MAT_LIMESTONE)
        add_tj_box(bm, -20.22, -18.18, 4.05, 4.22, min(zb0, zb1) - 0.04, max(zb0, zb1) + 0.04, MAT_FRIEZE)

        z_d0 = z_in
        z_d1 = z_in - sgn_z * 0.045
        for (dx0, dx1) in [(-23.45, -20.02), (-18.38, -14.95)]:
            add_tj_box(bm, dx0, dx1, 0.0, 0.92, min(z_d0, z_d1), max(z_d0, z_d1), MAT_WEATHERED)
            add_tj_box(bm, dx0, dx1, 0.92, 1.04, min(z_d0, z_in - sgn_z * 0.08), max(z_d0, z_in - sgn_z * 0.08), MAT_FRIEZE)

        add_tj_wall_niche(bm, cb_cx, 0.0, sgn_z * 5.82, face_in, w=1.48, h=2.95, d=0.32)

        for px_e in (-21.35, -17.05):
            _add_engaged_pilaster(bm, px_e, z_in, 0.0, 5.08, face_in, half_w=0.22, depth=0.14, flutes=2)

        add_tj_molded_cornice(
            bm, "x", z_in, -24.15, -14.20, 5.05, 0.55,
            proj_dir=(1 if sgn_z < 0 else -1), depth=0.38, with_dentils=True, dentil_spacing=0.46,
        )

        add_tj_box(bm, -24.16, -14.12, cb_h, 8.88, zlo, zhi, MAT_LIMESTONE)
        for ex_p in (-22.6, -19.2, -15.8):
            add_tj_box(bm, ex_p - 0.28, ex_p + 0.28, 0.0, 8.55, min(z_out, z_out + sgn_z * 0.14), max(z_out, z_out + sgn_z * 0.14), MAT_WEATHERED)
        add_tj_molded_cornice(
            bm, "x", z_out, -24.16, -14.12, 8.42, 0.44,
            proj_dir=(-1 if sgn_z < 0 else 1), depth=0.34, with_dentils=True, dentil_spacing=0.60,
        )

    # 4 Monumental Corner Pilasters (exact coordinates from blueprint / original!)
    for (px, pz) in [(-23.8, -5.1), (-23.8, 5.1), (-14.6, -5.1), (-14.6, 5.1)]:
        _add_corner_pilaster(bm, px, pz, 0.0, cb_h, half_w=0.38)

    # West dividing wall between Circular Bath & West Caldarium (X[-24.65..-24.15]) with exact door_caldarium cutout!
    add_tj_box(bm, -24.65, -24.15, 0.0, cb_h, -6.55, -0.84, MAT_LIMESTONE)
    add_tj_box(bm, -24.65, -24.15, 0.0, cb_h,  0.84,  6.55, MAT_LIMESTONE)
    add_tj_box(bm, -24.65, -24.15, 2.66, cb_h, -0.86,  0.86, MAT_LIMESTONE)
    for (df_x, sgn_d) in [(-24.15, 1.0), (-24.65, -1.0)]:
        xa, xb = min(df_x, df_x + sgn_d * 0.12), max(df_x, df_x + sgn_d * 0.12)
        add_tj_box(bm, xa, xb, 0.0, 2.74, -1.06, -0.84, MAT_FRIEZE)
        add_tj_box(bm, xa, xb, 0.0, 2.74,  0.84,  1.06, MAT_FRIEZE)
        add_tj_box(bm, min(df_x, df_x + sgn_d * 0.18), max(df_x, df_x + sgn_d * 0.18), 2.66, 2.94, -1.16, 1.16, MAT_FRIEZE)
        add_tj_box(bm, min(df_x, df_x + sgn_d * 0.24), max(df_x, df_x + sgn_d * 0.24), 2.94, 3.10, -1.24, 1.24, MAT_LIMESTONE)
    add_tj_molded_cornice(bm, "z", -24.15, -5.55, 5.55, 5.05, 0.55, proj_dir=1, depth=0.34, with_dentils=True, dentil_spacing=0.48)

    # 4. Circular Bath True 3D Coffered Barrel Vault, Skylight Lantern & 3D Imbrex-Ridged Terracotta Gable Roof
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -24.40, -20.60, spring_y=5.40, r_inner=5.60, thickness=0.46,
        theta0=0.0, theta1=math.pi, segs_arc=10, n_bays=1, coffers_per_bay=3,
        coffer_arc_rows=4, coffer_depth=0.14, rib_positions=(-24.10, -20.60),
        mat_vault=MAT_VAULT, mat_rib=MAT_LIMESTONE, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -17.60, -14.10, spring_y=5.40, r_inner=5.60, thickness=0.46,
        theta0=0.0, theta1=math.pi, segs_arc=10, n_bays=1, coffers_per_bay=3,
        coffer_arc_rows=4, coffer_depth=0.14, rib_positions=(-17.60, -14.30),
        mat_vault=MAT_VAULT, mat_rib=MAT_LIMESTONE, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -20.60, -17.60, spring_y=5.40, r_inner=5.60, thickness=0.46,
        theta0=0.0, theta1=0.96, segs_arc=6, n_bays=1, coffers_per_bay=2,
        coffer_arc_rows=2, coffer_depth=0.14, mat_vault=MAT_VAULT, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -20.60, -17.60, spring_y=5.40, r_inner=5.60, thickness=0.46,
        theta0=math.pi - 0.96, theta1=math.pi, segs_arc=6, n_bays=1, coffers_per_bay=2,
        coffer_arc_rows=2, coffer_depth=0.14, mat_vault=MAT_VAULT, mat_outer=MAT_LIMESTONE,
    )
    for lx in (-22.2, -16.2):
        add_tj_cyl(bm, lx, 5.58, 11.02, 0.0, 0.018, 0.018, 6, MAT_BRONZE)
        add_tj_cyl(bm, lx, 10.88, 11.06, 0.0, 0.11, 0.08, 8, MAT_BRONZE)

    _add_skylight_lantern(bm, -20.60, -17.60, z_half=3.18, y_curb_bot=9.95, y_curb_top=12.42, n_mullions_x=3, n_mullions_z=2)

    cb_ye, cb_yr, cb_zr = 9.05, 12.65, 6.25
    for (rx0, rx1) in [(-24.45, -20.60), (-17.60, -14.15)]:
        add_tj_tiled_roof_slope(
            bm, rx0, rx1, -cb_zr, 0.0, cb_ye, cb_yr,
            slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
            with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=True,
        )
        add_tj_tiled_roof_slope(
            bm, rx0, rx1, 0.0, cb_zr, cb_yr, cb_ye,
            slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
            with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=False,
        )
    y_cb_sky = cb_yr - (cb_yr - cb_ye) * (3.22 / cb_zr)
    add_tj_tiled_roof_slope(
        bm, -20.60, -17.60, -cb_zr, -3.22, cb_ye, y_cb_sky,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, -20.60, -17.60, 3.22, cb_zr, y_cb_sky, cb_ye,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=False,
    )

    add_tj_box(bm, -24.65, -24.15, cb_h, 9.45, -6.55, 6.55, MAT_LIMESTONE)
    _add_gable_triangle(bm, -24.65, -24.15, 6.65, 9.40, 13.28, MAT_LIMESTONE)
    add_tj_beam_3d(bm, (-24.12, 9.45, -6.75), (-24.12, 13.34, 0.0), 0.14, 0.12, MAT_FRIEZE)
    add_tj_beam_3d(bm, (-24.12, 13.34, 0.0), (-24.12, 9.45, 6.75), 0.14, 0.12, MAT_FRIEZE)
    _add_acroterion(bm, -24.16, 13.34, 0.0, scale=0.88)

    # ==========================================================================
    # PART B: WEST CALDARIUM (HOT STEAM CHAMBER) — X[-35.6..-24.4], Z[-6.2..+6.2]
    # ==========================================================================
    cald_h = 5.40

    # 1. Disjoint Flagstone Floor Slabs inset 0.03m behind pool retaining walls (zero coplanar pool-wall bands!)
    add_tj_box(bm, -35.56, -24.40, -0.35, 0.0, -6.20, -5.23, MAT_FLAGSTONE)
    add_tj_box(bm, -35.56, -34.23, -0.35, 0.0, -5.23,  6.20, MAT_FLAGSTONE)
    add_tj_box(bm, -29.77, -24.40, -0.35, 0.0, -5.23,  2.17, MAT_FLAGSTONE)
    add_tj_box(bm, -34.23, -29.77, -0.35, 0.0, -1.17,  2.17, MAT_FLAGSTONE)
    add_tj_box(bm, -34.23, -31.43, -0.35, 0.0,  2.17,  6.20, MAT_FLAGSTONE)
    add_tj_box(bm, -26.57, -24.40, -0.35, 0.0,  2.17,  6.20, MAT_FLAGSTONE)

    # 2. Twin Hot Plunge Pools with Hammered Mendip-Lead Basins, Molded Stone Coping Lips & Beveled Steps
    def add_hot_plunge_pool(x0, x1, z0, z1, fy, step_side, open_south=False):
        add_tj_box(bm, x0 - 0.16, x1 + 0.16, fy - 0.25, fy, z0 - 0.16, z1 + 0.16, MAT_LEAD)
        for ix in range(1, 4):
            sx = x0 + (x1 - x0) * (ix / 4.0)
            add_tj_box(bm, sx - 0.02, sx + 0.02, fy - 0.005, fy + 0.022, z0 + 0.08, z1 - 0.08, MAT_LEAD)
        for iz in range(1, 3):
            sz = z0 + (z1 - z0) * (iz / 3.0)
            add_tj_box(bm, x0 + 0.08, x1 - 0.08, fy - 0.005, fy + 0.022, sz - 0.02, sz + 0.02, MAT_LEAD)

        curbs = [
            (x0 - 0.24, x1 + 0.24, z0 - 0.24, z0),
            (x0 - 0.24, x0,        z0,        z1),
            (x1,        x1 + 0.24, z0,        z1),
        ]
        if not open_south:
            curbs.append((x0 - 0.24, x1 + 0.24, z1, z1 + 0.24))
        for (cx0, cx1, cz0, cz1) in curbs:
            add_tj_box(bm, cx0, cx1, fy, 0.06, cz0, cz1, MAT_WEATHERED)
            add_tj_box(bm, cx0 - 0.015, cx1 + 0.015, 0.06, 0.135, cz0 - 0.015, cz1 + 0.015, MAT_LIMESTONE, bevel=0.015)

        for s in range(3):
            sy = -(s + 1) * (abs(fy) / 3.6)
            if step_side == "east":
                sx0, sx1 = x1 - (s + 1) * 0.32, x1 - s * 0.32
                add_tj_box(bm, sx0, sx1, fy, sy - 0.04, z0 + 0.38, z1 - 0.38, MAT_WEATHERED)
                add_tj_box(bm, sx0 - 0.025, sx1 + 0.01, sy - 0.04, sy, z0 + 0.36, z1 - 0.36, MAT_LIMESTONE, bevel=0.012)
            elif step_side == "north":
                sz0, sz1 = z0 + s * 0.32, z0 + (s + 1) * 0.32
                add_tj_box(bm, x0 + 0.38, x1 - 0.38, fy, sy - 0.04, sz0, sz1, MAT_WEATHERED)
                add_tj_box(bm, x0 + 0.36, x1 - 0.36, sy - 0.04, sy, sz0 - 0.01, sz1 + 0.025, MAT_LIMESTONE, bevel=0.012)

    add_hot_plunge_pool(-34.2, -29.8, -5.2, -1.2, -1.0, "east", open_south=False)
    add_hot_plunge_pool(-31.4, -26.6,  2.2,  6.2, -1.0, "north", open_south=True)

    add_tj_box(bm, -34.48, -34.22, 0.12, 0.44, -3.45, -2.95, MAT_FRIEZE)
    add_tj_beam_3d(bm, (-34.26, 0.28, -3.20), (-33.96, 0.22, -3.20), 0.04, 0.04, MAT_BRONZE)
    add_tj_box(bm, -31.68, -31.42, 0.12, 0.44, 3.95, 4.45, MAT_FRIEZE)
    add_tj_beam_3d(bm, (-31.46, 0.28, 4.20), (-31.16, 0.22, 4.20), 0.04, 0.04, MAT_BRONZE)

    # 3. West Caldarium Walls (stopping cleanly at X=-35.56 & -24.64 so West/East gable walls own corners!)
    add_tj_box(bm, -35.56, -26.82, 0.0, cald_h, -6.55, -6.15, MAT_LIMESTONE)
    add_tj_box(bm, -26.85, -25.15, 2.66, cald_h, -6.55, -6.15, MAT_LIMESTONE)
    add_tj_box(bm, -25.18, -24.64, 0.0, cald_h, -6.55, -6.15, MAT_LIMESTONE)
    add_tj_box(bm, -27.02, -26.82, 0.0, 2.74, -6.15, -6.04, MAT_FRIEZE)
    add_tj_box(bm, -25.18, -24.98, 0.0, 2.74, -6.15, -6.04, MAT_FRIEZE)
    add_tj_box(bm, -27.10, -24.90, 2.66, 2.94, -6.15, -5.98, MAT_FRIEZE)

    add_tj_box(bm, -35.55, -27.06, 0.0, 2.36, -6.15, -6.07, MAT_OPUS_RED)
    add_tj_box(bm, -35.55, -27.06, 2.36, 2.50, -6.15, -6.02, MAT_FRIEZE)
    add_tj_box(bm, -35.56, -31.60, 0.0, cald_h, 6.15, 6.55, MAT_LIMESTONE)
    add_tj_box(bm, -26.40, -24.64, 0.0, cald_h, 6.15, 6.55, MAT_LIMESTONE)
    add_tj_box(bm, -35.55, -31.62, 0.0, 2.36, 6.07, 6.15, MAT_OPUS_RED)
    add_tj_box(bm, -35.55, -31.62, 2.36, 2.50, 6.02, 6.15, MAT_FRIEZE)
    add_tj_box(bm, -26.38, -24.65, 0.0, 2.36, 6.07, 6.15, MAT_OPUS_RED)
    add_tj_box(bm, -26.38, -24.65, 2.36, 2.50, 6.02, 6.15, MAT_FRIEZE)
    for (dz0, dz1) in [(-6.12, -1.10), (1.10, 6.12)]:
        add_tj_box(bm, -24.73, -24.65, 0.0, 2.36, dz0, dz1, MAT_OPUS_RED)
        add_tj_box(bm, -24.78, -24.65, 2.36, 2.50, dz0, dz1, MAT_FRIEZE)

    # South Semicircular Hot-Plunge Apse ((-29.0, 6.2, "-z", R=2.6, floor_y=-1.0, with_bench=False))
    add_tj_arch_bay(bm, -29.0, 6.35, "x", span_clear=5.20, thickness=0.45, spring_y=3.20, top_y=cald_h, segs=11)
    add_tj_half_dome_apse(
        bm, -29.0, 6.20, "-z", radius=2.60, wall_h=3.60, floor_y=-1.0,
        with_bench=False, with_ribs=True, with_roof_cap=True, mat_wall=MAT_OPUS_RED,
    )
    apse_lead_pts = [(-29.0, 6.20)]
    for i in range(13):
        ang = math.pi * (i / 12.0)
        apse_lead_pts.append((-29.0 + 2.58 * math.cos(ang), 6.20 + 2.58 * math.sin(ang)))
    add_tj_quad_prism(bm, apse_lead_pts, -1.03, -0.995, MAT_LEAD)

    # West Heated Wall (X=-35.95..-35.55) with Keyed Arched Portal into Laconicum (-35.75, 1.8) + 3D Box-Flue Tubuli!
    add_tj_box(bm, -35.95, -35.55, 0.0, cald_h, -6.55, 0.50, MAT_LIMESTONE)
    add_tj_box(bm, -35.95, -35.55, 0.0, cald_h,  3.10, 6.55, MAT_LIMESTONE)
    add_tj_arch_bay(bm, -35.75, 1.80, "z", span_clear=2.60, thickness=0.45, spring_y=2.80, top_y=cald_h, segs=9)
    add_tj_box(bm, -35.55, -35.47, 0.0, 2.36, 3.25, 6.12, MAT_OPUS_RED)
    add_tj_box(bm, -35.55, -35.42, 2.36, 2.50, 3.25, 6.12, MAT_FRIEZE)
    add_tj_box(bm, -35.55, -35.42, 0.0, 0.24, -6.12, 0.42, MAT_WEATHERED)

    _add_tubuli_column(bm, -35.55, -4.40, y_bot=0.22, y_top=4.34, skip_range=None)
    _add_tubuli_column(bm, -35.55, -3.00, y_bot=0.22, y_top=4.34, skip_range=(1.18, 2.12))
    _add_tubuli_column(bm, -35.55, -1.60, y_bot=0.22, y_top=4.34, skip_range=None)

    for px_c in (-34.2, -31.5, -28.2):
        _add_engaged_pilaster(bm, px_c, -6.15, 0.0, 4.88, "+z", half_w=0.24, depth=0.14, flutes=2)
    for px_c in (-34.2, -31.95, -26.05):
        _add_engaged_pilaster(bm, px_c,  6.15, 0.0, 4.88, "-z", half_w=0.24, depth=0.14, flutes=2)
    for pz_c in (-5.35, -0.35, 3.45, 5.45):
        _add_engaged_pilaster(bm, -35.55, pz_c, 0.0, 4.88, "+x", half_w=0.22, depth=0.14, flutes=2)
    for pz_c in (-5.20, -2.00, 2.00, 5.20):
        _add_engaged_pilaster(bm, -24.65, pz_c, 0.0, 4.88, "-x", half_w=0.22, depth=0.14, flutes=2)

    add_tj_molded_cornice(bm, "x", -6.15, -35.55, -24.65, 4.86, 0.54, proj_dir=+1, depth=0.36, with_dentils=True, dentil_spacing=0.48)
    add_tj_molded_cornice(bm, "x",  6.15, -35.55, -24.65, 4.86, 0.54, proj_dir=-1, depth=0.36, with_dentils=True, dentil_spacing=0.48)
    add_tj_molded_cornice(bm, "z", -35.55, -6.15,  6.15,  4.86, 0.54, proj_dir=+1, depth=0.34, with_dentils=True, dentil_spacing=0.48)
    add_tj_molded_cornice(bm, "z", -24.65, -6.15,  6.15,  4.86, 0.54, proj_dir=-1, depth=0.34, with_dentils=True, dentil_spacing=0.48)

    for sgn_z in (-1.0, 1.0):
        z_in = sgn_z * 6.15
        z_out = sgn_z * 6.55
        add_tj_box(bm, -35.56, -24.64, cald_h, 9.30, min(z_in, z_out), max(z_in, z_out), MAT_LIMESTONE)
        for ex_p in (-34.2, -31.5, -28.2, -25.2):
            add_tj_box(bm, ex_p - 0.28, ex_p + 0.28, 0.0, 8.95, min(z_out, z_out + sgn_z * 0.14), max(z_out, z_out + sgn_z * 0.14), MAT_WEATHERED)
        add_tj_molded_cornice(
            bm, "x", z_out, -35.56, -24.64, 8.84, 0.46,
            proj_dir=(-1 if sgn_z < 0 else 1), depth=0.36, with_dentils=True, dentil_spacing=0.60,
        )

    # 4. West Caldarium 3D Coffered Barrel Vault, Skylight Lantern & Full 3D Imbrex-Ridged Terracotta Gable Roof
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -35.65, -31.50, spring_y=5.20, r_inner=6.25, thickness=0.45,
        theta0=0.0, theta1=math.pi, segs_arc=10, n_bays=1, coffers_per_bay=3,
        coffer_arc_rows=4, coffer_depth=0.14, rib_positions=(-35.40, -31.50),
        mat_vault=MAT_VAULT, mat_rib=MAT_LIMESTONE, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -28.20, -24.40, spring_y=5.20, r_inner=6.25, thickness=0.45,
        theta0=0.0, theta1=math.pi, segs_arc=10, n_bays=1, coffers_per_bay=3,
        coffer_arc_rows=4, coffer_depth=0.14, rib_positions=(-28.20, -24.60),
        mat_vault=MAT_VAULT, mat_rib=MAT_LIMESTONE, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -31.50, -28.20, spring_y=5.20, r_inner=6.25, thickness=0.45,
        theta0=0.0, theta1=1.05, segs_arc=6, n_bays=1, coffers_per_bay=2,
        coffer_arc_rows=2, coffer_depth=0.14, mat_vault=MAT_VAULT, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -31.50, -28.20, spring_y=5.20, r_inner=6.25, thickness=0.45,
        theta0=math.pi - 1.05, theta1=math.pi, segs_arc=6, n_bays=1, coffers_per_bay=2,
        coffer_arc_rows=2, coffer_depth=0.14, mat_vault=MAT_VAULT, mat_outer=MAT_LIMESTONE,
    )

    _add_skylight_lantern(bm, -31.50, -28.20, z_half=3.14, y_curb_bot=10.50, y_curb_top=13.05, n_mullions_x=3, n_mullions_z=2)

    ca_ye, ca_yr, ca_zr = 9.45, 13.30, 6.85
    for (rx0, rx1) in [(-36.10, -31.50), (-28.20, -24.30)]:
        add_tj_tiled_roof_slope(
            bm, rx0, rx1, -ca_zr, 0.0, ca_ye, ca_yr,
            slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
            with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=True,
        )
        add_tj_tiled_roof_slope(
            bm, rx0, rx1, 0.0, ca_zr, ca_yr, ca_ye,
            slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
            with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=False,
        )
    y_ca_sky = ca_yr - (ca_yr - ca_ye) * (3.18 / ca_zr)
    add_tj_tiled_roof_slope(
        bm, -31.50, -28.20, -ca_zr, -3.18, ca_ye, y_ca_sky,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, -31.50, -28.20, 3.18, ca_zr, y_ca_sky, ca_ye,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=False,
    )

    add_tj_box(bm, -35.95, -35.55, cald_h, 9.45, -6.55, 6.55, MAT_LIMESTONE)
    _add_gable_triangle(bm, -35.95, -35.55, 6.72, 9.42, 13.28, MAT_LIMESTONE)
    add_tj_molded_cornice(bm, "z", -35.95, -6.65, 6.65, 8.95, 0.46, proj_dir=-1, depth=0.38, with_dentils=True, dentil_spacing=0.58)
    add_tj_beam_3d(bm, (-36.12, 9.45, -6.88), (-36.12, 13.34, 0.0), 0.16, 0.14, MAT_FRIEZE)
    add_tj_beam_3d(bm, (-36.12, 13.34, 0.0), (-36.12, 9.45, 6.88), 0.16, 0.14, MAT_FRIEZE)
    add_tj_box(bm, -36.12, -35.92, 10.65, 11.45, -0.40, 0.40, MAT_FRIEZE, bevel=0.10)
    _add_acroterion(bm, -36.05, 13.34,  0.0,  scale=0.98)
    _add_acroterion(bm, -36.05,  9.45, -6.72, scale=0.76)
    _add_acroterion(bm, -36.05,  9.45,  6.72, scale=0.76)

    # ==========================================================================
    # PART C: CIRCULAR DOMED LACONICUM (DRY SWEAT ROTUNDA) — (-38.4, +1.8), R=2.80
    # ==========================================================================
    lac_cx, lac_cz = -38.4, 1.80
    lac_r = 2.80
    lac_wall_h = 4.40
    a_open = 0.46
    a0_drum, a1_drum = a_open, 2.0 * math.pi - a_open

    # 1. Circular Flagstone Floor with Inlaid Concentric Stone Border Rings + Clean Non-Overlapping Threshold
    add_tj_cyl(bm, lac_cx, -0.35, 0.0, lac_cz, lac_r + 0.04, lac_r + 0.04, 24, MAT_FLAGSTONE)
    add_tj_box(bm, -36.05, -35.56, -0.35, -0.004, 0.45, 3.15, MAT_FLAGSTONE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, -0.005, 0.012, 0.72, 0.92, 24, 0.0, 2.0 * math.pi, MAT_WEATHERED)
    add_tj_annular_ring(bm, lac_cx, lac_cz, -0.005, 0.014, 1.98, 2.14, 24, 0.0, 2.0 * math.pi, MAT_FRIEZE)

    # 2. Two-Tier Rotunda Drum: Lower Red Opus Signinum + Bath Ashlar Upper Drum + Clipped Exterior Drum
    add_tj_annular_ring(bm, lac_cx, lac_cz, 0.0, 0.48, lac_r, lac_r + 0.14, 24, a0_drum, a1_drum, MAT_WEATHERED)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 0.48, 2.22, lac_r, lac_r + 0.14, 24, a0_drum, a1_drum, MAT_OPUS_RED)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 2.20, 2.34, lac_r - 0.055, lac_r + 0.14, 24, a0_drum, a1_drum, MAT_FRIEZE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 2.34, lac_wall_h, lac_r, lac_r + 0.14, 24, a0_drum, a1_drum, MAT_LIMESTONE)

    # Exterior structural stone drum wall (clipped cleanly outside Caldarium West wall at a=±0.58 rad!)
    a0_ext, a1_ext = 0.58, 2.0 * math.pi - 0.58
    add_tj_annular_ring(bm, lac_cx, lac_cz, 0.0, 0.56, lac_r + 0.12, lac_r + 0.58, 24, a0_ext, a1_ext, MAT_WEATHERED)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 0.56, 5.95, lac_r + 0.12, lac_r + 0.50, 24, a0_ext, a1_ext, MAT_LIMESTONE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 4.35, 4.55, lac_r + 0.46, lac_r + 0.60, 24, 0.66, 2.0 * math.pi - 0.66, MAT_FRIEZE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 5.65, 5.92, lac_r + 0.44, lac_r + 0.64, 24, 0.68, 2.0 * math.pi - 0.68, MAT_FRIEZE)

    # 8 Engaged Stone Wall Pilasters articulating the Laconicum rotunda drum (Y = 0.0..4.08)
    n_pil = 8
    for i in range(n_pil):
        pa = a0_drum + 0.10 + (a1_drum - a0_drum - 0.20) * (i / (n_pil - 1))
        add_tj_annular_ring(bm, lac_cx, lac_cz, 0.0, 0.48, lac_r - 0.14, lac_r + 0.02, 1, pa - 0.068, pa + 0.068, MAT_WEATHERED)
        add_tj_annular_ring(bm, lac_cx, lac_cz, 0.48, 3.74, lac_r - 0.10, lac_r + 0.02, 1, pa - 0.056, pa + 0.056, MAT_LIMESTONE)
        add_tj_annular_ring(bm, lac_cx, lac_cz, 0.52, 3.70, lac_r - 0.125, lac_r - 0.095, 1, pa - 0.056, pa - 0.032, MAT_LIMESTONE)
        add_tj_annular_ring(bm, lac_cx, lac_cz, 0.52, 3.70, lac_r - 0.125, lac_r - 0.095, 1, pa + 0.032, pa + 0.056, MAT_LIMESTONE)
        add_tj_annular_ring(bm, lac_cx, lac_cz, 3.74, 3.96, lac_r - 0.14, lac_r + 0.02, 1, pa - 0.068, pa + 0.068, MAT_FRIEZE)
        add_tj_annular_ring(bm, lac_cx, lac_cz, 3.96, 4.08, lac_r - 0.17, lac_r + 0.02, 1, pa - 0.080, pa + 0.080, MAT_FRIEZE)

    # Molded Circular Interior Cornice with 3D Dentils at Y = 4.08..4.48 (kept inside X <= -35.58!)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 4.08, 4.18, lac_r - 0.11, lac_r + 0.04, 24, 0.0, 2.0 * math.pi, MAT_FRIEZE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 4.18, 4.30, lac_r - 0.09, lac_r + 0.04, 24, 0.0, 2.0 * math.pi, MAT_LIMESTONE)
    n_lac_dent = 24
    for i in range(n_lac_dent):
        da = 2.0 * math.pi * ((i + 0.5) / n_lac_dent)
        add_tj_annular_ring(bm, lac_cx, lac_cz, 4.19, 4.29, lac_r - 0.18, lac_r - 0.08, 1, da - 0.048, da + 0.048, MAT_FRIEZE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 4.30, 4.44, lac_r - 0.24, lac_r + 0.04, 24, 0.0, 2.0 * math.pi, MAT_LIMESTONE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 4.44, 4.52, lac_r - 0.26, lac_r + 0.04, 24, 0.0, 2.0 * math.pi, MAT_FRIEZE)

    # 3. Curved Bath-Stone Sweating Bench with Carved Console Leg Supports
    b_a0, b_a1 = 0.62, 2.0 * math.pi - 0.62
    add_tj_annular_ring(bm, lac_cx, lac_cz, 0.42, 0.52, lac_r - 0.60, lac_r - 0.01, 20, b_a0, b_a1, MAT_LIMESTONE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 0.38, 0.43, lac_r - 0.55, lac_r - 0.01, 20, b_a0 + 0.01, b_a1 - 0.01, MAT_FRIEZE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, 0.0,  0.10, lac_r - 0.50, lac_r - 0.01, 20, b_a0 + 0.02, b_a1 - 0.02, MAT_WEATHERED)
    n_legs = 7
    for i in range(n_legs):
        la = b_a0 + 0.08 + (b_a1 - b_a0 - 0.16) * (i / (n_legs - 1))
        add_tj_annular_ring(bm, lac_cx, lac_cz, 0.10, 0.24, lac_r - 0.56, lac_r - 0.04, 1, la - 0.052, la + 0.052, MAT_WEATHERED)
        add_tj_annular_ring(bm, lac_cx, lac_cz, 0.24, 0.42, lac_r - 0.50, lac_r - 0.04, 1, la - 0.042, la + 0.042, MAT_FRIEZE)
        add_tj_annular_ring(bm, lac_cx, lac_cz, 0.30, 0.40, lac_r - 0.58, lac_r - 0.48, 1, la - 0.036, la + 0.036, MAT_FRIEZE)

    # 4. GENUINE 3D COFFERED HEMISPHERICAL DOME + Oculus Lantern Collar + Stepped Conical Terracotta Outer Roof!
    oc_y = _add_coffered_laconicum_dome(
        bm, lac_cx, lac_cz, lac_wall_h, r_in=2.72, r_oculus=0.92,
        coffer_depth=0.12, shell_t=0.28, x_clip_max=-35.58,
    )

    add_tj_annular_ring(bm, lac_cx, lac_cz, oc_y - 0.08, oc_y + 0.52, 0.90, 1.32, 24, 0.0, 2.0 * math.pi, MAT_LIMESTONE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, oc_y + 0.48, oc_y + 0.64, 0.86, 1.42, 24, 0.0, 2.0 * math.pi, MAT_FRIEZE)
    add_tj_annular_ring(bm, lac_cx, lac_cz, oc_y - 0.04, oc_y + 0.08, 0.87, 0.93, 24, 0.0, 2.0 * math.pi, MAT_BRONZE)

    _add_conical_ring_roof(
        bm, lac_cx, lac_cz,
        r_outer=lac_r + 0.78, r_inner=1.28,
        y_eave=5.95, y_top=oc_y + 0.46,
        thickness=0.20, segs=24, n_imbrices=12, x_clip_max=-35.62,
    )

    return finalize_wing("BathWestBaths", bm)


def _audit_mesh(obj):
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj.data)
    open_edges = sum(1 for e in bm_chk.edges if len(e.link_faces) == 1)
    non_manif = sum(1 for e in bm_chk.edges if len(e.link_faces) > 2)
    bm_chk.free()
    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    print(f"[AUDIT] {obj.name:24s} | tris={tris:6d} | open_boundary_edges={open_edges} | non_manifold_edges={non_manif}")
    return tris, open_edges


if __name__ == "__main__":
    reset_scene()
    obj = build_west_baths()
    _audit_mesh(obj)
    export_objects_glb([obj], "bath_west_baths.glb")
