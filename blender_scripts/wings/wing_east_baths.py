#!/usr/bin/env python3
"""
wings/wing_east_baths.py — Museum-Grade 3D Builder for the East Baths / Lucas Bath Wing (Aquae Sulis).

Preserves 100% of blueprint.ts spatial coordinates & prop alignments:
  - Hall interior bounds:       X[+14.0..+27.6], Z[-6.6..+6.6], wall height 5.45m
  - Bath Hippocamp Mosaic:      X[14.55..17.15], Z[-1.30..+1.30] (exact uv_rules["hippocamp"]!)
  - Lucas Bath Pool:            X[17.6..23.2], Z[-3.8..+3.8], floorY=-0.90, waterY=-0.16, West steps
  - North Semicircular Apse:    (20.4, -6.6, "+z", R=2.4) + sculpted Roman stone bathers' armchair at (20.4, -8.12)
  - East Semicircular Apse:     (27.6, 0.0, "-x", R=2.6) with 3D ribbed red half-dome & stibadium bench
  - South Service Door:         door_staff_tepidarium at (15.8, 0.0, 6.6), clear width 1.64m, H=2.66m
  - Skylight Daylight Bay:      X[18.6..22.2] aligned to god-ray shaft (20.4, 11.3, 0.3)

Run standalone:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/wings/wing_east_baths.py
"""

import math
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

import bmesh

from wings.bath_common import (
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_HIPPOCAMP,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_VAULT,
    MAT_WEATHERED,
    MAT_WOOD,
    add_tj_annular_ring,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_coffered_barrel_vault,
    add_tj_cyl,
    add_tj_half_dome_apse,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_tiled_roof_slope,
    add_tj_wall_niche,
    export_objects_glb,
    finalize_wing,
    merge_bm,
    reset_scene,
    tj,
)


# ==============================================================================
# Wing-Specific Architectural Helpers
# ==============================================================================

def _add_engaged_pilaster(bm, x, z, y0, y1, face_dir, half_w=0.26, depth=0.16, flutes=3):
    """Sculpted Roman engaged fluted pilaster with molded Attic base, flute ribs & carved Corinthian capital."""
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

    base_top = min(y0 + 0.58, y0 + (y1 - y0) * 0.14)
    cap_bot = max(base_top + 0.25, y1 - 0.46)
    pbox(-half_w - 0.06, half_w + 0.06, y0, y0 + 0.24, -0.04, depth + 0.05, MAT_WEATHERED)
    pbox(-half_w - 0.03, half_w + 0.03, y0 + 0.24, base_top, -0.04, depth + 0.02, MAT_WEATHERED)
    pbox(-half_w, half_w, base_top, cap_bot, -0.04, depth - 0.034, MAT_LIMESTONE)
    if flutes >= 2:
        n_ribs = flutes + 1
        rib_hw = (2.0 * half_w) / (n_ribs * 3.1)
        for i in range(n_ribs):
            u = -half_w + rib_hw + (2.0 * half_w - 2.0 * rib_hw) * (i / (n_ribs - 1))
            pbox(u - rib_hw, u + rib_hw, base_top + 0.04, cap_bot - 0.04, depth - 0.036, depth + 0.004, MAT_LIMESTONE)
    pbox(-half_w - 0.02, half_w + 0.02, cap_bot, cap_bot + 0.08, -0.04, depth + 0.02, MAT_FRIEZE)
    pbox(-half_w - 0.05, half_w + 0.05, cap_bot + 0.08, y1 - 0.14, -0.04, depth + 0.06, MAT_FRIEZE)
    # Corner Corinthian volute scroll blocks on pilaster capital
    for sgn_v in (-1.0, 1.0):
        vu = sgn_v * (half_w + 0.03)
        pbox(vu - 0.055, vu + 0.055, y1 - 0.26, y1 - 0.12, depth + 0.01, depth + 0.095, MAT_FRIEZE)
    pbox(-half_w - 0.09, half_w + 0.09, y1 - 0.14, y1, -0.04, depth + 0.11, MAT_FRIEZE)


