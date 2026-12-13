#!/usr/bin/env python3
"""
aquae_sulis_v2/build_great_bath.py — Museum-Grade 1:1 4th-Century Roman Baths
Great Bath Basilica Hall Builder (Aquae Sulis).

Matches the Bath Roman Baths Museum 4th-century architectural scale model & spec.py:
  - Exact bounds: X [-14.0..+14.0], Z [-9.0..+9.0], floor Y = 0.0
  - Great Bath pool: X [-10.0..+10.0], Z [-5.0..+5.0], 4 continuous perimeter steps down
    to Y = -1.45 lined with 45 hammered Mendip lead floor sheets (MAT_LEAD)
  - 12 freestanding stepped masonry piers at GB_PIER_XS x Z = ±5.35 with weathered plinths,
    engaged fluted Corinthian pilasters, carved capitals, 7-bay keyed voussoir longitudinal
    arcades & transverse aisle tie-arches
  - 6 projecting exedrae:
      * 4 semicircular apses (X = ±9.0, Z = ±9.0, outer R = 2.9m) with red opus signinum
        interiors, curved Bath-stone benches & smooth pale-plaster exterior half-domes
      * 2 central rectangular alcoves (X = -3.0..+3.0, Z = ±9.0..±11.6) with smooth
        pale-plaster arched barrel hoods:
          - North alcove holds Gaius's raised Bath-stone dais (Y=0.24, X[-2.4..2.4], Z[-11.3..-9.1])
          - South alcove has open portal (X[-1.8..1.8], Y[0..3.8]) straight into South Roman Gym
  - Museum-model exposed pale-plaster concrete vaults:
      * Side aisles (Z = ±5.35..±9.0): smooth pale-plaster quarter-barrel lean-to vaults (Y=6.35..7.42)
      * Nave clerestory (Y = 7.40..10.80): 7 arched clerestory windows per long side, each
        subdivided by 2 slim limestone mullions
      * Main nave vault: massive exposed pale-plaster barrel vault (spring_y=10.80, inner_r=5.35),
        terracotta ridge spine, 6 stepped interior stone ribs & giant 5-mullion semicircular
        Diocletian thermal windows on BOTH East (X=+14.0) and West (X=-14.0) gable ends
  - Exact DOORWAYS:
      * West (X=-14.0): Main arch Z[-2.0..+2.0], Y[0..4.6] & NW arch Z[-8.2..-6.4], Y[0..3.4]
      * East (X=+14.0): Main arch Z[-2.0..+2.0], Y[0..4.6]
      * South (Z=+9.0): SW staff stair doorway X[-13.5..-11.9], Y[0..2.8]
      * South Alcove (Z=+11.6): Gym portal X[-1.8..+1.8], Y[0..3.8]
  - Authentic Bath details: NW oblique thermal spray fountain (-9.8, 0, -4.6),
    North central drinking pedestal (0, 0, -5.35), sculpted wall niches & carved stone benches.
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
from aquae_sulis_v2.spec import (
    DOORWAYS,
    GB_EXEDRA_EAST_X,
    GB_EXEDRA_R,
    GB_EXEDRA_RECT_D,
    GB_EXEDRA_RECT_X0,
    GB_EXEDRA_RECT_X1,
    GB_EXEDRA_WEST_X,
    GB_PIER_XS,
    GB_PIER_Z,
    GB_POOL,
    GB_X0,
    GB_X1,
    GB_Z0,
    GB_Z1,
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_VAULT,
    MAT_VAULT_PLASTER,
    MAT_WEATHERED,
    add_tj_annular_ring,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_exposed_barrel_vault,
    add_tj_exposed_half_dome_apse,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_quad_prism,
    add_tj_wall_niche,
    export_objects_glb,
    get_or_create_materials_v2,
    merge_bm,
    merge_bm_multimat,
    reset_scene,
    tj,
)
from wings.bath_common import add_tj_vault_rib


# ==============================================================================
# Specialized Watertight Architectural Helpers
# ==============================================================================

def _add_engaged_corinthian_pilaster(
    dst,
    x: float,
    z: float,
    y0: float,
    y1: float,
    face_dir: str,
    half_w: float = 0.25,
    depth: float = 0.16,
    flutes: int = 3,
):
    """Watertight engaged fluted Corinthian pilaster with Attic base, 3D flute ribs & carved capital."""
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
        add_tj_box(dst, min(cx0, cx1), max(cx0, cx1), ay0, ay1, min(cz0, cz1), max(cz0, cz1), mat_i)

    span_h = y1 - y0
    base_top = y0 + min(0.42, span_h * 0.15)
    cap_bot = y1 - min(0.46, span_h * 0.18)

    # Molded Attic plinth & torus base
    pbox(-half_w - 0.06, half_w + 0.06, y0, y0 + 0.16, -0.04, depth + 0.05, MAT_WEATHERED)
    pbox(-half_w - 0.03, half_w + 0.03, y0 + 0.16, base_top, -0.04, depth + 0.02, MAT_WEATHERED)

    # Recessed shaft backing + projecting flute arris ribs
    pbox(-half_w, half_w, base_top, cap_bot, -0.04, depth - 0.035, MAT_LIMESTONE)
    if flutes >= 2:
        n_ribs = flutes + 1
        rib_hw = (2.0 * half_w) / (n_ribs * 3.2)
        for i in range(n_ribs):
            u = -half_w + rib_hw + (2.0 * half_w - 2.0 * rib_hw) * (i / (n_ribs - 1))
            pbox(u - rib_hw, u + rib_hw, base_top + 0.03, cap_bot - 0.03, depth - 0.04, depth + 0.005, MAT_LIMESTONE)

    # Multi-tier carved Corinthian acanthus capital + molded abacus
    pbox(-half_w - 0.02, half_w + 0.02, cap_bot, cap_bot + 0.08, -0.04, depth + 0.02, MAT_FRIEZE)
    pbox(-half_w - 0.05, half_w + 0.05, cap_bot + 0.08, y1 - 0.15, -0.04, depth + 0.06, MAT_FRIEZE)
    pbox(-half_w - 0.09, half_w + 0.09, y1 - 0.15, y1, -0.04, depth + 0.10, MAT_FRIEZE)


def _add_clean_diocletian_window(
    dst,
    axis: str,
    end_coord: float,
    center_perp: float,
    spring_y: float,
    inner_r: float,
    mullions: int = 5,
    wall_t: float = 0.42,
):
    """
    Watertight museum-grade semicircular Diocletian thermal window strictly clipped to the
    vault intrados (ZERO protrusion through the outer cream-plaster barrel shell!):
      - Molded horizontal stone sill beam
      - Curved stone arch perimeter reveal frame hugging the barrel intrados
      - Vertical stone mullions whose angled tops hug the curved intrados cleanly
      - Subtle horizontal bronze transom bar
    """
    ht = wall_t * 0.5

    # 1. Molded horizontal sill beam
    if axis == "x":
        add_tj_box(
            dst,
            end_coord - ht - 0.06, end_coord + ht + 0.06,
            spring_y - 0.16, spring_y + 0.22,
            center_perp - inner_r - 0.16, center_perp + inner_r + 0.16,
            MAT_LIMESTONE,
        )
        add_tj_box(
            dst,
            end_coord - ht - 0.12, end_coord + ht + 0.12,
            spring_y + 0.14, spring_y + 0.26,
            center_perp - inner_r - 0.22, center_perp + inner_r + 0.22,
            MAT_FRIEZE,
        )
    else:
        add_tj_box(
            dst,
            center_perp - inner_r - 0.16, center_perp + inner_r + 0.16,
            spring_y - 0.16, spring_y + 0.22,
            end_coord - ht - 0.06, end_coord + ht + 0.06,
            MAT_LIMESTONE,
        )
        add_tj_box(
            dst,
            center_perp - inner_r - 0.22, center_perp + inner_r + 0.22,
            spring_y + 0.14, spring_y + 0.26,
            end_coord - ht - 0.12, end_coord + ht + 0.12,
            MAT_FRIEZE,
        )

    # 2. Curved semicircular plaster/stone perimeter arch frame (strictly within inner_r + 0.14!)
    segs = 24
    r_frame_in = inner_r - 0.30
    r_frame_out = inner_r + 0.14  # stays strictly inside outer shell (inner_r + 0.52)
    bm_f = bmesh.new()
    in_a, in_b, out_a, out_b = [], [], [], []
    for s in range(segs + 1):
        ang = math.pi * s / segs
        cp, sp = math.cos(ang), math.sin(ang)
        if axis == "x":
            in_a.append(bm_f.verts.new(tj(end_coord - ht, spring_y + r_frame_in * sp, center_perp + r_frame_in * cp)))
            in_b.append(bm_f.verts.new(tj(end_coord + ht, spring_y + r_frame_in * sp, center_perp + r_frame_in * cp)))
            out_a.append(bm_f.verts.new(tj(end_coord - ht, spring_y + r_frame_out * sp, center_perp + r_frame_out * cp)))
            out_b.append(bm_f.verts.new(tj(end_coord + ht, spring_y + r_frame_out * sp, center_perp + r_frame_out * cp)))
        else:
            in_a.append(bm_f.verts.new(tj(center_perp + r_frame_in * cp, spring_y + r_frame_in * sp, end_coord - ht)))
            in_b.append(bm_f.verts.new(tj(center_perp + r_frame_in * cp, spring_y + r_frame_in * sp, end_coord + ht)))
            out_a.append(bm_f.verts.new(tj(center_perp + r_frame_out * cp, spring_y + r_frame_out * sp, end_coord - ht)))
            out_b.append(bm_f.verts.new(tj(center_perp + r_frame_out * cp, spring_y + r_frame_out * sp, end_coord + ht)))
    for s in range(segs):
        for q in (
            (out_a[s], out_a[s + 1], in_a[s + 1], in_a[s]),
            (in_b[s], in_b[s + 1], out_b[s + 1], out_b[s]),
            (in_a[s], in_a[s + 1], in_b[s + 1], in_b[s]),
            (out_b[s], out_b[s + 1], out_a[s + 1], out_a[s]),
        ):
            try:
                bm_f.faces.new(q)
            except ValueError:
                pass
    for idx in (0, segs):
        try:
            bm_f.faces.new((in_a[idx], out_a[idx], out_b[idx], in_b[idx]))
        except ValueError:
            pass
    merge_bm(dst, bm_f, MAT_VAULT_PLASTER)

    # 3. Sloped-top vertical stone mullions hugging the curved arch cleanly
    mw = max(0.15, min(0.24, inner_r * 0.044))
    r_clip = inner_r - 0.04  # safely embedded inside the arch frame, well under outer plaster!
    for i in range(1, mullions + 1):
        frac = -1.0 + 2.0 * i / (mullions + 1)
        off = frac * (inner_r * 0.84)
        p0 = off - mw
        p1 = off + mw
        if abs(p0) >= r_clip or abs(p1) >= r_clip:
            continue
        y_t0 = spring_y + math.sqrt(max(0.05, r_clip * r_clip - p0 * p0))
        y_t1 = spring_y + math.sqrt(max(0.05, r_clip * r_clip - p1 * p1))
        y_b = spring_y + 0.18
        if min(y_t0, y_t1) <= y_b + 0.25:
            continue
        bm_m = bmesh.new()
        mt = ht * 0.88
        if axis == "x":
            v = [
                bm_m.verts.new(tj(end_coord - mt, y_b,  center_perp + p0)),
                bm_m.verts.new(tj(end_coord - mt, y_b,  center_perp + p1)),
                bm_m.verts.new(tj(end_coord - mt, y_t1, center_perp + p1)),
                bm_m.verts.new(tj(end_coord - mt, y_t0, center_perp + p0)),
                bm_m.verts.new(tj(end_coord + mt, y_b,  center_perp + p0)),
                bm_m.verts.new(tj(end_coord + mt, y_b,  center_perp + p1)),
                bm_m.verts.new(tj(end_coord + mt, y_t1, center_perp + p1)),
                bm_m.verts.new(tj(end_coord + mt, y_t0, center_perp + p0)),
            ]
        else:
            v = [
                bm_m.verts.new(tj(center_perp + p0, y_b,  end_coord - mt)),
                bm_m.verts.new(tj(center_perp + p1, y_b,  end_coord - mt)),
                bm_m.verts.new(tj(center_perp + p1, y_t1, end_coord - mt)),
                bm_m.verts.new(tj(center_perp + p0, y_t0, end_coord - mt)),
                bm_m.verts.new(tj(center_perp + p0, y_b,  end_coord + mt)),
                bm_m.verts.new(tj(center_perp + p1, y_b,  end_coord + mt)),
                bm_m.verts.new(tj(center_perp + p1, y_t1, end_coord + mt)),
                bm_m.verts.new(tj(center_perp + p0, y_t0, end_coord + mt)),
            ]
        for q in (
            (v[0], v[1], v[2], v[3]),
            (v[7], v[6], v[5], v[4]),
            (v[0], v[4], v[5], v[1]),
            (v[1], v[5], v[6], v[2]),
            (v[2], v[6], v[7], v[3]),
            (v[3], v[7], v[4], v[0]),
        ):
            bm_m.faces.new(q)
        merge_bm(dst, bm_m, MAT_LIMESTONE)

    # 4. Horizontal bronze mid-transom bar
    trans_y = spring_y + inner_r * 0.40
    trans_half = math.sqrt(max(0.1, (inner_r - 0.16) ** 2 - (inner_r * 0.40) ** 2))
    if axis == "x":
        add_tj_box(
            dst,
            end_coord - 0.05, end_coord + 0.05,
            trans_y - 0.045, trans_y + 0.045,
            center_perp - trans_half, center_perp + trans_half,
            MAT_BRONZE,
        )
    else:
        add_tj_box(
            dst,
            center_perp - trans_half, center_perp + trans_half,
            trans_y - 0.045, trans_y + 0.045,
            end_coord - 0.05, end_coord + 0.05,
            MAT_BRONZE,
        )


def _add_quarter_barrel_aisle_vault(
    dst,
    x0: float,
    x1: float,
    z_inner: float,
    z_outer: float,
    y_eave: float,
    y_crest: float,
    thickness: float = 0.42,
    segs: int = 12,
):
    """
    Watertight smooth pale-plaster quarter-barrel lean-to vault covering the Great Bath
    North & South side aisles (exact Bath Museum scale-model convex curved side-aisle roof!).
    Sweeps smoothly from outer schola eaves (z_outer, y_eave) up to nave clerestory (z_inner, y_crest).
    """
    bm = bmesh.new()
    phi0 = 0.10 * math.pi
    phi1 = 0.50 * math.pi
    c0, c1 = math.cos(phi0), math.cos(phi1)
    s0, s1 = math.sin(phi0), math.sin(phi1)

    ext_0, ext_1, int_0, int_1 = [], [], [], []
    for k in range(segs + 1):
        phi = phi0 + (phi1 - phi0) * (k / segs)
        uz = (math.cos(phi) - c1) / (c0 - c1)  # 1 at outer eave -> 0 at inner wall
        uy = (math.sin(phi) - s0) / (s1 - s0)  # 0 at outer eave -> 1 at inner crest
        zv = z_inner + (z_outer - z_inner) * uz
        yv_ext = y_eave + (y_crest - y_eave) * uy
        yv_int = yv_ext - thickness
        ext_0.append(bm.verts.new(tj(x0, yv_ext, zv)))
        ext_1.append(bm.verts.new(tj(x1, yv_ext, zv)))
        int_0.append(bm.verts.new(tj(x0, yv_int, zv)))
        int_1.append(bm.verts.new(tj(x1, yv_int, zv)))

    for k in range(segs):
        # Smooth pale-plaster exterior curve
        fo = bm.faces.new((ext_0[k], ext_1[k], ext_1[k + 1], ext_0[k + 1]))
        fo.material_index = MAT_VAULT_PLASTER
        # Coffered interior aisle ceiling
        fi = bm.faces.new((int_0[k], int_0[k + 1], int_1[k + 1], int_1[k]))
        fi.material_index = MAT_VAULT
        # Watertight end-caps at x0 and x1
        fe0 = bm.faces.new((ext_0[k], ext_0[k + 1], int_0[k + 1], int_0[k]))
        fe0.material_index = MAT_VAULT_PLASTER
        fe1 = bm.faces.new((int_1[k], int_1[k + 1], ext_1[k + 1], ext_1[k]))
        fe1.material_index = MAT_VAULT_PLASTER

    # Outer eave & inner wall junction closures
    f_out = bm.faces.new((int_0[0], int_1[0], ext_1[0], ext_0[0]))
    f_out.material_index = MAT_LIMESTONE
    f_in = bm.faces.new((ext_0[segs], ext_1[segs], int_1[segs], int_0[segs]))
    f_in.material_index = MAT_LIMESTONE

    merge_bm_multimat(dst, bm)


def _add_solid_semicircular_lunette(
    dst,
    axis: str,
    coord: float,
    center_perp: float,
    spring_y: float,
    radius: float,
    thickness: float = 0.48,
    segs: int = 18,
    mat_ext=MAT_VAULT_PLASTER,
    mat_int=MAT_OPUS_RED,
):
    """Watertight solid semicircular lunette wall closing the arched end of a rectangular alcove hood."""
    ht = thickness * 0.5
    bm = bmesh.new()
    v_a, v_b = [], []
    for s in range(segs + 1):
        ang = math.pi * s / segs
        p = center_perp + radius * math.cos(ang)
        y = spring_y + radius * math.sin(ang)
        if axis == "x":
            v_a.append(bm.verts.new(tj(coord - ht, y, p)))
            v_b.append(bm.verts.new(tj(coord + ht, y, p)))
        else:
            v_a.append(bm.verts.new(tj(p, y, coord - ht)))
            v_b.append(bm.verts.new(tj(p, y, coord + ht)))
    fa = bm.faces.new(v_a)
    fa.material_index = mat_ext
    fb = bm.faces.new(list(reversed(v_b)))
    fb.material_index = mat_int
    for s in range(segs):
        fe = bm.faces.new((v_a[s], v_a[s + 1], v_b[s + 1], v_b[s]))
        fe.material_index = mat_ext
    fbot = bm.faces.new((v_a[-1], v_a[0], v_b[0], v_b[-1]))
    fbot.material_index = MAT_LIMESTONE
    merge_bm_multimat(dst, bm)


def _add_carved_stone_bench(dst, cx: float, cz: float, length: float, depth: float, axis: str = "x", y0: float = 0.0):
    """Watertight classical Roman Bath-stone bench with beveled seat & carved scroll leg slabs."""
    hl = length * 0.5
    hd = depth * 0.5
    seat_y0, seat_y1 = y0 + 0.42, y0 + 0.51
    if axis == "x":
        add_tj_box(dst, cx - hl, cx + hl, seat_y0, seat_y1, cz - hd, cz + hd, MAT_LIMESTONE, bevel=0.015)
        for sgn in (-1.0, 1.0):
            lx = cx + sgn * (hl - 0.24)
            add_tj_box(dst, lx - 0.11, lx + 0.11, y0, y0 + 0.12, cz - hd + 0.02, cz + hd - 0.02, MAT_WEATHERED)
            add_tj_box(dst, lx - 0.08, lx + 0.08, y0 + 0.12, seat_y0, cz - hd + 0.05, cz + hd - 0.05, MAT_FRIEZE)
    else:
        add_tj_box(dst, cx - hd, cx + hd, seat_y0, seat_y1, cz - hl, cz + hl, MAT_LIMESTONE, bevel=0.015)
        for sgn in (-1.0, 1.0):
            lz = cz + sgn * (hl - 0.24)
            add_tj_box(dst, cx - hd + 0.02, cx + hd - 0.02, y0, y0 + 0.12, lz - 0.11, lz + 0.11, MAT_WEATHERED)
            add_tj_box(dst, cx - hd + 0.05, cx + hd - 0.05, y0 + 0.12, seat_y0, lz - 0.08, lz + 0.08, MAT_FRIEZE)


# ==============================================================================
# MAIN GREAT BATH BUILDER
# ==============================================================================

def build_great_bath():
    bm = bmesh.new()

    px0, px1, pz0, pz1 = GB_POOL  # (-10.0, 10.0, -5.0, 5.0)
    pool_floor_y = -1.45
    wall_t = 0.62
    ht = wall_t * 0.5
    eave_y = 6.35
    aisle_crest_y = 7.42
    nave_spring_y = 10.80
    nave_inner_r = GB_PIER_Z  # 5.35

    # ==========================================================================
    # 1. SCHOLA PERIMETER FLAGSTONE WALKWAYS & CARVED DRAINAGE GUTTERS
    # ==========================================================================
    # Four strictly disjoint floor slabs framing exact pool cutout [-10..10] x [-5..5]
    # and stopping cleanly at Z = ±9.0 / X = ±14.0 so exedra floors never overlap at Y = 0.0!
    add_tj_box(bm, GB_X0 - 0.31, GB_X1 + 0.31, -0.35, 0.0, GB_Z0, pz0,   MAT_FLAGSTONE)
    add_tj_box(bm, GB_X0 - 0.31, GB_X1 + 0.31, -0.35, 0.0, pz1,   GB_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, GB_X0 - 0.31, px0,          -0.35, 0.0, pz0,   pz1,   MAT_FLAGSTONE)
    add_tj_box(bm, px1,          GB_X1 + 0.31, -0.35, 0.0, pz0,   pz1,   MAT_FLAGSTONE)

    # Subtle Roman perimeter stone drainage gutter & slotted bronze grates hugging solid walls
    for sgn_z in (-1.0, 1.0):
        gz0, gz1 = sgn_z * 8.50, sgn_z * 8.66
        zlo, zhi = min(gz0, gz1), max(gz0, gz1)
        for (gx0, gx1) in [(-5.8, -3.2), (3.2, 5.8), (11.95, 13.55)]:
            add_tj_box(bm, gx0, gx1, 0.002, 0.022, zlo, zhi, MAT_WEATHERED)
            mx = 0.5 * (gx0 + gx1)
            add_tj_box(bm, mx - 0.38, mx + 0.38, 0.022, 0.030, zlo + 0.03, zhi - 0.03, MAT_LEAD)
            for k in range(5):
                bx = mx - 0.30 + k * 0.15
                add_tj_box(bm, bx - 0.018, bx + 0.018, 0.030, 0.038, zlo + 0.02, zhi - 0.02, MAT_BRONZE)

    # ==========================================================================
    # 2. GREAT BATH POOL BASIN: 4 CONTINUOUS STEPS + 45 HAMMERED MENDIP LEAD SHEETS
    # ==========================================================================
    # Thick Mendip lead floor slab (Y = -1.78 .. -1.45)
    add_tj_box(bm, px0 - 0.35, px1 + 0.35, -1.78, pool_floor_y, pz0 - 0.35, pz1 + 0.35, MAT_LEAD)

    # 45 hammered Mendip lead sheets (9 along X x 5 along Z inside inner pool floor)
    # 4 continuous steps across 1.32m margin -> inner flat lead basin is [-8.68..8.68] x [-3.68..3.68]
    step_count = 4
    step_margin = 1.32
    step_tread = step_margin / step_count  # 0.33m per tread
    in_x0, in_x1 = px0 + step_margin, px1 - step_margin
    in_z0, in_z1 = pz0 + step_margin, pz1 - step_margin

    for ix in range(1, 9):
        sx = in_x0 + (in_x1 - in_x0) * (ix / 9.0)
        add_tj_box(bm, sx - 0.024, sx + 0.024, pool_floor_y + 0.002, pool_floor_y + 0.024, in_z0, in_z1, MAT_LEAD)
    for iz in range(1, 5):
        sz = in_z0 + (in_z1 - in_z0) * (iz / 5.0)
        add_tj_box(bm, in_x0, in_x1, pool_floor_y + 0.002, pool_floor_y + 0.024, sz - 0.024, sz + 0.024, MAT_LEAD)
    # Upturned perimeter hammered lead flashing lip
    add_tj_box(bm, in_x0 - 0.04, in_x1 + 0.04, pool_floor_y + 0.002, pool_floor_y + 0.05, in_z0 - 0.04, in_z0 + 0.04, MAT_LEAD)
    add_tj_box(bm, in_x0 - 0.04, in_x1 + 0.04, pool_floor_y + 0.002, pool_floor_y + 0.05, in_z1 - 0.04, in_z1 + 0.04, MAT_LEAD)
    add_tj_box(bm, in_x0 - 0.04, in_x0 + 0.04, pool_floor_y + 0.002, pool_floor_y + 0.05, in_z0 + 0.04, in_z1 - 0.04, MAT_LEAD)
    add_tj_box(bm, in_x1 - 0.04, in_x1 + 0.04, pool_floor_y + 0.002, pool_floor_y + 0.05, in_z0 + 0.04, in_z1 - 0.04, MAT_LEAD)

    # Outer pool retaining walls strictly BELOW floor slabs (Y = -1.78 .. -0.35 -> zero coplanar face overlap!)
    add_tj_box(bm, px0 - 0.35, px1 + 0.35, -1.78, -0.35, pz0 - 0.35, pz0,        MAT_WEATHERED)
    add_tj_box(bm, px0 - 0.35, px1 + 0.35, -1.78, -0.35, pz1,        pz1 + 0.35, MAT_WEATHERED)
    add_tj_box(bm, px0 - 0.35, px0,        -1.78, -0.35, pz0,        pz1,        MAT_WEATHERED)
    add_tj_box(bm, px1,        px1 + 0.35, -1.78, -0.35, pz0,        pz1,        MAT_WEATHERED)

    # 4 continuous concentric Bath-stone perimeter steps descending smoothly from 0.0 -> -1.45
    # 5 equal risers of 0.29m: treads at Y = -0.29, -0.58, -0.87, -1.16 -> lead floor -1.45
    step_rise = abs(pool_floor_y) / (step_count + 1)
    for s in range(step_count):
        y_top = -(s + 1) * step_rise
        inset = s * step_tread
        xl, xh = px0 + inset, px1 - inset
        zl, zh = pz0 + inset, pz1 - inset
        # Weathered riser core
        add_tj_box(bm, xl, xh, pool_floor_y, y_top - 0.055, zl, zl + step_tread, MAT_WEATHERED)
        add_tj_box(bm, xl, xh, pool_floor_y, y_top - 0.055, zh - step_tread, zh, MAT_WEATHERED)
        add_tj_box(bm, xl, xl + step_tread, pool_floor_y, y_top - 0.055, zl + step_tread, zh - step_tread, MAT_WEATHERED)
        add_tj_box(bm, xh - step_tread, xh, pool_floor_y, y_top - 0.055, zl + step_tread, zh - step_tread, MAT_WEATHERED)
        # Beveled Bath-stone bullnose tread overhang (+0.025m into basin)
        nt = step_tread + 0.025
        add_tj_box(bm, xl, xh, y_top - 0.055, y_top, zl, zl + nt, MAT_LIMESTONE)
        add_tj_box(bm, xl, xh, y_top - 0.055, y_top, zh - nt, zh, MAT_LIMESTONE)
        add_tj_box(bm, xl, xl + nt, y_top - 0.055, y_top, zl + nt, zh - nt, MAT_LIMESTONE)
        add_tj_box(bm, xh - nt, xh, y_top - 0.055, y_top, zl + nt, zh - nt, MAT_LIMESTONE)

    # Molded two-step coping curb around Great Bath rim (strictly stacked Y = 0.002..0.056 and 0.056..0.112!)
    for (cx0, cx1, cz0, cz1) in [
        (px0 - 0.30, px1 + 0.30, pz0 - 0.30, pz0 + 0.04),
        (px0 - 0.30, px1 + 0.30, pz1 - 0.04, pz1 + 0.30),
        (px0 - 0.30, px0 + 0.04, pz0 + 0.04, pz1 - 0.04),
        (px1 - 0.04, px1 + 0.30, pz0 + 0.04, pz1 - 0.04),
    ]:
        add_tj_box(bm, cx0, cx1, 0.002, 0.056, cz0, cz1, MAT_WEATHERED)
    for (cx0, cx1, cz0, cz1) in [
        (px0 - 0.24, px1 + 0.24, pz0 - 0.24, pz0 + 0.02),
        (px0 - 0.24, px1 + 0.24, pz1 - 0.02, pz1 + 0.24),
        (px0 - 0.24, px0 + 0.02, pz0 + 0.02, pz1 - 0.02),
        (px1 - 0.02, px1 + 0.24, pz0 + 0.02, pz1 - 0.02),
    ]:
        add_tj_box(bm, cx0, cx1, 0.056, 0.112, cz0, cz1, MAT_LIMESTONE, bevel=0.014)

    # ==========================================================================
    # 3. 12 FREESTANDING STEPPED PIERS, ENGAGED CORINTHIAN PILASTERS & ARCADES
    # ==========================================================================
    pier_hw_x = 0.42
    pier_hw_z = 0.40
    impost_y = 4.30
    arcade_top_y = 6.35

    for sgn_z in (-1.0, 1.0):
        pz_line = sgn_z * GB_PIER_Z  # ±5.35
        pool_dir = "+z" if sgn_z < 0 else "-z"
        aisle_dir = "-z" if sgn_z < 0 else "+z"

        for px in GB_PIER_XS:
            # Stepped weathered Bath-stone plinth + museum-model red waterproof dado collar!
            add_tj_box(bm, px - 0.56, px + 0.56, 0.0,  0.24, pz_line - 0.54, pz_line + 0.54, MAT_WEATHERED, bevel=0.015)
            add_tj_box(bm, px - 0.49, px + 0.49, 0.24, 0.84, pz_line - 0.47, pz_line + 0.47, MAT_OPUS_RED)
            add_tj_box(bm, px - 0.53, px + 0.53, 0.84, 0.98, pz_line - 0.51, pz_line + 0.51, MAT_WEATHERED, bevel=0.012)
            # Ashlar masonry pier shaft
            add_tj_box(bm, px - pier_hw_x, px + pier_hw_x, 0.98, 4.10, pz_line - pier_hw_z, pz_line + pier_hw_z, MAT_LIMESTONE)
            # Engaged fluted Corinthian pilasters on BOTH pool-facing & aisle-facing faces!
            _add_engaged_corinthian_pilaster(bm, px, pz_line - sgn_z * pier_hw_z, 0.98, 4.10, pool_dir,  half_w=0.26, depth=0.16, flutes=3)
            _add_engaged_corinthian_pilaster(bm, px, pz_line + sgn_z * pier_hw_z, 0.98, 4.10, aisle_dir, half_w=0.26, depth=0.16, flutes=3)
            # Stepped classical impost molding & cap block
            add_tj_box(bm, px - 0.48, px + 0.48, 4.08, 4.20, pz_line - 0.46, pz_line + 0.46, MAT_FRIEZE)
            add_tj_box(bm, px - 0.54, px + 0.54, 4.20, impost_y, pz_line - 0.52, pz_line + 0.52, MAT_LIMESTONE)
            # Upper spandrel pier masonry rising up to arcade entablature
            add_tj_box(bm, px - pier_hw_x, px + pier_hw_x, impost_y, arcade_top_y, pz_line - 0.36, pz_line + 0.36, MAT_LIMESTONE)

            # Transverse aisle tie-arch & outer schola wall respond pier across the side aisle!
            wall_z_in = sgn_z * (GB_Z1 - ht)  # ±8.69
            _add_engaged_corinthian_pilaster(bm, px, wall_z_in, 0.0, 4.20, pool_dir, half_w=0.26, depth=0.18, flutes=3)
            span_aisle = abs(wall_z_in - (pz_line + sgn_z * pier_hw_z)) - 0.16
            cz_aisle = 0.5 * (pz_line + sgn_z * pier_hw_z + wall_z_in - sgn_z * 0.16)
            add_tj_arch_bay(
                bm, px, cz_aisle, "z",
                span_clear=span_aisle, thickness=0.52,
                spring_y=4.30, top_y=6.12,
                segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
                with_keystone=True, with_archivolt=False, arch_depth=0.28,
            )

        # Engaged wall responds at East & West end walls (X = ±13.69) along Z = ±5.35
        for sgn_x in (-1.0, 1.0):
            rx = sgn_x * (GB_X1 - ht - 0.24)  # ±13.45
            add_tj_box(bm, rx - 0.28, rx + 0.28, 0.0,  0.96, pz_line - 0.48, pz_line + 0.48, MAT_WEATHERED)
            add_tj_box(bm, rx - 0.24, rx + 0.24, 0.96, 4.12, pz_line - 0.40, pz_line + 0.40, MAT_LIMESTONE)
            add_tj_box(bm, rx - 0.30, rx + 0.30, 4.12, impost_y, pz_line - 0.46, pz_line + 0.46, MAT_FRIEZE)
            add_tj_box(bm, rx - 0.26, rx + 0.26, impost_y, arcade_top_y, pz_line - 0.36, pz_line + 0.36, MAT_LIMESTONE)

        # 5 Interior longitudinal keyed voussoir arches between consecutive piers
        for i in range(len(GB_PIER_XS) - 1):
            x_a = GB_PIER_XS[i] + pier_hw_x
            x_b = GB_PIER_XS[i + 1] - pier_hw_x
            cx_bay = 0.5 * (x_a + x_b)
            add_tj_arch_bay(
                bm, cx_bay, pz_line, "x",
                span_clear=(x_b - x_a), thickness=0.72,
                spring_y=impost_y, top_y=arcade_top_y,
                segs=11, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
                with_keystone=True, with_archivolt=True, arch_depth=0.34,
            )

        # 2 End longitudinal keyed voussoir arches (West & East bays)
        for (x_a, x_b) in [
            (GB_X0 + ht + 0.48, GB_PIER_XS[0] - pier_hw_x),
            (GB_PIER_XS[-1] + pier_hw_x, GB_X1 - ht - 0.48),
        ]:
            cx_bay = 0.5 * (x_a + x_b)
            add_tj_arch_bay(
                bm, cx_bay, pz_line, "x",
                span_clear=(x_b - x_a), thickness=0.72,
                spring_y=impost_y, top_y=arcade_top_y,
                segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
                with_keystone=True, with_archivolt=True, arch_depth=0.32,
            )

        # Continuous Nave Entablature & 3D Dentilled Cornice over lower arcade (Y = 6.35 .. 7.30)
        add_tj_box(bm, GB_X0 + 0.1, GB_X1 - 0.1, 6.35, 6.62, pz_line - 0.42, pz_line + 0.42, MAT_LIMESTONE)
        add_tj_box(bm, GB_X0 + 0.1, GB_X1 - 0.1, 6.62, 6.96, pz_line - 0.40, pz_line + 0.40, MAT_FRIEZE)
        add_tj_molded_cornice(
            bm, "x", pz_line, GB_X0 + 0.1, GB_X1 - 0.1,
            y_bot=6.92, total_h=0.40,
            proj_dir=(-1 if sgn_z > 0 else 1),  # projects dramatically into central pool nave!
            depth=0.42, with_dentils=True, core_half=0.38, dentil_spacing=0.38,
        )

    # ==========================================================================
    # 4. NAVE CLERESTORY WALLS: 7 MULLIONED ARCHED CLERESTORY WINDOWS PER LONG SIDE
    # ==========================================================================
    # Exact 7 bay centers matching the 7 lower arcade arches (matches ref_model_south_gym.png!)
    bay_specs = [
        (-12.06, 2.04),
        ( -8.28, 2.52),
        ( -4.14, 2.52),
        (  0.00, 2.52),
        (  4.14, 2.52),
        (  8.28, 2.52),
        ( 12.06, 2.04),
    ]
    cl_sill_y = 7.45
    cl_crown_y = 10.52
    cl_t = 0.68
    cl_ht = cl_t * 0.5

    for sgn_z in (-1.0, 1.0):
        pz_line = sgn_z * GB_PIER_Z
        # Continuous sill plinth course (Y = 7.28 .. 7.48)
        add_tj_box(bm, GB_X0 - 0.10, GB_X1 + 0.10, 7.28, cl_sill_y + 0.04, pz_line - cl_ht - 0.04, pz_line + cl_ht + 0.04, MAT_LIMESTONE)

        # Solid masonry piers between the 7 clerestory windows + engaged pilasters
        cursor_x = GB_X0 - 0.10
        for (bx, bw) in bay_specs:
            w0 = bx - bw * 0.5
            w1 = bx + bw * 0.5
            # Solid wall pier before window
            if w0 > cursor_x + 0.02:
                add_tj_box(bm, cursor_x, w0, cl_sill_y, nave_spring_y, pz_line - cl_ht, pz_line + cl_ht, MAT_LIMESTONE)
                # Subtle engaged clerestory pilaster on pier center
                pmx = 0.5 * (cursor_x + w0)
                if (w0 - cursor_x) >= 0.70:
                    add_tj_box(bm, pmx - 0.22, pmx + 0.22, cl_sill_y, nave_spring_y - 0.12, pz_line - cl_ht - 0.08, pz_line + cl_ht + 0.08, MAT_FRIEZE)
            # Semicircular arched clerestory window head (all crowns align at Y = 10.52!)
            r_win = bw * 0.5
            w_spring = cl_crown_y - r_win
            add_tj_arch_bay(
                bm, bx, pz_line, "x",
                span_clear=bw, thickness=cl_t,
                spring_y=w_spring, top_y=nave_spring_y,
                segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
                with_keystone=True, with_archivolt=False, arch_depth=0.22,
            )
            # 2 slim vertical Bath-stone mullions dividing each clerestory window into 3 lights!
            for frac in (-1.0 / 3.0, 1.0 / 3.0):
                mx = bx + frac * (bw * 0.5)
                dx_m = abs(mx - bx)
                my_top = w_spring + math.sqrt(max(0.02, r_win * r_win - dx_m * dx_m)) + 0.04
                add_tj_box(bm, mx - 0.085, mx + 0.085, cl_sill_y, my_top, pz_line - 0.18, pz_line + 0.18, MAT_LIMESTONE)
            cursor_x = w1

        # Trailing solid wall pier at East end
        if GB_X1 + 0.10 > cursor_x + 0.02:
            add_tj_box(bm, cursor_x, GB_X1 + 0.10, cl_sill_y, nave_spring_y, pz_line - cl_ht, pz_line + cl_ht, MAT_LIMESTONE)

        # Upper clerestory cornice & exterior eaves drip shelf at vault springing (Y = 10.58 .. 10.92)
        add_tj_box(bm, GB_X0 - 0.25, GB_X1 + 0.25, 10.58, 10.88, pz_line - cl_ht - 0.12, pz_line + cl_ht + 0.12, MAT_FRIEZE)
        add_tj_molded_cornice(
            bm, "x", pz_line, GB_X0 - 0.25, GB_X1 + 0.25,
            y_bot=10.48, total_h=0.38,
            proj_dir=(1 if sgn_z > 0 else -1),  # exterior museum-model horizontal cornice band!
            depth=0.36, with_dentils=False, core_half=cl_ht,
        )

    # ==========================================================================
    # 5. MASSIVE EXPOSED PALE-PLASTER BARREL VAULT & SIDE-AISLE QUARTER VAULTS
    # ==========================================================================
    # Central Nave Exposed Pale-Plaster Barrel Vault (spring_y=10.80, inner_r=5.35, ridge spine!)
    add_tj_exposed_barrel_vault(
        bm,
        axis="x",
        length0=GB_X0 - 0.22,
        length1=GB_X1 + 0.22,
        center_perp=0.0,
        spring_y=nave_spring_y,
        inner_r=nave_inner_r,
        thickness=0.52,
        segs=24,
        bays=1,  # custom stepped interior stone ribs placed at EXACT GB_PIER_XS below!
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=(),  # zero-poke curved Diocletian windows built below!
    )
    # 6 bold stepped Bath-stone transverse interior vault ribs aligned to exact GB_PIER_XS!
    for rx in GB_PIER_XS:
        add_tj_vault_rib(
            bm, "x", 0.0, rx, nave_spring_y, nave_inner_r,
            rib_w=0.50, rib_d=0.24, segs=18, mat_idx=MAT_LIMESTONE, stepped=True,
        )

    # Giant 5-mullion Semicircular Diocletian Thermal Windows at BOTH West & East Nave Ends!
    _add_clean_diocletian_window(bm, "x", GB_X0, 0.0, nave_spring_y, nave_inner_r, mullions=5, wall_t=0.46)
    _add_clean_diocletian_window(bm, "x", GB_X1, 0.0, nave_spring_y, nave_inner_r, mullions=5, wall_t=0.46)

    # Smooth Pale-Plaster Side-Aisle Quarter-Barrel Lean-To Vaults (North & South!)
    for sgn_z in (-1.0, 1.0):
        _add_quarter_barrel_aisle_vault(
            bm,
            x0=GB_X0 - 0.20,
            x1=GB_X1 + 0.20,
            z_inner=sgn_z * (GB_PIER_Z - 0.05),
            z_outer=sgn_z * (GB_Z1 + 0.22),
            y_eave=eave_y,
            y_crest=aisle_crest_y,
            thickness=0.42,
            segs=12,
        )
        # Exterior molded limestone eaves cornice running along North & South outer schola walls
        add_tj_molded_cornice(
            bm, "x", sgn_z * GB_Z1, GB_X0 - 0.28, GB_X1 + 0.28,
            y_bot=eave_y - 0.42, total_h=0.38,
            proj_dir=(1 if sgn_z > 0 else -1),
            depth=0.38, with_dentils=True, core_half=ht, dentil_spacing=0.44,
        )

    # ==========================================================================
    # 6. OUTER SCHOLA NORTH & SOUTH WALLS + 6 PROJECTING EXEDRAE
    # ==========================================================================
    # 4 Semicircular Apses: center X = ±9.0, Z = ±9.0, outer R = 2.90m (inner R = 2.55, wall_t = 0.35)
    # -> West edge at X = -9.0 - 2.90 = -11.90: clears SW staff stair doorway X[-13.5..-11.9] cleanly!
    apse_r_in = 2.55
    apse_wall_t = GB_EXEDRA_R - apse_r_in  # 0.35m -> exact outer radius 2.90m!
    apse_spring_y = 3.45                   # outer half-dome apex = 3.45 + 2.90 = 6.35m (flush with eave_y!)

    # 2 Central Rectangular Alcoves: X[-3.0..+3.0], Z = ±9.0..±11.6
    alc_x0, alc_x1 = GB_EXEDRA_RECT_X0, GB_EXEDRA_RECT_X1
    alc_t = 0.46
    alc_in_hw = 3.0 - alc_t * 0.5  # 2.77m inner half-width
    alc_spring_y = 3.32            # barrel inner_r=2.77, thick=0.34 -> outer apex = 6.43m (matches museum model!)

    staff_dw = DOORWAYS["gb_staff_stair"]  # Z=+9.0, X[-13.5..-11.9], h=2.8

    for sgn_z in (-1.0, 1.0):
        wz = sgn_z * GB_Z1  # -9.0 or +9.0
        out_dir = math.pi * 0.5 if sgn_z > 0 else -math.pi * 0.5
        in_facing = "-z" if sgn_z > 0 else "+z"

        # Helper for solid schola wall panel with weathered lower dado & red/limestone faces
        def add_schola_seg(sx0, sx1, sy0, sy1):
            if sx1 - sx0 < 0.02 or sy1 - sy0 < 0.02:
                return
            if sy0 < 0.92 and sy1 > 0.0:
                sp = min(sy1, 0.92)
                add_tj_box(bm, sx0, sx1, sy0, sp, wz - ht, wz + ht, MAT_WEATHERED)
                if sy1 > sp + 0.01:
                    add_tj_box(bm, sx0, sx1, sp, sy1, wz - ht, wz + ht, MAT_LIMESTONE)
            else:
                add_tj_box(bm, sx0, sx1, sy0, sy1, wz - ht, wz + ht, MAT_LIMESTONE)

        # Solid wall segments along Z = ±9.0 strictly between East/West end wall inner faces (GB_X0+ht .. GB_X1-ht):
        #   1) Far West corner: X = -13.69 .. -11.55 (with SW staff stair opening on South side!)
        if sgn_z > 0:
            # South wall: SW Staff Stair Doorway X = -13.5 .. -11.9, Y = 0 .. 2.8!
            add_schola_seg(GB_X0 + ht, staff_dw["c0"], 0.0, eave_y)
            add_schola_seg(staff_dw["c1"], GB_EXEDRA_WEST_X - apse_r_in, 0.0, eave_y)
            # Stone lintel & upper wall above staff doorway
            add_tj_box(bm, staff_dw["c0"] - 0.14, staff_dw["c1"] + 0.14, staff_dw["h"], staff_dw["h"] + 0.24, wz - ht - 0.06, wz + ht + 0.06, MAT_FRIEZE)
            add_schola_seg(staff_dw["c0"], staff_dw["c1"], staff_dw["h"] + 0.24, eave_y)
            # Molded stone door jambs
            add_tj_box(bm, staff_dw["c0"] - 0.12, staff_dw["c0"] + 0.02, 0.0, staff_dw["h"], wz - ht - 0.04, wz + ht + 0.04, MAT_WEATHERED)
            add_tj_box(bm, staff_dw["c1"] - 0.02, staff_dw["c1"] + 0.12, 0.0, staff_dw["h"], wz - ht - 0.04, wz + ht + 0.04, MAT_WEATHERED)
        else:
            add_schola_seg(GB_X0 + ht, GB_EXEDRA_WEST_X - apse_r_in, 0.0, eave_y)

        #   2) Between West apse (-6.45) and Central alcove (-2.77)
        add_schola_seg(GB_EXEDRA_WEST_X + apse_r_in, -alc_in_hw, 0.0, eave_y)
        #   3) Between Central alcove (+2.77) and East apse (+6.45)
        add_schola_seg(alc_in_hw, GB_EXEDRA_EAST_X - apse_r_in, 0.0, eave_y)
        #   4) Far East corner (+11.55 .. +13.69)
        add_schola_seg(GB_EXEDRA_EAST_X + apse_r_in, GB_X1 - ht, 0.0, eave_y)

        # Sculpted wall niches mounted on the solid inner schola bays at X = ±4.60!
        for nx in (-4.60, 4.60):
            add_tj_wall_niche(bm, nx, 1.05, wz - sgn_z * ht, facing=in_facing, w=1.25, h=2.35, d=0.34)

        # --- 4 Semicircular Apsidal Exedrae (X = ±9.0, Z = ±9.0) ---
        for ax in (GB_EXEDRA_WEST_X, GB_EXEDRA_EAST_X):
            # Arch head opening into apse in main schola wall
            add_tj_arch_bay(
                bm, ax, wz, "x",
                span_clear=apse_r_in * 2.0, thickness=wall_t,
                spring_y=apse_spring_y, top_y=eave_y,
                segs=11, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
                with_keystone=True, with_archivolt=True, arch_depth=0.28,
            )
            # Semicircular flagstone floor slab (strictly disjoint from schola floor along Z = ±9.0!)
            ang0 = out_dir - math.pi * 0.5
            ang1 = out_dir + math.pi * 0.5
            fpts = [(ax, wz)]
            for s in range(17):
                a = ang0 + (ang1 - ang0) * (s / 16.0)
                fpts.append((ax + (GB_EXEDRA_R + 0.05) * math.cos(a), wz + (GB_EXEDRA_R + 0.05) * math.sin(a)))
            add_tj_quad_prism(bm, fpts, -0.35, 0.0, MAT_FLAGSTONE)

            # Watertight apse drum + smooth pale-plaster exterior half-dome + red opus signinum interior!
            add_tj_exposed_half_dome_apse(
                bm, ax, wz,
                inner_r=apse_r_in,
                y_floor=0.0,
                y_spring=apse_spring_y,
                dir_angle=out_dir,
                wall_t=apse_wall_t,
                ext_mat=MAT_VAULT_PLASTER,
                int_mat=MAT_OPUS_RED,
                segs=18,
                rings=9,
            )
            # Exterior weathered base plinth & interior weathered dado + carved curved stibadium bench!
            add_tj_annular_ring(bm, ax, wz, 0.0, 0.42, GB_EXEDRA_R - 0.02, GB_EXEDRA_R + 0.08, 16, ang0, ang1, MAT_WEATHERED)
            add_tj_annular_ring(bm, ax, wz, 0.0, 0.88, apse_r_in - 0.04, apse_r_in + 0.04, 16, ang0, ang1, MAT_WEATHERED)
            add_tj_annular_ring(bm, ax, wz, 0.88, 0.98, apse_r_in - 0.08, apse_r_in + 0.04, 16, ang0, ang1, MAT_FRIEZE)
            # Curved Bath-stone bench (leaves walkable interior r < 2.10m clear!)
            ba0, ba1 = ang0 + 0.16, ang1 - 0.16
            add_tj_annular_ring(bm, ax, wz, 0.42, 0.51, apse_r_in - 0.46, apse_r_in - 0.01, 14, ba0, ba1, MAT_LIMESTONE)
            for k in range(4):
                la = ba0 + (ba1 - ba0) * (k / 3.0)
                add_tj_annular_ring(bm, ax, wz, 0.0, 0.42, apse_r_in - 0.42, apse_r_in - 0.03, 1, la - 0.05, la + 0.05, MAT_WEATHERED)
            # Subtle exterior bronze-grilled small vent window on apse apex (museum model signature detail!)
            vx = ax
            vz = wz + sgn_z * (GB_EXEDRA_R + 0.01)
            add_tj_box(bm, vx - 0.30, vx + 0.30, 1.55, 2.05, vz - 0.06, vz + 0.06, MAT_FRIEZE)
            add_tj_box(bm, vx - 0.22, vx + 0.22, 1.63, 1.97, vz - 0.08, vz + 0.08, MAT_BRONZE)

        # --- 2 Central Rectangular Alcoves (X = -3.0..+3.0, Z = ±9.0..±11.6) ---
        z_far = sgn_z * (GB_Z1 + GB_EXEDRA_RECT_D)  # ±11.6
        # Strictly disjoint alcove floor slab starting at Z = ±9.0!
        if sgn_z < 0:
            add_tj_box(bm, alc_x0 - 0.24, alc_x1 + 0.24, -0.35, 0.0, z_far - 0.24, wz, MAT_FLAGSTONE)
            side_z0, side_z1 = z_far + 0.24, wz - ht  # strictly between North end wall & schola outer face!
        else:
            add_tj_box(bm, alc_x0 - 0.24, alc_x1 + 0.24, -0.35, 0.0, wz, z_far + 0.24, MAT_FLAGSTONE)
            side_z0, side_z1 = wz + ht, z_far - 0.24  # strictly between schola outer face & South end wall!

        # Grand opening arch in main schola wall into the central alcove
        add_tj_arch_bay(
            bm, 0.0, wz, "x",
            span_clear=alc_in_hw * 2.0, thickness=wall_t,
            spring_y=alc_spring_y, top_y=eave_y,
            segs=11, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
            with_keystone=True, with_archivolt=True, arch_depth=0.28,
        )

        # Left & Right masonry side walls of the rectangular alcove (trimmed cleanly inside end walls!)
        for sx in (alc_x0, alc_x1):
            add_tj_box(bm, sx - alc_t * 0.5, sx + alc_t * 0.5, 0.0, 0.90, side_z0, side_z1, MAT_WEATHERED)
            add_tj_box(bm, sx - alc_t * 0.5, sx + alc_t * 0.5, 0.90, alc_spring_y + 0.06, side_z0, side_z1, MAT_LIMESTONE)
            # Red opus signinum interior wall plaster panel (strictly inside alcove face)
            in_sgn = 1.0 if sx < 0 else -1.0
            px_in = sx + in_sgn * (alc_t * 0.5)
            add_tj_box(bm, min(px_in, px_in + in_sgn * 0.04), max(px_in, px_in + in_sgn * 0.04), 0.92, alc_spring_y - 0.05, side_z0 + 0.04, side_z1 - 0.04, MAT_OPUS_RED)
            # Exterior molded cornice along alcove side wall eaves
            add_tj_box(bm, sx - alc_t * 0.5 - 0.08, sx + alc_t * 0.5 + 0.08, alc_spring_y - 0.16, alc_spring_y + 0.04, side_z0, side_z1, MAT_FRIEZE)

        # Smooth pale-plaster arched barrel hood crowning the rectangular alcove!
        hood_z0 = (z_far - 0.24) if sgn_z < 0 else wz
        hood_z1 = wz if sgn_z < 0 else (z_far + 0.24)
        add_tj_exposed_barrel_vault(
            bm,
            axis="z",
            length0=hood_z0,
            length1=hood_z1,
            center_perp=0.0,
            spring_y=alc_spring_y,
            inner_r=alc_in_hw,
            thickness=0.34,
            segs=18,
            bays=1,
            ext_mat=MAT_VAULT_PLASTER,
            int_mat=MAT_OPUS_RED,
            ridge_spine=False,
            end_windows=(),
        )

        # End wall of each central rectangular alcove (Z = -11.6 North vs Z = +11.6 South!)
        if sgn_z < 0:
            # NORTH CENTRAL ALCOVE (Z = -11.6): solid back wall + Gaius's raised Bath-stone dais!
            add_tj_box(bm, alc_x0 - alc_t * 0.5, alc_x1 + alc_t * 0.5, 0.0, 0.90, z_far - 0.24, z_far + 0.24, MAT_WEATHERED)
            add_tj_box(bm, alc_x0 - alc_t * 0.5, alc_x1 + alc_t * 0.5, 0.90, alc_spring_y + 0.02, z_far - 0.24, z_far + 0.24, MAT_LIMESTONE)
            # Red opus signinum interior back panel + sculpted aedicula niche behind Gaius's desk
            add_tj_box(bm, -alc_in_hw + 0.04, alc_in_hw - 0.04, 0.92, alc_spring_y - 0.05, z_far + 0.24, z_far + 0.28, MAT_OPUS_RED)
            add_tj_wall_niche(bm, 0.0, 1.15, z_far + 0.26, facing="+z", w=1.40, h=2.15, d=0.34)
            # Solid arched cream-plaster lunette closing the North barrel hood (inset 2cm behind rim -> zero coplanar!)
            _add_solid_semicircular_lunette(
                bm, "z", z_far, 0.0, alc_spring_y + 0.02, alc_in_hw + 0.14,
                thickness=0.40, segs=18, mat_ext=MAT_VAULT_PLASTER, mat_int=MAT_OPUS_RED,
            )
            # Exterior molded cornice & subtle bronze vent grille matching museum model
            add_tj_box(bm, -3.32, 3.32, alc_spring_y - 0.16, alc_spring_y + 0.04, z_far - 0.34, z_far - 0.22, MAT_FRIEZE)
            add_tj_box(bm, -0.36, 0.36, 1.65, 2.20, z_far - 0.30, z_far - 0.23, MAT_FRIEZE)
            add_tj_box(bm, -0.26, 0.26, 1.74, 2.11, z_far - 0.32, z_far - 0.29, MAT_BRONZE)

            # GAIUS'S RAISED BATH-STONE DAIS (exact blueprint.ts GAIUS_DAIS: X[-2.4..2.4], Z[-11.3..-9.1], Y=0.24!)
            add_tj_box(bm, -2.44, 2.44, 0.002, 0.12, -11.32, -9.06, MAT_WEATHERED)
            add_tj_box(bm, -2.40, 2.40, 0.12,  0.24, -11.30, -9.10, MAT_LIMESTONE, bevel=0.015)
        else:
            # SOUTH CENTRAL ALCOVE (Z = +11.6): OPEN PORTAL X[-1.8..+1.8], Y[0..3.8] to South Roman Gym!
            gym_dw = DOORWAYS["gb_to_gym"]  # pos=11.6, c0=-1.8, c1=1.8, h=3.8
            gx0, gx1, gh = gym_dw["c0"], gym_dw["c1"], gym_dw["h"]
            # Flanking piers left & right of open Gym portal (up to alc_spring_y = 3.32 on outer corners,
            # stepping neatly up to gh = 3.80 inside the barrel arch curve!)
            for (px_a, px_b) in [(alc_x0 - alc_t * 0.5, gx0), (gx1, alc_x1 + alc_t * 0.5)]:
                add_tj_box(bm, px_a, px_b, 0.0, 0.90, z_far - 0.24, z_far + 0.24, MAT_WEATHERED)
                add_tj_box(bm, px_a, px_b, 0.90, alc_spring_y + 0.02, z_far - 0.24, z_far + 0.24, MAT_LIMESTONE)
            # Molded doorway jambs & carved lintel cleanly inside the curved barrel width (X[-2.10..+2.10], Y=3.80!)
            add_tj_box(bm, gx0 - 0.24, gx0 + 0.02, 0.0, gh, z_far - 0.28, z_far + 0.28, MAT_WEATHERED)
            add_tj_box(bm, gx1 - 0.02, gx1 + 0.24, 0.0, gh, z_far - 0.28, z_far + 0.28, MAT_WEATHERED)
            add_tj_box(bm, gx0 - 0.30, gx1 + 0.30, gh, gh + 0.26, z_far - 0.32, z_far + 0.32, MAT_FRIEZE)
            # Exterior molded brow molding across Z = +11.6 at spring line
            add_tj_box(bm, -3.32, gx0 - 0.24, alc_spring_y - 0.16, alc_spring_y + 0.04, z_far + 0.22, z_far + 0.34, MAT_FRIEZE)
            add_tj_box(bm, gx1 + 0.24, 3.32, alc_spring_y - 0.16, alc_spring_y + 0.04, z_far + 0.22, z_far + 0.34, MAT_FRIEZE)
            # Curved arched lunette tympanum strictly ABOVE portal lintel (Y = 3.80 -> 6.22) + side spandrel triangles!
            r_lun = alc_in_hw + 0.14
            dy_cut = gh - alc_spring_y
            ang_start = math.asin(min(0.95, dy_cut / r_lun))
            ang_end = math.pi - ang_start
            bm_l = bmesh.new()
            va, vb = [], []
            n_seg = 16
            for s in range(n_seg + 1):
                a = ang_start + (ang_end - ang_start) * (s / n_seg)
                px_l = r_lun * math.cos(a)
                py_l = alc_spring_y + r_lun * math.sin(a)
                va.append(bm_l.verts.new(tj(px_l, py_l, z_far + 0.20)))
                vb.append(bm_l.verts.new(tj(px_l, py_l, z_far - 0.20)))
            fa = bm_l.faces.new(va)
            fa.material_index = MAT_VAULT_PLASTER
            fb = bm_l.faces.new(list(reversed(vb)))
            fb.material_index = MAT_OPUS_RED
            for s in range(n_seg):
                fe = bm_l.faces.new((va[s], va[s + 1], vb[s + 1], vb[s]))
                fe.material_index = MAT_VAULT_PLASTER
            fbot = bm_l.faces.new((va[-1], va[0], vb[0], vb[-1]))
            fbot.material_index = MAT_LIMESTONE
            merge_bm_multimat(bm, bm_l)
            # Side curved wedge fillers between Y = alc_spring_y (3.32) and Y = gh (3.80) flanking the lintel
            for sgn_s in (-1.0, 1.0):
                bm_w = bmesh.new()
                w_pts = []
                for k in range(5):
                    a = (0.0 if sgn_s > 0 else math.pi) + (-1.0 if sgn_s < 0 else 1.0) * (ang_start * (k / 4.0))
                    w_pts.append((r_lun * math.cos(a), alc_spring_y + r_lun * math.sin(a)))
                w_pts.append((sgn_s * (gx1 - 0.02), gh))
                w_pts.append((sgn_s * (gx1 - 0.02), alc_spring_y))
                if sgn_s < 0:
                    w_pts = list(reversed(w_pts))
                vf = [bm_w.verts.new(tj(px_w, py_w, z_far + 0.20)) for (px_w, py_w) in w_pts]
                vb2 = [bm_w.verts.new(tj(px_w, py_w, z_far - 0.20)) for (px_w, py_w) in w_pts]
                bm_w.faces.new(vf)
                bm_w.faces.new(list(reversed(vb2)))
                nw = len(w_pts)
                for k in range(nw):
                    nk = (k + 1) % nw
                    bm_w.faces.new((vf[k], vf[nk], vb2[nk], vb2[k]))
                merge_bm(bm, bm_w, MAT_VAULT_PLASTER)

    # ==========================================================================
    # 7. WEST (X = -14.0) & EAST (X = +14.0) END WALLS + GRAND ARCHED PORTALS
    # ==========================================================================
    cb_dw = DOORWAYS["gb_to_cb"]        # pos=-14.0, Z[-2.0..+2.0], h=4.6
    ss_dw = DOORWAYS["gb_to_ss_pass"]   # pos=-14.0, Z[-8.2..-6.4], h=3.4
    lu_dw = DOORWAYS["gb_to_lucas"]     # pos=+14.0, Z[-2.0..+2.0], h=4.6

    for sgn_x in (-1.0, 1.0):
        wx = sgn_x * GB_X1  # -14.0 or +14.0
        in_facing = "+x" if sgn_x < 0 else "-x"

        def add_end_seg(sz0, sz1, sy0, sy1):
            if sz1 - sz0 < 0.02 or sy1 - sy0 < 0.02:
                return
            if sy0 < 0.92 and sy1 > 0.0:
                sp = min(sy1, 0.92)
                add_tj_box(bm, wx - ht, wx + ht, sy0, sp, sz0, sz1, MAT_WEATHERED)
                if sy1 > sp + 0.01:
                    add_tj_box(bm, wx - ht, wx + ht, sp, sy1, sz0, sz1, MAT_LIMESTONE)
            else:
                add_tj_box(bm, wx - ht, wx + ht, sy0, sy1, sz0, sz1, MAT_LIMESTONE)

        # Central nave zone (Z = -5.35 .. +5.35) rises solidly to Y = 10.80 around the grand portal!
        portal = cb_dw if sgn_x < 0 else lu_dw
        p_z0, p_z1, p_h = portal["c0"], portal["c1"], portal["h"]  # -2.0 .. +2.0, h=4.6
        p_r = 0.5 * (p_z1 - p_z0)  # 2.0m
        p_spring = p_h - p_r       # 2.60m

        add_end_seg(-GB_PIER_Z, p_z0, 0.0, nave_spring_y)
        add_end_seg(p_z1, GB_PIER_Z,  0.0, nave_spring_y)
        # Molded jambs + keyed semicircular arch for the grand 4.0m portal
        add_tj_box(bm, wx - ht - 0.05, wx + ht + 0.05, 0.0, p_spring, p_z0 - 0.14, p_z0 + 0.02, MAT_WEATHERED)
        add_tj_box(bm, wx - ht - 0.05, wx + ht + 0.05, 0.0, p_spring, p_z1 - 0.02, p_z1 + 0.14, MAT_WEATHERED)
        add_tj_arch_bay(
            bm, wx, 0.5 * (p_z0 + p_z1), "z",
            span_clear=(p_z1 - p_z0), thickness=wall_t,
            spring_y=p_spring, top_y=6.35,
            segs=11, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
            with_keystone=True, with_archivolt=True, arch_depth=0.36,
        )
        # Upper nave gable wall above portal spandrel (Y = 6.35 .. 10.80)
        add_end_seg(p_z0, p_z1, 6.35, nave_spring_y)

        # Interior molded stringcourse & dentilled cornice across end wall nave (Y = 6.35..7.30 & 10.60..10.88)
        add_tj_box(bm, wx - ht - 0.08, wx + ht + 0.08, 6.35, 6.96, -GB_PIER_Z, GB_PIER_Z, MAT_FRIEZE)
        add_tj_molded_cornice(
            bm, "z", wx, -GB_PIER_Z, GB_PIER_Z,
            y_bot=6.92, total_h=0.38,
            proj_dir=(1 if sgn_x < 0 else -1),
            depth=0.36, with_dentils=True, core_half=ht, dentil_spacing=0.38,
        )
        # Sculpted interior niches flanking the grand West & East portals (Z = ±3.65)
        for nz in (-3.65, 3.65):
            add_tj_wall_niche(bm, wx - sgn_x * ht, 1.05, nz, facing=in_facing, w=1.18, h=2.30, d=0.34)

        # Side aisle end walls (Z = -9.0 .. -5.35 and +5.35 .. +9.0, height up to eave_y = 6.35)
        # South side aisle end wall (solid on both West & East)
        add_end_seg(GB_PIER_Z, GB_Z1 + ht, 0.0, eave_y)
        # North side aisle end wall: West wall has NW arch `gb_to_ss_pass` (Z = -8.2..-6.4, Y = 0..3.4)!
        if sgn_x < 0:
            sz0, sz1, sh = ss_dw["c0"], ss_dw["c1"], ss_dw["h"]  # -8.2 .. -6.4, h=3.4
            sr = 0.5 * (sz1 - sz0)  # 0.90m
            s_spring = sh - sr      # 2.50m
            add_end_seg(GB_Z0 - ht, sz0, 0.0, eave_y)
            add_end_seg(sz1, -GB_PIER_Z, 0.0, eave_y)
            add_tj_box(bm, wx - ht - 0.04, wx + ht + 0.04, 0.0, s_spring, sz0 - 0.12, sz0 + 0.02, MAT_WEATHERED)
            add_tj_box(bm, wx - ht - 0.04, wx + ht + 0.04, 0.0, s_spring, sz1 - 0.02, sz1 + 0.12, MAT_WEATHERED)
            add_tj_arch_bay(
                bm, wx, 0.5 * (sz0 + sz1), "z",
                span_clear=(sz1 - sz0), thickness=wall_t,
                spring_y=s_spring, top_y=eave_y,
                segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
                with_keystone=True, with_archivolt=True, arch_depth=0.24,
            )
        else:
            add_end_seg(GB_Z0 - ht, -GB_PIER_Z, 0.0, eave_y)

        # Curved quarter-barrel end spandrel masonry filling between Y = eave_y and quarter-vault underside
        for sgn_z in (-1.0, 1.0):
            bm_sp = bmesh.new()
            phi0, phi1 = 0.10 * math.pi, 0.50 * math.pi
            c0, c1 = math.cos(phi0), math.cos(phi1)
            s0, s1 = math.sin(phi0), math.sin(phi1)
            z_in_s = sgn_z * GB_PIER_Z
            z_out_s = sgn_z * (GB_Z1 + 0.05)
            n_sp = 10
            top_a, top_b, bot_a, bot_b = [], [], [], []
            for k in range(n_sp + 1):
                phi = phi0 + (phi1 - phi0) * (k / n_sp)
                uz = (math.cos(phi) - c1) / (c0 - c1)
                uy = (math.sin(phi) - s0) / (s1 - s0)
                zv = z_in_s + (z_out_s - z_in_s) * uz
                yv = eave_y + (aisle_crest_y - eave_y) * uy
                top_a.append(bm_sp.verts.new(tj(wx - ht, yv, zv)))
                top_b.append(bm_sp.verts.new(tj(wx + ht, yv, zv)))
                bot_a.append(bm_sp.verts.new(tj(wx - ht, eave_y - 0.05, zv)))
                bot_b.append(bm_sp.verts.new(tj(wx + ht, eave_y - 0.05, zv)))
            for k in range(n_sp):
                bm_sp.faces.new((bot_a[k], bot_a[k + 1], top_a[k + 1], top_a[k]))
                bm_sp.faces.new((top_b[k], top_b[k + 1], bot_b[k + 1], bot_b[k]))
                bm_sp.faces.new((top_a[k], top_a[k + 1], top_b[k + 1], top_b[k]))
                bm_sp.faces.new((bot_b[k], bot_b[k + 1], bot_a[k + 1], bot_a[k]))
            bm_sp.faces.new((bot_a[0], top_a[0], top_b[0], bot_b[0]))
            bm_sp.faces.new((top_a[n_sp], bot_a[n_sp], bot_b[n_sp], top_b[n_sp]))
            merge_bm(bm, bm_sp, MAT_LIMESTONE)

    # ==========================================================================
    # 8. AUTHENTIC BATH DETAILS: NW SPRAY FOUNTAIN, NORTH DRINKING PEDESTAL & BENCHES
    # ==========================================================================
    # 8a. NW Oblique Hot-Spring Spray Fountain Hood at (-9.8, 0, -4.6)
    # Angled obliquely at 45 deg across the NW pool corner, projecting slightly over the top step
    add_tj_quad_prism(bm, [(-10.05, -5.05), (-8.35, -5.05), (-10.05, -3.45)], pool_floor_y, 0.04, MAT_WEATHERED)
    add_tj_quad_prism(bm, [(-10.05, -5.05), (-8.52, -5.05), (-10.05, -3.62)], 0.04, 0.24, MAT_LIMESTONE)
    add_tj_quad_prism(bm, [(-10.05, -5.05), (-8.88, -5.05), (-10.05, -3.96)], 0.24, 0.96, MAT_LIMESTONE)
    # Sculpted stone spout plaque & angled bronze splash basin
    add_tj_quad_prism(bm, [(-9.68, -4.96), (-9.06, -4.96), (-9.86, -4.18), (-10.00, -4.32)], 0.36, 0.96, MAT_FRIEZE)
    add_tj_quad_prism(bm, [(-9.50, -4.88), (-8.74, -4.88), (-9.76, -3.86), (-9.94, -4.04)], 0.24, 0.36, MAT_BRONZE)
    # Bronze lion/thermal inflow nozzle projecting obliquely at (-9.45, 0.72, -4.45)
    add_tj_beam_3d(bm, (-9.70, 0.74, -4.70), (-9.32, 0.68, -4.34), 0.085, 0.085, MAT_BRONZE)
    # Overhanging molded stone fountain hood & turned finial
    add_tj_quad_prism(bm, [(-10.04, -5.00), (-8.68, -5.00), (-9.06, -4.34), (-9.60, -3.88), (-10.04, -4.02)], 0.96, 1.12, MAT_FRIEZE)
    add_tj_quad_prism(bm, [(-10.08, -5.04), (-8.58, -5.04), (-8.98, -4.28), (-9.56, -3.78), (-10.08, -3.94)], 1.12, 1.30, MAT_LIMESTONE)
    add_tj_lathe(
        bm, -9.66, -4.58,
        [(0.22, 1.30), (0.16, 1.44), (0.20, 1.56), (0.10, 1.70), (0.01, 1.78)],
        segs=10, mat_idx=MAT_FRIEZE,
    )
    # Mendip lead hot-spring inflow channel running from NW corner behind the hood
    add_tj_box(bm, -10.52, -9.58, -0.04, 0.048, -6.10, -4.85, MAT_LEAD)
    add_tj_box(bm, -10.62, -10.50, 0.0, 0.08, -6.10, -4.85, MAT_WEATHERED)
    add_tj_box(bm, -9.60, -9.48, 0.0, 0.08, -6.10, -4.85, MAT_WEATHERED)

    # 8b. North Central Thermal Drinking Pedestal at (0.0, 0.0, -5.35)
    add_tj_box(bm, -0.54, 0.54, 0.0, 0.18, -5.85, -4.85, MAT_WEATHERED, bevel=0.015)
    add_tj_lathe(
        bm, 0.0, -5.35,
        [
            (0.42, 0.18),
            (0.36, 0.30),
            (0.26, 0.42),
            (0.24, 0.86),
            (0.34, 0.96),
            (0.48, 1.06),
            (0.52, 1.16),
            (0.42, 1.18),
            (0.36, 1.06),
            (0.01, 1.04),
        ],
        segs=14, mat_idx=MAT_LIMESTONE,
    )
    # Inner bronze drinking basin rim & small central bubbler nozzle
    add_tj_cyl(bm, 0.0, 1.04, 1.12, -5.35, 0.34, 0.40, 14, MAT_BRONZE)
    add_tj_cyl(bm, 0.0, 1.10, 1.24, -5.35, 0.05, 0.04, 8, MAT_BRONZE)

    # 8c. Carved Bath-stone benches along East/West schola walls (keeping NW arch Z[-8.2..-6.4] clear!)
    _add_carved_stone_bench(bm, -13.22,  6.85, length=2.4, depth=0.58, axis="z")
    _add_carved_stone_bench(bm,  13.22, -6.85, length=2.4, depth=0.58, axis="z")
    _add_carved_stone_bench(bm,  13.22,  6.85, length=2.4, depth=0.58, axis="z")
    _add_carved_stone_bench(bm,  -4.60, -8.25, length=2.2, depth=0.54, axis="x")
    _add_carved_stone_bench(bm,   4.60, -8.25, length=2.2, depth=0.54, axis="x")
    _add_carved_stone_bench(bm,  -4.60,  8.25, length=2.2, depth=0.54, axis="x")
    _add_carved_stone_bench(bm,   4.60,  8.25, length=2.2, depth=0.54, axis="x")

    return _finalize_watertight_v2(bm, "AS_Great_Bath")


def _finalize_watertight_v2(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.34):
    """
    Finalizes a multi-material Aquae Sulis v2 mesh while preserving strict 2-manifold
    watertightness across every individual solid (0 open edges, 0 non-manifold edges!),
    binding all 17 v2 materials, crisp world-scale UVs & 38-deg auto-smooth normals.
    """
    deg = [f for f in bm.faces if f.calc_area() < 1e-7]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context="FACES")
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
                u = (co.y if n.x >= 0 else -co.y) * uv_scale
                v = co.z * uv_scale
            else:
                u = (co.x if n.y < 0 else -co.x) * uv_scale
                v = co.z * uv_scale
            loop[uv_layer].uv = (u, v)

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    for m in get_or_create_materials_v2():
        mesh.materials.append(m)

    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(38.0)
    mesh.validate(verbose=False)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _audit_mesh(obj):
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj.data)
    open_edges = sum(1 for e in bm_chk.edges if len(e.link_faces) == 1)
    non_manifold = sum(1 for e in bm_chk.edges if not e.is_manifold)
    non_contig = sum(1 for e in bm_chk.edges if len(e.link_faces) == 2 and not e.is_contiguous)
    zero_faces = sum(1 for f in bm_chk.faces if f.calc_area() < 1e-7)
    bm_chk.free()
    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    print(
        f"[AUDIT] {obj.name}: {tris} tris | open_edges={open_edges} | "
        f"non_manifold={non_manifold} | non_contig={non_contig} | zero_area_faces={zero_faces}"
    )
    return open_edges, non_manifold, tris


if __name__ == "__main__":
    reset_scene()
    obj = build_great_bath()
    open_e, nm_e, tris = _audit_mesh(obj)
    export_objects_glb([obj], "as_great_bath.glb")
    if open_e > 0 or nm_e > 0:
        sys.exit(f"ERROR: Mesh is not watertight (open={open_e}, non_manifold={nm_e})!")
