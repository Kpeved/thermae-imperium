#!/usr/bin/env python3
"""
wings/wing_temple_precinct.py — Museum-Grade 3D Builder for the Temple of Sulis Minerva,
3D High-Relief Bath Gorgon Pediment, Sculpted Gilded Cult Statue of Sulis Minerva,
Four-Gods Sacrificial Altar, 12-Column Peripteral Tholos Shrine, Colonnaded Precinct
Porticoes, and Monumental East Triumphal Entrance Archway.

Preserves 100% of blueprint.ts & bathhouse.ts spatial coordinates and colliders:
  - Courtyard pavement (strictly disjoint from Sacred Spring Z[-24.0..-22.0]):
      X[-24.5..+8.5], Z[-40.0..-24.0] + SW/SE wall aprons
  - Temple of Sulis Minerva (t_cz = -32.0, facing East +X):
      * Podium: X[-23.34..-14.48], Y=0.0..2.0, Z[-36.34..-27.66]
      * Walkable 10-step front stairway: X[-14.6..-12.2], Y=0.0..2.0, Z[-35.65..-28.35]
      * 4 Front columns: X=-15.35, Z=-35.45, -33.15, -30.85, -28.55 (H=7.20m, Y=2.0..9.2)
      * 2 Side return columns: X=-17.25, Z=-35.45, -28.55 (H=7.20m)
      * Cella doorway clear: Z[-33.25..-30.75], Y=2.0..6.4 (open doors clear Z[-33.0..-31.0])
      * Gilded Sulis Minerva cult statue: (-20.5, 2.0, -32.0) facing +X (clear of braziers at -19.2, ±1.15)
      * Bath Gorgon Pediment: X=-14.66..-14.24, Y=10.25..12.70, Z[-35.95..-28.05]
  - Sacrificial Altar: (-7.2, -32.0), 3.1m x 3.1m stepped platform, bronze fire-basin Y=1.94
  - 12-Column Peripteral Tholos Shrine: (+1.5, -32.0), 3-step circular podium R=3.25m,
    12 fluted Corinthian columns at R=2.55m, coffered circular dome & conical imbrex roof
  - North Portico columns: Z=-37.0, X=[-21.0, -17.5, -14.0, -10.5, -7.0, -3.5, 0.0, 3.5]
  - East Portico columns:  X=+5.2,  Z=[-37.0, -34.4, -29.6, -26.8]
  - East Triumphal Entrance Archway: X=+8.1, Z=-32.0, exact clear span 3.6m (Z[-33.8..-30.2])

Run standalone to export bath_temple_precinct.glb:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/wings/wing_temple_precinct.py
"""

import math
import os
import sys

# Support both module import (`from wings.wing_temple_precinct import build_temple_precinct`)
# and direct execution via `blender --background --python .../wing_temple_precinct.py`.
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PARENT_DIR = os.path.dirname(_THIS_DIR)
if _PARENT_DIR not in sys.path:
    sys.path.insert(0, _PARENT_DIR)

import bmesh
from mathutils import Euler, Vector

from wings.bath_common import (
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_GORGON,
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
    add_tj_cyl,
    add_tj_fluted_column,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_tiled_roof_slope,
    export_objects_glb,
    finalize_wing,
    merge_bm,
    merge_bm_multimat,
    reset_scene,
    tj,
)


# ==============================================================================
# Watertight 3D Sculpting Primitives (0 Open Edges, Smooth Classical Relief)
# ==============================================================================

def _sample_catmull_rom(ctrl_pts_r, segs_per_span: int = 2):
    """Smoothly subdivides a 4D control polyline [(x, y, z, r), ...] via centripetal Catmull-Rom."""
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
    """Watertight sculpted classical leaf / feather / palmette blade (8-tri crisp diamond)."""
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
    add_tj_lathe(dst, cx, cz, profile, segs=6, mat_idx=mat_urn)