def _add_roman_bathers_armchair(bm, cx, cz):
    """
    Authentic sculpted Roman carved Bath-stone bathers' armchair (cathedra) centered at (cx, cz),
    facing South (+Z) inside the East Baths North Apse:
      - Molded stepped weathered base plinth,
      - Carved lion-leg / scroll side cheeks + recessed frieze front apron,
      - Broad flat beveled Bath-stone seat slab at EXACT top Y = 0.48 (cleanly supports the North Apse statue!),
      - Sculpted scrolled armrests flanking X = cx ± [0.34..0.52] (clear span 0.68m > 0.60m statue plinth!),
      - Curved carved stone backrest shell behind Z = cz - 0.34 with arched crest rail & corner finials!
    """
    # 1. Stepped weathered base plinth
    add_tj_box(bm, cx - 0.52, cx + 0.52, 0.0, 0.10, cz - 0.48, cz + 0.40, MAT_WEATHERED)

    # 2. Carved side cheek legs + front carved paw feet + recessed seat apron
    for sgn in (-1.0, 1.0):
        lx0 = cx + sgn * 0.34
        lx1 = cx + sgn * 0.49
        xlo, xhi = min(lx0, lx1), max(lx0, lx1)
        add_tj_box(bm, xlo, xhi, 0.10, 0.42, cz - 0.40, cz + 0.34, MAT_LIMESTONE)
        add_tj_box(bm, xlo - 0.015, xhi + 0.015, 0.08, 0.22, cz + 0.26, cz + 0.40, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, cx - 0.34, cx + 0.34, 0.16, 0.41, cz - 0.36, cz + 0.28, MAT_WEATHERED)
    add_tj_box(bm, cx - 0.26, cx + 0.26, 0.22, 0.36, cz + 0.27, cz + 0.31, MAT_FRIEZE)

    # 3. Broad beveled Bath-stone seat slab (EXACT top Y = 0.48!)
    add_tj_box(bm, cx - 0.52, cx + 0.52, 0.40, 0.48, cz - 0.46, cz + 0.38, MAT_LIMESTONE, bevel=0.012)

    # 4. Sculpted curved scroll armrests (inner faces at cx ± 0.35 -> 0.70m clear span!)
    for sgn in (-1.0, 1.0):
        ax0 = cx + sgn * 0.35
        ax1 = cx + sgn * 0.52
        alo, ahi = min(ax0, ax1), max(ax0, ax1)
        add_tj_box(bm, alo + 0.015, ahi - 0.015, 0.48, 0.76, cz - 0.40, cz + 0.24, MAT_LIMESTONE)
        add_tj_box(bm, alo - 0.01, ahi + 0.01, 0.75, 0.83, cz - 0.42, cz + 0.28, MAT_FRIEZE, bevel=0.010)
        bm_sc = bmesh.new()
        segs = 12
        r_sc = 0.075
        yc = 0.74
        zc = cz + 0.27
        v_l, v_r = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * (i / segs)
            v_l.append(bm_sc.verts.new(tj(alo - 0.01, yc + r_sc * math.sin(ang), zc + r_sc * math.cos(ang))))
            v_r.append(bm_sc.verts.new(tj(ahi + 0.01, yc + r_sc * math.sin(ang), zc + r_sc * math.cos(ang))))
        for i in range(segs):
            ni = (i + 1) % segs
            bm_sc.faces.new((v_l[i], v_r[i], v_r[ni], v_l[ni]))
        bm_sc.faces.new(list(reversed(v_l)))
        bm_sc.faces.new(v_r)
        merge_bm(bm, bm_sc, MAT_FRIEZE)

    # 5. Sculpted curved Bath-stone backrest (behind Z = cz - 0.35 -> clear of statue pedestal!)
    add_tj_box(bm, cx - 0.50, cx + 0.50, 0.48, 1.04, cz - 0.49, cz - 0.36, MAT_LIMESTONE)
    add_tj_box(bm, cx - 0.42, cx + 0.42, 0.56, 0.96, cz - 0.365, cz - 0.34, MAT_FRIEZE)
    add_tj_box(bm, cx - 0.54, cx + 0.54, 1.02, 1.12, cz - 0.51, cz - 0.34, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, cx - 0.32, cx + 0.32, 1.12, 1.22, cz - 0.50, cz - 0.35, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, cx - 0.16, cx + 0.16, 1.22, 1.30, cz - 0.49, cz - 0.36, MAT_FRIEZE, bevel=0.010)
    for sgn in (-1.0, 1.0):
        add_tj_lathe(
            bm, cx + sgn * 0.46, cz - 0.42,
            [(0.06, 1.12), (0.04, 1.17), (0.065, 1.23), (0.01, 1.29)],
            segs=10, mat_idx=MAT_FRIEZE,
        )


