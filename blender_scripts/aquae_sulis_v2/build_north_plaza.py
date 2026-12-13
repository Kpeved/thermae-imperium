#!/usr/bin/env python3
"""
aquae_sulis_v2/build_north_plaza.py — Museum-Grade 1:1 Blender 4.0 Builder for the
4th-Century AD North-East Civic Plaza, Freestanding 12-Column Corinthian Tholos &
L-Shaped Colonnaded Roman Market Shops at Aquae Sulis (Bath).

Matches spec.py Single Source of Truth & Bath Roman Baths Museum architectural scale model
(ref_model_north_tholos_east.png):
  - Exact bounds: X[-13.6..+28.0], Z[-52.0..-11.9]
  - Flagstone paved civic plaza with broad 3-step ceremonial terrace stairs along
    Z = -41.5..-39.5 and dwarf retaining wall bordering the Great Bath North terrace (Z = -12.0)
  - Freestanding 12-Column Corinthian Tholos centered at X = +6.5, Z = -26.5:
      * 3-step circular Bath-stone podium (R = 4.4m)
      * 12 tall fluted Corinthian columns (R = 3.5m, H = 5.4m) with 3D acanthus capitals
      * Circular carved entablature, frieze & 24-dentil cornice
      * Inward-facing 3D coffered circular saucer dome + gilded ceiling oculus boss
      * Conical 3D imbrex-ridged terracotta roof crowned by a sculpted bronze finial
      * Central fluted circular votive altar & bronze sacrificial bowl
  - L-Shaped Colonnaded Roman Market Shops (X[-13.6..-5.6], Z[-33.0..-15.5]):
      * Leaves Z = -40.2..-35.8 completely clear for the East Precinct Gateway!
      * Terracotta-tiled East-facing colonnade supported by Bath-stone columns
        (keeps walkway X[-10.0..-5.2] 100% open & walkable matching blueprint.ts!)
      * Perpendicular E-W gabled South L-return shop pavilion
      * Recessed timber-framed Roman tabernae shopfronts with masonry counters,
        wooden canopied market stalls, turned clay amphorae, hooped wine barrels
        & woven market baskets!

Run standalone:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/aquae_sulis_v2/build_north_plaza.py
"""

import math
import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS_DIR = os.path.dirname(_THIS_DIR)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import bmesh
from mathutils import Euler, Vector

from aquae_sulis_v2.spec import (
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_GYM_SAND,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_VAULT,
    MAT_VAULT_PLASTER,
    MAT_WEATHERED,
    MAT_WOOD,
    NP_X0,
    NP_X1,
    NP_Z0,
    NP_Z1,
    THOLOS_CX,
    THOLOS_CZ,
    THOLOS_R,
    add_tj_annular_ring,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_fluted_column,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_tiled_roof_slope,
    export_objects_glb,
    finalize_wing_v2,
    merge_bm,
    merge_bm_multimat,
    reset_scene,
    tj,
)


# ==============================================================================
# Watertight 3D Sculpting Primitives (0 Open Edges)
# ==============================================================================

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
    mat_idx=MAT_LIMESTONE,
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


def _add_tj_tube_curve(dst, pts_r, segs: int = 5, mat_idx=MAT_FRIEZE, closed_loop: bool = False):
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


# ==============================================================================
# 1. FREESTANDING 12-COLUMN CORINTHIAN THOLOS (X = +6.5, Z = -26.5, R = 4.4m)
# ==============================================================================

