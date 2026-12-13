#!/usr/bin/env python3
"""
aquae_sulis_v2/build_east_baths.py — 1:1 4th-Century AD Roman Baths at Bath (Aquae Sulis)
Women's East Bathing Suite & Lucas Bath Hall Builder -> as_east_baths_womens.glb

Directly built to W.H. Knowles (1923/1926) Archaeologia Vol. LXXV Plate I,
the 4th-Century Roman Baths Museum scale model, and aquae_sulis_v2/spec.py:
  1. East / Lucas Bath Hall (X: +14.0..+24.6, Z: -9.0..+9.0):
     - Central rectangular warm thermal pool (X: +16.8..+21.8, Z: -5.2..+5.2, floor Y=-1.10)
       with Mendip lead sheets, continuous West Bath-stone steps, fluted corner pilasters &
       red opus signinum dado.
     - BOTH North (cx=+19.3, cz=-9.0, R=2.9m) AND South (cx=+19.3, cz=+9.0, R=2.9m)
       semicircular domed plunge apses ("5'6" DEEP") with curved stone plunge seats,
       red waterproof plaster interiors & smooth pale-plaster exterior half-domes.
     - Towering perpendicular exposed pale-plaster N-S barrel vault (spring Y=7.4, r=5.1,
       terracotta ridge spine & giant mullioned Diocletian windows on BOTH N & S gables).
     - Exact portals: West (X=+14.0, Z=-2.0..+2.0, H=4.6) to Great Bath; East (X=+24.6)
       to Room F (Z=-4.0..-1.8, H=3.2) & Room E (Z=+3.0..+5.2, H=3.2).
  2. NE Twin Domed Hot Plunges & East Praefurnium Furnace (X: +24.6..+36.4, Z: -11.4..-6.4):
     - West hot plunge (cx=+27.0, cz=-8.6, R=1.75m, depth 1.0m) & East hot plunge
       (cx=+34.0, cz=-8.6, R=1.75m, depth 1.0m), each crowned by a smooth pale-plaster
       hemispherical dome on a masonry podium, flanking the arched brick East Furnace
       (X=+29.4..+31.6) with a terracotta-tiled fuel porch projecting North.
  3. Room F — Women's East Caldarium (X: +24.6..+36.4, Z: -6.4..+0.6):
     - Dense 3D terracotta wall tubuli box-flues, red opus signinum dado, heated marble
       sweating benches, East heated wall niche & labrum basin, arched North plunge openings
       (X=+26.2..+27.8 & +33.2..+34.8), South portal (X=+29.2..+31.6) to Room E.
     - Exposed pale-plaster E-W barrel vault (spring Y=5.4, r=3.2, paired parallel with
       Room E's E-W vault, terracotta ridge spine & East Diocletian thermal window).
  4. Room E — Women's East Tepidarium & Massage Hall (X: +24.6..+36.4, Z: +0.6..+7.6):
     - Inlaid Aquae Sulis Hippocamp Sea-Horse Mosaic (MAT_HIPPOCAMP, clean 0..1 UVs,
       X: +28.2..+32.8, Z: +2.2..+6.0, Y=0.015) framed by two-tone beveled stone bezel.
     - Sculpted marble massage couches, Roman bathers' stone armchairs, Campanian oil &
       perfume shelves along the East wall (X=+34.4..+36.1), South portal (X=+29.2..+31.6).
     - Matching exposed pale-plaster E-W barrel vault (spring Y=5.4, r=3.3, terracotta
       ridge spine & East Diocletian window).
  5. Room D — Women's East Apodyterium & Cistern (X: +24.6..+36.4, Z: +7.6..+13.6):
     - Carved cedar wooden apodyterium cubby niches, stone vanity benches, SW rectangular
       water cistern (X: +25.0..+27.5, Z: +8.2..+10.2), staff stair door (X=+25.4..+27.0,
       Z=+12.8..+13.6), pitched 3D imbrex terracotta-tiled roof.
  6. SE Vaulted Reception / Changing Hall (X: +28.4..+36.4, Z: +13.6..+22.4) & West Porch:
     - Far-SE exposed pale-plaster N-S barrel vault (spring Y=5.2, r=3.8, terracotta ridge
       spine & mullioned Diocletian windows), North portal (X=+31.2..+33.6) to Room D,
       West portal (Z=+14.6..+17.0) to terracotta-roofed colonnaded West Porch
       (X: +25.0..+28.4, Z: +13.6..+17.4, clear doorway Z=+14.6..+17.0) connecting to the
       East end of the South Outdoor Roman Gym.

Run standalone:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/aquae_sulis_v2/build_east_baths.py
"""

import math
import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS_DIR = os.path.dirname(_THIS_DIR)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import bmesh
import bpy

from aquae_sulis_v2.spec import (
    DOORWAYS,
    E_APOD_Z0,
    E_APOD_Z1,
    E_CALD_Z0,
    E_CALD_Z1,
    E_NORTH_Z0,
    E_NORTH_Z1,
    E_SE_HALL_X0,
    E_SE_HALL_X1,
    E_SE_HALL_Z0,
    E_SE_HALL_Z1,
    E_SUITE_X0,
    E_SUITE_X1,
    E_TEP_Z0,
    E_TEP_Z1,
    LUCAS_APSE_CX,
    LUCAS_APSE_R,
    LUCAS_POOL,
    LUCAS_X0,
    LUCAS_X1,
    LUCAS_Z0,
    LUCAS_Z1,
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_HIPPOCAMP,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_SOOT_BRICK,
    MAT_VAULT,
    MAT_VAULT_PLASTER,
    MAT_WEATHERED,
    MAT_WOOD,
    add_tj_annular_ring,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_diocletian_end_gable,
    add_tj_exposed_barrel_vault,
    add_tj_exposed_half_dome_apse,
    add_tj_fluted_column,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_quad_prism,
    add_tj_tiled_roof_slope,
    add_tj_wall_niche,
    add_tj_wall_with_openings,
    export_objects_glb,
    finalize_wing_v2,
    merge_bm,
    merge_bm_multimat,
    reset_scene,
    tj,
)


# ==============================================================================
# CLASSICAL & ARCHAEOLOGICAL ARCHITECTURAL HELPERS
# ==============================================================================

def _add_engaged_pilaster(bm, x, z, y0, y1, face_dir, half_w=0.25, depth=0.16, flutes=4):
    """Sculpted Roman engaged fluted pilaster with molded Attic base, flute ribs & Corinthian capital."""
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

    h = y1 - y0
    base_top = min(y0 + 0.56, y0 + h * 0.14)
    cap_bot = max(base_top + 0.25, y1 - 0.46)
    pbox(-half_w - 0.06, half_w + 0.06, y0, y0 + 0.22, -0.04, depth + 0.05, MAT_WEATHERED)
    pbox(-half_w - 0.03, half_w + 0.03, y0 + 0.22, base_top, -0.04, depth + 0.02, MAT_WEATHERED)
    pbox(-half_w, half_w, base_top, cap_bot, -0.04, depth - 0.034, MAT_LIMESTONE)
    if flutes >= 2:
        n_ribs = flutes + 1
        rib_hw = (2.0 * half_w) / (n_ribs * 3.1)
        for i in range(n_ribs):
            u = -half_w + rib_hw + (2.0 * half_w - 2.0 * rib_hw) * (i / (n_ribs - 1))
            pbox(u - rib_hw, u + rib_hw, base_top + 0.04, cap_bot - 0.04, depth - 0.036, depth + 0.004, MAT_LIMESTONE)
    pbox(-half_w - 0.02, half_w + 0.02, cap_bot, cap_bot + 0.08, -0.04, depth + 0.02, MAT_FRIEZE)
    pbox(-half_w - 0.05, half_w + 0.05, cap_bot + 0.08, y1 - 0.14, -0.04, depth + 0.06, MAT_FRIEZE)
    for sgn_v in (-1.0, 1.0):
        vu = sgn_v * (half_w + 0.03)
        pbox(vu - 0.055, vu + 0.055, y1 - 0.26, y1 - 0.12, depth + 0.01, depth + 0.095, MAT_FRIEZE)
    pbox(-half_w - 0.09, half_w + 0.09, y1 - 0.14, y1, -0.04, depth + 0.11, MAT_FRIEZE)


def _add_dado_strip(bm, axis, wall_face, c0, c1, face_dir, y0=0.0, h=1.22, mat_dado=MAT_OPUS_RED):
    """Adds waterproof red opus signinum dado panel + projecting carved frieze chair rail along an interior wall face."""
    if c1 - c0 < 0.05:
        return
    t = 0.055
    rt = 0.095
    if axis == "x":
        z0 = wall_face if face_dir > 0 else wall_face - t
        z1 = wall_face + t if face_dir > 0 else wall_face
        rz0 = wall_face if face_dir > 0 else wall_face - rt
        rz1 = wall_face + rt if face_dir > 0 else wall_face
        add_tj_box(bm, c0, c1, y0, y0 + h, z0, z1, mat_dado)
        add_tj_box(bm, c0, c1, y0 + h, y0 + h + 0.13, rz0, rz1, MAT_FRIEZE)
    else:
        x0 = wall_face if face_dir > 0 else wall_face - t
        x1 = wall_face + t if face_dir > 0 else wall_face
        rx0 = wall_face if face_dir > 0 else wall_face - rt
        rx1 = wall_face + rt if face_dir > 0 else wall_face
        add_tj_box(bm, x0, x1, y0, y0 + h, c0, c1, mat_dado)
        add_tj_box(bm, rx0, rx1, y0 + h, y0 + h + 0.13, c0, c1, MAT_FRIEZE)


def _add_watertight_exposed_dome(
    dst,
    cx: float,
    cz: float,
    inner_r: float,
    y_spring: float,
    thickness: float = 0.37,
    segs: int = 24,
    rings: int = 10,
    ext_mat=MAT_VAULT_PLASTER,
    int_mat=MAT_OPUS_RED,
):
    """
    Strictly watertight & 2-manifold closed 360-deg hemispherical Roman dome:
      - Smooth pale-plaster concrete exterior shell (MAT_VAULT_PLASTER)
      - Warm red opus signinum / coffered interior shell
      - Clean polar crown cap (zero non-manifold edges, zero open edges!)
      - Molded limestone base cornice ring at springing line
    """
    r_in = inner_r
    r_out = inner_r + thickness
    phi_max = math.pi * 0.5 - 0.045

    bm = bmesh.new()
    in_rings, out_rings = [], []
    for r_i in range(rings + 1):
        phi = phi_max * r_i / rings
        cp, sp = math.cos(phi), math.sin(phi)
        ir, or_ = [], []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            ir.append(bm.verts.new(tj(cx + r_in * cp * ca, y_spring + r_in * sp, cz + r_in * cp * sa)))
            or_.append(bm.verts.new(tj(cx + r_out * cp * ca, y_spring + r_out * sp, cz + r_out * cp * sa)))
        in_rings.append(ir)
        out_rings.append(or_)

    for r_i in range(rings):
        for s in range(segs):
            ns = (s + 1) % segs
            fo = bm.faces.new((out_rings[r_i][s], out_rings[r_i][ns], out_rings[r_i + 1][ns], out_rings[r_i + 1][s]))
            fo.material_index = ext_mat
            fi = bm.faces.new((in_rings[r_i][s], in_rings[r_i + 1][s], in_rings[r_i + 1][ns], in_rings[r_i][ns]))
            fi.material_index = int_mat

    # Bottom springing ring closure (strictly 2 faces per edge)
    for s in range(segs):
        ns = (s + 1) % segs
        fb = bm.faces.new((in_rings[0][s], in_rings[0][ns], out_rings[0][ns], out_rings[0][s]))
        fb.material_index = MAT_LIMESTONE

    # Smooth apex crown caps (no duplicate rim strip -> 0 non-manifold edges!)
    pole_out = bm.verts.new(tj(cx, y_spring + r_out, cz))
    pole_in = bm.verts.new(tj(cx, y_spring + r_in, cz))
    for s in range(segs):
        ns = (s + 1) % segs
        fco = bm.faces.new((out_rings[rings][s], out_rings[rings][ns], pole_out))
        fco.material_index = ext_mat
        fci = bm.faces.new((in_rings[rings][ns], in_rings[rings][s], pole_in))
        fci.material_index = int_mat

    merge_bm_multimat(dst, bm)

    # Molded exterior stone base ring cornice at dome springing
    add_tj_annular_ring(
        dst, cx, cz, y_spring - 0.16, y_spring + 0.08,
        r_out - 0.04, r_out + 0.12, segs=segs, mat_idx=MAT_FRIEZE,
    )


