#!/usr/bin/env python3
"""
wings/wing_sacred_spring.py — Museum-Grade 3D Builder for the Sacred Spring (King's Spring) Enclosure.

Preserves 100% of blueprint.ts spatial coordinates:
  - Walkable flagstone ambulatories (Y = 0.0):
      * NW Connector Corridor from Great Bath: X[-14.2..-10.35], Z[-12.2..-8.8] (clears Great Bath NW apse!)
      * South viewing gallery:                 X[-17.8..-5.0],   Z[-15.2..-12.0]
      * East viewing gallery:                  X[-8.0..-5.0],    Z[-24.0..-15.2]
      * North viewing portico (-> Temple):     X[-17.8..-5.0],   Z[-24.0..-22.0]
  - Octagonal Mendip-lead-lined reservoir:     X[-15.8..-8.2], Z[-22.0..-15.2], floorY=-1.65 (waterY=-0.35)
  - Arched Spring Overflow Culvert:            X=-8.1, Z=-18.6 (aligned to overflowJet at -8.12, -0.05, -18.6)
  - Viewing gallery ceiling height:            Y=5.10 (aligned to hanging oil lamps at -6.5/-19.5 & -12.0/-13.6)
"""

import math
import bmesh

from wings.bath_common import (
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
    MAT_WEATHERED,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_carved_baluster,
    add_tj_coffered_barrel_vault,
    add_tj_cyl,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_quad_prism,
    add_tj_tiled_roof_slope,
    add_tj_wall_niche,
    finalize_wing,
    merge_bm,
    tj,
)


def _add_mooring_ring(bm, x: float, y: float, z: float, face_axis: str, out_sgn: float):
    """Builds a sculpted sinter stone boss block holding a 3D bronze bathers' mooring ring."""
    # Chamfered stone boss block mounted on wet reservoir wall
    if face_axis == "x":
        bx0 = min(x, x + out_sgn * 0.14)
        bx1 = max(x, x + out_sgn * 0.14)
        add_tj_box(bm, bx0, bx1, y - 0.12, y + 0.12, z - 0.12, z + 0.12, MAT_SINTER, bevel=0.02)
        cx = x + out_sgn * 0.16
        cz = z
        # Bronze eye-bolt stem
        add_tj_box(bm, min(x + out_sgn * 0.12, cx + out_sgn * 0.04), max(x + out_sgn * 0.12, cx + out_sgn * 0.04), y - 0.025, y + 0.025, z - 0.025, z + 0.025, MAT_BRONZE)
        # Hanging octagonal bronze mooring ring lying in YZ plane
        r = 0.095
        cy = y - 0.08
        for i in range(8):
            a0 = 2.0 * math.pi * i / 8.0
            a1 = 2.0 * math.pi * (i + 1) / 8.0
            p0 = (cx, cy + r * math.sin(a0), cz + r * math.cos(a0))
            p1 = (cx, cy + r * math.sin(a1), cz + r * math.cos(a1))
            add_tj_beam_3d(bm, p0, p1, 0.016, 0.016, MAT_BRONZE)
    else:
        bz0 = min(z, z + out_sgn * 0.14)
        bz1 = max(z, z + out_sgn * 0.14)
        add_tj_box(bm, x - 0.12, x + 0.12, y - 0.12, y + 0.12, bz0, bz1, MAT_SINTER, bevel=0.02)
        cx = x
        cz = z + out_sgn * 0.16
        add_tj_box(bm, x - 0.025, x + 0.025, y - 0.025, y + 0.025, min(z + out_sgn * 0.12, cz + out_sgn * 0.04), max(z + out_sgn * 0.12, cz + out_sgn * 0.04), MAT_BRONZE)
        r = 0.095
        cy = y - 0.08
        for i in range(8):
            a0 = 2.0 * math.pi * i / 8.0
            a1 = 2.0 * math.pi * (i + 1) / 8.0
            p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0), cz)
            p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1), cz)
            add_tj_beam_3d(bm, p0, p1, 0.016, 0.016, MAT_BRONZE)