def _build_corinthian_tholos(bm, th_x: float, th_z: float):
    """
    Monumental Freestanding 12-Column Roman Corinthian Tholos in the NE Civic Plaza:
      - 3-stepped circular Bath-stone podium: R = 4.40m -> 4.12m -> 3.84m (Y = 0.0..0.54)
      - 12 tall fluted Corinthian columns at R = 3.50m, H = 5.40m (Y = 0.54..5.94) with 3D acanthus capitals
      - Circular molded architrave, carved frieze & 24-dentil circular cornice (Y = 5.94..6.92)
      - Inward-facing 3D coffered circular saucer dome (strictly inward inner normals!) + gilded oculus boss
      - Conical 3D imbrex-ridged terracotta roof (24 radial imbrex ribs + tiled step courses)
      - Sculpted antique bronze tripod & pinecone finial crowning the apex (Y = 9.56..10.62)
      - Central circular fluted limestone votive altar pedestal with turned bronze sacrificial basin
    """
    # 1. 3-Step Circular Bath-Stone Podium (R = 4.40m)
    add_tj_cyl(bm, th_x, 0.00, 0.18, th_z, THOLOS_R,        THOLOS_R,        28, MAT_WEATHERED)
    add_tj_cyl(bm, th_x, 0.18, 0.36, th_z, THOLOS_R - 0.28, THOLOS_R - 0.28, 28, MAT_WEATHERED)
    add_tj_cyl(bm, th_x, 0.36, 0.54, th_z, THOLOS_R - 0.56, THOLOS_R - 0.56, 28, MAT_LIMESTONE)
    add_tj_cyl(bm, th_x, 0.52, 0.56, th_z, 3.16,            3.16,            24, MAT_FLAGSTONE)

    # 2. Central Circular Fluted Stone Votive Altar Pedestal & Bronze Basin
    add_tj_cyl(bm, th_x, 0.54, 0.72, th_z, 0.86, 0.76, 16, MAT_WEATHERED)
    n_rad = 20  # 10 bold vertical flutes
    bm_pd = bmesh.new()
    rb, rt = [], []
    for i in range(n_rad):
        a = 2.0 * math.pi * i / n_rad
        r = 0.56 if (i % 2 == 0) else 0.50
        rb.append(bm_pd.verts.new(tj(th_x + r * math.cos(a), 0.72, th_z + r * math.sin(a))))
        rt.append(bm_pd.verts.new(tj(th_x + r * math.cos(a), 1.62, th_z + r * math.sin(a))))
    for i in range(n_rad):
        ni = (i + 1) % n_rad
        bm_pd.faces.new((rb[i], rb[ni], rt[ni], rt[i]))
    bm_pd.faces.new(list(reversed(rb)))
    bm_pd.faces.new(rt)
    merge_bm(bm, bm_pd, MAT_LIMESTONE)
    add_tj_lathe(bm, th_x, th_z, [(0.56, 1.62), (0.70, 1.74), (0.68, 1.82)], segs=14, mat_idx=MAT_FRIEZE)
    add_tj_lathe(bm, th_x, th_z, [(0.26, 1.82), (0.18, 1.87), (0.44, 1.98), (0.40, 2.00), (0.20, 1.92), (0.01, 1.94)], segs=12, mat_idx=MAT_BRONZE)

    # 3. 12 Tall Fluted Corinthian Columns (R = 3.50m, H = 5.40m -> Y = 0.54 .. 5.94)
    col_r_ring = 3.50
    col_y0 = 0.54
    col_h = 5.40
    col_top = col_y0 + col_h  # 5.94
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        add_tj_fluted_column(
            bm,
            th_x + col_r_ring * math.cos(ang),
            col_y0,
            th_z + col_r_ring * math.sin(ang),
            col_h,
            r_bot=0.26,
            r_top=0.215,
            flutes=14,
            detail="high",
        )

    # 4. Circular Carved Entablature, Frieze & 24-Dentil Cornice (Y = 5.94 .. 6.92)
    add_tj_annular_ring(bm, th_x, th_z, col_top,        col_top + 0.28, 3.16, 3.78, 28, 0.0, 2.0 * math.pi, MAT_LIMESTONE)
    add_tj_annular_ring(bm, th_x, th_z, col_top + 0.28, col_top + 0.62, 3.16, 3.75, 28, 0.0, 2.0 * math.pi, MAT_FRIEZE)
    # 24 projecting 3D stone dentil blocks around the circular cornice
    for i in range(24):
        da = 2.0 * math.pi * (i + 0.5) / 24.0
        add_tj_annular_ring(bm, th_x, th_z, col_top + 0.64, col_top + 0.78, 3.73, 3.92, 1, da - 0.055, da + 0.055, MAT_FRIEZE)
    add_tj_annular_ring(bm, th_x, th_z, col_top + 0.78, col_top + 0.98, 3.10, 4.02, 28, 0.0, 2.0 * math.pi, MAT_LIMESTONE)

    # 5. Inward-Facing 3D Coffered Circular Interior Saucer Dome (100% watertight under roof!)
    dome_y0 = col_top + 0.60  # 6.54
    r_in, h_in = 3.16, 1.88
    r_out, h_out = 3.34, 2.04
    u_segs, v_steps = 20, 5

    bm_dome = bmesh.new()
    in_rings, out_rings = [], []
    for v in range(v_steps):
        phi = 0.5 * math.pi * (v / v_steps)
        cp, sp = math.cos(phi), math.sin(phi)
        ri, ro = [], []
        for u in range(u_segs):
            a = 2.0 * math.pi * u / u_segs
            ca, sa = math.cos(a), math.sin(a)
            ri.append(bm_dome.verts.new(tj(th_x + r_in * cp * ca,  dome_y0 + h_in * sp,  th_z + r_in * cp * sa)))
            ro.append(bm_dome.verts.new(tj(th_x + r_out * cp * ca, dome_y0 + h_out * sp, th_z + r_out * cp * sa)))
        in_rings.append(ri)
        out_rings.append(ro)
    pole_in = bm_dome.verts.new(tj(th_x, dome_y0 + h_in, th_z))
    pole_out = bm_dome.verts.new(tj(th_x, dome_y0 + h_out, th_z))

    for v in range(v_steps - 1):
        for u in range(u_segs):
            nu = (u + 1) % u_segs
            fi = bm_dome.faces.new((in_rings[v][u], in_rings[v + 1][u], in_rings[v + 1][nu], in_rings[v][nu]))
            fi.material_index = MAT_VAULT
            fo = bm_dome.faces.new((out_rings[v][u], out_rings[v][nu], out_rings[v + 1][nu], out_rings[v + 1][u]))
            fo.material_index = MAT_LIMESTONE
    for u in range(u_segs):
        nu = (u + 1) % u_segs
        fi = bm_dome.faces.new((in_rings[-1][u], pole_in, in_rings[-1][nu]))
        fi.material_index = MAT_VAULT
        fo = bm_dome.faces.new((out_rings[-1][u], out_rings[-1][nu], pole_out))
        fo.material_index = MAT_LIMESTONE
        fb = bm_dome.faces.new((in_rings[0][u], in_rings[0][nu], out_rings[0][nu], out_rings[0][u]))
        fb.material_index = MAT_LIMESTONE
    merge_bm_multimat(bm, bm_dome)

    # 12 sculpted radial coffer ribs + 2 concentric coffer rings + gilded rosette oculus boss
    for i in range(12):
        a = 2.0 * math.pi * i / 12.0
        ca, sa = math.cos(a), math.sin(a)
        rib_pts = [
            (th_x + (r_in - 0.06) * math.cos(0.05 + 0.40 * math.pi * (vi / 3.0)) * ca,
             dome_y0 + (h_in - 0.05) * math.sin(0.05 + 0.40 * math.pi * (vi / 3.0)),
             th_z + (r_in - 0.06) * math.cos(0.05 + 0.40 * math.pi * (vi / 3.0)) * sa, 0.078)
            for vi in range(4)
        ]
        _add_tj_tube_curve(bm, rib_pts, segs=4, mat_idx=MAT_FRIEZE)
    for frac in (0.35, 0.68):
        phi_c = 0.5 * math.pi * frac
        rr_c, ry_c = r_in * math.cos(phi_c), dome_y0 + h_in * math.sin(phi_c)
        add_tj_annular_ring(bm, th_x, th_z, ry_c - 0.055, ry_c + 0.055, max(0.32, rr_c - 0.11), rr_c + 0.03, 20, 0.0, 2.0 * math.pi, MAT_FRIEZE)
    _add_tj_ellipsoid(bm, th_x, dome_y0 + h_in - 0.05, th_z, 0.32, 0.09, 0.32, u_segs=10, v_segs=3, mat_idx=MAT_GOLD)

    # 6. Conical 3D Imbrex-Ridged Terracotta Roof (R_eave = 4.22m, Y = 6.92 .. 9.62)
    roof_y0 = col_top + 0.98  # 6.92
    roof_y1 = 9.62
    roof_r0 = 4.22
    roof_r1 = 0.22
    roof_t = 0.20
    r_segs = 24

    bm_rf = bmesh.new()
    top_in, top_out, bot_in, bot_out = [], [], [], []
    for i in range(r_segs):
        a = 2.0 * math.pi * i / r_segs
        ca, sa = math.cos(a), math.sin(a)
        top_out.append(bm_rf.verts.new(tj(th_x + roof_r0 * ca, roof_y0,          th_z + roof_r0 * sa)))
        top_in.append( bm_rf.verts.new(tj(th_x + roof_r1 * ca, roof_y1,          th_z + roof_r1 * sa)))
        bot_out.append(bm_rf.verts.new(tj(th_x + roof_r0 * ca, roof_y0 - roof_t, th_z + roof_r0 * sa)))
        bot_in.append( bm_rf.verts.new(tj(th_x + roof_r1 * ca, roof_y1 - roof_t, th_z + roof_r1 * sa)))
    for i in range(r_segs):
        ni = (i + 1) % r_segs
        bm_rf.faces.new((top_out[i], top_out[ni], top_in[ni], top_in[i]))
        bm_rf.faces.new((bot_in[i], bot_in[ni], bot_out[ni], bot_out[i]))
        bm_rf.faces.new((top_out[i], bot_out[i], bot_out[ni], top_out[ni]))
    bm_rf.faces.new(top_in)
    bm_rf.faces.new(list(reversed(bot_in)))
    merge_bm(bm, bm_rf, MAT_ROOF_TILE)

    # 24 Radial 3D Half-Round Imbrex Roof Ribs + subtle horizontal terracotta tegula course rings!
    for i in range(24):
        a = 2.0 * math.pi * i / 24.0
        ca, sa = math.cos(a), math.sin(a)
        add_tj_beam_3d(
            bm,
            (th_x + (roof_r1 + 0.04) * ca, roof_y1 + 0.02, th_z + (roof_r1 + 0.04) * sa),
            (th_x + (roof_r0 + 0.04) * ca, roof_y0 + 0.02, th_z + (roof_r0 + 0.04) * sa),
            0.062, 0.064, MAT_ROOF_TILE,
        )
    # 3 subtle concentric terracotta tile lap-band rings (matches museum model tiled cone!)
    for t_ring in (0.25, 0.50, 0.75):
        rr = roof_r0 + (roof_r1 - roof_r0) * t_ring
        ry = roof_y0 + (roof_y1 - roof_y0) * t_ring
        add_tj_annular_ring(bm, th_x, th_z, ry - 0.03, ry + 0.03, rr - 0.08, rr + 0.05, 24, 0.0, 2.0 * math.pi, MAT_ROOF_TILE)

    # 7. Sculpted Antique Bronze Apex Finial (Tripod + Acanthus Urn + Pinecone Pigna, Y = 9.56 .. 10.62)
    add_tj_lathe(bm, th_x, th_z, [(0.34, 9.56), (0.26, 9.72), (0.18, 9.80)], segs=12, mat_idx=MAT_BRONZE)
    for i in range(3):
        a = 2.0 * math.pi * i / 3.0
        ca, sa = math.cos(a), math.sin(a)
        add_tj_beam_3d(bm, (th_x + 0.27 * ca, 9.66, th_z + 0.27 * sa), (th_x + 0.16 * ca, 10.02, th_z + 0.16 * sa), 0.028, 0.028, MAT_BRONZE)
    add_tj_lathe(bm, th_x, th_z, [(0.10, 9.78), (0.20, 9.96), (0.24, 10.16), (0.19, 10.36), (0.01, 10.62)], segs=12, mat_idx=MAT_BRONZE)
    # Gilded apex tip ring accent
    add_tj_annular_ring(bm, th_x, th_z, 9.92, 10.00, 0.18, 0.22, 12, 0.0, 2.0 * math.pi, MAT_GOLD)