def _add_tj_acroterion_palmette(dst, cx: float, y_base: float, cz: float, face_sgn_x: float = 1.0, scale: float = 1.0):
    """Classical Roman temple pediment acroterion: stepped pedestal, volute scrolls & 5-petal palmette."""
    pw = 0.24 * scale
    pd = 0.18 * scale
    add_tj_box(dst, cx - pd, cx + pd, y_base, y_base + 0.16 * scale, cz - pw, cz + pw, MAT_WEATHERED)
    base_y = y_base + 0.16 * scale
    _add_tj_ellipsoid(dst, cx, base_y + 0.15 * scale, cz, 0.10 * scale, 0.14 * scale, 0.14 * scale, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
    for sgn in (-1.0, 1.0):
        _add_tj_ellipsoid(dst, cx + face_sgn_x * 0.02 * scale, base_y + 0.16 * scale, cz + sgn * 0.21 * scale, 0.06 * scale, 0.09 * scale, 0.09 * scale, u_segs=4, v_segs=2, mat_idx=MAT_FRIEZE)
    for ang in (-0.88, -0.44, 0.0, 0.44, 0.88):
        plen = (0.76 - abs(ang) * 0.20) * scale
        tip_z = cz + math.sin(ang) * plen * 0.84
        tip_y = base_y + 0.16 * scale + math.cos(ang) * plen
        tip_x = cx + face_sgn_x * (0.04 + 0.03 * math.cos(ang)) * scale
        _add_tj_sculpted_petal(
            dst,
            (cx, base_y + 0.16 * scale, cz),
            (tip_x, tip_y, tip_z),
            (0.0, -math.sin(ang), math.cos(ang)),
            (face_sgn_x, 0.0, 0.0),
            half_w=0.088 * scale,
            thick=0.068 * scale,
            mat_idx=MAT_FRIEZE,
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
    bh = min(0.32, h * 0.12)
    ch = min(0.40, h * 0.14)
    pbox(-half_w * 1.22, half_w * 1.22, y0, y0 + bh, -0.02, depth * 1.30, mat_base)
    pbox(-half_w, half_w, y0 + bh, y1 - ch, -0.02, depth * 0.85, mat_main)
    if with_flutes:
        for u_f in (-half_w * 0.58, half_w * 0.58):
            pbox(u_f - half_w * 0.14, u_f + half_w * 0.14, y0 + bh + 0.05, y1 - ch - 0.05, depth * 0.82, depth * 1.06, mat_main)
    pbox(-half_w * 1.28, half_w * 1.28, y1 - ch, y1, -0.02, depth * 1.42, mat_cap)


def _add_engaged_half_column(
    dst,
    wall_x: float,
    y_base: float,
    cz: float,
    height: float,
    out_sgn_x: float,
    r_bot: float = 0.22,
    r_top: float = 0.185,
):
    """
    True architectural engaged semicircular Corinthian half-column projecting in `out_sgn_x` (+1 or -1)
    from `wall_x`: watertight half-fluted shaft, semicircular Attic base, sculpted acanthus half-capital & abacus!
    """
    pl_h = 0.20
    att_h = 0.24
    cap_h = 0.56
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


# ==============================================================================
# 1. TRUE 3D SCULPTED GILDED CULT STATUE OF SULIS MINERVA (Refined v3!)
# ==============================================================================

def _build_sulis_minerva_statue(bm, sx: float, floor_y: float, sz: float):
    """
    Sculpts the heroic gilded bronze cult statue of Sulis Minerva inside the Temple Cella
    at (sx, floor_y, sz) = (-20.5, 2.0, -32.0), facing East (+X):
      - Carved stepped limestone altar-pedestal with cornice & dedication tablet,
      - Draped classical chiton & peplos robe with sinusoidal vertical drapery folds,
        contrapposto stance, belted kolpos overfold, & soft draped cap-sleeves + cloak,
      - Fitted sculpted bronze armored chest aegis with raised gilded Gorgoneion boss,
      - Smooth Catmull-Rom articulated bent arms & hands:
        right hand gripping a tall gilded spear at (-20.1, -31.4),
        left hand resting upon a large embossed round Corinthian shield beside her foot,
      - Classical serene head & sweeping high-crested Corinthian Minerva helmet with flowing plume!
    """
    # --- A. Stepped Carved Stone Pedestal (Y = 2.00 .. 3.24) ---
    add_tj_box(bm, sx - 0.78, sx + 0.78, floor_y, floor_y + 0.18, sz - 0.78, sz + 0.78, MAT_WEATHERED)
    add_tj_box(bm, sx - 0.68, sx + 0.68, floor_y + 0.18, floor_y + 0.34, sz - 0.68, sz + 0.68, MAT_WEATHERED)
    add_tj_box(bm, sx - 0.60, sx + 0.60, floor_y + 0.34, floor_y + 0.44, sz - 0.60, sz + 0.60, MAT_FRIEZE)
    add_tj_box(bm, sx - 0.54, sx + 0.54, floor_y + 0.44, floor_y + 1.06, sz - 0.54, sz + 0.54, MAT_LIMESTONE)
    for dx in (-0.50, 0.50):
        for dz in (-0.50, 0.50):
            add_tj_box(bm, sx + dx - 0.08, sx + dx + 0.08, floor_y + 0.44, floor_y + 1.06, sz + dz - 0.08, sz + dz + 0.08, MAT_FRIEZE)
    add_tj_box(bm, sx + 0.53, sx + 0.59, floor_y + 0.52, floor_y + 0.98, sz - 0.36, sz + 0.36, MAT_FRIEZE)
    add_tj_box(bm, sx + 0.58, sx + 0.61, floor_y + 0.58, floor_y + 0.92, sz - 0.30, sz + 0.30, MAT_LIMESTONE)
    add_tj_box(bm, sx - 0.60, sx + 0.60, floor_y + 1.06, floor_y + 1.13, sz - 0.60, sz + 0.60, MAT_FRIEZE)
    add_tj_box(bm, sx - 0.67, sx + 0.67, floor_y + 1.13, floor_y + 1.24, sz - 0.67, sz + 0.67, MAT_LIMESTONE)

    ped_y = floor_y + 1.24  # 3.24m
    add_tj_lathe(bm, sx, sz, [(0.45, ped_y), (0.44, ped_y + 0.05), (0.41, ped_y + 0.08)], segs=12, mat_idx=MAT_BRONZE)
    base_y = ped_y + 0.08  # 3.32m

    # --- B. Flowing Classical Draped Chiton & Peplos Robe (16-rad sculpted classical drapery!) ---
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

    # --- C. Fitted Sculpted Armored Chest Aegis + Cascading Cloak ---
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

    # Raised embossed Gilded Gorgoneion Medallion Boss centered on Aegis!
    _add_tj_ellipsoid(bm, sx + 0.282, base_y + 1.58, sz, 0.046, 0.086, 0.086, u_segs=8, v_segs=4, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, sx + 0.318, base_y + 1.58, sz, 0.026, 0.046, 0.042, u_segs=6, v_segs=3, mat_idx=MAT_BRONZE)

    # Graceful flowing Himation cloak descending behind her left shoulder
    cloak_ctrl = [
        (sx + 0.04, base_y + 1.80, sz - 0.24, 0.066),
        (sx - 0.16, base_y + 1.56, sz - 0.31, 0.082),
        (sx - 0.28, base_y + 1.00, sz - 0.34, 0.098),
        (sx - 0.33, base_y + 0.12, sz - 0.34, 0.086),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(cloak_ctrl, 2), segs=5, mat_idx=MAT_GOLD)

    # --- D. Soft Draped Shoulder Cap-Sleeves, Smooth Anatomical Arms, Tall Spear & Embossed Shield ---
    # Tapered organic classical chiton shoulder sleeves blending seamlessly into upper arms!
    _add_tj_ellipsoid(bm, sx + 0.02, base_y + 1.70, sz + 0.28, 0.105, 0.092, 0.115, u_segs=8, v_segs=4, rot_xyz=(0.35, 0.0, 0.0), mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, sx + 0.02, base_y + 1.70, sz - 0.28, 0.105, 0.092, 0.115, u_segs=8, v_segs=4, rot_xyz=(-0.35, 0.0, 0.0), mat_idx=MAT_GOLD)

    # RIGHT ARM (+Z side): smooth anatomical bend raising right hand to grip gilded spear at (-20.1, -31.4)!
    spear_x, spear_z = sx + 0.40, sz + 0.60  # Exact (-20.1, -31.4)!
    r_arm_ctrl = [
        (sx + 0.02, base_y + 1.71, sz + 0.27, 0.078),
        (sx + 0.07, base_y + 1.46, sz + 0.44, 0.064),
        (sx + 0.15, base_y + 1.33, sz + 0.55, 0.058),
        (sx + 0.28, base_y + 1.56, sz + 0.59, 0.052),
        (spear_x - 0.02, base_y + 1.84, spear_z, 0.046),
    ]
    _add_tj_tube_curve(bm, _sample_catmull_rom(r_arm_ctrl, 2), segs=6, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, spear_x, base_y + 1.87, spear_z, 0.056, 0.062, 0.054, u_segs=6, v_segs=4, mat_idx=MAT_GOLD)

    # Tall Gilded Spear at (-20.1, -31.4)
    add_tj_cyl(bm, spear_x, ped_y + 0.15, base_y + 2.86, spear_z, 0.024, 0.022, 6, MAT_GOLD)
    add_tj_lathe(bm, spear_x, spear_z, [(0.008, ped_y), (0.036, ped_y + 0.14), (0.025, ped_y + 0.22)], segs=6, mat_idx=MAT_BRONZE)
    add_tj_lathe(bm, spear_x, spear_z, [(0.024, base_y + 2.82), (0.044, base_y + 2.88), (0.026, base_y + 2.94)], segs=6, mat_idx=MAT_BRONZE)
    _add_tj_sculpted_petal(
        bm, (spear_x, base_y + 2.90, spear_z), (spear_x, base_y + 3.30, spear_z),
        (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), half_w=0.068, thick=0.028, mat_idx=MAT_GOLD,
    )

    # LEFT ARM (-Z side): graceful natural sweep resting left hand atop her Corinthian shield!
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

    # Large Embossed Round Corinthian Shield (gold torus rim + bronze convex body + Gorgon boss!)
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

    # --- E. Sculpted Neck, Classical Serene Head & Sweeping Corinthian Minerva Helmet ---
    add_tj_cyl(bm, sx + 0.01, base_y + 1.80, base_y + 2.00, sz, 0.084, 0.074, 8, MAT_GOLD)
    head_x, head_y, head_z = sx + 0.04, base_y + 2.13, sz
    _add_tj_ellipsoid(bm, head_x, head_y, head_z, 0.145, 0.165, 0.132, u_segs=10, v_segs=5, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.06, head_y - 0.10, head_z, 0.084, 0.072, 0.080, u_segs=6, v_segs=4, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.11, head_y + 0.04, head_z, 0.042, 0.030, 0.096, u_segs=6, v_segs=3, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.152, head_y - 0.005, head_z, 0.036, 0.046, 0.022, u_segs=5, v_segs=3, rot_xyz=(0.0, 0.0, -0.18), mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x + 0.130, head_y - 0.074, head_z, 0.022, 0.020, 0.040, u_segs=5, v_segs=2, mat_idx=MAT_GOLD)
    _add_tj_ellipsoid(bm, head_x - 0.14, head_y - 0.06, head_z, 0.078, 0.082, 0.098, u_segs=6, v_segs=4, mat_idx=MAT_GOLD)

    # High-Crested Corinthian Minerva Helmet + Raised Visor + Smooth Sweeping Horsehair Plume!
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
# 2. TRUE 3D HIGH-RELIEF SCULPTED BATH GORGON PEDIMENT (Museum-Grade & Lean!)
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
    """Layered 3D classical relief feathered wing fanning outward along `dir_z` (+1 or -1)."""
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


def _build_gorgon_pediment_3d(bm, t_cz: float, ped_y_base: float, ped_y_apex: float, ped_half_w: float):
    """
    Sculpts the iconic museum-grade 3D High-Relief Bath Gorgon Pediment on the East front
    of the Temple of Sulis Minerva (`X = -14.66 .. -14.24`, `Y = 10.25 .. 12.70`).
    """
    face_x = -14.66

    # 1. Planar UV-mapped Gorgon tympanum backing slab (X[-14.78 .. -14.66], guaranteed +X outward normal!)
    bm_g = bmesh.new()
    f0 = bm_g.verts.new(tj(face_x, ped_y_base, t_cz - ped_half_w))
    f1 = bm_g.verts.new(tj(face_x, ped_y_base, t_cz + ped_half_w))
    f2 = bm_g.verts.new(tj(face_x, ped_y_apex, t_cz))
    b0 = bm_g.verts.new(tj(-14.78, ped_y_base, t_cz - ped_half_w))
    b1 = bm_g.verts.new(tj(-14.78, ped_y_base, t_cz + ped_half_w))
    b2 = bm_g.verts.new(tj(-14.78, ped_y_apex, t_cz))
    bm_g.faces.new((f1, f0, f2))
    bm_g.faces.new((b0, b1, b2))
    bm_g.faces.new((b0, f0, f1, b1))
    bm_g.faces.new((b1, f1, f2, b2))
    bm_g.faces.new((b2, f2, f0, b0))
    merge_bm(bm, bm_g, MAT_GORGON)

    # Solid limestone pediment gable backing prism strictly behind Gorgon slab (X[-23.05 .. -14.80] -> zero z-fighting!)
    bm_pb = bmesh.new()
    e0 = bm_pb.verts.new(tj(-14.80, ped_y_base, t_cz - ped_half_w))
    e1 = bm_pb.verts.new(tj(-14.80, ped_y_base, t_cz + ped_half_w))
    e2 = bm_pb.verts.new(tj(-14.80, ped_y_apex, t_cz))
    w0 = bm_pb.verts.new(tj(-23.05, ped_y_base, t_cz - ped_half_w))
    w1 = bm_pb.verts.new(tj(-23.05, ped_y_base, t_cz + ped_half_w))
    w2 = bm_pb.verts.new(tj(-23.05, ped_y_apex, t_cz))
    bm_pb.faces.new((e1, e0, e2))
    bm_pb.faces.new((w0, w1, w2))
    bm_pb.faces.new((w0, w1, e1, e0))
    bm_pb.faces.new((e0, e2, w2, w0))
    bm_pb.faces.new((e2, e1, w1, w2))
    merge_bm(bm, bm_pb, MAT_LIMESTONE)

    # 2. Central Convex Shield Medallion & 3D Sculpted Oak-Leaf Wreath Torus (MAT_FRIEZE)
    med_cy = 11.15
    med_cz = t_cz
    wr_rz = 1.00
    wr_ry = 0.76

    _add_tj_ellipsoid(bm, face_x + 0.02, med_cy, med_cz, rx=0.11, ry=wr_ry * 0.90, rz=wr_rz * 0.88, u_segs=14, v_segs=5, mat_idx=MAT_GORGON)

    wreath_segs = 22
    wreath_pts = [
        (face_x + 0.12, med_cy + wr_ry * math.sin(2.0 * math.pi * i / wreath_segs),
         med_cz + wr_rz * math.cos(2.0 * math.pi * i / wreath_segs), 0.148)
        for i in range(wreath_segs)
    ]
    _add_tj_tube_curve(bm, wreath_pts, segs=5, mat_idx=MAT_FRIEZE, aspect_x=0.80, closed_loop=True)

    # Inner beaded shield border fillet (18 crisp sculpted diamond-cut beads!)
    for i in range(18):
        a = 2.0 * math.pi * i / 18.0
        _add_tj_ellipsoid(
            bm, face_x + 0.15, med_cy + (wr_ry - 0.12) * math.sin(a), med_cz + (wr_rz - 0.13) * math.cos(a),
            0.044, 0.040, 0.044, u_segs=4, v_segs=2, mat_idx=MAT_FRIEZE,
        )

    # 16 lush chevron pairs of 3D sculpted overlapping oak leaves framing the wreath!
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

    # Crown clasp & smooth S-curved fluttering bottom ribbon tails!
    _add_tj_ellipsoid(bm, face_x + 0.22, med_cy + wr_ry, med_cz, 0.072, 0.082, 0.13, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
    _add_tj_ellipsoid(bm, face_x + 0.22, med_cy - wr_ry, med_cz, 0.072, 0.082, 0.14, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
    for sgn in (-1.0, 1.0):
        rib_ctrl = [
            (face_x + 0.17, med_cy - wr_ry + 0.02, med_cz + sgn * 0.10, 0.040),
            (face_x + 0.13, med_cy - wr_ry - 0.05, med_cz + sgn * 0.44, 0.036),
            (face_x + 0.12, med_cy - wr_ry + 0.05, med_cz + sgn * 0.72, 0.032),
            (face_x + 0.09, med_cy - wr_ry - 0.05, med_cz + sgn * 0.98, 0.025),
        ]
        _add_tj_tube_curve(bm, _sample_catmull_rom(rib_ctrl, 2), segs=4, mat_idx=MAT_FRIEZE, aspect_x=0.68)

    # 3. Bold Sculpted 3D Bearded Bath Gorgon / Oceanus Head (MAT_GORGON -> pixel-perfect UV!)
    gx, gy, gz = face_x + 0.14, 11.14, med_cz
    _add_tj_ellipsoid(bm, gx + 0.04, gy + 0.04, gz, 0.175, 0.32, 0.30, u_segs=10, v_segs=5, mat_idx=MAT_GORGON)
    _add_tj_ellipsoid(bm, gx + 0.08, gy + 0.20, gz, 0.135, 0.12, 0.24, u_segs=8, v_segs=4, mat_idx=MAT_GORGON)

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

    # Smooth sculpted aquiline nose, tip, flaring nostrils & parted dramatic lips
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

    # Twin sculpted Feathered Temple Wings + 11 Radiating Writhing Serpent Hair Locks!
    for sgn in (-1.0, 1.0):
        _add_sculpted_wing_relief(bm, face_x + 0.10, gy + 0.26, gz + sgn * 0.20, sgn, 0.46, 0.06, 0.14, n_feathers=3, relief_d=0.12)
    for h_idx, deg in enumerate((-125, -100, -75, -50, -25, 0, 25, 50, 75, 100, 125)):
        rad = math.radians(deg)
        sz_d, sy_d = math.sin(rad), math.cos(rad)
        tz_p, ty_p = sy_d, -sz_d
        curl_sgn = 1.0 if (h_idx % 2 == 0) else -1.0
        pts_h = [
            (face_x + 0.14 - 0.05 * (s_i / 3.0) + 0.03 * math.sin((s_i / 3.0) * math.pi),
             gy + 0.04 + sy_d * (0.26 + 0.30 * (s_i / 3.0)) + ty_p * math.sin((s_i / 3.0) * math.pi * 1.6) * 0.082 * curl_sgn,
             gz + sz_d * (0.28 + 0.50 * (s_i / 3.0)) + tz_p * math.sin((s_i / 3.0) * math.pi * 1.6) * 0.082 * curl_sgn,
             0.055 * (1.0 - 0.50 * (s_i / 3.0)))
            for s_i in range(4)
        ]
        _add_tj_tube_curve(bm, pts_h, segs=4, mat_idx=MAT_GORGON, aspect_x=0.78)

    # 4. Flanking 3D Winged Victories on Sculpted Globes (Z = -32.0 ± 1.44)
    for sgn in (-1.0, 1.0):
        vz = t_cz + sgn * (1.42 if sgn > 0 else 1.46)
        _add_tj_ellipsoid(bm, face_x + 0.10, ped_y_base + 0.14, vz, 0.13, 0.135, 0.135, u_segs=6, v_segs=4, mat_idx=MAT_GORGON)
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.10, ped_y_base + 0.28, vz + sgn * 0.04, 0.155),
             (face_x + 0.12, ped_y_base + 0.52, vz + sgn * 0.02, 0.165),
             (face_x + 0.14, ped_y_base + 0.84, vz - sgn * 0.01, 0.118),
             (face_x + 0.15, ped_y_base + 1.04, vz - sgn * 0.02, 0.125)],
            segs=5, mat_idx=MAT_GORGON, aspect_x=0.72,
        )
        _add_tj_ellipsoid(bm, face_x + 0.15, ped_y_base + 1.21, vz - sgn * 0.03, 0.095, 0.105, 0.090, u_segs=6, v_segs=4, mat_idx=MAT_GORGON)
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.14, ped_y_base + 1.08, vz - sgn * 0.08, 0.042),
             (face_x + 0.18, ped_y_base + 1.30, t_cz + sgn * 1.03, 0.034)],
            segs=4, mat_idx=MAT_GORGON,
        )
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.15, ped_y_base + 1.04, vz - sgn * 0.04, 0.042),
             (face_x + 0.19, ped_y_base + 0.84, t_cz + sgn * 1.08, 0.034)],
            segs=4, mat_idx=MAT_GORGON,
        )
        _add_sculpted_wing_relief(bm, face_x + 0.08, ped_y_base + 1.05, vz + sgn * 0.08, sgn, 0.78, 0.22, 0.14, n_feathers=4, relief_d=0.12)

    # 5. Corner 3D Tritons, Plumed Corinthian Helmets & Minerva's Owls (Z = -32.0 ± 2.75)
    for sgn in (-1.0, 1.0):
        tz_body = t_cz + sgn * 2.42
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.12, ped_y_base + 0.22, tz_body, 0.145),
             (face_x + 0.14, ped_y_base + 0.46, tz_body - sgn * 0.04, 0.130),
             (face_x + 0.13, ped_y_base + 0.64, tz_body - sgn * 0.06, 0.102)],
            segs=5, mat_idx=MAT_GORGON, aspect_x=0.72,
        )
        _add_tj_ellipsoid(bm, face_x + 0.14, ped_y_base + 0.74, tz_body - sgn * 0.05, 0.085, 0.095, 0.085, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)
        _add_tj_tube_curve(
            bm,
            [(face_x + 0.12, ped_y_base + 0.20, tz_body + sgn * 0.08, 0.145),
             (face_x + 0.13, ped_y_base + 0.16, t_cz + sgn * 2.78, 0.128),
             (face_x + 0.14, ped_y_base + 0.36, t_cz + sgn * 3.06, 0.110),
             (face_x + 0.11, ped_y_base + 0.30, t_cz + sgn * 3.28, 0.085),
             (face_x + 0.09, ped_y_base + 0.18, t_cz + sgn * 3.12, 0.052)],
            segs=4, mat_idx=MAT_GORGON, aspect_x=0.75,
        )
        hlm_z, hlm_y = t_cz + sgn * 2.76, ped_y_base + 0.60
        _add_tj_ellipsoid(bm, face_x + 0.12, hlm_y, hlm_z, 0.085, 0.105, 0.105, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)
        owl_z, owl_y = t_cz + sgn * 3.55, ped_y_base + 0.18
        _add_tj_ellipsoid(bm, face_x + 0.09, owl_y, owl_z, 0.068, 0.105, 0.082, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)
        _add_tj_ellipsoid(bm, face_x + 0.10, owl_y + 0.11, owl_z, 0.062, 0.064, 0.068, u_segs=5, v_segs=3, mat_idx=MAT_GORGON)

    # 6. Heavy 3D Dentilled & Modillion Raking Cornices + 3 Carved Stone Acroteria!
    rk_half_w = 4.44
    rk_y_eave = ped_y_base - 0.06
    rk_y_apex = ped_y_apex + 0.36
    for sgn in (-1.0, 1.0):
        z_eave = t_cz + sgn * rk_half_w
        add_tj_beam_3d(bm, (-14.56, rk_y_eave + 0.02, z_eave), (-14.56, rk_y_apex - 0.16, t_cz), 0.18, 0.085, MAT_FRIEZE)
        add_tj_beam_3d(bm, (-14.42, rk_y_eave + 0.19, z_eave), (-14.42, rk_y_apex + 0.02, t_cz), 0.30, 0.13, MAT_LIMESTONE)
        add_tj_beam_3d(bm, (-14.34, rk_y_eave + 0.32, z_eave), (-14.34, rk_y_apex + 0.14, t_cz), 0.32, 0.07, MAT_FRIEZE)
        n_mod = 8
        for mi in range(n_mod):
            t = (mi + 0.5) / n_mod
            mz = z_eave + (t_cz - z_eave) * t
            my = (rk_y_eave + 0.08) + ((rk_y_apex - 0.10) - (rk_y_eave + 0.08)) * t
            add_tj_box(bm, -14.66, -14.34, my - 0.085, my + 0.045, mz - 0.085, mz + 0.085, MAT_FRIEZE)
        add_tj_beam_3d(bm, (-23.26, rk_y_eave + 0.19, z_eave), (-23.26, rk_y_apex + 0.02, t_cz), 0.24, 0.13, MAT_FRIEZE)

    # 3 Carved 3D Stone Palmette Acroteria crowning front pediment (+ rear apex!)
    _add_tj_acroterion_palmette(bm, -14.44, rk_y_apex + 0.10, t_cz,          face_sgn_x=1.0, scale=1.12)
    _add_tj_acroterion_palmette(bm, -14.44, ped_y_base + 0.12, t_cz - 4.25, face_sgn_x=1.0, scale=0.84)
    _add_tj_acroterion_palmette(bm, -14.44, ped_y_base + 0.12, t_cz + 4.25, face_sgn_x=1.0, scale=0.84)
    _add_tj_acroterion_palmette(bm, -23.26, rk_y_apex + 0.10, t_cz,          face_sgn_x=-1.0, scale=0.90)