def _add_spring_acroterion(bm, x: float, y_base: float, z: float, scale: float = 0.85):
    """Turned stone gable acroterion ornament crowning the Sacred Spring roof gables."""
    pw = 0.20 * scale
    add_tj_box(bm, x - pw, x + pw, y_base, y_base + 0.24 * scale, z - pw, z + pw, MAT_WEATHERED)
    add_tj_lathe(
        bm, x, z,
        [
            (0.17 * scale, y_base + 0.22 * scale),
            (0.11 * scale, y_base + 0.40 * scale),
            (0.18 * scale, y_base + 0.56 * scale),
            (0.08 * scale, y_base + 0.76 * scale),
            (0.01 * scale, y_base + 0.88 * scale),
        ],
        segs=8, mat_idx=MAT_FRIEZE,
    )


def build_sacred_spring():
    bm = bmesh.new()

    # ==========================================================================
    # 1. WALKABLE FLAGSTONE VIEWING AMBULATORIES (100% blueprint.ts exact, strictly disjoint slabs!)
    # ==========================================================================
    add_tj_box(bm, -14.2, -10.35, -0.35, 0.0, -12.0,  -8.8, MAT_FLAGSTONE)  # NW corridor from Great Bath
    add_tj_box(bm, -17.8,  -5.0,  -0.35, 0.0, -15.2, -12.0, MAT_FLAGSTONE)  # South viewing gallery
    add_tj_box(bm,  -8.0,  -5.0,  -0.35, 0.0, -22.0, -15.2, MAT_FLAGSTONE)  # East viewing gallery
    add_tj_box(bm, -17.8,  -5.0,  -0.35, 0.0, -24.0, -22.0, MAT_FLAGSTONE)  # North viewing portico (-> Temple Precinct)

    # ==========================================================================
    # 2. OCTAGONAL MENDIP-LEAD RESERVOIR, STEPPED SINTER WATERLINE & VOTIVES
    # ==========================================================================
    oct_pts = [
        (-14.6, -22.0), (-9.4, -22.0),
        (-8.2, -20.7),  (-8.2, -16.5),
        (-9.4, -15.2),  (-14.6, -15.2),
        (-15.8, -16.5), (-15.8, -20.7),
    ]
    add_tj_quad_prism(bm, oct_pts, -1.95, -1.65, MAT_LEAD)

    # Hammered Mendip lead seam strips across the octagonal reservoir floor
    for lx in (-13.8, -12.0, -10.2):
        add_tj_box(bm, lx - 0.025, lx + 0.025, -1.655, -1.622, -21.6, -15.6, MAT_LEAD)
    for lz in (-20.2, -18.6, -17.0):
        add_tj_box(bm, -15.3, -8.7, -1.655, -1.622, lz - 0.025, lz + 0.025, MAT_LEAD)

    # Scattered underwater Roman votive coins & pewter Aquae Sulis curse tablets (defixiones!)
    votive_coins = [
        (-9.1, -16.4, 0.095, MAT_GOLD),   (-9.5, -16.9, 0.080, MAT_BRONZE),
        (-8.8, -17.4, 0.100, MAT_GOLD),   (-9.2, -19.6, 0.085, MAT_GOLD),
        (-8.9, -20.1, 0.090, MAT_BRONZE), (-10.4, -16.1, 0.095, MAT_GOLD),
        (-11.2, -15.9, 0.080, MAT_GOLD),  (-11.9, -16.3, 0.090, MAT_BRONZE),
        (-12.8, -16.0, 0.095, MAT_GOLD),  (-13.7, -16.3, 0.085, MAT_GOLD),
        (-11.6, -21.1, 0.095, MAT_GOLD),  (-10.1, -21.2, 0.085, MAT_BRONZE),
        (-13.2, -20.9, 0.090, MAT_GOLD),  (-12.3, -18.4, 0.105, MAT_GOLD),
    ]
    for (vx, vz, vr, vmat) in votive_coins:
        add_tj_cyl(bm, vx, -1.65, -1.605, vz, vr, vr, 6, vmat)

    curse_tablets = [
        (-9.4, -16.2, 0.24, 0.14),
        (-11.5, -16.1, 0.22, 0.13),
        (-13.1, -16.4, 0.20, 0.12),
        (-9.1, -19.9, 0.24, 0.14),
        (-10.8, -20.9, 0.21, 0.13),
    ]
    for (tx, tz, tw, td) in curse_tablets:
        add_tj_box(bm, tx - tw * 0.5, tx + tw * 0.5, -1.65, -1.60, tz - td * 0.5, tz + td * 0.5, MAT_WEATHERED)
    add_tj_cyl(bm, -10.6, -1.65, -1.58, -17.6, 0.24, 0.28, 10, MAT_BRONZE)

    # Multi-stepped burnt-orange iron-oxide sinter waterline walls!
    add_tj_box(bm, -15.8, -8.2, -1.80, -0.70, -15.78, -15.25, MAT_SINTER)
    add_tj_box(bm, -15.8, -8.2, -1.80, -0.70, -22.05, -21.52, MAT_SINTER)
    add_tj_box(bm, -8.58, -8.05, -1.80, -0.70, -21.8, -15.4, MAT_SINTER)
    add_tj_box(bm, -15.85, -15.35, -1.80, -0.70, -21.8, -15.4, MAT_SINTER)

    add_tj_box(bm, -16.4, -8.0, -1.80, 0.26, -15.58, -15.02, MAT_SINTER)
    add_tj_box(bm, -16.4, -8.0, -1.80, 0.26, -22.34, -21.78, MAT_SINTER)
    add_tj_box(bm, -8.40, -7.82, -1.80, 0.26, -22.2, -15.1, MAT_SINTER)
    add_tj_box(bm, -15.7, -8.3, -0.46, -0.18, -15.68, -15.48, MAT_SINTER)
    add_tj_box(bm, -15.7, -8.3, -0.46, -0.18, -21.88, -21.68, MAT_SINTER)
    add_tj_box(bm, -8.48, -8.28, -0.46, -0.18, -21.7, -15.5, MAT_SINTER)
    add_tj_box(bm, -15.72, -15.52, -0.46, -0.18, -21.7, -15.5, MAT_SINTER)

    for (cx0, cz0, dx, dz) in [
        (-15.65, -21.80,  1.15,  1.15),
        ( -8.35, -21.80, -1.15,  1.15),
        ( -8.35, -15.55, -1.15, -1.15),
        (-15.65, -15.55,  1.15, -1.15),
    ]:
        add_tj_quad_prism(bm, [(cx0, cz0), (cx0 + dx, cz0), (cx0, cz0 + dz)], -1.75, 0.92, MAT_SINTER)
        add_tj_quad_prism(bm, [(cx0, cz0), (cx0 + dx * 1.04, cz0), (cx0, cz0 + dz * 1.04)], 0.92, 1.08, MAT_WEATHERED)

    # West reservoir wall: burnt-orange sinter up to Y = 0.92, honey Bath ashlar limestone 0.92..6.20 (leaves gable steam vent wide open!)
    add_tj_box(bm, -16.4, -15.65, -1.80, 0.92, -22.4, -15.0, MAT_SINTER)
    add_tj_box(bm, -16.4, -15.65,  0.92, 6.20, -22.4, -15.0, MAT_LIMESTONE)
    add_tj_box(bm, -15.70, -15.52, 0.86, 1.04, -22.0, -15.2, MAT_WEATHERED)
    for wz in (-20.4, -16.9):
        add_tj_box(bm, -15.70, -15.48, 0.92, 3.85, wz - 0.24, wz + 0.24, MAT_LIMESTONE)
        add_tj_box(bm, -15.70, -15.42, 3.68, 3.88, wz - 0.30, wz + 0.30, MAT_FRIEZE)
    add_tj_arch_bay(bm, -15.56, -18.65, "z", span_clear=2.8, thickness=0.26, spring_y=3.85, top_y=5.85, segs=9, with_archivolt=False)

    # ==========================================================================
    # 3. TURNED CLASSICAL VASE BALUSTERS, PARAPETS & BRONZE MOORING RINGS
    # ==========================================================================
    add_tj_box(bm, -15.9, -7.8, 0.20, 0.34, -15.60, -15.00, MAT_WEATHERED)
    add_tj_box(bm, -15.9, -7.8, 0.20, 0.34, -22.36, -21.74, MAT_WEATHERED)
    add_tj_box(bm, -8.40, -7.80, 0.20, 0.34, -22.0, -15.3, MAT_WEATHERED)

    add_tj_box(bm, -15.9, -7.8, 0.94, 1.10, -15.66, -14.94, MAT_WEATHERED, bevel=0.02)
    add_tj_box(bm, -15.9, -7.8, 0.94, 1.10, -22.40, -21.70, MAT_WEATHERED, bevel=0.02)
    add_tj_box(bm, -8.46, -7.74, 0.94, 1.10, -22.0, -15.3, MAT_WEATHERED, bevel=0.02)

    for bay_x in (-14.65, -11.95, -9.35):
        for off in (-0.54, 0.0, 0.54):
            add_tj_carved_baluster(bm, bay_x + off, 0.32, 0.95, -15.30, scale=0.92, segs=8)
            add_tj_carved_baluster(bm, bay_x + off, 0.32, 0.95, -22.05, scale=0.92, segs=8)
    for bay_z in (-20.30, -16.95):
        for off in (-0.76, -0.25, 0.25, 0.76):
            add_tj_carved_baluster(bm, -8.10, 0.32, 0.95, bay_z + off, scale=0.92, segs=8)

    for rz in (-20.2, -17.0):
        _add_mooring_ring(bm, -8.40, 0.08, rz, face_axis="x", out_sgn=-1.0)
    for rx in (-13.3, -10.6):
        _add_mooring_ring(bm, rx, 0.08, -15.58, face_axis="z", out_sgn=-1.0)

    # ==========================================================================
    # 4. MULTI-RING BRICK-AND-STONE ARCHED SPRING OVERFLOW CULVERT (X=-8.1, Z=-18.6)
    # ==========================================================================
    add_tj_box(bm, -8.52, -7.68, -0.60, 0.94, -19.22, -19.02, MAT_SINTER)
    add_tj_box(bm, -8.52, -7.68, -0.60, 0.94, -18.18, -17.98, MAT_SINTER)
    add_tj_box(bm, -8.65, -7.60, -0.58, -0.24, -19.06, -18.14, MAT_SINTER)
    add_tj_box(bm, -8.62, -7.62, -0.26, -0.18, -18.92, -18.28, MAT_LEAD)
    add_tj_box(bm, -8.65, -7.60, -0.24,  0.04, -19.06, -18.92, MAT_WEATHERED)
    add_tj_box(bm, -8.65, -7.60, -0.24,  0.04, -18.28, -18.14, MAT_WEATHERED)
    for gz in (-18.84, -18.36):
        add_tj_box(bm, -8.22, -8.14, -0.20, 0.36, gz - 0.02, gz + 0.02, MAT_BRONZE)
    add_tj_arch_bay(
        bm, -8.10, -18.60, "z",
        span_clear=0.86, thickness=0.62, spring_y=0.04, top_y=0.94,
        segs=9, mat_spandrel=MAT_SINTER, mat_voussoir=MAT_SOOT_BRICK,
        with_keystone=False, with_archivolt=False, arch_depth=0.22,
    )
    add_tj_arch_bay(
        bm, -8.10, -18.60, "z",
        span_clear=1.24, thickness=0.72, spring_y=0.04, top_y=1.18,
        segs=9, mat_spandrel=MAT_SINTER, mat_voussoir=MAT_WEATHERED,
        with_keystone=True, with_archivolt=True, arch_depth=0.20,
    )

    # ==========================================================================
    # 5. TALL VIEWING ARCADE PIERS, KEYED VOUSSOIR ARCHES & 3D DENTILLED EAVES
    # ==========================================================================
    encl_h = 7.45

    def add_spring_pier(px: float, pz: float, y_start: float = 0.0):
        if y_start < 0.90:
            add_tj_box(bm, px - 0.44, px + 0.44, y_start, 0.92, pz - 0.42, pz + 0.42, MAT_SINTER)
            add_tj_box(bm, px - 0.46, px + 0.46, 0.92, 1.08, pz - 0.45, pz + 0.45, MAT_WEATHERED)
        add_tj_box(bm, px - 0.38, px + 0.38, max(1.08, y_start), 3.56, pz - 0.36, pz + 0.36, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.42, px + 0.42, 3.54, 3.68, pz - 0.40, pz + 0.40, MAT_FRIEZE)
        add_tj_box(bm, px - 0.47, px + 0.47, 3.68, 3.84, pz - 0.46, pz + 0.46, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.38, px + 0.38, 3.84, encl_h, pz - 0.36, pz + 0.36, MAT_LIMESTONE)

    for px in (-16.0, -13.3, -10.6, -8.1):
        add_spring_pier(px, -15.30, y_start=0.0)
        add_spring_pier(px, -22.05, y_start=0.0)
    add_spring_pier(-8.10, -18.60, y_start=1.10)

    for bx in (-14.65, -11.95, -9.35):
        add_tj_arch_bay(bm, bx, -15.30, "x", span_clear=1.94, thickness=0.64, spring_y=3.80, top_y=encl_h, segs=7)
        add_tj_arch_bay(bm, bx, -22.05, "x", span_clear=1.94, thickness=0.64, spring_y=3.80, top_y=encl_h, segs=7)
    for bz in (-20.30, -16.95):
        add_tj_arch_bay(bm, -8.10, bz, "z", span_clear=2.62, thickness=0.64, spring_y=3.80, top_y=encl_h, segs=7)

    add_tj_molded_cornice(bm, "x", -15.30, -16.45, -7.65, encl_h - 0.42, 0.42, proj_dir=0, depth=0.26, core_half=0.36, with_dentils=True, dentil_spacing=0.52)
    add_tj_molded_cornice(bm, "x", -22.05, -16.45, -7.65, encl_h - 0.42, 0.42, proj_dir=0, depth=0.26, core_half=0.36, with_dentils=True, dentil_spacing=0.52)
    add_tj_molded_cornice(bm, "z",  -8.10, -22.40, -14.95, encl_h - 0.42, 0.42, proj_dir=0, depth=0.24, core_half=0.36, with_dentils=True, dentil_spacing=0.52)

    # ==========================================================================
    # 6. OUTER GALLERY WALLS, NORTH PORTICO, PILASTERS, NICHES, CEILINGS & ROOFS
    # ==========================================================================
    add_tj_box(bm, -14.3, -13.85, 0.0, 5.4, -12.2,  -8.8, MAT_LIMESTONE)
    add_tj_box(bm, -10.55, -10.25, 0.0, 5.4, -12.2,  -8.8, MAT_LIMESTONE)
    add_tj_box(bm, -18.0, -17.5,  0.0, 5.4, -24.0, -12.0, MAT_LIMESTONE)
    add_tj_box(bm, -17.8, -13.9,  0.0, 5.4, -12.25, -11.85, MAT_LIMESTONE)
    add_tj_box(bm, -10.4,  -4.8,  0.0, 5.4, -12.25, -11.85, MAT_LIMESTONE)
    add_tj_box(bm,  -5.3,  -4.8,  0.0, 5.4, -22.2, -11.9, MAT_LIMESTONE)

    for px in (-16.0, -13.3, -10.6, -8.1, -5.05):
        add_tj_box(bm, px - 0.28, px + 0.28, 0.0, 0.36, -24.12, -23.62, MAT_WEATHERED)
        add_tj_box(bm, px - 0.22, px + 0.22, 0.36, 4.78, -24.06, -23.68, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.28, px + 0.28, 4.78, 5.02, -24.12, -23.62, MAT_FRIEZE)
    add_tj_box(bm, -18.0, -4.78, 5.02, 5.42, -24.14, -23.62, MAT_FRIEZE)

    add_tj_box(bm, -5.36, -5.26, 0.0, 0.72, -22.1, -12.2, MAT_WEATHERED)
    add_tj_box(bm, -17.52, -17.42, 0.0, 0.72, -23.8, -12.2, MAT_WEATHERED)
    for gpz in (-21.8, -18.6, -15.3, -12.4):
        add_tj_box(bm, -5.42, -5.26, 0.0, 5.10, gpz - 0.22, gpz + 0.22, MAT_LIMESTONE)
        add_tj_box(bm, -5.46, -5.24, 4.82, 5.10, gpz - 0.26, gpz + 0.26, MAT_FRIEZE)
    for gpx in (-16.0, -13.3, -10.6, -8.1):
        if gpx < -13.9 or gpx > -10.4:
            add_tj_box(bm, gpx - 0.22, gpx + 0.22, 0.0, 5.10, -12.36, -12.20, MAT_LIMESTONE)
            add_tj_box(bm, gpx - 0.26, gpx + 0.26, 4.82, 5.10, -12.40, -12.18, MAT_FRIEZE)

    add_tj_wall_niche(bm, -5.30, 1.05, -19.50, "-x", w=1.05, h=1.95, d=0.18)
    add_tj_wall_niche(bm, -7.50, 1.05, -12.25, "-z", w=1.05, h=1.95, d=0.18)

    # Coffered gallery ceilings at Y = 5.12 (strictly disjoint slabs)
    add_tj_box(bm, -14.3, -10.25, 5.12, 5.45, -12.0,  -8.8, MAT_VAULT)
    add_tj_box(bm,  -8.0,  -4.8,  5.12, 5.45, -22.0, -15.2, MAT_VAULT)
    add_tj_box(bm, -17.8,  -4.8,  5.12, 5.45, -15.2, -12.0, MAT_VAULT)
    add_tj_box(bm, -17.8,  -4.8,  5.12, 5.45, -24.0, -22.0, MAT_VAULT)
    add_tj_box(bm, -17.8, -16.3,  5.12, 5.45, -22.0, -15.2, MAT_VAULT)
    for gz in (-22.0, -18.6, -15.3):
        add_tj_box(bm, -7.95, -5.25, 4.94, 5.14, gz - 0.16, gz + 0.16, MAT_LIMESTONE)
    for gx in (-16.0, -13.3, -10.6, -8.1):
        add_tj_box(bm, gx - 0.16, gx + 0.16, 4.94, 5.14, -15.1, -12.2, MAT_LIMESTONE)
    add_tj_cyl(bm, -6.5,  5.04, 5.14, -19.5, 0.20, 0.26, 8, MAT_FRIEZE)
    add_tj_cyl(bm, -12.0, 5.04, 5.14, -13.6, 0.20, 0.26, 8, MAT_FRIEZE)

    # Full 4-sided 3D imbrex-ridged terracotta peristyle lean-to roofs + NW corridor roof
    add_tj_tiled_roof_slope(
        bm, -18.10, -4.65, -15.35, -11.75, 6.24, 5.42,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.45, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, -18.10, -4.65, -24.30, -22.00, 5.42, 6.24,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.45, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, -8.05, -4.62, -22.10, -15.25, 6.22, 5.42,
        slope_axis="x", thickness=0.24, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.45, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, -18.15, -16.25, -22.10, -15.25, 5.42, 6.22,
        slope_axis="x", thickness=0.24, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.45, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, -14.45, -10.12, -12.10, -8.85, 5.46, 6.18,
        slope_axis="z", thickness=0.22, imbrex_spacing=0.68,
        with_rafters=False, with_eaves=False, with_ridge=False,
    )

    # ==========================================================================
    # 7. COFFERED BARREL VAULT, GABLED THERMAL STEAM VENTS & 3D IMBREX GABLE ROOF
    # ==========================================================================
    # Vault spring=5.85, r_inner=3.28, thickness=0.32 -> r_out=3.60 stays 100% enclosed under 7.48..11.08 gable roof!
    add_tj_coffered_barrel_vault(
        bm, "x", -18.65, -16.35, -7.75, 5.85, 3.28,
        thickness=0.32, theta0=0.22, theta1=math.pi - 0.22, segs_arc=14,
        n_bays=3, coffers_per_bay=2, coffer_arc_rows=4, coffer_depth=0.14,
        rib_positions=[-16.0, -13.3, -10.6, -8.1],
        mat_vault=MAT_VAULT, mat_rib=MAT_LIMESTONE, mat_outer=MAT_LIMESTONE,
    )

    # Carved stone West & East gable ends with semicircular thermal steam vents & bronze louver slats!
    for gx in (-16.2, -7.9):
        out_sgn = -1.0 if gx < -12.0 else 1.0
        # Semicircular thermal steam vent arch (span_clear=3.60 -> R=1.80, spring=6.20, crown=8.00, cleanly inside roof!)
        add_tj_arch_bay(
            bm, gx, -18.65, "z",
            span_clear=3.60, thickness=0.44, spring_y=6.20, top_y=9.28,
            segs=9, with_keystone=True, with_archivolt=True, arch_depth=0.22,
        )

        vr = 1.76
        for mz in (-0.85, 0.0, 0.85):
            mh = math.sqrt(max(0.1, vr * vr - mz * mz))
            add_tj_box(bm, gx - 0.035, gx + 0.035, 6.20, 6.20 + mh, -18.65 + mz - 0.03, -18.65 + mz + 0.03, MAT_BRONZE)
        for li in range(5):
            ly = 6.48 + li * 0.30
            dy = ly - 6.20
            hw = math.sqrt(max(0.05, vr * vr - dy * dy)) - 0.05
            if hw > 0.18:
                add_tj_box(bm, gx - 0.09, gx + 0.09, ly - 0.026, ly + 0.026, -18.65 - hw, -18.65 + hw, MAT_BRONZE)

        # Triangular stone gable tympanum flush beneath the 7.48..11.08 pitched roof!
        gx0, gx1 = gx - 0.22, gx + 0.22
        bm_gt = bmesh.new()
        a0 = bm_gt.verts.new(tj(gx0, 9.26, -20.47))
        a1 = bm_gt.verts.new(tj(gx0, 9.26, -16.83))
        a2 = bm_gt.verts.new(tj(gx0, 10.98, -18.65))
        b0 = bm_gt.verts.new(tj(gx1, 9.26, -20.47))
        b1 = bm_gt.verts.new(tj(gx1, 9.26, -16.83))
        b2 = bm_gt.verts.new(tj(gx1, 10.98, -18.65))
        for poly in [
            (a0, a1, a2), (b1, b0, b2),
            (a0, b0, b1, a1), (a1, b1, b2, a2), (a2, b2, b0, a0),
        ]:
            try:
                bm_gt.faces.new(poly)
            except ValueError:
                pass
        merge_bm(bm, bm_gt, MAT_LIMESTONE)
        # Gable shoulder flanks (6.20..7.44 at eaves rising to 9.28 at vent jamb)
        for sgn_z in (-1.0, 1.0):
            bm_sh = bmesh.new()
            ze = -18.65 + sgn_z * 3.85
            zm = -18.65 + sgn_z * 1.79
            s0 = bm_sh.verts.new(tj(gx0, 6.20, ze))
            s1 = bm_sh.verts.new(tj(gx0, 6.20, zm))
            s2 = bm_sh.verts.new(tj(gx0, 9.28, zm))
            s3 = bm_sh.verts.new(tj(gx0, 7.44, ze))
            r0 = bm_sh.verts.new(tj(gx1, 6.20, ze))
            r1 = bm_sh.verts.new(tj(gx1, 6.20, zm))
            r2 = bm_sh.verts.new(tj(gx1, 9.28, zm))
            r3 = bm_sh.verts.new(tj(gx1, 7.44, ze))
            for poly in [
                (s0, s1, s2, s3), (r3, r2, r1, r0),
                (s0, r0, r1, s1), (s1, r1, r2, s2), (s2, r2, r3, s3), (s3, r3, r0, s0),
            ]:
                try:
                    bm_sh.faces.new(poly)
                except ValueError:
                    pass
            merge_bm(bm, bm_sh, MAT_LIMESTONE)

        # Projecting carved stone raking pediment cornice bars + 3 stone acroteria per gable
        rk_x = gx + out_sgn * 0.36
        add_tj_beam_3d(bm, (rk_x, 7.48, -22.65), (rk_x, 11.10, -18.65), 0.14, 0.12, MAT_FRIEZE)
        add_tj_beam_3d(bm, (rk_x, 11.10, -18.65), (rk_x, 7.48, -14.65), 0.14, 0.12, MAT_FRIEZE)
        ac_x = gx + out_sgn * 0.30
        _add_spring_acroterion(bm, ac_x, 11.10, -18.65, scale=0.88)
        _add_spring_acroterion(bm, ac_x,  7.48, -22.52, scale=0.68)
        _add_spring_acroterion(bm, ac_x,  7.48, -14.78, scale=0.68)

    # Full 3D imbrex-ridged terracotta gable roof cleanly enclosing the entire coffered vault!
    add_tj_tiled_roof_slope(
        bm, -16.75, -7.35, -22.65, -18.65, 7.48, 11.08,
        slope_axis="z", thickness=0.26, imbrex_spacing=0.60,
        with_rafters=True, rafter_spacing=1.25, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, -16.75, -7.35, -18.65, -14.65, 11.08, 7.48,
        slope_axis="z", thickness=0.26, imbrex_spacing=0.60,
        with_rafters=True, rafter_spacing=1.25, with_eaves=True, with_ridge=False,
    )

    return finalize_wing("BathSacredSpring", bm)