# ==============================================================================
# 2. WATERTIGHT 3D ROMAN MARKET PROPS (Stalls, Amphorae, Barrels, Baskets)
# ==============================================================================

def _add_roman_amphora(bm, cx: float, y_base: float, cz: float, scale: float = 1.0, yaw: float = 0.0):
    """Turned Roman Dressel-20 clay amphora with twin curved loop handles & timber stopper."""
    profile = [
        (0.03 * scale, y_base),
        (0.08 * scale, y_base + 0.12 * scale),
        (0.20 * scale, y_base + 0.34 * scale),
        (0.22 * scale, y_base + 0.52 * scale),
        (0.14 * scale, y_base + 0.68 * scale),
        (0.075 * scale, y_base + 0.78 * scale),
        (0.078 * scale, y_base + 0.92 * scale),
        (0.115 * scale, y_base + 0.96 * scale),
        (0.082 * scale, y_base + 0.98 * scale),
    ]
    add_tj_lathe(bm, cx, cz, profile, segs=10, mat_idx=MAT_ROOF_TILE)
    # Cork / wooden stopper
    add_tj_cyl(bm, cx, y_base + 0.95 * scale, y_base + 1.02 * scale, cz, 0.068 * scale, 0.074 * scale, 8, MAT_WOOD)
    # Twin curved loop handles
    ca, sa = math.cos(yaw), math.sin(yaw)
    for sgn in (-1.0, 1.0):
        h_pts = [
            (cx + sgn * ca * 0.08 * scale, y_base + 0.88 * scale, cz + sgn * sa * 0.08 * scale, 0.022 * scale),
            (cx + sgn * ca * 0.19 * scale, y_base + 0.84 * scale, cz + sgn * sa * 0.19 * scale, 0.024 * scale),
            (cx + sgn * ca * 0.21 * scale, y_base + 0.70 * scale, cz + sgn * sa * 0.21 * scale, 0.024 * scale),
            (cx + sgn * ca * 0.15 * scale, y_base + 0.58 * scale, cz + sgn * sa * 0.15 * scale, 0.022 * scale),
        ]
        _add_tj_tube_curve(bm, h_pts, segs=4, mat_idx=MAT_ROOF_TILE)


def _add_wine_barrel(bm, cx: float, y_base: float, cz: float, scale: float = 1.0):
    """Watertight staved Roman oak wine barrel with 4 raised bronze/iron hoops."""
    h = 0.88 * scale
    r_end = 0.26 * scale
    r_mid = 0.34 * scale
    profile = [
        (r_end * 0.95, y_base),
        (r_end,        y_base + 0.04 * h),
        (r_mid * 0.94, y_base + 0.25 * h),
        (r_mid,        y_base + 0.50 * h),
        (r_mid * 0.94, y_base + 0.75 * h),
        (r_end,        y_base + 0.96 * h),
        (r_end * 0.92, y_base + h),
    ]
    add_tj_lathe(bm, cx, cz, profile, segs=12, mat_idx=MAT_WOOD)
    # 4 raised iron/bronze barrel hoops
    for frac, rf in ((0.12, 0.90), (0.34, 0.99), (0.66, 0.99), (0.88, 0.90)):
        r_h = r_mid * rf
        yh = y_base + frac * h
        add_tj_annular_ring(bm, cx, cz, yh - 0.022 * scale, yh + 0.022 * scale, r_h - 0.02, r_h + 0.018 * scale, 12, 0.0, 2.0 * math.pi, MAT_BRONZE)


