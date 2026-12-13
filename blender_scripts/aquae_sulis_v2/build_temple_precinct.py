#!/usr/bin/env python3
"""
aquae_sulis_v2/build_temple_precinct.py — Museum-Grade 1:1 Blender 4.0 Builder for the
4th-Century AD Temple Sanctuary of Sulis Minerva at Aquae Sulis (Bath).

Matches spec.py Single Source of Truth & Bath Roman Baths Museum architectural scale model:
  - Exact bounds: X[-54.0..-13.6], Z[-56.0..-24.2]
  - Massive U-shaped Colonnaded Outer Precinct Peristyle (North, West, South porticoes)
    with tall Bath-stone perimeter parapet walls, continuous inward-facing fluted colonnades,
    molded dentilled entablatures, and 45-deg mitered 3D imbrex-ridged terracotta lean-to roofs
  - East Precinct Wall (X = -13.6, Z[-56.0..-24.2]) with Monumental East Precinct Triumphal
    Gateway (Z[-40.2..-35.8], Y=0..4.6+ clear) opening cleanly onto the NE Tholos Plaza
  - Clear South boundary along Sacred Spring (X[-25.6..-13.6], Z = -24.2) left open for
    the Sacred Spring's Monumental Pedimented Entrance (X[-21.2..-18.0])
  - Temple of Sulis Minerva (centered Z = -38.0, facing East +X):
      * Elevated 2.2m podium (X[-43.2..-31.2], Z[-43.2..-32.8]) + walkable 10-step East
        stairway (X[-31.2..-28.0], Z[-42.0..-34.0])
      * 4 tall fluted Corinthian front columns (X = -32.0, H = 7.2m), 2 side return columns,
        engaged cella pilasters, molded cornice & 3D high-relief bearded Bath Gorgon Pediment
        (Winged Victories, Tritons, oak wreath, owl, helmets & 4 palmette acroteria)
      * Pitched 3D terracotta imbrex gable roof
      * Open bronze-studded cedar cella doors revealing the sculpted draped Gilded Sulis
        Minerva cult statue on her carved plinth at (-39.8, 2.2, -38.0)
  - 2nd-Century Flanking Side Chapels:
      * North Side Chapel (X[-31.8..-27.6], Z[-45.8..-42.6])
      * South Side Chapel (X[-31.8..-27.6], Z[-33.4..-30.2])
  - Great Sacrificial Altar centered at (-21.5, 0.0, -38.0) on stepped podium with carved
    Four-Gods relief panels, bolster pulvini & bronze fire-basin
  - Facade of the Four Seasons (X[-28.5..-21.0], Z[-51.4..-47.2], facing South +Z):
    pedimented Bath-stone shrine with 4 fluted pilasters, 4 carved Season niches, 3D Luna
    medallion pediment & pitched terracotta gable roof
  - Quadrangular Monument (X[-19.2..-14.4], Z[-34.0..-29.2]): square open-roofed walled
    sacred monument with 4 mitered inward-sloping terracotta-tiled parapet copings

Run standalone:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/aquae_sulis_v2/build_temple_precinct.py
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
    ALTAR_CX,
    ALTAR_CZ,
    DOORWAYS,
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_GORGON,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_VAULT,
    MAT_VAULT_PLASTER,
    MAT_WEATHERED,
    MAT_WOOD,
    SS_X0,
    TEMPLE_CZ,
    TEMPLE_PODIUM_X0,
    TEMPLE_PODIUM_X1,
    TEMPLE_PODIUM_Y,
    TEMPLE_PODIUM_Z0,
    TEMPLE_PODIUM_Z1,
    TEMPLE_STEPS_X1,
    TP_OUTER_X0,
    TP_OUTER_X1,
    TP_OUTER_Z0,
    TP_OUTER_Z1,
    TP_PORTICO_W,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_fluted_column,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_quad_prism,
    add_tj_tiled_roof_slope,
    export_objects_glb,
    finalize_wing_v2,
    merge_bm,
    reset_scene,
    tj,
)


# ==============================================================================
# Watertight 3D Sculpting & Classical Primitives (0 Open Edges)
# ==============================================================================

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
    mat_idx=MAT_LIMESTONE,
):
    """Watertight manifold ellipsoid centered at Three.js (cx, cy, cz) with radii (rx, ry, rz)."""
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


def _add_tj_tube_curve(
    dst,
    pts_r,
    segs: int = 5,
    mat_idx=MAT_GORGON,
    aspect_x: float = 1.0,
    aspect_z: float = 1.0,
    closed_loop: bool = False,
):
    """Watertight tapered 3D sculptural tube swept along `pts_r = [(x, y, z, r), ...]`."""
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
        c = pts[i]
        r = rads[i]
        nv, bv = frames[i]
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            off = (nv * math.cos(ang) + bv * math.sin(ang)) * r
            off.x *= aspect_x
            off.z *= aspect_z
            p_tj = c + off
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


def _add_tj_sculpted_petal(
    dst,
    base_tj,
    tip_tj,
    side_dir_tj,
    out_dir_tj,
    half_w: float,
    thick: float,
    mat_idx=MAT_FRIEZE,
):
    """Watertight sculpted classical leaf / feather / palmette blade."""
    p0 = Vector(base_tj)
    p2 = Vector(tip_tj)
    axis = p2 - p0
    if axis.length < 1e-4:
        return
    sd = Vector(side_dir_tj).normalized()
    od = Vector(out_dir_tj).normalized()
    p1 = p0 + axis * 0.52

    bm = bmesh.new()
    v_base = bm.verts.new(tj(*(p0 + od * (thick * 0.25))))
    v_tip = bm.verts.new(tj(*(p2 + od * (thick * 0.15))))
    ring = [
        bm.verts.new(tj(*(p1 - sd * half_w))),
        bm.verts.new(tj(*(p1 + od * thick))),
        bm.verts.new(tj(*(p1 + sd * half_w))),
        bm.verts.new(tj(*(p1 - od * (thick * 0.30)))),
    ]
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v_base, ring[ni], ring[i]))
        bm.faces.new((ring[i], ring[ni], v_tip))
    merge_bm(dst, bm, mat_idx)


def _add_tj_urn_finial(dst, cx: float, y_base: float, cz: float, scale: float = 1.0, mat_base=MAT_WEATHERED, mat_urn=MAT_FRIEZE):
    """Sculpted classical Roman Bath-stone urn finial with molded pedestal & turned chalice."""
    pw = 0.22 * scale
    add_tj_box(dst, cx - pw, cx + pw, y_base, y_base + 0.16 * scale, cz - pw, cz + pw, mat_base)
    uy = y_base + 0.16 * scale
    profile = [
        (0.16 * scale, uy),
        (0.09 * scale, uy + 0.16 * scale),
        (0.21 * scale, uy + 0.40 * scale),
        (0.12 * scale, uy + 0.64 * scale),
        (0.16 * scale, uy + 0.76 * scale),
        (0.01 * scale, uy + 0.96 * scale),
    ]
    add_tj_lathe(dst, cx, cz, profile, segs=8, mat_idx=mat_urn)


def _add_tj_acroterion_palmette(
    dst,
    cx: float,
    y_base: float,
    cz: float,
    face_axis: str = "x",
    face_sgn: float = 1.0,
    scale: float = 1.0,
):
    """
    Classical Roman pediment acroterion: stepped pedestal, volute scrolls & 5-petal palmette.
    `face_axis`: 'x' (pediment faces ±X, fan spreads in Z) or 'z' (faces ±Z, fan spreads in X).
    """
    pw = 0.24 * scale
    pd = 0.18 * scale
    if face_axis == "x":
        add_tj_box(dst, cx - pd, cx + pd, y_base, y_base + 0.16 * scale, cz - pw, cz + pw, MAT_WEATHERED)
    else:
        add_tj_box(dst, cx - pw, cx + pw, y_base, y_base + 0.16 * scale, cz - pd, cz + pd, MAT_WEATHERED)

    base_y = y_base + 0.16 * scale
    _add_tj_ellipsoid(
        dst, cx, base_y + 0.15 * scale, cz,
        (0.10 if face_axis == "x" else 0.14) * scale,
        0.14 * scale,
        (0.14 if face_axis == "x" else 0.10) * scale,
        u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE,
    )
    for sgn in (-1.0, 1.0):
        if face_axis == "x":
            _add_tj_ellipsoid(
                dst, cx + face_sgn * 0.02 * scale, base_y + 0.16 * scale, cz + sgn * 0.21 * scale,
                0.06 * scale, 0.09 * scale, 0.09 * scale, u_segs=4, v_segs=2, mat_idx=MAT_FRIEZE,
            )
        else:
            _add_tj_ellipsoid(
                dst, cx + sgn * 0.21 * scale, base_y + 0.16 * scale, cz + face_sgn * 0.02 * scale,
                0.09 * scale, 0.09 * scale, 0.06 * scale, u_segs=4, v_segs=2, mat_idx=MAT_FRIEZE,
            )

    for ang in (-0.88, -0.44, 0.0, 0.44, 0.88):
        plen = (0.76 - abs(ang) * 0.20) * scale
        lat = math.sin(ang) * plen * 0.84
        up = math.cos(ang) * plen
        fwd = face_sgn * (0.04 + 0.03 * math.cos(ang)) * scale
        if face_axis == "x":
            _add_tj_sculpted_petal(
                dst,
                (cx, base_y + 0.16 * scale, cz),
                (cx + fwd, base_y + 0.16 * scale + up, cz + lat),
                (0.0, -math.sin(ang), math.cos(ang)),
                (face_sgn, 0.0, 0.0),
                half_w=0.088 * scale, thick=0.068 * scale, mat_idx=MAT_FRIEZE,
            )
        else:
            _add_tj_sculpted_petal(
                dst,
                (cx, base_y + 0.16 * scale, cz),
                (cx + lat, base_y + 0.16 * scale + up, cz + fwd),
                (math.cos(ang), -math.sin(ang), 0.0),
                (0.0, 0.0, face_sgn),
                half_w=0.088 * scale, thick=0.068 * scale, mat_idx=MAT_FRIEZE,
            )


def _add_engaged_pilaster(
    dst,
    x: float,
    z: float,
    y0: float,
    y1: float,
    face_dir: str,
    half_w: float = 0.24,
    depth: float = 0.16,
    with_flutes: bool = False,
    mat_main=MAT_LIMESTONE,
    mat_base=MAT_WEATHERED,
    mat_cap=MAT_FRIEZE,
):
    """Watertight engaged classical pilaster with molded base, shaft & carved capital."""
    if face_dir == "+z":
        fx, fz, tx, tz = 0.0, 1.0, 1.0, 0.0
    elif face_dir == "-z":
        fx, fz, tx, tz = 0.0, -1.0, 1.0, 0.0
    elif face_dir == "+x":
        fx, fz, tx, tz = 1.0, 0.0, 0.0, 1.0
    else:
        fx, fz, tx, tz = -1.0, 0.0, 0.0, 1.0

    def pbox(u0, u1, ay0, ay1, d0, d1, mat_i):
        x0, x1 = x + tx * u0 + fx * d0, x + tx * u1 + fx * d1
        z0, z1 = z + tz * u0 + fz * d0, z + tz * u1 + fz * d1
        add_tj_box(dst, min(x0, x1), max(x0, x1), ay0, ay1, min(z0, z1), max(z0, z1), mat_i)

    h = y1 - y0
    if h < 0.4:
        return
    bh = min(0.34, h * 0.12)
    ch = min(0.44, h * 0.14)
    pbox(-half_w * 1.24, half_w * 1.24, y0, y0 + bh, -0.02, depth * 1.32, mat_base)
    pbox(-half_w, half_w, y0 + bh, y1 - ch, -0.02, depth * 0.85, mat_main)
    if with_flutes:
        for u_f in (-half_w * 0.62, 0.0, half_w * 0.62):
            pbox(u_f - half_w * 0.13, u_f + half_w * 0.13, y0 + bh + 0.05, y1 - ch - 0.05, depth * 0.82, depth * 1.08, mat_main)
    pbox(-half_w * 1.30, half_w * 1.30, y1 - ch, y1, -0.02, depth * 1.44, mat_cap)


def _add_engaged_half_column(
    dst,
    wall_x: float,
    y_base: float,
    cz: float,
    height: float,
    out_sgn_x: float,
    r_bot: float = 0.24,
    r_top: float = 0.20,
):
    """True architectural engaged semicircular Corinthian half-column projecting ±X from wall_x."""
    pl_h = 0.22
    att_h = 0.26
    cap_h = 0.62
    sy0 = y_base + pl_h + att_h
    sy1 = y_base + height - cap_h
    pw = r_bot * 1.38
    x0_p, x1_p = wall_x - out_sgn_x * 0.02, wall_x + out_sgn_x * pw
    add_tj_box(dst, min(x0_p, x1_p), max(x0_p, x1_p), y_base, y_base + pl_h, cz - pw, cz + pw, MAT_WEATHERED)

    def add_half_lathe(profile_ry, segs_arc, mat_i, fluted=False):
        bm_h = bmesh.new()
        a_start = -0.5 * math.pi if out_sgn_x > 0 else 0.5 * math.pi
        a_end = 0.5 * math.pi if out_sgn_x > 0 else 1.5 * math.pi
        rings = []
        for (r_val, y_val) in profile_ry:
            ring = []
            for i in range(segs_arc + 1):
                a = a_start + (a_end - a_start) * (i / segs_arc)
                rr = r_val * (1.0 if (not fluted or i % 2 == 0) else 0.90)
                ring.append(bm_h.verts.new(tj(wall_x + rr * math.cos(a), y_val, cz + rr * math.sin(a))))
            rings.append(ring)
        for k in range(len(rings) - 1):
            for i in range(segs_arc):
                bm_h.faces.new((rings[k][i], rings[k][i + 1], rings[k + 1][i + 1], rings[k + 1][i]))
            bm_h.faces.new((rings[k][-1], rings[k][0], rings[k + 1][0], rings[k + 1][-1]))
        bm_h.faces.new(list(reversed(rings[0])))
        bm_h.faces.new(rings[-1])
        merge_bm(dst, bm_h, mat_i)

    ay0 = y_base + pl_h
    add_half_lathe([(r_bot * 1.28, ay0), (r_bot * 1.06, ay0 + att_h * 0.52), (r_bot * 1.18, ay0 + att_h * 0.82), (r_bot * 1.02, sy0)], 6, MAT_WEATHERED)
    add_half_lathe([(r_bot, sy0), (r_bot * 0.98, sy0 + (sy1 - sy0) * 0.50), (r_top, sy1)], 8, MAT_LIMESTONE, fluted=True)
    add_half_lathe([(r_top * 1.00, sy1), (r_top * 1.12, sy1 + cap_h * 0.35), (r_top * 1.42, sy1 + cap_h * 0.80)], 6, MAT_FRIEZE)
    a_s = -0.40 * math.pi if out_sgn_x > 0 else 0.60 * math.pi
    a_e = 0.40 * math.pi if out_sgn_x > 0 else 1.40 * math.pi
    for i in range(3):
        a = a_s + (a_e - a_s) * (i / 2.0)
        ca, sa = math.cos(a), math.sin(a)
        _add_tj_sculpted_petal(
            dst,
            (wall_x + r_top * 1.04 * ca, sy1 + cap_h * 0.14, cz + r_top * 1.04 * sa),
            (wall_x + r_top * 1.50 * ca, sy1 + cap_h * 0.72, cz + r_top * 1.50 * sa),
            (-sa, 0.0, ca), (ca, 0.15, sa), half_w=0.075, thick=0.048, mat_idx=MAT_FRIEZE,
        )
    ab = r_top * 1.52
    x0_a, x1_a = wall_x - out_sgn_x * 0.02, wall_x + out_sgn_x * ab
    add_tj_box(dst, min(x0_a, x1_a), max(x0_a, x1_a), sy1 + cap_h * 0.78, y_base + height, cz - ab, cz + ab, MAT_FRIEZE)


def _add_mitered_tiled_roof(
    dst,
    slope_axis: str,
    s_high: float,
    s_low: float,
    y_high: float,
    y_low: float,
    u0_high: float,
    u1_high: float,
    u0_low: float,
    u1_low: float,
    thickness: float = 0.24,
    imbrex_spacing: float = 0.88,
    with_rafters: bool = True,
    rafter_spacing: float = 2.0,
    with_eaves: bool = True,
    mat_tile=MAT_ROOF_TILE,
    mat_eaves=MAT_LIMESTONE,
    mat_wood=MAT_WOOD,
):
    """
    Watertight trapezoidal sloped Roman terracotta roof with 45-deg mitered corner ends!
      slope_axis == 'z': slopes along Z from s_high (y_high) to s_low (y_low); u runs along X.
      slope_axis == 'x': slopes along X from s_high (y_high) to s_low (y_low); u runs along Z.
    Every 3D raised imbrex rib is clipped cleanly between the trapezoidal miter edges!
    """
    def rpt(u_val, s_val, y_off=0.0):
        denom = s_low - s_high
        t = (s_val - s_high) / denom if abs(denom) > 1e-6 else 0.0
        yv = y_high + (y_low - y_high) * t + y_off
        return tj(u_val, yv, s_val) if slope_axis == "z" else tj(s_val, yv, u_val)

    # 1. Watertight trapezoidal sloped tegulae roof deck
    bm_d = bmesh.new()
    v00 = bm_d.verts.new(rpt(u0_high, s_high, 0.0))
    v10 = bm_d.verts.new(rpt(u1_high, s_high, 0.0))
    v11 = bm_d.verts.new(rpt(u1_low,  s_low,  0.0))
    v01 = bm_d.verts.new(rpt(u0_low,  s_low,  0.0))
    b00 = bm_d.verts.new(rpt(u0_high, s_high, -thickness))
    b10 = bm_d.verts.new(rpt(u1_high, s_high, -thickness))
    b11 = bm_d.verts.new(rpt(u1_low,  s_low,  -thickness))
    b01 = bm_d.verts.new(rpt(u0_low,  s_low,  -thickness))
    for q in [
        (v00, v01, v11, v10),
        (b00, b10, b11, b01),
        (v00, v10, b10, b00),
        (v11, v01, b01, b11),
        (v01, v00, b00, b01),
        (v10, v11, b11, b10),
    ]:
        bm_d.faces.new(q)
    merge_bm(dst, bm_d, mat_tile)

    # 2. Clipped 3D raised half-round imbrex tile rows along slope
    u_min = min(u0_high, u0_low)
    u_max = max(u1_high, u1_low)
    span_u = u_max - u_min
    n_imb = max(2, int(round(span_u / max(0.35, imbrex_spacing))))
    imb_w = 0.082
    imb_h = 0.092

    def clip_t_range(u_val):
        t_lo, t_hi = 0.0, 1.0
        # Left miter edge: u_left(t) = u0_high + t * (u0_low - u0_high) <= u_val
        dl = u0_low - u0_high
        if abs(dl) < 1e-6:
            if u_val < u0_high - 1e-4:
                return None
        else:
            t_hit = (u_val - u0_high) / dl
            if dl > 0:
                t_hi = min(t_hi, t_hit)
            else:
                t_lo = max(t_lo, t_hit)
        # Right miter edge: u_right(t) = u1_high + t * (u1_low - u1_high) >= u_val
        dr = u1_low - u1_high
        if abs(dr) < 1e-6:
            if u_val > u1_high + 1e-4:
                return None
        else:
            t_hit = (u_val - u1_high) / dr
            if dr < 0:
                t_hi = min(t_hi, t_hit)
            else:
                t_lo = max(t_lo, t_hit)
        if t_hi - t_lo < 0.08:
            return None
        return (t_lo, t_hi)

    bm_imb = bmesh.new()
    for i in range(1, n_imb):
        u = u_min + (i / n_imb) * span_u
        tr = clip_t_range(u)
        if tr is None:
            continue
        t0, t1 = tr
        sa = s_high + (s_low - s_high) * t0
        sb = s_high + (s_low - s_high) * t1
        p0 = bm_imb.verts.new(rpt(u - imb_w,        sa, -0.02))
        p1 = bm_imb.verts.new(rpt(u - imb_w * 0.45, sa,  imb_h))
        p2 = bm_imb.verts.new(rpt(u + imb_w * 0.45, sa,  imb_h))
        p3 = bm_imb.verts.new(rpt(u + imb_w,        sa, -0.02))
        q0 = bm_imb.verts.new(rpt(u - imb_w,        sb, -0.02))
        q1 = bm_imb.verts.new(rpt(u - imb_w * 0.45, sb,  imb_h))
        q2 = bm_imb.verts.new(rpt(u + imb_w * 0.45, sb,  imb_h))
        q3 = bm_imb.verts.new(rpt(u + imb_w,        sb, -0.02))
        for quad in [
            (p0, p1, q1, q0),
            (p1, p2, q2, q1),
            (p2, p3, q3, q2),
            (p3, p0, q0, q3),
            (p3, p2, p1, p0),
            (q0, q1, q2, q3),
        ]:
            try:
                bm_imb.faces.new(quad)
            except ValueError:
                pass
    merge_bm(dst, bm_imb, mat_tile)

    # 3. Molded stone eaves fascia along low edge
    eave_dir = 1.0 if s_low > s_high else -1.0
    if with_eaves and (u1_low - u0_low) > 0.2:
        ec0 = s_low - eave_dir * 0.28
        ec1 = s_low + eave_dir * 0.04
        c_lo, c_hi = min(ec0, ec1), max(ec0, ec1)
        if slope_axis == "z":
            add_tj_box(dst, u0_low, u1_low, y_low - thickness - 0.12, y_low - thickness + 0.03, c_lo, c_hi, mat_eaves)
        else:
            add_tj_box(dst, c_lo, c_hi, y_low - thickness - 0.12, y_low - thickness + 0.03, u0_low, u1_low, mat_eaves)

    # 4. Exposed cedar rafter tails under eaves
    if with_rafters and (u1_low - u0_low) >= 1.0:
        len_low = u1_low - u0_low
        n_raf = max(2, int(round(len_low / max(0.8, rafter_spacing))))
        s_rin = s_low - eave_dir * min(0.95, abs(s_low - s_high) * 0.28)
        s_rout = s_low + eave_dir * 0.12
        t_in = (s_rin - s_high) / (s_low - s_high)
        t_out = (s_rout - s_high) / (s_low - s_high)
        y_rin = y_high + (y_low - y_high) * t_in - thickness - 0.06
        y_rout = y_high + (y_low - y_high) * t_out - thickness - 0.06
        for i in range(n_raf):
            u = u0_low + ((i + 0.5) / n_raf) * len_low
            if slope_axis == "z":
                add_tj_beam_3d(dst, (u, y_rin, s_rin), (u, y_rout, s_rout), 0.06, 0.075, mat_wood)
            else:
                add_tj_beam_3d(dst, (s_rin, y_rin, u), (s_rout, y_rout, u), 0.06, 0.075, mat_wood)


# ==============================================================================
# 1. TRUE 3D SCULPTED GILDED CULT STATUE OF SULIS MINERVA (-39.8, 2.2, -38.0)
# ==============================================================================

def _build_sulis_minerva_statue(bm, sx: float, floor_y: float, sz: float):
    """
    Heroic gilded bronze cult statue of Sulis Minerva inside the Temple Cella, facing East (+X):
      - Carved stepped limestone altar-pedestal with cornice & dedication tablet
      - Draped classical chiton & peplos robe with sinusoidal vertical folds & contrapposto knee
      - Fitted sculpted bronze armored chest aegis with raised gilded Gorgoneion boss
      - Flowing himation cloak, Catmull-Rom articulated arms, tall gilded spear & Corinthian shield
      - Classical serene head & sweeping high-crested Corinthian Minerva helmet with horsehair plume
    """
    # A. Stepped Carved Stone Pedestal (floor_y .. floor_y + 1.24)
    add_tj_box(bm, sx - 0.72, sx + 0.72, floor_y, floor_y + 0.18, sz - 0.72, sz + 0.72, MAT_WEATHERED)
    add_tj_box(bm, sx - 0.64, sx + 0.64, floor_y + 0.18, floor_y + 0.34, sz - 0.64, sz + 0.64, MAT_WEATHERED)
    add_tj_box(bm, sx - 0.58, sx + 0.58, floor_y + 0.34, floor_y + 0.44, sz - 0.58, sz + 0.58, MAT_FRIEZE)
    add_tj_box(bm, sx - 0.52, sx + 0.52, floor_y + 0.44, floor_y + 1.06, sz - 0.52, sz + 0.52, MAT_LIMESTONE)
    for dx in (-0.48, 0.48):
        for dz in (-0.48, 0.48):
            add_tj_box(bm, sx + dx - 0.08, sx + dx + 0.08, floor_y + 0.44, floor_y + 1.06, sz + dz - 0.08, sz + dz + 0.08, MAT_FRIEZE)
    add_tj_box(bm, sx + 0.51, sx + 0.57, floor_y + 0.52, floor_y + 0.98, sz - 0.34, sz + 0.34, MAT_FRIEZE)
    add_tj_box(bm, sx + 0.56, sx + 0.59, floor_y + 0.58, floor_y + 0.92, sz - 0.28, sz + 0.28, MAT_LIMESTONE)
    add_tj_box(bm, sx - 0.58, sx + 0.58, floor_y + 1.06, floor_y + 1.13, sz - 0.58, sz + 0.58, MAT_FRIEZE)
    add_tj_box(bm, sx - 0.65, sx + 0.65, floor_y + 1.13, floor_y + 1.24, sz - 0.65, sz + 0.65, MAT_LIMESTONE)

    ped_y = floor_y + 1.24
    add_tj_lathe(bm, sx, sz, [(0.45, ped_y), (0.44, ped_y + 0.05), (0.41, ped_y + 0.08)], segs=12, mat_idx=MAT_BRONZE)
    base_y = ped_y + 0.08

    # B. Flowing Classical Draped Chiton & Peplos Robe
    n_rad = 16
    robe_sections = [
        (0.00, 0.34, 0.36, 0.036, 8,  0.00,  0.00, 0.02),
        (0.28, 0.29, 0.32, 0.038, 8,  0.01,  0.01, 0.04),
        (0.56, 0.26, 0.29, 0.034, 8,  0.02,  0.01, 0.06),
        (0.84, 0.25, 0.29, 0.026, 8,  0.00,  0.03, 0.01),
        (1.04, 0.29, 0.32, 0.028, 8,  0.00,  0.02, 0.00),
        (1.24, 0.18, 0.21, 0.010, 8,  0.00,  0.00, 0.00),
        (1.44, 0.21, 0.25, 0.008, 8,  0.02,  0.00, 0.00),
        (1.62, 0.23, 0.29, 0.006, 6,  0.02,  0.00, 0.00),
        (1.76, 0.18, 0.31, 0.004, 6,  0.00,  0.00, 0.00),
        (1.86, 0.11, 0.15, 0.002, 6,  0.00,  0.00, 0.00),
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
    v_top = bm_robe.verts.new(tj(sx, base_y + 1.88, sz))
    for i in range(n_rad):
        ni = (i + 1) % n_rad
        bm_robe.faces.new((v_bot, rings[0][ni], rings[0][i]))
        bm_robe.faces.new((rings[-1][i], rings[-1][ni], v_top))
    for k in range(len(rings) - 1):
        for i in range(n_rad):
            ni = (i + 1) % n_rad
            bm_robe.faces.new((rings[k][i], rings[k][ni], rings[k + 1][ni], rings[k + 1][i]))
    merge_bm(bm, bm_robe, MAT_GOLD)

    # Peeking bronze sandals & bronze waist girdle belt
    _add_tj_ellipsoid(bm, sx + 0.29, base_y + 0.04, sz + 0.13, 0.11, 0.042, 0.062, u_segs=6, v_segs=3, rot_xyz=(0.0, -0.18, 0.0), mat_idx=MAT_BRONZE)
    _add_tj_ellipsoid(bm, sx + 0.33, base_y + 0.04, sz - 0.14, 0.11, 0.042, 0.062, u_segs=6, v_segs=3, rot_xyz=(0.0, 0.22, 0.0), mat_idx=MAT_BRONZE)
    girdle_pts = [(sx + 0.205 * math.cos(2.0 * math.pi * i / 12.0), base_y + 1.24, sz + 0.235 * math.sin(2.0 * math.pi * i / 12.0), 0.024) for i in range(12)]
    _add_tj_tube_curve(bm, girdle_pts, segs=4, mat_idx=MAT_BRONZE, closed_loop=True)
    _add_tj_ellipsoid(bm, sx + 0.22, base_y + 1.24, sz, 0.028, 0.036, 0.042, u_segs=5, v_segs=3, mat_idx=MAT_GOLD)

    # C. Fitted Sculpted Armored Chest Aegis + Cascading Cloak
    bm_aeg = bmesh.new()
    aeg_segs = 12
    aeg_rings = []
    for k, (dy_base, rx_a, rz_a, drop_front) in enumerate([
        (1.80, 0.175, 0.255, 0.00),
        (1.66, 0.255, 0.320, 0.04),
        (1.48, 0.252, 0.282, 0.12),
    ]):
        ring = []
        for i in range(aeg_segs):
            ang = 2.0 * math.pi * i / aeg_segs
            ca, sa = math.cos(ang), math.sin(ang)
            dip = drop_front * (max(0.0, ca) ** 1.4 + 0.55 * max(0.0, -ca) ** 1.4)
            scallop = 0.015 * math.cos(6.0 * ang) if k == 2 else 0.0
            ring.append(bm_aeg.verts.new(tj(sx + 0.02 + rx_a * ca, base_y + dy_base - dip + scallop, sz + rz_a * sa)))
        aeg_rings.append(ring)
    v_aeg_t = bm_aeg.verts.new(tj(sx, base_y + 1.81, sz))
    v_aeg_b = bm_aeg.verts.new(tj(sx, base_y + 1.42, sz))
    for i in range(aeg_segs):
        ni = (i + 1) % aeg_segs
        bm_aeg.faces.new((aeg_rings[0][i], aeg_rings[0][ni], v_aeg_t))
        bm_aeg.faces.new((v_aeg_b, aeg_rings[-1][ni], aeg_rings[-1][i]))
    for k in range(len(aeg_rings) - 1):
        for i in range(aeg_segs):
            ni = (i + 1) % aeg_segs
            bm_aeg.faces.new((aeg_rings[k + 1][i], aeg_rings[k + 1][ni], aeg_rings[k][ni], aeg_rings[k][i]))
    merge_bm(bm, bm_aeg, MAT_BRONZE)

    _add_tj_ellipsoid(bm, sx + 0.282, base_y + 1.58, sz, 0.046, 0.086, 0.086, u_segs=8, v_segs=4, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, sx + 0.318, base_y + 1.58, sz, 0.026, 0.046, 0.042, u_segs=6, v_segs=3, mat_idx=MAT_BRONZE)

    cloak_ctrl = [
        (sx + 0.04, base_y + 1.80, sz - 0.24, 0.066),
        (sx - 0.16, base_y + 1.56, sz - 0.31, 0.082),
        (sx - 0.28, base_y + 1.00, sz - 0.34, 0.098),
        (sx - 0.33, base_y + 0.12, sz - 0.34, 0.086),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(cloak_ctrl, 2), segs=5, mat_idx=MAT_GOLD)

    # D. Draped Shoulder Cap-Sleeves, Anatomical Arms, Tall Gilded Spear & Embossed Shield
    _add_tj_ellipsoid(bm, sx + 0.02, base_y + 1.70, sz + 0.28, 0.105, 0.092, 0.115, u_segs=8, v_segs=4, rot_xyz=(0.35, 0.0, 0.0), mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, sx + 0.02, base_y + 1.70, sz - 0.28, 0.105, 0.092, 0.115, u_segs=8, v_segs=4, rot_xyz=(-0.35, 0.0, 0.0), mat_idx=MAT_GOLD)

    spear_x, spear_z = sx + 0.40, sz + 0.60
    r_arm_ctrl = [
        (sx + 0.02, base_y + 1.71, sz + 0.27, 0.078),
        (sx + 0.07, base_y + 1.46, sz + 0.44, 0.064),
        (sx + 0.15, base_y + 1.33, sz + 0.55, 0.058),
        (sx + 0.28, base_y + 1.56, sz + 0.59, 0.052),
        (spear_x - 0.02, base_y + 1.84, spear_z, 0.046),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(r_arm_ctrl, 2), segs=6, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, spear_x, base_y + 1.87, spear_z, 0.056, 0.062, 0.054, u_segs=6, v_segs=4, mat_idx=MAT_GOLD)

    add_tj_cyl(bm, spear_x, ped_y + 0.15, base_y + 2.86, spear_z, 0.024, 0.022, 6, MAT_GOLD)
    add_tj_lathe(bm, spear_x, spear_z, [(0.008, ped_y), (0.036, ped_y + 0.14), (0.025, ped_y + 0.22)], segs=6, mat_idx=MAT_BRONZE)
    add_tj_lathe(bm, spear_x, spear_z, [(0.024, base_y + 2.82), (0.044, base_y + 2.88), (0.026, base_y + 2.94)], segs=6, mat_idx=MAT_BRONZE)
    _add_tj_sculpted_petal(
        bm, (spear_x, base_y + 2.90, spear_z), (spear_x, base_y + 3.30, spear_z),
        (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), half_w=0.068, thick=0.028, mat_idx=MAT_GOLD,
    )

    sh_cx, sh_cy, sh_cz = sx + 0.18, ped_y + 0.50, sz - 0.52
    sh_r = 0.48
    l_arm_ctrl = [
        (sx + 0.02, base_y + 1.71, sz - 0.27, 0.078),
        (sx + 0.05, base_y + 1.44, sz - 0.42, 0.064),
        (sx + 0.09, base_y + 1.24, sz - 0.49, 0.058),
        (sx + 0.15, base_y + 1.07, sz - 0.52, 0.050),
        (sh_cx,     sh_cy + sh_r - 0.01, sh_cz, 0.046),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(l_arm_ctrl, 2), segs=6, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, sh_cx + 0.02, sh_cy + sh_r + 0.01, sh_cz, 0.060, 0.044, 0.054, u_segs=6, v_segs=3, mat_idx=MAT_GOLD)

    sh_yaw = -0.35
    snx, snz = math.cos(sh_yaw), math.sin(sh_yaw)
    stx, stz = -math.sin(sh_yaw), math.cos(sh_yaw)
    _add_tj_ellipsoid(bm, sh_cx, sh_cy, sh_cz, 0.085, sh_r, sh_r, u_segs=14, v_segs=5, rot_xyz=(0.0, -sh_yaw, 0.0), mat_idx=MAT_BRONZE)
    rim_pts = [
        (sh_cx + stx * (sh_r * math.cos(2.0 * math.pi * i / 14.0)) + snx * 0.02,
         sh_cy + sh_r * math.sin(2.0 * math.pi * i / 14.0),
         sh_cz + stz * (sh_r * math.cos(2.0 * math.pi * i / 14.0)) + snz * 0.02, 0.042)
        for i in range(14)
    ]
    _add_tj_tube_curve(bm, rim_pts, segs=5, mat_idx=MAT_GOLD, closed_loop=True)
    boss_x, boss_z = sh_cx + snx * 0.085, sh_cz + snz * 0.085
    _add_tj_ellipsoid(bm, boss_x, sh_cy, boss_z, 0.055, 0.14, 0.14, u_segs=8, v_segs=4, rot_xyz=(0.0, -sh_yaw, 0.0), mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, boss_x + snx * 0.03, sh_cy, boss_z + snz * 0.03, 0.044, 0.090, 0.082, u_segs=6, v_segs=3, rot_xyz=(0.0, -sh_yaw, 0.0), mat_idx=MAT_BRONZE)
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0
        _add_tj_ellipsoid(
            bm,
            sh_cx + stx * (sh_r * 0.68 * math.cos(a)) + snx * 0.068,
            sh_cy + sh_r * 0.68 * math.sin(a),
            sh_cz + stz * (sh_r * 0.68 * math.cos(a)) + snz * 0.068,
            0.022, 0.024, 0.024, u_segs=4, v_segs=2, mat_idx=MAT_GOLD,
        )

    # E. Neck, Classical Serene Head & Sweeping Corinthian Minerva Helmet
    add_tj_cyl(bm, sx + 0.01, base_y + 1.80, base_y + 2.00, sz, 0.084, 0.074, 8, MAT_GOLD)
    head_x, head_y, head_z = sx + 0.04, base_y + 2.13, sz
    _add_tj_ellipsoid(bm, head_x, head_y, head_z, 0.145, 0.165, 0.132, u_segs=10, v_segs=5, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.06, head_y - 0.10, head_z, 0.084, 0.072, 0.080, u_segs=6, v_segs=4, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.11, head_y + 0.04, head_z, 0.042, 0.030, 0.096, u_segs=6, v_segs=3, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.152, head_y - 0.005, head_z, 0.036, 0.046, 0.022, u_segs=5, v_segs=3, rot_xyz=(0.0, 0.0, -0.18), mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.130, head_y - 0.074, head_z, 0.022, 0.020, 0.040, u_segs=5, v_segs=2, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x - 0.14, head_y - 0.06, head_z, 0.078, 0.082, 0.098, u_segs=6, v_segs=4, mat_idx=MAT_GOLD)

    _add_tj_ellipsoid(bm, head_x - 0.02, head_y + 0.11, head_z, 0.175, 0.165, 0.155, u_segs=10, v_segs=5, rot_xyz=(0.0, 0.0, 0.24), mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.13, head_y + 0.17, head_z, 0.095, 0.082, 0.135, u_segs=6, v_segs=4, rot_xyz=(0.0, 0.0, -0.45), mat_idx=MAT_GOLD)
    for sgn in (-1.0, 1.0):
        _add_tj_ellipsoid(bm, head_x + 0.18, head_y + 0.17, head_z + sgn * 0.058, 0.028, 0.026, 0.036, u_segs=4, v_segs=2, mat_idx=MAT_BRONZE)
    _add_tj_tube_curve(
        bm,
        [(head_x + 0.06, head_y + 0.24, head_z, 0.034), (head_x - 0.04, head_y + 0.34, head_z, 0.038), (head_x - 0.16, head_y + 0.28, head_z, 0.034)],
        segs=4, mat_idx=MAT_BRONZE,
    )
    plume_ctrl = [
        (head_x + 0.18, head_y + 0.34, head_z, 0.048),
        (head_x + 0.06, head_y + 0.49, head_z, 0.072),
        (head_x - 0.14, head_y + 0.50, head_z, 0.082),
        (head_x - 0.32, head_y + 0.32, head_z, 0.072),
        (head_x - 0.41, head_y - 0.04, head_z, 0.052),
        (head_x - 0.40, head_y - 0.40, head_z, 0.026),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(plume_ctrl, 2), segs=6, mat_idx=MAT_GOLD)


# ==============================================================================
# 2. TRUE 3D HIGH-RELIEF SCULPTED BATH GORGON PEDIMENT (Parameterized v2!)
# ==============================================================================

def _add_sculpted_wing_relief(
    bm,
    root_x: float,
    root_y: float,
    root_z: float,
    dir_z: float,
    span_z: float,
    drop_y: float,
    arch_y: float,
    n_feathers: int = 5,
    relief_d: float = 0.12,
    mat_idx=MAT_GORGON,
):
    """Layered 3D classical relief feathered wing fanning outward along dir_z (+1 or -1)."""
    shoulder_pts = [
        (root_x + relief_d * 0.65, root_y,                 root_z,                        0.055),
        (root_x + relief_d * 0.92, root_y + arch_y * 0.85, root_z + dir_z * span_z * 0.42, 0.052),
        (root_x + relief_d * 0.78, root_y + arch_y * 0.50, root_z + dir_z * span_z * 0.78, 0.042),
        (root_x + relief_d * 0.45, root_y - drop_y * 0.15, root_z + dir_z * span_z * 1.00, 0.026),
    ]
    _add_tj_tube_curve(bm, shoulder_pts, segs=4, mat_idx=mat_idx, aspect_x=0.75)

    for i in range(n_feathers):
        t = (i + 0.4) / n_feathers
        bx = root_x + relief_d * (0.75 - 0.25 * t)
        by = root_y + arch_y * math.sin(t * math.pi * 0.85) * 0.75
        bz = root_z + dir_z * span_z * (0.12 + 0.78 * t)
        flen = 0.22 + 0.30 * math.sin(t * math.pi * 0.88)
        tip_z = bz + dir_z * flen * (0.35 + 0.45 * t)
        tip_y = by - flen * (0.82 - 0.25 * t) - drop_y * 0.25 * t
        tip_x = root_x + relief_d * (0.45 - 0.15 * t)
        dv = Vector((0.0, tip_y - by, tip_z - bz))
        side_dir = (0.0, -dv.z, dv.y) if dv.length > 1e-4 else (0.0, 1.0, 0.0)
        _add_tj_sculpted_petal(
            bm, (bx, by, bz), (tip_x, tip_y, tip_z), side_dir, (1.0, 0.0, 0.0),
            half_w=0.068 * (1.05 - 0.20 * t), thick=relief_d * 0.52, mat_idx=mat_idx,
        )


def _build_gorgon_pediment_3d(
    bm,
    face_x: float,
    back_x: float,
    t_cz: float,
    ped_y_base: float,
    ped_y_apex: float,
    ped_half_w: float,
):
    """
    Sculpts the iconic museum-grade 3D High-Relief Bath Gorgon Pediment on the East (+X) front
    of the Temple of Sulis Minerva at `face_x`, backed by a solid limestone gable prism to `back_x`.
    """
    ped_h = ped_y_apex - ped_y_base
    sc_w = ped_half_w / 3.95
    sc_h = ped_h / 2.45

    # 1. Planar UV-mapped Gorgon tympanum backing slab (guaranteed +X outward normal)
    bm_g = bmesh.new()
    f0 = bm_g.verts.new(tj(face_x, ped_y_base, t_cz - ped_half_w))
    f1 = bm_g.verts.new(tj(face_x, ped_y_base, t_cz + ped_half_w))
    f2 = bm_g.verts.new(tj(face_x, ped_y_apex, t_cz))
    b0 = bm_g.verts.new(tj(face_x - 0.12, ped_y_base, t_cz - ped_half_w))
    b1 = bm_g.verts.new(tj(face_x - 0.12, ped_y_base, t_cz + ped_half_w))
    b2 = bm_g.verts.new(tj(face_x - 0.12, ped_y_apex, t_cz))
    bm_g.faces.new((f1, f0, f2))
    bm_g.faces.new((b0, b1, b2))
    bm_g.faces.new((b0, f0, f1, b1))
    bm_g.faces.new((b1, f1, f2, b2))
    bm_g.faces.new((b2, f2, f0, b0))
    merge_bm(bm, bm_g, MAT_GORGON)

    # Solid limestone pediment gable backing prism strictly behind Gorgon slab (zero z-fighting)
    bm_pb = bmesh.new()
    e_x = face_x - 0.14
    e0 = bm_pb.verts.new(tj(e_x, ped_y_base, t_cz - ped_half_w))
    e1 = bm_pb.verts.new(tj(e_x, ped_y_base, t_cz + ped_half_w))
    e2 = bm_pb.verts.new(tj(e_x, ped_y_apex, t_cz))
    w0 = bm_pb.verts.new(tj(back_x, ped_y_base, t_cz - ped_half_w))
    w1 = bm_pb.verts.new(tj(back_x, ped_y_base, t_cz + ped_half_w))
    w2 = bm_pb.verts.new(tj(back_x, ped_y_apex, t_cz))
    bm_pb.faces.new((e1, e0, e2))
    bm_pb.faces.new((w0, w1, w2))
    bm_pb.faces.new((w0, w1, e1, e0))
    bm_pb.faces.new((e0, e2, w2, w0))
    bm_pb.faces.new((e2, e1, w1, w2))
    merge_bm(bm, bm_pb, MAT_LIMESTONE)

    # 2. Central Convex Shield Medallion & 3D Sculpted Oak-Leaf Wreath Torus (MAT_FRIEZE)
    med_cy = ped_y_base + 0.92 * sc_h
    med_cz = t_cz
    wr_rz = 1.02 * sc_w
    wr_ry = 0.78 * sc_h

    _add_tj_ellipsoid(bm, face_x + 0.02, med_cy, med_cz, rx=0.11, ry=wr_ry * 0.90, rz=wr_rz * 0.88, u_segs=14, v_segs=5, mat_idx=MAT_GORGON)

    wreath_segs = 22
    wreath_pts = [
        (face_x + 0.12, med_cy + wr_ry * math.sin(2.0 * math.pi * i / wreath_segs),
         med_cz + wr_rz * math.cos(2.0 * math.pi * i / wreath_segs), 0.15)
        for i in range(wreath_segs)
    ]
    _add_tj_tube_curve(bm, wreath_pts, segs=5, mat_idx=MAT_FRIEZE, aspect_x=0.80, closed_loop=True)

    for i in range(18):
        a = 2.0 * math.pi * i / 18.0
        _add_tj_ellipsoid(
            bm, face_x + 0.15, med_cy + (wr_ry - 0.12) * math.sin(a), med_cz + (wr_rz - 0.13) * math.cos(a),
            0.044, 0.040, 0.044, u_segs=4, v_segs=2, mat_idx=MAT_FRIEZE,
        )

    n_leaf_pairs = 16
    for i in range(n_leaf_pairs):
        a = -0.5 * math.pi + 2.0 * math.pi * i / n_leaf_pairs
        ca, sa = math.cos(a), math.sin(a)
        dir_up = 1.0 if ca >= 0.0 else -1.0
        tz_tan, ty_tan = -wr_rz * sa * dir_up, wr_ry * ca * dir_up
        tlen = max(1e-4, math.hypot(tz_tan, ty_tan))
        tz_u, ty_u = tz_tan / tlen, ty_tan / tlen
        rz_u, ry_u = ty_u * dir_up, -tz_u * dir_up
        if rz_u * ca + ry_u * sa < 0:
            rz_u, ry_u = -rz_u, -ry_u
        base_y, base_z = med_cy + wr_ry * sa, med_cz + wr_rz * ca
        for sgn_io in (-1.0, 1.0):
            tip_y = base_y + (ty_u * 0.22 + ry_u * sgn_io * 0.10)
            tip_z = base_z + (tz_u * 0.22 + rz_u * sgn_io * 0.11)
            _add_tj_sculpted_petal(
                bm, (face_x + 0.17, base_y, base_z), (face_x + 0.24, tip_y, tip_z),
                (0.0, -(tip_z - base_z), (tip_y - base_y)), (1.0, 0.0, 0.0),
                half_w=0.084, thick=0.050, mat_idx=MAT_FRIEZE,
            )

    _add_tj_ellipsoid(bm, face_x + 0.22, med_cy + wr_ry, med_cz, 0.072, 0.082, 0.13, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
    _add_tj_ellipsoid(bm, face_x + 0.22, med_cy - wr_ry, med_cz, 0.072, 0.082, 0.14, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
    for sgn in (-1.0, 1.0):
        rib_ctrl = [
            (face_x + 0.17, med_cy - wr_ry + 0.02, med_cz + sgn * 0.10, 0.040),
            (face_x + 0.13, med_cy - wr_ry - 0.05, med_cz + sgn * 0.46, 0.036),
            (face_x + 0.12, med_cy - wr_ry + 0.05, med_cz + sgn * 0.76, 0.032),
            (face_x + 0.09, med_cy - wr_ry - 0.05, med_cz + sgn * 1.02, 0.025),
        ]
        _add_tj_tube_curve(bm, _sample_catmull_rom(rib_ctrl, 2), segs=4, mat_idx=MAT_FRIEZE, aspect_x=0.68)

    # 3. Bold Sculpted 3D Bearded Bath Gorgon / Oceanus Head (MAT_GORGON)
    gx, gy, gz = face_x + 0.14, med_cy - 0.01, med_cz
    _add_tj_ellipsoid(bm, gx + 0.04, gy + 0.04, gz, 0.175, 0.33, 0.31, u_segs=10, v_segs=5, mat_idx=MAT_GORGON)
    _add_tj_ellipsoid(bm, gx + 0.08, gy + 0.21, gz, 0.135, 0.12, 0.25, u_segs=8, v_segs=4, mat_idx=MAT_GORGON)

    for sgn in (-1.0, 1.0):
        _add_tj_tube_curve(
            bm,
            [(gx + 0.22, gy + 0.12, gz + sgn * 0.04, 0.055),
             (gx + 0.21, gy + 0.16, gz + sgn * 0.16, 0.057),
             (gx + 0.16, gy + 0.13, gz + sgn * 0.27, 0.044)],
            segs=4, mat_idx=MAT_GORGON, aspect_x=0.85,
        )
        _add_tj_ellipsoid(bm, gx + 0.18, gy + 0.075, gz + sgn * 0.155, 0.052, 0.046, 0.070, u_segs=6, v_segs=4, mat_idx=MAT_GORGON)
        _add_tj_ellipsoid(bm, gx + 0.16, gy - 0.02, gz + sgn * 0.21, 0.092, 0.085, 0.105, u_segs=6, v_segs=4, mat_idx=MAT_GORGON)

    _add_tj_ellipsoid(bm, gx + 0.23, gy + 0.045, gz, 0.072, 0.115, 0.052, u_segs=8, v_segs=4, rot_xyz=(0.0, 0.0, -0.22), mat_idx=MAT_GORGON)
    _add_tj_ellipsoid(bm, gx + 0.265, gy - 0.038, gz, 0.062, 0.052, 0.056, u_segs=6, v_segs=4, mat_idx=MAT_GORGON)
    for sgn in (-1.0, 1.0):
        _add_tj_ellipsoid(bm, gx + 0.235, gy - 0.055, gz + sgn * 0.058, 0.042, 0.034, 0.038, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)
    _add_tj_ellipsoid(bm, gx + 0.21, gy - 0.135, gz, 0.046, 0.032, 0.115, u_segs=6, v_segs=3, mat_idx=MAT_GORGON)
    _add_tj_ellipsoid(bm, gx + 0.21, gy - 0.215, gz, 0.052, 0.036, 0.105, u_segs=6, v_segs=3, mat_idx=MAT_GORGON)

    # Billowing S-curved Mustache, flowing Beard Curls & Twin Knotted Chin Serpents
    for sgn in (-1.0, 1.0):
        _add_tj_tube_curve(
            bm,
            [(gx + 0.24, gy - 0.11, gz + sgn * 0.03, 0.054),
             (gx + 0.22, gy - 0.14, gz + sgn * 0.18, 0.066),
             (gx + 0.18, gy - 0.18, gz + sgn * 0.32, 0.066),
             (gx + 0.12, gy - 0.08, gz + sgn * 0.48, 0.042)],
            segs=5, mat_idx=MAT_GORGON, aspect_x=0.82,
        )
        _add_tj_tube_curve(
            bm,
            [(gx + 0.18, gy - 0.42, gz - sgn * 0.04, 0.046),
             (gx + 0.19, gy - 0.48, gz + sgn * 0.12, 0.048),
             (gx + 0.15, gy - 0.41, gz + sgn * 0.28, 0.044),
             (gx + 0.12, gy - 0.27, gz + sgn * 0.47, 0.032)],
            segs=4, mat_idx=MAT_GORGON,
        )
    for b_idx, ba in enumerate((-0.72, -0.36, 0.0, 0.36, 0.72)):
        _add_tj_tube_curve(
            bm,
            [(gx + 0.19 - abs(ba) * 0.04, gy - 0.22 + abs(ba) * 0.04, gz + math.sin(ba) * 0.24, 0.058),
             (gx + 0.15 - abs(ba) * 0.04, gy - 0.38 + abs(ba) * 0.06, gz + math.sin(ba) * 0.38, 0.044),
             (gx + 0.11 - abs(ba) * 0.03, gy - 0.45 + abs(ba) * 0.08, gz + math.sin(ba) * 0.43 + (0.03 if b_idx % 2 == 0 else -0.03), 0.028)],
            segs=4, mat_idx=MAT_GORGON, aspect_x=0.82,
        )

    # Twin sculpted Feathered Temple Wings + 11 Radiating Writhing Serpent Hair Locks
    for sgn in (-1.0, 1.0):
        _add_sculpted_wing_relief(bm, face_x + 0.10, gy + 0.26, gz + sgn * 0.20, sgn, 0.48, 0.06, 0.14, n_feathers=3, relief_d=0.12)
    for h_idx, deg in enumerate((-125, -100, -75, -50, -25, 0, 25, 50, 75, 100, 125)):
        rad = math.radians(deg)
        sz_d, sy_d = math.sin(rad), math.cos(rad)
        tz_p, ty_p = sy_d, -sz_d
        curl_sgn = 1.0 if (h_idx % 2 == 0) else -1.0
        pts_h = [
            (face_x + 0.14 - 0.05 * (s_i / 3.0) + 0.03 * math.sin((s_i / 3.0) * math.pi),
             gy + 0.04 + sy_d * (0.27 + 0.31 * (s_i / 3.0)) + ty_p * math.sin((s_i / 3.0) * math.pi * 1.6) * 0.082 * curl_sgn,
             gz + sz_d * (0.29 + 0.51 * (s_i / 3.0)) + tz_p * math.sin((s_i / 3.0) * math.pi * 1.6) * 0.082 * curl_sgn,
             0.055 * (1.0 - 0.50 * (s_i / 3.0)))
            for s_i in range(4)
        ]
        _add_tj_tube_curve(bm, pts_h, segs=4, mat_idx=MAT_GORGON, aspect_x=0.78)

    # 4. Flanking 3D Winged Victories on Sculpted Globes
    for sgn in (-1.0, 1.0):
        vz = t_cz + sgn * (1.46 if sgn > 0 else 1.50) * sc_w
        _add_tj_ellipsoid(bm, face_x + 0.10, ped_y_base + 0.14 * sc_h, vz, 0.13, 0.14, 0.14, u_segs=6, v_segs=4, mat_idx=MAT_GORGON)
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.10, ped_y_base + 0.28 * sc_h, vz + sgn * 0.04, 0.155),
             (face_x + 0.12, ped_y_base + 0.54 * sc_h, vz + sgn * 0.02, 0.165),
             (face_x + 0.14, ped_y_base + 0.86 * sc_h, vz - sgn * 0.01, 0.118),
             (face_x + 0.15, ped_y_base + 1.06 * sc_h, vz - sgn * 0.02, 0.125)],
            segs=5, mat_idx=MAT_GORGON, aspect_x=0.72,
        )
        _add_tj_ellipsoid(bm, face_x + 0.15, ped_y_base + 1.24 * sc_h, vz - sgn * 0.03, 0.095, 0.105, 0.090, u_segs=6, v_segs=4, mat_idx=MAT_GORGON)
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.14, ped_y_base + 1.10 * sc_h, vz - sgn * 0.08, 0.042),
             (face_x + 0.18, ped_y_base + 1.32 * sc_h, t_cz + sgn * 1.06 * sc_w, 0.034)],
            segs=4, mat_idx=MAT_GORGON,
        )
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.15, ped_y_base + 1.06 * sc_h, vz - sgn * 0.04, 0.042),
             (face_x + 0.19, ped_y_base + 0.86 * sc_h, t_cz + sgn * 1.10 * sc_w, 0.034)],
            segs=4, mat_idx=MAT_GORGON,
        )
        _add_sculpted_wing_relief(bm, face_x + 0.08, ped_y_base + 1.08 * sc_h, vz + sgn * 0.08, sgn, 0.80 * sc_w, 0.22 * sc_h, 0.15, n_feathers=4, relief_d=0.12)

    # 5. Corner 3D Tritons, Plumed Corinthian Helmets & Minerva's Owls
    for sgn in (-1.0, 1.0):
        tz_body = t_cz + sgn * 2.46 * sc_w
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.12, ped_y_base + 0.22 * sc_h, tz_body, 0.145),
             (face_x + 0.14, ped_y_base + 0.46 * sc_h, tz_body - sgn * 0.04, 0.130),
             (face_x + 0.13, ped_y_base + 0.64 * sc_h, tz_body - sgn * 0.06, 0.102)],
            segs=5, mat_idx=MAT_GORGON, aspect_x=0.72,
        )
        _add_tj_ellipsoid(bm, face_x + 0.14, ped_y_base + 0.75 * sc_h, tz_body - sgn * 0.05, 0.085, 0.095, 0.085, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.12, ped_y_base + 0.20 * sc_h, tz_body + sgn * 0.08, 0.145),
             (face_x + 0.13, ped_y_base + 0.16 * sc_h, t_cz + sgn * 2.82 * sc_w, 0.128),
             (face_x + 0.14, ped_y_base + 0.36 * sc_h, t_cz + sgn * 3.10 * sc_w, 0.110),
             (face_x + 0.11, ped_y_base + 0.30 * sc_h, t_cz + sgn * 3.34 * sc_w, 0.085),
             (face_x + 0.09, ped_y_base + 0.18 * sc_h, t_cz + sgn * 3.16 * sc_w, 0.052)],
            segs=4, mat_idx=MAT_GORGON, aspect_x=0.75,
        )
        hlm_z, hlm_y = t_cz + sgn * 2.80 * sc_w, ped_y_base + 0.60 * sc_h
        _add_tj_ellipsoid(bm, face_x + 0.12, hlm_y, hlm_z, 0.088, 0.108, 0.108, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)
        owl_z, owl_y = t_cz + sgn * 3.58 * sc_w, ped_y_base + 0.18 * sc_h
        _add_tj_ellipsoid(bm, face_x + 0.09, owl_y, owl_z, 0.068, 0.105, 0.082, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)
        _add_tj_ellipsoid(bm, face_x + 0.10, owl_y + 0.11, owl_z, 0.062, 0.064, 0.068, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)

    # 6. Heavy 3D Dentilled & Modillion Raking Cornices + 4 Carved Stone Acroteria
    rk_half_w = ped_half_w + 0.50
    rk_y_eave = ped_y_base - 0.06
    rk_y_apex = ped_y_apex + 0.38
    for sgn in (-1.0, 1.0):
        z_eave = t_cz + sgn * rk_half_w
        add_tj_beam_3d(bm, (face_x + 0.10, rk_y_eave + 0.02, z_eave), (face_x + 0.10, rk_y_apex - 0.16, t_cz), 0.18, 0.085, MAT_FRIEZE)
        add_tj_beam_3d(bm, (face_x + 0.24, rk_y_eave + 0.19, z_eave), (face_x + 0.24, rk_y_apex + 0.02, t_cz), 0.30, 0.13, MAT_LIMESTONE)
        add_tj_beam_3d(bm, (face_x + 0.32, rk_y_eave + 0.32, z_eave), (face_x + 0.32, rk_y_apex + 0.14, t_cz), 0.32, 0.07, MAT_FRIEZE)
        n_mod = 9
        for mi in range(n_mod):
            t = (mi + 0.5) / n_mod
            mz = z_eave + (t_cz - z_eave) * t
            my = (rk_y_eave + 0.08) + ((rk_y_apex - 0.10) - (rk_y_eave + 0.08)) * t
            add_tj_box(bm, face_x, face_x + 0.32, my - 0.085, my + 0.045, mz - 0.085, mz + 0.085, MAT_FRIEZE)
        # Rear West raking cornice
        add_tj_beam_3d(bm, (back_x - 0.20, rk_y_eave + 0.19, z_eave), (back_x - 0.20, rk_y_apex + 0.02, t_cz), 0.24, 0.13, MAT_FRIEZE)

    _add_tj_acroterion_palmette(bm, face_x + 0.22, rk_y_apex + 0.10, t_cz,                  face_axis="x", face_sgn=1.0, scale=1.16)
    _add_tj_acroterion_palmette(bm, face_x + 0.22, ped_y_base + 0.12, t_cz - ped_half_w - 0.30, face_axis="x", face_sgn=1.0, scale=0.86)
    _add_tj_acroterion_palmette(bm, face_x + 0.22, ped_y_base + 0.12, t_cz + ped_half_w + 0.30, face_axis="x", face_sgn=1.0, scale=0.86)
    _add_tj_acroterion_palmette(bm, back_x - 0.20, rk_y_apex + 0.10, t_cz,                  face_axis="x", face_sgn=-1.0, scale=0.92)


# ==============================================================================
# 3. MONUMENTAL CARVED FOUR-GODS SACRIFICIAL ALTAR (-21.5, 0.0, -38.0)
# ==============================================================================

def _build_sacrificial_altar(bm, ax: float, az: float):
    """Monumental Roman Four-Gods Sacrificial Altar with stepped podium, deity reliefs, pulvini & bronze fire-basin."""
    add_tj_box(bm, ax - 1.65, ax + 1.65, 0.00, 0.18, az - 1.65, az + 1.65, MAT_WEATHERED)
    add_tj_box(bm, ax - 1.36, ax + 1.36, 0.18, 0.36, az - 1.36, az + 1.36, MAT_WEATHERED)
    add_tj_box(bm, ax - 1.08, ax + 1.08, 0.36, 0.50, az - 1.08, az + 1.08, MAT_LIMESTONE)
    add_tj_box(bm, ax - 0.96, ax + 0.96, 0.50, 0.58, az - 0.96, az + 0.96, MAT_WEATHERED)
    add_tj_box(bm, ax - 0.89, ax + 0.89, 0.58, 0.66, az - 0.89, az + 0.89, MAT_FRIEZE)
    add_tj_box(bm, ax - 0.80, ax + 0.80, 0.66, 1.58, az - 0.80, az + 0.80, MAT_LIMESTONE)

    for dx in (-0.76, 0.76):
        for dz in (-0.76, 0.76):
            add_tj_box(bm, ax + dx - 0.11, ax + dx + 0.11, 0.66, 1.58, az + dz - 0.11, az + dz + 0.11, MAT_FRIEZE)

    sides = [(1.0, 0.0, 0.0, 1.0), (-1.0, 0.0, 0.0, -1.0), (0.0, 1.0, -1.0, 0.0), (0.0, -1.0, 1.0, 0.0)]
    for idx_s, (nx, nz, tx, tz) in enumerate(sides):
        def sbox(u0, u1, y0, y1, d0, d1, mat_i):
            x0, x1 = ax + nx * d0 + tx * u0, ax + nx * d1 + tx * u1
            z0, z1 = az + nz * d0 + tz * u0, az + nz * d1 + tz * u1
            add_tj_box(bm, min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), mat_i)

        sbox(-0.48,  0.48, 0.70, 0.77, 0.80, 0.87, MAT_FRIEZE)
        sbox(-0.48, -0.39, 0.77, 1.46, 0.80, 0.86, MAT_FRIEZE)
        sbox( 0.39,  0.48, 0.77, 1.46, 0.80, 0.86, MAT_FRIEZE)
        sbox(-0.48,  0.48, 1.44, 1.52, 0.80, 0.87, MAT_FRIEZE)
        sbox(-0.39,  0.39, 0.77, 1.44, 0.805, 0.83, MAT_WEATHERED)

        def rpt(u, y, d):
            return (ax + nx * d + tx * u, y, az + nz * d + tz * u)

        _add_tj_tube_curve(bm, [(*rpt(0.0, 0.82, 0.855), 0.12), (*rpt(0.0, 1.22, 0.865), 0.098)], segs=4, mat_idx=MAT_FRIEZE)
        hx, hy, hz = rpt(0.0, 1.34, 0.865)
        _add_tj_ellipsoid(bm, hx, hy, hz, 0.058 if abs(nx) < 0.5 else 0.044, 0.070, 0.058 if abs(nz) < 0.5 else 0.044, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
        s_u = 0.21 if (idx_s % 2 == 0) else -0.21
        add_tj_beam_3d(bm, rpt(s_u, 0.80, 0.86), rpt(s_u, 1.40, 0.86), 0.018, 0.018, MAT_FRIEZE)

    add_tj_molded_cornice(bm, "x", az - 0.80, ax - 0.84, ax + 0.84, 1.58, 0.25, proj_dir=-1, depth=0.22, with_dentils=True, dentil_spacing=0.45)
    add_tj_molded_cornice(bm, "x", az + 0.80, ax - 0.84, ax + 0.84, 1.58, 0.25, proj_dir=+1, depth=0.22, with_dentils=True, dentil_spacing=0.45)
    add_tj_molded_cornice(bm, "z", ax - 0.80, az - 0.84, az + 0.84, 1.58, 0.25, proj_dir=-1, depth=0.22, with_dentils=True, dentil_spacing=0.45)
    add_tj_molded_cornice(bm, "z", ax + 0.80, az - 0.84, az + 0.84, 1.58, 0.25, proj_dir=+1, depth=0.22, with_dentils=True, dentil_spacing=0.45)
    add_tj_box(bm, ax - 1.00, ax + 1.00, 1.76, 1.84, az - 1.00, az + 1.00, MAT_LIMESTONE)

    for sgn_z in (-1.0, 1.0):
        pz, py = az + sgn_z * 0.78, 1.95
        _add_tj_tube_curve(bm, [(ax - 0.92, py, pz, 0.13), (ax, py, pz, 0.108), (ax + 0.92, py, pz, 0.13)], segs=6, mat_idx=MAT_FRIEZE)
        add_tj_box(bm, ax - 0.10, ax + 0.10, 1.83, 2.08, pz - 0.13, pz + 0.13, MAT_LIMESTONE)
        for sgn_x in (-1.0, 1.0):
            _add_tj_ellipsoid(bm, ax + sgn_x * 0.95, py, pz, 0.046, 0.118, 0.118, u_segs=6, v_segs=3, mat_idx=MAT_BRONZE)

    basin_profile = [
        (0.38, 1.84), (0.44, 1.89), (0.58, 1.97), (0.62, 2.00),
        (0.55, 2.01), (0.44, 1.95), (0.24, 1.92), (0.01, 1.96),
    ]
    add_tj_lathe(bm, ax, az, basin_profile, segs=14, mat_idx=MAT_BRONZE)


# ==============================================================================
# 4. 2ND-CENTURY FLANKING SIDE CHAPELS (North & South of Temple Steps)
# ==============================================================================

def _build_side_chapel(bm, x0: float, x1: float, z0: float, z1: float, side_sgn: float):
    """
    2nd-Century AD Roman prostyle side chapel flanking the Temple of Sulis Minerva stairway:
      - North Side Chapel: X[-31.8..-27.6], Z[-45.8..-42.6] (side_sgn = -1.0)
      - South Side Chapel: X[-31.8..-27.6], Z[-33.4..-30.2] (side_sgn = +1.0)
    Faces East (+X) with distyle fluted columns, molded entablature, carved pediment & terracotta gable roof.
    Cleanly notches around Temple Podium corner (X < -31.18, Z inside [-43.2..-32.8]) so ZERO z-fighting!
    """
    cz = 0.5 * (z0 + z1)
    hw = 0.5 * (z1 - z0)  # 1.60m
    plinth_y = 0.42
    wall_top = 3.62
    ent_top = 4.14
    ped_apex = 5.16

    # 1. Stepped Base Plinth (cleanly clears Temple Podium corner X[-31.8..-31.18], Z[-43.22..-32.78])
    if side_sgn < 0:
        # North chapel: Z = -45.8 .. -42.6; podium reaches Z = -43.2 at X <= -31.2
        add_tj_box(bm, -31.16, x1, 0.00, 0.22, z0 - 0.06, z1 + 0.02, MAT_WEATHERED)
        add_tj_box(bm, -31.16, x1 - 0.06, 0.22, plinth_y, z0, z1, MAT_LIMESTONE)
        add_tj_box(bm, x0, -31.16, 0.00, 0.22, z0 - 0.06, -43.26, MAT_WEATHERED)
        add_tj_box(bm, x0, -31.16, 0.22, plinth_y, z0, -43.26, MAT_LIMESTONE)
    else:
        # South chapel: Z = -33.4 .. -30.2; podium reaches Z = -32.8 at X <= -31.2
        add_tj_box(bm, -31.16, x1, 0.00, 0.22, z0 - 0.02, z1 + 0.06, MAT_WEATHERED)
        add_tj_box(bm, -31.16, x1 - 0.06, 0.22, plinth_y, z0, z1, MAT_LIMESTONE)
        add_tj_box(bm, x0, -31.16, 0.00, 0.22, -32.74, z1 + 0.06, MAT_WEATHERED)
        add_tj_box(bm, x0, -31.16, 0.22, plinth_y, -32.74, z1, MAT_LIMESTONE)

    # 2 Front entrance steps at East face (X = x1 .. x1 + 0.52)
    add_tj_box(bm, x1 - 0.04, x1 + 0.26, 0.00, 0.28, cz - 1.15, cz + 1.15, MAT_LIMESTONE)
    add_tj_box(bm, x1 + 0.26, x1 + 0.54, 0.00, 0.14, cz - 1.15, cz + 1.15, MAT_WEATHERED)

    # 2. Cella Walls (X = x0 .. x0 + 2.80 = -31.8 .. -29.0)
    cella_x1 = x0 + 2.80  # -29.0
    wt = 0.34
    # Outer side wall (away from temple steps)
    if side_sgn < 0:
        add_tj_box(bm, x0, cella_x1, plinth_y, wall_top, z0, z0 + wt, MAT_LIMESTONE)
        # Inner side wall (against temple cheek-wall & stepped above podium at rear)
        add_tj_box(bm, -31.16, cella_x1, plinth_y, wall_top, z1 - wt, z1, MAT_LIMESTONE)
        add_tj_box(bm, x0, -31.16, TEMPLE_PODIUM_Y + 0.02, wall_top, z1 - wt, z1, MAT_LIMESTONE)
        # Back wall (split cleanly around podium corner)
        add_tj_box(bm, x0, x0 + wt, plinth_y, wall_top, z0 + wt, -43.26, MAT_LIMESTONE)
        add_tj_box(bm, x0, x0 + wt, TEMPLE_PODIUM_Y + 0.02, wall_top, -43.26, z1 - wt, MAT_LIMESTONE)
    else:
        add_tj_box(bm, x0, cella_x1, plinth_y, wall_top, z1 - wt, z1, MAT_LIMESTONE)
        add_tj_box(bm, -31.16, cella_x1, plinth_y, wall_top, z0, z0 + wt, MAT_LIMESTONE)
        add_tj_box(bm, x0, -31.16, TEMPLE_PODIUM_Y + 0.02, wall_top, z0, z0 + wt, MAT_LIMESTONE)
        add_tj_box(bm, x0, x0 + wt, plinth_y, wall_top, -32.74, z1 - wt, MAT_LIMESTONE)
        add_tj_box(bm, x0, x0 + wt, TEMPLE_PODIUM_Y + 0.02, wall_top, z0 + wt, -32.74, MAT_LIMESTONE)

    # Front cella jamb cheeks + lintel framing open shrine doorway (Z = cz ± 0.72, Y = plinth_y .. 2.75)
    add_tj_box(bm, cella_x1 - wt, cella_x1, plinth_y, wall_top, z0 + wt, cz - 0.72, MAT_LIMESTONE)
    add_tj_box(bm, cella_x1 - wt, cella_x1, plinth_y, wall_top, cz + 0.72, z1 - wt, MAT_LIMESTONE)
    add_tj_box(bm, cella_x1 - wt, cella_x1, 2.75, wall_top, cz - 0.72, cz + 0.72, MAT_LIMESTONE)
    add_tj_box(bm, cella_x1 - 0.04, cella_x1 + 0.08, 2.72, 2.94, cz - 0.88, cz + 0.88, MAT_FRIEZE)

    # Interior opus red back panel + small carved votive altar pedestal with bronze dish
    add_tj_box(bm, x0 + wt + 0.02, x0 + wt + 0.10, plinth_y + 0.50, wall_top - 0.20, cz - 0.90, cz + 0.90, MAT_OPUS_RED)
    add_tj_box(bm, x0 + 0.90, x0 + 1.56, plinth_y, plinth_y + 0.88, cz - 0.34, cz + 0.34, MAT_FRIEZE)
    add_tj_lathe(bm, x0 + 1.23, cz, [(0.16, plinth_y + 0.88), (0.26, plinth_y + 1.02), (0.22, plinth_y + 1.05), (0.02, plinth_y + 0.98)], segs=8, mat_idx=MAT_BRONZE)

    # Engaged exterior corner pilasters on antae
    _add_engaged_pilaster(bm, cella_x1, z0 + 0.18, plinth_y, wall_top, "+x", half_w=0.18, depth=0.10)
    _add_engaged_pilaster(bm, cella_x1, z1 - 0.18, plinth_y, wall_top, "+x", half_w=0.18, depth=0.10)

    # 3. Distyle Front Fluted Corinthian Columns (X = x1 - 0.35 = -27.95, H = 3.20m)
    col_x = x1 - 0.35
    for fz in (cz - 1.12, cz + 1.12):
        add_tj_fluted_column(bm, col_x, plinth_y, fz, wall_top - plinth_y, r_bot=0.17, r_top=0.14, flutes=10, detail="medium")

    # 4. Molded Entablature & Dentilled Cornice
    add_tj_box(bm, x0 - 0.04, x1 - 0.08, wall_top, wall_top + 0.24, z0 - 0.04, z1 + 0.04, MAT_LIMESTONE)
    add_tj_box(bm, x0 - 0.06, x1 - 0.06, wall_top + 0.24, ent_top, z0 - 0.06, z1 + 0.06, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "z", x1 - 0.06, z0 - 0.12, z1 + 0.12, wall_top + 0.26, 0.26, proj_dir=+1, depth=0.22, with_dentils=True, dentil_spacing=0.38)
    add_tj_molded_cornice(bm, "x", z0 - 0.06, x0 - 0.08, x1 - 0.04, wall_top + 0.26, 0.26, proj_dir=-1, depth=0.20, with_dentils=False)
    add_tj_molded_cornice(bm, "x", z1 + 0.06, x0 - 0.08, x1 - 0.04, wall_top + 0.26, 0.26, proj_dir=+1, depth=0.20, with_dentils=False)

    # 5. Carved Triangular Pediment Gable (facing East +X) with sculpted solar patera medallion & acroteria
    ped_hw = hw + 0.10
    bm_p = bmesh.new()
    e0 = bm_p.verts.new(tj(x1 - 0.08, ent_top, cz - ped_hw))
    e1 = bm_p.verts.new(tj(x1 - 0.08, ent_top, cz + ped_hw))
    e2 = bm_p.verts.new(tj(x1 - 0.08, ped_apex, cz))
    w0 = bm_p.verts.new(tj(x0 - 0.04, ent_top, cz - ped_hw))
    w1 = bm_p.verts.new(tj(x0 - 0.04, ent_top, cz + ped_hw))
    w2 = bm_p.verts.new(tj(x0 - 0.04, ped_apex, cz))
    for poly in [(e1, e0, e2), (w0, w1, w2), (w0, w1, e1, e0), (e0, e2, w2, w0), (e2, e1, w1, w2)]:
        bm_p.faces.new(poly)
    merge_bm(bm, bm_p, MAT_LIMESTONE)

    # Tympanum patera shield boss & flanking garlands + raking cornice + 3 acroteria
    _add_tj_ellipsoid(bm, x1 - 0.04, ent_top + 0.42, cz, 0.08, 0.26, 0.26, u_segs=10, v_segs=4, mat_idx=MAT_FRIEZE)
    _add_tj_ellipsoid(bm, x1 + 0.01, ent_top + 0.42, cz, 0.05, 0.11, 0.11, u_segs=6, v_segs=3, mat_idx=MAT_BRONZE)
    for sgn in (-1.0, 1.0):
        add_tj_beam_3d(bm, (x1 + 0.02, ent_top + 0.04, cz + sgn * (ped_hw + 0.16)), (x1 + 0.02, ped_apex + 0.12, cz), 0.12, 0.08, MAT_FRIEZE)
        add_tj_beam_3d(bm, (x0 - 0.08, ent_top + 0.04, cz + sgn * (ped_hw + 0.16)), (x0 - 0.08, ped_apex + 0.12, cz), 0.10, 0.08, MAT_FRIEZE)
    _add_tj_acroterion_palmette(bm, x1 + 0.02, ped_apex + 0.14, cz, face_axis="x", face_sgn=1.0, scale=0.48)
    _add_tj_acroterion_palmette(bm, x1 + 0.02, ent_top + 0.06, cz - ped_hw - 0.10, face_axis="x", face_sgn=1.0, scale=0.38)
    _add_tj_acroterion_palmette(bm, x1 + 0.02, ent_top + 0.06, cz + ped_hw + 0.10, face_axis="x", face_sgn=1.0, scale=0.38)

    # 6. Pitched 3D Imbrex-Ridged Terracotta Gable Roof (ridge runs E-W!)
    add_tj_tiled_roof_slope(
        bm, x0 - 0.20, x1 - 0.02, cz - ped_hw - 0.24, cz,
        ent_top + 0.08, ped_apex + 0.24,
        slope_axis="z", thickness=0.20, imbrex_spacing=0.62,
        with_rafters=True, rafter_spacing=1.25, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, x0 - 0.20, x1 - 0.02, cz, cz + ped_hw + 0.24,
        ped_apex + 0.24, ent_top + 0.08,
        slope_axis="z", thickness=0.20, imbrex_spacing=0.62,
        with_rafters=True, rafter_spacing=1.25, with_eaves=True, with_ridge=False,
    )


# ==============================================================================
# 5. FACADE OF THE FOUR SEASONS (X[-28.5..-21.0], Z[-51.4..-47.2], Facing South +Z)
# ==============================================================================

def _build_facade_four_seasons(bm, x0: float, x1: float, z0: float, z1: float):
    """
    Authentic 4th-Century Bath 'Facade of the Four Seasons' Monumental Shrine facing South (+Z):
      - Stepped Bath-stone podium & broad South approach steps
      - 4 tall fluted Corinthian pilasters dividing the South facade into 3 monumental bays
      - Central recessed arched shrine bay with carved dedication frieze & votive altar
      - 4 sculpted high-relief Four Seasons Cupid niches (Spring, Summer, Autumn, Winter)
      - Classical triangular pediment crowned by a 3D sculpted Luna (Moon Goddess) circular
        medallion with crescent moon horns & chariot whip, dentilled cornices & acroteria
      - Pitched 3D imbrex-ridged terracotta gable roof (ridge running N-S)
    """
    cx = 0.5 * (x0 + x1)  # -24.75
    hw = 0.5 * (x1 - x0)  # 3.75m
    plinth_y = 0.44
    wall_top = 4.46
    ent_top = 5.12
    ped_apex = 6.56
    front_z = z1 - 0.28   # -47.48

    # 1. Stepped Base Plinth & South Steps
    add_tj_box(bm, x0 - 0.10, x1 + 0.10, 0.00, 0.22, z0, z1 + 0.06, MAT_WEATHERED)
    add_tj_box(bm, x0, x1, 0.22, plinth_y, z0 + 0.04, front_z + 0.24, MAT_LIMESTONE)
    add_tj_box(bm, cx - 2.40, cx + 2.40, 0.00, 0.30, z1, z1 + 0.32, MAT_LIMESTONE)
    add_tj_box(bm, cx - 2.55, cx + 2.55, 0.00, 0.15, z1 + 0.32, z1 + 0.64, MAT_WEATHERED)

    # 2. Main Bath-Stone Shrine Body (Z = z0 + 0.12 .. front_z, with central recessed niche bay!)
    add_tj_box(bm, x0 + 0.10, x1 - 0.10, plinth_y, wall_top, z0 + 0.12, front_z - 0.72, MAT_LIMESTONE)
    # Left & Right forward pier wings flanking the central arched niche bay (cx ± 1.05)
    add_tj_box(bm, x0 + 0.10, cx - 1.05, plinth_y, wall_top, front_z - 0.72, front_z, MAT_LIMESTONE)
    add_tj_box(bm, cx + 1.05, x1 - 0.10, plinth_y, wall_top, front_z - 0.72, front_z, MAT_LIMESTONE)
    # Central arched niche header + red opus signinum recessed back + votive pedestal
    add_tj_arch_bay(
        bm, cx, front_z - 0.36, "x", span_clear=2.10, thickness=0.72, spring_y=2.68, top_y=wall_top,
        segs=7, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE, with_keystone=True, with_archivolt=True, arch_depth=0.28,
    )
    add_tj_box(bm, cx - 1.02, cx + 1.02, plinth_y + 0.55, 3.62, front_z - 0.71, front_z - 0.63, MAT_OPUS_RED)
    add_tj_box(bm, cx - 1.02, cx + 1.02, plinth_y, plinth_y + 0.55, front_z - 0.71, front_z - 0.61, MAT_WEATHERED)
    add_tj_box(bm, cx - 0.44, cx + 0.44, plinth_y, plinth_y + 0.96, front_z - 0.56, front_z - 0.12, MAT_FRIEZE)
    add_tj_lathe(bm, cx, front_z - 0.34, [(0.18, plinth_y + 0.96), (0.30, plinth_y + 1.14), (0.26, plinth_y + 1.18), (0.02, plinth_y + 1.08)], segs=10, mat_idx=MAT_BRONZE)

    # Carved Dedication Inscription Tablet above the central arch (G. Protacius)
    add_tj_box(bm, cx - 1.24, cx + 1.24, 3.92, 4.38, front_z - 0.02, front_z + 0.10, MAT_FRIEZE)
    add_tj_box(bm, cx - 1.12, cx + 1.12, 4.00, 4.30, front_z + 0.08, front_z + 0.12, MAT_LIMESTONE)
    add_tj_box(bm, cx - 0.96, cx + 0.96, 4.18, 4.23, front_z + 0.11, front_z + 0.14, MAT_BRONZE)
    add_tj_box(bm, cx - 0.82, cx + 0.82, 4.06, 4.11, front_z + 0.11, front_z + 0.14, MAT_BRONZE)

    # 3. Four Tall Fluted Corinthian Pilasters across South Facade (+ side corner pilasters)
    pil_xs = (x0 + 0.38, cx - 1.26, cx + 1.26, x1 - 0.38)
    for px in pil_xs:
        _add_engaged_pilaster(bm, px, front_z, plinth_y, wall_top, "+z", half_w=0.24, depth=0.18, with_flutes=True)
    # Side wall engaged pilasters
    for pz in (z0 + 0.55, 0.5 * (z0 + front_z), front_z - 0.35):
        _add_engaged_pilaster(bm, x0 + 0.10, pz, plinth_y, wall_top, "-x", half_w=0.20, depth=0.12)
        _add_engaged_pilaster(bm, x1 - 0.10, pz, plinth_y, wall_top, "+x", half_w=0.20, depth=0.12)

    # 4. Four Carved Niches for the Four Seasons (2 per flanking bay, upper & lower!)
    bay_xs = (0.5 * (pil_xs[0] + pil_xs[1]), 0.5 * (pil_xs[2] + pil_xs[3]))  # -27.19, -22.31
    for b_idx, bx in enumerate(bay_xs):
        for r_idx, (ny0, ny1) in enumerate(((1.05, 2.38), (2.72, 4.02))):
            # Molded niche sill, jambs, lintel & recessed panel
            add_tj_box(bm, bx - 0.52, bx + 0.52, ny0 - 0.10, ny0, front_z - 0.02, front_z + 0.14, MAT_FRIEZE)
            add_tj_box(bm, bx - 0.50, bx - 0.40, ny0, ny1, front_z - 0.02, front_z + 0.10, MAT_FRIEZE)
            add_tj_box(bm, bx + 0.40, bx + 0.50, ny0, ny1, front_z - 0.02, front_z + 0.10, MAT_FRIEZE)
            add_tj_box(bm, bx - 0.52, bx + 0.52, ny1, ny1 + 0.12, front_z - 0.02, front_z + 0.14, MAT_FRIEZE)
            add_tj_box(bm, bx - 0.40, bx + 0.40, ny0, ny1, front_z - 0.01, front_z + 0.03, MAT_WEATHERED)
            # Sculpted 3D winged Cupid / Season Genius relief figure inside niche
            fy = ny0 + 0.18
            _add_tj_tube_curve(
                bm,
                [(bx, fy, front_z + 0.075, 0.11),
                 (bx + (0.04 if (b_idx + r_idx) % 2 == 0 else -0.04), fy + 0.44, front_z + 0.085, 0.125),
                 (bx, fy + 0.72, front_z + 0.08, 0.095)],
                segs=5, mat_idx=MAT_FRIEZE, aspect_z=0.68,
            )
            _add_tj_ellipsoid(bm, bx, fy + 0.88, front_z + 0.085, 0.092, 0.102, 0.075, u_segs=6, v_segs=4, mat_idx=MAT_FRIEZE)
            # Little Cupid wings behind shoulders
            for wsgn in (-1.0, 1.0):
                _add_tj_sculpted_petal(
                    bm, (bx + wsgn * 0.08, fy + 0.68, front_z + 0.06),
                    (bx + wsgn * 0.32, fy + 0.84, front_z + 0.05),
                    (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), half_w=0.065, thick=0.04, mat_idx=MAT_FRIEZE,
                )

    # 5. Classical Entablature & 3D Dentilled Cornice
    add_tj_box(bm, x0, x1, wall_top, wall_top + 0.26, z0 + 0.08, front_z + 0.08, MAT_LIMESTONE)
    add_tj_box(bm, x0 - 0.02, x1 + 0.02, wall_top + 0.26, ent_top, z0 + 0.06, front_z + 0.10, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "x", front_z + 0.10, x0 - 0.14, x1 + 0.14, wall_top + 0.30, 0.34, proj_dir=+1, depth=0.30, with_dentils=True, dentil_spacing=0.44)
    add_tj_molded_cornice(bm, "z", x0, z0 + 0.06, front_z + 0.12, wall_top + 0.30, 0.34, proj_dir=-1, depth=0.24, with_dentils=False)
    add_tj_molded_cornice(bm, "z", x1, z0 + 0.06, front_z + 0.12, wall_top + 0.30, 0.34, proj_dir=+1, depth=0.24, with_dentils=False)

    # 6. Triangular Pediment with 3D Sculpted Luna (Moon Goddess) Medallion!
    ped_hw = hw + 0.06
    bm_p = bmesh.new()
    f0 = bm_p.verts.new(tj(cx - ped_hw, ent_top, front_z + 0.08))
    f1 = bm_p.verts.new(tj(cx + ped_hw, ent_top, front_z + 0.08))
    f2 = bm_p.verts.new(tj(cx, ped_apex, front_z + 0.08))
    b0 = bm_p.verts.new(tj(cx - ped_hw, ent_top, z0 + 0.08))
    b1 = bm_p.verts.new(tj(cx + ped_hw, ent_top, z0 + 0.08))
    b2 = bm_p.verts.new(tj(cx, ped_apex, z0 + 0.08))
    for poly in [(f0, f1, f2), (b1, b0, b2), (b0, b1, f1, f0), (f1, f2, b2, b1), (f2, f0, b0, b2)]:
        bm_p.faces.new(poly)
    merge_bm(bm, bm_p, MAT_LIMESTONE)

    # 3D Luna Medallion Ring + Bust of Luna + Sweeping Crescent Moon Horns + Whip
    med_y = ent_top + 0.62
    med_z = front_z + 0.14
    med_r = 0.54
    med_pts = [
        (cx + med_r * math.cos(2.0 * math.pi * i / 18.0), med_y + med_r * math.sin(2.0 * math.pi * i / 18.0), med_z + 0.04, 0.085)
        for i in range(18)
    ]
    _add_tj_tube_curve(bm, med_pts, segs=5, mat_idx=MAT_FRIEZE, aspect_z=0.72, closed_loop=True)
    _add_tj_ellipsoid(bm, cx, med_y, med_z - 0.02, med_r * 0.88, med_r * 0.88, 0.06, u_segs=12, v_segs=4, mat_idx=MAT_WEATHERED)
    # Crescent moon horns curving upward behind Luna's shoulders
    cres_pts = [
        (cx - 0.36, med_y + 0.24, med_z + 0.05, 0.036),
        (cx - 0.26, med_y - 0.14, med_z + 0.06, 0.058),
        (cx,        med_y - 0.24, med_z + 0.06, 0.066),
        (cx + 0.26, med_y - 0.14, med_z + 0.06, 0.058),
        (cx + 0.36, med_y + 0.24, med_z + 0.05, 0.036),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(cres_pts, 2), segs=5, mat_idx=MAT_GOLD, aspect_z=0.65)
    # Sculpted bust & head of Luna
    _add_tj_ellipsoid(bm, cx, med_y - 0.18, med_z + 0.08, 0.20, 0.16, 0.09, u_segs=8, v_segs=4, mat_idx=MAT_FRIEZE)
    _add_tj_ellipsoid(bm, cx, med_y + 0.10, med_z + 0.10, 0.14, 0.17, 0.11, u_segs=8, v_segs=4, mat_idx=MAT_FRIEZE)
    # Flanking sculpted pediment foliate scrolls
    for sgn in (-1.0, 1.0):
        sc_pts = [
            (cx + sgn * 0.68, ent_top + 0.56, med_z + 0.02, 0.052),
            (cx + sgn * 1.45, ent_top + 0.34, med_z + 0.02, 0.044),
            (cx + sgn * 2.25, ent_top + 0.22, med_z + 0.01, 0.034),
        ]
        _add_tj_tube_curve(bm, sc_pts, segs=4, mat_idx=MAT_FRIEZE, aspect_z=0.70)

    # Raking cornices & 3 stone palmette acroteria
    for sgn in (-1.0, 1.0):
        add_tj_beam_3d(bm, (cx + sgn * (ped_hw + 0.22), ent_top + 0.06, front_z + 0.20), (cx, ped_apex + 0.18, front_z + 0.20), 0.16, 0.10, MAT_FRIEZE)
        add_tj_beam_3d(bm, (cx + sgn * (ped_hw + 0.22), ent_top + 0.06, z0 + 0.04), (cx, ped_apex + 0.18, z0 + 0.04), 0.12, 0.10, MAT_FRIEZE)
    _add_tj_acroterion_palmette(bm, cx, ped_apex + 0.16, front_z + 0.20, face_axis="z", face_sgn=1.0, scale=0.72)
    _add_tj_acroterion_palmette(bm, cx - ped_hw - 0.14, ent_top + 0.08, front_z + 0.20, face_axis="z", face_sgn=1.0, scale=0.52)
    _add_tj_acroterion_palmette(bm, cx + ped_hw + 0.14, ent_top + 0.08, front_z + 0.20, face_axis="z", face_sgn=1.0, scale=0.52)

    # 7. Pitched 3D Imbrex-Ridged Terracotta Gable Roof (ridge runs N-S along X = cx!)
    add_tj_tiled_roof_slope(
        bm, cx - ped_hw - 0.32, cx, z0 - 0.08, front_z + 0.12,
        ent_top + 0.10, ped_apex + 0.30,
        slope_axis="x", thickness=0.22, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, cx, cx + ped_hw + 0.32, z0 - 0.08, front_z + 0.12,
        ped_apex + 0.30, ent_top + 0.10,
        slope_axis="x", thickness=0.22, imbrex_spacing=0.68,
        with_rafters=True, rafter_spacing=1.40, with_eaves=True, with_ridge=False,
    )


# ==============================================================================
# 6. QUADRANGULAR MONUMENT (X[-19.2..-14.4], Z[-34.0..-29.2], Open-Roofed!)
# ==============================================================================

def _build_quadrangular_monument(bm, x0: float, x1: float, z0: float, z1: float):
    """
    Authentic Bath Quadrangular Sacred Monument matching ref_model_north_tholos_east.png:
      - Square open-roofed walled Bath-stone enclosure (4.8m x 4.8m)
      - Molded outer base plinth, corner pilasters, framed relief panels & West doorway portal
      - 4 mitered inward-sloping 3D imbrex-ridged terracotta parapet coping roofs framing the open sky court
      - Central carved votive altar pillar inside the open court
    """
    cx = 0.5 * (x0 + x1)  # -16.8
    cz = 0.5 * (z0 + z1)  # -31.6
    wt = 0.46
    wall_h = 3.25
    parapet_h = 3.55

    # Outer molded base plinth (leave West doorway Z[cz-0.78..cz+0.78] low threshold)
    add_tj_box(bm, x0 - 0.08, x1 + 0.08, 0.00, 0.36, z0 - 0.08, z0 + wt, MAT_WEATHERED)
    add_tj_box(bm, x0 - 0.08, x1 + 0.08, 0.00, 0.36, z1 - wt, z1 + 0.08, MAT_WEATHERED)
    add_tj_box(bm, x1 - wt, x1 + 0.08, 0.00, 0.36, z0 + wt, z1 - wt, MAT_WEATHERED)
    add_tj_box(bm, x0 - 0.08, x0 + wt, 0.00, 0.36, z0 + wt, cz - 0.78, MAT_WEATHERED)
    add_tj_box(bm, x0 - 0.08, x0 + wt, 0.00, 0.36, cz + 0.78, z1 - wt, MAT_WEATHERED)
    # Low stone doorway threshold step
    add_tj_box(bm, x0 - 0.14, x0 + wt + 0.06, 0.00, 0.12, cz - 0.86, cz + 0.86, MAT_LIMESTONE)

    # 4 Main Enclosure Walls (North, South, East solid; West with framed doorway portal)
    add_tj_box(bm, x0, x1, 0.36, parapet_h, z0, z0 + wt, MAT_LIMESTONE)
    add_tj_box(bm, x0, x1, 0.36, parapet_h, z1 - wt, z1, MAT_LIMESTONE)
    add_tj_box(bm, x1 - wt, x1, 0.36, parapet_h, z0 + wt, z1 - wt, MAT_LIMESTONE)
    add_tj_box(bm, x0, x0 + wt, 0.36, parapet_h, z0 + wt, cz - 0.78, MAT_LIMESTONE)
    add_tj_box(bm, x0, x0 + wt, 0.36, parapet_h, cz + 0.78, z1 - wt, MAT_LIMESTONE)
    add_tj_box(bm, x0, x0 + wt, 2.38, parapet_h, cz - 0.78, cz + 0.78, MAT_LIMESTONE)

    # West Doorway molded jambs & lintel hood
    add_tj_box(bm, x0 - 0.10, x0 + 0.04, 0.12, 2.40, cz - 0.94, cz - 0.76, MAT_FRIEZE)
    add_tj_box(bm, x0 - 0.10, x0 + 0.04, 0.12, 2.40, cz + 0.76, cz + 0.94, MAT_FRIEZE)
    add_tj_box(bm, x0 - 0.16, x0 + 0.06, 2.36, 2.66, cz - 1.04, cz + 1.04, MAT_FRIEZE)

    # Exterior corner pilasters & molded exterior parapet cornice
    for px in (x0 + 0.26, x1 - 0.26):
        _add_engaged_pilaster(bm, px, z0, 0.36, wall_h, "-z", half_w=0.20, depth=0.10)
        _add_engaged_pilaster(bm, px, z1, 0.36, wall_h, "+z", half_w=0.20, depth=0.10)
    for pz in (z0 + 0.26, z1 - 0.26):
        _add_engaged_pilaster(bm, x0, pz, 0.36, wall_h, "-x", half_w=0.20, depth=0.10)
        _add_engaged_pilaster(bm, x1, pz, 0.36, wall_h, "+x", half_w=0.20, depth=0.10)

    # Framed relief panels on North, South, East exterior faces
    add_tj_box(bm, cx - 1.15, cx + 1.15, 0.95, 2.55, z0 - 0.05, z0, MAT_WEATHERED)
    add_tj_box(bm, cx - 1.15, cx + 1.15, 0.95, 2.55, z1, z1 + 0.05, MAT_WEATHERED)
    add_tj_box(bm, x1, x1 + 0.05, 0.95, 2.55, cz - 1.15, cz + 1.15, MAT_WEATHERED)

    # Exterior top parapet stone coping ring
    add_tj_box(bm, x0 - 0.10, x1 + 0.10, parapet_h, parapet_h + 0.14, z0 - 0.10, z0 + 0.26, MAT_FRIEZE)
    add_tj_box(bm, x0 - 0.10, x1 + 0.10, parapet_h, parapet_h + 0.14, z1 - 0.26, z1 + 0.10, MAT_FRIEZE)
    add_tj_box(bm, x0 - 0.10, x0 + 0.26, parapet_h, parapet_h + 0.14, z0 + 0.26, z1 - 0.26, MAT_FRIEZE)
    add_tj_box(bm, x1 - 0.26, x1 + 0.10, parapet_h, parapet_h + 0.14, z0 + 0.26, z1 - 0.26, MAT_FRIEZE)

    # 4 Mitered Inward-Sloping 3D Imbrex-Ridged Terracotta Parapet Coping Roofs!
    # Outer high edge = wall centerline + 0.12 (inset cleanly against parapet coping),
    # Inner low eave overhangs 0.52m inward into the open square sky court!
    hi_x0, hi_x1 = x0 + 0.24, x1 - 0.24  # 4.32m square
    hi_z0, hi_z1 = z0 + 0.24, z1 - 0.24
    in_run = 0.86                         # slopes 0.86m inward -> leaves crisp 2.60m x 2.60m open sky court!
    lo_x0, lo_x1 = hi_x0 + in_run, hi_x1 - in_run
    lo_z0, lo_z1 = hi_z0 + in_run, hi_z1 - in_run
    y_hi, y_lo = 3.44, 3.04

    # North wall inward-sloping coping (slopes +Z)
    _add_mitered_tiled_roof(bm, "z", hi_z0, lo_z0, y_hi, y_lo, hi_x0, hi_x1, lo_x0, lo_x1, thickness=0.16, imbrex_spacing=0.52, with_rafters=False, with_eaves=True)
    # South wall inward-sloping coping (slopes -Z)
    _add_mitered_tiled_roof(bm, "z", hi_z1, lo_z1, y_hi, y_lo, hi_x0, hi_x1, lo_x0, lo_x1, thickness=0.16, imbrex_spacing=0.52, with_rafters=False, with_eaves=True)
    # West wall inward-sloping coping (slopes +X)
    _add_mitered_tiled_roof(bm, "x", hi_x0, lo_x0, y_hi, y_lo, hi_z0, hi_z1, lo_z0, lo_z1, thickness=0.16, imbrex_spacing=0.52, with_rafters=False, with_eaves=True)
    # East wall inward-sloping coping (slopes -X)
    _add_mitered_tiled_roof(bm, "x", hi_x1, lo_x1, y_hi, y_lo, hi_z0, hi_z1, lo_z0, lo_z1, thickness=0.16, imbrex_spacing=0.52, with_rafters=False, with_eaves=True)

    # 4 Diagonal mitered valley flashing tiles
    for (hx, hz, lx, lz) in (
        (hi_x0, hi_z0, lo_x0, lo_z0),
        (hi_x1, hi_z0, lo_x1, lo_z0),
        (hi_x0, hi_z1, lo_x0, lo_z1),
        (hi_x1, hi_z1, lo_x1, lo_z1),
    ):
        add_tj_beam_3d(bm, (hx, y_hi + 0.04, hz), (lx, y_lo + 0.04, lz), 0.075, 0.055, MAT_ROOF_TILE)

    # Interior sacred court floor plinth & central carved stone votive stele + bronze basin
    add_tj_box(bm, x0 + wt, x1 - wt, 0.00, 0.08, z0 + wt, z1 - wt, MAT_FLAGSTONE)
    add_tj_box(bm, cx - 0.56, cx + 0.56, 0.08, 0.28, cz - 0.56, cz + 0.56, MAT_WEATHERED)
    add_tj_box(bm, cx - 0.38, cx + 0.38, 0.28, 1.38, cz - 0.38, cz + 0.38, MAT_LIMESTONE)
    add_tj_box(bm, cx - 0.46, cx + 0.46, 1.38, 1.54, cz - 0.46, cz + 0.46, MAT_FRIEZE)
    add_tj_lathe(bm, cx, cz, [(0.24, 1.54), (0.36, 1.70), (0.32, 1.73), (0.02, 1.64)], segs=10, mat_idx=MAT_BRONZE)


# ==============================================================================
# 7. MAIN WING BUILDER: TEMPLE PRECINCT SANCTUARY (v2)
# ==============================================================================

def _apply_v2_temple_uvs(mesh, special_uv_rules=None, auto_smooth_deg: float = 45.0):
    """Applies crisp per-material world UVs, exact Gorgon orthographic UVs & edge smoothing."""
    uv_layer = mesh.uv_layers.get("UVMap") or mesh.uv_layers.active or mesh.uv_layers.new(name="UVMap")
    mesh.uv_layers.active = uv_layer
    verts = mesh.vertices
    mats = mesh.materials

    mat_scales = {
        "BathLimestone": 0.34,
        "BathWeatheredStone": 0.36,
        "BathFlagstone": 0.32,
        "BathOpusSigninum": 0.38,
        "BathCofferedVault": 0.32,
        "BathTerracottaRoof": 0.42,
        "BathCarvedFrieze": 0.45,
        "AntiqueBronze": 0.65,
        "GildedGold": 0.65,
        "BathCedarWood": 0.55,
        "BathVaultPlaster": 0.30,
    }

    for poly in mesh.polygons:
        m_name = mats[poly.material_index].name if poly.material_index < len(mats) else ""
        if m_name == "BathGorgonPediment" and special_uv_rules and "gorgon" in special_uv_rules:
            z_min, z_max, y_base, y_apex = special_uv_rules["gorgon"]
            for li in poly.loop_indices:
                co = verts[mesh.loops[li].vertex_index].co
                tz = -co.y
                ty = co.z
                u = (tz - z_min) / max(0.001, z_max - z_min)
                v = 0.16 + ((ty - y_base) / max(0.001, y_apex - y_base)) * 0.74
                uv_layer.data[li].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))
            continue

        scale = mat_scales.get(m_name, 0.35)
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


def build_temple_precinct():
    bm = bmesh.new()
    t_cz = TEMPLE_CZ  # -38.0
    podium_y = TEMPLE_PODIUM_Y  # 2.20

    # ==========================================================================
    # A. PRECINCT FLAGSTONE PAVEMENT (Exact bounds X[-54.0..-13.6], Z[-56.0..-24.2])
    # ==========================================================================
    add_tj_box(bm, TP_OUTER_X0, TP_OUTER_X1, -0.36, 0.00, TP_OUTER_Z0, TP_OUTER_Z1, MAT_FLAGSTONE)

    # Raised stylobate curbs framing the inner U-shaped portico walkaways (Y = 0.0..0.16)
    col_n_z = TP_OUTER_Z0 + TP_PORTICO_W - 0.15  # -51.75
    col_w_x = TP_OUTER_X0 + TP_PORTICO_W - 0.15  # -49.75
    col_s_z = TP_OUTER_Z1 - TP_PORTICO_W + 0.15  # -28.45
    wall_t = 0.65
    inner_n_z = TP_OUTER_Z0 + wall_t             # -55.35
    inner_w_x = TP_OUTER_X0 + wall_t             # -53.35
    inner_s_z = TP_OUTER_Z1 - wall_t             # -24.85
    inner_e_x = TP_OUTER_X1 - wall_t             # -14.25

    add_tj_box(bm, col_w_x - 0.34, inner_e_x, 0.00, 0.16, col_n_z - 0.34, col_n_z + 0.34, MAT_WEATHERED)
    add_tj_box(bm, col_w_x - 0.34, col_w_x + 0.34, 0.00, 0.16, col_n_z + 0.34, col_s_z - 0.34, MAT_WEATHERED)
    add_tj_box(bm, col_w_x - 0.34, SS_X0, 0.00, 0.16, col_s_z - 0.34, col_s_z + 0.34, MAT_WEATHERED)
    # Stone courtyard drainage gutter strips just inside the U-colonnade
    add_tj_box(bm, col_w_x + 0.44, inner_e_x - 0.04, -0.01, 0.03, col_n_z + 0.44, col_n_z + 0.60, MAT_WEATHERED)
    add_tj_box(bm, col_w_x + 0.44, col_w_x + 0.60, -0.01, 0.03, col_n_z + 0.60, col_s_z - 0.60, MAT_WEATHERED)
    add_tj_box(bm, col_w_x + 0.44, SS_X0 - 0.04, -0.01, 0.03, col_s_z - 0.60, col_s_z - 0.44, MAT_WEATHERED)

    # ==========================================================================
    # B. HIGH EXTERIOR PERIMETER WALLS + EAST PRECINCT WALL & TRIUMPHAL GATEWAY
    # ==========================================================================
    parapet_top = 6.55
    wall_y0 = -0.36  # Grounded flush to pavement slab base (seals cleanly against NE esplanade!)
    # North outer wall (X: -54.0 .. -13.6, Z: -56.0 .. -55.35)
    add_tj_box(bm, TP_OUTER_X0, TP_OUTER_X1, wall_y0, parapet_top, TP_OUTER_Z0, inner_n_z, MAT_LIMESTONE)
    add_tj_box(bm, TP_OUTER_X0 - 0.08, TP_OUTER_X1 + 0.08, parapet_top, parapet_top + 0.20, TP_OUTER_Z0 - 0.08, inner_n_z + 0.08, MAT_FRIEZE)
    add_tj_box(bm, inner_w_x, inner_e_x, 0.00, 0.66, inner_n_z, inner_n_z + 0.10, MAT_WEATHERED)

    # West outer wall (X: -54.0 .. -53.35, Z: -55.35 .. -24.85)
    add_tj_box(bm, TP_OUTER_X0, inner_w_x, wall_y0, parapet_top, inner_n_z, inner_s_z, MAT_LIMESTONE)
    add_tj_box(bm, TP_OUTER_X0 - 0.08, inner_w_x + 0.08, parapet_top, parapet_top + 0.20, inner_n_z + 0.08, inner_s_z - 0.08, MAT_FRIEZE)
    add_tj_box(bm, inner_w_x, inner_w_x + 0.10, 0.00, 0.66, inner_n_z + 0.10, inner_s_z - 0.10, MAT_WEATHERED)

    # South outer wall (ONLY West of Sacred Spring! X: -54.0 .. -25.6, Z: -24.85 .. -24.20)
    # Leaves X[-25.6..-13.6] at Z = -24.2 COMPLETELY OPEN for Sacred Spring Monumental Entrance!
    add_tj_box(bm, TP_OUTER_X0, SS_X0, wall_y0, parapet_top, inner_s_z, TP_OUTER_Z1, MAT_LIMESTONE)
    add_tj_box(bm, TP_OUTER_X0 - 0.08, SS_X0 + 0.04, parapet_top, parapet_top + 0.20, inner_s_z - 0.08, TP_OUTER_Z1 + 0.08, MAT_FRIEZE)
    add_tj_box(bm, inner_w_x, SS_X0 - 0.56, 0.00, 0.66, inner_s_z - 0.10, inner_s_z, MAT_WEATHERED)
    # South portico East termination return wall at X = -25.6 (cleanly abuts Sacred Spring West wall!)
    add_tj_box(bm, SS_X0 - 0.56, SS_X0, 0.00, parapet_top, col_s_z - 0.34, inner_s_z, MAT_LIMESTONE)
    add_tj_box(bm, SS_X0 - 0.62, SS_X0 + 0.04, parapet_top, parapet_top + 0.20, col_s_z - 0.40, inner_s_z - 0.08, MAT_FRIEZE)
    _add_engaged_pilaster(bm, SS_X0 - 0.56, col_s_z, 0.16, 4.46, "-x", half_w=0.26, depth=0.14)

    # East Precinct Wall (X = -14.25..-13.60, Z = -55.35..-24.20) split cleanly for East Gateway!
    gw = DOORWAYS["tp_to_nplaza"]  # pos=-13.6, c0=-40.2, c1=-35.8, h=4.6
    gw_z0, gw_z1 = gw["c0"], gw["c1"]
    gw_cz = 0.5 * (gw_z0 + gw_z1)  # -38.0
    gw_span = gw_z1 - gw_z0        # 4.40m
    gw_cx = 0.5 * (inner_e_x + TP_OUTER_X1)  # -13.925
    jamb_w = 0.90

    # North & South flanking wall panels strictly disjoint from Triumphal Gateway jamb piers (zero z-fighting!)
    add_tj_box(bm, inner_e_x, TP_OUTER_X1, wall_y0, parapet_top, inner_n_z, gw_z0 - jamb_w, MAT_LIMESTONE)
    add_tj_box(bm, inner_e_x - 0.08, TP_OUTER_X1 + 0.08, parapet_top, parapet_top + 0.20, inner_n_z + 0.08, gw_z0 - jamb_w - 0.02, MAT_FRIEZE)
    add_tj_box(bm, inner_e_x - 0.10, inner_e_x, 0.00, 0.66, inner_n_z + 0.10, gw_z0 - jamb_w - 0.02, MAT_WEATHERED)

    add_tj_box(bm, inner_e_x, TP_OUTER_X1, wall_y0, parapet_top, gw_z1 + jamb_w, TP_OUTER_Z1, MAT_LIMESTONE)
    add_tj_box(bm, inner_e_x - 0.08, TP_OUTER_X1 + 0.08, parapet_top, parapet_top + 0.20, gw_z1 + jamb_w + 0.02, TP_OUTER_Z1 + 0.04, MAT_FRIEZE)
    add_tj_box(bm, inner_e_x - 0.10, inner_e_x, 0.00, 0.66, gw_z1 + jamb_w + 0.02, TP_OUTER_Z1 - 0.06, MAT_WEATHERED)

    # Interior blind-arch panels & pilasters on East Precinct wall (facing West into courtyard)
    for pz in (-49.2, -45.4, -32.6, -28.0):
        _add_engaged_pilaster(bm, inner_e_x, pz, 0.00, 5.60, "-x", half_w=0.24, depth=0.14)
    for bz in (-47.3, -30.3):
        add_tj_box(bm, inner_e_x - 0.08, inner_e_x, 0.90, 3.65, bz - 1.15, bz + 1.15, MAT_WEATHERED)
        add_tj_arch_bay(
            bm, inner_e_x - 0.08, bz, "z", span_clear=1.90, thickness=0.16, spring_y=3.10, top_y=4.45,
            segs=5, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE, with_keystone=True, with_archivolt=False, arch_depth=0.18,
        )

    # Monumental East Precinct Triumphal Gateway (Z = -40.2..-35.8, Y = 0..4.6+ clear!)
    # Spring arch at Y = 4.20 -> crown Y = 6.40 -> full clear span 4.40m, clears Y=0..4.6 across center!
    for sgn in (-1.0, 1.0):
        jz = gw_cz + sgn * (gw_span * 0.5)
        jz0, jz1 = min(jz, jz + sgn * jamb_w), max(jz, jz + sgn * jamb_w)
        add_tj_box(bm, inner_e_x - 0.10, TP_OUTER_X1 + 0.10, wall_y0, 0.82, jz0, jz1, MAT_WEATHERED)
        add_tj_box(bm, inner_e_x - 0.08, TP_OUTER_X1 + 0.08, 0.82, 4.02, jz0, jz1, MAT_LIMESTONE)
        add_tj_box(bm, inner_e_x - 0.16, TP_OUTER_X1 + 0.16, 4.02, 4.24, jz0, jz1, MAT_FRIEZE)
        # Upper gateway pier masonry rising cleanly from impost (4.24) to triumphal entablature (6.72)
        add_tj_box(bm, inner_e_x - 0.06, TP_OUTER_X1 + 0.06, 4.24, 6.72, jz0, jz1, MAT_LIMESTONE)

    add_tj_arch_bay(
        bm, gw_cx, gw_cz, "z", span_clear=gw_span, thickness=0.72, spring_y=4.20, top_y=6.88,
        segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE, with_keystone=True, with_archivolt=True, arch_depth=0.40,
    )
    for sgn_x in (-1.0, 1.0):
        _add_tj_ellipsoid(bm, gw_cx + sgn_x * 0.48, 6.46, gw_cz, 0.11, 0.24, 0.18, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
        for sgn_z in (-1.0, 1.0):
            _add_tj_ellipsoid(bm, gw_cx + sgn_x * 0.39, 6.10, gw_cz + sgn_z * 1.72, 0.06, 0.28, 0.28, u_segs=8, v_segs=3, mat_idx=MAT_FRIEZE)
            _add_tj_ellipsoid(bm, gw_cx + sgn_x * 0.43, 6.10, gw_cz + sgn_z * 1.72, 0.04, 0.11, 0.11, u_segs=5, v_segs=2, mat_idx=MAT_BRONZE)

    # Engaged Fluted Corinthian Half-Columns flanking East & West faces of Triumphal Gateway
    for sgn_z in (-1.0, 1.0):
        cz_col = gw_cz + sgn_z * 2.78
        for sgn_x in (-1.0, 1.0):
            wf_x = gw_cx + sgn_x * 0.34
            p_out_x = wf_x + sgn_x * 0.36
            px0, px1 = min(wf_x - sgn_x * 0.02, p_out_x), max(wf_x - sgn_x * 0.02, p_out_x)
            add_tj_box(bm, px0, px1, 0.00, 0.26, cz_col - 0.34, cz_col + 0.34, MAT_WEATHERED)
            add_tj_box(bm, px0, px1, 0.26, 0.96, cz_col - 0.28, cz_col + 0.28, MAT_LIMESTONE)
            add_tj_box(bm, px0, px1, 0.96, 1.08, cz_col - 0.33, cz_col + 0.33, MAT_FRIEZE)
            _add_engaged_half_column(bm, wf_x, 1.08, cz_col, 5.66, out_sgn_x=sgn_x, r_bot=0.24, r_top=0.20)

    # Triumphal Entablature, Imperial Attic Dedication Superstructure & 4 Urn Finials
    add_tj_box(bm, gw_cx - 0.46, gw_cx + 0.46, 6.72, 7.00, gw_cz - 3.30, gw_cz + 3.30, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "z", gw_cx, gw_cz - 3.38, gw_cz + 3.38, 6.98, 0.38, proj_dir=0, depth=0.38, core_half=0.44, with_dentils=True, dentil_spacing=0.68)
    add_tj_box(bm, gw_cx - 0.42, gw_cx + 0.42, 7.36, 8.46, gw_cz - 3.22, gw_cz + 3.22, MAT_LIMESTONE)
    for sgn_x in (-1.0, 1.0):
        tx_f = gw_cx + sgn_x * 0.44
        tx0, tx1 = min(tx_f, tx_f + sgn_x * 0.08), max(tx_f, tx_f + sgn_x * 0.08)
        add_tj_box(bm, tx0, tx1, 7.48, 8.34, gw_cz - 2.15, gw_cz + 2.15, MAT_FRIEZE)
        tx2, tx3 = min(tx_f + sgn_x * 0.07, tx_f + sgn_x * 0.10), max(tx_f + sgn_x * 0.07, tx_f + sgn_x * 0.10)
        add_tj_box(bm, tx2, tx3, 7.58, 8.24, gw_cz - 1.98, gw_cz + 1.98, MAT_LIMESTONE)
        bx0, bx1 = min(tx_f + sgn_x * 0.08, tx_f + sgn_x * 0.12), max(tx_f + sgn_x * 0.08, tx_f + sgn_x * 0.12)
        add_tj_box(bm, bx0, bx1, 8.02, 8.08, gw_cz - 1.78, gw_cz + 1.78, MAT_BRONZE)
        add_tj_box(bm, bx0, bx1, 7.72, 7.78, gw_cz - 1.54, gw_cz + 1.54, MAT_BRONZE)
    add_tj_molded_cornice(bm, "z", gw_cx, gw_cz - 3.30, gw_cz + 3.30, 8.42, 0.30, proj_dir=0, depth=0.28, core_half=0.44, with_dentils=False)
    for sx_u in (gw_cx - 0.30, gw_cx + 0.30):
        for sz_u in (gw_cz - 2.95, gw_cz + 2.95):
            _add_tj_urn_finial(bm, sx_u, 8.72, sz_u, scale=0.84)

    # ==========================================================================
    # C. MASSIVE U-SHAPED COLONNADED OUTER PRECINCT PERISTYLE
    #    (North Z[-56.0..-51.6], West X[-54.0..-49.6], South Z[-28.6..-24.2, X[-54.0..-25.6]])
    # ==========================================================================
    pcol_y0 = 0.16
    pcol_h = 4.30  # top at Y = 4.46
    ent_y0, ent_y1 = 4.46, 5.06

    # 1. North Portico Colonnade (Z = -51.75, X = -49.75 .. -17.75; cleanly frames Facade of Four Seasons!)
    n_col_xs = (
        -49.75, -46.75, -43.75, -40.75, -37.75, -34.75, -31.75, -28.75,
        -26.05, -23.45, -20.75, -17.75,
    )
    for cx in n_col_xs:
        add_tj_fluted_column(bm, cx, pcol_y0, col_n_z, pcol_h, r_bot=0.25, r_top=0.21, flutes=10, detail="medium")
        add_tj_box(bm, cx - 0.11, cx + 0.11, 4.62, 4.82, inner_n_z, col_n_z, MAT_WOOD)
        _add_engaged_pilaster(bm, cx, inner_n_z, 0.00, 4.84, "+z", half_w=0.22, depth=0.12)
    # Engaged pilaster against East wall
    _add_engaged_pilaster(bm, inner_e_x, col_n_z, pcol_y0, ent_y0, "-x", half_w=0.24, depth=0.14)

    # North Portico Entablature & Dentilled Cornice
    add_tj_box(bm, col_w_x - 0.28, inner_e_x, ent_y0, ent_y0 + 0.28, col_n_z - 0.28, col_n_z + 0.28, MAT_LIMESTONE)
    add_tj_box(bm, col_w_x - 0.26, inner_e_x, ent_y0 + 0.28, ent_y1, col_n_z - 0.26, col_n_z + 0.26, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "x", col_n_z + 0.26, col_w_x + 0.28, inner_e_x, ent_y0 + 0.30, 0.30, proj_dir=+1, depth=0.24, with_dentils=True, dentil_spacing=0.92)

    # 2. West Portico Colonnade (X = -49.75, Z = -48.84 .. -31.36 between shared NW & SW corner columns)
    w_col_zs = (-48.84, -45.93, -43.02, -40.11, -37.20, -34.29, -31.38)
    for cz in w_col_zs:
        add_tj_fluted_column(bm, col_w_x, pcol_y0, cz, pcol_h, r_bot=0.25, r_top=0.21, flutes=10, detail="medium")
        add_tj_box(bm, inner_w_x, col_w_x, 4.62, 4.82, cz - 0.11, cz + 0.11, MAT_WOOD)
        _add_engaged_pilaster(bm, inner_w_x, cz, 0.00, 4.84, "+x", half_w=0.22, depth=0.12)
    # Corner pilasters on West outer wall
    _add_engaged_pilaster(bm, inner_w_x, col_n_z, 0.00, 4.84, "+x", half_w=0.22, depth=0.12)
    _add_engaged_pilaster(bm, inner_w_x, col_s_z, 0.00, 4.84, "+x", half_w=0.22, depth=0.12)

    # West Portico Entablature & Dentilled Cornice
    add_tj_box(bm, col_w_x - 0.28, col_w_x + 0.28, ent_y0, ent_y0 + 0.28, col_n_z + 0.28, col_s_z - 0.28, MAT_LIMESTONE)
    add_tj_box(bm, col_w_x - 0.26, col_w_x + 0.26, ent_y0 + 0.28, ent_y1, col_n_z + 0.26, col_s_z - 0.26, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "z", col_w_x + 0.26, col_n_z + 0.26, col_s_z - 0.26, ent_y0 + 0.30, 0.30, proj_dir=+1, depth=0.24, with_dentils=True, dentil_spacing=0.92)

    # 3. South Portico Colonnade (Z = -28.45, X = -49.75 .. -28.50; stops cleanly at Sacred Spring X = -25.6!)
    s_col_xs = (-49.75, -46.80, -43.85, -40.90, -37.95, -35.00, -32.05, -29.10)
    for cx in s_col_xs:
        add_tj_fluted_column(bm, cx, pcol_y0, col_s_z, pcol_h, r_bot=0.25, r_top=0.21, flutes=10, detail="medium")
        add_tj_box(bm, cx - 0.11, cx + 0.11, 4.62, 4.82, col_s_z, inner_s_z, MAT_WOOD)
        _add_engaged_pilaster(bm, cx, inner_s_z, 0.00, 4.84, "-z", half_w=0.22, depth=0.12)

    # South Portico Entablature & Dentilled Cornice
    add_tj_box(bm, col_w_x - 0.28, SS_X0 - 0.56, ent_y0, ent_y0 + 0.28, col_s_z - 0.28, col_s_z + 0.28, MAT_LIMESTONE)
    add_tj_box(bm, col_w_x - 0.26, SS_X0 - 0.56, ent_y0 + 0.28, ent_y1, col_s_z - 0.26, col_s_z + 0.26, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "x", col_s_z - 0.26, col_w_x + 0.28, SS_X0 - 0.56, ent_y0 + 0.30, 0.30, proj_dir=-1, depth=0.24, with_dentils=True, dentil_spacing=0.92)

    # 4. Stone Votive Benches & Inscribed Altar Stelae tucked neatly along North & West outer walls
    for bx in (-45.25, -39.25, -33.25, -19.25):
        add_tj_box(bm, bx - 0.95, bx + 0.95, 0.44, 0.53, inner_n_z + 0.08, inner_n_z + 0.56, MAT_LIMESTONE)
        for lx in (-0.74, 0.74):
            add_tj_box(bm, bx + lx - 0.10, bx + lx + 0.10, 0.00, 0.44, inner_n_z + 0.10, inner_n_z + 0.52, MAT_FRIEZE)
    for bz in (-44.48, -38.65, -32.83):
        add_tj_box(bm, inner_w_x + 0.08, inner_w_x + 0.56, 0.44, 0.53, bz - 0.95, bz + 0.95, MAT_LIMESTONE)
        for lz in (-0.74, 0.74):
            add_tj_box(bm, inner_w_x + 0.10, inner_w_x + 0.52, 0.00, 0.44, bz + lz - 0.10, bz + lz + 0.10, MAT_FRIEZE)

    # 5. Mitered 3D Imbrex-Ridged Terracotta Lean-To Roofs over the Entire U-Shaped Peristyle!
    # Exact 45-degree miter corners at NW (-53.35,-55.35)->(-49.20,-51.20) & SW (-53.35,-24.85)->(-49.20,-29.00)!
    roof_y_hi = 6.20
    roof_y_lo = 5.08
    eave_n_z = inner_n_z + 4.15  # -51.20
    eave_w_x = inner_w_x + 4.15  # -49.20
    eave_s_z = inner_s_z - 4.15  # -29.00

    # North Portico Lean-To Roof (slopes +Z from -55.35 to -51.20)
    _add_mitered_tiled_roof(
        bm, "z", inner_n_z, eave_n_z, roof_y_hi, roof_y_lo,
        inner_w_x, inner_e_x, eave_w_x, inner_e_x,
        thickness=0.24, imbrex_spacing=0.92, with_rafters=True, rafter_spacing=2.10, with_eaves=True,
    )
    # West Portico Lean-To Roof (slopes +X from -53.35 to -49.20)
    _add_mitered_tiled_roof(
        bm, "x", inner_w_x, eave_w_x, roof_y_hi, roof_y_lo,
        inner_n_z, inner_s_z, eave_n_z, eave_s_z,
        thickness=0.24, imbrex_spacing=0.92, with_rafters=True, rafter_spacing=2.10, with_eaves=True,
    )
    # South Portico Lean-To Roof (slopes -Z from -24.85 to -29.00, ends cleanly at X = -25.60)
    _add_mitered_tiled_roof(
        bm, "z", inner_s_z, eave_s_z, roof_y_hi, roof_y_lo,
        inner_w_x, SS_X0 - 0.04, eave_w_x, SS_X0 - 0.04,
        thickness=0.24, imbrex_spacing=0.92, with_rafters=True, rafter_spacing=2.10, with_eaves=True,
    )
    # Diagonal terracotta valley flashing tiles on NW & SW 45-degree miter lines
    add_tj_beam_3d(bm, (inner_w_x, roof_y_hi + 0.05, inner_n_z), (eave_w_x, roof_y_lo + 0.05, eave_n_z), 0.11, 0.07, MAT_ROOF_TILE)
    add_tj_beam_3d(bm, (inner_w_x, roof_y_hi + 0.05, inner_s_z), (eave_w_x, roof_y_lo + 0.05, eave_s_z), 0.11, 0.07, MAT_ROOF_TILE)

    # ==========================================================================
    # D. MONUMENTAL TEMPLE OF SULIS MINERVA (Centered Z = -38.0, Facing East +X)
    # ==========================================================================
    px0, px1 = TEMPLE_PODIUM_X0, TEMPLE_PODIUM_X1  # -43.2, -31.2
    pz0, pz1 = TEMPLE_PODIUM_Z0, TEMPLE_PODIUM_Z1  # -43.2, -32.8

    # D1. Elevated 2.2m Multi-Molded Bath-Stone Podium (X[-43.2..-31.2], Z[-43.2..-32.8])
    add_tj_box(bm, px0, px1, 0.00, 0.24, pz0, pz1, MAT_WEATHERED)
    add_tj_box(bm, px0 + 0.12, px1 - 0.08, 0.24, 0.48, pz0 + 0.12, pz1 - 0.12, MAT_WEATHERED)
    add_tj_box(bm, px0 + 0.24, px1 - 0.16, 0.48, 1.84, pz0 + 0.24, pz1 - 0.24, MAT_LIMESTONE)

    # Podium engaged pilasters & recessed side panels
    pod_xs = (-42.75, -40.55, -38.35, -36.15, -33.95, -31.85)
    for p_x in pod_xs:
        for sgn_z in (-1.0, 1.0):
            pz_w = t_cz + sgn_z * 4.96
            add_tj_box(bm, p_x - 0.24, p_x + 0.24, 0.48, 1.84, min(pz_w, pz_w + sgn_z * 0.10), max(pz_w, pz_w + sgn_z * 0.10), MAT_FRIEZE)
    for i in range(len(pod_xs) - 1):
        mx = 0.5 * (pod_xs[i] + pod_xs[i + 1])
        for sgn_z in (-1.0, 1.0):
            pz_w = t_cz + sgn_z * 4.96
            add_tj_box(bm, mx - 0.68, mx + 0.68, 0.68, 1.64, min(pz_w, pz_w + sgn_z * 0.045), max(pz_w, pz_w + sgn_z * 0.045), MAT_WEATHERED)

    # Projecting dentilled podium cornice & flagstone deck (top = 2.20m)
    add_tj_molded_cornice(bm, "x", pz0 + 0.24, px0 + 0.20, px1 - 0.12, 1.82, 0.30, proj_dir=-1, depth=0.26, with_dentils=True, dentil_spacing=0.82)
    add_tj_molded_cornice(bm, "x", pz1 - 0.24, px0 + 0.20, px1 - 0.12, 1.82, 0.30, proj_dir=+1, depth=0.26, with_dentils=True, dentil_spacing=0.82)
    add_tj_molded_cornice(bm, "z", px0 + 0.24, pz0 + 0.20, pz1 - 0.20, 1.82, 0.30, proj_dir=-1, depth=0.26, with_dentils=False)
    add_tj_box(bm, px0 + 0.06, px1 - 0.04, 2.08, podium_y, pz0 + 0.06, pz1 - 0.06, MAT_FLAGSTONE)

    # D2. Walkable 10-Step Broad East Stairway (X[-31.2..-28.0], Z[-42.0..-34.0]) & Cheek-Walls
    n_steps = 10
    step_run = (TEMPLE_STEPS_X1 - px1) / n_steps  # 3.20 / 10 = 0.32m
    for s in range(n_steps):
        sx0 = px1 + s * step_run
        sx1 = sx0 + step_run
        sy_top = podium_y * (1.0 - (s + 0.5) / n_steps)
        add_tj_box(bm, sx0, sx1, 0.00, sy_top - 0.048, t_cz - 4.00, t_cz + 4.00, MAT_WEATHERED)
        add_tj_box(bm, sx0, sx1 + 0.032, sy_top - 0.048, sy_top, t_cz - 4.00, t_cz + 4.00, MAT_LIMESTONE)

    # Flanking stepped cheek-walls (parotids: Z[-42.54..-42.0] and Z[-34.0..-33.46], clears Side Chapels cleanly!)
    for sgn_z in (-1.0, 1.0):
        cz0, cz1 = t_cz + sgn_z * 4.00, t_cz + sgn_z * 4.54
        za, zb = min(cz0, cz1), max(cz0, cz1)
        z_mid = 0.5 * (za + zb)
        add_tj_box(bm, px1 - 0.04, TEMPLE_STEPS_X1 + 0.14, 0.00, 0.42, za - 0.02, zb + 0.02, MAT_WEATHERED)
        add_tj_box(bm, px1 - 0.04, TEMPLE_STEPS_X1 + 0.06, 0.42, 1.94, za + 0.02, zb - 0.02, MAT_LIMESTONE)
        add_tj_box(bm, px1 - 0.04, TEMPLE_STEPS_X1 + 0.14, 1.94, 2.12, za - 0.02, zb + 0.02, MAT_FRIEZE)
        add_tj_box(bm, px1 - 0.06, TEMPLE_STEPS_X1 + 0.18, 2.12, 2.34, za - 0.03, zb + 0.03, MAT_LIMESTONE)
        add_tj_box(bm, TEMPLE_STEPS_X1 - 0.46, TEMPLE_STEPS_X1 + 0.14, 2.34, 2.58, z_mid - 0.27, z_mid + 0.27, MAT_FRIEZE)
        _add_tj_urn_finial(bm, TEMPLE_STEPS_X1 - 0.16, 2.58, z_mid, scale=0.86)

    # D3. 4 Tall Fluted Corinthian Front Columns (X = -32.0, H = 7.2m) & 2 Side Return Columns
    col_h = 7.20
    cella_top = podium_y + col_h  # 9.40m
    front_col_x = -32.00
    for fz in (t_cz - 3.70, t_cz - 1.25, t_cz + 1.25, t_cz + 3.70):
        add_tj_fluted_column(bm, front_col_x, podium_y, fz, col_h, r_bot=0.42, r_top=0.35, flutes=18, detail="high")
    # 2 Side return columns
    add_tj_fluted_column(bm, -33.90, podium_y, t_cz - 3.70, col_h, r_bot=0.42, r_top=0.35, flutes=18, detail="high")
    add_tj_fluted_column(bm, -33.90, podium_y, t_cz + 3.70, col_h, r_bot=0.42, r_top=0.35, flutes=18, detail="high")

    # 3D Coffered Pronaos Ceiling overhead
    add_tj_box(bm, -35.60, -31.50, cella_top + 0.02, cella_top + 0.22, t_cz - 3.95, t_cz + 3.95, MAT_VAULT)
    for bx in (-35.40, -33.55, -31.70):
        add_tj_box(bm, bx - 0.18, bx + 0.18, cella_top - 0.18, cella_top + 0.03, t_cz - 3.90, t_cz + 3.90, MAT_LIMESTONE)
    for bz in (t_cz - 3.75, t_cz - 1.26, t_cz + 1.26, t_cz + 3.75):
        add_tj_box(bm, -35.60, -31.50, cella_top - 0.18, cella_top + 0.03, bz - 0.18, bz + 0.18, MAT_LIMESTONE)
    for cx_c in (-34.48, -32.62):
        for cz_c in (t_cz - 2.50, t_cz, t_cz + 2.50):
            add_tj_box(bm, cx_c - 0.20, cx_c + 0.20, cella_top - 0.05, cella_top + 0.03, cz_c - 0.20, cz_c + 0.20, MAT_FRIEZE)

    # D4. Temple Cella Sanctuary (X[-42.10..-35.30], Z[-41.95..-34.05])
    # Leaves Cella walk zone X[-39.2..-34.5], Z[-39.5..-36.5] 100% open & unobstructed!
    cella_x0, cella_x1 = -42.10, -35.30
    cella_z0, cella_z1 = t_cz - 3.95, t_cz + 3.95  # -41.95 .. -34.05
    cwt = 0.56
    # West rear wall, North & South side walls
    add_tj_box(bm, cella_x0, cella_x0 + cwt, podium_y, cella_top, cella_z0, cella_z1, MAT_LIMESTONE)
    add_tj_box(bm, cella_x0 + cwt, cella_x1, podium_y, cella_top, cella_z0, cella_z0 + cwt, MAT_LIMESTONE)
    add_tj_box(bm, cella_x0 + cwt, cella_x1, podium_y, cella_top, cella_z1 - cwt, cella_z1, MAT_LIMESTONE)
    # East front cella wall with wide doorway opening Z = t_cz ± 1.55 (-39.55 .. -36.45), Y = 2.20 .. 6.80
    door_hw = 1.55
    door_h = 4.60
    add_tj_box(bm, cella_x1 - cwt, cella_x1, podium_y, cella_top, cella_z0 + cwt, t_cz - door_hw, MAT_LIMESTONE)
    add_tj_box(bm, cella_x1 - cwt, cella_x1, podium_y, cella_top, t_cz + door_hw, cella_z1 - cwt, MAT_LIMESTONE)
    add_tj_box(bm, cella_x1 - cwt, cella_x1, podium_y + door_h, cella_top, t_cz - door_hw, t_cz + door_hw, MAT_LIMESTONE)

    # Exterior Cella dado & engaged pilasters (N, S, W & East antae)
    add_tj_box(bm, cella_x0 - 0.08, cella_x1 + 0.04, podium_y, podium_y + 0.66, cella_z0 - 0.08, cella_z0, MAT_WEATHERED)
    add_tj_box(bm, cella_x0 - 0.08, cella_x1 + 0.04, podium_y, podium_y + 0.66, cella_z1, cella_z1 + 0.08, MAT_WEATHERED)
    add_tj_box(bm, cella_x0 - 0.08, cella_x0, podium_y, podium_y + 0.66, cella_z0, cella_z1, MAT_WEATHERED)
    for px in (-41.78, -39.72, -37.66, -35.60):
        _add_engaged_pilaster(bm, px, cella_z0, podium_y, cella_top, "-z", half_w=0.28, depth=0.18, with_flutes=True)
        _add_engaged_pilaster(bm, px, cella_z1, podium_y, cella_top, "+z", half_w=0.28, depth=0.18, with_flutes=True)
    for pz in (t_cz - 3.62, t_cz - 1.25, t_cz + 1.25, t_cz + 3.62):
        _add_engaged_pilaster(bm, cella_x0, pz, podium_y, cella_top, "-x", half_w=0.28, depth=0.16, with_flutes=True)
    for pz in (t_cz - 3.65, t_cz + 3.65):
        _add_engaged_pilaster(bm, cella_x1, pz, podium_y, cella_top, "+x", half_w=0.28, depth=0.16, with_flutes=True)

    # Warm Red Opus Signinum Interior Cella Walls & Coffered Cella Ceiling (zero z-fighting)
    in_x0 = cella_x0 + cwt
    in_x1 = cella_x1 - cwt
    in_z0 = cella_z0 + cwt
    in_z1 = cella_z1 - cwt
    add_tj_box(bm, in_x0, in_x0 + 0.10, podium_y, podium_y + 1.00, in_z0 + 0.10, in_z1 - 0.10, MAT_WEATHERED)
    add_tj_box(bm, in_x0, in_x0 + 0.10, podium_y + 1.00, podium_y + 1.12, in_z0 + 0.10, in_z1 - 0.10, MAT_FRIEZE)
    add_tj_box(bm, in_x0, in_x0 + 0.10, podium_y + 1.12, cella_top - 0.28, in_z0 + 0.10, in_z1 - 0.10, MAT_OPUS_RED)
    for sgn_z in (-1.0, 1.0):
        za = in_z0 if sgn_z < 0 else in_z1 - 0.10
        zb = in_z0 + 0.10 if sgn_z < 0 else in_z1
        add_tj_box(bm, in_x0 + 0.10, in_x1, podium_y, podium_y + 1.00, za, zb, MAT_WEATHERED)
        add_tj_box(bm, in_x0 + 0.10, in_x1, podium_y + 1.00, podium_y + 1.12, za, zb, MAT_FRIEZE)
        add_tj_box(bm, in_x0 + 0.10, in_x1, podium_y + 1.12, cella_top - 0.28, za, zb, MAT_OPUS_RED)

    for pz in (t_cz - 1.75, t_cz + 1.75):
        _add_engaged_pilaster(bm, in_x0 + 0.10, pz, podium_y + 1.10, cella_top - 0.35, "+x", half_w=0.22, depth=0.14)
    add_tj_box(bm, in_x0 + 0.08, in_x0 + 0.28, cella_top - 0.65, cella_top - 0.32, t_cz - 2.05, t_cz + 2.05, MAT_FRIEZE)
    add_tj_box(bm, in_x0 - 0.04, in_x1 + 0.04, cella_top - 0.02, cella_top + 0.18, in_z0 - 0.04, in_z1 + 0.04, MAT_VAULT)
    for cx_b in (-39.8, -37.8):
        add_tj_box(bm, cx_b - 0.16, cx_b + 0.16, cella_top - 0.24, cella_top - 0.01, in_z0 + 0.06, in_z1 - 0.06, MAT_LIMESTONE)

    # Grand Monumental Cella Doorway Architrave, Console Brackets & Pediment Hood
    for sgn_z in (-1.0, 1.0):
        jz = t_cz + sgn_z * door_hw
        ja, jb = min(jz, jz + sgn_z * 0.34), max(jz, jz + sgn_z * 0.34)
        add_tj_box(bm, cella_x1 - 0.02, cella_x1 + 0.16, podium_y, podium_y + door_h + 0.36, ja, jb, MAT_FRIEZE)
        cz_con = t_cz + sgn_z * (door_hw + 0.32)
        add_tj_box(bm, cella_x1 - 0.02, cella_x1 + 0.36, podium_y + door_h + 0.12, podium_y + door_h + 0.56, cz_con - 0.14, cz_con + 0.14, MAT_FRIEZE)
        add_tj_box(bm, cella_x1 + 0.14, cella_x1 + 0.40, podium_y + door_h + 0.36, podium_y + door_h + 0.54, cz_con - 0.16, cz_con + 0.16, MAT_LIMESTONE)
    add_tj_box(bm, cella_x1 - 0.04, cella_x1 + 0.20, podium_y + door_h - 0.04, podium_y + door_h + 0.44, t_cz - door_hw - 0.40, t_cz + door_hw + 0.40, MAT_FRIEZE)
    hood_y = podium_y + door_h + 0.44
    add_tj_molded_cornice(bm, "z", cella_x1, t_cz - door_hw - 0.56, t_cz + door_hw + 0.56, hood_y, 0.24, proj_dir=+1, depth=0.46, with_dentils=True, dentil_spacing=0.52)
    bm_dh = bmesh.new()
    hp_y0, hp_y1, hp_w = hood_y + 0.24, hood_y + 0.96, door_hw + 0.54
    vf0 = bm_dh.verts.new(tj(cella_x1 + 0.36, hp_y0, t_cz - hp_w))
    vf1 = bm_dh.verts.new(tj(cella_x1 + 0.36, hp_y0, t_cz + hp_w))
    vf2 = bm_dh.verts.new(tj(cella_x1 + 0.36, hp_y1, t_cz))
    vb0 = bm_dh.verts.new(tj(cella_x1 - 0.02, hp_y0, t_cz - hp_w))
    vb1 = bm_dh.verts.new(tj(cella_x1 - 0.02, hp_y0, t_cz + hp_w))
    vb2 = bm_dh.verts.new(tj(cella_x1 - 0.02, hp_y1, t_cz))
    for poly in [(vf1, vf0, vf2), (vb0, vb1, vb2), (vb0, vf0, vf1, vb1), (vb1, vf1, vf2, vb2), (vb2, vf2, vf0, vb0)]:
        bm_dh.faces.new(poly)
    merge_bm(bm, bm_dh, MAT_LIMESTONE)
    add_tj_beam_3d(bm, (cella_x1 + 0.42, hp_y0, t_cz - hp_w - 0.08), (cella_x1 + 0.42, hp_y1 + 0.06, t_cz), 0.12, 0.08, MAT_FRIEZE)
    add_tj_beam_3d(bm, (cella_x1 + 0.42, hp_y1 + 0.06, t_cz), (cella_x1 + 0.42, hp_y0, t_cz + hp_w + 0.08), 0.12, 0.08, MAT_FRIEZE)

    # Open Bronze-Studded Cedar Sanctuary Doors Swung Wide Inward (clears Z[-39.4..-36.6] cleanly!)
    for sgn_z in (-1.0, 1.0):
        dz_c = t_cz + sgn_z * 1.48  # leaves clear 2.8m center aisle!
        in_sgn = -sgn_z
        hx = in_x1 + 0.12  # hinge inside doorway jamb
        add_tj_cyl(bm, hx, podium_y, podium_y + door_h - 0.04, dz_c, 0.075, 0.075, 6, MAT_BRONZE)
        # Heavy dark cedar door leaf (MAT_WOOD) framed in bronze rails & stiles + gilded bronze studs & lion rings!
        add_tj_box(bm, hx - 1.32, hx, podium_y + 0.02, podium_y + door_h - 0.04, dz_c - 0.055, dz_c + 0.055, MAT_WOOD)
        for ry in (podium_y + 0.14, podium_y + 1.54, podium_y + 2.98, podium_y + 4.42):
            add_tj_box(bm, hx - 1.34, hx + 0.02, ry - 0.09, ry + 0.09, dz_c - 0.082, dz_c + 0.082, MAT_BRONZE)
            for sx_b in (hx - 1.12, hx - 0.68, hx - 0.24):
                add_tj_box(
                    bm, sx_b - 0.032, sx_b + 0.032, ry - 0.032, ry + 0.032,
                    min(dz_c + in_sgn * 0.078, dz_c + in_sgn * 0.116),
                    max(dz_c + in_sgn * 0.078, dz_c + in_sgn * 0.116),
                    MAT_GOLD,
                )
        for rx_s in (hx - 1.26, hx - 0.68, hx - 0.08):
            add_tj_box(bm, rx_s - 0.065, rx_s + 0.065, podium_y + 0.02, podium_y + door_h - 0.04, dz_c - 0.080, dz_c + 0.080, MAT_BRONZE)
        _add_tj_ellipsoid(bm, hx - 0.96, podium_y + 1.72, dz_c + in_sgn * 0.095, 0.072, 0.072, 0.042, u_segs=6, v_segs=3, mat_idx=MAT_GOLD)
        ring_pts = [
            (hx - 0.96 + 0.084 * math.cos(2.0 * math.pi * i / 6.0), podium_y + 1.60 + 0.084 * math.sin(2.0 * math.pi * i / 6.0), dz_c + in_sgn * 0.11, 0.018)
            for i in range(6)
        ]
        _add_tj_tube_curve(bm, ring_pts, segs=4, mat_idx=MAT_GOLD, closed_loop=True)

    # D5. TRUE 3D SCULPTED GILDED CULT STATUE OF SULIS MINERVA (-39.8, 2.2, -38.0)
    _build_sulis_minerva_statue(bm, -39.80, podium_y, t_cz)

    # D6. Carved Entablature (Y = 9.40 .. 10.50) with 3D Dentilled Cornices
    t_ent_y0, t_ent_y1 = cella_top, cella_top + 1.10
    ent_x0, ent_x1 = -42.22, -31.36
    add_tj_box(bm, ent_x0, ent_x1, t_ent_y0,        t_ent_y0 + 0.38, t_cz - 4.26, t_cz + 4.26, MAT_LIMESTONE)
    add_tj_box(bm, ent_x0 - 0.02, ent_x1 + 0.02, t_ent_y0 + 0.38, t_ent_y0 + 0.72, t_cz - 4.24, t_cz + 4.24, MAT_FRIEZE)
    add_tj_box(bm, ent_x0 - 0.04, ent_x1 + 0.04, t_ent_y0 + 0.72, t_ent_y1,        t_cz - 4.26, t_cz + 4.26, MAT_LIMESTONE)
    add_tj_molded_cornice(bm, "z", ent_x1 + 0.04, t_cz - 4.34, t_cz + 4.34, t_ent_y0 + 0.72, 0.38, proj_dir=+1, depth=0.44, with_dentils=True, dentil_spacing=0.46)
    add_tj_molded_cornice(bm, "z", ent_x0 - 0.04, t_cz - 4.34, t_cz + 4.34, t_ent_y0 + 0.72, 0.38, proj_dir=-1, depth=0.34, with_dentils=False)
    add_tj_molded_cornice(bm, "x", t_cz - 4.26, ent_x0 - 0.06, ent_x1 + 0.06, t_ent_y0 + 0.72, 0.38, proj_dir=-1, depth=0.38, with_dentils=True, dentil_spacing=0.78)
    add_tj_molded_cornice(bm, "x", t_cz + 4.26, ent_x0 - 0.06, ent_x1 + 0.06, t_ent_y0 + 0.72, 0.38, proj_dir=+1, depth=0.38, with_dentils=True, dentil_spacing=0.78)

    # D7. TRUE 3D HIGH-RELIEF SCULPTED BATH GORGON PEDIMENT & ACROTERIA
    ped_half_w = 4.20
    ped_y_base = t_ent_y1       # 10.50
    ped_apex_h = 2.60
    ped_y_apex = ped_y_base + ped_apex_h  # 13.10
    ped_face_x = -31.34
    _build_gorgon_pediment_3d(bm, ped_face_x, -42.20, t_cz, ped_y_base, ped_y_apex, ped_half_w)

    # D8. PITCHED 3D IMBREX-RIDGED TERRACOTTA GABLE TEMPLE ROOF
    add_tj_tiled_roof_slope(
        bm, -42.72, ped_face_x + 0.12, t_cz - 4.78, t_cz,
        ped_y_base + 0.08, ped_y_apex + 0.48,
        slope_axis="z", thickness=0.26, imbrex_spacing=0.80,
        with_rafters=True, rafter_spacing=1.60, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, -42.72, ped_face_x + 0.12, t_cz, t_cz + 4.78,
        ped_y_apex + 0.48, ped_y_base + 0.08,
        slope_axis="z", thickness=0.26, imbrex_spacing=0.80,
        with_rafters=True, rafter_spacing=1.60, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # E. 2ND-CENTURY FLANKING SIDE CHAPELS (North & South of Temple Steps)
    # ==========================================================================
    _build_side_chapel(bm, -31.80, -27.60, -45.80, -42.60, side_sgn=-1.0)  # North Side Chapel
    _build_side_chapel(bm, -31.80, -27.60, -33.40, -30.20, side_sgn=+1.0)  # South Side Chapel

    # ==========================================================================
    # F. GREAT SACRIFICIAL ALTAR (-21.5, 0.0, -38.0)
    # ==========================================================================
    _build_sacrificial_altar(bm, ALTAR_CX, ALTAR_CZ)

    # ==========================================================================
    # G. FACADE OF THE FOUR SEASONS (X[-28.5..-21.0], Z[-51.4..-47.2], Facing South +Z)
    # ==========================================================================
    _build_facade_four_seasons(bm, -28.50, -21.00, -51.40, -47.20)

    # ==========================================================================
    # H. QUADRANGULAR MONUMENT (X[-19.2..-14.4], Z[-34.0..-29.2], Open-Roofed!)
    # ==========================================================================
    _build_quadrangular_monument(bm, -19.20, -14.40, -34.00, -29.20)

    # Finalize with all 17 Aquae Sulis v2 materials & exact Gorgon orthographic UVs!
    obj = finalize_wing_v2(bm, "AsTemplePrecinct", uv_scale=0.34, special_uv_mats={MAT_GORGON})
    uv_rules = {"gorgon": (t_cz - ped_half_w, t_cz + ped_half_w, ped_y_base, ped_y_apex)}
    _apply_v2_temple_uvs(obj.data, special_uv_rules=uv_rules, auto_smooth_deg=45.0)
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
    obj = build_temple_precinct()
    n_tris, open_edges, non_manif = audit_mesh(obj)
    export_objects_glb([obj], "as_temple_precinct.glb")
    if open_edges != 0 or non_manif != 0:
        print(f"[WARNING] Topology check flagged open_edges={open_edges}, non_manif={non_manif}!")


if __name__ == "__main__":
    main()
