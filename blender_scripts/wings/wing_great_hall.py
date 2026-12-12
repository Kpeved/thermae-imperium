#!/usr/bin/env python3
"""
wings/wing_great_hall.py — Museum-Grade 3D Builder for the Great Bath Basilica Hall (Aquae Sulis).

Preserves 100% of blueprint.ts spatial coordinates:
  - Hall interior bounds:       X[-14.0..+14.0], Z[-8.8..+8.8]
  - Great Bath pool cutout:     X[-10.0..+10.0], Z[-4.9..+4.9], floorY=-1.35, 6 continuous steps (margin 1.32m)
  - 16 stepped masonry piers:   X[-10,-6,-2,2,6,10] x Z[-5.15,+5.15] + X[-10,+10] x Z[-1.75,+1.75]
  - North Drinking Pedestal:    X=0.0, Z=-5.15
  - NW Oblique Spray Fountain:  X[-10.0..-8.1], Z[-4.9..-3.2] (frames lion_spout at -9.18, 0.78, -4.32)
  - 6 projecting exedrae:       4 apses at X=±7.6, Z=±8.8 (R=2.3) + 2 rect alcoves X[-2.6..+2.6], Z=±8.8..±11.0
  - Gaius's South Dais:         X[-2.55..+2.55], Z[+8.85..+10.95], topY=0.30
  - Portals & Doors:
      * West / East grand arched portals:  X=±14.0, Z[-1.7..+1.7]
      * North-West Sacred Spring portal:   X[-13.3..-10.7], Z=-8.8
      * South-West Service Door A:         X[-13.61..-11.99], Z=+8.8, H=2.66m
"""

import math
import bmesh

from wings.bath_common import (
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_VAULT,
    MAT_WEATHERED,
    MAT_WOOD,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_coffered_barrel_vault,
    add_tj_cyl,
    add_tj_half_dome_apse,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_quad_prism,
    add_tj_tiled_roof_slope,
    add_tj_wall_niche,
    finalize_wing,
    merge_bm,
    tj,
)


def _add_acroterion(bm, x: float, y_base: float, z: float, scale: float = 1.0):
    """Builds a sculpted Roman Bath-stone gable/corner acroterion with volute scroll pedestal & palmette crest."""
    pw = 0.24 * scale
    add_tj_box(bm, x - pw, x + pw, y_base, y_base + 0.16 * scale, z - pw, z + pw, MAT_WEATHERED)
    add_tj_box(bm, x - pw * 0.85, x + pw * 0.85, y_base + 0.16 * scale, y_base + 0.42 * scale, z - pw * 0.85, z + pw * 0.85, MAT_LIMESTONE)
    add_tj_lathe(
        bm, x, z,
        [
            (0.20 * scale, y_base + 0.40 * scale),
            (0.14 * scale, y_base + 0.56 * scale),
            (0.22 * scale, y_base + 0.72 * scale),
            (0.15 * scale, y_base + 0.88 * scale),
            (0.06 * scale, y_base + 1.02 * scale),
            (0.01 * scale, y_base + 1.12 * scale),
        ],
        segs=8, mat_idx=MAT_FRIEZE,
    )


def _add_coffered_flat_ceiling(bm, x0: float, x1: float, z0: float, z1: float, y_ceil: float, nx: int = 3, nz: int = 2, depth: float = 0.16):
    """Builds a watertight 3D recessed coffered flat ceiling slab for rectangular exedrae alcoves."""
    # Upper backing ceiling slab (forms the recessed back of all coffers!)
    add_tj_box(bm, x0, x1, y_ceil + depth, y_ceil + depth + 0.18, z0, z1, MAT_VAULT)
    beam_w = 0.22
    # Longitudinal & transverse raised coffer ribs hanging down to y_ceil
    for ix in range(nx + 1):
        px = x0 + (x1 - x0) * (ix / nx)
        bx0 = max(x0, px - beam_w * 0.5)
        bx1 = min(x1, px + beam_w * 0.5)
        add_tj_box(bm, bx0, bx1, y_ceil, y_ceil + depth + 0.02, z0, z1, MAT_VAULT)
    for iz in range(nz + 1):
        pz = z0 + (z1 - z0) * (iz / nz)
        bz0 = max(z0, pz - beam_w * 0.5)
        bz1 = min(z1, pz + beam_w * 0.5)
        add_tj_box(bm, x0, x1, y_ceil, y_ceil + depth + 0.02, bz0, bz1, MAT_VAULT)


def _add_engaged_pilaster(bm, x: float, z: float, y0: float, y1: float, face_dir: str, half_w: float = 0.26, depth: float = 0.18, flutes: int = 3):
    """Builds a sculpted Roman engaged fluted pilaster with molded base, flute ribs & carved acanthus capital."""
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

    # Molded plinth & Attic base
    base_top = min(y0 + 0.62, y0 + (y1 - y0) * 0.16)
    cap_bot = max(base_top + 0.2, y1 - 0.44)
    pbox(-half_w - 0.06, half_w + 0.06, y0, y0 + 0.26, -0.04, depth + 0.05, MAT_WEATHERED)
    pbox(-half_w - 0.03, half_w + 0.03, y0 + 0.26, base_top, -0.04, depth + 0.02, MAT_WEATHERED)
    # Recessed pilaster shaft backing
    pbox(-half_w, half_w, base_top, cap_bot, -0.04, depth - 0.035, MAT_LIMESTONE)
    # Vertical projecting flute arris ribs (carving crisp 3D flutes!)
    if flutes >= 2:
        n_ribs = flutes + 1
        rib_hw = (2.0 * half_w) / (n_ribs * 3.1)
        for i in range(n_ribs):
            u = -half_w + rib_hw + (2.0 * half_w - 2.0 * rib_hw) * (i / (n_ribs - 1))
            pbox(u - rib_hw, u + rib_hw, base_top + 0.04, cap_bot - 0.04, depth - 0.04, depth + 0.005, MAT_LIMESTONE)
    # Multi-tier carved acanthus pilaster capital
    pbox(-half_w - 0.02, half_w + 0.02, cap_bot, cap_bot + 0.08, -0.04, depth + 0.02, MAT_FRIEZE)
    pbox(-half_w - 0.05, half_w + 0.05, cap_bot + 0.08, y1 - 0.14, -0.04, depth + 0.06, MAT_FRIEZE)
    pbox(-half_w - 0.09, half_w + 0.09, y1 - 0.14, y1, -0.04, depth + 0.11, MAT_FRIEZE)