def _add_roman_bathers_armchair(bm, cx, cz, facing="+z"):
    """
    Sculpted Roman carved Bath-stone bathers' armchair (cathedra) centered at (cx, cz),
    supporting facing in ('+z', '-z', '+x', '-x').
    """
    if facing == "+z":
        fx, fz, tx, tz = 0.0, 1.0, 1.0, 0.0
    elif facing == "-z":
        fx, fz, tx, tz = 0.0, -1.0, -1.0, 0.0
    elif facing == "+x":
        fx, fz, tx, tz = 1.0, 0.0, 0.0, -1.0
    else:
        fx, fz, tx, tz = -1.0, 0.0, 0.0, 1.0

    def cbox(u0, u1, y0, y1, f0, f1, mat_i, bevel=0.0):
        x0 = cx + tx * u0 + fx * f0
        x1 = cx + tx * u1 + fx * f1
        z0 = cz + tz * u0 + fz * f0
        z1 = cz + tz * u1 + fz * f1
        add_tj_box(bm, min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), mat_i, bevel=bevel)

    # Base plinth
    cbox(-0.48, 0.48, 0.0, 0.10, -0.44, 0.36, MAT_WEATHERED)
    # Side legs + front paw feet + recessed front apron
    for sgn in (-1.0, 1.0):
        u_a, u_b = sgn * 0.32, sgn * 0.46
        cbox(min(u_a, u_b), max(u_a, u_b), 0.10, 0.42, -0.38, 0.32, MAT_LIMESTONE)
        cbox(min(u_a, u_b) - 0.015, max(u_a, u_b) + 0.015, 0.08, 0.22, 0.24, 0.38, MAT_FRIEZE, bevel=0.012)
    cbox(-0.32, 0.32, 0.16, 0.40, -0.34, 0.26, MAT_WEATHERED)
    cbox(-0.24, 0.24, 0.22, 0.35, 0.25, 0.29, MAT_FRIEZE)
    # Beveled stone seat slab
    cbox(-0.48, 0.48, 0.40, 0.48, -0.42, 0.36, MAT_LIMESTONE, bevel=0.012)
    # Sculpted armrests
    for sgn in (-1.0, 1.0):
        u_a, u_b = sgn * 0.33, sgn * 0.48
        ulo, uhi = min(u_a, u_b), max(u_a, u_b)
        cbox(ulo + 0.01, uhi - 0.01, 0.48, 0.74, -0.38, 0.24, MAT_LIMESTONE)
        cbox(ulo - 0.01, uhi + 0.01, 0.73, 0.81, -0.40, 0.28, MAT_FRIEZE, bevel=0.010)
    # Curved/stepped backrest + corner finials
    cbox(-0.46, 0.46, 0.48, 1.02, -0.45, -0.33, MAT_LIMESTONE)
    cbox(-0.38, 0.38, 0.56, 0.94, -0.335, -0.31, MAT_FRIEZE)
    cbox(-0.50, 0.50, 1.00, 1.10, -0.47, -0.31, MAT_FRIEZE, bevel=0.012)
    cbox(-0.28, 0.28, 1.10, 1.20, -0.46, -0.32, MAT_FRIEZE, bevel=0.010)
    for sgn in (-1.0, 1.0):
        fx_fin = cx + tx * (sgn * 0.42) + fx * (-0.39)
        fz_fin = cz + tz * (sgn * 0.42) + fz * (-0.39)
        add_tj_lathe(
            bm, fx_fin, fz_fin,
            [(0.055, 1.10), (0.038, 1.15), (0.06, 1.21), (0.01, 1.27)],
            segs=10, mat_idx=MAT_FRIEZE,
        )


def _add_massage_couch(bm, cx, cz, length=1.96, width=0.86, axis="x"):
    """Sculpted Roman marble massage couch (lectus) with carved legs, molded bed slab & curved head bolster."""
    hl = length * 0.5
    hw = width * 0.5

    def mbox(u0, u1, y0, y1, v0, v1, mat_i, bevel=0.0):
        if axis == "x":
            add_tj_box(bm, cx + u0, cx + u1, y0, y1, cz + v0, cz + v1, mat_i, bevel=bevel)
        else:
            add_tj_box(bm, cx + v0, cx + v1, y0, y1, cz + u0, cz + u1, mat_i, bevel=bevel)

    # Molded floor plinth & 4 carved Roman scroll/turned legs
    for su in (-1.0, 1.0):
        u_leg = su * (hl - 0.18)
        mbox(u_leg - 0.11, u_leg + 0.11, 0.0, 0.10, -hw + 0.04, hw - 0.04, MAT_WEATHERED)
        mbox(u_leg - 0.08, u_leg + 0.08, 0.10, 0.56, -hw + 0.07, hw - 0.07, MAT_LIMESTONE)
        mbox(u_leg - 0.10, u_leg + 0.10, 0.50, 0.60, -hw + 0.05, hw - 0.05, MAT_FRIEZE)
    # Recessed under-apron with carved rosette boss
    mbox(-hl + 0.24, hl - 0.24, 0.44, 0.60, -hw + 0.10, hw - 0.10, MAT_WEATHERED)
    # Broad beveled polished marble massage slab (top Y = 0.72)
    mbox(-hl, hl, 0.60, 0.72, -hw, hw, MAT_LIMESTONE, bevel=0.018)
    # Raised classical fulcrum headrest bolster at -u end + sculpted foot lip at +u end
    mbox(-hl - 0.02, -hl + 0.26, 0.72, 0.84, -hw + 0.02, hw - 0.02, MAT_FRIEZE, bevel=0.022)
    mbox(-hl - 0.04, -hl + 0.14, 0.82, 0.92, -hw + 0.04, hw - 0.04, MAT_FRIEZE, bevel=0.020)
    mbox(hl - 0.14, hl + 0.02, 0.72, 0.79, -hw + 0.03, hw - 0.03, MAT_FRIEZE, bevel=0.015)


def _add_stone_bench(bm, x0, x1, z0, z1, y0=0.0, seat_y=0.48, axis="x"):
    """Sculpted Bath-stone Roman bath bench with carved leg supports & beveled top slab."""
    ax0, ax1 = min(x0, x1), max(x0, x1)
    az0, az1 = min(z0, z1), max(z0, z1)
    # Top beveled limestone seat slab
    add_tj_box(bm, ax0, ax1, seat_y - 0.09, seat_y, az0, az1, MAT_LIMESTONE, bevel=0.014)
    if axis == "x":
        span = ax1 - ax0
        n_legs = max(2, int(round(span / 1.15)) + 1)
        for i in range(n_legs):
            lx = ax0 + 0.18 + (span - 0.36) * (i / max(1, n_legs - 1))
            add_tj_box(bm, lx - 0.09, lx + 0.09, y0, y0 + 0.09, az0 + 0.03, az1 - 0.03, MAT_WEATHERED)
            add_tj_box(bm, lx - 0.065, lx + 0.065, y0 + 0.09, seat_y - 0.09, az0 + 0.06, az1 - 0.06, MAT_FRIEZE)
    else:
        span = az1 - az0
        n_legs = max(2, int(round(span / 1.15)) + 1)
        for i in range(n_legs):
            lz = az0 + 0.18 + (span - 0.36) * (i / max(1, n_legs - 1))
            add_tj_box(bm, ax0 + 0.03, ax1 - 0.03, y0, y0 + 0.09, lz - 0.09, lz + 0.09, MAT_WEATHERED)
            add_tj_box(bm, ax0 + 0.06, ax1 - 0.06, y0 + 0.09, seat_y - 0.09, lz - 0.065, lz + 0.065, MAT_FRIEZE)


def _add_tubuli_wall_panel(bm, axis, wall_face, c0, c1, face_dir, y0=1.42, y1=4.45, pitch=0.22):
    """
    Dense 3D Roman terracotta wall tubuli box-flue heating panel:
      - Recessed brick flue backing framed by stone/opus trim
      - Vertical 3D terracotta box-flue ducts (tubuli) with crisp shadow reveals
      - Horizontal bronze/iron T-clamp holdfast bars
    """
    span = c1 - c0
    if span < 0.40:
        return
    n_flues = max(2, int(span / pitch))
    step = span / n_flues
    fw = step * 0.72
    depth = 0.095
    frame_d = 0.115

    def tbox(u0, u1, ay0, ay1, d0, d1, mat_i):
        if axis == "x":
            z_a = wall_face + face_dir * d0
            z_b = wall_face + face_dir * d1
            add_tj_box(bm, u0, u1, ay0, ay1, min(z_a, z_b), max(z_a, z_b), mat_i)
        else:
            x_a = wall_face + face_dir * d0
            x_b = wall_face + face_dir * d1
            add_tj_box(bm, min(x_a, x_b), max(x_a, x_b), ay0, ay1, u0, u1, mat_i)

    # Recessed dark terracotta backing & perimeter stone frame
    tbox(c0, c1, y0, y1, 0.0, 0.03, MAT_SOOT_BRICK)
    tbox(c0 - 0.06, c1 + 0.06, y0 - 0.07, y0 + 0.02, 0.0, frame_d, MAT_FRIEZE)
    tbox(c0 - 0.06, c1 + 0.06, y1 - 0.02, y1 + 0.08, 0.0, frame_d, MAT_FRIEZE)
    tbox(c0 - 0.06, c0 + 0.02, y0, y1, 0.0, frame_d, MAT_LIMESTONE)
    tbox(c1 - 0.02, c1 + 0.06, y0, y1, 0.0, frame_d, MAT_LIMESTONE)

    # Dense vertical 3D terracotta tubuli box-flue columns
    for i in range(n_flues):
        um = c0 + (i + 0.5) * step
        mat_f = MAT_ROOF_TILE if (i % 2 == 0) else MAT_SOOT_BRICK
        tbox(um - fw * 0.5, um + fw * 0.5, y0 + 0.02, y1 - 0.02, 0.02, depth, mat_f)

    # Horizontal bronze cramp bands clamping the box-flues to the masonry wall
    for yf in (y0 + (y1 - y0) * 0.33, y0 + (y1 - y0) * 0.67):
        tbox(c0 + 0.02, c1 - 0.02, yf - 0.025, yf + 0.025, depth - 0.01, depth + 0.022, MAT_BRONZE)


def _add_apodyterium_cubby_rack(bm, axis, wall_face, c0, c1, face_dir, y0=0.95, y1=2.55, cols=5, rows=3, depth=0.46):
    """Carved Roman cedar-wood apodyterium changing cubby locker rack mounted cleanly against a wall."""
    span = c1 - c0
    h = y1 - y0
    bt = 0.055

    def rbox(u0, u1, ay0, ay1, d0, d1, mat_i, bevel=0.0):
        if axis == "x":
            za = wall_face + face_dir * d0
            zb = wall_face + face_dir * d1
            add_tj_box(bm, u0, u1, ay0, ay1, min(za, zb), max(za, zb), mat_i, bevel=bevel)
        else:
            xa = wall_face + face_dir * d0
            xb = wall_face + face_dir * d1
            add_tj_box(bm, min(xa, xb), max(xa, xb), ay0, ay1, u0, u1, mat_i, bevel=bevel)

    # Cedar backing board
    rbox(c0, c1, y0, y1, 0.0, 0.045, MAT_WOOD)
    # Stone corbel support brackets underneath the bottom shelf
    for i in range(cols + 1):
        u = c0 + span * (i / cols)
        rbox(u - 0.045, u + 0.045, y0 - 0.18, y0, 0.0, depth * 0.78, MAT_FRIEZE)
    # Horizontal cedar shelves
    for r in range(rows + 1):
        yr = y0 + h * (r / rows)
        rbox(c0 - 0.02, c1 + 0.02, yr - bt * 0.5, yr + bt * 0.5, 0.02, depth, MAT_WOOD, bevel=0.008)
    # Vertical cedar cubby dividers
    for c in range(cols + 1):
        uc = c0 + span * (c / cols)
        rbox(uc - bt * 0.5, uc + bt * 0.5, y0, y1, 0.02, depth - 0.01, MAT_WOOD)
    # Carved top wooden cornice crown molding + bronze name-plate pegs
    rbox(c0 - 0.07, c1 + 0.07, y1 + bt * 0.5, y1 + 0.14, 0.0, depth + 0.06, MAT_WOOD, bevel=0.012)
    for c in range(cols):
        um = c0 + span * ((c + 0.5) / cols)
        rbox(um - 0.06, um + 0.06, y1 + 0.04, y1 + 0.10, depth + 0.05, depth + 0.075, MAT_BRONZE)