# ==============================================================================
# 3. MONUMENTAL CARVED FOUR-GODS SACRIFICIAL ALTAR (X = -7.2, Z = -32.0)
# ==============================================================================

def _build_sacrificial_altar(bm, ax: float, az: float):
    """Monumental Roman Four-Gods Sacrificial Altar with stepped platform, deity reliefs, pulvini & bronze fire-basin."""
    add_tj_box(bm, ax - 1.55, ax + 1.55, 0.00, 0.18, az - 1.55, az + 1.55, MAT_WEATHERED)
    add_tj_box(bm, ax - 1.28, ax + 1.28, 0.18, 0.34, az - 1.28, az + 1.28, MAT_WEATHERED)
    add_tj_box(bm, ax - 1.04, ax + 1.04, 0.34, 0.48, az - 1.04, az + 1.04, MAT_LIMESTONE)
    add_tj_box(bm, ax - 0.94, ax + 0.94, 0.48, 0.56, az - 0.94, az + 0.94, MAT_WEATHERED)
    add_tj_box(bm, ax - 0.87, ax + 0.87, 0.56, 0.64, az - 0.87, az + 0.87, MAT_FRIEZE)
    add_tj_box(bm, ax - 0.78, ax + 0.78, 0.64, 1.54, az - 0.78, az + 0.78, MAT_LIMESTONE)

    for dx in (-0.74, 0.74):
        for dz in (-0.74, 0.74):
            add_tj_box(bm, ax + dx - 0.11, ax + dx + 0.11, 0.64, 1.54, az + dz - 0.11, az + dz + 0.11, MAT_FRIEZE)

    sides = [(1.0, 0.0, 0.0, 1.0), (-1.0, 0.0, 0.0, -1.0), (0.0, 1.0, -1.0, 0.0), (0.0, -1.0, 1.0, 0.0)]
    for idx_s, (nx, nz, tx, tz) in enumerate(sides):
        def sbox(u0, u1, y0, y1, d0, d1, mat_i):
            x0, x1 = ax + nx * d0 + tx * u0, ax + nx * d1 + tx * u1
            z0, z1 = az + nz * d0 + tz * u0, az + nz * d1 + tz * u1
            add_tj_box(bm, min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), mat_i)

        sbox(-0.46,  0.46, 0.68, 0.75, 0.78, 0.85, MAT_FRIEZE)
        sbox(-0.46, -0.37, 0.75, 1.42, 0.78, 0.84, MAT_FRIEZE)
        sbox( 0.37,  0.46, 0.75, 1.42, 0.78, 0.84, MAT_FRIEZE)
        sbox(-0.46,  0.46, 1.40, 1.48, 0.78, 0.85, MAT_FRIEZE)
        sbox(-0.37,  0.37, 0.75, 1.40, 0.785, 0.81, MAT_WEATHERED)

        def rpt(u, y, d):
            return (ax + nx * d + tx * u, y, az + nz * d + tz * u)

        _add_tj_tube_curve(bm, [(*rpt(0.0, 0.79, 0.835), 0.115), (*rpt(0.0, 1.18, 0.845), 0.095)], segs=4, mat_idx=MAT_FRIEZE)
        hx, hy, hz = rpt(0.0, 1.30, 0.845)
        _add_tj_ellipsoid(bm, hx, hy, hz, 0.055 if abs(nx) < 0.5 else 0.042, 0.068, 0.055 if abs(nz) < 0.5 else 0.042, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
        s_u = 0.20 if (idx_s % 2 == 0) else -0.20
        add_tj_beam_3d(bm, rpt(s_u, 0.78, 0.84), rpt(s_u, 1.36, 0.84), 0.018, 0.018, MAT_FRIEZE)

    add_tj_molded_cornice(bm, "x", az - 0.78, ax - 0.82, ax + 0.82, 1.54, 0.24, proj_dir=-1, depth=0.22, with_dentils=True, dentil_spacing=0.45)
    add_tj_molded_cornice(bm, "x", az + 0.78, ax - 0.82, ax + 0.82, 1.54, 0.24, proj_dir=+1, depth=0.22, with_dentils=True, dentil_spacing=0.45)
    add_tj_molded_cornice(bm, "z", ax - 0.78, az - 0.82, az + 0.82, 1.54, 0.24, proj_dir=-1, depth=0.22, with_dentils=True, dentil_spacing=0.45)
    add_tj_molded_cornice(bm, "z", ax + 0.78, az - 0.82, az + 0.82, 1.54, 0.24, proj_dir=+1, depth=0.22, with_dentils=True, dentil_spacing=0.45)
    add_tj_box(bm, ax - 0.98, ax + 0.98, 1.72, 1.80, az - 0.98, az + 0.98, MAT_LIMESTONE)

    for sgn_z in (-1.0, 1.0):
        pz, py = az + sgn_z * 0.76, 1.91
        _add_tj_tube_curve(bm, [(ax - 0.90, py, pz, 0.125), (ax, py, pz, 0.105), (ax + 0.90, py, pz, 0.125)], segs=6, mat_idx=MAT_FRIEZE)
        add_tj_box(bm, ax - 0.10, ax + 0.10, 1.79, 2.04, pz - 0.13, pz + 0.13, MAT_LIMESTONE)
        for sgn_x in (-1.0, 1.0):
            _add_tj_ellipsoid(bm, ax + sgn_x * 0.93, py, pz, 0.045, 0.115, 0.115, u_segs=6, v_segs=3, mat_idx=MAT_BRONZE)

    basin_profile = [
        (0.36, 1.80), (0.42, 1.85), (0.56, 1.93), (0.60, 1.96),
        (0.53, 1.97), (0.42, 1.91), (0.24, 1.88), (0.01, 1.92),
    ]
    add_tj_lathe(bm, ax, az, basin_profile, segs=12, mat_idx=MAT_BRONZE)


# ==============================================================================
# 4. ORNATE 12-COLUMN CIRCULAR PERIPTERAL THOLOS SHRINE (X = +1.5, Z = -32.0)
# ==============================================================================

def _build_tholos_shrine(bm, th_x: float, th_z: float):
    """
    Ornate 12-column circular Roman Peripteral Tholos Shrine at (+1.5, -32.0):
      - 3-stepped circular stone podium (R = 3.25m -> 3.05m -> 2.86m, Y = 0..0.48),
      - 12 fluted Corinthian columns (detail='medium', R_ring = 2.55m, H = 4.65m),
      - Curved molded architrave, carved frieze & 3D dentilled circular cornice,
      - Real 3D coffered circular interior saucer dome (strictly inward inner normals!),
      - 3D ribbed conical terracotta roof (R_eave=3.04m -> clears East Portico eaves cleanly!),
      - Sculpted gilded bronze tripod/pinecone finial crowning the apex (Y = 8.76m),
      - Central circular carved fluted stone votive pedestal with bronze sacrificial bowl!
    """
    add_tj_cyl(bm, th_x, 0.00, 0.16, th_z, 3.25, 3.25, 18, MAT_WEATHERED)
    add_tj_cyl(bm, th_x, 0.16, 0.32, th_z, 3.05, 3.05, 18, MAT_WEATHERED)
    add_tj_cyl(bm, th_x, 0.32, 0.48, th_z, 2.86, 2.86, 18, MAT_LIMESTONE)
    add_tj_cyl(bm, th_x, 0.46, 0.495, th_z, 2.22, 2.22, 16, MAT_FLAGSTONE)

    # Central circular carved fluted stone votive pedestal & bronze bowl
    add_tj_cyl(bm, th_x, 0.48, 0.64, th_z, 0.72, 0.64, 12, MAT_WEATHERED)
    n_rad = 16  # 8 bold flutes
    bm_pd = bmesh.new()
    rb, rt = [], []
    for i in range(n_rad):
        a = 2.0 * math.pi * i / n_rad
        r = 0.48 if (i % 2 == 0) else 0.43
        rb.append(bm_pd.verts.new(tj(th_x + r * math.cos(a), 0.64, th_z + r * math.sin(a))))
        rt.append(bm_pd.verts.new(tj(th_x + r * math.cos(a), 1.46, th_z + r * math.sin(a))))
    for i in range(n_rad):
        ni = (i + 1) % n_rad
        bm_pd.faces.new((rb[i], rb[ni], rt[ni], rt[i]))
    bm_pd.faces.new(list(reversed(rb)))
    bm_pd.faces.new(rt)
    merge_bm(bm, bm_pd, MAT_LIMESTONE)
    add_tj_lathe(bm, th_x, th_z, [(0.48, 1.46), (0.60, 1.56), (0.58, 1.62)], segs=10, mat_idx=MAT_FRIEZE)
    add_tj_lathe(bm, th_x, th_z, [(0.22, 1.62), (0.16, 1.66), (0.38, 1.75), (0.34, 1.76), (0.18, 1.70), (0.01, 1.71)], segs=10, mat_idx=MAT_BRONZE)

    # 12 Fluted Corinthian Columns around R_ring = 2.55m (Y = 0.48 .. 5.13)
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        add_tj_fluted_column(bm, th_x + 2.55 * math.cos(ang), 0.48, th_z + 2.55 * math.sin(ang), 4.65, r_bot=0.21, r_top=0.175, flutes=8, detail="medium")

    # Curved molded architrave, frieze & 18-dentil circular cornice
    add_tj_annular_ring(bm, th_x, th_z, 5.13, 5.36, 2.24, 2.78, 18, 0.0, 2.0 * math.pi, MAT_LIMESTONE)
    add_tj_annular_ring(bm, th_x, th_z, 5.36, 5.66, 2.24, 2.76, 18, 0.0, 2.0 * math.pi, MAT_FRIEZE)
    for i in range(18):
        da = 2.0 * math.pi * (i + 0.5) / 18.0
        add_tj_annular_ring(bm, th_x, th_z, 5.68, 5.79, 2.74, 2.91, 1, da - 0.068, da + 0.068, MAT_FRIEZE)
    add_tj_annular_ring(bm, th_x, th_z, 5.79, 5.94, 2.18, 2.98, 18, 0.0, 2.0 * math.pi, MAT_LIMESTONE)

    # Real 3D coffered circular interior saucer dome (strictly inward inner normals, 100% enclosed under roof!)
    dome_y0 = 5.64
    r_in, h_in = 2.24, 1.44
    r_out, h_out = 2.38, 1.58
    u_segs, v_steps = 14, 4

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

    # 8 sculpted radial interior coffer ribs + 1 concentric coffer ring + gilded ceiling oculus boss!
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0
        ca, sa = math.cos(a), math.sin(a)
        rib_pts = [
            (th_x + (r_in - 0.05) * math.cos(0.06 + 0.39 * math.pi * (vi / 2.0)) * ca,
             dome_y0 + (h_in - 0.04) * math.sin(0.06 + 0.39 * math.pi * (vi / 2.0)),
             th_z + (r_in - 0.05) * math.cos(0.06 + 0.39 * math.pi * (vi / 2.0)) * sa, 0.068)
            for vi in range(3)
        ]
        _add_tj_tube_curve(bm, rib_pts, segs=4, mat_idx=MAT_FRIEZE)
    phi_c = 0.5 * math.pi * 0.48
    rr_c, ry_c = r_in * math.cos(phi_c), dome_y0 + h_in * math.sin(phi_c)
    add_tj_annular_ring(bm, th_x, th_z, ry_c - 0.05, ry_c + 0.05, max(0.30, rr_c - 0.09), rr_c + 0.03, 14, 0.0, 2.0 * math.pi, MAT_FRIEZE)
    _add_tj_ellipsoid(bm, th_x, dome_y0 + h_in - 0.04, th_z, 0.24, 0.08, 0.24, u_segs=8, v_segs=3, mat_idx=MAT_GOLD)

    # 3D Ribbed Conical Terracotta Roof (R_eave=3.04m -> clean 20cm sky clearance from East Portico eaves!)
    roof_y0, roof_y1, roof_r0, roof_r1, roof_t = 5.94, 8.06, 3.04, 0.16, 0.18
    r_segs = 16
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

    # 16 Radial 3D Half-Round Imbrex Roof Ribs running from apex to eaves
    for i in range(16):
        a = 2.0 * math.pi * i / 16.0
        ca, sa = math.cos(a), math.sin(a)
        add_tj_beam_3d(
            bm,
            (th_x + (roof_r1 + 0.04) * ca, roof_y1 + 0.02, th_z + (roof_r1 + 0.04) * sa),
            (th_x + (roof_r0 + 0.04) * ca, roof_y0 + 0.02, th_z + (roof_r0 + 0.04) * sa),
            0.056, 0.058, MAT_ROOF_TILE,
        )

    # Sculpted Gilded Bronze Tripod & Pinecone (Pigna) Apex Finial (Y = 8.00 .. 8.76)
    add_tj_lathe(bm, th_x, th_z, [(0.26, 8.00), (0.20, 8.12), (0.14, 8.18)], segs=8, mat_idx=MAT_BRONZE)
    for i in range(3):
        a = 2.0 * math.pi * i / 3.0
        ca, sa = math.cos(a), math.sin(a)
        add_tj_beam_3d(bm, (th_x + 0.21 * ca, 8.08, th_z + 0.21 * sa), (th_x + 0.14 * ca, 8.36, th_z + 0.14 * sa), 0.022, 0.022, MAT_BRONZE)
    add_tj_lathe(bm, th_x, th_z, [(0.08, 8.16), (0.16, 8.30), (0.19, 8.44), (0.15, 8.58), (0.01, 8.76)], segs=8, mat_idx=MAT_GOLD)


# ==============================================================================
# 5. MAIN WING BUILDER: TEMPLE PRECINCT & COURTYARD
# ==============================================================================

def build_temple_precinct():
    bm = bmesh.new()
    t_cz = -32.0
    portico_h = 4.60

    # ==========================================================================
    # A. OPEN FLAGSTONE PRECINCT COURTYARD (Strictly disjoint from Sacred Spring Z[-24..-22]!)
    # ==========================================================================
    add_tj_box(bm, -24.50,   8.50, -0.35, 0.0, -40.00, -24.00, MAT_FLAGSTONE)
    add_tj_box(bm, -24.50, -17.80, -0.35, 0.0, -24.00, -23.60, MAT_FLAGSTONE)
    add_tj_box(bm,  -5.00,   8.50, -0.35, 0.0, -24.00, -23.60, MAT_FLAGSTONE)
    add_tj_box(bm, -23.60,   4.82, -0.02, 0.032, -36.58, -36.44, MAT_WEATHERED)
    add_tj_box(bm,   4.70,   4.84, -0.02, 0.032, -36.44, -24.25, MAT_WEATHERED)

    # ==========================================================================
    # B. PRECINCT PERIMETER WALLS, PILASTERS, BLIND-ARCH PANELS & VOTIVE BENCHES
    # ==========================================================================
    wall_top = 5.26
    add_tj_box(bm, -24.50,   8.50, 0.0, wall_top, -40.20, -39.60, MAT_LIMESTONE)
    add_tj_box(bm, -24.50, -23.90, 0.0, wall_top, -39.60, -24.20, MAT_LIMESTONE)
    add_tj_box(bm, -24.50, -18.00, 0.0, wall_top, -24.20, -23.60, MAT_LIMESTONE)
    add_tj_box(bm,  -4.78,   8.50, 0.0, wall_top, -24.20, -23.60, MAT_LIMESTONE)

    # Interior weathered dado & top coping cornice
    add_tj_box(bm, -23.90,   7.78, 0.0, 0.62, -39.60, -39.50, MAT_WEATHERED)
    add_tj_box(bm, -23.90, -23.80, 0.0, 0.62, -39.50, -24.20, MAT_WEATHERED)
    add_tj_box(bm, -23.90, -18.00, 0.0, 0.62, -24.30, -24.20, MAT_WEATHERED)
    add_tj_box(bm,  -4.78,   7.78, 0.0, 0.62, -24.30, -24.20, MAT_WEATHERED)
    add_tj_box(bm, -24.62,   8.62, 5.24, 5.44, -40.30, -39.52, MAT_FRIEZE)
    add_tj_box(bm, -24.62, -23.82, 5.24, 5.44, -39.52, -24.22, MAT_FRIEZE)
    add_tj_box(bm, -24.62, -18.00, 5.24, 5.44, -24.28, -23.52, MAT_FRIEZE)
    add_tj_box(bm,  -4.78,   8.62, 5.24, 5.44, -24.28, -23.52, MAT_FRIEZE)

    # Engaged pilasters + rhythmic blind-arch / framed ashlar panels along North, West & SE walls
    n_col_xs = (-21.0, -17.5, -14.0, -10.5, -7.0, -3.5, 0.0, 3.5)
    for px in n_col_xs:
        _add_engaged_pilaster(bm, px, -39.60, 0.0, 4.78, "+z", half_w=0.24, depth=0.14)
    for i in range(len(n_col_xs) - 1):
        bx = 0.5 * (n_col_xs[i] + n_col_xs[i + 1])
        add_tj_box(bm, bx - 1.05, bx + 1.05, 0.88, 3.42, -39.60, -39.53, MAT_WEATHERED)
        if i in (1, 3, 5):
            # Focal keystoned blind arches along the North portico wall
            add_tj_arch_bay(
                bm, bx, -39.52, "x", span_clear=1.82, thickness=0.16, spring_y=2.82, top_y=4.05,
                segs=5, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE, with_keystone=True, with_archivolt=False, arch_depth=0.18,
            )
        else:
            # Classical molded stone lintel frame over alternating wall bays
            add_tj_box(bm, bx - 1.15, bx + 1.15, 3.42, 3.66, -39.60, -39.46, MAT_FRIEZE)

    for pz in (-37.0, -32.0, -26.8):
        _add_engaged_pilaster(bm, -23.90, pz, 0.0, 4.78, "+x", half_w=0.24, depth=0.14)
    for px in (-21.0, -2.5, 1.5, 5.2):
        _add_engaged_pilaster(bm, px, -24.20, 0.0, 4.78, "-z", half_w=0.24, depth=0.14)
    for bx in (-0.5, 3.35):
        add_tj_box(bm, bx - 1.05, bx + 1.05, 0.88, 3.42, -24.27, -24.20, MAT_WEATHERED)
        add_tj_arch_bay(
            bm, bx, -24.28, "x", span_clear=1.82, thickness=0.16, spring_y=2.82, top_y=4.05,
            segs=5, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE, with_keystone=True, with_archivolt=False, arch_depth=0.18,
        )

    # Stone Votive Benches & Inscribed Altar Stelae tucked cleanly along North portico wall (clears walk zone!)
    for bx in (-15.75, -8.75, -1.75):
        add_tj_box(bm, bx - 0.92, bx + 0.92, 0.44, 0.53, -39.54, -39.06, MAT_LIMESTONE)
        for lx in (-0.72, 0.72):
            add_tj_box(bm, bx + lx - 0.10, bx + lx + 0.10, 0.00, 0.44, -39.52, -39.10, MAT_FRIEZE)
    for sx_st in (-19.25, -12.25, 1.75):
        add_tj_box(bm, sx_st - 0.34, sx_st + 0.34, 0.00, 0.20, -39.56, -39.12, MAT_WEATHERED)
        add_tj_box(bm, sx_st - 0.25, sx_st + 0.25, 0.20, 1.24, -39.54, -39.18, MAT_LIMESTONE)
        add_tj_box(bm, sx_st - 0.19, sx_st + 0.19, 0.36, 1.08, -39.20, -39.15, MAT_FRIEZE)
        add_tj_box(bm, sx_st - 0.32, sx_st + 0.32, 1.24, 1.40, -39.56, -39.12, MAT_FRIEZE)

    # ==========================================================================
    # C. NORTH & EAST COLONNADED PRECINCT PORTICOES (3D Dentilled Entablatures + Imbrex Roofs!)
    # ==========================================================================
    for cx in n_col_xs:
        add_tj_fluted_column(bm, cx, 0.0, -37.0, portico_h - 0.45, r_bot=0.28, r_top=0.23, flutes=8, detail="medium")
        add_tj_box(bm, cx - 0.12, cx + 0.12, 4.46, 4.66, -39.62, -37.00, MAT_WOOD)
    add_tj_box(bm, -24.10, 5.56, 4.15, 4.42, -37.28, -36.72, MAT_LIMESTONE)
    add_tj_box(bm, -24.10, 5.56, 4.42, 4.70, -37.25, -36.75, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "x", -36.72, -24.12, 5.62, 4.70, 0.34, proj_dir=+1, depth=0.24, with_dentils=True, dentil_spacing=0.88)
    add_tj_tiled_roof_slope(
        bm, -24.45, 8.45, -40.25, -36.44, 6.02, 5.04,
        slope_axis="z", thickness=0.24, imbrex_spacing=0.92,
        with_rafters=True, rafter_spacing=1.95, with_eaves=True, with_ridge=False,
    )

    e_col_zs = (-37.0, -34.4, -29.6, -26.8)
    for cz in e_col_zs:
        add_tj_fluted_column(bm, 5.2, 0.0, cz, portico_h - 0.45, r_bot=0.28, r_top=0.23, flutes=8, detail="medium")
        if cz > -36.8:
            add_tj_box(bm, 5.20, 7.82, 4.46, 4.66, cz - 0.12, cz + 0.12, MAT_WOOD)
    add_tj_box(bm, 4.92, 5.48, 4.15, 4.42, -36.72, -23.90, MAT_LIMESTONE)
    add_tj_box(bm, 4.95, 5.45, 4.42, 4.70, -36.72, -23.90, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "z", 4.92, -36.72, -23.85, 4.70, 0.34, proj_dir=-1, depth=0.24, with_dentils=True, dentil_spacing=0.88)
    # East portico roof eaves start at X=4.74m -> leaves crisp 20cm sky gap from Tholos roof (X=4.54m)!
    add_tj_tiled_roof_slope(
        bm, 4.74, 8.36, -36.46, -23.62, 5.02, 5.98,
        slope_axis="x", thickness=0.24, imbrex_spacing=0.92,
        with_rafters=True, rafter_spacing=1.95, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # D. MONUMENTAL EAST TRIUMPHAL ENTRANCE ARCHWAY (X = 8.1, Z = -32.0, clear span 3.6m!)
    # ==========================================================================
    add_tj_box(bm, 7.76, 8.44, 0.0, 5.45, -40.00, t_cz - 1.80, MAT_LIMESTONE)
    add_tj_box(bm, 7.76, 8.44, 0.0, 5.45, t_cz + 1.80, -23.70, MAT_LIMESTONE)
    for pz in (-37.0, -26.8):
        _add_engaged_pilaster(bm, 7.76, pz, 0.0, 4.78, "-x", half_w=0.24, depth=0.14)

    for sgn in (-1.0, 1.0):
        jz = t_cz + sgn * 1.80
        jz0, jz1 = min(jz, jz + sgn * 0.78), max(jz, jz + sgn * 0.78)
        add_tj_box(bm, 7.66, 8.54, 0.00, 0.72, jz0, jz1, MAT_WEATHERED)
        add_tj_box(bm, 7.68, 8.52, 0.72, 3.04, jz0, jz1, MAT_LIMESTONE)
        add_tj_box(bm, 7.58, 8.62, 3.04, 3.23, jz0, jz1, MAT_FRIEZE)

    add_tj_arch_bay(
        bm, 8.10, t_cz, "z", span_clear=3.60, thickness=0.72, spring_y=3.20, top_y=5.82,
        segs=9, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE, with_keystone=True, with_archivolt=True, arch_depth=0.38,
    )
    for sgn_x in (-1.0, 1.0):
        _add_tj_ellipsoid(bm, 8.10 + sgn_x * 0.48, 5.26, t_cz, 0.11, 0.22, 0.16, u_segs=5, v_segs=3, mat_idx=MAT_FRIEZE)
        for sgn_z in (-1.0, 1.0):
            _add_tj_ellipsoid(bm, 8.10 + sgn_x * 0.39, 4.96, t_cz + sgn_z * 1.44, 0.06, 0.26, 0.26, u_segs=8, v_segs=3, mat_idx=MAT_FRIEZE)
            _add_tj_ellipsoid(bm, 8.10 + sgn_x * 0.43, 4.96, t_cz + sgn_z * 1.44, 0.04, 0.10, 0.10, u_segs=5, v_segs=2, mat_idx=MAT_BRONZE)

    # True Engaged Fluted Corinthian Half-Columns flanking East & West archway faces!
    for sgn_z in (-1.0, 1.0):
        cz_col = t_cz + sgn_z * 2.38
        for sgn_x in (-1.0, 1.0):
            wall_face_x = 8.10 + sgn_x * 0.34
            p_out_x = wall_face_x + sgn_x * 0.34
            px0, px1 = min(wall_face_x - sgn_x * 0.02, p_out_x), max(wall_face_x - sgn_x * 0.02, p_out_x)
            add_tj_box(bm, px0, px1, 0.00, 0.24, cz_col - 0.32, cz_col + 0.32, MAT_WEATHERED)
            add_tj_box(bm, px0, px1, 0.24, 0.84, cz_col - 0.26, cz_col + 0.26, MAT_LIMESTONE)
            add_tj_box(bm, px0, px1, 0.84, 0.96, cz_col - 0.31, cz_col + 0.31, MAT_FRIEZE)
            _add_engaged_half_column(bm, wall_face_x, 0.96, cz_col, 4.66, out_sgn_x=sgn_x, r_bot=0.22, r_top=0.185)

    # Projecting 3D dentilled triumphal entablature & Roman Imperial Attic Dedication Superstructure!
    add_tj_box(bm, 7.64, 8.56, 5.62, 5.86, t_cz - 2.86, t_cz + 2.86, MAT_FRIEZE)
    add_tj_molded_cornice(bm, "z", 8.10, t_cz - 2.94, t_cz + 2.94, 5.84, 0.36, proj_dir=0, depth=0.38, core_half=0.44, with_dentils=True, dentil_spacing=0.68)
    add_tj_box(bm, 7.68, 8.52, 6.20, 7.26, t_cz - 2.78, t_cz + 2.78, MAT_LIMESTONE)
    for sgn_x in (-1.0, 1.0):
        tx_f = 8.10 + sgn_x * 0.44
        tx0, tx1 = min(tx_f, tx_f + sgn_x * 0.08), max(tx_f, tx_f + sgn_x * 0.08)
        add_tj_box(bm, tx0, tx1, 6.32, 7.14, t_cz - 1.92, t_cz + 1.92, MAT_FRIEZE)
        tx2, tx3 = min(tx_f + sgn_x * 0.07, tx_f + sgn_x * 0.10), max(tx_f + sgn_x * 0.07, tx_f + sgn_x * 0.10)
        add_tj_box(bm, tx2, tx3, 6.42, 7.04, t_cz - 1.78, t_cz + 1.78, MAT_LIMESTONE)
        bx0, bx1 = min(tx_f + sgn_x * 0.08, tx_f + sgn_x * 0.12), max(tx_f + sgn_x * 0.08, tx_f + sgn_x * 0.12)
        add_tj_box(bm, bx0, bx1, 6.84, 6.90, t_cz - 1.62, t_cz + 1.62, MAT_BRONZE)
        add_tj_box(bm, bx0, bx1, 6.56, 6.62, t_cz - 1.40, t_cz + 1.40, MAT_BRONZE)
    add_tj_molded_cornice(bm, "z", 8.10, t_cz - 2.86, t_cz + 2.86, 7.22, 0.30, proj_dir=0, depth=0.28, core_half=0.44, with_dentils=False)
    for sx_u in (7.80, 8.40):
        for sz_u in (t_cz - 2.52, t_cz + 2.52):
            _add_tj_urn_finial(bm, sx_u, 7.52, sz_u, scale=0.82)

    # ==========================================================================
    # E. MONUMENTAL TEMPLE OF SULIS MINERVA (West Side, Facing East +X)
    # ==========================================================================
    podium_h = 2.00

    # --- E1. Multi-Molded Roman Podium (Y = 0.0 .. 2.00) ---
    add_tj_box(bm, -23.34, -14.48, 0.00, 0.22, t_cz - 4.34, t_cz + 4.34, MAT_WEATHERED)
    add_tj_box(bm, -23.22, -14.56, 0.22, 0.44, t_cz - 4.22, t_cz + 4.22, MAT_WEATHERED)
    add_tj_box(bm, -23.06, -14.68, 0.44, 1.66, t_cz - 4.06, t_cz + 4.06, MAT_LIMESTONE)
    pod_xs = (-22.80, -20.95, -19.10, -17.25, -15.35)
    for px in pod_xs:
        for sgn_z in (-1.0, 1.0):
            pz = t_cz + sgn_z * 4.06
            add_tj_box(bm, px - 0.24, px + 0.24, 0.44, 1.66, min(pz, pz + sgn_z * 0.10), max(pz, pz + sgn_z * 0.10), MAT_FRIEZE)
    for i in range(len(pod_xs) - 1):
        mx = 0.5 * (pod_xs[i] + pod_xs[i + 1])
        for sgn_z in (-1.0, 1.0):
            pz = t_cz + sgn_z * 4.06
            add_tj_box(bm, mx - 0.62, mx + 0.62, 0.62, 1.48, min(pz, pz + sgn_z * 0.045), max(pz, pz + sgn_z * 0.045), MAT_WEATHERED)

    add_tj_molded_cornice(bm, "x", t_cz - 4.06, -23.10, -14.62, 1.64, 0.30, proj_dir=-1, depth=0.28, with_dentils=True, dentil_spacing=0.80)
    add_tj_molded_cornice(bm, "x", t_cz + 4.06, -23.10, -14.62, 1.64, 0.30, proj_dir=+1, depth=0.28, with_dentils=True, dentil_spacing=0.80)
    add_tj_molded_cornice(bm, "z", -23.06, t_cz - 4.10, t_cz + 4.10, 1.64, 0.30, proj_dir=-1, depth=0.28, with_dentils=False)
    add_tj_box(bm, -23.20, -14.56, 1.90, podium_h, t_cz - 4.20, t_cz + 4.20, MAT_FLAGSTONE)

    # --- E2. Walkable 10-Step Broad Front Stairway (X = -14.6 .. -12.2) & Cheek-Walls ---
    n_steps = 10
    for s in range(n_steps):
        sx0 = -14.60 + s * 0.24
        sx1 = sx0 + 0.24
        sy_top = podium_h * (1.0 - (s + 0.5) / n_steps)
        add_tj_box(bm, sx0, sx1, 0.0, sy_top - 0.045, t_cz - 3.65, t_cz + 3.65, MAT_WEATHERED)
        add_tj_box(bm, sx0, sx1 + 0.032, sy_top - 0.045, sy_top, t_cz - 3.65, t_cz + 3.65, MAT_LIMESTONE)

    for sgn_z in (-1.0, 1.0):
        cz0, cz1 = t_cz + sgn_z * 3.65, t_cz + sgn_z * 4.22
        za, zb = min(cz0, cz1), max(cz0, cz1)
        z_mid = 0.5 * (za + zb)
        add_tj_box(bm, -14.60, -12.06, 0.00, 0.38, za - 0.04, zb + 0.04, MAT_WEATHERED)
        add_tj_box(bm, -14.60, -12.14, 0.38, 1.76, za + 0.02, zb - 0.02, MAT_LIMESTONE)
        p_out = zb - 0.02 if sgn_z > 0 else za + 0.02
        add_tj_box(bm, -14.25, -12.48, 0.58, 1.56, min(p_out, p_out + sgn_z * 0.04), max(p_out, p_out + sgn_z * 0.04), MAT_WEATHERED)
        add_tj_box(bm, -14.62, -12.04, 1.76, 1.92, za - 0.03, zb + 0.03, MAT_FRIEZE)
        add_tj_box(bm, -14.64, -12.00, 1.92, 2.14, za - 0.06, zb + 0.06, MAT_LIMESTONE)
        add_tj_box(bm, -12.66, -12.04, 2.14, 2.40, z_mid - 0.30, z_mid + 0.30, MAT_FRIEZE)
        _add_tj_urn_finial(bm, -12.35, 2.40, z_mid, scale=0.88)

    # --- E3. Monumental Tetrastyle + 2-Return Fluted Corinthian Portico & 3D Coffered Ceiling ---
    col_h = 7.20
    for fz in (t_cz - 3.45, t_cz - 1.15, t_cz + 1.15, t_cz + 3.45):
        add_tj_fluted_column(bm, -15.35, podium_h, fz, col_h, r_bot=0.40, r_top=0.33, flutes=18, detail="high")
    add_tj_fluted_column(bm, -17.25, podium_h, t_cz - 3.45, col_h, r_bot=0.40, r_top=0.33, flutes=18, detail="high")
    add_tj_fluted_column(bm, -17.25, podium_h, t_cz + 3.45, col_h, r_bot=0.40, r_top=0.33, flutes=18, detail="high")

    cella_top = podium_h + col_h  # 9.20m

    # 3D Coffered Portico Ceiling overhead
    add_tj_box(bm, -17.65, -15.00, 9.22, 9.42, t_cz - 3.70, t_cz + 3.70, MAT_VAULT)
    for bx in (-17.55, -16.32, -15.10):
        add_tj_box(bm, bx - 0.18, bx + 0.18, 9.02, 9.23, t_cz - 3.68, t_cz + 3.68, MAT_LIMESTONE)
    for bz in (t_cz - 3.55, t_cz - 1.18, t_cz + 1.18, t_cz + 3.55):
        add_tj_box(bm, -17.65, -15.00, 9.02, 9.23, bz - 0.18, bz + 0.18, MAT_LIMESTONE)
    for cx_c in (-16.94, -15.71):
        for cz_c in (t_cz - 2.36, t_cz, t_cz + 2.36):
            add_tj_box(bm, cx_c - 0.18, cx_c + 0.18, 9.15, 9.23, cz_c - 0.18, cz_c + 0.18, MAT_FRIEZE)

    # --- E4. Temple Cella Sanctuary (X[-22.95..-17.50], Z[-35.65..-28.35]) ---
    add_tj_box(bm, -22.95, -22.40, podium_h, cella_top, t_cz - 3.55, t_cz + 3.55, MAT_LIMESTONE)
    add_tj_box(bm, -22.90, -17.55, podium_h, cella_top, t_cz - 3.65, t_cz - 3.20, MAT_LIMESTONE)
    add_tj_box(bm, -22.90, -17.55, podium_h, cella_top, t_cz + 3.20, t_cz + 3.65, MAT_LIMESTONE)
    add_tj_box(bm, -18.00, -17.50, podium_h, cella_top, t_cz - 3.55, t_cz - 1.25, MAT_LIMESTONE)
    add_tj_box(bm, -18.00, -17.50, podium_h, cella_top, t_cz + 1.25, t_cz + 3.55, MAT_LIMESTONE)
    add_tj_box(bm, -18.00, -17.50, podium_h + 4.40, cella_top, t_cz - 1.25, t_cz + 1.25, MAT_LIMESTONE)

    # Exterior Cella dado & engaged pilasters
    add_tj_box(bm, -23.02, -17.46, podium_h, podium_h + 0.62, t_cz - 3.72, t_cz - 3.65, MAT_WEATHERED)
    add_tj_box(bm, -23.02, -17.46, podium_h, podium_h + 0.62, t_cz + 3.65, t_cz + 3.72, MAT_WEATHERED)
    for px in (-22.65, -20.95, -19.25, -17.75):
        _add_engaged_pilaster(bm, px, t_cz - 3.65, podium_h, cella_top, "-z", half_w=0.28, depth=0.18, with_flutes=False)
        _add_engaged_pilaster(bm, px, t_cz + 3.65, podium_h, cella_top, "+z", half_w=0.28, depth=0.18, with_flutes=False)
    for pz in (t_cz - 3.35, t_cz + 3.35):
        _add_engaged_pilaster(bm, -17.50, pz, podium_h, cella_top, "+x", half_w=0.28, depth=0.16, with_flutes=True)

    # Warm Red Opus Signinum Interior Cella Walls (strictly disjoint -> zero z-fighting!)
    add_tj_box(bm, -22.40, -22.30, podium_h, podium_h + 0.96, t_cz - 3.12, t_cz + 3.12, MAT_WEATHERED)
    add_tj_box(bm, -22.40, -22.30, podium_h + 0.96, podium_h + 1.08, t_cz - 3.12, t_cz + 3.12, MAT_FRIEZE)
    add_tj_box(bm, -22.40, -22.30, podium_h + 1.08, cella_top - 0.30, t_cz - 3.12, t_cz + 3.12, MAT_OPUS_RED)
    for sgn_z in (-1.0, 1.0):
        za, zb = min(t_cz + sgn_z * 3.10, t_cz + sgn_z * 3.20), max(t_cz + sgn_z * 3.10, t_cz + sgn_z * 3.20)
        add_tj_box(bm, -22.30, -18.00, podium_h, podium_h + 0.96, za, zb, MAT_WEATHERED)
        add_tj_box(bm, -22.30, -18.00, podium_h + 0.96, podium_h + 1.08, za, zb, MAT_FRIEZE)
        add_tj_box(bm, -22.30, -18.00, podium_h + 1.08, cella_top - 0.30, za, zb, MAT_OPUS_RED)
    # Interior shrine backdrop pilasters & cornice framing Sulis Minerva + coffered Cella ceiling
    for pz in (t_cz - 1.55, t_cz + 1.55):
        _add_engaged_pilaster(bm, -22.30, pz, podium_h + 1.06, cella_top - 0.35, "+x", half_w=0.22, depth=0.14)
    add_tj_box(bm, -22.32, -22.12, cella_top - 0.65, cella_top - 0.32, t_cz - 1.85, t_cz + 1.85, MAT_FRIEZE)
    add_tj_box(bm, -22.45, -17.95, 9.18, 9.38, t_cz - 3.22, t_cz + 3.22, MAT_VAULT)
    for cx_b in (-21.0, -19.5):
        add_tj_box(bm, cx_b - 0.16, cx_b + 0.16, 8.96, 9.19, t_cz - 3.16, t_cz + 3.16, MAT_LIMESTONE)

    # Grand Monumental Cella Doorway Architrave, Console Brackets & Pediment Hood
    door_h = 4.40
    for sgn_z in (-1.0, 1.0):
        jz = t_cz + sgn_z * 1.25
        ja, jb = min(jz, jz + sgn_z * 0.34), max(jz, jz + sgn_z * 0.34)
        add_tj_box(bm, -17.52, -17.34, podium_h, podium_h + door_h + 0.36, ja, jb, MAT_FRIEZE)
        cz_con = t_cz + sgn_z * 1.56
        add_tj_box(bm, -17.52, -17.14, podium_h + door_h + 0.12, podium_h + door_h + 0.54, cz_con - 0.14, cz_con + 0.14, MAT_FRIEZE)
        add_tj_box(bm, -17.36, -17.10, podium_h + door_h + 0.36, podium_h + door_h + 0.52, cz_con - 0.16, cz_con + 0.16, MAT_LIMESTONE)
    add_tj_box(bm, -17.54, -17.30, podium_h + door_h - 0.04, podium_h + door_h + 0.44, t_cz - 1.66, t_cz + 1.66, MAT_FRIEZE)
    hood_y = podium_h + door_h + 0.44
    add_tj_molded_cornice(bm, "z", -17.50, t_cz - 1.84, t_cz + 1.84, hood_y, 0.24, proj_dir=+1, depth=0.46, with_dentils=True, dentil_spacing=0.52)
    bm_dh = bmesh.new()
    hp_y0, hp_y1, hp_w = hood_y + 0.24, hood_y + 0.96, 1.82
    vf0 = bm_dh.verts.new(tj(-17.14, hp_y0, t_cz - hp_w))
    vf1 = bm_dh.verts.new(tj(-17.14, hp_y0, t_cz + hp_w))
    vf2 = bm_dh.verts.new(tj(-17.14, hp_y1, t_cz))
    vb0 = bm_dh.verts.new(tj(-17.52, hp_y0, t_cz - hp_w))
    vb1 = bm_dh.verts.new(tj(-17.52, hp_y0, t_cz + hp_w))
    vb2 = bm_dh.verts.new(tj(-17.52, hp_y1, t_cz))
    for poly in [(vf1, vf0, vf2), (vb0, vb1, vb2), (vb0, vf0, vf1, vb1), (vb1, vf1, vf2, vb2), (vb2, vf2, vf0, vb0)]:
        bm_dh.faces.new(poly)
    merge_bm(bm, bm_dh, MAT_LIMESTONE)
    add_tj_beam_3d(bm, (-17.08, hp_y0, t_cz - hp_w - 0.08), (-17.08, hp_y1 + 0.06, t_cz), 0.12, 0.08, MAT_FRIEZE)
    add_tj_beam_3d(bm, (-17.08, hp_y1 + 0.06, t_cz), (-17.08, hp_y0, t_cz + hp_w + 0.08), 0.12, 0.08, MAT_FRIEZE)

    # Sculpted Bronze-Studded Double Sanctuary Doors Swung Open (clears walk zone Z[-33.0..-31.0]!)
    for sgn_z in (-1.0, 1.0):
        dz_c = t_cz + sgn_z * 1.15
        in_sgn = -sgn_z
        add_tj_cyl(bm, -17.66, podium_h, podium_h + door_h - 0.04, dz_c, 0.075, 0.075, 6, MAT_BRONZE)
        add_tj_box(bm, -18.82, -17.66, podium_h + 0.02, podium_h + door_h - 0.04, dz_c - 0.055, dz_c + 0.055, MAT_BRONZE)
        for ry in (podium_h + 0.14, podium_h + 1.48, podium_h + 2.86, podium_h + 4.22):
            add_tj_box(bm, -18.84, -17.64, ry - 0.09, ry + 0.09, dz_c - 0.082, dz_c + 0.082, MAT_BRONZE)
            for sx_b in (-18.62, -18.24, -17.86):
                add_tj_box(
                    bm, sx_b - 0.028, sx_b + 0.028, ry - 0.028, ry + 0.028,
                    min(dz_c + in_sgn * 0.078, dz_c + in_sgn * 0.114),
                    max(dz_c + in_sgn * 0.078, dz_c + in_sgn * 0.114),
                    MAT_GOLD,
                )
        for rx_s in (-18.76, -18.24, -17.72):
            add_tj_box(bm, rx_s - 0.065, rx_s + 0.065, podium_h + 0.02, podium_h + door_h - 0.04, dz_c - 0.080, dz_c + 0.080, MAT_BRONZE)
        _add_tj_ellipsoid(bm, -18.52, podium_h + 1.66, dz_c + in_sgn * 0.095, 0.070, 0.070, 0.040, u_segs=5, v_segs=3, mat_idx=MAT_GOLD)
        ring_pts = [
            (-18.52 + 0.082 * math.cos(2.0 * math.pi * i / 6.0), podium_h + 1.54 + 0.082 * math.sin(2.0 * math.pi * i / 6.0), dz_c + in_sgn * 0.11, 0.018)
            for i in range(6)
        ]
        _add_tj_tube_curve(bm, ring_pts, segs=4, mat_idx=MAT_GOLD, closed_loop=True)

    # --- E5. TRUE 3D SCULPTED GILDED CULT STATUE OF SULIS MINERVA (-20.5, 2.0, -32.0) ---
    _build_sulis_minerva_statue(bm, -20.50, podium_h, t_cz)

    # --- E6. Carved Entablature (Y = 9.20 .. 10.25) with 3D Dentilled Cornices ---
    ent_y0, ent_y1 = cella_top, cella_top + 1.05
    add_tj_box(bm, -23.06, -14.74, ent_y0,        ent_y0 + 0.36, t_cz - 4.02, t_cz + 4.02, MAT_LIMESTONE)
    add_tj_box(bm, -23.08, -14.72, ent_y0 + 0.36, ent_y0 + 0.68, t_cz - 4.00, t_cz + 4.00, MAT_FRIEZE)
    add_tj_box(bm, -23.10, -14.70, ent_y0 + 0.68, ent_y1,        t_cz - 4.02, t_cz + 4.02, MAT_LIMESTONE)
    add_tj_molded_cornice(bm, "z", -14.70, t_cz - 4.10, t_cz + 4.10, ent_y0 + 0.68, 0.37, proj_dir=+1, depth=0.42, with_dentils=True, dentil_spacing=0.44)
    add_tj_molded_cornice(bm, "z", -23.10, t_cz - 4.10, t_cz + 4.10, ent_y0 + 0.68, 0.37, proj_dir=-1, depth=0.34, with_dentils=False)
    add_tj_molded_cornice(bm, "x", t_cz - 4.02, -23.12, -14.68, ent_y0 + 0.68, 0.37, proj_dir=-1, depth=0.38, with_dentils=True, dentil_spacing=0.76)
    add_tj_molded_cornice(bm, "x", t_cz + 4.02, -23.12, -14.68, ent_y0 + 0.68, 0.37, proj_dir=+1, depth=0.38, with_dentils=True, dentil_spacing=0.76)

    # --- E7. TRUE 3D HIGH-RELIEF SCULPTED BATH GORGON PEDIMENT & ACROTERIA ---
    ped_half_w = 3.95
    ped_y_base = ent_y1
    ped_apex_h = 2.45
    ped_y_apex = ped_y_base + ped_apex_h
    _build_gorgon_pediment_3d(bm, t_cz, ped_y_base, ped_y_apex, ped_half_w)

    # --- E8. FULL 3D IMBREX-RIDGED TERRACOTTA GABLE TEMPLE ROOF ---
    # Front roof edge tucked cleanly at X=-14.56 behind the front stone raking cornice!
    add_tj_tiled_roof_slope(
        bm, -23.56, -14.56, t_cz - 4.52, t_cz,
        ped_y_base + 0.08, ped_y_apex + 0.46,
        slope_axis="z", thickness=0.26, imbrex_spacing=0.80,
        with_rafters=True, rafter_spacing=1.60, with_eaves=True, with_ridge=True,
    )
    add_tj_tiled_roof_slope(
        bm, -23.56, -14.56, t_cz, t_cz + 4.52,
        ped_y_apex + 0.46, ped_y_base + 0.08,
        slope_axis="z", thickness=0.26, imbrex_spacing=0.80,
        with_rafters=True, rafter_spacing=1.60, with_eaves=True, with_ridge=False,
    )

    # ==========================================================================
    # F. MONUMENTAL CARVED FOUR-GODS SACRIFICIAL ALTAR (X = -7.2, Z = -32.0)
    # ==========================================================================
    _build_sacrificial_altar(bm, -7.2, t_cz)

    # ==========================================================================
    # G. ORNATE 12-COLUMN CIRCULAR PERIPTERAL THOLOS SHRINE (X = +1.5, Z = -32.0)
    # ==========================================================================
    _build_tholos_shrine(bm, 1.5, t_cz)

    # Preserve exact Gorgon orthographic UV rule for BathGorgonPediment!
    uv_rules = {"gorgon": (t_cz - ped_half_w, t_cz + ped_half_w, ped_y_base, ped_y_apex)}
    return finalize_wing("BathTemplePrecinct", bm, special_uv_rules=uv_rules, auto_smooth_deg=48.0)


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
    return n_tris, open_edges


def main():
    reset_scene()
    obj = build_temple_precinct()
    n_tris, open_edges = audit_mesh(obj)
    export_objects_glb([obj], "bath_temple_precinct.glb")
    if open_edges != 0:
        print(f"[WARNING] Found {open_edges} open boundary edges!")


if __name__ == "__main__":
    main()
