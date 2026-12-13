#!/usr/bin/env python3
"""
aquae_sulis_v2/build_sacred_spring.py — Museum-Grade 1:1 4th-Century Roman Baths
Sacred Spring (King's Spring) Reservoir & Vaulted Viewing Passage Builder (Aquae Sulis).

Matches the Bath Roman Baths Museum 4th-century architectural scale model & spec.py:
  - Main Reservoir Hall bounds:      X [-25.6..-13.6], Z [-24.2..-12.2]
  - South Vaulted Viewing Passage:   X [-24.6..-13.6], Z [-12.2..-8.4]
  - Irregular octagonal/polygonal Mendip-lead-lined basin (X[-24.0..-15.2], Z[-22.4..-13.8],
    floor Y = -1.65) with multi-stepped burnt-orange iron-oxide MAT_SINTER waterline masonry,
    submerged votive altar plinths, Roman gold/bronze votive coins, pewter curse tablets,
    bronze mooring rings & East arched lead overflow sluice (X = -15.2 -> -13.6)
  - Walkable flagstone viewing galleries:
      * East Viewing Gallery (X[-15.6..-13.6], Z[-22.2..-12.2]) bridging cleanly over sluice
      * North Viewing Gallery (X[-25.6..-13.6], Z[-24.2..-22.2])
      * South Vaulted Viewing Passage (X[-24.6..-13.6], Z[-12.2..-8.4])
    All lined with wide arched viewing windows & turned classical vase balusters!
  - Monumental Pedimented North Entrance Archway (Z = -24.2) facing the Temple Courtyard:
      * Twin massive projecting square buttress-piers (X[-25.0..-22.4] & X[-16.8..-14.2], Y=0..8.4)
      * Central monumental arched gateway (X[-21.2..-18.0], Y=0..4.4) flanked by fluted
        Corinthian half-columns, dentilled entablature, sculpted triangular pediment with
        3D Solar/Water-God relief medallion & Roman terracotta-tiled gable roof!
  - Main Reservoir Hall roof: massive exposed pale-plaster E-W barrel vault
    (spring_y = 7.40, inner_r = 5.60, terracotta ridge spine, 5-mullion semicircular
    Diocletian thermal windows on BOTH East & West ends!)
  - South Vaulted Passage roof: lower exposed pale-plaster barrel vault (Y = 4.45..6.45)
    with open South arch (Z=-8.4, X[-21.0..-17.6], Y=0..4.0) to Circular Bath, open SE
    connector arch (Z=-8.4, X[-15.5..-14.05], Y=0..3.4) to Great Bath NW arch, and East
    wall terminating cleanly at Great Bath North wall (Z=-9.0) so X=-14.0, Z[-8.2..-6.4] stays open.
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
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_ROOF_TILE,
    MAT_SINTER,
    MAT_SOOT_BRICK,
    MAT_VAULT,
    MAT_VAULT_PLASTER,
    MAT_WEATHERED,
    SS_PASSAGE_Z0,
    SS_PASSAGE_Z1,
    SS_X0,
    SS_X1,
    SS_Z0,
    SS_Z1,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_carved_baluster,
    add_tj_cyl,
    add_tj_exposed_barrel_vault,
    add_tj_fluted_column,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_quad_prism,
    add_tj_tiled_roof_slope,
    add_tj_wall_niche,
    export_objects_glb,
    get_or_create_materials_v2,
    merge_bm,
    merge_bm_multimat,
    reset_scene,
    tj,
)


# ==============================================================================
# Specialized Watertight Helpers
# ==============================================================================

def _add_clean_diocletian_window(
    dst,
    axis: str,
    end_coord: float,
    center_perp: float,
    spring_y: float,
    inner_r: float,
    mullions: int = 5,
    wall_t: float = 0.44,
):
    """Watertight zero-poke semicircular Diocletian thermal window strictly clipped to vault intrados."""
    ht = wall_t * 0.5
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

    # Curved semicircular plaster arch reveal frame (r <= inner_r + 0.14 -> never pokes outer shell!)
    segs = 24
    r_in = inner_r - 0.30
    r_out = inner_r + 0.14
    bm_f = bmesh.new()
    in_a, in_b, out_a, out_b = [], [], [], []
    for s in range(segs + 1):
        ang = math.pi * s / segs
        cp, sp = math.cos(ang), math.sin(ang)
        if axis == "x":
            in_a.append(bm_f.verts.new(tj(end_coord - ht, spring_y + r_in * sp, center_perp + r_in * cp)))
            in_b.append(bm_f.verts.new(tj(end_coord + ht, spring_y + r_in * sp, center_perp + r_in * cp)))
            out_a.append(bm_f.verts.new(tj(end_coord - ht, spring_y + r_out * sp, center_perp + r_out * cp)))
            out_b.append(bm_f.verts.new(tj(end_coord + ht, spring_y + r_out * sp, center_perp + r_out * cp)))
        else:
            in_a.append(bm_f.verts.new(tj(center_perp + r_in * cp, spring_y + r_in * sp, end_coord - ht)))
            in_b.append(bm_f.verts.new(tj(center_perp + r_in * cp, spring_y + r_in * sp, end_coord + ht)))
            out_a.append(bm_f.verts.new(tj(center_perp + r_out * cp, spring_y + r_out * sp, end_coord - ht)))
            out_b.append(bm_f.verts.new(tj(center_perp + r_out * cp, spring_y + r_out * sp, end_coord + ht)))
    for s in range(segs):
        for q in (
            (out_a[s], out_a[s + 1], in_a[s + 1], in_a[s]),
            (in_b[s], in_b[s + 1], out_b[s + 1], out_b[s]),
            (in_a[s], in_a[s + 1], in_b[s + 1], in_b[s]),
            (out_b[s], out_b[s + 1], out_a[s + 1], out_a[s]),
        ):
            bm_f.faces.new(q)
    for idx in (0, segs):
        bm_f.faces.new((in_a[idx], out_a[idx], out_b[idx], in_b[idx]))
    merge_bm(dst, bm_f, MAT_VAULT_PLASTER)

    # Vertical stone mullions clipped cleanly along curved intrados
    mw = max(0.16, min(0.24, inner_r * 0.044))
    r_clip = inner_r - 0.04
    for i in range(1, mullions + 1):
        frac = -1.0 + 2.0 * i / (mullions + 1)
        off = frac * (inner_r * 0.84)
        p0, p1 = off - mw, off + mw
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

    # Bronze horizontal transom bar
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


def _add_solid_semicircular_lunette(
    dst,
    axis: str,
    coord: float,
    center_perp: float,
    spring_y: float,
    radius: float,
    thickness: float = 0.44,
    segs: int = 16,
    mat_ext=MAT_VAULT_PLASTER,
    mat_int=MAT_VAULT,
):
    """Watertight solid semicircular plaster lunette closing a lower barrel vault end."""
    ht = thickness * 0.5
    bm = bmesh.new()
    va, vb = [], []
    for s in range(segs + 1):
        ang = math.pi * s / segs
        p = center_perp + radius * math.cos(ang)
        y = spring_y + radius * math.sin(ang)
        if axis == "x":
            va.append(bm.verts.new(tj(coord - ht, y, p)))
            vb.append(bm.verts.new(tj(coord + ht, y, p)))
        else:
            va.append(bm.verts.new(tj(p, y, coord - ht)))
            vb.append(bm.verts.new(tj(p, y, coord + ht)))
    fa = bm.faces.new(va)
    fa.material_index = mat_ext
    fb = bm.faces.new(list(reversed(vb)))
    fb.material_index = mat_int
    for s in range(segs):
        fe = bm.faces.new((va[s], va[s + 1], vb[s + 1], vb[s]))
        fe.material_index = mat_ext
    fbot = bm.faces.new((va[-1], va[0], vb[0], vb[-1]))
    fbot.material_index = MAT_LIMESTONE
    merge_bm_multimat(dst, bm)


def _add_mooring_ring(dst, x: float, y: float, z: float, face_axis: str, out_sgn: float):
    """Sculpted burnt-orange sinter boss block holding a hanging octagonal bronze mooring ring."""
    if face_axis == "x":
        bx0, bx1 = min(x, x + out_sgn * 0.14), max(x, x + out_sgn * 0.14)
        add_tj_box(dst, bx0, bx1, y - 0.12, y + 0.12, z - 0.12, z + 0.12, MAT_SINTER, bevel=0.02)
        cx, cz = x + out_sgn * 0.16, z
        add_tj_box(
            dst,
            min(x + out_sgn * 0.12, cx + out_sgn * 0.04), max(x + out_sgn * 0.12, cx + out_sgn * 0.04),
            y - 0.025, y + 0.025, z - 0.025, z + 0.025, MAT_BRONZE,
        )
        r, cy = 0.095, y - 0.08
        for i in range(8):
            a0, a1 = 2.0 * math.pi * i / 8.0, 2.0 * math.pi * (i + 1) / 8.0
            add_tj_beam_3d(dst, (cx, cy + r * math.sin(a0), cz + r * math.cos(a0)), (cx, cy + r * math.sin(a1), cz + r * math.cos(a1)), 0.016, 0.016, MAT_BRONZE)
    else:
        bz0, bz1 = min(z, z + out_sgn * 0.14), max(z, z + out_sgn * 0.14)
        add_tj_box(dst, x - 0.12, x + 0.12, y - 0.12, y + 0.12, bz0, bz1, MAT_SINTER, bevel=0.02)
        cx, cz = x, z + out_sgn * 0.16
        add_tj_box(
            dst,
            x - 0.025, x + 0.025, y - 0.025, y + 0.025,
            min(z + out_sgn * 0.12, cz + out_sgn * 0.04), max(z + out_sgn * 0.12, cz + out_sgn * 0.04), MAT_BRONZE,
        )
        r, cy = 0.095, y - 0.08
        for i in range(8):
            a0, a1 = 2.0 * math.pi * i / 8.0, 2.0 * math.pi * (i + 1) / 8.0
            add_tj_beam_3d(dst, (cx + r * math.cos(a0), cy + r * math.sin(a0), cz), (cx + r * math.cos(a1), cy + r * math.sin(a1), cz), 0.016, 0.016, MAT_BRONZE)


def _add_acroterion(dst, x: float, y_base: float, z: float, scale: float = 0.90):
    """Sculpted classical Bath-stone gable apex acroterion ornament."""
    pw = 0.22 * scale
    add_tj_box(dst, x - pw, x + pw, y_base, y_base + 0.24 * scale, z - pw, z + pw, MAT_WEATHERED)
    add_tj_lathe(
        dst, x, z,
        [
            (0.18 * scale, y_base + 0.22 * scale),
            (0.12 * scale, y_base + 0.42 * scale),
            (0.20 * scale, y_base + 0.58 * scale),
            (0.09 * scale, y_base + 0.78 * scale),
            (0.01 * scale, y_base + 0.92 * scale),
        ],
        segs=8, mat_idx=MAT_FRIEZE,
    )


def _add_solar_water_god_relief(dst, cx: float, cy: float, z_face: float):
    """
    Carved 3D Solar / Water-God relief medallion mounted on the Monumental North Entrance
    Pediment tympanum (facing North -Z toward the Temple of Sulis Minerva courtyard!).
    """
    # Outer carved laurel-wreath medallion torus ring (16 facets, watertight beams around circle)
    r_outer = 0.54
    for i in range(16):
        a0 = 2.0 * math.pi * i / 16.0
        a1 = 2.0 * math.pi * (i + 1) / 16.0
        p0 = (cx + r_outer * math.cos(a0), cy + r_outer * math.sin(a0), z_face - 0.07)
        p1 = (cx + r_outer * math.cos(a1), cy + r_outer * math.sin(a1), z_face - 0.07)
        add_tj_beam_3d(dst, p0, p1, 0.055, 0.055, MAT_FRIEZE)

    # 12 radiating solar / water-god flame rays inside & beyond the shield
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        r0 = 0.22
        r1 = 0.68 if (i % 2 == 0) else 0.52
        p0 = (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), z_face - 0.06)
        p1 = (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang), z_face - 0.04)
        add_tj_beam_3d(dst, p0, p1, 0.032, 0.028, MAT_FRIEZE)

    # Central sculpted bearded solar/water-god relief boss (watertight hexagonal stepped relief)
    bm_b = bmesh.new()
    segs = 12
    for (r_disc, z0_d, z1_d, mat_d) in [
        (0.32, z_face + 0.02, z_face - 0.10, MAT_LIMESTONE),
        (0.22, z_face - 0.08, z_face - 0.16, MAT_FRIEZE),
        (0.11, z_face - 0.14, z_face - 0.20, MAT_GOLD),
    ]:
        bm_d = bmesh.new()
        v_f, v_b = [], []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            v_f.append(bm_d.verts.new(tj(cx + r_disc * math.cos(a), cy + r_disc * math.sin(a), z1_d)))
            v_b.append(bm_d.verts.new(tj(cx + r_disc * math.cos(a), cy + r_disc * math.sin(a), z0_d)))
        bm_d.faces.new(v_f)
        bm_d.faces.new(list(reversed(v_b)))
        for s in range(segs):
            ns = (s + 1) % segs
            bm_d.faces.new((v_b[s], v_b[ns], v_f[ns], v_f[s]))
        merge_bm(dst, bm_d, mat_d)
    bm_b.free()


# ==============================================================================
# MAIN SACRED SPRING BUILDER
# ==============================================================================

def build_sacred_spring():
    bm = bmesh.new()

    wall_t = 0.64
    ht = wall_t * 0.5
    hall_spring_y = 7.40
    hall_inner_r = 5.60
    hall_cz = 0.5 * (SS_Z0 + SS_Z1)  # -18.20
    hall_cx = 0.5 * (SS_X0 + SS_X1)  # -19.60

    pass_x0 = -24.6
    pass_x1 = SS_X1  # -13.6 (meets Great Bath NW cleanly at Z = -9.0!)
    pass_z0 = SS_PASSAGE_Z0  # -12.2
    pass_z1 = SS_PASSAGE_Z1  # -8.4
    pass_cz = 0.5 * (pass_z0 + pass_z1)  # -10.30
    pass_spring_y = 4.45
    pass_inner_r = 1.68

    basin_floor_y = -1.65

    # ==========================================================================
    # 1. WALKABLE FLAGSTONE VIEWING GALLERIES & SOUTH PASSAGE (STRICTLY DISJOINT)
    # ==========================================================================
    # North Viewing Gallery (Z = -24.8 .. -22.2, extends cleanly under North Archway threshold)
    add_tj_box(bm, SS_X0 - 0.25, SS_X1 + 0.25, -0.35, 0.0, SS_Z0 - 0.65, -22.2, MAT_FLAGSTONE)

    # East Viewing Gallery (X = -15.6 .. -13.6, Z = -22.2 .. -12.2):
    # Split cleanly around the East Overflow Sluice (Z = -18.75 .. -17.65) where a heavy
    # 0.18m-thick flagstone bridge slab carries walkers cleanly at Y = 0.0 OVER the lead channel!
    add_tj_box(bm, -15.6, SS_X1 + 0.25, -0.35, 0.0, -22.2,  -18.75, MAT_FLAGSTONE)
    add_tj_box(bm, -15.6, SS_X1 + 0.25, -0.18, 0.0, -18.75, -17.65, MAT_FLAGSTONE)  # stone culvert bridge!
    add_tj_box(bm, -15.6, SS_X1 + 0.25, -0.35, 0.0, -17.65, pass_z0, MAT_FLAGSTONE)

    # South Vaulted Viewing Passage (X = -24.6 .. -13.6, Z = -12.2 .. -8.4)
    add_tj_box(bm, pass_x0 - 0.25, pass_x1 + 0.20, -0.35, 0.0, pass_z0, pass_z1 + 0.20, MAT_FLAGSTONE)

    # ==========================================================================
    # 2. IRREGULAR OCTAGONAL MENDIP-LEAD RESERVOIR BASIN, SINTER WALLS & VOTIVES
    # ==========================================================================
    # Irregular 8-sided polygonal Mendip-lead basin (X: -24.0..-15.2, Z: -22.4..-13.8, floor Y=-1.65)
    oct_pts = [
        (-22.5, -22.2),  # NW-North
        (-16.8, -22.2),  # NE-North
        (-15.4, -20.8),  # NE-East
        (-15.4, -15.1),  # SE-East
        (-16.8, -13.8),  # SE-South
        (-22.3, -13.8),  # SW-South
        (-24.0, -15.5),  # SW-West (slightly asymmetric like authentic King's Spring!)
        (-24.0, -20.5),  # NW-West
    ]
    add_tj_quad_prism(bm, oct_pts, -1.98, basin_floor_y, MAT_LEAD)

    # Hammered Mendip lead floor lap-seams shimmering beneath the emerald-teal water
    for lx in (-22.0, -20.0, -18.0, -16.4):
        add_tj_box(bm, lx - 0.025, lx + 0.025, basin_floor_y - 0.01, basin_floor_y + 0.025, -21.8, -14.2, MAT_LEAD)
    for lz in (-20.4, -18.2, -16.0):
        add_tj_box(bm, -23.5, -15.8, basin_floor_y - 0.01, basin_floor_y + 0.025, lz - 0.025, lz + 0.025, MAT_LEAD)

    # Submerged weathered Roman votive altar plinths (authentic Aquae Sulis sanctuary offerings!)
    for (ax, az, aw, ad, ah) in [
        (-22.2, -19.8, 0.85, 0.85, 0.88),
        (-17.4, -15.2, 0.72, 0.68, 0.76),
    ]:
        add_tj_box(bm, ax - aw * 0.56, ax + aw * 0.56, basin_floor_y, basin_floor_y + 0.18, az - ad * 0.56, az + ad * 0.56, MAT_SINTER)
        add_tj_box(bm, ax - aw * 0.44, ax + aw * 0.44, basin_floor_y + 0.18, basin_floor_y + ah - 0.14, az - ad * 0.44, az + ad * 0.44, MAT_WEATHERED)
        add_tj_box(bm, ax - aw * 0.54, ax + aw * 0.54, basin_floor_y + ah - 0.14, basin_floor_y + ah, az - ad * 0.54, az + ad * 0.54, MAT_SINTER, bevel=0.02)

    # Scattered submerged Roman gold & bronze votive coins + pewter curse tablets (defixiones!)
    votive_coins = [
        (-16.5, -16.2, 0.095, MAT_GOLD),   (-16.9, -16.8, 0.085, MAT_BRONZE),
        (-16.2, -17.5, 0.100, MAT_GOLD),   (-16.7, -19.4, 0.090, MAT_GOLD),
        (-16.4, -20.2, 0.088, MAT_BRONZE), (-18.1, -15.6, 0.095, MAT_GOLD),
        (-19.0, -14.8, 0.085, MAT_GOLD),   (-19.8, -15.4, 0.090, MAT_BRONZE),
        (-20.8, -15.1, 0.095, MAT_GOLD),   (-21.7, -15.8, 0.088, MAT_GOLD),
        (-19.4, -21.0, 0.095, MAT_GOLD),   (-17.8, -21.2, 0.085, MAT_BRONZE),
        (-21.2, -20.8, 0.092, MAT_GOLD),   (-19.9, -18.2, 0.105, MAT_GOLD),
        (-22.5, -17.6, 0.090, MAT_GOLD),   (-18.5, -19.0, 0.090, MAT_BRONZE),
    ]
    for (vx, vz, vr, vmat) in votive_coins:
        add_tj_cyl(bm, vx, basin_floor_y, basin_floor_y + 0.048, vz, vr, vr, 6, vmat)

    curse_tablets = [
        (-16.8, -15.9, 0.24, 0.14),
        (-18.9, -15.3, 0.22, 0.13),
        (-21.0, -16.0, 0.21, 0.12),
        (-16.5, -19.8, 0.25, 0.14),
        (-18.6, -20.9, 0.22, 0.13),
    ]
    for (tx, tz, tw, td) in curse_tablets:
        add_tj_box(bm, tx - tw * 0.5, tx + tw * 0.5, basin_floor_y, basin_floor_y + 0.048, tz - td * 0.5, tz + td * 0.5, MAT_WEATHERED)
    # Submerged sacrificial bronze patera dish
    add_tj_cyl(bm, -18.2, basin_floor_y, basin_floor_y + 0.08, -17.4, 0.24, 0.29, 10, MAT_BRONZE)

    # Multi-stepped burnt-orange iron-oxide MAT_SINTER waterline basin walls!
    # North basin rim (Z = -22.2), South basin rim (Z = -13.8 .. -12.2 stepped sinter terrace!),
    # West basin rim (X = -25.3 .. -24.0), East basin rim (X = -15.7 .. -15.2, split around sluice!)
    # Lower submerged sinter step (Y = -1.78 .. -0.68)
    add_tj_box(bm, -24.2, -15.2, -1.78, -0.68, -22.45, -21.85, MAT_SINTER)
    add_tj_box(bm, -24.2, -15.2, -1.78, -0.68, -14.15, -13.55, MAT_SINTER)
    add_tj_box(bm, -24.4, -23.75, -1.78, -0.68, -22.2, -13.8, MAT_SINTER)
    add_tj_box(bm, -15.75, -15.15, -1.78, -0.68, -22.2, -13.8, MAT_SINTER)

    # Main iron-oxide sinter waterline walls (Y = -1.78 .. +0.34)
    # North rim
    add_tj_box(bm, -25.4, -15.3, -1.78, 0.34, -22.36, -21.96, MAT_SINTER)
    # South stepped sinter terrace filling cleanly between basin (-13.8) and South Passage wall (-12.2)
    add_tj_box(bm, -25.4, -15.4, -1.78, 0.24, -13.95, -12.15, MAT_SINTER)
    add_tj_box(bm, -24.2, -15.5, -0.45, -0.16, -14.08, -13.85, MAT_SINTER)  # protruding mineral sinter crust!
    # West wide sinter embankment ledge (X = -25.4 .. -23.95)
    add_tj_box(bm, -25.4, -23.95, -1.78, 0.92, -22.3, -13.7, MAT_SINTER)
    add_tj_box(bm, -24.08, -23.84, -0.45, -0.16, -21.6, -14.4, MAT_SINTER)
    # East basin sinter rim (split cleanly at overflow sluice Z = -18.75 .. -17.65!)
    add_tj_box(bm, -15.72, -15.34, -1.78, 0.34, -22.2, -18.75, MAT_SINTER)
    add_tj_box(bm, -15.72, -15.34, -1.78, 0.34, -17.65, -13.7, MAT_SINTER)
    # Mineral sinter waterline encrustation shelves
    add_tj_box(bm, -23.8, -15.7, -0.45, -0.16, -22.08, -21.84, MAT_SINTER)
    add_tj_box(bm, -15.86, -15.62, -0.45, -0.16, -21.6, -18.80, MAT_SINTER)
    add_tj_box(bm, -15.86, -15.62, -0.45, -0.16, -17.60, -14.4, MAT_SINTER)

    # Diagonal chamfered octagonal sinter corner buttresses (authentic irregular reservoir corners!)
    for (cx0, cz0, dx, dz) in [
        (-24.05, -22.05,  1.45,  1.45),
        (-15.55, -22.05, -1.35,  1.35),
        (-15.55, -13.85, -1.35, -1.35),
        (-24.05, -13.85,  1.55, -1.55),
    ]:
        add_tj_quad_prism(bm, [(cx0, cz0), (cx0 + dx, cz0), (cx0, cz0 + dz)], -1.75, 0.88, MAT_SINTER)
        add_tj_quad_prism(bm, [(cx0, cz0), (cx0 + dx * 1.04, cz0), (cx0, cz0 + dz * 1.04)], 0.88, 1.04, MAT_WEATHERED)

    # Authentic bronze bathers' mooring rings anchored into the wet sinter walls
    for rz in (-20.0, -16.2):
        _add_mooring_ring(bm, -15.72, 0.08, rz, face_axis="x", out_sgn=-1.0)
    for rx in (-21.0, -18.2):
        _add_mooring_ring(bm, rx, 0.08, -13.95, face_axis="z", out_sgn=-1.0)

    # ==========================================================================
    # 3. EAST ARCHED LEAD OVERFLOW SLUICE (X = -15.6 -> -13.6, centered Z = -18.2)
    # ==========================================================================
    sz_c = -18.20
    # Sluice base bed & hammered Mendip lead overflow channel running under East walkway bridge
    add_tj_box(bm, -15.85, SS_X1 + 0.45, -0.62, -0.34, sz_c - 0.62, sz_c + 0.62, MAT_SINTER)
    add_tj_box(bm, -15.82, SS_X1 + 0.42, -0.36, -0.24, sz_c - 0.44, sz_c + 0.44, MAT_LEAD)
    # Sinter & weathered stone sluice channel cheeks
    add_tj_box(bm, -15.85, SS_X1 + 0.45, -0.62, -0.18, sz_c - 0.62, sz_c - 0.44, MAT_SINTER)
    add_tj_box(bm, -15.85, SS_X1 + 0.45, -0.62, -0.18, sz_c + 0.44, sz_c + 0.62, MAT_SINTER)
    # Bronze debris-catching grate bars at basin sluice mouth
    for gz in (sz_c - 0.28, sz_c, sz_c + 0.28):
        add_tj_box(bm, -15.62, -15.54, -0.28, 0.36, gz - 0.022, gz + 0.022, MAT_BRONZE)
    # Double-ring brick & weathered stone culvert arch at basin mouth (X = -15.52)
    add_tj_arch_bay(
        bm, -15.52, sz_c, "z",
        span_clear=0.88, thickness=0.44, spring_y=-0.10, top_y=0.96,
        segs=9, mat_spandrel=MAT_SINTER, mat_voussoir=MAT_SOOT_BRICK,
        with_keystone=False, with_archivolt=False, arch_depth=0.20,
    )
    # Exterior arched outflow portal on East outer wall (X = -13.6) discharging toward Great Drain!
    add_tj_arch_bay(
        bm, SS_X1, sz_c, "z",
        span_clear=1.10, thickness=wall_t, spring_y=-0.05, top_y=1.15,
        segs=9, mat_spandrel=MAT_SINTER, mat_voussoir=MAT_WEATHERED,
        with_keystone=True, with_archivolt=True, arch_depth=0.22,
    )

    # ==========================================================================
    # 4. VIEWING GALLERY ARCADES, BALUSTRADES & TURNED VASE BALUSTERS
    # ==========================================================================
    # 4a. North Viewing Parapet & Arcade (Z = -22.16, X = -24.4 .. -15.5)
    add_tj_box(bm, -24.5, -15.3, 0.24, 0.36, -22.38, -21.94, MAT_WEATHERED)
    add_tj_box(bm, -24.5, -15.3, 0.94, 1.08, -22.42, -21.90, MAT_WEATHERED, bevel=0.018)
    n_pier_xs = (-24.1, -21.1, -18.2, -15.5)
    for i in range(len(n_pier_xs) - 1):
        xa, xb = n_pier_xs[i] + 0.38, n_pier_xs[i + 1] - 0.38
        for k in range(4):
            bx = xa + (xb - xa) * ((k + 0.5) / 4.0)
            add_tj_carved_baluster(bm, bx, 0.34, 0.96, -22.16, scale=0.92, segs=8)

    # 4b. East Viewing Parapet & Arcade (X = -15.52, Z = -22.16 .. -13.85)
    add_tj_box(bm, -15.74, -15.30, 0.24, 0.36, -22.16, -18.75, MAT_WEATHERED)
    add_tj_box(bm, -15.74, -15.30, 0.24, 0.36, -17.65, -13.85, MAT_WEATHERED)
    add_tj_box(bm, -15.78, -15.26, 0.94, 1.08, -22.16, -13.85, MAT_WEATHERED, bevel=0.018)
    e_pier_zs = (-22.16, -19.45, -16.65, -13.85)
    for i in range(len(e_pier_zs) - 1):
        za, zb = e_pier_zs[i] + 0.36, e_pier_zs[i + 1] - 0.36
        for k in range(3):
            bz = za + (zb - za) * ((k + 0.5) / 3.0)
            if abs(bz - sz_c) < 0.58:
                continue  # clear above the brick culvert arch crown!
            add_tj_carved_baluster(bm, -15.52, 0.34, 0.96, bz, scale=0.92, segs=8)

    # Tall viewing arcade piers & keyed semicircular arches framing the steaming spring!
    def add_gallery_pier(px: float, pz: float, top_y: float = 5.40):
        add_tj_box(bm, px - 0.40, px + 0.40, 0.0,  0.94, pz - 0.38, pz + 0.38, MAT_SINTER)
        add_tj_box(bm, px - 0.44, px + 0.44, 0.94, 1.10, pz - 0.42, pz + 0.42, MAT_WEATHERED)
        add_tj_box(bm, px - 0.34, px + 0.34, 1.10, 3.65, pz - 0.34, pz + 0.34, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.40, px + 0.40, 3.65, 3.84, pz - 0.40, pz + 0.40, MAT_FRIEZE)
        add_tj_box(bm, px - 0.34, px + 0.34, 3.84, top_y, pz - 0.34, pz + 0.34, MAT_LIMESTONE)

    for px in n_pier_xs:
        add_gallery_pier(px, -22.16, top_y=5.45)
    for i in range(len(n_pier_xs) - 1):
        xa, xb = n_pier_xs[i] + 0.34, n_pier_xs[i + 1] - 0.34
        add_tj_arch_bay(
            bm, 0.5 * (xa + xb), -22.16, "x",
            span_clear=(xb - xa), thickness=0.60,
            spring_y=3.84, top_y=5.45,
            segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
            with_keystone=True, with_archivolt=True, arch_depth=0.26,
        )
    # Molded interior cornice running over North viewing gallery arcade
    add_tj_molded_cornice(bm, "x", -22.16, -24.5, -15.2, y_bot=5.20, total_h=0.34, proj_dir=1, depth=0.30, with_dentils=True, core_half=0.30)

    for pz in e_pier_zs[1:]:
        add_gallery_pier(-15.52, pz, top_y=5.45)
    for i in range(len(e_pier_zs) - 1):
        za, zb = e_pier_zs[i] + 0.34, e_pier_zs[i + 1] - 0.34
        add_tj_arch_bay(
            bm, -15.52, 0.5 * (za + zb), "z",
            span_clear=(zb - za), thickness=0.60,
            spring_y=3.84, top_y=5.45,
            segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
            with_keystone=True, with_archivolt=True, arch_depth=0.26,
        )
    add_tj_molded_cornice(bm, "z", -15.52, -22.2, -13.8, y_bot=5.20, total_h=0.34, proj_dir=-1, depth=0.30, with_dentils=True, core_half=0.30)

    # Interior coffered gallery ceiling soffits over the North & East viewing walkways
    # (ties arcade smoothly back to the outer walls at Y = 5.45 without closing the massive barrel vault above!)
    add_tj_box(bm, -25.3, -13.9, 5.45, 5.72, -23.9, -22.1, MAT_VAULT)
    add_tj_box(bm, -15.6, -13.9, 5.45, 5.72, -22.2, -12.2, MAT_VAULT)

    # ==========================================================================
    # 5. MAIN RESERVOIR HALL OUTER WALLS (X = -25.6..-13.6, Z = -24.2..-12.2)
    # ==========================================================================
    tp_dw = DOORWAYS["tp_to_spring"]  # Z = -24.2, X[-21.2..-18.0], h = 4.4

    # 5a. WEST OUTER WALL (X = -25.6, Z = -24.2 .. -12.2, height 0 .. 7.40)
    add_tj_box(bm, SS_X0 - ht, SS_X0 + ht, -1.78, 0.92, SS_Z0 - ht, SS_Z1 + ht, MAT_SINTER)
    add_tj_box(bm, SS_X0 - ht, SS_X0 + ht,  0.92, hall_spring_y, SS_Z0 - ht, SS_Z1 + ht, MAT_LIMESTONE)
    # Interior decorative blind arcade relieving arches on West steaming wall!
    for wz in (-20.4, -16.0):
        add_tj_box(bm, SS_X0 + ht - 0.04, SS_X0 + ht + 0.24, 0.92, 3.90, wz - 0.28, wz + 0.28, MAT_LIMESTONE)
        add_tj_box(bm, SS_X0 + ht - 0.04, SS_X0 + ht + 0.30, 3.74, 3.94, wz - 0.34, wz + 0.34, MAT_FRIEZE)
    add_tj_arch_bay(
        bm, SS_X0 + ht + 0.12, hall_cz, "z",
        span_clear=3.84, thickness=0.28, spring_y=3.90, top_y=6.20,
        segs=11, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=False, arch_depth=0.28,
    )
    # Exterior vertical buttress pilasters & stringcourse on West wall
    for pz in (-23.8, -20.0, -16.4, -12.6):
        add_tj_box(bm, SS_X0 - ht - 0.18, SS_X0 - ht + 0.04, 0.0, hall_spring_y, pz - 0.34, pz + 0.34, MAT_LIMESTONE)
    add_tj_box(bm, SS_X0 - ht - 0.14, SS_X0 + ht + 0.10, 4.42, 4.66, SS_Z0 - ht - 0.04, SS_Z1 + ht + 0.04, MAT_FRIEZE)

    # 5b. EAST OUTER WALL (X = -13.6, Z = -24.2 .. -12.2, height 0 .. 7.40; leaves overflow sluice open!)
    # Split cleanly around East overflow sluice opening Z[-18.75..-17.65], Y[-0.60..+1.15]
    add_tj_box(bm, SS_X1 - ht, SS_X1 + ht, 0.0,  0.92, SS_Z0 - ht, sz_c - 0.55, MAT_WEATHERED)
    add_tj_box(bm, SS_X1 - ht, SS_X1 + ht, 0.92, hall_spring_y, SS_Z0 - ht, sz_c - 0.55, MAT_LIMESTONE)
    add_tj_box(bm, SS_X1 - ht, SS_X1 + ht, 0.0,  0.92, sz_c + 0.55, SS_Z1 + ht, MAT_WEATHERED)
    add_tj_box(bm, SS_X1 - ht, SS_X1 + ht, 0.92, hall_spring_y, sz_c + 0.55, SS_Z1 + ht, MAT_LIMESTONE)
    add_tj_box(bm, SS_X1 - ht, SS_X1 + ht, 1.15, hall_spring_y, sz_c - 0.55, sz_c + 0.55, MAT_LIMESTONE)
    # Exterior pilasters facing NE Civic Plaza + horizontal belt molding
    for pz in (-23.8, -20.2, -16.2, -12.6):
        add_tj_box(bm, SS_X1 + ht - 0.04, SS_X1 + ht + 0.18, 0.0, hall_spring_y, pz - 0.34, pz + 0.34, MAT_LIMESTONE)
    add_tj_box(bm, SS_X1 - ht - 0.08, SS_X1 + ht + 0.14, 4.42, 4.66, SS_Z0 - ht - 0.04, SS_Z1 + ht + 0.04, MAT_FRIEZE)
    # Sculpted wall niches inside East Viewing Gallery (Z = -20.8 & -15.6, facing -x toward spring!)
    add_tj_wall_niche(bm, SS_X1 - ht, 1.05, -20.8, facing="-x", w=1.18, h=2.25, d=0.30)
    add_tj_wall_niche(bm, SS_X1 - ht, 1.05, -15.6, facing="-x", w=1.18, h=2.25, d=0.30)

    # 5c. NORTH OUTER WALL (Z = -24.2, strictly between West & East inner faces SS_X0+ht..SS_X1-ht; open tp_to_spring X[-21.2..-18.0], Y[0..4.4]!)
    gx0, gx1, gh = tp_dw["c0"], tp_dw["c1"], tp_dw["h"]  # -21.2 .. -18.0, h=4.4
    gr = 0.5 * (gx1 - gx0)  # 1.60m
    g_spring = gh - gr      # 2.80m
    for (xa, xb) in [(SS_X0 + ht, gx0), (gx1, SS_X1 - ht)]:
        add_tj_box(bm, xa, xb, 0.0,  0.92, SS_Z0 - ht, SS_Z0 + ht, MAT_WEATHERED)
        add_tj_box(bm, xa, xb, 0.92, hall_spring_y, SS_Z0 - ht, SS_Z0 + ht, MAT_LIMESTONE)
    # Keyed arch over North gateway opening in main North wall + upper wall above arch to hall_spring_y
    add_tj_arch_bay(
        bm, 0.5 * (gx0 + gx1), SS_Z0, "x",
        span_clear=(gx1 - gx0), thickness=wall_t,
        spring_y=g_spring, top_y=5.45,
        segs=11, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=True, arch_depth=0.32,
    )
    add_tj_box(bm, gx0, gx1, 5.45, hall_spring_y, SS_Z0 - ht, SS_Z0 + ht, MAT_LIMESTONE)

    # 5d. SOUTH RESERVOIR VIEWING WALL (Z = -12.2, strictly between West & East inner faces SS_X0+ht..SS_X1-ht!)
    # Features 3 WIDE ARCHED BALUSTRADED VIEWING WINDOWS overlooking the steaming spring (X = -24.4..-15.6)
    # PLUS an OPEN WALKABLE ARCHWAY (X = -15.20..-13.92, Y = 0..3.8) straight into the East Viewing Gallery!
    sw_piers = (-24.6, -21.7, -18.6, -15.55)
    # Continuous solid upper wall supporting main barrel vault (Y = 4.45 .. 7.40)
    add_tj_box(bm, SS_X0 + ht, SS_X1 - ht, 4.45, hall_spring_y, SS_Z1 - ht, SS_Z1 + ht, MAT_LIMESTONE)
    # Far West wing solid segment (strictly between West inner face -25.28 and first viewing pier -24.96)
    add_tj_box(bm, SS_X0 + ht, -24.96, 0.0,  0.92, SS_Z1 - ht, SS_Z1 + ht, MAT_WEATHERED)
    add_tj_box(bm, SS_X0 + ht, -24.96, 0.92, 4.45, SS_Z1 - ht, SS_Z1 + ht, MAT_LIMESTONE)
    # Lower balustraded viewing parapet & turned vase balusters across all 3 South viewing windows!
    for i in range(len(sw_piers) - 1):
        xa = sw_piers[i] + 0.34
        xb = sw_piers[i + 1] - 0.34
        # Molded weathered sill & coping rail
        add_tj_box(bm, xa, xb, 0.0,  0.36, SS_Z1 - ht, SS_Z1 + ht, MAT_WEATHERED)
        add_tj_box(bm, xa, xb, 0.94, 1.08, SS_Z1 - ht - 0.04, SS_Z1 + ht + 0.04, MAT_WEATHERED, bevel=0.018)
        for k in range(4):
            bx = xa + (xb - xa) * ((k + 0.5) / 4.0)
            add_tj_carved_baluster(bm, bx, 0.34, 0.96, SS_Z1, scale=0.92, segs=8)
        # Wide semicircular viewing window arch head (spring_y = 2.85, crown ~ 4.05)
        add_tj_arch_bay(
            bm, 0.5 * (xa + xb), SS_Z1, "x",
            span_clear=(xb - xa), thickness=wall_t,
            spring_y=2.85, top_y=4.45,
            segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
            with_keystone=True, with_archivolt=True, arch_depth=0.24,
        )
    # Viewing wall piers between the 3 windows
    for px in sw_piers:
        add_tj_box(bm, px - 0.36, px + 0.36, 0.0,  0.94, SS_Z1 - ht, SS_Z1 + ht, MAT_WEATHERED)
        add_tj_box(bm, px - 0.34, px + 0.34, 0.94, 4.45, SS_Z1 - ht, SS_Z1 + ht, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.40, px + 0.40, 2.75, 2.90, SS_Z1 - ht - 0.06, SS_Z1 + ht + 0.06, MAT_FRIEZE)
    # Open archway at East end of Z = -12.2 (X = -15.20 .. -13.92, Y = 0 .. 3.8) -> East Viewing Gallery!
    add_tj_arch_bay(
        bm, 0.5 * (-15.20 + (-13.92)), SS_Z1, "x",
        span_clear=1.28, thickness=wall_t,
        spring_y=3.16, top_y=4.45,
        segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=False, arch_depth=0.20,
    )

    # ==========================================================================
    # 6. MASSIVE EXPOSED PALE-PLASTER E-W BARREL VAULT & DIOCLETIAN WINDOWS
    # ==========================================================================
    add_tj_exposed_barrel_vault(
        bm,
        axis="x",
        length0=SS_X0 - 0.22,
        length1=SS_X1 + 0.22,
        center_perp=hall_cz,
        spring_y=hall_spring_y,
        inner_r=hall_inner_r,
        thickness=0.52,
        segs=24,
        bays=3,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=(),  # crisp zero-poke curved Diocletian windows built below!
    )
    # 5-mullion Semicircular Diocletian Thermal Windows on BOTH East (X=-13.6) & West (X=-25.6) ends!
    _add_clean_diocletian_window(bm, "x", SS_X0, hall_cz, hall_spring_y, hall_inner_r, mullions=5, wall_t=0.46)
    _add_clean_diocletian_window(bm, "x", SS_X1, hall_cz, hall_spring_y, hall_inner_r, mullions=5, wall_t=0.46)

    # ==========================================================================
    # 7. MONUMENTAL PEDIMENTED NORTH ENTRANCE ARCHWAY (Z = -24.2 -> Temple Courtyard!)
    #    Matches ref_model_north_tholos_east.png LITERALLY!
    # ==========================================================================
    # 7a. Twin Massive Projecting Square Buttress-Piers (Pylon Towers rising to Y = 8.40!)
    pylon_z0, pylon_z1 = -25.65, -23.85
    pylon_h = 8.40
    for (px0, px1) in [(-25.0, -22.4), (-16.8, -14.2)]:
        # Stepped weathered Bath-stone base plinth
        add_tj_box(bm, px0 - 0.12, px1 + 0.12, 0.0,  0.34, pylon_z0 - 0.12, pylon_z1 + 0.06, MAT_WEATHERED, bevel=0.02)
        add_tj_box(bm, px0 - 0.06, px1 + 0.06, 0.34, 0.92, pylon_z0 - 0.06, pylon_z1 + 0.04, MAT_WEATHERED)
        # Main honey Bath-stone ashlar pylon shaft (0.92 .. 7.80)
        add_tj_box(bm, px0, px1, 0.92, 7.80, pylon_z0, pylon_z1, MAT_LIMESTONE)
        # Corner vertical stone pilasters framing the North pylon face (projecting strictly in -Z!)
        for cx_p in (px0 + 0.18, px1 - 0.18):
            add_tj_box(bm, cx_p - 0.17, cx_p + 0.17, 0.92, 7.75, pylon_z0 - 0.08, pylon_z0, MAT_FRIEZE)
        # Intermediate horizontal stringcourse belt molding aligned to central arch entablature
        add_tj_box(bm, px0 - 0.10, px1 + 0.10, 4.60, 4.86, pylon_z0 - 0.10, pylon_z1 + 0.04, MAT_FRIEZE)
        # 3D Dentilled classical cornice crowning the pylon on North, East & West faces (Y = 7.75 .. 8.20)
        add_tj_molded_cornice(bm, "x", pylon_z0, px0 - 0.08, px1 + 0.08, y_bot=7.76, total_h=0.42, proj_dir=-1, depth=0.34, with_dentils=True)
        add_tj_molded_cornice(bm, "z", px0, pylon_z0 - 0.08, pylon_z1, y_bot=7.76, total_h=0.42, proj_dir=-1, depth=0.28, with_dentils=False)
        add_tj_molded_cornice(bm, "z", px1, pylon_z0 - 0.08, pylon_z1, y_bot=7.76, total_h=0.42, proj_dir=+1, depth=0.28, with_dentils=False)
        # Stepped attic crown & cream-plaster top cap (Y = 8.18 .. 8.54)
        add_tj_box(bm, px0 - 0.04, px1 + 0.04, 8.18, 8.40, pylon_z0 - 0.04, pylon_z1 + 0.04, MAT_LIMESTONE)
        add_tj_box(bm, px0 + 0.12, px1 - 0.12, 8.40, 8.54, pylon_z0 + 0.12, pylon_z1 - 0.10, MAT_VAULT_PLASTER)

    # 7b. Central Monumental Triumphal Gateway Porch (X = -22.4 .. -16.8, Z = -25.15 .. -24.52)
    porch_z_front = -25.15
    # Deep vaulted gateway side cheeks strictly between pylons (-22.4 .. -16.8) and main North wall outer face (-24.52)
    for (xa, xb) in [(-22.40, gx0), (gx1, -16.80)]:
        add_tj_box(bm, xa, xb, 0.0,  0.92, porch_z_front, SS_Z0 - ht, MAT_WEATHERED)
        add_tj_box(bm, xa, xb, 0.92, 4.65, porch_z_front, SS_Z0 - ht, MAT_LIMESTONE)
    # Molded gateway jamb impost piers
    for (jx0, jx1) in [(gx0 - 0.18, gx0 + 0.02), (gx1 - 0.02, gx1 + 0.18)]:
        add_tj_box(bm, jx0, jx1, 0.0, g_spring, porch_z_front - 0.06, SS_Z0 + 0.16, MAT_WEATHERED)
        add_tj_box(bm, jx0 - 0.06, jx1 + 0.06, g_spring - 0.14, g_spring + 0.04, porch_z_front - 0.10, SS_Z0 + 0.20, MAT_FRIEZE)

    # Deep monumental keyed semicircular gateway arch barrel (X[-21.2..-18.0], Y = 2.80..4.40, depth 1.25m!)
    add_tj_arch_bay(
        bm, hall_cx, 0.5 * (porch_z_front + SS_Z0 - ht), "x",
        span_clear=(gx1 - gx0), thickness=(SS_Z0 - ht - porch_z_front) + 0.04,
        spring_y=g_spring, top_y=4.72,
        segs=13, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=True, arch_depth=0.36,
    )

    # Flanking engaged fluted Corinthian half-columns on pedestals framing the monumental gateway!
    for col_x in (-21.82, -17.38):
        add_tj_box(bm, col_x - 0.42, col_x + 0.42, 0.0, 0.62, porch_z_front - 0.42, porch_z_front + 0.04, MAT_WEATHERED, bevel=0.015)
        add_tj_fluted_column(
            bm, col_x, 0.62, porch_z_front - 0.08,
            height=4.06, r_bot=0.27, r_top=0.22,
            flutes=14, detail="med",
        )

    # Molded classical entablature & 3D dentilled cornice across the porch (Y = 4.68 .. 5.48)
    add_tj_box(bm, -22.40, -16.80, 4.68, 4.92, porch_z_front - 0.34, SS_Z0 - ht, MAT_LIMESTONE)
    add_tj_box(bm, -22.40, -16.80, 4.92, 5.20, porch_z_front - 0.30, SS_Z0 - ht, MAT_FRIEZE)
    add_tj_molded_cornice(
        bm, "x", porch_z_front - 0.28, -22.40, -16.80,
        y_bot=5.12, total_h=0.38, proj_dir=-1, depth=0.36, with_dentils=True, dentil_spacing=0.32,
    )

    # 7c. Sculpted Triangular Classical Pediment (Y = 5.48 .. 7.36) + Solar/Water-God Relief!
    ped_x0, ped_x1 = -22.40, -16.80
    ped_y0, ped_y1 = 5.48, 7.36
    ped_z_front = porch_z_front - 0.34  # -25.49
    ped_z_back = SS_Z0 - ht + 0.04      # -24.48 (embeds 4cm cleanly into North wall without coplanar face!)

    # Solid triangular pediment masonry prism spanning cleanly back into the North Reservoir wall!
    bm_ped = bmesh.new()
    vf0 = bm_ped.verts.new(tj(ped_x0, ped_y0, ped_z_front))
    vf1 = bm_ped.verts.new(tj(ped_x1, ped_y0, ped_z_front))
    vf2 = bm_ped.verts.new(tj(hall_cx, ped_y1 + 0.14, ped_z_front))
    vb0 = bm_ped.verts.new(tj(ped_x0, ped_y0, ped_z_back))
    vb1 = bm_ped.verts.new(tj(ped_x1, ped_y0, ped_z_back))
    vb2 = bm_ped.verts.new(tj(hall_cx, ped_y1 + 0.14, ped_z_back))
    for poly in (
        (vf0, vf1, vf2),
        (vb1, vb0, vb2),
        (vb0, vf0, vf1, vb1),
        (vb1, vf1, vf2, vb2),
        (vb2, vf2, vf0, vb0),
    ):
        bm_ped.faces.new(poly)
    merge_bm(bm, bm_ped, MAT_LIMESTONE)

    # Projecting raking geison cornice beams framing the triangular pediment face (clean mitered apex!)
    add_tj_beam_3d(bm, (ped_x0 - 0.18, ped_y0 - 0.04, ped_z_front - 0.12), (hall_cx - 0.02, ped_y1 + 0.08, ped_z_front - 0.12), 0.16, 0.13, MAT_FRIEZE)
    add_tj_beam_3d(bm, (hall_cx + 0.02, ped_y1 + 0.08, ped_z_front - 0.12), (ped_x1 + 0.18, ped_y0 - 0.04, ped_z_front - 0.12), 0.16, 0.13, MAT_FRIEZE)
    add_tj_box(bm, hall_cx - 0.24, hall_cx + 0.24, ped_y1 - 0.06, ped_y1 + 0.22, ped_z_front - 0.30, ped_z_front + 0.04, MAT_FRIEZE, bevel=0.02)
    # Sculpted 3D Solar / Water-God Relief Medallion centered inside the tympanum!
    _add_solar_water_god_relief(bm, hall_cx, ped_y0 + 0.72, ped_z_front)
    # Turned stone apex acroterion crowning the pediment peak!
    _add_acroterion(bm, hall_cx, ped_y1 + 0.18, ped_z_front - 0.10, scale=0.88)

    # 7d. Twin Pitched Terracotta-Tiled Gable Roof Slopes (matches ref_model_north_tholos_east.png!)
    add_tj_tiled_roof_slope(
        bm,
        x0=ped_x0 - 0.16, x1=hall_cx,
        z0=ped_z_front - 0.16, z1=SS_Z0 + 0.05,
        y0=ped_y0 + 0.08, y1=ped_y1 + 0.22,
        slope_axis="x", thickness=0.22,
        imbrex_spacing=0.45, with_rafters=False, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm,
        x0=hall_cx, x1=ped_x1 + 0.16,
        z0=ped_z_front - 0.16, z1=SS_Z0 + 0.05,
        y0=ped_y1 + 0.22, y1=ped_y0 + 0.08,
        slope_axis="x", thickness=0.22,
        imbrex_spacing=0.45, with_rafters=False, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # 8. SOUTH VAULTED VIEWING PASSAGE (X = -24.6..-13.6, Z = -12.2..-8.4, Y = 4.45..6.45)
    # ==========================================================================
    cb_dw = DOORWAYS["ss_to_cb"]  # Z = -8.4, X[-21.0..-17.6], h = 4.0

    # 8a. Passage West Wall (X = -24.6, strictly South of Reservoir South wall outer face SS_Z1+ht = -11.88!)
    add_tj_box(bm, pass_x0 - ht, pass_x0 + ht, 0.0,  0.92, SS_Z1 + ht, pass_z1 + ht, MAT_WEATHERED)
    add_tj_box(bm, pass_x0 - ht, pass_x0 + ht, 0.92, pass_spring_y + 0.15, SS_Z1 + ht, pass_z1 + ht, MAT_LIMESTONE)
    add_tj_wall_niche(bm, pass_x0 + ht, 1.02, pass_cz, facing="+x", w=1.22, h=2.20, d=0.30)

    # 8b. Passage East Wall (X = -13.6, strictly South of Reservoir East wall end SS_Z1+ht = -11.88 down to -9.10!)
    # Joins Great Bath North wall cleanly at Z = -9.0 while keeping X = -14.0, Z = -8.2..-6.4 100% OPEN!
    add_tj_box(bm, pass_x1 - ht, pass_x1 + ht, 0.0,  0.92, SS_Z1 + ht, -9.10, MAT_WEATHERED)
    add_tj_box(bm, pass_x1 - ht, pass_x1 + ht, 0.92, pass_spring_y + 0.15, SS_Z1 + ht, -9.10, MAT_LIMESTONE)
    # Corner pier anchoring Great Bath NW (-14.0, -9.0) cleanly to Passage South wall (-8.4)
    add_tj_box(bm, -14.06, pass_x1 + ht, 0.0,  0.92, -9.10, pass_z1 + ht, MAT_WEATHERED)
    add_tj_box(bm, -14.06, pass_x1 + ht, 0.92, pass_spring_y + 0.15, -9.10, pass_z1 + ht, MAT_LIMESTONE)

    # 8c. Passage South Wall (Z = -8.4, strictly between Passage West inner face -24.28 and East corner pier -14.06!):
    #   - Main grand arch `ss_to_cb`: X[-21.0..-17.6], Y[0..4.0] straight into Circular Bath!
    #   - Secondary SE connector arch: X[-15.5..-14.06], Y[0..3.4] connecting Great Bath NW arch `gb_to_ss_pass`!
    cx0, cx1, ch = cb_dw["c0"], cb_dw["c1"], cb_dw["h"]  # -21.0 .. -17.6, h=4.0
    cr = 0.5 * (cx1 - cx0)  # 1.70m
    c_spring = ch - cr      # 2.30m

    e_arch_x0, e_arch_x1, e_arch_h = -15.50, -14.06, 3.40
    e_arch_r = 0.5 * (e_arch_x1 - e_arch_x0)  # 0.72m
    e_arch_spring = e_arch_h - e_arch_r       # 2.68m

    for (xa, xb) in [(pass_x0 + ht, cx0), (cx1, e_arch_x0)]:
        add_tj_box(bm, xa, xb, 0.0,  0.92, pass_z1 - ht, pass_z1 + ht, MAT_WEATHERED)
        add_tj_box(bm, xa, xb, 0.92, pass_spring_y + 0.15, pass_z1 - ht, pass_z1 + ht, MAT_LIMESTONE)
    # Main Circular Bath portal jambs & keyed arch (X[-21.0..-17.6], Y[0..4.0])
    add_tj_box(bm, cx0 - 0.14, cx0 + 0.02, 0.0, c_spring, pass_z1 - ht - 0.04, pass_z1 + ht + 0.04, MAT_WEATHERED)
    add_tj_box(bm, cx1 - 0.02, cx1 + 0.14, 0.0, c_spring, pass_z1 - ht - 0.04, pass_z1 + ht + 0.04, MAT_WEATHERED)
    add_tj_arch_bay(
        bm, 0.5 * (cx0 + cx1), pass_z1, "x",
        span_clear=(cx1 - cx0), thickness=wall_t,
        spring_y=c_spring, top_y=pass_spring_y + 0.15,
        segs=11, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=True, arch_depth=0.30,
    )
    # Secondary SE connector arch (X[-15.50..-14.06], Y[0..3.4])
    add_tj_arch_bay(
        bm, 0.5 * (e_arch_x0 + e_arch_x1), pass_z1, "x",
        span_clear=(e_arch_x1 - e_arch_x0), thickness=wall_t,
        spring_y=e_arch_spring, top_y=pass_spring_y + 0.15,
        segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=False, arch_depth=0.22,
    )

    # 8d. Lower Exposed Pale-Plaster Vaulted Passage Roof (Y = 4.45 .. 6.45)
    add_tj_exposed_barrel_vault(
        bm,
        axis="x",
        length0=pass_x0 - 0.26,
        length1=pass_x1 + 0.26,
        center_perp=pass_cz,
        spring_y=pass_spring_y,
        inner_r=pass_inner_r,
        thickness=0.34,
        segs=18,
        bays=3,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=(),
    )
    # Flush solid cream-plaster semicircular lunettes closing East & West ends of the Passage vault!
    _add_solid_semicircular_lunette(
        bm, "x", pass_x0, pass_cz, pass_spring_y, pass_inner_r + 0.18,
        thickness=0.46, segs=16, mat_ext=MAT_VAULT_PLASTER, mat_int=MAT_VAULT,
    )
    _add_solid_semicircular_lunette(
        bm, "x", pass_x1, pass_cz, pass_spring_y, pass_inner_r + 0.18,
        thickness=0.46, segs=16, mat_ext=MAT_VAULT_PLASTER, mat_int=MAT_VAULT,
    )

    return _finalize_watertight_v2(bm, "AS_Sacred_Spring")


def _finalize_watertight_v2(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.34):
    """
    Finalizes a multi-material Aquae Sulis v2 mesh while preserving strict 2-manifold
    watertightness across every individual solid (0 open edges, 0 non-manifold edges!),
    binding all 17 v2 materials, world-scale UVs (+ sinter waterline V-bias) & 38-deg auto-smooth.
    """
    deg = [f for f in bm.faces if f.calc_area() < 1e-7]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context="FACES")
    bm.normal_update()

    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        is_sinter = (f.material_index == MAT_SINTER)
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
            if is_sinter and az < 0.7:
                v = max(0.02, min(0.98, (co.z + 1.55) / 3.4))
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
    obj = build_sacred_spring()
    open_e, nm_e, tris = _audit_mesh(obj)
    export_objects_glb([obj], "as_sacred_spring.glb")
    if open_e > 0 or nm_e > 0:
        sys.exit(f"ERROR: Mesh is not watertight (open={open_e}, non_manifold={nm_e})!")