def _add_campanian_perfume_shelves(bm, wall_x, z0, z1):
    """
    Ornate Campanian fragrant oil & perfume apothecary cabinet along the East wall of Room E,
    complete with marble counter ledge, carved pilasters, cedar shelves & turned unguentarium flasks!
    """
    zc = 0.5 * (z0 + z1)
    # Lower carved limestone apothecary counter (X: wall_x - 0.72 .. wall_x, Y: 0..0.92)
    add_tj_box(bm, wall_x - 0.68, wall_x, 0.0, 0.12, z0 - 0.06, z1 + 0.06, MAT_WEATHERED)
    add_tj_box(bm, wall_x - 0.62, wall_x, 0.12, 0.84, z0, z1, MAT_LIMESTONE)
    add_tj_box(bm, wall_x - 0.74, wall_x, 0.84, 0.94, z0 - 0.08, z1 + 0.08, MAT_FRIEZE, bevel=0.015)

    # Upper arched display framing & cedar wood shelves (Y: 0.94..2.90)
    add_tj_box(bm, wall_x - 0.06, wall_x, 0.94, 2.86, z0 + 0.06, z1 - 0.06, MAT_OPUS_RED)
    for sz in (z0 + 0.08, zc - 0.65, zc + 0.65, z1 - 0.08):
        add_tj_box(bm, wall_x - 0.50, wall_x, 0.94, 2.86, sz - 0.08, sz + 0.08, MAT_LIMESTONE)
        add_tj_box(bm, wall_x - 0.54, wall_x - 0.46, 2.74, 2.86, sz - 0.11, sz + 0.11, MAT_FRIEZE)
    # Top classical cornice pediment bar
    add_tj_box(bm, wall_x - 0.58, wall_x, 2.86, 3.04, z0 - 0.10, z1 + 0.10, MAT_FRIEZE, bevel=0.014)

    # Cedar shelves + turned bronze/gold/terracotta Campanian perfume flasks & oil amphoriskoi!
    shelf_ys = (1.42, 1.90, 2.38)
    for sy in shelf_ys:
        add_tj_box(bm, wall_x - 0.44, wall_x - 0.04, sy - 0.045, sy, z0 + 0.10, z1 - 0.10, MAT_WOOD)
    flask_ys = (0.94,) + shelf_ys
    flask_mats = (MAT_BRONZE, MAT_GOLD, MAT_ROOF_TILE, MAT_BRONZE, MAT_GOLD)
    for r_i, fy in enumerate(flask_ys):
        for bay_z0, bay_z1 in [(z0 + 0.24, zc - 0.78), (zc - 0.52, zc + 0.52), (zc + 0.78, z1 - 0.24)]:
            n_f = 3 if (bay_z1 - bay_z0) > 0.85 else 2
            for k in range(n_f):
                fz = bay_z0 + (bay_z1 - bay_z0) * ((k + 0.5) / n_f)
                fx = wall_x - 0.26 - (0.14 if r_i == 0 else 0.0)
                sc = 1.15 if (k % 2 == 0) else 0.92
                fmat = flask_mats[(r_i * 3 + k) % len(flask_mats)]
                profile = [
                    (0.055 * sc, fy),
                    (0.042 * sc, fy + 0.04 * sc),
                    (0.095 * sc, fy + 0.14 * sc),
                    (0.088 * sc, fy + 0.22 * sc),
                    (0.028 * sc, fy + 0.29 * sc),
                    (0.032 * sc, fy + 0.34 * sc),
                    (0.050 * sc, fy + 0.37 * sc),
                ]
                add_tj_lathe(bm, fx, fz, profile, segs=10, mat_idx=fmat)

    # Freestanding marble unguentarium mixing table at X = 34.4, centered on Room E (Z = zc)
    tx = 34.45
    add_tj_box(bm, tx - 0.34, tx + 0.34, 0.0, 0.10, zc - 0.78, zc + 0.78, MAT_WEATHERED)
    for sz in (zc - 0.58, zc + 0.58):
        add_tj_box(bm, tx - 0.24, tx + 0.24, 0.10, 0.78, sz - 0.09, sz + 0.09, MAT_LIMESTONE)
    add_tj_box(bm, tx - 0.40, tx + 0.40, 0.78, 0.88, zc - 0.86, zc + 0.86, MAT_FRIEZE, bevel=0.016)
    # Bronze oil ewer + shallow alabaster bowl on the mixing table
    add_tj_lathe(
        bm, tx, zc - 0.34,
        [(0.08, 0.88), (0.06, 0.94), (0.13, 1.08), (0.05, 1.24), (0.09, 1.32)],
        segs=12, mat_idx=MAT_BRONZE,
    )
    add_tj_lathe(
        bm, tx, zc + 0.32,
        [(0.11, 0.88), (0.20, 0.96), (0.22, 1.03), (0.18, 1.04)],
        segs=12, mat_idx=MAT_GOLD,
    )


def _ray_box_hit(cx, cz, dx, dz, x0, x1, z0, z1):
    """Returns point where ray (cx, cz) + t*(dx, dz) (t > 0) exits rectangle [x0..x1] x [z0..z1]."""
    ts = []
    if dx > 1e-7:
        ts.append((x1 - cx) / dx)
    elif dx < -1e-7:
        ts.append((x0 - cx) / dx)
    if dz > 1e-7:
        ts.append((z1 - cz) / dz)
    elif dz < -1e-7:
        ts.append((z0 - cz) / dz)
    t = min(v for v in ts if v > 0.0)
    return (cx + dx * t, cz + dz * t)


def _add_domed_hot_plunge_podium(
    bm,
    cx: float,
    cz: float,
    x_min: float,
    x_max: float,
    z_min: float,
    z_max: float,
    inner_r: float = 1.75,
    plunge_depth: float = 1.00,
    podium_h: float = 3.60,
    door_x0: float = 0.0,
    door_x1: float = 0.0,
):
    """
    Builds one NE square stone hot-plunge podium containing a circular recessed hot plunge bath
    (depth = 1.0m, curved immersion seat, entry steps, red opus signinum basin walls), an arched
    South opening into Room F, and a smooth pale-plaster hemispherical dome crowning the podium!
    """
    y_bot = -plunge_depth

    # 1. Watertight floor slab beneath entire podium & circular basin
    add_tj_box(bm, x_min, x_max, y_bot - 0.30, y_bot, z_min, z_max, MAT_LEAD)

    # 2. Exact angular partition around (cx, cz) including the 4 rectangle corners & South door jamb rays
    base_angles = [2.0 * math.pi * i / 24 for i in range(24)]
    corner_angles = [
        math.atan2(zc - cz, xc - cx) % (2.0 * math.pi)
        for (xc, zc) in [(x_max, z_max), (x_min, z_max), (x_min, z_min), (x_max, z_min)]
    ]
    door_ang0 = math.atan2(z_max - cz, door_x1 - cx) % (2.0 * math.pi)  # right/East jamb (~pi/2 - da)
    door_ang1 = math.atan2(z_max - cz, door_x0 - cx) % (2.0 * math.pi)  # left/West jamb (~pi/2 + da)
    all_raw = sorted(base_angles + corner_angles + [door_ang0, door_ang1])
    angles = []
    for a in all_raw:
        if not angles or abs(a - angles[-1]) > 0.015:
            angles.append(a)
    if len(angles) > 1 and (2.0 * math.pi - angles[-1] + angles[0]) < 0.015:
        angles.pop()

    n = len(angles)
    for i in range(n):
        a0 = angles[i]
        a1 = angles[(i + 1) % n]
        if a1 < a0:
            a1 += 2.0 * math.pi
        amid = 0.5 * (a0 + a1)
        in_door = (door_ang0 + 0.004) <= amid <= (door_ang1 - 0.004)

        p_in0 = (cx + inner_r * math.cos(a0), cz + inner_r * math.sin(a0))
        p_in1 = (cx + inner_r * math.cos(a1), cz + inner_r * math.sin(a1))
        p_out0 = _ray_box_hit(cx, cz, math.cos(a0), math.sin(a0), x_min, x_max, z_min, z_max)
        p_out1 = _ray_box_hit(cx, cz, math.cos(a1), math.sin(a1), x_min, x_max, z_min, z_max)
        quad = [p_in0, p_out0, p_out1, p_in1]

        if in_door:
            # Threshold step curb below floor (Y: y_bot..0.0) & lintel spandrel above arch (Y: 3.16..podium_h)
            add_tj_quad_prism(bm, quad, y_bot, 0.0, MAT_WEATHERED)
            add_tj_quad_prism(bm, quad, 3.16, podium_h, MAT_LIMESTONE)
        else:
            # Full-height solid podium masonry wedge (waterproof lower band + limestone upper block)
            add_tj_quad_prism(bm, quad, y_bot, 0.25, MAT_WEATHERED)
            add_tj_quad_prism(bm, quad, 0.25, podium_h, MAT_LIMESTONE)

    # 3. Red waterproof opus signinum curved interior lining around the solid circular drum arc
    #    (from door_ang1 wrapping around North back to door_ang0 + 2*pi)
    add_tj_annular_ring(
        bm, cx, cz, y_bot, podium_h - 0.04,
        inner_r - 0.04, inner_r + 0.02, segs=20,
        a0=door_ang1, a1=door_ang0 + 2.0 * math.pi, mat_idx=MAT_OPUS_RED,
    )

    # 4. Curved underwater Bath-stone immersion seat along the circular basin arc (top Y = -0.52)
    seat_a0 = door_ang1 + 0.10
    seat_a1 = door_ang0 + 2.0 * math.pi - 0.10
    add_tj_annular_ring(
        bm, cx, cz, y_bot, -0.60,
        inner_r - 0.44, inner_r - 0.03, segs=18, a0=seat_a0, a1=seat_a1, mat_idx=MAT_WEATHERED,
    )
    add_tj_annular_ring(
        bm, cx, cz, -0.60, -0.50,
        inner_r - 0.48, inner_r - 0.02, segs=18, a0=seat_a0, a1=seat_a1, mat_idx=MAT_LIMESTONE,
    )

    # 5. Three Bath-stone entry steps descending Northward inside the South arched doorway
    for s in range(3):
        sy = -(s + 1) * (plunge_depth / 3.8)
        sz0 = cz + inner_r - 0.04 - (s + 1) * 0.28
        sz1 = cz + inner_r - 0.04 - s * 0.28
        add_tj_box(bm, door_x0 + 0.04, door_x1 - 0.04, y_bot, sy - 0.04, sz0, sz1, MAT_WEATHERED)
        add_tj_box(bm, door_x0 + 0.02, door_x1 - 0.02, sy - 0.04, sy, sz0 - 0.015, sz1 + 0.01, MAT_LIMESTONE, bevel=0.01)

    # 6. Arched South portal framing opening cleanly into Room F (Z = z_max)
    add_tj_arch_bay(
        bm, 0.5 * (door_x0 + door_x1), z_max + 0.04, "x",
        span_clear=(door_x1 - door_x0), thickness=0.52,
        spring_y=2.35, top_y=podium_h, segs=9,
        mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=True, arch_depth=0.26,
    )

    # 7. Exterior molded stone podium eaves cornice on North & exposed sides
    add_tj_molded_cornice(bm, "x", z_min, x_min, x_max, podium_h - 0.34, 0.36, proj_dir=-1, depth=0.22, with_dentils=False)
    if x_max > 35.0:
        add_tj_molded_cornice(bm, "z", x_max, z_min, z_max, podium_h - 0.34, 0.36, proj_dir=+1, depth=0.22, with_dentils=False)

    # 8. Smooth pale-plaster hemispherical dome crowning the hot plunge!
    _add_watertight_exposed_dome(
        bm, cx=cx, cz=cz, inner_r=inner_r, y_spring=podium_h,
        thickness=0.37, segs=24, rings=10,
        ext_mat=MAT_VAULT_PLASTER, int_mat=MAT_OPUS_RED,
    )


def _add_lucas_domed_plunge_apse(bm, cx: float, cz: float, inner_r: float, dir_angle: float, plunge_depth: float = 1.35):
    """
    Builds one of the two iconic Lucas Bath semicircular domed plunge apses ("5'6" DEEP"):
      - Semicircular drum & smooth pale-plaster exterior half-dome via spec.add_tj_exposed_half_dome_apse
      - Deep lead/red-lined plunge basin floor, curved Bath-stone plunge seats, descending central steps,
        and authentic exterior shuttered ventilation louver slot!
    """
    y_spring = 3.85
    wall_t = 0.52
    add_tj_exposed_half_dome_apse(
        bm,
        cx=cx, cz=cz, inner_r=inner_r,
        y_floor=0.0, y_spring=y_spring,
        dir_angle=dir_angle, wall_t=wall_t,
        ext_mat=MAT_VAULT_PLASTER, int_mat=MAT_OPUS_RED,
        segs=20, rings=10, plunge_depth=plunge_depth,
    )

    sgn = -1.0 if dir_angle < 0.0 else 1.0  # -1 = projects North (-Z), +1 = projects South (+Z)
    ang0 = dir_angle - math.pi * 0.5
    ang1 = dir_angle + math.pi * 0.5

    # Watertight semicircular plunge basin floor slab
    pts = [(cx, cz)]
    for i in range(21):
        a = ang0 + (ang1 - ang0) * (i / 20.0)
        pts.append((cx + (inner_r + wall_t) * math.cos(a), cz + (inner_r + wall_t) * math.sin(a)))
    add_tj_quad_prism(bm, pts, -plunge_depth - 0.30, -plunge_depth, MAT_LEAD)

    # Interior molded frieze ring at half-dome springing (Y = y_spring)
    add_tj_annular_ring(
        bm, cx, cz, y_spring - 0.16, y_spring + 0.04,
        inner_r - 0.12, inner_r + 0.04, segs=18, a0=ang0, a1=ang1, mat_idx=MAT_FRIEZE,
    )

    # Curved Bath-stone underwater plunge bench running continuously around the apse curve
    b_a0, b_a1 = ang0 + 0.10, ang1 - 0.10
    add_tj_annular_ring(
        bm, cx, cz, -plunge_depth, -0.78,
        inner_r - 0.52, inner_r - 0.01, segs=18, a0=b_a0, a1=b_a1, mat_idx=MAT_WEATHERED,
    )
    add_tj_annular_ring(
        bm, cx, cz, -0.78, -0.66,
        inner_r - 0.56, inner_r - 0.01, segs=18, a0=b_a0, a1=b_a1, mat_idx=MAT_LIMESTONE,
    )

    # Plunge entry curb flanking wide central Bath-stone immersion steps at the chord Z = cz
    for sx0, sx1 in [(cx - inner_r, cx - 1.25), (cx + 1.25, cx + inner_r)]:
        z_a, z_b = min(cz - 0.24, cz + 0.24), max(cz - 0.24, cz + 0.24)
        add_tj_box(bm, sx0, sx1, -plunge_depth, 0.06, z_a, z_b, MAT_WEATHERED)
        add_tj_box(bm, sx0 - 0.02, sx1 + 0.02, 0.06, 0.15, z_a - 0.02, z_b + 0.02, MAT_LIMESTONE, bevel=0.015)

    # Four descending central immersion steps into the 5'6"-deep apse plunge
    for s in range(4):
        sy = -(s + 1) * (plunge_depth / 4.6)
        za = cz + sgn * (0.14 + s * 0.30)
        zb = cz + sgn * (0.14 + (s + 1) * 0.30)
        zlo, zhi = min(za, zb), max(za, zb)
        add_tj_box(bm, cx - 1.26, cx + 1.26, -plunge_depth, sy - 0.04, zlo, zhi, MAT_WEATHERED)
        add_tj_box(bm, cx - 1.28, cx + 1.28, sy - 0.04, sy, zlo - 0.015, zhi + 0.015, MAT_LIMESTONE, bevel=0.012)

    # Small recessed exterior ventilation louver frame on apex of apse drum (matches museum model!)
    lz = cz + sgn * (inner_r + wall_t + 0.01)
    z0_v, z1_v = min(lz, lz + sgn * 0.08), max(lz, lz + sgn * 0.08)
    add_tj_box(bm, cx - 0.34, cx + 0.34, 1.55, 2.08, z0_v, z1_v, MAT_FRIEZE)
    z0_i, z1_i = min(lz + sgn * 0.03, lz + sgn * 0.095), max(lz + sgn * 0.03, lz + sgn * 0.095)
    add_tj_box(bm, cx - 0.24, cx + 0.24, 1.64, 1.98, z0_i, z1_i, MAT_BRONZE)