def _add_acroterion(bm, x, y_base, z, scale=0.95):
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
        segs=10, mat_idx=MAT_FRIEZE,
    )


def _add_skylight_lantern(bm, x0, x1, z_half, y_curb_bot, y_curb_top, n_mullions_x=3, n_mullions_z=2):
    """Framed stone skylight lantern coaming curb with cast-bronze mullions rising cleanly through the terracotta roof."""
    ct = 0.28
    add_tj_box(bm, x0 - ct, x1 + ct, y_curb_bot, y_curb_top, -z_half - ct, -z_half, MAT_LIMESTONE)
    add_tj_box(bm, x0 - ct, x1 + ct, y_curb_bot, y_curb_top,  z_half,  z_half + ct, MAT_LIMESTONE)
    add_tj_box(bm, x0 - ct, x0,      y_curb_bot, y_curb_top, -z_half,  z_half,      MAT_LIMESTONE)
    add_tj_box(bm, x1,      x1 + ct, y_curb_bot, y_curb_top, -z_half,  z_half,      MAT_LIMESTONE)

    cap_y0, cap_y1 = y_curb_top, y_curb_top + 0.16
    ov = 0.09
    add_tj_box(bm, x0 - ct - ov, x1 + ct + ov, cap_y0, cap_y1, -z_half - ct - ov, -z_half + 0.03, MAT_FRIEZE, bevel=0.014)
    add_tj_box(bm, x0 - ct - ov, x1 + ct + ov, cap_y0, cap_y1,  z_half - 0.03,     z_half + ct + ov, MAT_FRIEZE, bevel=0.014)
    add_tj_box(bm, x0 - ct - ov, x0 + 0.03,    cap_y0, cap_y1, -z_half + 0.03,     z_half - 0.03, MAT_FRIEZE, bevel=0.014)
    add_tj_box(bm, x1 - 0.03,    x1 + ct + ov, cap_y0, cap_y1, -z_half + 0.03,     z_half - 0.03, MAT_FRIEZE, bevel=0.014)

    by = y_curb_top - 0.08
    add_tj_box(bm, x0, x1, by - 0.05, by + 0.05, -z_half, -z_half + 0.06, MAT_BRONZE)
    add_tj_box(bm, x0, x1, by - 0.05, by + 0.05,  z_half - 0.06, z_half,  MAT_BRONZE)
    add_tj_box(bm, x0, x0 + 0.06, by - 0.05, by + 0.05, -z_half, z_half,  MAT_BRONZE)
    add_tj_box(bm, x1 - 0.06, x1, by - 0.05, by + 0.05, -z_half, z_half,  MAT_BRONZE)

    ridge_y = by + 0.38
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


# ==============================================================================
# MAIN WING BUILDER: EAST BATHS (LUCAS BATH HALL)
# ==============================================================================