def _add_woven_basket(bm, cx: float, y_base: float, cz: float, scale: float = 1.0, goods_mat=MAT_OPUS_RED):
    """Watertight woven Roman market basket filled with rounded produce/spices."""
    r0 = 0.18 * scale
    r1 = 0.26 * scale
    h = 0.32 * scale
    profile = [
        (r0,        y_base),
        (r0 * 1.15, y_base + 0.35 * h),
        (r1 * 0.96, y_base + 0.82 * h),
        (r1 * 1.06, y_base + 0.92 * h),
        (r1 * 0.98, y_base + h),
    ]
    add_tj_lathe(bm, cx, cz, profile, segs=10, mat_idx=MAT_GYM_SAND)
    # Woven rim roll + domed produce mound inside
    _add_tj_ellipsoid(bm, cx, y_base + h - 0.02 * scale, cz, r1 * 0.84, 0.11 * scale, r1 * 0.84, u_segs=8, v_segs=4, mat_idx=goods_mat)


def _add_wooden_market_stall(bm, cx: float, cz: float, canopy_mat=MAT_OPUS_RED):
    """
    Authentic Roman canopied wooden market stall facing East (+X) onto the Tholos plaza
    (matches the little market stalls in ref_model_north_tholos_east.png!).
    Footprint: 1.15m E-W x 2.10m N-S, stocked with amphorae & woven baskets!
    """
    x0, x1 = cx - 0.56, cx + 0.56
    z0, z1 = cz - 1.04, cz + 1.04

    # 4 corner timber posts (taller in West rear for sloped awning canopy!)
    post_r = 0.055
    for pz in (z0 + 0.08, z1 - 0.08):
        add_tj_box(bm, x0 + 0.04, x0 + 0.04 + 2 * post_r, 0.00, 2.32, pz - post_r, pz + post_r, MAT_WOOD)
        add_tj_box(bm, x1 - 0.04 - 2 * post_r, x1 - 0.04, 0.00, 2.02, pz - post_r, pz + post_r, MAT_WOOD)

    # Plank counter table + lower shelf + front wooden apron skirt
    add_tj_box(bm, x0, x1, 0.84, 0.92, z0, z1, MAT_WOOD)
    add_tj_box(bm, x0 + 0.06, x1 - 0.06, 0.28, 0.34, z0 + 0.06, z1 - 0.06, MAT_WOOD)
    add_tj_box(bm, x1 - 0.12, x1 - 0.04, 0.12, 0.84, z0 + 0.08, z1 - 0.08, MAT_WOOD)
    add_tj_box(bm, x0 + 0.04, x1 - 0.04, 0.12, 0.84, z0 + 0.06, z0 + 0.12, MAT_WOOD)
    add_tj_box(bm, x0 + 0.04, x1 - 0.04, 0.12, 0.84, z1 - 0.12, z1 - 0.06, MAT_WOOD)

    # Timber canopy purlins & sloped cloth/timber stall canopy (slopes East +X!)
    add_tj_box(bm, x0 + 0.02, x0 + 0.16, 2.24, 2.34, z0 - 0.10, z1 + 0.10, MAT_WOOD)
    add_tj_box(bm, x1 - 0.16, x1 - 0.02, 1.94, 2.04, z0 - 0.10, z1 + 0.10, MAT_WOOD)
    for pz in (z0 + 0.08, cz, z1 - 0.08):
        add_tj_beam_3d(bm, (x0 - 0.12, 2.36, pz), (x1 + 0.22, 1.98, pz), 0.045, 0.045, MAT_WOOD)

    # Sloped canopy awning slab + scalloped front valance strips
    bm_c = bmesh.new()
    ca_x0, ca_x1 = x0 - 0.16, x1 + 0.26
    ca_z0, ca_z1 = z0 - 0.14, z1 + 0.14
    y_w, y_e, ct = 2.42, 2.02, 0.08
    v00 = bm_c.verts.new(tj(ca_x0, y_w, ca_z0))
    v10 = bm_c.verts.new(tj(ca_x1, y_e, ca_z0))
    v11 = bm_c.verts.new(tj(ca_x1, y_e, ca_z1))
    v01 = bm_c.verts.new(tj(ca_x0, y_w, ca_z1))
    b00 = bm_c.verts.new(tj(ca_x0, y_w - ct, ca_z0))
    b10 = bm_c.verts.new(tj(ca_x1, y_e - ct, ca_z0))
    b11 = bm_c.verts.new(tj(ca_x1, y_e - ct, ca_z1))
    b01 = bm_c.verts.new(tj(ca_x0, y_w - ct, ca_z1))
    for q in [(v00, v01, v11, v10), (b00, b10, b11, b01), (v00, v10, b10, b00), (v11, v01, b01, b11), (v01, v00, b00, b01), (v10, v11, b11, b10)]:
        bm_c.faces.new(q)
    merge_bm(bm, bm_c, canopy_mat)
    # Front awning valance flap
    add_tj_box(bm, ca_x1 - 0.06, ca_x1, y_e - 0.26, y_e - ct + 0.01, ca_z0, ca_z1, canopy_mat)

    # Goods displayed atop counter & beside stall!
    _add_woven_basket(bm, cx + 0.12, 0.92, cz - 0.56, scale=0.92, goods_mat=MAT_OPUS_RED)
    _add_woven_basket(bm, cx + 0.10, 0.92, cz + 0.04, scale=0.88, goods_mat=MAT_GOLD)
    _add_woven_basket(bm, cx + 0.14, 0.92, cz + 0.62, scale=0.84, goods_mat=MAT_WEATHERED)
    _add_roman_amphora(bm, cx - 0.22, 0.92, cz + 0.52, scale=0.68, yaw=0.4)
    _add_roman_amphora(bm, cx - 0.26, 0.00, z1 + 0.32, scale=0.95, yaw=0.2)
    _add_wine_barrel(bm, cx - 0.20, 0.00, z0 - 0.42, scale=0.88)


# ==============================================================================
# 3. L-SHAPED COLONNADED ROMAN MARKET SHOPS (X[-13.6..-5.6], Z[-33.0..-15.5])
# ==============================================================================