def _add_gable_triangle(bm, axis, fixed_coord, thickness, s0, s1, y_base, y_apex, mat_idx=MAT_LIMESTONE):
    """Watertight triangular masonry gable tympanum wall closing the end of a pitched roof."""
    t2 = thickness * 0.5
    sm = 0.5 * (s0 + s1)
    bm_g = bmesh.new()
    if axis == "x":
        v0 = bm_g.verts.new(tj(s0, y_base, fixed_coord - t2))
        v1 = bm_g.verts.new(tj(s1, y_base, fixed_coord - t2))
        v2 = bm_g.verts.new(tj(sm, y_apex, fixed_coord - t2))
        w0 = bm_g.verts.new(tj(s0, y_base, fixed_coord + t2))
        w1 = bm_g.verts.new(tj(s1, y_base, fixed_coord + t2))
        w2 = bm_g.verts.new(tj(sm, y_apex, fixed_coord + t2))
    else:
        v0 = bm_g.verts.new(tj(fixed_coord - t2, y_base, s0))
        v1 = bm_g.verts.new(tj(fixed_coord - t2, y_base, s1))
        v2 = bm_g.verts.new(tj(fixed_coord - t2, y_apex, sm))
        w0 = bm_g.verts.new(tj(fixed_coord + t2, y_base, s0))
        w1 = bm_g.verts.new(tj(fixed_coord + t2, y_base, s1))
        w2 = bm_g.verts.new(tj(fixed_coord + t2, y_apex, sm))
    for poly in [
        (v0, v1, v2), (w1, w0, w2),
        (v0, w0, w1, v1), (v1, w1, w2, v2), (v2, w2, w0, v0),
    ]:
        bm_g.faces.new(poly)
    merge_bm(bm, bm_g, mat_idx)


def _add_lean_to_wedge(bm, fixed_z, thickness, x_low, x_high, y_base, y_low, y_high, mat_idx=MAT_LIMESTONE):
    """Watertight right-trapezoid/wedge masonry gable closing the N/S end of an E-W lean-to roof."""
    t2 = thickness * 0.5
    bm_w = bmesh.new()
    v0 = bm_w.verts.new(tj(x_low, y_base, fixed_z - t2))
    v1 = bm_w.verts.new(tj(x_high, y_base, fixed_z - t2))
    v2 = bm_w.verts.new(tj(x_high, y_high, fixed_z - t2))
    v3 = bm_w.verts.new(tj(x_low, y_low, fixed_z - t2))
    w0 = bm_w.verts.new(tj(x_low, y_base, fixed_z + t2))
    w1 = bm_w.verts.new(tj(x_high, y_base, fixed_z + t2))
    w2 = bm_w.verts.new(tj(x_high, y_high, fixed_z + t2))
    w3 = bm_w.verts.new(tj(x_low, y_low, fixed_z + t2))
    for poly in [
        (v0, v1, v2, v3), (w3, w2, w1, w0),
        (v0, w0, w1, v1), (v1, w1, w2, v2), (v2, w2, w3, v3), (v3, w3, w0, v0),
    ]:
        bm_w.faces.new(poly)
    merge_bm(bm, bm_w, mat_idx)


def _add_clean_diocletian_gable(
    dst,
    axis: str,
    end_coord: float,
    center_perp: float,
    spring_y: float,
    radius: float,
    mullions: int = 5,
):
    """
    Clean Roman semicircular Diocletian mullioned thermal window whose limestone mullions and
    curved corner spandrel stops strictly follow the circular vault intrados (ZERO corner tabs
    poking through the smooth exterior pale-plaster barrel vault!).
    """
    t = 0.34
    # Horizontal limestone window sill beam
    if axis == "x":
        add_tj_box(dst, end_coord - t * 0.55, end_coord + t * 0.55, spring_y - 0.14, spring_y + 0.22,
                   center_perp - radius - 0.04, center_perp + radius + 0.04, MAT_LIMESTONE)
    else:
        add_tj_box(dst, center_perp - radius - 0.04, center_perp + radius + 0.04, spring_y - 0.14, spring_y + 0.22,
                   end_coord - t * 0.55, end_coord + t * 0.55, MAT_LIMESTONE)

    # Vertical limestone mullions with top height safely bounded by outer edge so they tuck cleanly inside the vault!
    mw = max(0.14, min(0.22, radius * 0.052))
    r_tuck = radius + 0.08  # strictly inside inner_r + thickness (~0.48..0.52)
    for i in range(1, mullions + 1):
        frac = -1.0 + 2.0 * i / (mullions + 1)
        offset = frac * (radius * 0.86)
        max_abs = abs(offset) + mw
        if max_abs >= r_tuck - 0.05:
            continue
        h_top = math.sqrt(max(0.05, r_tuck * r_tuck - max_abs * max_abs))
        if h_top < 0.35:
            continue
        if axis == "x":
            add_tj_box(dst, end_coord - t * 0.45, end_coord + t * 0.45, spring_y + 0.20, spring_y + h_top,
                       center_perp + offset - mw, center_perp + offset + mw, MAT_LIMESTONE)
        else:
            add_tj_box(dst, center_perp + offset - mw, center_perp + offset + mw, spring_y + 0.20, spring_y + h_top,
                       end_coord - t * 0.45, end_coord + t * 0.45, MAT_LIMESTONE)

    # Curved circular-arc corner spandrel cheek stops (exact circular profile -> zero exterior poke-through!)
    r_arc = radius + 0.06
    for side in (-1.0, 1.0):
        ang_base = 0.0 if side > 0 else math.pi
        ang_stop = 0.46 if side > 0 else (math.pi - 0.46)
        p_in = center_perp + side * (r_arc * math.cos(0.46))
        bm_sp = bmesh.new()
        vf, vb = [], []
        # Bottom inner corner -> outer springing -> curved arc up to ang_stop
        pts_2d = [(p_in, spring_y)]
        for s in range(7):
            a = ang_base + (ang_stop - ang_base) * (s / 6.0)
            pts_2d.append((center_perp + r_arc * math.cos(a), spring_y + r_arc * math.sin(a)))
        for (p_v, y_v) in pts_2d:
            if axis == "x":
                vf.append(bm_sp.verts.new(tj(end_coord - t * 0.48, y_v, p_v)))
                vb.append(bm_sp.verts.new(tj(end_coord + t * 0.48, y_v, p_v)))
            else:
                vf.append(bm_sp.verts.new(tj(p_v, y_v, end_coord - t * 0.48)))
                vb.append(bm_sp.verts.new(tj(p_v, y_v, end_coord + t * 0.48)))
        n_p = len(pts_2d)
        bm_sp.faces.new(vf)
        bm_sp.faces.new(list(reversed(vb)))
        for k in range(n_p):
            nk = (k + 1) % n_p
            bm_sp.faces.new((vf[k], vf[nk], vb[nk], vb[k]))
        merge_bm(dst, bm_sp, MAT_VAULT_PLASTER)

    # Horizontal cast-bronze mid-transom bar framed cleanly inside the intrados
    trans_y = spring_y + radius * 0.42
    trans_half = math.sqrt(max(0.1, radius * radius - (radius * 0.42) ** 2)) - 0.04
    if axis == "x":
        add_tj_box(dst, end_coord - 0.05, end_coord + 0.05, trans_y - 0.045, trans_y + 0.045,
                   center_perp - trans_half, center_perp + trans_half, MAT_BRONZE)
    else:
        add_tj_box(dst, center_perp - trans_half, center_perp + trans_half, trans_y - 0.045, trans_y + 0.045,
                   end_coord - 0.05, end_coord + 0.05, MAT_BRONZE)


# ==============================================================================
# MAIN WING BUILDER: WOMEN'S EAST BATHS & LUCAS BATH HALL (AQUAE SULIS V2)
# ==============================================================================