def build_east_baths():
    bm = bmesh.new()
    eb_h = 5.45

    # ==========================================================================
    # 1. FLAGSTONE PAVEMENT, BATH HIPPOCAMP MOSAIC & RECESSED STONE BEZEL
    # ==========================================================================
    mx0, mx1, mz0, mz1 = 14.55, 17.15, -1.30, 1.30
    bz_out = 0.17

    # Disjoint West flagstone slabs split cleanly around Hippocamp bezel & inset 0.03m from Lucas Bath pool edges!
    add_tj_box(bm, 13.95, 17.57, -0.35, 0.0, -6.59, mz0 - bz_out, MAT_FLAGSTONE)
    add_tj_box(bm, 13.95, 17.57, -0.35, 0.0, mz1 + bz_out, 6.59, MAT_FLAGSTONE)
    add_tj_box(bm, 13.95, mx0 - bz_out, -0.35, 0.0, mz0 - bz_out, mz1 + bz_out, MAT_FLAGSTONE)
    add_tj_box(bm, mx1 + bz_out, 17.57, -0.35, 0.0, mz0 - bz_out, mz1 + bz_out, MAT_FLAGSTONE)
    add_tj_box(bm, 23.23, 27.59, -0.35, 0.0, -6.59,  6.59, MAT_FLAGSTONE)
    add_tj_box(bm, 17.57, 23.23, -0.35, 0.0, -6.59, -3.83, MAT_FLAGSTONE)
    add_tj_box(bm, 17.57, 23.23, -0.35, 0.0,  3.83,  6.59, MAT_FLAGSTONE)

    # Inlaid Bath Hippocamp Mosaic (Y = -0.35..0.008) + Two-Tone Recessed Chamfered Stone Border Bezel!
    add_tj_box(bm, mx0, mx1, -0.35, 0.008, mz0, mz1, MAT_HIPPOCAMP)
    fi = 0.05
    add_tj_box(bm, mx0 - fi, mx1 + fi, -0.35, 0.013, mz0 - fi, mz0, MAT_FRIEZE)
    add_tj_box(bm, mx0 - fi, mx1 + fi, -0.35, 0.013, mz1, mz1 + fi, MAT_FRIEZE)
    add_tj_box(bm, mx0 - fi, mx0,      -0.35, 0.013, mz0, mz1,      MAT_FRIEZE)
    add_tj_box(bm, mx1,      mx1 + fi, -0.35, 0.013, mz0, mz1,      MAT_FRIEZE)
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, -0.35, 0.018, mz0 - bz_out, mz0 - fi, MAT_WEATHERED, bevel=0.008)
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, -0.35, 0.018, mz1 + fi, mz1 + bz_out, MAT_WEATHERED, bevel=0.008)
    add_tj_box(bm, mx0 - bz_out, mx0 - fi,     -0.35, 0.018, mz0 - fi, mz1 + fi,     MAT_WEATHERED, bevel=0.008)
    add_tj_box(bm, mx1 + fi,     mx1 + bz_out, -0.35, 0.018, mz0 - fi, mz1 + fi,     MAT_WEATHERED, bevel=0.008)

    # Perimeter stone drainage gutters + bronze slotted grates along North & South walls
    for (x0, x1, gz) in [(14.6, 17.8, -6.42), (23.0, 26.8, -6.42), (17.2, 23.2, 6.42), (23.8, 26.8, 6.42)]:
        add_tj_box(bm, x0, x1, -0.01, 0.020, gz - 0.08, gz + 0.08, MAT_WEATHERED)
        mid_x = 0.5 * (x0 + x1)
        add_tj_box(bm, mid_x - 0.34, mid_x + 0.34, 0.010, 0.026, gz - 0.055, gz + 0.055, MAT_LEAD)
        for k in range(5):
            gx = mid_x - 0.26 + k * 0.13
            add_tj_box(bm, gx - 0.015, gx + 0.015, 0.018, 0.032, gz - 0.06, gz + 0.06, MAT_BRONZE)

    # ==========================================================================
    # 2. LUCAS BATH POOL: MENDIP-LEAD PLATES + LAP SEAMS, BEVELED CURB,
    #    MOLDED WEST STEPS & SCULPTED BRONZE INFLOW SPOUT NICHE
    # ==========================================================================
    ly = -0.90
    add_tj_box(bm, 17.45, 23.35, ly - 0.25, ly, -3.95, 3.95, MAT_LEAD)
    for ix in range(1, 5):
        sx = 18.60 + (23.10 - 18.60) * (ix / 5.0)
        add_tj_box(bm, sx - 0.022, sx + 0.022, ly - 0.005, ly + 0.024, -3.72, 3.72, MAT_LEAD)
    for iz in range(1, 6):
        sz = -3.72 + 7.44 * (iz / 6.0)
        add_tj_box(bm, 18.65, 23.12, ly - 0.005, ly + 0.024, sz - 0.022, sz + 0.022, MAT_LEAD)
    add_tj_box(bm, 17.56, 23.24, ly - 0.005, ly + 0.04, -3.82, -3.75, MAT_LEAD)
    add_tj_box(bm, 17.56, 23.24, ly - 0.005, ly + 0.04,  3.75,  3.82, MAT_LEAD)
    add_tj_box(bm, 23.15, 23.24, ly - 0.005, ly + 0.04, -3.80,  3.80, MAT_LEAD)

    for (cx0, cx1, cz0, cz1) in [
        (17.36, 23.44, -4.06, -3.80),
        (17.36, 23.44,  3.80,  4.06),
        (17.36, 17.60, -3.80,  3.80),
        (23.20, 23.44, -3.80,  3.80),
    ]:
        add_tj_box(bm, cx0, cx1, ly, 0.06, cz0, cz1, MAT_WEATHERED)
        add_tj_box(bm, cx0 - 0.015, cx1 + 0.015, 0.06, 0.135, cz0 - 0.015, cz1 + 0.015, MAT_LIMESTONE, bevel=0.015)

    for s in range(3):
        sy = -(s + 1) * (abs(ly) / 3.5)
        sx0, sx1 = 17.60 + s * 0.34, 17.60 + (s + 1) * 0.34
        add_tj_box(bm, sx0, sx1, ly, sy - 0.042, -2.20, 2.20, MAT_WEATHERED)
        add_tj_box(bm, sx0 - 0.01, sx1 + 0.025, sy - 0.042, sy, -2.22, 2.22, MAT_LIMESTONE, bevel=0.012)
    for sgn in (-1.0, 1.0):
        add_tj_box(bm, 17.38, 17.78, 0.12, 0.34, sgn * 2.22 - 0.14, sgn * 2.22 + 0.14, MAT_FRIEZE, bevel=0.012)

    # Sculpted Classical Bronze Inflow Spout Niche on East coping wall of Lucas Bath (X=23.22..23.68, Z[-0.56..+0.56])
    add_tj_box(bm, 23.22, 23.70, 0.0, 0.18, -0.58, 0.58, MAT_WEATHERED, bevel=0.012)
    add_tj_box(bm, 23.30, 23.66, 0.18, 0.94, -0.48, 0.48, MAT_LIMESTONE)
    add_tj_box(bm, 23.25, 23.32, 0.22, 0.86, -0.32, 0.32, MAT_OPUS_RED)
    for sgn in (-1.0, 1.0):
        add_tj_cyl(bm, 23.28, 0.18, 0.88, sgn * 0.40, 0.055, 0.048, 10, MAT_LIMESTONE)
        add_tj_box(bm, 23.22, 23.36, 0.86, 0.94, sgn * 0.40 - 0.07, sgn * 0.40 + 0.07, MAT_FRIEZE)
    add_tj_box(bm, 23.20, 23.70, 0.94, 1.08, -0.56, 0.56, MAT_FRIEZE, bevel=0.012)
    add_tj_lathe(bm, 23.45, 0.0, [(0.16, 1.08), (0.10, 1.20), (0.14, 1.30), (0.01, 1.42)], segs=10, mat_idx=MAT_FRIEZE)
    add_tj_box(bm, 23.18, 23.28, 0.34, 0.62, -0.15, 0.15, MAT_BRONZE, bevel=0.02)
    add_tj_beam_3d(bm, (23.26, 0.48, 0.0), (22.90, 0.34, 0.0), 0.048, 0.046, MAT_BRONZE)
    add_tj_box(bm, 23.06, 23.26, 0.16, 0.24, -0.22, 0.22, MAT_BRONZE)

    # ==========================================================================
    # 3. WALLS, NORTH APSE + ROMAN ARMCHAIR, EAST LOUNGING APSE,
    #    ENGAGED PILASTERS, 2 WALL AEDICULA NICHES & 3D DENTILLED CORNICE
    # ==========================================================================
    # North & South walls stop cleanly at X=27.54 so East gable wall (X=27.55..27.95) owns NE & SE exterior corners!
    add_tj_box(bm, 14.12, 18.00, 0.0, eb_h, -6.95, -6.55, MAT_LIMESTONE)
    add_tj_box(bm, 22.80, 27.54, 0.0, eb_h, -6.95, -6.55, MAT_LIMESTONE)
    add_tj_arch_bay(bm, 20.40, -6.75, "x", span_clear=4.80, thickness=0.45, spring_y=3.10, top_y=eb_h, segs=11)
    add_tj_half_dome_apse(
        bm, 20.40, -6.60, "+z", radius=2.40, wall_h=3.60,
        with_bench=True, with_ribs=True, with_roof_cap=True, mat_wall=MAT_OPUS_RED,
    )
    _add_roman_bathers_armchair(bm, 20.40, -8.12)

    add_tj_box(bm, 27.55, 27.95, 0.0, eb_h, -6.95, -2.60, MAT_LIMESTONE)
    add_tj_box(bm, 27.55, 27.95, 0.0, eb_h,  2.60,  6.95, MAT_LIMESTONE)
    add_tj_arch_bay(bm, 27.75, 0.0, "z", span_clear=5.20, thickness=0.45, spring_y=3.10, top_y=eb_h, segs=11)
    add_tj_half_dome_apse(
        bm, 27.60, 0.0, "-x", radius=2.60, wall_h=3.60,
        with_bench=True, with_ribs=True, with_roof_cap=True, mat_wall=MAT_OPUS_RED,
    )

    # South Wall (Z = 6.55..6.95) with EXACT door_staff_tepidarium cutout at (15.8, 0, 6.6) X[14.98..16.62]!
    add_tj_box(bm, 14.12, 14.98, 0.0, eb_h, 6.55, 6.95, MAT_LIMESTONE)
    add_tj_box(bm, 14.95, 16.65, 2.66, eb_h, 6.55, 6.95, MAT_LIMESTONE)
    add_tj_box(bm, 16.62, 27.54, 0.0, eb_h, 6.55, 6.95, MAT_LIMESTONE)
    add_tj_box(bm, 14.78, 14.98, 0.0, 2.74, 6.44, 6.55, MAT_FRIEZE)
    add_tj_box(bm, 16.62, 16.82, 0.0, 2.74, 6.44, 6.55, MAT_FRIEZE)
    add_tj_box(bm, 14.70, 16.90, 2.66, 2.94, 6.38, 6.55, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, 14.62, 16.98, 2.94, 3.08, 6.32, 6.55, MAT_LIMESTONE)
    add_tj_beam_3d(bm, (14.64, 3.08, 6.35), (15.80, 3.58, 6.35), 0.09, 0.07, MAT_FRIEZE)
    add_tj_beam_3d(bm, (15.80, 3.58, 6.35), (16.96, 3.08, 6.35), 0.09, 0.07, MAT_FRIEZE)

    for (x0, x1) in [(14.30, 17.95), (22.85, 27.55)]:
        add_tj_box(bm, x0, x1, 0.0, 1.05, -6.55, -6.48, MAT_OPUS_RED)
        add_tj_box(bm, x0, x1, 1.05, 1.18, -6.55, -6.43, MAT_FRIEZE)
    add_tj_box(bm, 16.86, 27.55, 0.0, 1.05, 6.48, 6.55, MAT_OPUS_RED)
    add_tj_box(bm, 16.86, 27.55, 1.05, 1.18, 6.43, 6.55, MAT_FRIEZE)
    for (z0, z1) in [(-6.50, -2.65), (2.65, 6.50)]:
        add_tj_box(bm, 27.48, 27.55, 0.0, 1.05, z0, z1, MAT_OPUS_RED)
        add_tj_box(bm, 27.43, 27.55, 1.05, 1.18, z0, z1, MAT_FRIEZE)

    for px in (14.55, 17.20, 23.60, 26.80):
        _add_engaged_pilaster(bm, px, -6.55, 0.0, 4.92, "+z", half_w=0.26, depth=0.16, flutes=4)
    for px in (14.48, 17.20, 20.40, 23.60, 26.80):
        _add_engaged_pilaster(bm, px,  6.55, 0.0, 4.92, "-z", half_w=0.26, depth=0.16, flutes=4)
    for pz in (-5.95, -3.05, 3.05, 5.95):
        _add_engaged_pilaster(bm, 27.55, pz, 0.0, 4.92, "-x", half_w=0.24, depth=0.16, flutes=4)

    add_tj_wall_niche(bm, 18.80, 1.16, 6.55, "-z", w=1.24, h=2.36, d=0.30)
    add_tj_wall_niche(bm, 22.00, 1.16, 6.55, "-z", w=1.24, h=2.36, d=0.30)

    for nx_p in (15.88, 25.20):
        add_tj_box(bm, nx_p - 0.88, nx_p + 0.88, 1.75, 3.55, -6.55, -6.49, MAT_FRIEZE)
        add_tj_box(bm, nx_p - 0.72, nx_p + 0.72, 1.92, 3.38, -6.50, -6.45, MAT_LIMESTONE)

    add_tj_molded_cornice(bm, "x", -6.55, 14.20, 27.55, 4.90, 0.55, proj_dir=+1, depth=0.38, with_dentils=True, dentil_spacing=0.36)
    add_tj_molded_cornice(bm, "x",  6.55, 14.20, 27.55, 4.90, 0.55, proj_dir=-1, depth=0.38, with_dentils=True, dentil_spacing=0.36)
    add_tj_molded_cornice(bm, "z", 27.55, -6.55,  6.55, 4.90, 0.55, proj_dir=-1, depth=0.36, with_dentils=True, dentil_spacing=0.36)

    for sgn_z in (-1.0, 1.0):
        z_in = sgn_z * 6.55
        z_out = sgn_z * 6.95
        add_tj_box(bm, 14.12, 27.54, eb_h, 9.60, min(z_in, z_out), max(z_in, z_out), MAT_LIMESTONE)
        for ex_p in (15.8, 18.6, 22.2, 25.0, 27.15):
            add_tj_box(bm, ex_p - 0.28, ex_p + 0.28, 0.0, 9.20, min(z_out, z_out + sgn_z * 0.14), max(z_out, z_out + sgn_z * 0.14), MAT_WEATHERED)
        add_tj_molded_cornice(
            bm, "x", z_out, 14.12, 27.54, 9.14, 0.46,
            proj_dir=(-1 if sgn_z < 0 else 1), depth=0.36, with_dentils=True, dentil_spacing=0.44,
        )

    # ==========================================================================
    # 4. 3D COFFERED BARREL VAULT, BRONZE-MULLIONED SKYLIGHT LANTERN &
    #    3D IMBREX-RIDGED TERRACOTTA GABLE ROOF WITH CARVED EAST PEDIMENT!
    # ==========================================================================
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, 14.10, 18.60, spring_y=5.25, r_inner=6.65, thickness=0.45,
        theta0=0.0, theta1=math.pi, segs_arc=16, n_bays=2, coffers_per_bay=2,
        coffer_arc_rows=5, coffer_depth=0.15, rib_positions=(14.30, 18.60),
        mat_vault=MAT_VAULT, mat_rib=MAT_LIMESTONE, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, 22.20, 27.70, spring_y=5.25, r_inner=6.65, thickness=0.45,
        theta0=0.0, theta1=math.pi, segs_arc=16, n_bays=2, coffers_per_bay=2,
        coffer_arc_rows=5, coffer_depth=0.15, rib_positions=(22.20, 27.40),
        mat_vault=MAT_VAULT, mat_rib=MAT_LIMESTONE, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, 18.60, 22.20, spring_y=5.25, r_inner=6.65, thickness=0.45,
        theta0=0.0, theta1=0.98, segs_arc=8, n_bays=1, coffers_per_bay=2,
        coffer_arc_rows=2, coffer_depth=0.15, mat_vault=MAT_VAULT, mat_outer=MAT_LIMESTONE,
    )
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, 18.60, 22.20, spring_y=5.25, r_inner=6.65, thickness=0.45,
        theta0=math.pi - 0.98, theta1=math.pi, segs_arc=8, n_bays=1, coffers_per_bay=2,
        coffer_arc_rows=2, coffer_depth=0.15, mat_vault=MAT_VAULT, mat_outer=MAT_LIMESTONE,
    )

    for lx in (16.0, 24.8):
        add_tj_cyl(bm, lx, 5.58, 11.92, 0.0, 0.018, 0.018, 8, MAT_BRONZE)
        add_tj_cyl(bm, lx, 11.78, 11.96, 0.0, 0.11, 0.08, 10, MAT_BRONZE)

    _add_skylight_lantern(bm, 18.60, 22.20, z_half=3.68, y_curb_bot=10.75, y_curb_top=13.52, n_mullions_x=3, n_mullions_z=2)

    eb_ye, eb_yr, eb_zr = 9.75, 13.75, 7.25
    for (rx0, rx1) in [(14.15, 18.60), (22.20, 28.15)]:
        add_tj_tiled_roof_slope(
            bm, rx0, rx1, -eb_zr, 0.0, eb_ye, eb_yr,
            slope_axis="z", thickness=0.24, imbrex_spacing=0.55,
            with_rafters=True, rafter_spacing=1.15, with_eaves=True, with_ridge=True,
        )
        add_tj_tiled_roof_slope(
            bm, rx0, rx1, 0.0, eb_zr, eb_yr, eb_ye,
            slope_axis="z", thickness=0.24, imbrex_spacing=0.55,
            with_rafters=True, rafter_spacing=1.15, with_eaves=True, with_ridge=False,
        )
    y_eb_sky = eb_yr - (eb_yr - eb_ye) * (3.72 / eb_zr)
    add_tj_tiled_roof_slope(
        bm, 18.60, 22.20, -eb_zr, -3.72, eb_ye, y_eb_sky,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.55,
        with_rafters=True, rafter_spacing=1.15, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, 18.60, 22.20, 3.72, eb_zr, y_eb_sky, eb_ye,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.55,
        with_rafters=True, rafter_spacing=1.15, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # 5. CARVED EAST GABLE END WALL, BRONZE ATTIC LUNETTE, PEDIMENT & ACROTERIA
    # ==========================================================================
    # Attic lunette centered cleanly BELOW the Y=9.26 pediment cornice & ABOVE the East Apse conical roof!
    lun_y0 = 7.22
    lun_span = 3.60  # R = 1.80 -> arch crown at Y = 9.02 (cleanly clears 9.26 pediment cornice!)
    lun_r = lun_span * 0.5 - 0.04
    add_tj_box(bm, 27.55, 27.95, eb_h, lun_y0, -6.95, 6.95, MAT_LIMESTONE)
    add_tj_box(bm, 27.55, 27.95, lun_y0, 9.75, -6.95, -1.80, MAT_LIMESTONE)
    add_tj_box(bm, 27.55, 27.95, lun_y0, 9.75,  1.80,  6.95, MAT_LIMESTONE)
    add_tj_arch_bay(
        bm, 27.75, 0.0, "z", span_clear=lun_span, thickness=0.42,
        spring_y=lun_y0, top_y=9.75, segs=11, with_keystone=True, with_archivolt=True, arch_depth=0.22,
    )
    add_tj_box(bm, 27.70, 27.80, lun_y0 - 0.04, lun_y0 + 0.06, -1.82, 1.82, MAT_BRONZE)
    for fi in range(1, 6):
        ang = math.pi * (fi / 6.0)
        p0 = (27.75, lun_y0, 0.0)
        p1 = (27.75, lun_y0 + lun_r * math.sin(ang), -lun_r * math.cos(ang))
        add_tj_beam_3d(bm, p0, p1, 0.028, 0.028, MAT_BRONZE)
    for fi in range(6):
        a0 = math.pi * (fi / 6.0)
        a1 = math.pi * ((fi + 1) / 6.0)
        mr = 0.92
        add_tj_beam_3d(
            bm,
            (27.75, lun_y0 + mr * math.sin(a0), -mr * math.cos(a0)),
            (27.75, lun_y0 + mr * math.sin(a1), -mr * math.cos(a1)),
            0.026, 0.026, MAT_BRONZE,
        )

    # Gap-free East Gable Triangular Tympanum cleanly flush from Y=9.72 up to ridge apex Y=13.72!
    gx0, gx1 = 27.55, 27.95
    bm_gt = bmesh.new()
    a0 = bm_gt.verts.new(tj(gx0, 9.72, -7.12))
    a1 = bm_gt.verts.new(tj(gx0, 9.72,  7.12))
    a2 = bm_gt.verts.new(tj(gx0, 13.72,  0.0))
    b0 = bm_gt.verts.new(tj(gx1, 9.72, -7.12))
    b1 = bm_gt.verts.new(tj(gx1, 9.72,  7.12))
    b2 = bm_gt.verts.new(tj(gx1, 13.72,  0.0))
    for poly in [
        (a0, a1, a2), (b1, b0, b2),
        (a0, b0, b1, a1), (a1, b1, b2, a2), (a2, b2, b0, a0),
    ]:
        bm_gt.faces.new(poly)
    merge_bm(bm, bm_gt, MAT_LIMESTONE)

    # Molded Horizontal Pediment Cornice + Raking Stone Pediment Cornice + Patera Medallion + 3 Stone Acroteria!
    add_tj_molded_cornice(bm, "z", 27.95, -7.05, 7.05, 9.26, 0.46, proj_dir=+1, depth=0.38, with_dentils=True, dentil_spacing=0.44)
    add_tj_beam_3d(bm, (28.12, 9.75, -7.28), (28.12, 13.78, 0.0), 0.16, 0.14, MAT_FRIEZE)
    add_tj_beam_3d(bm, (28.12, 13.78, 0.0),  (28.12, 9.75, 7.28), 0.16, 0.14, MAT_FRIEZE)
    add_tj_box(bm, 27.92, 28.12, 11.15, 11.95, -0.40, 0.40, MAT_FRIEZE, bevel=0.10)
    _add_acroterion(bm, 28.05, 13.78,  0.0,  scale=1.00)
    _add_acroterion(bm, 28.05,  9.75, -7.12, scale=0.78)
    _add_acroterion(bm, 28.05,  9.75,  7.12, scale=0.78)

    uv_rules = {"hippocamp": (mx0, mx1, mz0, mz1)}
    return finalize_wing("BathEastBaths", bm, special_uv_rules=uv_rules)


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
    obj = build_east_baths()
    _audit_mesh(obj)
    export_objects_glb([obj], "bath_east_baths.glb")