def _build_l_shaped_market_shops(bm):
    """
    L-Shaped Colonnaded Roman Market Shops along West edge of NE Tholos Plaza
    (X[-13.6..-5.6], Z[-33.0..-15.5], leaving Z[-40.2..-35.8] completely clear for
    the East Precinct Gateway and keeping X[-10.0..-5.2] 100% open & walkable!):
      - Main N-S Colonnaded Shop Range (Z = -33.0 .. -19.8) facing East (+X) onto Tholos plaza
      - Perpendicular E-W Gabled South L-Return Pavilion (Z = -19.8 .. -15.5) matching
        ref_model_north_tholos_east.png
      - 5 recessed timber-framed Roman tabernae shopfronts with masonry counters,
        wooden stalls, clay amphorae, wine barrels & woven market baskets!
    """
    x_back = -13.56         # 4cm East of X=-13.60 -> zero coplanar z-fighting against Precinct/Spring wall!
    x_shop_front = -10.38   # leaves X[-10.0..-5.2] completely open walkway!
    x_col = -5.85           # East colonnade line
    z_north = -33.00
    z_split = -19.80        # junction between Main N-S range & South L-return gable wing
    z_south = -15.50

    col_y0 = 0.12
    col_h = 3.56            # column top = 3.68m
    ent_y0, ent_y1 = 3.68, 4.18
    wall_back_h = 5.72

    # 1. Rear Stone Backing Wall abutting Temple Precinct & Sacred Spring East walls (X = -13.56..-13.12)
    add_tj_box(bm, x_back, x_back + 0.44, 0.00, wall_back_h, z_north, z_south, MAT_LIMESTONE)

    # 2. North End Gable Wall (Z = -33.00..-32.55) with sloped stone gable triangle closing the lean-to roof!
    add_tj_box(bm, x_back + 0.45, x_col + 0.25, 0.00, ent_y1, z_north, z_north + 0.45, MAT_LIMESTONE)
    bm_ng = bmesh.new()
    v0 = bm_ng.verts.new(tj(x_back + 0.45, ent_y1, z_north))
    v1 = bm_ng.verts.new(tj(x_col + 0.25,  ent_y1, z_north))
    v2 = bm_ng.verts.new(tj(x_back + 0.45, wall_back_h - 0.04, z_north))
    w0 = bm_ng.verts.new(tj(x_back + 0.45, ent_y1, z_north + 0.45))
    w1 = bm_ng.verts.new(tj(x_col + 0.25,  ent_y1, z_north + 0.45))
    w2 = bm_ng.verts.new(tj(x_back + 0.45, wall_back_h - 0.04, z_north + 0.45))
    for poly in [(v0, v1, v2), (w1, w0, w2), (v0, w0, w1, v1), (v1, w1, w2, v2), (v2, w2, w0, v0)]:
        bm_ng.faces.new(poly)
    merge_bm(bm, bm_ng, MAT_LIMESTONE)

    # 3. Recessed Timber-Framed Roman Tabernae Shopfronts (X = -13.15 .. -10.38, Z = -32.55 .. -15.50)
    # Divided into 5 authentic shop bays (4 in N-S wing + 1 in South L-return!)
    shop_bays = [
        (-32.55, -29.40),
        (-29.40, -26.20),
        (-26.20, -23.00),
        (-23.00, -19.80),
        (-19.80, -15.92),
    ]
    # South rear shop end wall (strictly inside shop zone X[-13.6..-10.22], leaves portico open!)
    add_tj_box(bm, x_back + 0.45, x_shop_front + 0.16, 0.00, ent_y1, z_south, z_south + 0.42, MAT_LIMESTONE)

    # Continuous upper plaster wall above shop openings (Y = 2.84 .. wall_back_h - 0.45)
    add_tj_box(bm, x_shop_front - 0.34, x_shop_front, 2.84, 4.95, z_north + 0.45, z_south + 0.42, MAT_LIMESTONE)

    for idx, (bz0, bz1) in enumerate(shop_bays):
        bm_mid = 0.5 * (bz0 + bz1)
        # Interior masonry shop partition walls (between shop bays)
        if idx > 0:
            add_tj_box(bm, x_back + 0.45, x_shop_front, 0.00, 4.85, bz0 - 0.16, bz0 + 0.16, MAT_LIMESTONE)
        # Interior red opus signinum / weathered plaster back shop wall & wooden display shelf
        add_tj_box(bm, x_back + 0.45, x_back + 0.54, 0.00, 0.85, bz0 + 0.18, bz1 - 0.18, MAT_WEATHERED)
        add_tj_box(bm, x_back + 0.45, x_back + 0.54, 0.85, 3.40, bz0 + 0.18, bz1 - 0.18, MAT_OPUS_RED)
        add_tj_box(bm, x_back + 0.54, x_back + 1.02, 1.48, 1.56, bz0 + 0.28, bz1 - 0.28, MAT_WOOD)
        add_tj_box(bm, x_back + 0.54, x_back + 1.02, 2.18, 2.26, bz0 + 0.28, bz1 - 0.28, MAT_WOOD)

        # Timber-framed shopfront posts, heavy lintel beam & transom timber grilles!
        add_tj_box(bm, x_shop_front - 0.28, x_shop_front + 0.04, 0.00, 2.84, bz0 + 0.12, bz0 + 0.32, MAT_WOOD)
        add_tj_box(bm, x_shop_front - 0.28, x_shop_front + 0.04, 0.00, 2.84, bz1 - 0.32, bz1 - 0.12, MAT_WOOD)
        add_tj_box(bm, x_shop_front - 0.32, x_shop_front + 0.08, 2.68, 2.90, bz0 + 0.10, bz1 - 0.10, MAT_WOOD)
        # Upper transom wooden mullions (Y = 2.24 .. 2.68)
        add_tj_box(bm, x_shop_front - 0.22, x_shop_front - 0.02, 2.18, 2.28, bz0 + 0.28, bz1 - 0.28, MAT_WOOD)
        for m_i in range(1, 4):
            mz = bz0 + 0.28 + (bz1 - bz0 - 0.56) * (m_i / 4.0)
            add_tj_box(bm, x_shop_front - 0.16, x_shop_front - 0.06, 2.28, 2.68, mz - 0.04, mz + 0.04, MAT_WOOD)

        # Recessed stone merchant counter (thermopolium / display counter inside bay, leaves doorway gap!)
        cnt_z0 = bz0 + 0.34
        cnt_z1 = bz1 - 1.18  # leaves 0.90m clear shopkeeper entry on South side of each bay
        add_tj_box(bm, x_shop_front - 0.96, x_shop_front - 0.12, 0.00, 0.92, cnt_z0, cnt_z1, MAT_WEATHERED)
        add_tj_box(bm, x_shop_front - 1.04, x_shop_front - 0.04, 0.92, 1.02, cnt_z0 - 0.04, cnt_z1 + 0.04, MAT_LIMESTONE)

        # Stock each shop bay with turned amphorae, wine barrels & woven baskets!
        cnt_cz = 0.5 * (cnt_z0 + cnt_z1)
        if idx % 2 == 0:
            _add_woven_basket(bm, x_shop_front - 0.52, 1.02, cnt_cz - 0.35, scale=0.86, goods_mat=MAT_OPUS_RED)
            _add_woven_basket(bm, x_shop_front - 0.48, 1.02, cnt_cz + 0.32, scale=0.82, goods_mat=MAT_GOLD)
            _add_roman_amphora(bm, x_shop_front - 0.18, 0.00, bz1 - 0.62, scale=0.92, yaw=0.3)
            _add_roman_amphora(bm, x_shop_front - 0.62, 0.00, bz1 - 0.48, scale=0.84, yaw=1.1)
            _add_wine_barrel(bm, x_back + 1.45, 0.00, bm_mid, scale=0.95)
        else:
            _add_roman_amphora(bm, x_shop_front - 0.46, 1.02, cnt_cz - 0.25, scale=0.64, yaw=0.0)
            _add_woven_basket(bm, x_shop_front - 0.52, 1.02, cnt_cz + 0.36, scale=0.88, goods_mat=MAT_WEATHERED)
            _add_wine_barrel(bm, x_shop_front - 0.35, 0.00, bz1 - 0.68, scale=0.86)
            _add_roman_amphora(bm, x_back + 1.35, 0.00, bz0 + 0.72, scale=0.98, yaw=0.6)
            _add_roman_amphora(bm, x_back + 1.55, 0.00, bz0 + 1.25, scale=0.90, yaw=-0.4)

    # 4. East-Facing Bath-Stone Market Colonnade & South L-Return Columns!
    # Stylobate curb under East colonnade (with clean flat paving across walkway X[-10.0..-6.15]!)
    add_tj_box(bm, x_col - 0.30, x_col + 0.30, 0.00, col_y0, z_north, z_south, MAT_WEATHERED)
    # Stone drainage gutter just East of the market colonnade
    add_tj_box(bm, x_col + 0.44, x_col + 0.62, -0.01, 0.025, z_north, z_south, MAT_WEATHERED)

    # 6 Main N-S colonnade columns along X = -5.85 (Z = -32.6 .. -19.85) + corner & South L-return column!
    m_col_zs = (-32.45, -29.92, -27.39, -24.86, -22.33, -19.80, -15.85)
    for cz in m_col_zs:
        add_tj_fluted_column(bm, x_col, col_y0, cz, col_h, r_bot=0.22, r_top=0.185, flutes=10, detail="medium")
        # Overhead cedar tie beams spanning from colonnade back to shopfront
        add_tj_box(bm, x_shop_front, x_col, 3.84, 4.04, cz - 0.10, cz + 0.10, MAT_WOOD)
    # Mid-South L-return column at (X = -8.10, Z = -15.85) keeping X[-10.0..-5.8] open!
    add_tj_fluted_column(bm, -8.10, col_y0, -15.85, col_h, r_bot=0.22, r_top=0.185, flutes=10, detail="medium")
    add_tj_box(bm, -10.38, x_col + 0.30, 0.00, col_y0, -16.15, -15.55, MAT_WEATHERED)

    # Continuous Molded Stone Entablature & Dentilled Cornice along East front + South L-return
    add_tj_box(bm, x_col - 0.26, x_col + 0.26, ent_y0, ent_y0 + 0.24, z_north + 0.10, z_south - 0.10, MAT_LIMESTONE)
    add_tj_box(bm, x_col - 0.24, x_col + 0.24, ent_y0 + 0.24, ent_y1, z_north + 0.10, z_south - 0.10, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "z", x_col + 0.24, z_north, z_south, ent_y0 + 0.24, 0.26, proj_dir=+1, depth=0.20, with_dentils=True, dentil_spacing=0.72)

    # South L-return entablature beam (X = -10.38 .. -5.60, Z = -15.85)
    add_tj_box(bm, x_shop_front - 0.10, x_col + 0.26, ent_y0, ent_y0 + 0.24, -16.11, -15.59, MAT_LIMESTONE)
    add_tj_box(bm, x_shop_front - 0.10, x_col + 0.24, ent_y0 + 0.24, ent_y1, -16.09, -15.61, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "x", -15.61, x_shop_front, x_col + 0.26, ent_y0 + 0.24, 0.26, proj_dir=+1, depth=0.20, with_dentils=True, dentil_spacing=0.72)

    # 5. Main N-S Pitched 3D Imbrex-Ridged Terracotta Lean-To Roof (Z = -33.10 .. -19.72)
    add_tj_tiled_roof_slope(
        bm, x_back + 0.04, x_col + 0.54, z_north - 0.12, z_split + 0.08,
        5.68, ent_y1 + 0.02,
        slope_axis="x", thickness=0.22, imbrex_spacing=0.76,
        with_rafters=True, rafter_spacing=1.60, with_eaves=True, with_ridge=False,
    )

    # 6. South L-Return Wing Perpendicular E-W Pitched Terracotta Gable Roof (Z = -19.92 .. -15.36)!
    # Literally reproduces the L-shaped market wing roof silhouette in ref_model_north_tholos_east.png!
    l_cz = 0.5 * (z_split + z_south)  # -17.65
    l_hw = 0.5 * (z_south - z_split) + 0.26  # 2.41m
    l_ridge_y = 5.86
    l_eave_y = ent_y1 + 0.04

    # East-facing & West-backing stone gable triangles under the South L-return roof
    bm_lg = bmesh.new()
    e_x, w_x = x_col + 0.22, x_col - 0.16
    ef0 = bm_lg.verts.new(tj(e_x, ent_y1, l_cz - l_hw + 0.22))
    ef1 = bm_lg.verts.new(tj(e_x, ent_y1, l_cz + l_hw - 0.22))
    ef2 = bm_lg.verts.new(tj(e_x, l_ridge_y - 0.14, l_cz))
    eb0 = bm_lg.verts.new(tj(w_x, ent_y1, l_cz - l_hw + 0.22))
    eb1 = bm_lg.verts.new(tj(w_x, ent_y1, l_cz + l_hw - 0.22))
    eb2 = bm_lg.verts.new(tj(w_x, l_ridge_y - 0.14, l_cz))
    for poly in [(ef1, ef0, ef2), (eb0, eb1, eb2), (eb0, ef0, ef1, eb1), (eb1, ef1, ef2, eb2), (eb2, ef2, ef0, eb0)]:
        bm_lg.faces.new(poly)
    merge_bm(bm, bm_lg, MAT_LIMESTONE)

    # Raking stone cornice trim on East gable of South L-return
    for sgn in (-1.0, 1.0):
        add_tj_beam_3d(bm, (e_x + 0.08, l_eave_y + 0.04, l_cz + sgn * (l_hw - 0.14)), (e_x + 0.08, l_ridge_y + 0.02, l_cz), 0.12, 0.08, MAT_FRIEZE)

    # Two pitched 3D imbrex terracotta slopes (North & South slopes of L-return gable roof)
    add_tj_tiled_roof_slope(
        bm, x_back + 0.04, x_col + 0.42, l_cz - l_hw, l_cz,
        l_eave_y, l_ridge_y,
        slope_axis="z", thickness=0.22, imbrex_spacing=0.72,
        with_rafters=True, rafter_spacing=1.50, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, x_back + 0.04, x_col + 0.42, l_cz, l_cz + l_hw,
        l_ridge_y, l_eave_y,
        slope_axis="z", thickness=0.22, imbrex_spacing=0.72,
        with_rafters=True, rafter_spacing=1.50, with_eaves=True, with_ridge=False,
    )

    # 7. Wooden Canopied Roman Market Stalls on Plaza Apron in Front of Colonnade!
    # (Matches the market carts/stalls visible right outside the Market Shops in ref_model_north_tholos_east.png!)
    _add_wooden_market_stall(bm, -4.35, -28.90, canopy_mat=MAT_OPUS_RED)
    _add_wooden_market_stall(bm, -4.35, -22.10, canopy_mat=MAT_VAULT_PLASTER)

    # Extra plaza-side amphora rack & wine barrels grouped neatly by the South L-return corner!
    _add_wine_barrel(bm, -4.75, 0.00, -16.90, scale=0.96)
    _add_wine_barrel(bm, -4.65, 0.00, -16.10, scale=0.88)
    _add_roman_amphora(bm, -4.55, 0.00, -18.00, scale=1.02, yaw=0.5)
    _add_roman_amphora(bm, -4.25, 0.00, -17.55, scale=0.92, yaw=-0.3)
    _add_woven_basket(bm, -4.20, 0.00, -18.55, scale=1.08, goods_mat=MAT_GOLD)