def build_great_bath_hall():
    bm = bmesh.new()

    # ==========================================================================
    # 1. SCHOLA PERIMETER FLAGSTONE WALKWAYS & CARVED STONE DRAINAGE GUTTERS
    # ==========================================================================
    # Exact cutout: X[-10.0..10.0], Z[-4.9..4.9]
    add_tj_box(bm, -14.4, 14.4, -0.35, 0.0, -9.0, -4.9, MAT_FLAGSTONE)
    add_tj_box(bm, -14.4, 14.4, -0.35, 0.0,  4.9,  9.0, MAT_FLAGSTONE)
    add_tj_box(bm, -14.4, -10.0, -0.35, 0.0, -4.9, 4.9, MAT_FLAGSTONE)
    add_tj_box(bm,  10.0,  14.4, -0.35, 0.0, -4.9, 4.9, MAT_FLAGSTONE)

    # Authentic shallow perimeter stone drainage gutter curbs + slotted bronze grates hugging the outer schola walls
    # Placed strictly outside walkable margin (Z=±8.58..±8.74, X=±13.74..±13.90) so player feet never clip!
    for sgn_z in (-1.0, 1.0):
        gz0 = sgn_z * 8.58
        gz1 = sgn_z * 8.74
        zlo, zhi = min(gz0, gz1), max(gz0, gz1)
        # Gutter runs along solid wall segments between exedra & portal openings
        for (x0, x1) in [(-5.25, -2.65), (2.65, 5.25), (9.95, 13.70)]:
            add_tj_box(bm, x0, x1, -0.01, 0.022, zlo, zhi, MAT_WEATHERED)
            # Recessed dark lead drain trough + slotted bronze grate
            mid_x = 0.5 * (x0 + x1)
            add_tj_box(bm, mid_x - 0.42, mid_x + 0.42, 0.012, 0.030, zlo + 0.03, zhi - 0.03, MAT_LEAD)
            for k in range(5):
                gx = mid_x - 0.34 + k * 0.17
                add_tj_box(bm, gx - 0.02, gx + 0.02, 0.020, 0.036, zlo + 0.02, zhi - 0.02, MAT_BRONZE)
    for sgn_x in (-1.0, 1.0):
        gx0 = sgn_x * 13.74
        gx1 = sgn_x * 13.90
        xlo, xhi = min(gx0, gx1), max(gx0, gx1)
        for (z0, z1) in [(-8.50, -1.85), (1.85, 8.50)]:
            add_tj_box(bm, xlo, xhi, -0.01, 0.022, z0, z1, MAT_WEATHERED)
            mid_z = 0.5 * (z0 + z1)
            add_tj_box(bm, xlo + 0.03, xhi - 0.03, 0.012, 0.030, mid_z - 0.42, mid_z + 0.42, MAT_LEAD)
            for k in range(5):
                gz = mid_z - 0.34 + k * 0.17
                add_tj_box(bm, xlo + 0.02, xhi - 0.02, 0.020, 0.036, gz - 0.02, gz + 0.02, MAT_BRONZE)

    # ==========================================================================
    # 2. GREAT BATH BASIN: 45 HAMMERED MENDIP LEAD PLATES + 6 BEVELED STEPS
    # ==========================================================================
    # Base hand-cast Mendip lead floor (Y = -1.35)
    add_tj_box(bm, -10.3, 10.3, -1.65, -1.35, -5.2, 5.2, MAT_LEAD)
    # 45 Mendip lead sheets (9 along X x 5 along Z inside inner pool floor X[-8.68..8.68], Z[-3.58..3.58])
    # Raised 3D hammered lap-seam strips shimmering beneath the emerald thermal water!
    inner_x0, inner_x1 = -8.68, 8.68
    inner_z0, inner_z1 = -3.58, 3.58
    for ix in range(1, 9):
        sx = inner_x0 + (inner_x1 - inner_x0) * (ix / 9.0)
        add_tj_box(bm, sx - 0.024, sx + 0.024, -1.355, -1.326, inner_z0, inner_z1, MAT_LEAD)
    for iz in range(1, 5):
        sz = inner_z0 + (inner_z1 - inner_z0) * (iz / 5.0)
        add_tj_box(bm, inner_x0, inner_x1, -1.355, -1.326, sz - 0.024, sz + 0.024, MAT_LEAD)
    # Perimeter hammered lead flashing lip turning up at the toe of the lowest step
    add_tj_box(bm, inner_x0 - 0.04, inner_x1 + 0.04, -1.355, -1.30, inner_z0 - 0.04, inner_z0 + 0.04, MAT_LEAD)
    add_tj_box(bm, inner_x0 - 0.04, inner_x1 + 0.04, -1.355, -1.30, inner_z1 - 0.04, inner_z1 + 0.04, MAT_LEAD)
    add_tj_box(bm, inner_x0 - 0.04, inner_x0 + 0.04, -1.355, -1.30, inner_z0, inner_z1, MAT_LEAD)
    add_tj_box(bm, inner_x1 - 0.04, inner_x1 + 0.04, -1.355, -1.30, inner_z0, inner_z1, MAT_LEAD)

    # Outer vertical retaining walls behind the steps
    add_tj_box(bm, -10.3, 10.3, -1.65, 0.0, -5.25, -4.90, MAT_WEATHERED)
    add_tj_box(bm, -10.3, 10.3, -1.65, 0.0,  4.90,  5.25, MAT_WEATHERED)
    add_tj_box(bm, -10.35, -10.0, -1.65, 0.0, -5.2, 5.2, MAT_WEATHERED)
    add_tj_box(bm,  10.0,  10.35, -1.65, 0.0, -5.2, 5.2, MAT_WEATHERED)

    # 6 continuous concentric Bath-stone steps with beveled overhanging nosing lips!
    step_count = 6
    step_tread = 0.22
    step_rise = 1.35 / step_count
    for s in range(step_count):
        y_top = -s * step_rise
        y_bot = -1.35
        inset_out = s * step_tread
        x_lo, x_hi = -10.0 + inset_out, 10.0 - inset_out
        z_lo, z_hi = -4.9 + inset_out, 4.9 - inset_out
        # Weathered riser backing
        add_tj_box(bm, x_lo, x_hi, y_bot, y_top - 0.04, z_lo, z_lo + step_tread, MAT_WEATHERED)
        add_tj_box(bm, x_lo, x_hi, y_bot, y_top - 0.04, z_hi - step_tread, z_hi, MAT_WEATHERED)
        add_tj_box(bm, x_lo, x_lo + step_tread, y_bot, y_top - 0.04, z_lo + step_tread, z_hi - step_tread, MAT_WEATHERED)
        add_tj_box(bm, x_hi - step_tread, x_hi, y_bot, y_top - 0.04, z_lo + step_tread, z_hi - step_tread, MAT_WEATHERED)
        # Beveled overhanging Bath-stone bullnose nosing lip (+0.028m overhang into pool!)
        ov = 0.028
        nt = step_tread + ov
        add_tj_box(bm, x_lo, x_hi, y_top - 0.048, y_top, z_lo, z_lo + nt, MAT_LIMESTONE)
        add_tj_box(bm, x_lo, x_hi, y_top - 0.048, y_top, z_hi - nt, z_hi, MAT_LIMESTONE)
        add_tj_box(bm, x_lo, x_lo + nt, y_top - 0.048, y_top, z_lo + nt, z_hi - nt, MAT_LIMESTONE)
        add_tj_box(bm, x_hi - nt, x_hi, y_top - 0.048, y_top, z_lo + nt, z_hi - nt, MAT_LIMESTONE)

    # Wet molded two-step coping curb around the Great Bath perimeter (Y = 0.0..0.115)
    for (cx0, cx1, cz0, cz1) in [
        (-10.30, 10.30, -5.22, -4.86),
        (-10.30, 10.30,  4.86,  5.22),
        (-10.32, -9.96, -4.86,  4.86),
        (  9.96, 10.32, -4.86,  4.86),
    ]:
        add_tj_box(bm, cx0, cx1, 0.0, 0.06, cz0, cz1, MAT_WEATHERED)
    for (cx0, cx1, cz0, cz1) in [
        (-10.24, 10.24, -5.16, -4.88),
        (-10.24, 10.24,  4.88,  5.16),
        (-10.26, -9.98, -4.88,  4.88),
        (  9.98, 10.26, -4.88,  4.88),
    ]:
        add_tj_box(bm, cx0, cx1, 0.055, 0.115, cz0, cz1, MAT_LIMESTONE, bevel=0.018)

    # ==========================================================================
    # 3. NW OBLIQUE THERMAL SPRAY FOUNTAIN & NORTH CENTRAL DRINKING TROUGH
    # ==========================================================================
    # NW Oblique Thermal Spray Fountain (authentic 39-45 deg pedestal framing lion_spout at -9.18, 0.78, -4.32)
    add_tj_quad_prism(bm, [(-10.0, -4.9), (-8.05, -4.9), (-10.0, -3.15)], -1.35, 0.02, MAT_WEATHERED)
    add_tj_quad_prism(bm, [(-10.0, -4.9), (-8.22, -4.9), (-10.0, -3.30)], 0.02, 0.22, MAT_LIMESTONE)
    add_tj_quad_prism(bm, [(-10.0, -4.9), (-8.65, -4.9), (-10.0, -3.70)], 0.22, 0.92, MAT_LIMESTONE)
    # Sculpted stone shell/dolphin spout backing plaque angled behind (-9.18, 0.78, -4.32)
    add_tj_quad_prism(bm, [(-9.55, -4.82), (-8.92, -4.82), (-9.76, -4.00), (-9.92, -4.16)], 0.34, 0.92, MAT_FRIEZE)
    # Bronze splash trough catching thermal inflow beneath the spout
    add_tj_quad_prism(bm, [(-9.35, -4.75), (-8.52, -4.75), (-9.65, -3.62), (-9.85, -3.82)], 0.22, 0.34, MAT_BRONZE)
    # Multi-stepped overhanging molded ovolo hood & carved stone acroterion crown
    add_tj_quad_prism(bm, [(-9.94, -4.84), (-8.48, -4.84), (-8.90, -4.18), (-9.48, -3.68), (-9.94, -3.84)], 0.92, 1.06, MAT_FRIEZE)
    add_tj_quad_prism(bm, [(-9.98, -4.88), (-8.38, -4.88), (-8.82, -4.12), (-9.44, -3.58), (-9.98, -3.76)], 1.06, 1.24, MAT_LIMESTONE)
    add_tj_lathe(
        bm, -9.55, -4.45,
        [(0.22, 1.24), (0.16, 1.38), (0.20, 1.50), (0.10, 1.64), (0.01, 1.72)],
        segs=10, mat_idx=MAT_FRIEZE,
    )
    # Mendip lead thermal supply conduit with flanking carved curb stones & bronze pipe-straps
    add_tj_box(bm, -10.48, -9.42, -0.04, 0.045, -5.92, -4.65, MAT_LEAD)
    add_tj_box(bm, -10.56, -10.36, 0.0, 0.095, -5.92, -4.75, MAT_WEATHERED)
    add_tj_box(bm,  -9.54,  -9.34, 0.0, 0.095, -5.92, -4.75, MAT_WEATHERED)
    for cz_strap in (-5.65, -5.25, -4.88):
        add_tj_box(bm, -10.46, -9.44, 0.042, 0.075, cz_strap - 0.04, cz_strap + 0.04, MAT_BRONZE)

    # North Central Drinking Fountain Pedestal & Sculpted Laurel-Wreath Relief (X=0.0, Z=-5.15)
    add_tj_box(bm, -0.82, 0.82, 0.0, 0.16, -5.52, -4.80, MAT_WEATHERED, bevel=0.015)
    add_tj_box(bm, -0.74, 0.74, 0.16, 0.94, -5.44, -4.84, MAT_LIMESTONE, bevel=0.015)
    # Recessed decorative relief frames + 3D carved laurel-wreath medallion on North & South faces
    for (fy, fz_face, sgn_f) in [(0.56, -5.44, -1.0), (0.56, -4.84, +1.0)]:
        fz_out = fz_face + sgn_f * 0.04
        zlo_f, zhi_f = min(fz_face, fz_out), max(fz_face, fz_out)
        # Carved outer laurel-wreath octagonal frame (8 sculpted wreath arcs!)
        wreath_r = 0.24
        for wi in range(8):
            a0 = 2.0 * math.pi * wi / 8.0
            a1 = 2.0 * math.pi * (wi + 1) / 8.0
            p0 = (wreath_r * math.cos(a0), fy + wreath_r * math.sin(a0), fz_face + sgn_f * 0.03)
            p1 = (wreath_r * math.cos(a1), fy + wreath_r * math.sin(a1), fz_face + sgn_f * 0.03)
            add_tj_beam_3d(bm, p0, p1, 0.032, 0.028, MAT_FRIEZE)
        # Central bronze rosette boss
        add_tj_box(bm, -0.07, 0.07, fy - 0.07, fy + 0.07, zlo_f, zhi_f + (0.02 if sgn_f > 0 else 0.0), MAT_BRONZE)
    # Molded cornice cap & bronze spout nib over the drinking trough
    add_tj_box(bm, -0.84, 0.84, 0.94, 1.04, -5.54, -4.76, MAT_FRIEZE)
    add_tj_box(bm, -0.90, 0.90, 1.04, 1.15, -5.58, -4.72, MAT_LIMESTONE, bevel=0.015)
    add_tj_beam_3d(bm, (0.0, 0.56, -4.82), (0.0, 0.44, -4.56), 0.035, 0.035, MAT_BRONZE)
    # Molded marble/limestone drinking basin trough stepping cleanly into pool edge
    add_tj_box(bm, -1.06, 1.06, -0.35, 0.18, -4.88, -4.22, MAT_WEATHERED)
    add_tj_box(bm, -0.96, 0.96, 0.14, 0.36, -4.84, -4.72, MAT_LIMESTONE)
    add_tj_box(bm, -0.96, 0.96, 0.14, 0.36, -4.34, -4.22, MAT_LIMESTONE)
    add_tj_box(bm, -0.96, -0.84, 0.14, 0.36, -4.72, -4.34, MAT_LIMESTONE)
    add_tj_box(bm,  0.84,  0.96, 0.14, 0.36, -4.72, -4.34, MAT_LIMESTONE)
    add_tj_box(bm, -0.84,  0.84, 0.12, 0.18, -4.72, -4.34, MAT_LEAD)
    # Overhanging beveled basin rim lip
    add_tj_box(bm, -1.02, 1.02, 0.34, 0.40, -4.88, -4.68, MAT_FRIEZE)
    add_tj_box(bm, -1.02, 1.02, 0.34, 0.40, -4.38, -4.18, MAT_FRIEZE)

    # ==========================================================================
    # 4. 16 MONUMENTAL STEPPED ROMAN PIERS, ENGAGED FLUTED PILASTERS & TIE-RODS
    # ==========================================================================
    pier_xs = [-10.0, -6.0, -2.0, 2.0, 6.0, 10.0]
    pier_zs = [-5.15, 5.15]
    end_pier_zs = [-1.75, 1.75]
    impost_y = 5.45
    entab_bot = 7.35
    entab_top = 8.45

    def add_roman_pier(px: float, pz: float, project_bath_z: float = 0.0, is_end_pier: bool = False):
        # Multi-tiered weathered Period I/III plinth & Attic base moldings (Y = 0.0..0.90)
        add_tj_box(bm, px - 0.58, px + 0.58, 0.00, 0.38, pz - 0.58, pz + 0.58, MAT_WEATHERED)
        add_tj_box(bm, px - 0.52, px + 0.52, 0.38, 0.52, pz - 0.52, pz + 0.52, MAT_WEATHERED)
        add_tj_box(bm, px - 0.49, px + 0.49, 0.52, 0.66, pz - 0.49, pz + 0.49, MAT_FRIEZE)
        add_tj_box(bm, px - 0.45, px + 0.45, 0.66, 0.78, pz - 0.45, pz + 0.45, MAT_WEATHERED)
        add_tj_box(bm, px - 0.48, px + 0.48, 0.78, 0.90, pz - 0.48, pz + 0.48, MAT_FRIEZE)

        # Main Bath limestone ashlar pier core with recessed chamfered panel frames (Y = 0.90..5.02)
        add_tj_box(bm, px - 0.42, px + 0.42, 0.90, impost_y - 0.42, pz - 0.42, pz + 0.42, MAT_LIMESTONE)
        # Raised corner vertical framing stiles creating crisp recessed panels on all 4 shaft faces!
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                cx0 = px + sx * 0.32
                cx1 = px + sx * 0.45
                cz0 = pz + sz * 0.32
                cz1 = pz + sz * 0.45
                add_tj_box(bm, min(cx0, cx1), max(cx0, cx1), 0.90, impost_y - 0.42, min(cz0, cz1), max(cz0, cz1), MAT_LIMESTONE)
        # Horizontal ashlar relief belt course at mid-shaft
        add_tj_box(bm, px - 0.46, px + 0.46, 2.86, 3.04, pz - 0.46, pz + 0.46, MAT_FRIEZE)

        # Engaged fluted pilasters facing BOTH the Great Bath pool & the schola aisles!
        if project_bath_z != 0.0:
            bath_dir = "+z" if project_bath_z > 0 else "-z"
            aisle_dir = "-z" if project_bath_z > 0 else "+z"
            zb_base = pz + (0.44 if project_bath_z > 0 else -0.44)
            zb_sub0 = pz + (0.42 if project_bath_z > 0 else -0.78)
            zb_sub1 = pz + (0.78 if project_bath_z > 0 else -0.42)
            add_tj_box(bm, px - 0.35, px + 0.35, -0.35, 0.12, zb_sub0, zb_sub1, MAT_WEATHERED)
            _add_engaged_pilaster(bm, px, zb_base, 0.12, entab_bot, bath_dir, half_w=0.31, depth=0.32, flutes=3)
            zs_base = pz + (-0.44 if project_bath_z > 0 else 0.44)
            _add_engaged_pilaster(bm, px, zs_base, 0.0, impost_y - 0.42, aisle_dir, half_w=0.26, depth=0.22, flutes=2)
        elif is_end_pier:
            _add_engaged_pilaster(bm, px + 0.44, pz, 0.0, impost_y - 0.42, "+x", half_w=0.25, depth=0.18, flutes=2)
            _add_engaged_pilaster(bm, px - 0.44, pz, 0.0, impost_y - 0.42, "-x", half_w=0.25, depth=0.18, flutes=2)

        # Carved multi-tier acanthus impost capital (Y = 5.02..5.48)
        add_tj_box(bm, px - 0.47, px + 0.47, impost_y - 0.44, impost_y - 0.36, pz - 0.47, pz + 0.47, MAT_FRIEZE)
        add_tj_box(bm, px - 0.52, px + 0.52, impost_y - 0.36, impost_y - 0.16, pz - 0.52, pz + 0.52, MAT_FRIEZE)
        add_tj_box(bm, px - 0.58, px + 0.58, impost_y - 0.16, impost_y + 0.02, pz - 0.58, pz + 0.58, MAT_LIMESTONE)

        # Cast bronze tie-rod anchor plates on the outer arcade springing faces (Y = 5.56)
        add_tj_box(bm, px - 0.11, px + 0.11, impost_y + 0.02, impost_y + 0.24, pz - 0.48, pz + 0.48, MAT_BRONZE)

    for px in pier_xs:
        add_roman_pier(px, -5.15, project_bath_z=+1.0)
        add_roman_pier(px,  5.15, project_bath_z=-1.0)
    for ez in end_pier_zs:
        add_roman_pier(-10.0, ez, project_bath_z=0.0, is_end_pier=True)
        add_roman_pier( 10.0, ez, project_bath_z=0.0, is_end_pier=True)

    # Horizontal iron/bronze structural tie-rods spanning across arcade springings (Y = 5.56) & schola aisles (Y = 5.06)!
    tie_y = impost_y + 0.12
    for pz in pier_zs:
        add_tj_box(bm, -13.95, 13.95, tie_y - 0.026, tie_y + 0.026, pz - 0.026, pz + 0.026, MAT_BRONZE)
        for bx in (-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0):
            add_tj_box(bm, bx - 0.12, bx + 0.12, tie_y - 0.048, tie_y + 0.048, pz - 0.048, pz + 0.048, MAT_BRONZE)
    for ex in (-10.0, 10.0):
        add_tj_box(bm, ex - 0.026, ex + 0.026, tie_y - 0.026, tie_y + 0.026, -5.15, 5.15, MAT_BRONZE)
    for px in pier_xs:
        add_tj_box(bm, px - 0.024, px + 0.024, 5.04, 5.09, -8.82, -5.45, MAT_BRONZE)
        add_tj_box(bm, px - 0.024, px + 0.024, 5.04, 5.09,  5.45,  8.82, MAT_BRONZE)

    # ==========================================================================
    # 5. 7-BAY LONGITUDINAL ARCADES, END ARCADES & 3D DENTILLED ENTABLATURE
    # ==========================================================================
    long_bay_centers = [-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0]
    for pz in pier_zs:
        for bx in long_bay_centers:
            add_tj_arch_bay(
                bm, bx, pz, "x",
                span_clear=3.12, thickness=0.86, spring_y=impost_y, top_y=entab_bot,
                segs=9, with_keystone=True, with_archivolt=True, arch_depth=0.36,
            )
        add_tj_box(bm, -14.1, 14.1, entab_bot, entab_bot + 0.18, pz - 0.48, pz + 0.48, MAT_LIMESTONE)
        add_tj_box(bm, -14.1, 14.1, entab_bot + 0.18, entab_bot + 0.34, pz - 0.52, pz + 0.52, MAT_LIMESTONE)
        add_tj_box(bm, -14.1, 14.1, entab_bot + 0.34, entab_bot + 0.68, pz - 0.46, pz + 0.46, MAT_FRIEZE)
        add_tj_molded_cornice(
            bm, "x", pz, -14.1, 14.1, entab_bot + 0.68, entab_top - (entab_bot + 0.68),
            proj_dir=0, depth=0.30, with_dentils=True, core_half=0.46, dentil_spacing=0.56,
        )

    # West & East end triple-bay arches + dentilled entablature
    for ex in (-10.0, 10.0):
        for bz in (-3.45, 0.0, 3.45):
            add_tj_arch_bay(
                bm, ex, bz, "z",
                span_clear=2.52, thickness=0.86, spring_y=impost_y, top_y=entab_bot,
                segs=7, with_keystone=True, with_archivolt=True, arch_depth=0.34,
            )
        add_tj_box(bm, ex - 0.50, ex + 0.50, entab_bot, entab_bot + 0.34, -5.2, 5.2, MAT_LIMESTONE)
        add_tj_box(bm, ex - 0.46, ex + 0.46, entab_bot + 0.34, entab_bot + 0.68, -5.2, 5.2, MAT_FRIEZE)
        add_tj_molded_cornice(
            bm, "z", ex, -5.2, 5.2, entab_bot + 0.68, entab_top - (entab_bot + 0.68),
            proj_dir=0, depth=0.26, with_dentils=True, core_half=0.46, dentil_spacing=0.56,
        )

    # Transverse stone arches spanning North & South schola aisles from piers to outer walls!
    for px in pier_xs:
        add_tj_arch_bay(
            bm, px, -6.98, "z",
            span_clear=2.76, thickness=0.52, spring_y=impost_y - 0.45, top_y=6.95,
            segs=7, with_keystone=True, with_archivolt=False, arch_depth=0.28,
        )
        add_tj_arch_bay(
            bm, px,  6.98, "z",
            span_clear=2.76, thickness=0.52, spring_y=impost_y - 0.45, top_y=6.95,
            segs=7, with_keystone=True, with_archivolt=False, arch_depth=0.28,
        )

    # ==========================================================================
    # 6. CLERESTORY DRUM WALLS: 7 WINDOWS/SIDE, STONE MULLIONS & BRONZE GRILLES
    # ==========================================================================
    clere_bot = entab_top       # 8.45
    clere_spring = 9.05
    clere_top = 11.25
    for pz in pier_zs:
        out_sgn = -1 if pz < 0 else 1
        add_tj_box(bm, -14.2, 14.2, clere_bot, clere_spring - 0.12, pz - 0.42, pz + 0.42, MAT_LIMESTONE)
        add_tj_box(bm, -14.2, 14.2, clere_spring - 0.12, clere_spring, pz - 0.48, pz + 0.48, MAT_FRIEZE)
        for px in [-14.0, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.0]:
            add_tj_box(bm, px - 0.56, px + 0.56, clere_spring, clere_top + 0.42, pz - 0.42, pz + 0.42, MAT_LIMESTONE)
            add_tj_box(bm, px - 0.60, px + 0.60, clere_spring - 0.04, clere_spring + 0.10, pz - 0.46, pz + 0.46, MAT_FRIEZE)
        for bx in long_bay_centers:
            add_tj_arch_bay(
                bm, bx, pz, "x",
                span_clear=2.88, thickness=0.78, spring_y=clere_spring, top_y=clere_top + 0.42,
                segs=7, with_keystone=True, with_archivolt=False, arch_depth=0.26,
            )
            for mx in (-0.52, 0.52):
                mh = math.sqrt(max(0.1, 1.44 * 1.44 - mx * mx))
                add_tj_box(bm, bx + mx - 0.08, bx + mx + 0.08, clere_spring, clere_spring + 0.12, pz - 0.14, pz + 0.14, MAT_FRIEZE)
                add_tj_box(bm, bx + mx - 0.055, bx + mx + 0.055, clere_spring + 0.12, clere_spring + mh - 0.10, pz - 0.10, pz + 0.10, MAT_LIMESTONE)
                add_tj_box(bm, bx + mx - 0.08, bx + mx + 0.08, clere_spring + mh - 0.10, clere_spring + mh, pz - 0.14, pz + 0.14, MAT_FRIEZE)
            add_tj_box(bm, bx - 1.40, bx + 1.40, clere_spring + 0.58, clere_spring + 0.65, pz - 0.035, pz + 0.035, MAT_BRONZE)
            add_tj_box(bm, bx - 1.08, bx + 1.08, clere_spring + 1.04, clere_spring + 1.10, pz - 0.03, pz + 0.03, MAT_BRONZE)
            add_tj_box(bm, bx - 0.03, bx + 0.03, clere_spring, clere_spring + 1.42, pz - 0.03, pz + 0.03, MAT_BRONZE)
            add_tj_beam_3d(bm, (bx - 0.48, clere_spring + 0.04, pz), (bx + 0.48, clere_spring + 0.60, pz), 0.02, 0.02, MAT_BRONZE)
            add_tj_beam_3d(bm, (bx + 0.48, clere_spring + 0.04, pz), (bx - 0.48, clere_spring + 0.60, pz), 0.02, 0.02, MAT_BRONZE)
            add_tj_beam_3d(bm, (bx - 0.48, clere_spring + 0.64, pz), (bx + 0.48, clere_spring + 1.08, pz), 0.02, 0.02, MAT_BRONZE)
            add_tj_beam_3d(bm, (bx + 0.48, clere_spring + 0.64, pz), (bx - 0.48, clere_spring + 1.08, pz), 0.02, 0.02, MAT_BRONZE)

        add_tj_molded_cornice(
            bm, "x", pz + out_sgn * 0.42, -14.3, 14.3, clere_top - 0.14, 0.42,
            proj_dir=out_sgn, depth=0.34, with_dentils=True, dentil_spacing=0.64,
        )

    # ==========================================================================
    # 7. SOARING 13.75m 3D COFFERED BARREL VAULT + GROIN-RIBBED SCHOLA CEILINGS
    # ==========================================================================
    vault_spring = 8.60
    vault_r = 5.15
    # Thickness 0.36 (r_out=5.51) stays strictly enclosed inside the 11.55..15.80 pitched terracotta gable roof!
    add_tj_coffered_barrel_vault(
        bm, "x", 0.0, -14.25, 14.25, vault_spring, vault_r,
        thickness=0.36, theta0=0.39, theta1=math.pi - 0.39, segs_arc=16,
        n_bays=7, coffers_per_bay=2, coffer_arc_rows=5, coffer_depth=0.16,
        rib_positions=[-13.9, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 13.9],
        mat_vault=MAT_VAULT, mat_rib=MAT_LIMESTONE, mat_outer=MAT_LIMESTONE,
    )

    # Side aisle (schola) ceilings with 3D groin ribs & proud sculpted ceiling bosses!
    add_tj_box(bm, -14.3, 14.3, 6.92, 7.18, -9.0, -5.0, MAT_VAULT)
    add_tj_box(bm, -14.3, 14.3, 6.92, 7.18,  5.0,  9.0, MAT_VAULT)
    for sgn_z in (-1.0, 1.0):
        zc = sgn_z * 6.90
        z_in = sgn_z * 5.25
        z_out = sgn_z * 8.65
        for bx in long_bay_centers:
            add_tj_beam_3d(bm, (bx - 1.85, 6.78, z_in),  (bx + 1.85, 6.78, z_out), 0.10, 0.11, MAT_LIMESTONE)
            add_tj_beam_3d(bm, (bx - 1.85, 6.78, z_out), (bx + 1.85, 6.78, z_in),  0.10, 0.11, MAT_LIMESTONE)
            # Sculpted circular stone ceiling boss projecting cleanly below groin intersection (zero coplanar clipping!)
            add_tj_cyl(bm, bx, 6.56, 6.74, zc, 0.22, 0.28, 8, MAT_FRIEZE)
    for ex_c in (-12.0, 12.0):
        add_tj_box(bm, ex_c - 2.1, ex_c + 2.1, 6.92, 7.18, -5.0, 5.0, MAT_VAULT)
        for bz in (-3.45, -1.75, 0.0, 1.75, 3.45):
            add_tj_box(bm, ex_c - 2.0, ex_c + 2.0, 6.74, 6.94, bz - 0.14, bz + 0.14, MAT_LIMESTONE)

    # ==========================================================================
    # 8. FULL 3D IMBREX-RIDGED TERRACOTTA GABLE ROOF & SLOPED AISLE ROOFS
    # ==========================================================================
    # Eaves Y=11.55 -> Ridge Y=15.80 cleanly clears the entire 13.75m coffered barrel vault (zero poke-through!)
    add_tj_tiled_roof_slope(
        bm, -14.65, 14.65, -5.78, 0.0, 11.55, 15.80,
        slope_axis="z", thickness=0.30, imbrex_spacing=0.62,
        with_rafters=True, rafter_spacing=1.35, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, -14.65, 14.65, 0.0, 5.78, 15.80, 11.55,
        slope_axis="z", thickness=0.30, imbrex_spacing=0.62,
        with_rafters=True, rafter_spacing=1.35, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, -14.55, 14.55, -9.38, -5.08, 7.10, 8.80,
        slope_axis="z", thickness=0.26, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.45, with_eaves=True, with_ridge=False,
    )
    add_tj_tiled_roof_slope(
        bm, -14.55, 14.55, 5.08, 9.38, 8.80, 7.10,
        slope_axis="z", thickness=0.26, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.45, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # 9. NORTH & SOUTH OUTER WALLS + ALL 6 PROJECTING EXEDRAE ALCOVES
    # ==========================================================================
    wall_h = 7.05

    # --- NORTH OUTER WALL (Z = -8.8) ---
    add_tj_box(bm, -14.2, -13.3, 0.0, wall_h, -9.15, -8.75, MAT_LIMESTONE)
    add_tj_arch_bay(bm, -12.0, -8.95, "x", span_clear=2.6, thickness=0.45, spring_y=3.1, top_y=wall_h, segs=7)
    add_tj_box(bm, -10.7, -9.9, 0.0, wall_h, -9.15, -8.75, MAT_LIMESTONE)
    add_tj_box(bm, -5.3, -2.6, 0.0, wall_h, -9.15, -8.75, MAT_LIMESTONE)
    add_tj_box(bm,  2.6,  5.3, 0.0, wall_h, -9.15, -8.75, MAT_LIMESTONE)
    add_tj_box(bm,  9.9, 14.2, 0.0, wall_h, -9.15, -8.75, MAT_LIMESTONE)
    add_tj_arch_bay(bm, -7.6, -8.95, "x", span_clear=4.6, thickness=0.45, spring_y=4.4, top_y=wall_h, segs=9)
    add_tj_box(bm, -2.7, 2.7, 5.1, wall_h, -9.15, -8.75, MAT_LIMESTONE)
    add_tj_arch_bay(bm,  7.6, -8.95, "x", span_clear=4.6, thickness=0.45, spring_y=4.4, top_y=wall_h, segs=9)
    for px in (-10.25, -5.0, -2.85, 2.85, 5.0, 10.25):
        _add_engaged_pilaster(bm, px, -8.75, 0.0, 5.15, "+z", half_w=0.22, depth=0.16, flutes=2)
    add_tj_box(bm, -14.25, -13.3, 0.0, 0.45, -9.24, -9.12, MAT_WEATHERED)
    add_tj_box(bm, -5.3, -2.6, 0.0, 0.45, -9.24, -9.12, MAT_WEATHERED)
    add_tj_box(bm,  2.6,  5.3, 0.0, 0.45, -9.24, -9.12, MAT_WEATHERED)
    add_tj_box(bm,  9.9, 14.25, 0.0, 0.45, -9.24, -9.12, MAT_WEATHERED)
    add_tj_molded_cornice(bm, "x", -9.15, -14.2, 14.2, 6.72, 0.38, proj_dir=-1, depth=0.26, with_dentils=True, dentil_spacing=0.66)

    # 2 North Semicircular Half-Domed Apses (NW & NE)
    add_tj_half_dome_apse(bm, -7.6, -8.8, "+z", radius=2.3, wall_h=4.4, with_bench=True, with_ribs=True, with_roof_cap=True)
    add_tj_half_dome_apse(bm,  7.6, -8.8, "+z", radius=2.3, wall_h=4.4, with_bench=True, with_ribs=True, with_roof_cap=True)

    # North Central Rectangular Exedra (Apodyterium cubby space: X[-2.6..+2.6], Z[-11.0..-8.8])
    add_tj_box(bm, -2.85, 2.85, -0.30, 0.0, -11.2, -9.0, MAT_FLAGSTONE)
    add_tj_box(bm, -2.65, 2.65, 0.0, 0.92, -11.02, -10.92, MAT_WEATHERED)
    add_tj_box(bm, -2.85, 2.85, 0.0, 5.25, -11.25, -10.95, MAT_OPUS_RED)
    add_tj_box(bm, -2.85, 2.85, 0.0, 5.45, -11.45, -11.22, MAT_LIMESTONE)
    # Start red opus signinum side walls cleanly at Z=-9.15 behind the main wall jambs (zero coplanar overlap!)
    add_tj_box(bm, -2.90, -2.60, 0.0, 5.25, -11.25, -9.15, MAT_OPUS_RED)
    add_tj_box(bm,  2.60,  2.90, 0.0, 5.25, -11.25, -9.15, MAT_OPUS_RED)
    add_tj_box(bm, -3.12, -2.88, 0.0, 5.45, -11.45, -9.15, MAT_LIMESTONE)
    add_tj_box(bm,  2.88,  3.12, 0.0, 5.45, -11.45, -9.15, MAT_LIMESTONE)
    add_tj_molded_cornice(bm, "x", -8.75, -2.95, 2.95, 5.05, 0.36, proj_dir=+1, depth=0.24, with_dentils=True, dentil_spacing=0.48)
    add_tj_box(bm, -2.65, 2.65, 4.92, 5.08, -10.98, -10.84, MAT_FRIEZE)
    _add_coffered_flat_ceiling(bm, -2.65, 2.65, -11.0, -8.8, 5.02, nx=3, nz=2, depth=0.16)
    add_tj_tiled_roof_slope(
        bm, -3.28, 3.28, -11.68, -8.80, 5.38, 6.28,
        slope_axis="z", thickness=0.22, imbrex_spacing=0.58,
        with_rafters=True, rafter_spacing=1.10, with_eaves=True, with_ridge=False,
    )

    # --- SOUTH OUTER WALL (Z = +8.8) ---
    add_tj_box(bm, -14.2, -13.61, 0.0, wall_h, 8.75, 9.15, MAT_LIMESTONE)
    add_tj_box(bm, -13.65, -11.95, 2.66, wall_h, 8.75, 9.15, MAT_LIMESTONE)
    add_tj_box(bm, -13.75, -11.85, 2.66, 2.92, 8.68, 9.22, MAT_FRIEZE)
    add_tj_box(bm, -11.99, -9.9, 0.0, wall_h, 8.75, 9.15, MAT_LIMESTONE)
    add_tj_box(bm, -5.3, -2.6, 0.0, wall_h, 8.75, 9.15, MAT_LIMESTONE)
    add_tj_box(bm,  2.6,  5.3, 0.0, wall_h, 8.75, 9.15, MAT_LIMESTONE)
    add_tj_box(bm,  9.9, 14.2, 0.0, wall_h, 8.75, 9.15, MAT_LIMESTONE)
    add_tj_arch_bay(bm, -7.6, 8.95, "x", span_clear=4.6, thickness=0.45, spring_y=4.4, top_y=wall_h, segs=9)
    add_tj_box(bm, -2.7, 2.7, 5.1, wall_h, 8.75, 9.15, MAT_LIMESTONE)
    add_tj_arch_bay(bm,  7.6, 8.95, "x", span_clear=4.6, thickness=0.45, spring_y=4.4, top_y=wall_h, segs=9)
    for px in (-10.25, -5.0, -2.85, 2.85, 5.0, 10.25):
        _add_engaged_pilaster(bm, px, 8.75, 0.0, 5.15, "-z", half_w=0.22, depth=0.16, flutes=2)
    add_tj_box(bm, -5.3, -2.6, 0.0, 0.45, 9.12, 9.24, MAT_WEATHERED)
    add_tj_box(bm,  2.6,  5.3, 0.0, 0.45, 9.12, 9.24, MAT_WEATHERED)
    add_tj_box(bm,  9.9, 14.25, 0.0, 0.45, 9.12, 9.24, MAT_WEATHERED)
    add_tj_molded_cornice(bm, "x", 9.15, -14.2, 14.2, 6.72, 0.38, proj_dir=+1, depth=0.26, with_dentils=True, dentil_spacing=0.66)

    # 2 South Semicircular Half-Domed Apses (SW & SE)
    add_tj_half_dome_apse(bm, -7.6, 8.8, "-z", radius=2.3, wall_h=4.4, with_bench=True, with_ribs=True, with_roof_cap=True)
    add_tj_half_dome_apse(bm,  7.6, 8.8, "-z", radius=2.3, wall_h=4.4, with_bench=True, with_ribs=True, with_roof_cap=True)

    # South Central Rectangular Exedra (Gaius's Architect Dais: EXACT X[-2.55..2.55], Z[8.85..10.95], topY=0.30!)
    add_tj_box(bm, -2.85, 2.85, -0.30, 0.0, 9.0, 11.2, MAT_FLAGSTONE)
    add_tj_box(bm, -2.55, 2.55, 0.0, 0.24, 8.85, 10.95, MAT_WEATHERED)
    add_tj_box(bm, -2.58, 2.58, 0.24, 0.30, 8.83, 10.95, MAT_LIMESTONE, bevel=0.015)
    add_tj_box(bm, -2.65, 2.65, 0.0, 0.15, 8.50, 8.86, MAT_WEATHERED)
    add_tj_box(bm, -2.65, 2.65, 0.30, 1.05, 10.92, 11.02, MAT_WEATHERED)
    add_tj_box(bm, -2.85, 2.85, 0.0, 5.25, 10.95, 11.25, MAT_OPUS_RED)
    add_tj_box(bm, -2.85, 2.85, 0.0, 5.45, 11.22, 11.45, MAT_LIMESTONE)
    # Start red opus signinum side walls cleanly at Z=+9.15 behind the main wall jambs (zero coplanar overlap!)
    add_tj_box(bm, -2.90, -2.60, 0.0, 5.25, 9.15, 11.25, MAT_OPUS_RED)
    add_tj_box(bm,  2.60,  2.90, 0.0, 5.25, 9.15, 11.25, MAT_OPUS_RED)
    add_tj_box(bm, -3.12, -2.88, 0.0, 5.45, 9.15, 11.45, MAT_LIMESTONE)
    add_tj_box(bm,  2.88,  3.12, 0.0, 5.45, 9.15, 11.45, MAT_LIMESTONE)
    add_tj_molded_cornice(bm, "x", 8.75, -2.95, 2.95, 5.05, 0.36, proj_dir=-1, depth=0.24, with_dentils=True, dentil_spacing=0.48)
    add_tj_box(bm, -2.65, 2.65, 4.92, 5.08, 10.84, 10.98, MAT_FRIEZE)
    _add_coffered_flat_ceiling(bm, -2.65, 2.65, 8.8, 11.0, 5.02, nx=3, nz=2, depth=0.16)
    add_tj_tiled_roof_slope(
        bm, -3.28, 3.28, 8.80, 11.68, 6.28, 5.38,
        slope_axis="z", thickness=0.22, imbrex_spacing=0.58,
        with_rafters=True, rafter_spacing=1.10, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # 10. WEST & EAST END WALLS, GRAND PORTALS, NICHES, RADIATING END-LUNETTES,
    #     CARVED GABLE PEDIMENTS & SCULPTED STONE ACROTERIA
    # ==========================================================================
    for end_x in (-14.0, 14.0):
        in_dir = "+x" if end_x < 0 else "-x"
        out_sgn = -1.0 if end_x < 0 else 1.0
        in_face_x = end_x - out_sgn * 0.25

        add_tj_box(bm, end_x - 0.25, end_x + 0.25, 0.0, wall_h, -9.1, -1.7, MAT_LIMESTONE)
        add_tj_box(bm, end_x - 0.25, end_x + 0.25, 0.0, wall_h,  1.7,  9.1, MAT_LIMESTONE)
        add_tj_arch_bay(bm, end_x, 0.0, "z", span_clear=3.4, thickness=0.52, spring_y=3.0, top_y=wall_h, segs=9)
        for pz_p in (-2.05, 2.05):
            _add_engaged_pilaster(bm, in_face_x, pz_p, 0.0, 5.25, in_dir, half_w=0.26, depth=0.18, flutes=2)
        for nz in (-4.2, 4.2):
            add_tj_wall_niche(bm, in_face_x, 0.75, nz, in_dir, w=1.15, h=2.20, d=0.28)

        # Upper drum wall framing the grand semicircular end-lunette (Z[-3.6..+3.6], Y=8.65..12.25)
        add_tj_box(bm, end_x - 0.28, end_x + 0.28, wall_h, 8.65, -5.50, 5.50, MAT_LIMESTONE)
        add_tj_box(bm, end_x - 0.28, end_x + 0.28, 8.65, 11.54, -5.50, -3.6, MAT_LIMESTONE)
        add_tj_box(bm, end_x - 0.28, end_x + 0.28, 8.65, 11.54,  3.6,  5.50, MAT_LIMESTONE)
        add_tj_arch_bay(
            bm, end_x, 0.0, "z",
            span_clear=7.2, thickness=0.54, spring_y=8.65, top_y=12.90,
            segs=11, with_keystone=True, with_archivolt=True, arch_depth=0.30,
        )

        # Grand semicircular end-lunette RADIATING BRONZE FAN-BARS + transoms!
        lun_r = 3.56
        lun_y0 = 8.65
        add_tj_box(bm, end_x - 0.05, end_x + 0.05, 10.05, 10.15, -3.28, 3.28, MAT_BRONZE)
        for mz in (-2.4, -1.2, 0.0, 1.2, 2.4):
            mh = math.sqrt(max(0.1, lun_r * lun_r - mz * mz))
            add_tj_box(bm, end_x - 0.045, end_x + 0.045, lun_y0, lun_y0 + min(1.45, mh), mz - 0.035, mz + 0.035, MAT_BRONZE)
        hub_r = 0.88
        mid_r = 2.25
        n_fan = 8
        for fi in range(n_fan):
            a0 = math.pi * (fi / n_fan)
            a1 = math.pi * ((fi + 1) / n_fan)
            add_tj_beam_3d(
                bm,
                (end_x, lun_y0 + hub_r * math.sin(a0), -hub_r * math.cos(a0)),
                (end_x, lun_y0 + hub_r * math.sin(a1), -hub_r * math.cos(a1)),
                0.032, 0.032, MAT_BRONZE,
            )
            add_tj_beam_3d(
                bm,
                (end_x, lun_y0 + mid_r * math.sin(a0), -mid_r * math.cos(a0)),
                (end_x, lun_y0 + mid_r * math.sin(a1), -mid_r * math.cos(a1)),
                0.032, 0.032, MAT_BRONZE,
            )
        for fi in range(1, 8):
            ang = math.pi * (fi / 8.0)
            p_in = (end_x, lun_y0 + hub_r * math.sin(ang), -hub_r * math.cos(ang))
            p_out = (end_x, lun_y0 + lun_r * math.sin(ang), -lun_r * math.cos(ang))
            add_tj_beam_3d(bm, p_in, p_out, 0.035, 0.035, MAT_BRONZE)

        # Carved Stone Triangular Gable Pediment cleanly flush beneath the 11.55..15.80 pitched roof!
        gx0 = min(end_x - 0.28, end_x + 0.28)
        gx1 = max(end_x - 0.28, end_x + 0.28)
        bm_gt = bmesh.new()
        t_x0 = bm_gt.verts.new(tj(gx0, 12.86, -3.62))
        t_x1 = bm_gt.verts.new(tj(gx0, 12.86,  3.62))
        t_x2 = bm_gt.verts.new(tj(gx0, 15.66,  0.0))
        u_x0 = bm_gt.verts.new(tj(gx1, 12.86, -3.62))
        u_x1 = bm_gt.verts.new(tj(gx1, 12.86,  3.62))
        u_x2 = bm_gt.verts.new(tj(gx1, 15.66,  0.0))
        for poly in [
            (t_x0, t_x1, t_x2),
            (u_x1, u_x0, u_x2),
            (t_x0, u_x0, u_x1, t_x1),
            (t_x1, u_x1, u_x2, t_x2),
            (t_x2, u_x2, u_x0, t_x0),
        ]:
            try:
                bm_gt.faces.new(poly)
            except ValueError:
                pass
        merge_bm(bm, bm_gt, MAT_LIMESTONE)
        for sgn_z in (-1.0, 1.0):
            bm_sh = bmesh.new()
            z_eave = sgn_z * 5.62
            z_mid = sgn_z * 3.58
            s0 = bm_sh.verts.new(tj(gx0, 11.48, z_eave))
            s1 = bm_sh.verts.new(tj(gx0, 11.48, z_mid))
            s2 = bm_sh.verts.new(tj(gx0, 12.90, z_mid))
            r0 = bm_sh.verts.new(tj(gx1, 11.48, z_eave))
            r1 = bm_sh.verts.new(tj(gx1, 11.48, z_mid))
            r2 = bm_sh.verts.new(tj(gx1, 12.90, z_mid))
            for poly in [
                (s0, s1, s2),
                (r1, r0, r2),
                (s0, r0, r1, s1),
                (s1, r1, r2, s2),
                (s2, r2, r0, s0),
            ]:
                try:
                    bm_sh.faces.new(poly)
                except ValueError:
                    pass
            merge_bm(bm, bm_sh, MAT_LIMESTONE)

        # Projecting carved stone raking pediment cornice bars on exterior gable face
        rk_x = end_x + out_sgn * 0.44
        add_tj_beam_3d(bm, (rk_x, 11.54, -5.78), (rk_x, 15.82, 0.0), 0.16, 0.14, MAT_FRIEZE)
        add_tj_beam_3d(bm, (rk_x, 15.82, 0.0),   (rk_x, 11.54, 5.78), 0.16, 0.14, MAT_FRIEZE)
        # Carved circular stone patera medallion on exterior upper gable tympanum
        add_tj_box(bm, end_x + out_sgn * 0.24, end_x + out_sgn * 0.42, 13.75, 14.35, -0.32, 0.32, MAT_FRIEZE, bevel=0.08)

        # 3 Sculpted Bath-stone Acroteria per gable (1 apex crest + 2 corner eave acroteria!)
        ac_x = end_x + out_sgn * 0.36
        _add_acroterion(bm, ac_x, 15.82,  0.0,  scale=1.05)
        _add_acroterion(bm, ac_x, 11.54, -5.66, scale=0.82)
        _add_acroterion(bm, ac_x, 11.54,  5.66, scale=0.82)

    return finalize_wing("BathGreatHall", bm)