def build_east_baths():
    """
    Constructs the complete 4th-century AD Women's East Bathing Suite & Lucas Bath Hall
    matching Knowles Plate I, the museum scale model, and aquae_sulis_v2/spec.py.
    """
    bm = bmesh.new()

    # Exact doorway shortcuts from spec.py Single Source of Truth
    dw_gb_lucas = DOORWAYS["gb_to_lucas"]
    dw_lucas_f = DOORWAYS["lucas_to_ecald"]
    dw_lucas_e = DOORWAYS["lucas_to_etep"]
    dw_f_e = DOORWAYS["ecald_to_etep"]
    dw_e_d = DOORWAYS["etep_to_eapod"]
    dw_d_se = DOORWAYS["eapod_to_sehall"]
    dw_gym_se = DOORWAYS["gym_to_sehall"]

    # ==========================================================================
    # 1. EAST / LUCAS BATH HALL (X: +14.0..+24.6, Z: -9.0..+9.0)
    # ==========================================================================
    px0, px1, pz0, pz1 = LUCAS_POOL  # (16.8, 21.8, -5.2, 5.2)
    curb_w = 0.24
    pool_y = -1.10
    lucas_h = 7.40

    # 1a. Disjoint Bath-flagstone ambulatory paving surrounding central pool (zero z-fighting!)
    add_tj_box(bm, LUCAS_X0, px0 - curb_w, -0.35, 0.0, LUCAS_Z0, LUCAS_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, px1 + curb_w, LUCAS_X1, -0.35, 0.0, LUCAS_Z0, LUCAS_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, px0 - curb_w, px1 + curb_w, -0.35, 0.0, LUCAS_Z0, pz0 - curb_w, MAT_FLAGSTONE)
    add_tj_box(bm, px0 - curb_w, px1 + curb_w, -0.35, 0.0, pz1 + curb_w, LUCAS_Z1, MAT_FLAGSTONE)

    # Perimeter stone drainage channels + bronze slotted grates (clear of portals!)
    for (gx, gz0, gz1) in [(14.72, -8.1, -2.5), (14.72, 2.5, 8.1), (24.04, -8.1, -4.4), (24.04, -1.4, 2.6), (24.04, 5.6, 8.1)]:
        add_tj_box(bm, gx - 0.08, gx + 0.08, -0.01, 0.016, gz0, gz1, MAT_WEATHERED)
        gm = 0.5 * (gz0 + gz1)
        add_tj_box(bm, gx - 0.055, gx + 0.055, 0.008, 0.022, gm - 0.34, gm + 0.34, MAT_LEAD)
        for k in range(5):
            kz = gm - 0.24 + k * 0.12
            add_tj_box(bm, gx - 0.06, gx + 0.06, 0.016, 0.028, kz - 0.015, kz + 0.015, MAT_BRONZE)

    # 1b. Central Rectangular Warm Thermal Pool (floor Y = -1.10, Mendip lead sheets & seams)
    add_tj_box(bm, px0 - 0.15, px1 + 0.15, pool_y - 0.30, pool_y, pz0 - 0.15, pz1 + 0.15, MAT_LEAD)
    for ix in range(1, 4):
        sx = px0 + 1.48 + (px1 - px0 - 1.56) * (ix / 4.0)
        add_tj_box(bm, sx - 0.022, sx + 0.022, pool_y - 0.005, pool_y + 0.024, pz0 + 0.06, pz1 - 0.06, MAT_LEAD)
    for iz in range(1, 7):
        sz = pz0 + (pz1 - pz0) * (iz / 7.0)
        add_tj_box(bm, px0 + 1.48, px1 - 0.06, pool_y - 0.005, pool_y + 0.024, sz - 0.022, sz + 0.022, MAT_LEAD)

    # Beveled limestone coping curb & waterproof red opus signinum basin wall lining
    for (cx0, cx1, cz0, cz1) in [
        (px0 - curb_w, px1 + curb_w, pz0 - curb_w, pz0),
        (px0 - curb_w, px1 + curb_w, pz1, pz1 + curb_w),
        (px0 - curb_w, px0, pz0, pz1),
        (px1, px1 + curb_w, pz0, pz1),
    ]:
        add_tj_box(bm, cx0, cx1, pool_y, 0.05, cz0, cz1, MAT_WEATHERED)
        add_tj_box(bm, cx0 - 0.015, cx1 + 0.015, 0.05, 0.135, cz0 - 0.015, cz1 + 0.015, MAT_LIMESTONE, bevel=0.015)

    # Waterproof red opus signinum inner pool lining along North, South, East walls
    add_tj_box(bm, px0, px1, pool_y, 0.02, pz0, pz0 + 0.045, MAT_OPUS_RED)
    add_tj_box(bm, px0, px1, pool_y, 0.02, pz1 - 0.045, pz1, MAT_OPUS_RED)
    add_tj_box(bm, px1 - 0.045, px1, pool_y, 0.02, pz0 + 0.045, pz1 - 0.045, MAT_OPUS_RED)

    # Continuous Bath-stone immersion steps along the ENTIRE West edge of the Lucas Pool!
    for s in range(4):
        sy = -(s + 1) * (abs(pool_y) / 4.8)
        sx0 = px0 + s * 0.36
        sx1 = px0 + (s + 1) * 0.36
        add_tj_box(bm, sx0, sx1, pool_y, sy - 0.042, pz0 + 0.045, pz1 - 0.045, MAT_WEATHERED)
        add_tj_box(bm, sx0 - 0.01, sx1 + 0.022, sy - 0.042, sy, pz0 + 0.045, pz1 - 0.045, MAT_LIMESTONE, bevel=0.012)
    # Corner carved step-end bollards at NW & SW corners of pool curb
    for sgn in (-1.0, 1.0):
        add_tj_box(bm, px0 - curb_w - 0.02, px0 + 0.12, 0.12, 0.38, sgn * (pz1 + 0.12) - 0.14, sgn * (pz1 + 0.12) + 0.14, MAT_FRIEZE, bevel=0.014)

    # Sculpted Classical Bronze Thermal Inflow Spout on East coping edge of Lucas Pool
    add_tj_box(bm, px1 + 0.02, px1 + 0.44, 0.0, 0.18, -0.52, 0.52, MAT_WEATHERED, bevel=0.012)
    add_tj_box(bm, px1 + 0.08, px1 + 0.40, 0.18, 0.90, -0.42, 0.42, MAT_LIMESTONE)
    add_tj_box(bm, px1 + 0.03, px1 + 0.09, 0.22, 0.82, -0.28, 0.28, MAT_OPUS_RED)
    add_tj_box(bm, px1, px1 + 0.44, 0.90, 1.04, -0.50, 0.50, MAT_FRIEZE, bevel=0.012)
    add_tj_lathe(bm, px1 + 0.24, 0.0, [(0.14, 1.04), (0.09, 1.16), (0.12, 1.26), (0.01, 1.38)], segs=10, mat_idx=MAT_FRIEZE)
    add_tj_box(bm, px1 - 0.04, px1 + 0.06, 0.32, 0.58, -0.14, 0.14, MAT_BRONZE, bevel=0.018)
    add_tj_beam_3d(bm, (px1 + 0.04, 0.45, 0.0), (px1 - 0.32, 0.30, 0.0), 0.046, 0.044, MAT_BRONZE)

    # 1c. Lucas Bath Hall Walls (Y = 0.0..7.40) with EXACT shared portals & ZERO corner overlap!
    # West wall (X = 14.04..14.44, center 14.24, t = 0.40) stops flush at North/South walls Z = -8.72..+8.72!
    add_tj_wall_with_openings(
        bm, "z", fixed_coord=14.24, span0=LUCAS_Z0 + 0.28, span1=LUCAS_Z1 - 0.28,
        y0=0.0, y1=lucas_h, thickness=0.40,
        openings=[(dw_gb_lucas["c0"], dw_gb_lucas["c1"], 0.0, dw_gb_lucas["h"])],
        mat_idx=MAT_LIMESTONE, dado_h=0.45, dado_mat=MAT_WEATHERED,
    )
    # Carved frieze hood above Great Bath portal (above Y=4.60, keeps portal 100% clear!)
    add_tj_box(bm, 14.44, 14.58, dw_gb_lucas["h"], dw_gb_lucas["h"] + 0.28, dw_gb_lucas["c0"] - 0.24, dw_gb_lucas["c1"] + 0.24, MAT_FRIEZE, bevel=0.014)

    # Shared East wall of Lucas Bath (X = 24.32..24.88, center 24.60, t = 0.56) stops flush at Z = -8.72..+8.72!
    add_tj_wall_with_openings(
        bm, "z", fixed_coord=LUCAS_X1, span0=LUCAS_Z0 + 0.28, span1=LUCAS_Z1 - 0.28,
        y0=0.0, y1=lucas_h, thickness=0.56,
        openings=[
            (dw_lucas_f["c0"], dw_lucas_f["c1"], 0.0, dw_lucas_f["h"]),
            (dw_lucas_e["c0"], dw_lucas_e["c1"], 0.0, dw_lucas_e["h"]),
        ],
        mat_idx=MAT_LIMESTONE, dado_h=0.45, dado_mat=MAT_WEATHERED,
    )

    # North wall (Z = -9.28..-8.72) & South wall (Z = +8.72..+9.28) OWN all 4 Lucas Bath corners cleanly (X = 14.04..24.88)!
    apse_x0 = LUCAS_APSE_CX - LUCAS_APSE_R  # 16.40
    apse_x1 = LUCAS_APSE_CX + LUCAS_APSE_R  # 22.20
    for z_end in (LUCAS_Z0, LUCAS_Z1):
        add_tj_box(bm, 14.04, apse_x0, 0.0, lucas_h, z_end - 0.28, z_end + 0.28, MAT_LIMESTONE)
        add_tj_box(bm, apse_x1, 24.88, 0.0, lucas_h, z_end - 0.28, z_end + 0.28, MAT_LIMESTONE)
        # Grand Roman semicircular arch bay spanning 5.80m above the domed plunge apse opening!
        add_tj_arch_bay(
            bm, LUCAS_APSE_CX, z_end, "x",
            span_clear=LUCAS_APSE_R * 2.0, thickness=0.56,
            spring_y=3.85, top_y=lucas_h, segs=13,
            mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
            with_keystone=True, with_archivolt=True, arch_depth=0.34,
        )
        # Exterior stringcourse cornice at Diocletian window sill height (Y = 7.06..7.44)
        add_tj_molded_cornice(
            bm, "x", z_end + (-0.28 if z_end < 0 else 0.28),
            14.04, 24.88, 7.06, 0.38,
            proj_dir=(-1 if z_end < 0 else +1), depth=0.28, with_dentils=True, dentil_spacing=0.44,
        )

    # 1d. BOTH North (Z = -9.0) & South (Z = +9.0) Semicircular Domed Plunge Apses ("5'6" DEEP")!
    _add_lucas_domed_plunge_apse(bm, LUCAS_APSE_CX, LUCAS_Z0, LUCAS_APSE_R, dir_angle=-math.pi * 0.5, plunge_depth=1.35)
    _add_lucas_domed_plunge_apse(bm, LUCAS_APSE_CX, LUCAS_Z1, LUCAS_APSE_R, dir_angle=+math.pi * 0.5, plunge_depth=1.35)

    # 1e. Interior red opus signinum dado, fluted corner & bay pilasters, aedicula niches & 3D dentilled cornice!
    for (z0_d, z1_d) in [(-8.68, -2.18), (2.18, 8.68)]:
        _add_dado_strip(bm, "z", 14.44, z0_d, z1_d, face_dir=+1, h=1.24)
    for (z0_d, z1_d) in [(-8.68, -4.18), (-1.62, 2.82), (5.38, 8.68)]:
        _add_dado_strip(bm, "z", 24.32, z0_d, z1_d, face_dir=-1, h=1.24)
    for (x0_d, x1_d) in [(14.48, apse_x0 - 0.04), (apse_x1 + 0.04, 24.28)]:
        _add_dado_strip(bm, "x", -8.72, x0_d, x1_d, face_dir=+1, h=1.24)
        _add_dado_strip(bm, "x",  8.72, x0_d, x1_d, face_dir=-1, h=1.24)

    # Fluted corner pilasters + portal & apse framing pilasters (Y = 0.0..6.86)
    for pz in (-8.38, -5.20, -2.42, 2.42, 5.20, 8.38):
        _add_engaged_pilaster(bm, 14.44, pz, 0.0, 6.86, "+x", half_w=0.26, depth=0.17, flutes=4)
    for pz in (-8.38, -4.42, -1.38, 2.58, 5.62, 8.38):
        _add_engaged_pilaster(bm, 24.32, pz, 0.0, 6.86, "-x", half_w=0.26, depth=0.17, flutes=4)
    for px in (14.84, 16.05, 22.55, 23.92):
        _add_engaged_pilaster(bm, px, -8.72, 0.0, 6.86, "+z", half_w=0.24, depth=0.16, flutes=4)
        _add_engaged_pilaster(bm, px,  8.72, 0.0, 6.86, "-z", half_w=0.24, depth=0.16, flutes=4)

    # Sculpted classical wall aedicula niches on Lucas Bath piers
    add_tj_wall_niche(bm, 24.32, 1.38,  0.60, "-x", w=1.42, h=2.65, d=0.32)
    add_tj_wall_niche(bm, 14.44, 1.38, -6.78, "+x", w=1.28, h=2.50, d=0.28)
    add_tj_wall_niche(bm, 14.44, 1.38,  6.78, "+x", w=1.28, h=2.50, d=0.28)

    # Full-length interior dentilled classical cornice supporting the barrel vault springing!
    add_tj_molded_cornice(bm, "z", 14.44, -8.72, 8.72, 6.84, 0.56, proj_dir=+1, depth=0.34, with_dentils=True, dentil_spacing=0.38)
    add_tj_molded_cornice(bm, "z", 24.32, -8.72, 8.72, 6.84, 0.56, proj_dir=-1, depth=0.34, with_dentils=True, dentil_spacing=0.38)

    # 1f. Towering Perpendicular Exposed Pale-Plaster N-S Barrel Vault + BOTH Giant Clean Diocletian Windows!
    add_tj_exposed_barrel_vault(
        bm,
        axis="z",
        length0=LUCAS_Z0 - 0.28,
        length1=LUCAS_Z1 + 0.28,
        center_perp=LUCAS_APSE_CX,
        spring_y=7.40,
        inner_r=5.10,
        thickness=0.52,
        segs=24,
        bays=5,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=(),
        mullions=5,
    )
    _add_clean_diocletian_gable(bm, "z", LUCAS_Z0 - 0.04, LUCAS_APSE_CX, 7.40, 5.10, mullions=5)
    _add_clean_diocletian_gable(bm, "z", LUCAS_Z1 + 0.04, LUCAS_APSE_CX, 7.40, 5.10, mullions=5)

    # ==========================================================================
    # 2. NE TWIN DOMED HOT PLUNGES & EAST PRAEFURNIUM FURNACE
    #    (X: +24.6..+36.4, Z: -11.4..-6.4, plus North fuel porch to Z=-13.0)
    # ==========================================================================
    podium_h = 3.60

    # West NE Domed Hot Plunge (cx=+27.0, cz=-8.6, inner_r=1.75m, depth 1.0m, portal X=+26.2..+27.8)
    _add_domed_hot_plunge_podium(
        bm, cx=27.0, cz=-8.6,
        x_min=24.88, x_max=29.40, z_min=-11.20, z_max=E_CALD_Z0,
        inner_r=1.75, plunge_depth=1.00, podium_h=podium_h,
        door_x0=26.20, door_x1=27.80,
    )
    # Exterior West flank from Z=-11.20..-9.28 (stops flush against Lucas North wall Z=-9.28!)
    add_tj_box(bm, 24.60, 24.88, -1.00, podium_h, -11.20, LUCAS_Z0 - 0.28, MAT_LIMESTONE)

    # East NE Domed Hot Plunge (cx=+34.0, cz=-8.6, inner_r=1.75m, depth 1.0m, portal X=+33.2..+34.8)
    _add_domed_hot_plunge_podium(
        bm, cx=34.0, cz=-8.6,
        x_min=31.60, x_max=E_SUITE_X1 + 0.08, z_min=-11.20, z_max=E_CALD_Z0,
        inner_r=1.75, plunge_depth=1.00, podium_h=podium_h,
        door_x0=33.20, door_x1=34.80,
    )

    # Central Arched Brick East Praefurnium Furnace (X: +29.4..+31.6, Z: -11.2..-6.4)
    add_tj_box(bm, 29.40, 31.60, -0.55, 0.0, -11.20, E_CALD_Z0, MAT_SOOT_BRICK)
    add_tj_box(bm, 29.40, 29.92, 0.0, podium_h, -11.20, E_CALD_Z0, MAT_SOOT_BRICK)
    add_tj_box(bm, 31.08, 31.60, 0.0, podium_h, -11.20, E_CALD_Z0, MAT_SOOT_BRICK)
    add_tj_box(bm, 29.92, 31.08, 0.45, podium_h, E_CALD_Z0 - 0.60, E_CALD_Z0, MAT_SOOT_BRICK)
    add_tj_box(bm, 29.92, 31.08, 2.25, podium_h, -11.20, E_CALD_Z0 - 0.60, MAT_SOOT_BRICK)
    add_tj_arch_bay(
        bm, 30.50, -11.02, "x",
        span_clear=1.16, thickness=0.38, spring_y=1.40, top_y=2.35,
        segs=7, mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_SOOT_BRICK,
        with_keystone=True, with_archivolt=False, arch_depth=0.22,
    )
    # Exterior Bath-stone cap & raised Roman brick flue chimney stack between the two white domes
    add_tj_box(bm, 29.36, 31.64, podium_h, podium_h + 0.14, -11.24, E_CALD_Z0, MAT_WEATHERED)
    add_tj_box(bm, 29.95, 31.05, podium_h + 0.14, podium_h + 1.08, -9.35, -7.85, MAT_SOOT_BRICK)
    add_tj_box(bm, 29.88, 31.12, podium_h + 1.08, podium_h + 1.24, -9.42, -7.78, MAT_FRIEZE, bevel=0.015)
    add_tj_cyl(bm, 30.50, 0.65, 1.55, -8.50, 0.46, 0.44, segs=14, mat_idx=MAT_BRONZE)

    # Small Terracotta-Tiled Fuel Porch Projecting North (X: +29.1..+31.9, Z: -13.0..-11.2, ZERO corner overlap!)
    fp_z0, fp_z1 = -13.00, -11.20
    add_tj_box(bm, 29.10, 31.90, -0.35, 0.0, fp_z0, fp_z1, MAT_FLAGSTONE)
    # North entrance jamb piers OWN front corners (Z = fp_z0..fp_z0+0.28), side walls stop flush at fp_z0+0.28!
    add_tj_box(bm, 29.15, 29.85, 0.0, 2.40, fp_z0, fp_z0 + 0.28, MAT_LIMESTONE)
    add_tj_box(bm, 31.15, 31.85, 0.0, 2.40, fp_z0, fp_z0 + 0.28, MAT_LIMESTONE)
    add_tj_box(bm, 29.85, 31.15, 2.05, 2.40, fp_z0, fp_z0 + 0.28, MAT_FRIEZE)
    add_tj_box(bm, 29.15, 29.46, 0.0, 2.40, fp_z0 + 0.28, fp_z1, MAT_LIMESTONE)
    add_tj_box(bm, 31.54, 31.85, 0.0, 2.40, fp_z0 + 0.28, fp_z1, MAT_LIMESTONE)
    # Stacked Roman firewood logs neatly piled inside West cheek of fuel porch
    for row in range(3):
        for col in range(3 - (row % 2)):
            lx = 29.66 + col * 0.14 + (0.07 if row % 2 else 0.0)
            ly = 0.08 + row * 0.12
            add_tj_beam_3d(bm, (lx, ly, fp_z0 + 0.42), (lx, ly, fp_z1 - 0.15), 0.055, 0.055, MAT_WOOD)
    # Triangular limestone North pediment & 3D imbrex pitched terracotta gable roof over fuel porch!
    _add_gable_triangle(bm, "x", fp_z0 + 0.14, 0.28, 29.15, 31.85, 2.40, 3.36, MAT_LIMESTONE)
    add_tj_tiled_roof_slope(
        bm, 28.92, 30.50, fp_z0 - 0.18, fp_z1 + 0.06, 2.42, 3.42,
        slope_axis="x", thickness=0.20, imbrex_spacing=0.45,
        with_rafters=True, rafter_spacing=0.90, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, 30.50, 32.08, fp_z0 - 0.18, fp_z1 + 0.06, 3.42, 2.42,
        slope_axis="x", thickness=0.20, imbrex_spacing=0.45,
        with_rafters=True, rafter_spacing=0.90, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # 3. ROOM F — WOMEN'S EAST CALDARIUM (H) (X: +24.6..+36.4, Z: -6.4..+0.6)
    # ==========================================================================
    suite_h = 5.40
    cald_cz = 0.5 * (E_CALD_Z0 + E_CALD_Z1)  # -2.90

    # 3a. Heated Hypocaust Flagstone Floor (strictly inside exterior wall face X <= 36.12)
    add_tj_box(bm, 24.88, 36.12, -0.35, 0.0, E_CALD_Z0, E_CALD_Z1, MAT_FLAGSTONE)
    # Flush heated bronze hypocaust floor grate centered near the North furnace axis
    add_tj_box(bm, 30.05, 30.95, -0.01, 0.012, -5.05, -4.35, MAT_WEATHERED)
    add_tj_box(bm, 30.14, 30.86, 0.005, 0.016, -4.96, -4.44, MAT_SOOT_BRICK)
    for k in range(6):
        gx = 30.20 + k * 0.12
        add_tj_box(bm, gx - 0.015, gx + 0.015, 0.012, 0.024, -4.98, -4.42, MAT_BRONZE)

    # 3b. Room F & Room E Continuous East Exterior Wall (X = 36.12..36.48, Z = -6.40..+7.88, Y = 0..5.40!)
    #     Owns the entire East plane cleanly so NO E-W dividing wall overlaps it!
    add_tj_box(bm, 36.12, 36.48, 0.0, suite_h, E_CALD_Z0, E_TEP_Z1 + 0.28, MAT_LIMESTONE)
    # Exterior stone buttress pilasters strictly proud of X = 36.48 (zero overlap!) + continuous molded cornice
    for pz in (-5.75, -2.90, 0.60, 4.10, 7.52):
        add_tj_box(bm, 36.48, 36.62, 0.0, 5.04, pz - 0.24, pz + 0.24, MAT_WEATHERED)
    add_tj_molded_cornice(bm, "z", 36.48, E_CALD_Z0 - 0.28, E_TEP_Z1 + 0.28, 5.04, 0.38, proj_dir=+1, depth=0.26, with_dentils=True, dentil_spacing=0.42)

    # Room F North wall (Z = -6.40):
    #   - Above podiums (Y = 3.60..5.40): Z = -6.68..-6.40 spans 24.88..36.48 (clear above East podium!),
    #     and Z = -6.40..-6.12 spans 24.88..36.12 (stops flush at Room F East wall 36.12!).
    add_tj_box(bm, 24.88, 36.48, podium_h, suite_h, E_CALD_Z0 - 0.28, E_CALD_Z0, MAT_LIMESTONE)
    add_tj_box(bm, 24.88, 36.12, podium_h, suite_h, E_CALD_Z0, E_CALD_Z0 + 0.28, MAT_LIMESTONE)
    #   - Lower North piers flanking the two arched hot-plunge openings (26.2..27.8 & 33.2..34.8)
    for (nx0, nx1) in [(24.88, 26.20), (27.80, 33.20), (34.80, 36.12)]:
        add_tj_box(bm, nx0, nx1, 0.0, podium_h, E_CALD_Z0, E_CALD_Z0 + 0.28, MAT_LIMESTONE)

    # Shared South wall between Room F & Room E (Z = +0.60, t = 0.56, X = 24.88..36.12 -> ZERO East overlap!)
    add_tj_wall_with_openings(
        bm, "x", fixed_coord=E_CALD_Z1, span0=24.88, span1=36.12,
        y0=0.0, y1=suite_h, thickness=0.56,
        openings=[(dw_f_e["c0"], dw_f_e["c1"], 0.0, dw_f_e["h"])],
        mat_idx=MAT_LIMESTONE, dado_h=0.42, dado_mat=MAT_WEATHERED,
    )

    # 3c. Warm red opus signinum dado + DENSE 3D TERRACOTTA WALL TUBULI BOX-FLUES!
    for (x0_d, x1_d) in [(24.92, 26.12), (27.88, 33.12), (34.88, 36.08)]:
        _add_dado_strip(bm, "x", E_CALD_Z0 + 0.28, x0_d, x1_d, face_dir=+1, h=1.22)
    for (x0_d, x1_d) in [(24.92, 29.02), (31.78, 36.08)]:
        _add_dado_strip(bm, "x", E_CALD_Z1 - 0.28, x0_d, x1_d, face_dir=-1, h=1.22)
    for (z0_d, z1_d) in [(-6.08, -4.18), (-1.62, 0.28)]:
        _add_dado_strip(bm, "z", 24.88, z0_d, z1_d, face_dir=+1, h=1.22)
    _add_dado_strip(bm, "z", 36.12, -6.08, 0.28, face_dir=-1, h=1.22)

    # Dense 3D terracotta wall tubuli box-flue heating panels on all 4 Room F walls!
    _add_tubuli_wall_panel(bm, "x", E_CALD_Z0 + 0.28, 28.40, 32.60, face_dir=+1, y0=1.42, y1=4.42, pitch=0.22)
    _add_tubuli_wall_panel(bm, "x", E_CALD_Z1 - 0.28, 25.45, 28.55, face_dir=-1, y0=1.42, y1=4.42, pitch=0.22)
    _add_tubuli_wall_panel(bm, "x", E_CALD_Z1 - 0.28, 32.25, 35.55, face_dir=-1, y0=1.42, y1=4.42, pitch=0.22)
    _add_tubuli_wall_panel(bm, "z", 36.12, -5.65, -4.10, face_dir=-1, y0=1.42, y1=4.42, pitch=0.22)
    _add_tubuli_wall_panel(bm, "z", 36.12, -1.70, -0.15, face_dir=-1, y0=1.42, y1=4.42, pitch=0.22)
    _add_tubuli_wall_panel(bm, "z", 24.88, -5.70, -4.35, face_dir=+1, y0=1.42, y1=4.42, pitch=0.22)
    _add_tubuli_wall_panel(bm, "z", 24.88, -1.35, -0.05, face_dir=+1, y0=1.42, y1=4.42, pitch=0.22)

    # East Heated Wall Aedicula Niche (centered at Z = -2.90) + sculpted stone labrum basin!
    add_tj_wall_niche(bm, 36.12, 1.36, cald_cz, "-x", w=1.75, h=2.85, d=0.36)
    add_tj_lathe(
        bm, 35.05, cald_cz,
        [
            (0.36, 0.00), (0.34, 0.14), (0.22, 0.22), (0.18, 0.66),
            (0.28, 0.78), (0.62, 0.90), (0.66, 1.04), (0.58, 1.06), (0.54, 0.96), (0.10, 0.92),
        ],
        segs=16, mat_idx=MAT_LIMESTONE,
    )
    add_tj_lathe(bm, 35.05, cald_cz, [(0.08, 0.92), (0.06, 1.12), (0.10, 1.16), (0.02, 1.22)], segs=10, mat_idx=MAT_BRONZE)

    # Heated Marble Sweating Benches inside Room F (completely clear of all portals!)
    _add_stone_bench(bm, 25.45, 28.55, -0.34, 0.26, axis="x")
    _add_stone_bench(bm, 32.25, 35.45, -0.34, 0.26, axis="x")
    _add_stone_bench(bm, 28.85, 32.15, -6.06, -5.44, axis="x")

    # Interior molded vault-springing cornices for Room F
    add_tj_molded_cornice(bm, "x", E_CALD_Z0 + 0.28, 24.88, 36.12, 4.96, 0.44, proj_dir=+1, depth=0.26, with_dentils=True, dentil_spacing=0.38)
    add_tj_molded_cornice(bm, "x", E_CALD_Z1 - 0.28, 24.88, 36.12, 4.96, 0.44, proj_dir=-1, depth=0.26, with_dentils=True, dentil_spacing=0.38)

    # 3d. Room F Exposed Pale-Plaster E-W Barrel Vault (paired parallel with Room E!) + Clean East Diocletian Window!
    add_tj_exposed_barrel_vault(
        bm,
        axis="x",
        length0=24.62,
        length1=E_SUITE_X1 + 0.08,
        center_perp=cald_cz,
        spring_y=5.40,
        inner_r=3.20,
        thickness=0.48,
        segs=20,
        bays=4,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=(),
        mullions=5,
    )
    _add_clean_diocletian_gable(bm, "x", 36.26, cald_cz, 5.40, 3.20, mullions=5)
    add_tj_diocletian_end_gable(bm, "x", 24.78, cald_cz, 5.40, 3.20, solid_tympanum=True)

    # ==========================================================================
    # 4. ROOM E — WOMEN'S EAST TEPIDARIUM & MASSAGE HALL (H)
    #    (X: +24.6..+36.4, Z: +0.6..+7.6)
    # ==========================================================================
    tep_cz = 0.5 * (E_TEP_Z0 + E_TEP_Z1)  # +4.10
    mx0, mx1, mz0, mz1 = 28.20, 32.80, 2.20, 6.00  # Exact Hippocamp Mosaic bounds!
    bz_in = 0.06
    bz_out = 0.22

    # 4a. Disjoint Room E Flagstone Paving cleanly surrounding Hippocamp Mosaic bezel (strictly X <= 36.12)
    add_tj_box(bm, 24.88, mx0 - bz_out, -0.35, 0.0, E_TEP_Z0, E_TEP_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, mx1 + bz_out, 36.12, -0.35, 0.0, E_TEP_Z0, E_TEP_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, -0.35, 0.0, E_TEP_Z0, mz0 - bz_out, MAT_FLAGSTONE)
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, -0.35, 0.0, mz1 + bz_out, E_TEP_Z1, MAT_FLAGSTONE)

    # 4b. Inlaid Aquae Sulis Hippocamp Sea-Horse Mosaic (Y = 0.015, clean 0..1 UVs!) + Two-Tone Beveled Stone Bezel!
    add_tj_box(bm, mx0, mx1, -0.35, 0.015, mz0, mz1, MAT_HIPPOCAMP)
    add_tj_box(bm, mx0 - bz_in, mx1 + bz_in, -0.35, 0.021, mz0 - bz_in, mz0, MAT_FRIEZE)
    add_tj_box(bm, mx0 - bz_in, mx1 + bz_in, -0.35, 0.021, mz1, mz1 + bz_in, MAT_FRIEZE)
    add_tj_box(bm, mx0 - bz_in, mx0,         -0.35, 0.021, mz0, mz1,         MAT_FRIEZE)
    add_tj_box(bm, mx1,         mx1 + bz_in, -0.35, 0.021, mz0, mz1,         MAT_FRIEZE)
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, -0.35, 0.027, mz0 - bz_out, mz0 - bz_in, MAT_WEATHERED, bevel=0.010)
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, -0.35, 0.027, mz1 + bz_in,  mz1 + bz_out, MAT_WEATHERED, bevel=0.010)
    add_tj_box(bm, mx0 - bz_out, mx0 - bz_in,  -0.35, 0.027, mz0 - bz_in,  mz1 + bz_in, MAT_WEATHERED, bevel=0.010)
    add_tj_box(bm, mx1 + bz_in,  mx1 + bz_out, -0.35, 0.027, mz0 - bz_in,  mz1 + bz_in, MAT_WEATHERED, bevel=0.010)

    # 4c. Room E Walls (Y = 0.0..5.40) — Shared South wall stops cleanly at X = 36.12 (ZERO East overlap!)
    add_tj_wall_with_openings(
        bm, "x", fixed_coord=E_TEP_Z1, span0=24.88, span1=36.12,
        y0=0.0, y1=suite_h, thickness=0.56,
        openings=[(dw_e_d["c0"], dw_e_d["c1"], 0.0, dw_e_d["h"])],
        mat_idx=MAT_LIMESTONE, dado_h=0.42, dado_mat=MAT_WEATHERED,
    )

    # Red opus signinum dado, fluted pilasters & interior vault cornices inside Room E
    for (x0_d, x1_d) in [(24.92, 29.02), (31.78, 36.08)]:
        _add_dado_strip(bm, "x", E_TEP_Z0 + 0.28, x0_d, x1_d, face_dir=+1, h=1.18)
        _add_dado_strip(bm, "x", E_TEP_Z1 - 0.28, x0_d, x1_d, face_dir=-1, h=1.18)
    for (z0_d, z1_d) in [(0.92, 2.82), (5.38, 7.28)]:
        _add_dado_strip(bm, "z", 24.88, z0_d, z1_d, face_dir=+1, h=1.18)
    for px in (25.35, 28.65, 32.15, 35.65):
        _add_engaged_pilaster(bm, px, E_TEP_Z0 + 0.28, 0.0, 4.96, "+z", half_w=0.22, depth=0.14, flutes=3)
        _add_engaged_pilaster(bm, px, E_TEP_Z1 - 0.28, 0.0, 4.96, "-z", half_w=0.22, depth=0.14, flutes=3)
    add_tj_molded_cornice(bm, "x", E_TEP_Z0 + 0.28, 24.88, 36.12, 4.96, 0.44, proj_dir=+1, depth=0.26, with_dentils=True, dentil_spacing=0.38)
    add_tj_molded_cornice(bm, "x", E_TEP_Z1 - 0.28, 24.88, 36.12, 4.96, 0.44, proj_dir=-1, depth=0.26, with_dentils=True, dentil_spacing=0.38)

    # 4d. Sculpted Marble Massage Couches, Roman Bathers' Stone Armchairs & Campanian Perfume Shelves!
    _add_massage_couch(bm, cx=26.35, cz=1.78, length=1.96, width=0.86, axis="x")
    _add_massage_couch(bm, cx=26.35, cz=6.42, length=1.96, width=0.86, axis="x")
    _add_roman_bathers_armchair(bm, cx=33.85, cz=1.65, facing="+z")
    _add_roman_bathers_armchair(bm, cx=33.85, cz=6.55, facing="-z")
    _add_campanian_perfume_shelves(bm, wall_x=36.12, z0=2.25, z1=5.95)

    # 4e. Room E Exposed Pale-Plaster E-W Barrel Vault (paired cleanly with Room F!) + Clean East Diocletian Window!
    add_tj_exposed_barrel_vault(
        bm,
        axis="x",
        length0=24.62,
        length1=E_SUITE_X1 + 0.08,
        center_perp=tep_cz,
        spring_y=5.40,
        inner_r=3.30,
        thickness=0.48,
        segs=20,
        bays=4,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=(),
        mullions=5,
    )
    _add_clean_diocletian_gable(bm, "x", 36.26, tep_cz, 5.40, 3.30, mullions=5)
    add_tj_diocletian_end_gable(bm, "x", 24.78, tep_cz, 5.40, 3.30, solid_tympanum=True)
    # Watertight lead rain-valley flashing gutter cleanly bridging between Room F & Room E parallel E-W vaults
    add_tj_box(bm, 24.62, 36.12, 5.20, 5.66, 0.28, 0.92, MAT_LEAD)
    # Crisp East limestone spandrel pier sealing the facade valley between Room F & Room E Diocletian arches (inset from X=36.48 vault rims!)
    add_tj_box(bm, 36.12, 36.42, 5.40, 6.18, 0.34, 0.86, MAT_LIMESTONE)

    # ==========================================================================
    # 5. ROOM D — WOMEN'S EAST APODYTERIUM (CHANGING ROOM) & CISTERN
    #    (X: +24.6..+36.4, Z: +7.6..+13.6)
    # ==========================================================================
    apod_h = 4.60

    # 5a. Flagstone Paving (strictly inside exterior walls X: 24.88..36.12)
    add_tj_box(bm, 24.88, 36.12, -0.35, 0.0, E_APOD_Z0, E_APOD_Z1, MAT_FLAGSTONE)

    # 5b. Room D Walls (ZERO corner overlap!)
    # West wall south of Lucas Bath (Z = +9.28..+13.88, X = 24.32..24.88, Y = 0..4.60) owns SW corner of Room D!
    add_tj_box(bm, 24.32, 24.88, 0.0, apod_h, LUCAS_Z1 + 0.28, E_APOD_Z1 + 0.28, MAT_LIMESTONE)
    for pz in (10.60, 12.60):
        add_tj_box(bm, 24.20, 24.32, 0.0, apod_h - 0.24, pz - 0.22, pz + 0.22, MAT_WEATHERED)
    add_tj_molded_cornice(bm, "z", 24.32, LUCAS_Z1 + 0.28, E_APOD_Z1 + 0.28, apod_h - 0.36, 0.36, proj_dir=-1, depth=0.24, with_dentils=False)

    # East wall (X = 36.12..36.48, Z = +7.88..+13.32, Y = 0..4.60) sits cleanly between Room E & SE Hall East walls!
    add_tj_wall_with_openings(
        bm, "z", fixed_coord=36.30, span0=E_APOD_Z0 + 0.28, span1=E_APOD_Z1 - 0.28,
        y0=0.0, y1=apod_h, thickness=0.36,
        openings=[(9.00, 10.10, 3.25, 4.10), (11.10, 12.20, 3.25, 4.10)],
        mat_idx=MAT_LIMESTONE, dado_h=0.42, dado_mat=MAT_WEATHERED,
    )
    for (wz0, wz1) in [(9.00, 10.10), (11.10, 12.20)]:
        for k in range(1, 4):
            bz = wz0 + (wz1 - wz0) * (k / 4.0)
            add_tj_box(bm, 36.26, 36.34, 3.25, 4.10, bz - 0.022, bz + 0.022, MAT_BRONZE)
        add_tj_box(bm, 36.26, 36.34, 3.64, 3.70, wz0, wz1, MAT_BRONZE)

    # South wall of Room D (Z = +13.60, t = 0.56):
    #   - West section (X = 24.88..28.12, Y = 0..4.60) with staff stair door (X = 25.4..27.0, Y = 0..2.75)
    #   - East section (X = 28.68..36.12, Y = 0..5.20 -> stops cleanly between SE Hall West & East walls!)
    add_tj_wall_with_openings(
        bm, "x", fixed_coord=E_APOD_Z1, span0=24.88, span1=28.12,
        y0=0.0, y1=apod_h, thickness=0.56,
        openings=[(25.40, 27.00, 0.0, 2.75)],
        mat_idx=MAT_LIMESTONE, dado_h=0.42, dado_mat=MAT_WEATHERED,
    )
    add_tj_wall_with_openings(
        bm, "x", fixed_coord=E_APOD_Z1, span0=28.68, span1=36.12,
        y0=0.0, y1=5.20, thickness=0.56,
        openings=[(dw_d_se["c0"], dw_d_se["c1"], 0.0, dw_d_se["h"])],
        mat_idx=MAT_LIMESTONE, dado_h=0.42, dado_mat=MAT_WEATHERED,
    )

    # Framed staff service stair-door alcove surround (X: 25.4..27.0, Z: 12.8..13.32)
    add_tj_box(bm, 25.26, 25.44, 0.0, 2.86, 12.80, 13.32, MAT_WEATHERED)
    add_tj_box(bm, 26.96, 27.14, 0.0, 2.86, 12.80, 13.32, MAT_WEATHERED)
    add_tj_box(bm, 25.22, 27.18, 2.75, 2.98, 12.76, 13.32, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, 25.42, 26.98, -0.02, 0.035, 13.18, 13.48, MAT_WEATHERED)

    # 5c. SW Rectangular Stone Water Cistern (X: +25.0..+27.5, Z: +8.2..+10.2, matches Knowles Plate I!)
    cx0, cx1, cz0, cz1 = 25.00, 27.50, 8.20, 10.20
    ct = 0.26
    ch = 1.16
    add_tj_box(bm, cx0 + ct, cx1 - ct, 0.0, 0.16, cz0 + ct, cz1 - ct, MAT_LEAD)
    for (bx0, bx1, bz0, bz1) in [
        (cx0, cx1, cz0, cz0 + ct),
        (cx0, cx1, cz1 - ct, cz1),
        (cx0, cx0 + ct, cz0 + ct, cz1 - ct),
        (cx1 - ct, cx1, cz0 + ct, cz1 - ct),
    ]:
        add_tj_box(bm, bx0, bx1, 0.0, ch, bz0, bz1, MAT_WEATHERED)
        add_tj_box(bm, bx0 - 0.02, bx1 + 0.02, ch, ch + 0.10, bz0 - 0.02, bz1 + 0.02, MAT_LIMESTONE, bevel=0.014)
    add_tj_box(bm, cx0 + ct, cx1 - ct, 0.16, ch - 0.02, cz0 + ct, cz0 + ct + 0.04, MAT_OPUS_RED)
    add_tj_box(bm, cx0 + ct, cx1 - ct, 0.16, ch - 0.02, cz1 - ct - 0.04, cz1 - ct, MAT_OPUS_RED)
    add_tj_box(bm, cx0 + ct, cx0 + ct + 0.04, 0.16, ch - 0.02, cz0 + ct + 0.04, cz1 - ct - 0.04, MAT_OPUS_RED)
    add_tj_box(bm, cx1 - ct - 0.04, cx1 - ct, 0.16, ch - 0.02, cz0 + ct + 0.04, cz1 - ct - 0.04, MAT_OPUS_RED)
    add_tj_beam_3d(bm, (24.88, 1.38, 9.20), (25.48, 1.32, 9.20), 0.055, 0.055, MAT_BRONZE)
    add_tj_cyl(bm, 25.14, 1.24, 1.56, 9.20, 0.09, 0.09, segs=10, mat_idx=MAT_BRONZE)

    # 5d. Carved Wooden Apodyterium Cubby Niches & Stone Vanity Benches inside Room D
    _add_apodyterium_cubby_rack(bm, "z", 36.12, 8.35, 12.85, face_dir=-1, y0=0.98, y1=2.58, cols=6, rows=3)
    _add_apodyterium_cubby_rack(bm, "x", E_APOD_Z0 + 0.28, 32.10, 35.35, face_dir=+1, y0=0.98, y1=2.58, cols=4, rows=3)
    _add_apodyterium_cubby_rack(bm, "x", E_APOD_Z1 - 0.28, 27.60, 30.60, face_dir=-1, y0=0.98, y1=2.58, cols=4, rows=3)

    _add_stone_bench(bm, 34.72, 35.42, 8.55, 12.65, axis="z")
    _add_stone_bench(bm, 32.30, 34.65, 8.52, 9.16, axis="x")
    _add_stone_bench(bm, 28.10, 30.60, 10.25, 11.15, axis="x")

    for rx in (26.20, 28.40, 30.60, 32.80, 35.00):
        add_tj_box(bm, rx - 0.11, rx + 0.11, 4.44, 4.66, E_APOD_Z0 + 0.28, E_APOD_Z1 - 0.28, MAT_WOOD)

    # 5e. Pitched 3D Imbrex Terracotta-Tiled Roof over Room D (fits crisply between Z=7.88..13.34!)
    apod_ridge_z = 0.5 * (E_APOD_Z0 + E_APOD_Z1)  # 10.60
    apod_eave_y = 4.66
    apod_ridge_y = 5.90
    _add_gable_triangle(bm, "z", 24.60, 0.56, 7.88, 13.34, apod_h, apod_ridge_y - 0.08, MAT_LIMESTONE)
    _add_gable_triangle(bm, "z", 36.30, 0.36, 7.88, 13.34, apod_h, apod_ridge_y - 0.08, MAT_LIMESTONE)
    add_tj_tiled_roof_slope(
        bm, 24.28, 36.66, 7.88, apod_ridge_z, apod_eave_y, apod_ridge_y,
        slope_axis="z", thickness=0.22, imbrex_spacing=0.52,
        with_rafters=True, rafter_spacing=1.15, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, 24.28, 36.66, apod_ridge_z, 13.34, apod_ridge_y, apod_eave_y,
        slope_axis="z", thickness=0.22, imbrex_spacing=0.52,
        with_rafters=True, rafter_spacing=1.15, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # 6. SE VAULTED RECEPTION / CHANGING HALL (X: +28.4..+36.4, Z: +13.6..+22.4)
    #    & TERRACOTTA-ROOFED COVERED WEST PORCH (X: +25.0..+28.4, Z: +13.6..+17.4)
    # ==========================================================================
    se_cx = 0.5 * (E_SE_HALL_X0 + E_SE_HALL_X1)  # 32.40
    se_h = 5.20

    # 6a. SE Hall Flagstone Floor (strictly inside exterior walls X: 28.68..36.12, Z: 13.88..22.12)
    add_tj_box(bm, 28.68, 36.12, -0.35, 0.0, E_SE_HALL_Z0, E_SE_HALL_Z1, MAT_FLAGSTONE)
    for (fx0, fx1, fz0, fz1) in [
        (30.40, 34.40, 15.80, 16.02),
        (30.40, 34.40, 20.18, 20.40),
        (30.40, 30.62, 16.02, 20.18),
        (34.18, 34.40, 16.02, 20.18),
    ]:
        add_tj_box(bm, fx0, fx1, -0.01, 0.012, fz0, fz1, MAT_FRIEZE)

    # 6b. SE Hall Walls (Y = 0.0..5.20, ZERO corner overlap!)
    # West wall (X = 28.12..28.68) OWNS NW & SW corners (Z = 13.32..22.68)!
    add_tj_wall_with_openings(
        bm, "z", fixed_coord=E_SE_HALL_X0, span0=E_SE_HALL_Z0 - 0.28, span1=E_SE_HALL_Z1 + 0.28,
        y0=0.0, y1=se_h, thickness=0.56,
        openings=[(dw_gym_se["c0"], dw_gym_se["c1"], 0.0, dw_gym_se["h"])],
        mat_idx=MAT_LIMESTONE, dado_h=0.45, dado_mat=MAT_WEATHERED,
    )
    # East exterior wall (X = 36.12..36.48) OWNS NE & SE corners (Z = 13.32..22.68)!
    add_tj_wall_with_openings(
        bm, "z", fixed_coord=36.30, span0=E_SE_HALL_Z0 - 0.28, span1=E_SE_HALL_Z1 + 0.28,
        y0=0.0, y1=se_h, thickness=0.36,
        openings=[(15.20, 16.10, 2.85, 3.85), (17.55, 18.45, 2.85, 3.85), (19.90, 20.80, 2.85, 3.85)],
        mat_idx=MAT_LIMESTONE, dado_h=0.45, dado_mat=MAT_WEATHERED,
    )
    for (wz0, wz1) in [(15.20, 16.10), (17.55, 18.45), (19.90, 20.80)]:
        for k in (1, 2):
            bz = wz0 + (wz1 - wz0) * (k / 3.0)
            add_tj_box(bm, 36.26, 36.34, 2.85, 3.85, bz - 0.022, bz + 0.022, MAT_BRONZE)
        add_tj_box(bm, 36.26, 36.34, 3.32, 3.38, wz0, wz1, MAT_BRONZE)

    # South exterior gable wall (Z = 22.12..22.68) stops cleanly between West & East walls (X = 28.68..36.12)!
    add_tj_wall_with_openings(
        bm, "x", fixed_coord=E_SE_HALL_Z1, span0=28.68, span1=36.12,
        y0=0.0, y1=se_h, thickness=0.56,
        openings=[(30.10, 31.05, 1.85, 2.85), (33.75, 34.70, 1.85, 2.85)],
        mat_idx=MAT_LIMESTONE, dado_h=0.45, dado_mat=MAT_WEATHERED,
    )
    for (wx0, wx1) in [(30.10, 31.05), (33.75, 34.70)]:
        wm = 0.5 * (wx0 + wx1)
        add_tj_box(bm, wm - 0.024, wm + 0.024, 1.85, 2.85, E_SE_HALL_Z1 - 0.04, E_SE_HALL_Z1 + 0.04, MAT_BRONZE)
        add_tj_box(bm, wx0, wx1, 2.32, 2.38, E_SE_HALL_Z1 - 0.04, E_SE_HALL_Z1 + 0.04, MAT_BRONZE)

    # Exterior horizontal stringcourse cornices on South & East faces below vault springing
    add_tj_molded_cornice(bm, "x", E_SE_HALL_Z1 + 0.28, E_SE_HALL_X0 - 0.28, E_SE_HALL_X1 + 0.08, 4.86, 0.36, proj_dir=+1, depth=0.26, with_dentils=True, dentil_spacing=0.42)
    add_tj_molded_cornice(bm, "z", 36.48, E_SE_HALL_Z0 - 0.28, E_SE_HALL_Z1 + 0.28, 4.86, 0.36, proj_dir=+1, depth=0.24, with_dentils=True, dentil_spacing=0.42)

    # 6c. SE Hall Interior Dado, Fluted Pilasters, Niche, Reception Counter & Stone Benches
    for (x0_d, x1_d) in [(28.72, 31.02), (33.78, 36.08)]:
        _add_dado_strip(bm, "x", E_SE_HALL_Z0 + 0.28, x0_d, x1_d, face_dir=+1, h=1.18)
    _add_dado_strip(bm, "x", E_SE_HALL_Z1 - 0.28, 28.72, 36.08, face_dir=-1, h=1.18)
    _add_dado_strip(bm, "z", 28.68, 17.18, 22.08, face_dir=+1, h=1.18)
    _add_dado_strip(bm, "z", 36.12, 13.92, 22.08, face_dir=-1, h=1.18)

    for pz in (14.20, 17.50, 19.80, 21.75):
        _add_engaged_pilaster(bm, 28.68, pz, 0.0, 4.76, "+x", half_w=0.22, depth=0.14, flutes=3)
        _add_engaged_pilaster(bm, 36.12, pz, 0.0, 4.76, "-x", half_w=0.22, depth=0.14, flutes=3)

    add_tj_molded_cornice(bm, "z", 28.68, 13.88, 22.12, 4.76, 0.44, proj_dir=+1, depth=0.28, with_dentils=True, dentil_spacing=0.38)
    add_tj_molded_cornice(bm, "z", 36.12, 13.88, 22.12, 4.76, 0.44, proj_dir=-1, depth=0.28, with_dentils=True, dentil_spacing=0.38)

    add_tj_wall_niche(bm, se_cx, 1.32, E_SE_HALL_Z1 - 0.28, "-z", w=1.40, h=2.45, d=0.30)

    add_tj_box(bm, 34.72, 35.98, 0.0, 0.12, 17.65, 20.95, MAT_WEATHERED)
    add_tj_box(bm, 34.80, 35.98, 0.12, 0.94, 17.75, 20.85, MAT_LIMESTONE)
    add_tj_box(bm, 34.64, 36.02, 0.94, 1.06, 17.55, 21.05, MAT_FRIEZE, bevel=0.016)
    _add_stone_bench(bm, 29.85, 34.05, 21.35, 22.02, axis="x")
    _add_stone_bench(bm, 28.76, 29.44, 17.80, 21.15, axis="z")

    # 6d. Prominent Far-SE Exposed Pale-Plaster N-S Barrel Vault (spring Y=5.2, inner_r=3.8!) + Clean Diocletian Windows!
    add_tj_exposed_barrel_vault(
        bm,
        axis="z",
        length0=E_SE_HALL_Z0 - 0.28,
        length1=E_SE_HALL_Z1 + 0.28,
        center_perp=se_cx,
        spring_y=5.20,
        inner_r=3.80,
        thickness=0.48,
        segs=22,
        bays=3,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=(),
        mullions=5,
    )
    _add_clean_diocletian_gable(bm, "z", E_SE_HALL_Z0 - 0.04, se_cx, 5.20, 3.80, mullions=5)
    _add_clean_diocletian_gable(bm, "z", E_SE_HALL_Z1 + 0.04, se_cx, 5.20, 3.80, mullions=5)

    # 6e. Terracotta-Roofed Covered West Porch (X: +25.0..+28.4, Z: +13.6..+17.4, clear doorway Z=+14.6..+17.0!)
    add_tj_box(bm, 24.80, 28.12, -0.35, 0.0, E_SE_HALL_Z0 + 0.28, 17.50, MAT_FLAGSTONE)
    add_tj_box(bm, 24.98, 28.12, 0.0, 0.22, 17.12, 17.58, MAT_WEATHERED, bevel=0.012)
    col_h = 3.55
    add_tj_fluted_column(bm, 25.25, 0.0, 14.18, col_h, r_bot=0.22, r_top=0.19, detail="medium")
    add_tj_fluted_column(bm, 25.25, 0.22, 17.35, col_h - 0.22, r_bot=0.22, r_top=0.19, detail="medium")
    add_tj_fluted_column(bm, 26.75, 0.22, 17.35, col_h - 0.22, r_bot=0.22, r_top=0.19, detail="medium")
    _add_engaged_pilaster(bm, 28.12, 17.35, 0.22, col_h, "-x", half_w=0.20, depth=0.14, flutes=3)
    add_tj_box(bm, 25.48, 26.52, 0.22, 0.92, 17.24, 17.46, MAT_LIMESTONE)
    add_tj_box(bm, 26.98, 28.08, 0.22, 0.92, 17.24, 17.46, MAT_LIMESTONE)
    add_tj_box(bm, 25.44, 28.10, 0.92, 1.02, 17.18, 17.52, MAT_FRIEZE, bevel=0.012)
    # Molded Porch Entablature Architrave Beams (clean corner butt-joint at X=25.54!)
    add_tj_box(bm, 24.96, 25.54, col_h, col_h + 0.40, 13.88, 17.64, MAT_LIMESTONE)
    add_tj_box(bm, 25.54, 28.12, col_h, col_h + 0.40, 17.08, 17.64, MAT_LIMESTONE)
    add_tj_molded_cornice(bm, "z", 24.96, 13.88, 17.64, col_h + 0.14, 0.28, proj_dir=-1, depth=0.20, with_dentils=False)
    add_tj_molded_cornice(bm, "x", 17.64, 24.96, 28.12, col_h + 0.14, 0.28, proj_dir=+1, depth=0.20, with_dentils=False)
    _add_lean_to_wedge(bm, fixed_z=17.36, thickness=0.40, x_low=25.02, x_high=28.12, y_base=col_h + 0.36, y_low=4.04, y_high=4.74, mat_idx=MAT_LIMESTONE)
    add_tj_tiled_roof_slope(
        bm, 24.74, 28.16, 13.56, 17.80, 4.02, 4.78,
        slope_axis="x", thickness=0.22, imbrex_spacing=0.48,
        with_rafters=True, rafter_spacing=1.05, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # 7. ASSIGN EXACT 0..1 UVs TO AQUAE SULIS HIPPOCAMP MOSAIC & FINALIZE V2 MESH!
    # ==========================================================================
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        if f.material_index == MAT_HIPPOCAMP:
            for loop in f.loops:
                co = loop.vert.co  # Blender coords: (tx, -tz, ty)
                tx = co.x
                tz = -co.y
                u = max(0.0, min(1.0, (tx - mx0) / (mx1 - mx0)))
                v = max(0.0, min(1.0, (tz - mz0) / (mz1 - mz0)))
                loop[uv_layer].uv = (u, v)

    obj = finalize_wing_v2(bm, "AsEastBathsWomens", uv_scale=0.28, special_uv_mats={MAT_HIPPOCAMP})

    # Explicitly mark sharp edges (> 36 deg or welded >2-face junctions) so flat masonry walls never bleed smooth normals!
    bm_s = bmesh.new()
    bm_s.from_mesh(obj.data)
    thresh = math.radians(36.0)
    for e in bm_s.edges:
        e.smooth = (len(e.link_faces) == 2 and e.calc_face_angle(0.0) <= thresh)
    bm_s.to_mesh(obj.data)
    bm_s.free()
    obj.data.update()
    return obj


def _audit_mesh(obj):
    """Strict watertightness, manifoldness, triangle count & Hippocamp UV audit."""
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj.data)
    open_edges = sum(1 for e in bm_chk.edges if len(e.link_faces) == 1)
    non_manif = sum(1 for e in bm_chk.edges if len(e.link_faces) > 2)
    uv_layer = bm_chk.loops.layers.uv.active
    h_us, h_vs = [], []
    for f in bm_chk.faces:
        if f.material_index == MAT_HIPPOCAMP and uv_layer is not None:
            for lp in f.loops:
                h_us.append(lp[uv_layer].uv[0])
                h_vs.append(lp[uv_layer].uv[1])
    bm_chk.free()

    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    uv_str = f"[{min(h_us):.2f}..{max(h_us):.2f}]x[{min(h_vs):.2f}..{max(h_vs):.2f}]" if h_us else "MISSING!"
    print(
        f"[AUDIT] {obj.name:22s} | tris={tris:6d} | open_edges={open_edges} | "
        f"non_manifold={non_manif} | hippocamp_uv={uv_str}"
    )
    if open_edges != 0:
        raise RuntimeError(f"Watertightness check FAILED: {open_edges} open boundary edges!")
    if not h_us or min(h_us) > 0.01 or max(h_us) < 0.99 or min(h_vs) > 0.01 or max(h_vs) < 0.99:
        raise RuntimeError(f"Hippocamp Mosaic UV check FAILED: {uv_str}")
    return tris, open_edges, non_manif


if __name__ == "__main__":
    reset_scene()
    obj = build_east_baths()
    _audit_mesh(obj)
    export_objects_glb([obj], "as_east_baths_womens.glb")