# ==============================================================================
# 4. MAIN WING BUILDER: NORTH-EAST CIVIC PLAZA & THOLOS (v2)
# ==============================================================================

def _apply_v2_plaza_uvs(mesh, auto_smooth_deg: float = 42.0):
    """Applies crisp per-material world UVs & auto-smooth edge angles."""
    uv_layer = mesh.uv_layers.get("UVMap") or mesh.uv_layers.active or mesh.uv_layers.new(name="UVMap")
    mesh.uv_layers.active = uv_layer
    verts = mesh.vertices
    mats = mesh.materials

    mat_scales = {
        "BathLimestone": 0.34,
        "BathWeatheredStone": 0.36,
        "BathFlagstone": 0.30,
        "BathOpusSigninum": 0.38,
        "BathCofferedVault": 0.32,
        "BathTerracottaRoof": 0.44,
        "BathCarvedFrieze": 0.45,
        "AntiqueBronze": 0.65,
        "GildedGold": 0.65,
        "BathCedarWood": 0.55,
        "BathVaultPlaster": 0.32,
        "BathGymSand": 0.55,
    }

    for poly in mesh.polygons:
        m_name = mats[poly.material_index].name if poly.material_index < len(mats) else ""
        scale = mat_scales.get(m_name, 0.34)
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = verts[mesh.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay and ax >= az:
                u = (co.y if n.x >= 0 else -co.y) * scale
                v = co.z * scale
            else:
                u = (co.x if n.y < 0 else -co.x) * scale
                v = co.z * scale
            uv_layer.data[li].uv = (u, v)

    bm_chk = bmesh.new()
    bm_chk.from_mesh(mesh)
    thresh = math.radians(auto_smooth_deg)
    for e in bm_chk.edges:
        e.smooth = (len(e.link_faces) == 2 and e.calc_face_angle(0.0) <= thresh)
    bm_chk.to_mesh(mesh)
    bm_chk.free()
    if hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(auto_smooth_deg)
    mesh.validate(verbose=False)
    mesh.update()


def build_north_plaza():
    bm = bmesh.new()

    # ==========================================================================
    # A. FLAGSTONE PAVED CIVIC PLAZA + BROAD 3-STEP CEREMONIAL TERRACE STAIRS
    #    Exact bounds: X[-13.6..+28.0], Z[-52.0..-11.9]
    # ==========================================================================
    # 1. Main Raised Civic Plaza Platform (Z = -39.5 .. -11.9, Y = 0.00)
    add_tj_box(bm, NP_X0, NP_X1, -0.38, 0.00, -39.50, NP_Z1, MAT_FLAGSTONE)

    # Flat ceremonial threshold apron directly outside East Precinct Gateway (X[-13.6..-11.4], Z[-40.4..-39.5])
    # so walking out of East Precinct Gateway (Z[-40.2..-35.8]) is 100% flush!
    add_tj_box(bm, NP_X0, -11.40, -0.38, 0.00, -40.40, -39.50, MAT_FLAGSTONE)

    # 2. Broad 3-Step Ceremonial Terrace Stairs along Z = -41.5 .. -39.5 (matching ref_model_north_tholos_east.png!)
    # Gentle 0.06m drop per step (0.18m total) = razor-sharp 3-step visual line AND 100% smooth for blueprint.ts!
    step_specs = [
        (-40.16, -39.50, -0.06),  # Step 1 (top riser from Y=0.00 -> -0.06)
        (-40.83, -40.16, -0.12),  # Step 2 (Y=-0.06 -> -0.12)
        (-41.50, -40.83, -0.18),  # Step 3 (Y=-0.12 -> -0.18)
    ]
    for s_idx, (sz0, sz1, sy_top) in enumerate(step_specs):
        # Start East of gateway threshold apron on step 1, full width on steps 2 & 3
        sx0 = -11.40 if s_idx == 0 else NP_X0
        add_tj_box(bm, sx0, NP_X1, -0.44, sy_top - 0.025, sz0, sz1, MAT_WEATHERED)
        add_tj_box(bm, sx0, NP_X1, sy_top - 0.025, sy_top, sz0 - 0.02, sz1, MAT_LIMESTONE)

    # 3. Lower Northern Civic Esplanade (Z = -52.0 .. -41.5, Y = -0.18)
    add_tj_box(bm, NP_X0, NP_X1, -0.54, -0.18, NP_Z0, -41.50, MAT_FLAGSTONE)

    # Crisp dressed Bath-stone paving curb frames along outer East & North plaza borders
    add_tj_box(bm, NP_X1 - 0.36, NP_X1, -0.38, 0.05, -39.50, NP_Z1, MAT_WEATHERED)
    add_tj_box(bm, NP_X1 - 0.36, NP_X1, -0.54, -0.13, NP_Z0, -41.50, MAT_WEATHERED)
    add_tj_box(bm, NP_X0, NP_X1, -0.54, -0.13, NP_Z0, NP_Z0 + 0.36, MAT_WEATHERED)

    # Ceremonial Bath-stone paving border framing the Tholos forecourt square
    add_tj_box(bm, THOLOS_CX - 6.20, THOLOS_CX + 6.20, -0.01, 0.022, THOLOS_CZ - 6.20, THOLOS_CZ - 5.98, MAT_WEATHERED)
    add_tj_box(bm, THOLOS_CX - 6.20, THOLOS_CX + 6.20, -0.01, 0.022, THOLOS_CZ + 5.98, THOLOS_CZ + 6.20, MAT_WEATHERED)
    add_tj_box(bm, THOLOS_CX - 6.20, THOLOS_CX - 5.98, -0.01, 0.022, THOLOS_CZ - 5.98, THOLOS_CZ + 5.98, MAT_WEATHERED)
    add_tj_box(bm, THOLOS_CX + 5.98, THOLOS_CX + 6.20, -0.01, 0.022, THOLOS_CZ - 5.98, THOLOS_CZ + 5.98, MAT_WEATHERED)

    # ==========================================================================
    # B. DWARF RETAINING WALL BORDERING THE GREAT BATH NORTH TERRACE (Z = -12.0)
    # ==========================================================================
    dw_z0, dw_z1 = -12.24, -11.90
    add_tj_box(bm, NP_X0, NP_X1, 0.00, 0.18, dw_z0 - 0.06, dw_z1, MAT_WEATHERED)
    add_tj_box(bm, NP_X0, NP_X1, 0.18, 0.66, dw_z0, dw_z1, MAT_LIMESTONE)
    add_tj_box(bm, NP_X0, NP_X1, 0.66, 0.78, dw_z0 - 0.08, dw_z1 + 0.04, MAT_FRIEZE)

    # Rhythmic carved stone terminal piers & plaza stone seating benches along the South terrace border!
    for px in (-13.20, -5.60, -3.20, 3.20, 12.60, 16.00, 22.80, 27.60):
        add_tj_box(bm, px - 0.28, px + 0.28, 0.00, 0.92, dw_z0 - 0.10, dw_z1 + 0.04, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.34, px + 0.34, 0.92, 1.04, dw_z0 - 0.14, dw_z1 + 0.08, MAT_FRIEZE)
    # Carved Bath-stone civic benches tucked cleanly North of the dwarf wall (clear of Great Bath exedrae!)
    for bx in (0.0, 14.3, 25.2):
        add_tj_box(bm, bx - 1.15, bx + 1.15, 0.44, 0.54, dw_z0 - 0.66, dw_z0 - 0.12, MAT_LIMESTONE)
        for lx in (-0.88, 0.88):
            add_tj_box(bm, bx + lx - 0.11, bx + lx + 0.11, 0.00, 0.44, dw_z0 - 0.62, dw_z0 - 0.16, MAT_FRIEZE)

    # ==========================================================================
    # C. FREESTANDING 12-COLUMN CORINTHIAN THOLOS (X = +6.5, Z = -26.5)
    # ==========================================================================
    _build_corinthian_tholos(bm, THOLOS_CX, THOLOS_CZ)

    # ==========================================================================
    # D. L-SHAPED COLONNADED ROMAN MARKET SHOPS (X[-13.6..-5.6], Z[-33.0..-15.5])
    # ==========================================================================
    _build_l_shaped_market_shops(bm)

    # ==========================================================================
    # E. CIVIC PLAZA STREET ACCENTS (Roman Milestone Stele & Stone Bollards)
    # ==========================================================================
    # Inscribed Aquae Sulis civic milestone / boundary cippus beside the North-East terrace steps
    ms_x, ms_z = 21.8, -36.8
    add_tj_box(bm, ms_x - 0.52, ms_x + 0.52, 0.00, 0.24, ms_z - 0.52, ms_z + 0.52, MAT_WEATHERED)
    add_tj_cyl(bm, ms_x, 0.24, 1.88, ms_z, 0.26, 0.23, 12, MAT_LIMESTONE)
    add_tj_lathe(bm, ms_x, ms_z, [(0.23, 1.88), (0.30, 1.98), (0.28, 2.08), (0.04, 2.22)], segs=12, mat_idx=MAT_FRIEZE)

    # Finalize with all 17 Aquae Sulis v2 materials & crisp world UVs!
    obj = finalize_wing_v2(bm, "AsNorthPlazaTholos", uv_scale=0.34)
    _apply_v2_plaza_uvs(obj.data, auto_smooth_deg=42.0)
    return obj


def audit_mesh(obj):
    """Audits open boundary edges, non-manifold edges, degenerate faces, and exact tri count."""
    bm_a = bmesh.new()
    bm_a.from_mesh(obj.data)
    open_edges = sum(1 for e in bm_a.edges if len(e.link_faces) == 1)
    wire_edges = sum(1 for e in bm_a.edges if len(e.link_faces) == 0)
    non_manif = sum(1 for e in bm_a.edges if len(e.link_faces) > 2)
    deg_faces = sum(1 for f in bm_a.faces if f.calc_area() < 1e-7)
    n_verts = len(bm_a.verts)
    n_faces = len(bm_a.faces)
    bm_a.free()
    obj.data.calc_loop_triangles()
    n_tris = len(obj.data.loop_triangles)
    print(
        f"[AUDIT] {obj.name}: tris={n_tris} | verts={n_verts} | faces={n_faces} | "
        f"open_boundary_edges={open_edges} | wire_edges={wire_edges} | "
        f"non_manifold_edges={non_manif} | degenerate_faces={deg_faces}"
    )
    return n_tris, open_edges, non_manif


def main():
    reset_scene()
    obj = build_north_plaza()
    n_tris, open_edges, non_manif = audit_mesh(obj)
    export_objects_glb([obj], "as_north_plaza_tholos.glb")
    if open_edges != 0 or non_manif != 0:
        print(f"[WARNING] Topology check flagged open_edges={open_edges}, non_manif={non_manif}!")


if __name__ == "__main__":
    main()
