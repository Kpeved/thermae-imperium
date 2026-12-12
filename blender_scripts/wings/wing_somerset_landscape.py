#!/usr/bin/env python3
"""
wing_somerset_landscape.py — Sculpted Romano-British Somerset / Cotswold Valley,
Winding River Avon Channel, Monumental 3-Arch Roman Limestone Bridge, Fosse Way
Approach Road, Riverside Quay & Wharf with Moored Barge, and Historically Grounded
Aquae Sulis Town Context Buildings in Blender 4.0.2.

Coordinate convention:
  - All builders accept Three.js world coordinates directly:
      X: West (-X) to East (+X)
      Y: Up (+Y), Roman pavement = 0.0, outer terrace = -0.36, River Avon water = -2.15
      Z: North (-Z) to South (+Z)
  - Internally mapped to Blender Z-up via tj(x, y, z) = (x, -z, y) and exported with
    export_yup=True so output coordinates match Three.js world space exactly.

Outputs:
  /home/antigravity/Kpeved/thermae-imperium/public/assets/models/bath_somerset_landscape.glb

Run:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/wings/wing_somerset_landscape.py
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = "/home/antigravity/Kpeved/thermae-imperium/public/assets/models"
os.makedirs(OUT_DIR, exist_ok=True)

TERRACE_Y = -0.36
RIVER_WATER_Y = -2.15
RIVER_BED_Y = -4.00

# ==============================================================================
# Exact Material Library (bound to PBR texture sets in src/core/assets.ts)
# ==============================================================================

MATERIAL_SPECS = [
    ("SomersetGrass",      (0.25, 0.37, 0.16, 1.0), 0.00, 0.90),  # 0
    ("SomersetRiverbank",  (0.29, 0.24, 0.17, 1.0), 0.00, 0.80),  # 1
    ("RomanCobbleRoad",    (0.47, 0.43, 0.37, 1.0), 0.00, 0.78),  # 2
    ("BathLimestone",      (0.76, 0.65, 0.48, 1.0), 0.00, 0.64),  # 3
    ("BathWeatheredStone", (0.56, 0.50, 0.41, 1.0), 0.00, 0.72),  # 4
    ("BathFlagstone",      (0.64, 0.56, 0.44, 1.0), 0.00, 0.50),  # 5
    ("BathTerracottaRoof", (0.62, 0.28, 0.17, 1.0), 0.00, 0.78),  # 6
    ("BathCarvedFrieze",   (0.78, 0.68, 0.51, 1.0), 0.00, 0.56),  # 7
    ("BathCedarWood",      (0.24, 0.13, 0.07, 1.0), 0.00, 0.68),  # 8
]

MAT_GRASS      = 0
MAT_RIVERBANK  = 1
MAT_COBBLE     = 2
MAT_LIMESTONE  = 3
MAT_WEATHERED  = 4
MAT_FLAGSTONE  = 5
MAT_ROOF_TILE  = 6
MAT_FRIEZE     = 7
MAT_WOOD       = 8


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_materials():
    mats = []
    for name, col, metal, rough in MATERIAL_SPECS:
        if name in bpy.data.materials:
            mats.append(bpy.data.materials[name])
            continue
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
        mats.append(mat)
    return mats


# ==============================================================================
# Coordinate Helpers & Math Utilities
# ==============================================================================

def tj(x: float, y: float, z: float) -> Vector:
    """Maps Three.js (x, y, z) to Blender (x, -z, y)."""
    return Vector((x, -z, y))


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = clamp((x - edge0) / max(1e-6, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(edge0: float, edge1: float, x: float) -> float:
    t = clamp((x - edge0) / max(1e-6, edge1 - edge0), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


# ==============================================================================
# River Avon Centripetal Catmull-Rom Centerline Spline
# ==============================================================================

# Exact requested control points (x, z) sweeping around East & South of Aquae Sulis
RIVER_CONTROL_POINTS = [
    (  62.0, -145.0),
    (  58.0,  -95.0),
    (  55.0,  -60.0),
    (  53.0,  -32.0),  # Bridge axis center (Z = -32.0, X = 53.0)
    (  49.0,    0.0),  # East of East Baths & Wharf
    (  36.0,   30.0),
    (   8.0,   47.0),
    ( -32.0,   54.0),
    ( -85.0,   62.0),
    (-145.0,   74.0),
]

# Smooth tangent extensions past the [-165..+165] terrain edges so the river exits cleanly
RIVER_EXTENDED_CTRL = [
    (  65.0, -182.0),
    *RIVER_CONTROL_POINTS,
    (-182.0,   82.0),
]


def _catmull_rom_centripetal(p0, p1, p2, p3, n_samples=16, alpha=0.5):
    def dist(a, b):
        return max(1e-4, math.hypot(b[0] - a[0], b[1] - a[1]))

    t0 = 0.0
    t1 = t0 + dist(p0, p1) ** alpha
    t2 = t1 + dist(p1, p2) ** alpha
    t3 = t2 + dist(p2, p3) ** alpha

    pts = []
    for i in range(n_samples):
        t = t1 + (t2 - t1) * (i / n_samples)

        def lerp_pt(a, b, ta, tb):
            w = (t - ta) / max(1e-6, tb - ta)
            return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)

        a1 = lerp_pt(p0, p1, t0, t1)
        a2 = lerp_pt(p1, p2, t1, t2)
        a3 = lerp_pt(p2, p3, t2, t3)
        b1 = lerp_pt(a1, a2, t0, t2)
        b2 = lerp_pt(a2, a3, t1, t3)
        c = lerp_pt(b1, b2, t1, t2)
        pts.append(c)
    return pts


def build_river_polyline():
    # Ghost endpoints for Catmull-Rom tangents
    ext = RIVER_EXTENDED_CTRL
    p_start = (2.0 * ext[0][0] - ext[1][0], 2.0 * ext[0][1] - ext[1][1])
    p_end = (2.0 * ext[-1][0] - ext[-2][0], 2.0 * ext[-1][1] - ext[-2][1])
    full = [p_start] + list(ext) + [p_end]

    poly = []
    for i in range(1, len(full) - 2):
        seg = _catmull_rom_centripetal(full[i - 1], full[i], full[i + 1], full[i + 2], n_samples=14)
        poly.extend(seg)
    poly.append(ext[-1])

    # Precompute cumulative arc lengths and unit tangents / left-normals (West/Inner bank = +side)
    s_vals = [0.0]
    for i in range(1, len(poly)):
        s_vals.append(s_vals[-1] + math.hypot(poly[i][0] - poly[i - 1][0], poly[i][1] - poly[i - 1][1]))
    return poly, s_vals


RIVER_POLY, RIVER_S = build_river_polyline()


def query_river_distance(x: float, z: float):
    """
    Returns (dist, signed_side, closest_x, closest_z, tx, tz, arc_s)
    where (tx, tz) is unit flow tangent (North-East -> South-West) and
    signed_side > 0 on the Aquae Sulis / West-North inner bank, < 0 on the outer East-South bank.
    """
    best_d2 = 1e18
    best_cx, best_cz = 0.0, 0.0
    best_tx, best_tz = 0.0, 1.0
    best_s = 0.0

    for i in range(len(RIVER_POLY) - 1):
        ax, az = RIVER_POLY[i]
        bx, bz = RIVER_POLY[i + 1]
        dx, dz = bx - ax, bz - az
        seg_l2 = dx * dx + dz * dz
        if seg_l2 < 1e-8:
            continue
        t = clamp(((x - ax) * dx + (z - az) * dz) / seg_l2, 0.0, 1.0)
        cx = ax + dx * t
        cz = az + dz * t
        ex, ez = x - cx, z - cz
        d2 = ex * ex + ez * ez
        if d2 < best_d2:
            best_d2 = d2
            best_cx, best_cz = cx, cz
            inv_l = 1.0 / math.sqrt(seg_l2)
            best_tx, best_tz = dx * inv_l, dz * inv_l
            best_s = RIVER_S[i] + t * math.sqrt(seg_l2)

    d = math.sqrt(best_d2)
    # Normal pointing toward West / North (inner Aquae Sulis side):
    # When flow goes South (+Z): tangent = (0, 1) -> (-tz, tx) = (-1, 0) = West!
    # When flow goes West (-X):  tangent = (-1, 0) -> (-tz, tx) = (0, -1) = North!
    nx, nz = -best_tz, best_tx
    side = (x - best_cx) * nx + (z - best_cz) * nz
    return d, side, best_cx, best_cz, best_tx, best_tz, best_s


def river_point_at_z(z_target: float):
    """Interpolates (x, z, tx, tz, nx_west, nz_west) along the North-South reach of River Avon (Z in [-140..+28])."""
    for i in range(len(RIVER_POLY) - 1):
        ax, az = RIVER_POLY[i]
        bx, bz = RIVER_POLY[i + 1]
        if (az <= z_target <= bz) or (bz <= z_target <= az):
            if abs(bz - az) < 1e-6:
                continue
            t = (z_target - az) / (bz - az)
            px = ax + (bx - ax) * t
            dx, dz = bx - ax, bz - az
            l = max(1e-6, math.hypot(dx, dz))
            tx, tz = dx / l, dz / l
            return px, z_target, tx, tz, -tz, tx
    return 50.0, z_target, 0.0, 1.0, -1.0, 0.0


# ==============================================================================
# Fosse Way East Countryside Road Centerline (winding gently East of bridge)
# ==============================================================================

FOSSE_EAST_CTRL = [
    ( 67.0, -32.0),
    ( 80.0, -32.4),
    ( 96.0, -35.0),
    (114.0, -39.5),
    (132.0, -43.0),
    (148.0, -44.8),
]


def build_fosse_east_polyline():
    ext = FOSSE_EAST_CTRL
    p_start = (2.0 * ext[0][0] - ext[1][0], 2.0 * ext[0][1] - ext[1][1])
    p_end = (2.0 * ext[-1][0] - ext[-2][0], 2.0 * ext[-1][1] - ext[-2][1])
    full = [p_start] + list(ext) + [p_end]
    poly = []
    for i in range(1, len(full) - 2):
        poly.extend(_catmull_rom_centripetal(full[i - 1], full[i], full[i + 1], full[i + 2], n_samples=10))
    poly.append(ext[-1])
    return poly


FOSSE_EAST_POLY = build_fosse_east_polyline()


def fosse_east_z_at_x(x: float):
    """Returns (z, slope_dz_dx) along the East countryside Fosse Way road."""
    if x <= FOSSE_EAST_POLY[0][0]:
        return -32.0, 0.0
    for i in range(len(FOSSE_EAST_POLY) - 1):
        ax, az = FOSSE_EAST_POLY[i]
        bx, bz = FOSSE_EAST_POLY[i + 1]
        if ax <= x <= bx and bx > ax + 1e-6:
            t = (x - ax) / (bx - ax)
            return az + (bz - az) * t, (bz - az) / (bx - ax)
    return FOSSE_EAST_POLY[-1][1], 0.0


# ==============================================================================
# Rolling Somerset / Cotswold Hills + Carved River Avon Heightfield
# ==============================================================================

def _raw_hill_height(x: float, z: float, d_river: float) -> float:
    """
    Smooth multi-octave Somerset / Cotswold hills rising organically outside R=62m from (-6,-15),
    staying open along the River Avon valley and climbing gently to 16-30m undulating horizon hills
    with NO sharp cones, NO uniform plateau rim, and a broad natural saddle for the East Fosse Way.
    """
    r = math.hypot(x + 6.0, z + 15.0)
    if r <= 62.0:
        return 0.0

    # Gentle natural foothill-to-ridge climb (broad Cotswold slopes, never abrupt cliffs!)
    t_rad = smootherstep(62.0, 168.0, r)
    # Soft rolling foothills starting subtly around R=62..100m
    t_foot = smoothstep(62.0, 118.0, r)

    # Keep the River Avon valley floor gracefully open all the way to the horizon
    valley_open = smootherstep(15.0, 56.0, d_river)

    # Multi-octave organic rounded Somerset hills (broad 120m/75m domes + soft 42m swells)
    w1 = 0.50 + 0.50 * math.sin(x * 0.021 + z * 0.016 + 0.55)
    w2 = 0.50 + 0.50 * math.cos(x * 0.017 - z * 0.025 + 1.35)
    w3 = 0.50 + 0.50 * math.sin(x * 0.037 - z * 0.031 + 2.25)
    w4 = 0.50 + 0.50 * math.cos(x * 0.056 + z * 0.049 - 0.75)

    # Varied directional hill massifs (Lansdown N, Bathwick E, Beechen Cliff S, Kelston W)
    ang = math.atan2(z + 15.0, x + 6.0)
    ridge_bias = (
        1.0
        + 0.24 * math.sin(ang * 2.0 + 0.85)
        + 0.18 * math.cos(ang * 3.0 - 0.55)
        + 0.10 * math.sin(ang * 5.0 + 1.2)
    )

    undulation = 0.46 * w1 + 0.30 * w2 + 0.16 * w3 + 0.08 * w4
    base_h = (11.0 + 17.5 * undulation) * ridge_bias
    h = (0.28 * t_foot * 8.5 + t_rad * base_h) * valley_open

    # Broad, natural 44m-wide gently sloped valley saddle along the East Fosse Way (no canyon/trench!)
    if 60.0 <= x <= 165.0:
        rz, _ = fosse_east_z_at_x(min(x, 148.0))
        dz_road = abs(z - rz)
        if dz_road < 44.0:
            pass_blend = smootherstep(6.0, 44.0, dz_road)
            # Gentle rolling Roman country road grade rising ~7.5m over 80m into the East Cotswolds
            road_t = smoothstep(68.0, 156.0, x)
            pass_h = min(h, 8.2 * road_t + 1.4 * math.sin(x * 0.045) * road_t)
            h = pass_h + (h - pass_h) * pass_blend

    return h


def terrain_height_and_river(x: float, z: float):
    """
    Computes sculpted terrain Y at (x, z) and distance to River Avon centerline.
    - Terrace flat at Y = -0.36 around Aquae Sulis & town perimeter (R < 62m).
    - Riverbed smoothly carved down to Y = -4.0 for d < 9.5m (water at Y = -2.15).
    - Smooth organic embankment slope for 9.5m <= d <= 16.0m rising to terrace / hills.
    - Along the West quay wall (Z in [-18..+12], inner bank), drops crisply behind the vertical stone quay.
    """
    d, side, cx, cz, tx, tz, arc_s = query_river_distance(x, z)
    hill_h = _raw_hill_height(x, z, d)
    terrace_h = TERRACE_Y + hill_h

    # Subtle organic shoreline meandering (damped to 0 near the bridge Z=-32 and quay Z=-18..+12)
    near_bridge = 1.0 - smoothstep(4.0, 14.0, abs(z + 32.0))
    near_quay = (1.0 - smoothstep(14.0, 21.0, abs(z + 3.0))) if side > 0 else 0.0
    quiet = max(near_bridge, near_quay)
    bank_wiggle = (1.0 - quiet) * (0.45 * math.sin(arc_s * 0.085) + 0.28 * math.cos(arc_s * 0.19 + 1.2))
    d_eff = max(0.0, d + bank_wiggle)

    # Along the stone quay wall on the West bank (Z in [-18..+12], side > 0):
    if side > 0.0 and -18.5 <= z <= 12.5:
        quay_w = smoothstep(-18.5, -16.8, z) * (1.0 - smoothstep(10.8, 12.5, z))
    else:
        quay_w = 0.0

    # Natural sculpted river cross-section
    if d_eff <= 6.2:
        bed_ripple = 0.10 * math.sin(x * 0.14) * math.cos(z * 0.13)
        y_nat = RIVER_BED_Y + bed_ripple
    elif d_eff < 9.5:
        t = smoothstep(6.2, 9.5, d_eff)
        y_nat = RIVER_BED_Y + (-2.40 - RIVER_BED_Y) * t
    elif d_eff <= 16.0:
        t = smootherstep(9.5, 16.0, d_eff)
        y_nat = -2.40 + (terrace_h - (-2.40)) * t
    else:
        y_nat = terrace_h

    if quay_w > 0.0:
        if d <= 8.8:
            y_quay = RIVER_BED_Y + 0.15
        elif d <= 10.6:
            t = smoothstep(8.8, 10.6, d)
            y_quay = (RIVER_BED_Y + 0.15) + (TERRACE_Y - (RIVER_BED_Y + 0.15)) * t
        else:
            y_quay = terrace_h
        y = y_nat * (1.0 - quay_w) + y_quay * quay_w
    else:
        y = y_nat

    # Flatten a subtle roadbed cradle along East countryside Fosse Way so the cobbled road sits cleanly
    if 66.5 <= x <= 149.0:
        rz, _ = fosse_east_z_at_x(min(x, 148.0))
        dz_r = abs(z - rz)
        if dz_r < 6.5:
            d_rc, _, _, _, _, _, _ = query_river_distance(x, rz)
            if d_rc > 14.5:
                y_rc = TERRACE_Y + _raw_hill_height(x, rz, d_rc)
                w_road = 1.0 - smoothstep(3.4, 6.5, dz_r)
                y = y * (1.0 - w_road) + y_rc * w_road

    return y, d


# ==============================================================================
# BMesh Construction Primitives (exact Three.js Y-up coordinates)
# ==============================================================================

def merge_bm(dst: bmesh.types.BMesh, src: bmesh.types.BMesh, mat_idx: int):
    bmesh.ops.remove_doubles(src, verts=list(src.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(src, faces=list(src.faces))
    src.verts.ensure_lookup_table()
    src.verts.index_update()
    vmap = [dst.verts.new(v.co) for v in src.verts]
    for f in src.faces:
        try:
            nf = dst.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mat_idx
        except ValueError:
            pass
    src.free()


def add_tj_box(dst, x0, x1, y0, y1, z0, z1, mat_idx=MAT_LIMESTONE, bevel=0.0):
    ax0, ax1 = min(x0, x1), max(x0, x1)
    ay0, ay1 = min(y0, y1), max(y0, y1)
    az0, az1 = min(z0, z1), max(z0, z1)
    sx, sy, sz = ax1 - ax0, ay1 - ay0, az1 - az0
    if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
        return
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sz, sy), verts=list(bm.verts))
    if bevel > 0.0:
        b = min(bevel, min(sx, sy, sz) * 0.35)
        if b > 1e-4:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=1, affect="EDGES", clamp_overlap=True)
    center_b = Vector((0.5 * (ax0 + ax1), -0.5 * (az0 + az1), 0.5 * (ay0 + ay1)))
    bmesh.ops.translate(bm, vec=center_b, verts=list(bm.verts))
    merge_bm(dst, bm, mat_idx)


def add_tj_quad_prism(dst, pts_xz, y0, y1, mat_idx=MAT_LIMESTONE):
    """Extrudes a 2D polygon in Three.js XZ plane vertically from y0 to y1."""
    if len(pts_xz) < 3 or abs(y1 - y0) < 1e-4:
        return
    ay0, ay1 = min(y0, y1), max(y0, y1)
    pts_b = [(x, -z) for (x, z) in pts_xz]
    area = sum(
        pts_b[i][0] * pts_b[(i + 1) % len(pts_b)][1] - pts_b[(i + 1) % len(pts_b)][0] * pts_b[i][1]
        for i in range(len(pts_b))
    )
    if area < 0:
        pts_b = list(reversed(pts_b))
    bm = bmesh.new()
    vb = [bm.verts.new((px, py, ay0)) for (px, py) in pts_b]
    vt = [bm.verts.new((px, py, ay1)) for (px, py) in pts_b]
    n = len(pts_b)
    try:
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
    except ValueError:
        pass
    for i in range(n):
        ni = (i + 1) % n
        try:
            bm.faces.new((vb[i], vb[ni], vt[ni], vt[i]))
        except ValueError:
            pass
    merge_bm(dst, bm, mat_idx)


def add_tj_cyl(dst, cx, y0, y1, cz, r_bot, r_top, segs=14, mat_idx=MAT_LIMESTONE):
    ay0, ay1 = min(y0, y1), max(y0, y1)
    h = ay1 - ay0
    if h < 1e-4:
        return
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=h
    )
    bmesh.ops.translate(bm, vec=tj(cx, 0.5 * (ay0 + ay1), cz), verts=list(bm.verts))
    merge_bm(dst, bm, mat_idx)


def add_tj_sloped_roof_z(dst, x0, x1, z0, z1, y_z0, y_z1, thickness=0.24, mat_idx=MAT_ROOF_TILE):
    bm = bmesh.new()
    v00 = bm.verts.new(tj(x0, y_z0, z0))
    v10 = bm.verts.new(tj(x1, y_z0, z0))
    v11 = bm.verts.new(tj(x1, y_z1, z1))
    v01 = bm.verts.new(tj(x0, y_z1, z1))
    b00 = bm.verts.new(tj(x0, y_z0 - thickness, z0))
    b10 = bm.verts.new(tj(x1, y_z0 - thickness, z0))
    b11 = bm.verts.new(tj(x1, y_z1 - thickness, z1))
    b01 = bm.verts.new(tj(x0, y_z1 - thickness, z1))
    for q in [
        (v00, v01, v11, v10),
        (b00, b10, b11, b01),
        (v00, v10, b10, b00),
        (v11, v01, b01, b11),
        (v01, v00, b00, b01),
        (v10, v11, b11, b10),
    ]:
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def add_tj_sloped_roof_x(dst, x0, x1, z0, z1, y_x0, y_x1, thickness=0.24, mat_idx=MAT_ROOF_TILE):
    bm = bmesh.new()
    v00 = bm.verts.new(tj(x0, y_x0, z0))
    v10 = bm.verts.new(tj(x1, y_x1, z0))
    v11 = bm.verts.new(tj(x1, y_x1, z1))
    v01 = bm.verts.new(tj(x0, y_x0, z1))
    b00 = bm.verts.new(tj(x0, y_x0 - thickness, z0))
    b10 = bm.verts.new(tj(x1, y_x1 - thickness, z0))
    b11 = bm.verts.new(tj(x1, y_x1 - thickness, z1))
    b01 = bm.verts.new(tj(x0, y_x0 - thickness, z1))
    for q in [
        (v00, v01, v11, v10),
        (b00, b10, b11, b01),
        (v00, v10, b10, b00),
        (v11, v01, b01, b11),
        (v01, v00, b00, b01),
        (v10, v11, b11, b10),
    ]:
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def add_tj_roman_column(dst, cx, y_base, cz, height, r_bot=0.28, r_top=0.23, mat_idx=MAT_LIMESTONE):
    """Lightweight classical Roman column for perimeter town colonnades."""
    pw = r_bot * 1.42
    add_tj_box(dst, cx - pw, cx + pw, y_base, y_base + 0.22, cz - pw, cz + pw, MAT_WEATHERED)
    add_tj_cyl(dst, cx, y_base + 0.22, y_base + 0.36, cz, r_bot * 1.24, r_bot * 1.04, 10, MAT_WEATHERED)
    add_tj_cyl(dst, cx, y_base + 0.36, y_base + height - 0.42, cz, r_bot, r_top, 12, mat_idx)
    add_tj_cyl(dst, cx, y_base + height - 0.42, y_base + height - 0.16, cz, r_top, r_top * 1.38, 10, MAT_FRIEZE)
    aw = r_top * 1.48
    add_tj_box(dst, cx - aw, cx + aw, y_base + height - 0.16, y_base + height, cz - aw, cz + aw, MAT_FRIEZE)


def add_tj_arch_bay(dst, cx, cz, axis, span_clear, thickness, spring_y, top_y, segs=10,
                    mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_WEATHERED):
    """Semicircular Roman arched spandrel & projecting archivolt along 'x' or 'z'."""
    r = span_clear * 0.5
    half_t = thickness * 0.5
    v_th = 0.22

    bm_s = bmesh.new()
    bm_v = bmesh.new()

    def pt_3d(along, y, perp):
        if axis == "x":
            return tj(cx + along, y, cz + perp)
        else:
            return tj(cx + perp, y, cz + along)

    for i in range(segs):
        a0 = math.pi * (i / segs)
        a1 = math.pi * ((i + 1) / segs)
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        x0, x1 = -r * c0, -r * c1
        yi0, yi1 = spring_y + r * s0, spring_y + r * s1
        xo0, xo1 = -(r + v_th) * c0, -(r + v_th) * c1
        yo0, yo1 = spring_y + (r + v_th) * s0, spring_y + (r + v_th) * s1

        # Voussoir block slightly proud of spandrel
        vp = half_t + 0.04
        f0 = bm_v.verts.new(pt_3d(x0, yi0, -vp))
        f1 = bm_v.verts.new(pt_3d(x1, yi1, -vp))
        f2 = bm_v.verts.new(pt_3d(xo1, yo1, -vp))
        f3 = bm_v.verts.new(pt_3d(xo0, yo0, -vp))
        b0 = bm_v.verts.new(pt_3d(x0, yi0, +vp))
        b1 = bm_v.verts.new(pt_3d(x1, yi1, +vp))
        b2 = bm_v.verts.new(pt_3d(xo1, yo1, +vp))
        b3 = bm_v.verts.new(pt_3d(xo0, yo0, +vp))
        for q in [(f0, f1, f2, f3), (b1, b0, b3, b2), (f0, b0, b1, f1), (f3, f2, b2, b3)]:
            try:
                bm_v.faces.new(q)
            except ValueError:
                pass

        # Spandrel fill from extrados up to top_y
        sx0 = clamp(xo0, -r - 0.02, r + 0.02)
        sx1 = clamp(xo1, -r - 0.02, r + 0.02)
        sy0 = min(yo0, top_y - 0.02)
        sy1 = min(yo1, top_y - 0.02)
        sf0 = bm_s.verts.new(pt_3d(sx0, sy0, -half_t))
        sf1 = bm_s.verts.new(pt_3d(sx1, sy1, -half_t))
        sf2 = bm_s.verts.new(pt_3d(sx1, top_y, -half_t))
        sf3 = bm_s.verts.new(pt_3d(sx0, top_y, -half_t))
        sb0 = bm_s.verts.new(pt_3d(sx0, sy0, +half_t))
        sb1 = bm_s.verts.new(pt_3d(sx1, sy1, +half_t))
        sb2 = bm_s.verts.new(pt_3d(sx1, top_y, +half_t))
        sb3 = bm_s.verts.new(pt_3d(sx0, top_y, +half_t))
        for q in [(sf0, sf1, sf2, sf3), (sb1, sb0, sb3, sb2), (sf3, sf2, sb2, sb3)]:
            try:
                bm_s.faces.new(q)
            except ValueError:
                pass

    merge_bm(dst, bm_v, mat_voussoir)
    merge_bm(dst, bm_s, mat_spandrel)


# ==============================================================================
# PART 1: SMOOTH SCULPTED SOMERSET / COTSWOLD VALLEY TERRAIN GRID (96x96)
# ==============================================================================

def _build_graded_axis(min_v, max_v, inner_lo, inner_hi, anchors, target_count=96):
    """
    Constructs a smooth ~96-interval monotonic coordinate axis from min_v to max_v,
    finer in the central Aquae Sulis + River Avon zone and aligned exactly to building cutout edges
    so there are ZERO gaps and ZERO jagged cutout seams!
    """
    coords = []
    # Outer negative wing: smoothly stretched from ~7.0m down to ~3.0m
    cur = min_v
    while cur < inner_lo - 1.5:
        t = (cur - min_v) / max(1e-6, inner_lo - min_v)
        step = 7.0 * (1.0 - t) + 3.0 * t
        coords.append(cur)
        cur += step
    # Central architectural & river valley zone: ~2.65m spacing (crisp riverbanks & exact anchors)
    cur = inner_lo
    while cur <= inner_hi:
        coords.append(cur)
        cur += 2.65
    # Outer positive wing: smoothly stretched from ~3.0m up to ~7.0m
    cur = inner_hi + 3.0
    while cur < max_v - 2.0:
        t = (cur - inner_hi) / max(1e-6, max_v - inner_hi)
        step = 3.0 * (1.0 - t) + 7.0 * t
        coords.append(cur)
        cur += step
    coords.append(max_v)

    # Insert exact architectural cutout boundary anchors and clean near-duplicates
    merged = sorted(set(coords))
    for a in anchors:
        # Remove any non-anchor point within 0.85m of this anchor
        merged = [v for v in merged if (abs(v - a) >= 0.85 or any(abs(v - b) < 1e-4 for b in anchors))]
        if not any(abs(v - a) < 1e-4 for v in merged):
            merged.append(a)
    merged.sort()
    return merged


def is_inside_building_cutout(cx: float, cz: float) -> bool:
    """
    Exact Aquae Sulis building footprint cutouts:
    Deletes terrain strictly inside building footprints where sunken pools & floor slabs sit,
    while keeping exterior terrace grass flush up to EVERY wall, curved exedra, Laconicum, and apse
    (ZERO horizon cracks, ZERO pool clipping!).
    """
    # 1. Great Bath Basilica Hall (floor X[-14.4..14.4], Z[-9.0..9.0]; basin [-10.3..10.3, -5.2..5.2])
    if -14.1 <= cx <= 14.1 and -8.8 <= cz <= 8.8:
        return True
    # Great Bath North-West connector corridor to Sacred Spring (floor X[-14.2..-10.35], Z[-12.2..-8.8])
    if -13.9 <= cx <= -10.5 and -12.1 <= cz <= -8.8:
        return True
    # Great Bath North & South Central Rectangular Exedrae (floor X[-2.85..2.85], Z[-11.2..-8.8] & [8.8..11.2])
    if -2.75 <= cx <= 2.75 and (-11.05 <= cz <= -8.8 or 8.8 <= cz <= 11.05):
        return True

    # 2. Sacred Spring Enclosure (floor & basin X[-17.8..-5.0], Z[-24.0..-12.0])
    if -17.5 <= cx <= -5.2 and -23.8 <= cz <= -12.2:
        return True

    # 3. Temple Precinct Courtyard (floor X[-24.5..8.5], Z[-40.0..-23.7]; tucked inside outer walls)
    if -23.9 <= cx <= 7.9 and -39.5 <= cz <= -24.1:
        return True

    # 4. West Baths: Circular Bath, West Caldarium & South Apse sunken pool
    # (Note: Domed Laconicum floor sits at Y=-0.35..0.0 with no sunken pool, so solid grass at -0.36 sits cleanly beneath it!)
    if -24.2 <= cx <= -14.0 and -5.6 <= cz <= 5.6:
        return True
    if -35.5 <= cx <= -24.2 and -6.15 <= cz <= 6.15:
        return True
    # Caldarium South Apse sunken hot-plunge pool (center (-29.0, 6.2), R_in=2.60, R_out=3.02)
    if cz >= 6.15 and math.hypot(cx + 29.0, cz - 6.2) <= 2.65:
        return True

    # 5. East Baths (Lucas Bath Hall, floor X[13.9..27.8], Z[-6.8..6.8])
    if 14.0 <= cx <= 27.55 and -6.6 <= cz <= 6.6:
        return True

    return False


def build_somerset_terrain(dst: bmesh.types.BMesh):
    x_anchors = [-35.5, -31.6, -29.0, -26.4, -24.2, -17.5, -14.1, -10.5, -5.2, -2.75, 2.75, 7.9, 14.0, 27.55]
    z_anchors = [-39.5, -24.1, -12.2, -11.05, -8.8, -6.6, -6.15, -5.6, 5.6, 6.15, 6.6, 7.6, 8.95, 11.05]

    xs = _build_graded_axis(-165.0, 165.0, -48.0, 72.0, x_anchors)
    zs = _build_graded_axis(-165.0, 165.0, -48.0, 64.0, z_anchors)
    nx, nz = len(xs), len(zs)

    bm = bmesh.new()
    grid_v = [[None] * nz for _ in range(nx)]
    grid_d = [[0.0] * nz for _ in range(nx)]
    grid_xz = [[(0.0, 0.0)] * nz for _ in range(nx)]

    # Smooth riverbank contour target (where wet pebbles/mud transition to lush Somerset meadow)
    BANK_CONTOUR_D = 12.6

    for ix, x in enumerate(xs):
        dx_local = min(
            xs[ix] - xs[ix - 1] if ix > 0 else 99.0,
            xs[ix + 1] - xs[ix] if ix < nx - 1 else 99.0,
        )
        for iz, z in enumerate(zs):
            dz_local = min(
                zs[iz] - zs[iz - 1] if iz > 0 else 99.0,
                zs[iz + 1] - zs[iz] if iz < nz - 1 else 99.0,
            )
            vx, vz = x, z
            # Gasket-snap vertices hugging Caldarium South Apse curved wall right into mid-wall radius R=2.82m
            # (strictly inside the 2.60..3.02m stone wall thickness -> ZERO pool clip AND ZERO exterior gap!)
            if vz > 6.18 and -32.2 <= vx <= -25.8 and vz <= 9.2:
                r_ap = math.hypot(vx + 29.0, vz - 6.2)
                if 1.90 <= r_ap < 2.82:
                    s_ap = 2.82 / max(1e-4, r_ap)
                    vx = -29.0 + (vx + 29.0) * s_ap
                    vz = 6.2 + (vz - 6.2) * s_ap
            # Gently relax vertices near the River Avon bank contour (strictly outside buildings, bridge, quay & border)
            if 0 < ix < nx - 1 and 0 < iz < nz - 1:
                d0, side0, _, _, tx0, tz0, _ = query_river_distance(vx, vz)
                clear_of_structures = (vx > 34.0 or vz > 15.0 or vz < -43.0 or vx < -46.0)
                clear_of_bridge = abs(vz + 32.0) > 8.5
                clear_of_quay = not (side0 > 0.0 and -19.5 <= vz <= 13.5)
                if clear_of_structures and clear_of_bridge and clear_of_quay and abs(d0 - BANK_CONTOUR_D) < 1.65:
                    # Unit normal pointing AWAY from river centerline
                    sign_out = 1.0 if side0 >= 0.0 else -1.0
                    out_x = (-tz0) * sign_out
                    out_z = tx0 * sign_out
                    cell_lim = 0.36 * min(dx_local, dz_local)
                    shift = clamp((BANK_CONTOUR_D - d0) * 0.85, -cell_lim, cell_lim)
                    vx += out_x * shift
                    vz += out_z * shift

            y, d = terrain_height_and_river(vx, vz)
            grid_v[ix][iz] = bm.verts.new(tj(vx, y, vz))
            grid_d[ix][iz] = d
            grid_xz[ix][iz] = (vx, vz)

    kept_quads = 0
    cut_quads = 0
    for ix in range(nx - 1):
        x0, x1 = xs[ix], xs[ix + 1]
        cx = 0.5 * (x0 + x1)
        for iz in range(nz - 1):
            z0, z1 = zs[iz], zs[iz + 1]
            cz = 0.5 * (z0 + z1)

            v00 = grid_v[ix][iz]
            v10 = grid_v[ix + 1][iz]
            v11 = grid_v[ix + 1][iz + 1]
            v01 = grid_v[ix][iz + 1]

            # Special curved-wall diagonal split for Caldarium South Apse (center -29.0, 6.2, R_in=2.60, R_out=3.02):
            # keeps outer corner grass triangles (r >= 2.82) while cutting inner pool triangles -> ZERO gap & ZERO clip!
            if cz >= 6.15 and -32.0 <= cx <= -26.0 and cz <= 9.2:
                pts_q = [grid_xz[ix][iz], grid_xz[ix][iz + 1], grid_xz[ix + 1][iz + 1], grid_xz[ix + 1][iz]]
                r_q = [math.hypot(px + 29.0, pz - 6.2) for (px, pz) in pts_q]
                in_ap = [r < 2.75 for r in r_q]
                if all(in_ap):
                    cut_quads += 1
                    continue
                if any(in_ap):
                    # Split along diagonal connecting the two non-pool or mid-wall corners
                    if in_ap[0] or in_ap[2]:
                        cand = [((v00, v01, v10), (r_q[0] + r_q[1] + r_q[3]) / 3.0, in_ap[0] or in_ap[1] or in_ap[3]),
                                ((v01, v11, v10), (r_q[1] + r_q[2] + r_q[3]) / 3.0, in_ap[1] or in_ap[2] or in_ap[3])]
                    else:
                        cand = [((v00, v01, v11), (r_q[0] + r_q[1] + r_q[2]) / 3.0, in_ap[0] or in_ap[1] or in_ap[2]),
                                ((v00, v11, v10), (r_q[0] + r_q[2] + r_q[3]) / 3.0, in_ap[0] or in_ap[2] or in_ap[3])]
                    for tv, r_avg, has_in in cand:
                        if not has_in and r_avg >= 2.75:
                            try:
                                f = bm.faces.new(tv)
                                f.material_index = MAT_GRASS
                            except ValueError:
                                pass
                    cut_quads += 1
                    continue

            if is_inside_building_cutout(cx, cz):
                cut_quads += 1
                continue

            d00, d10, d11, d01 = grid_d[ix][iz], grid_d[ix + 1][iz], grid_d[ix + 1][iz + 1], grid_d[ix][iz + 1]

            # Diagonal split along contour for quads straddling BANK_CONTOUR_D -> razor-smooth curved shoreline!
            in_flags = [d00 < BANK_CONTOUR_D, d01 < BANK_CONTOUR_D, d11 < BANK_CONTOUR_D, d10 < BANK_CONTOUR_D]
            n_in = sum(in_flags)
            if n_in == 0 or n_in == 4:
                try:
                    f = bm.faces.new((v00, v01, v11, v10))
                    f.material_index = MAT_RIVERBANK if n_in == 4 else MAT_GRASS
                    kept_quads += 1
                except ValueError:
                    pass
            else:
                # Split quad cleanly along whichever diagonal best separates riverbank vs grass
                if (in_flags[0] == in_flags[2]) and (in_flags[1] != in_flags[3]):
                    tris_def = [((v00, v01, v11), (d00 + d01 + d11) / 3.0), ((v00, v11, v10), (d00 + d11 + d10) / 3.0)]
                else:
                    tris_def = [((v00, v01, v10), (d00 + d01 + d10) / 3.0), ((v01, v11, v10), (d01 + d11 + d10) / 3.0)]
                for tv, dm in tris_def:
                    try:
                        f = bm.faces.new(tv)
                        f.material_index = MAT_RIVERBANK if dm < BANK_CONTOUR_D else MAT_GRASS
                    except ValueError:
                        pass
                kept_quads += 1

    # Delete orphaned vertices inside cutouts
    orphans = [v for v in bm.verts if len(v.link_faces) == 0]
    if orphans:
        bmesh.ops.delete(bm, geom=orphans, context="VERTS")

    # Copy into dst preserving per-face material indices
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    vmap = [dst.verts.new(v.co) for v in bm.verts]
    for f in bm.faces:
        try:
            nf = dst.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = f.material_index
        except ValueError:
            pass
    bm.free()
    print(f"[TERRAIN] Grid {nx-1}x{nz-1} | kept {kept_quads} quads ({kept_quads*2} tris) | cut {cut_quads} building quads")


# ==============================================================================
# PART 2: MONUMENTAL 3-ARCH ROMAN LIMESTONE BRIDGE (Z = -32.0, X = 39.0..67.0)
# ==============================================================================

BRIDGE_Z = -32.0
BRIDGE_X0 = 39.0
BRIDGE_X1 = 67.0
BRIDGE_MID_X = 53.0


def bridge_deck_y(x: float) -> float:
    """Gently arched Roman bridge carriageway profile from -0.02 at abutments to +1.45 at crown."""
    u = clamp((x - BRIDGE_MID_X) / 14.0, -1.0, 1.0)
    return -0.02 + 1.47 * (1.0 - u * u)


def build_roman_bridge(dst: bmesh.types.BMesh):
    zc = BRIDGE_Z
    road_half = 3.10       # 6.2m cobbled carriageway
    parapet_t = 0.48       # solid Bath-stone parapet walls
    bridge_half = road_half + parapet_t  # 3.58m -> total width 7.16m
    z_n, z_s = zc - bridge_half, zc + bridge_half

    # 3 graceful semicircular arches: (center_x, clear_radius, spring_y)
    arches = [
        (43.3, 3.40, -3.05),  # West arch: X[39.9..46.7], crown Y=+0.35
        (53.0, 3.90, -2.95),  # Main center arch: X[49.1..56.9], crown Y=+0.95
        (62.7, 3.40, -3.05),  # East arch: X[59.3..66.1], crown Y=+0.35
    ]

    # Helper for sloped-top bridge pier/abutment masonry (zero coplanar overlap with arch spandrels!)
    def add_sloped_pier_block(x0, x1, y_bot, mat_idx=MAT_LIMESTONE):
        yt0 = bridge_deck_y(x0) - 0.04
        yt1 = bridge_deck_y(x1) - 0.04
        bm_p = bmesh.new()
        v = [
            bm_p.verts.new(tj(x0, y_bot, z_n)),
            bm_p.verts.new(tj(x1, y_bot, z_n)),
            bm_p.verts.new(tj(x1, y_bot, z_s)),
            bm_p.verts.new(tj(x0, y_bot, z_s)),
            bm_p.verts.new(tj(x0, yt0, z_n)),
            bm_p.verts.new(tj(x1, yt1, z_n)),
            bm_p.verts.new(tj(x1, yt1, z_s)),
            bm_p.verts.new(tj(x0, yt0, z_s)),
        ]
        for q in [
            (v[4], v[7], v[6], v[5]), (v[0], v[1], v[2], v[3]),
            (v[0], v[4], v[5], v[1]), (v[2], v[6], v[7], v[3]),
            (v[0], v[3], v[7], v[4]), (v[1], v[5], v[6], v[2]),
        ]:
            bm_p.faces.new(q)
        merge_bm(dst, bm_p, mat_idx)

    # 1. Deep-founded Masonry Abutments (West X=36.8..39.9, East X=66.1..69.2) + Splayed Bank Wing Walls
    add_tj_box(dst, 36.8, 39.9, -4.55, -2.35, z_n - 0.15, z_s + 0.15, MAT_WEATHERED)
    add_sloped_pier_block(36.8, 39.9, -2.35, MAT_LIMESTONE)
    add_tj_box(dst, 66.1, 69.2, -4.55, -2.35, z_n - 0.15, z_s + 0.15, MAT_WEATHERED)
    add_sloped_pier_block(66.1, 69.2, -2.35, MAT_LIMESTONE)

    # Splayed wing walls retaining the earthen riverbanks at all 4 corners
    for sign_z in (-1.0, 1.0):
        w_pts = [
            (39.4, zc + sign_z * (bridge_half - 0.10)),
            (39.4, zc + sign_z * (bridge_half + 0.55)),
            (35.4, zc + sign_z * (bridge_half + 1.95)),
            (35.4, zc + sign_z * (bridge_half + 1.25)),
        ]
        add_tj_quad_prism(dst, w_pts, -3.40, 0.72, MAT_LIMESTONE)
        add_tj_quad_prism(dst, w_pts, 0.72, 0.88, MAT_WEATHERED)
        e_pts = [
            (66.6, zc + sign_z * (bridge_half - 0.10)),
            (66.6, zc + sign_z * (bridge_half + 0.55)),
            (70.6, zc + sign_z * (bridge_half + 1.95)),
            (70.6, zc + sign_z * (bridge_half + 1.25)),
        ]
        add_tj_quad_prism(dst, e_pts, -3.40, 0.72, MAT_LIMESTONE)
        add_tj_quad_prism(dst, e_pts, 0.72, 0.88, MAT_WEATHERED)

    # 2. Two Heavy River Piers (X[46.7..49.1] and X[56.9..59.3]) with Tapered Triangular Cutwaters!
    for px0, px1 in [(46.70, 49.10), (56.90, 59.30)]:
        px = 0.5 * (px0 + px1)
        pw = 0.5 * (px1 - px0)  # 1.20m exact flush with arch springings!
        add_tj_box(dst, px0 - 0.24, px1 + 0.24, -4.65, -2.35, z_n - 0.25, z_s + 0.25, MAT_WEATHERED)
        add_sloped_pier_block(px0, px1, -2.35, MAT_LIMESTONE)
        add_tj_box(dst, px0 - 0.14, px1 + 0.14, -3.10, -2.84, z_n - 0.10, z_s + 0.10, MAT_WEATHERED)

        y_pil_top = bridge_deck_y(px) - 0.04
        for sign_z in (-1.0, 1.0):
            base_z = zc + sign_z * bridge_half
            tip_z_plinth = zc + sign_z * (bridge_half + 2.55)
            tip_z_body = zc + sign_z * (bridge_half + 2.15)
            add_tj_quad_prism(
                dst,
                [(px - pw - 0.18, base_z), (px + pw + 0.18, base_z), (px, tip_z_plinth)],
                -4.65, -2.10, MAT_WEATHERED,
            )
            add_tj_quad_prism(
                dst,
                [(px - pw, base_z), (px + pw, base_z), (px, tip_z_body)],
                -2.10, -0.35, MAT_LIMESTONE,
            )
            bm_cap = bmesh.new()
            v0 = bm_cap.verts.new(tj(px - pw - 0.08, -0.35, base_z))
            v1 = bm_cap.verts.new(tj(px + pw + 0.08, -0.35, base_z))
            v2 = bm_cap.verts.new(tj(px, -0.35, tip_z_body + sign_z * 0.10))
            vt = bm_cap.verts.new(tj(px, 0.58, base_z + sign_z * 0.15))
            bm_cap.faces.new((v0, v1, v2))
            bm_cap.faces.new((v0, v2, vt))
            bm_cap.faces.new((v2, v1, vt))
            bm_cap.faces.new((v1, v0, vt))
            merge_bm(dst, bm_cap, MAT_WEATHERED)

            # Vertical engaged pilaster rising cleanly from cutwater hood to stringcourse
            add_tj_box(
                dst, px - 0.50, px + 0.50, -0.25, y_pil_top,
                base_z if sign_z > 0 else base_z - 0.22,
                base_z + 0.22 if sign_z > 0 else base_z,
                MAT_LIMESTONE,
            )

    # 3. Three Full-Width 3D Semicircular Barrel-Vault Arches, Watertight Spandrels, Archivolts & Keystones!
    segs = 14
    for ax, r, sy in arches:
        v_th = 0.50
        bm_soffit = bmesh.new()
        bm_spandrel = bmesh.new()
        bm_archivolt = bmesh.new()

        for i in range(segs):
            a0 = math.pi * (i / segs)
            a1 = math.pi * ((i + 1) / segs)
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)

            x0, x1 = ax - r * c0, ax - r * c1
            yi0, yi1 = sy + r * s0, sy + r * s1
            xo0, xo1 = ax - (r + v_th) * c0, ax - (r + v_th) * c1
            yo0, yo1 = sy + (r + v_th) * s0, sy + (r + v_th) * s1

            # Barrel vault intrados spanning exact clear opening z_n..z_s
            n0 = bm_soffit.verts.new(tj(x0, yi0, z_n))
            n1 = bm_soffit.verts.new(tj(x1, yi1, z_n))
            s_v0 = bm_soffit.verts.new(tj(x0, yi0, z_s))
            s_v1 = bm_soffit.verts.new(tj(x1, yi1, z_s))
            no0 = bm_soffit.verts.new(tj(xo0, yo0, z_n + 0.02))
            no1 = bm_soffit.verts.new(tj(xo1, yo1, z_n + 0.02))
            so0 = bm_soffit.verts.new(tj(xo0, yo0, z_s - 0.02))
            so1 = bm_soffit.verts.new(tj(xo1, yo1, z_s - 0.02))
            for q in [(n0, s_v0, s_v1, n1), (no0, no1, so1, so0)]:
                try:
                    bm_soffit.faces.new(q)
                except ValueError:
                    pass

            # Projecting stone archivolt rings on North & South facades (proud by 0.14m, zero Z-fight!)
            for sign_z, z_face in ((-1.0, z_n), (1.0, z_s)):
                z_base = z_face + sign_z * 0.01
                z_out = z_face + sign_z * 0.14
                is_key = (i == segs // 2 - 1) or (i == segs // 2)
                k_extra = 0.14 if is_key else 0.0
                z_p = z_out + sign_z * (0.06 if is_key else 0.0)
                kx0 = ax - (r + v_th + k_extra) * c0
                kx1 = ax - (r + v_th + k_extra) * c1
                ky0 = sy + (r + v_th + k_extra) * s0
                ky1 = sy + (r + v_th + k_extra) * s1

                fi0 = bm_archivolt.verts.new(tj(x0, yi0, z_base))
                fi1 = bm_archivolt.verts.new(tj(x1, yi1, z_base))
                fo0 = bm_archivolt.verts.new(tj(kx0, ky0, z_base))
                fo1 = bm_archivolt.verts.new(tj(kx1, ky1, z_base))
                pi0 = bm_archivolt.verts.new(tj(x0, yi0, z_p))
                pi1 = bm_archivolt.verts.new(tj(x1, yi1, z_p))
                po0 = bm_archivolt.verts.new(tj(kx0, ky0, z_p))
                po1 = bm_archivolt.verts.new(tj(kx1, ky1, z_p))
                for q in [
                    (pi0, pi1, po1, po0),
                    (fi0, pi0, pi1, fi1),
                    (fo0, fo1, po1, po0),
                    (fi0, fo0, po0, pi0),
                    (fi1, pi1, po1, fo1),
                ]:
                    try:
                        bm_archivolt.faces.new(q)
                    except ValueError:
                        pass

            # Watertight spandrel masonry strictly spanning exact clear span [ax - r .. ax + r] (ZERO pier overlap!)
            sx0, sx1 = x0, x1
            yd0 = bridge_deck_y(sx0) - 0.04
            yd1 = bridge_deck_y(sx1) - 0.04
            yl0 = min(yi0, yd0 - 0.06)
            yl1 = min(yi1, yd1 - 0.06)
            sn0 = bm_spandrel.verts.new(tj(sx0, yl0, z_n))
            sn1 = bm_spandrel.verts.new(tj(sx1, yl1, z_n))
            sn2 = bm_spandrel.verts.new(tj(sx1, yd1, z_n))
            sn3 = bm_spandrel.verts.new(tj(sx0, yd0, z_n))
            ss0 = bm_spandrel.verts.new(tj(sx0, yl0, z_s))
            ss1 = bm_spandrel.verts.new(tj(sx1, yl1, z_s))
            ss2 = bm_spandrel.verts.new(tj(sx1, yd1, z_s))
            ss3 = bm_spandrel.verts.new(tj(sx0, yd0, z_s))
            for q in [(sn0, sn1, sn2, sn3), (ss1, ss0, ss3, ss2), (sn3, sn2, ss2, ss3)]:
                try:
                    bm_spandrel.faces.new(q)
                except ValueError:
                    pass

        merge_bm(dst, bm_soffit, MAT_WEATHERED)
        merge_bm(dst, bm_archivolt, MAT_WEATHERED)
        merge_bm(dst, bm_spandrel, MAT_LIMESTONE)

    # 4. Arched Cobbled Carriageway, Raised Curbs, Molded Stringcourse & Parapet Walls + Coping Caps!
    deck_segs = 24
    bm_road = bmesh.new()
    bm_curb = bmesh.new()
    bm_frieze = bmesh.new()
    bm_para = bmesh.new()
    bm_cope = bmesh.new()

    def add_arched_extrusion(bm_t, xs_list, z_lo, z_hi, y_bot_fn, y_top_fn):
        for k in range(len(xs_list) - 1):
            x0, x1 = xs_list[k], xs_list[k + 1]
            yb0, yt0 = y_bot_fn(x0), y_top_fn(x0)
            yb1, yt1 = y_bot_fn(x1), y_top_fn(x1)
            v00 = bm_t.verts.new(tj(x0, yb0, z_lo))
            v10 = bm_t.verts.new(tj(x1, yb1, z_lo))
            v11 = bm_t.verts.new(tj(x1, yb1, z_hi))
            v01 = bm_t.verts.new(tj(x0, yb0, z_hi))
            t00 = bm_t.verts.new(tj(x0, yt0, z_lo))
            t10 = bm_t.verts.new(tj(x1, yt1, z_lo))
            t11 = bm_t.verts.new(tj(x1, yt1, z_hi))
            t01 = bm_t.verts.new(tj(x0, yt0, z_hi))
            for q in [
                (t00, t01, t11, t10),  # top
                (v00, v10, v11, v01),  # bottom
                (v00, t00, t10, v10),  # north
                (v11, t11, t01, v01),  # south
            ]:
                try:
                    bm_t.faces.new(q)
                except ValueError:
                    pass
            if k == 0:
                bm_t.faces.new((v01, t01, t00, v00))
            if k == len(xs_list) - 2:
                bm_t.faces.new((v10, t10, t11, v11))

    xs_deck = [BRIDGE_X0 + (BRIDGE_X1 - BRIDGE_X0) * (k / deck_segs) for k in range(deck_segs + 1)]
    # Cobblestone carriageway (cambered 6.2m wide deck)
    add_arched_extrusion(
        bm_road, xs_deck, zc - road_half, zc + road_half,
        lambda x: bridge_deck_y(x) - 0.14, lambda x: bridge_deck_y(x) + 0.02
    )
    for sign_z in (-1.0, 1.0):
        # Inner wheel-guard sidewalk curbs
        cz0 = zc + sign_z * (road_half - 0.42)
        cz1 = zc + sign_z * road_half
        add_arched_extrusion(
            bm_curb, xs_deck, min(cz0, cz1), max(cz0, cz1),
            lambda x: bridge_deck_y(x) - 0.02, lambda x: bridge_deck_y(x) + 0.16
        )
        # Projecting molded stringcourse cornice along exterior facade
        sz0 = zc + sign_z * (bridge_half - 0.10)
        sz1 = zc + sign_z * (bridge_half + 0.22)
        add_arched_extrusion(
            bm_frieze, xs_deck, min(sz0, sz1), max(sz0, sz1),
            lambda x: bridge_deck_y(x) - 0.28, lambda x: bridge_deck_y(x) + 0.04
        )
        # Solid Bath-stone parapet walls (Y = deck to deck + 0.95m)
        pz0 = zc + sign_z * road_half
        pz1 = zc + sign_z * bridge_half
        add_arched_extrusion(
            bm_para, xs_deck, min(pz0, pz1), max(pz0, pz1),
            lambda x: bridge_deck_y(x), lambda x: bridge_deck_y(x) + 0.84
        )
        # Projecting beveled coping cap crowning the parapet wall (up to deck + 0.98m)
        kz0 = zc + sign_z * (road_half - 0.06)
        kz1 = zc + sign_z * (bridge_half + 0.08)
        add_arched_extrusion(
            bm_cope, xs_deck, min(kz0, kz1), max(kz0, kz1),
            lambda x: bridge_deck_y(x) + 0.84, lambda x: bridge_deck_y(x) + 0.98
        )

    merge_bm(dst, bm_road, MAT_COBBLE)
    merge_bm(dst, bm_curb, MAT_WEATHERED)
    merge_bm(dst, bm_frieze, MAT_FRIEZE)
    merge_bm(dst, bm_para, MAT_LIMESTONE)
    merge_bm(dst, bm_cope, MAT_WEATHERED)

    # 5. Four Corner Monumental Bridge Entrance Terminal Pedestals / Bollards
    for ex in (BRIDGE_X0 - 0.35, BRIDGE_X1 + 0.35):
        ey = bridge_deck_y(ex)
        for sign_z in (-1.0, 1.0):
            pz = zc + sign_z * (road_half + 0.24)
            add_tj_box(dst, ex - 0.44, ex + 0.44, ey - 0.36, ey + 1.18, pz - 0.44, pz + 0.44, MAT_LIMESTONE, bevel=0.02)
            add_tj_box(dst, ex - 0.50, ex + 0.50, ey + 1.18, ey + 1.34, pz - 0.50, pz + 0.50, MAT_FRIEZE, bevel=0.02)
            add_tj_cyl(dst, ex, ey + 1.34, ey + 1.62, pz, 0.28, 0.08, 10, MAT_WEATHERED)


# ==============================================================================
# PART 3: FOSSE WAY ROMAN APPROACH ROAD & RIVERSIDE EMBANKMENT QUAY WALL
# ==============================================================================

def build_fosse_way_road(dst: bmesh.types.BMesh):
    zc = BRIDGE_Z
    road_half = 3.10

    # 1. West Segment: Temple Precinct East Archway (X=8.0) -> Bridge West Abutment (X=39.0)
    # Cambered cobblestone carriageway (X=7.9..39.1, Y=-0.02)
    add_tj_box(dst, 7.9, 39.1, -0.38, -0.02, zc - road_half, zc + road_half, MAT_COBBLE)
    # Subtle crown strip along center for Roman road camber
    add_tj_box(dst, 8.2, 39.0, -0.04, 0.03, zc - 1.5, zc + 1.5, MAT_COBBLE)
    # Raised Bath-stone curbstones + flagstone sidewalks + stepped turf verges on North & South
    for sign_z in (-1.0, 1.0):
        c0 = zc + sign_z * road_half
        c1 = zc + sign_z * (road_half + 0.42)
        add_tj_box(dst, 8.3, 39.0, -0.38, 0.12, min(c0, c1), max(c0, c1), MAT_WEATHERED, bevel=0.02)
        f0 = zc + sign_z * (road_half + 0.42)
        f1 = zc + sign_z * (road_half + 1.55)
        add_tj_box(dst, 8.3, 38.6, -0.38, -0.05, min(f0, f1), max(f0, f1), MAT_FLAGSTONE)
        # Outer border stone curb stepping down cleanly into the -0.36 meadow
        e0 = zc + sign_z * (road_half + 1.55)
        e1 = zc + sign_z * (road_half + 1.82)
        add_tj_box(dst, 8.3, 38.4, -0.40, -0.14, min(e0, e1), max(e0, e1), MAT_WEATHERED)

    # 2. East Countryside Segment: Bridge East Abutment (X=67.0) winding smoothly up into Somerset hills (X=148.0)!
    n_seg = 28
    xs = [67.0 + (148.0 - 67.0) * (i / n_seg) for i in range(n_seg + 1)]
    pts = []
    for x in xs:
        z, dz_dx = fosse_east_z_at_x(x)
        # Normal perpendicular to road direction (1, dz_dx) in XZ
        l = math.hypot(1.0, dz_dx)
        nx_r, nz_r = -dz_dx / l, 1.0 / l
        # Smooth transition from bridge abutment Y=-0.02 into draped terrain elevation
        y_t, _ = terrain_height_and_river(x, z)
        w_abut = 1.0 - smoothstep(67.0, 73.5, x)
        y_road = (-0.02) * w_abut + (y_t + 0.14) * (1.0 - w_abut)
        pts.append((x, y_road, z, nx_r, nz_r))

    bm_road = bmesh.new()
    bm_curb = bmesh.new()

    def build_ribbon(bm_t, off_lo, off_hi, dy_bot, dy_top):
        for i in range(len(pts) - 1):
            x0, y0, z0, nx0, nz0 = pts[i]
            x1, y1, z1, nx1, nz1 = pts[i + 1]
            # 4 corners bottom & top
            p0l_t = bm_t.verts.new(tj(x0 + nx0 * off_lo, y0 + dy_top, z0 + nz0 * off_lo))
            p0r_t = bm_t.verts.new(tj(x0 + nx0 * off_hi, y0 + dy_top, z0 + nz0 * off_hi))
            p1r_t = bm_t.verts.new(tj(x1 + nx1 * off_hi, y1 + dy_top, z1 + nz1 * off_hi))
            p1l_t = bm_t.verts.new(tj(x1 + nx1 * off_lo, y1 + dy_top, z1 + nz1 * off_lo))

            p0l_b = bm_t.verts.new(tj(x0 + nx0 * off_lo, y0 + dy_bot, z0 + nz0 * off_lo))
            p0r_b = bm_t.verts.new(tj(x0 + nx0 * off_hi, y0 + dy_bot, z0 + nz0 * off_hi))
            p1r_b = bm_t.verts.new(tj(x1 + nx1 * off_hi, y1 + dy_bot, z1 + nz1 * off_hi))
            p1l_b = bm_t.verts.new(tj(x1 + nx1 * off_lo, y1 + dy_bot, z1 + nz1 * off_lo))

            for q in [
                (p0l_t, p0r_t, p1r_t, p1l_t),  # top
                (p0l_b, p0l_t, p1l_t, p1l_b),  # north side
                (p0r_t, p0r_b, p1r_b, p1r_t),  # south side
            ]:
                try:
                    bm_t.faces.new(q)
                except ValueError:
                    pass

    build_ribbon(bm_road, -road_half, +road_half, -0.45, 0.0)
    build_ribbon(bm_curb, -road_half - 0.42, -road_half, -0.50, 0.13)
    build_ribbon(bm_curb, +road_half, +road_half + 0.42, -0.50, 0.13)
    merge_bm(dst, bm_road, MAT_COBBLE)
    merge_bm(dst, bm_curb, MAT_WEATHERED)

    # 3. Roman Limestone Milestones (Miliaria) flanking the Fosse Way!
    for mx, side_s in [(24.0, -1.0), (76.0, 1.0), (104.0, -1.0), (130.0, 1.0)]:
        mz, dz_dx = fosse_east_z_at_x(mx) if mx > 67.0 else (zc, 0.0)
        l = math.hypot(1.0, dz_dx)
        px = mx - (dz_dx / l) * side_s * (road_half + 1.95)
        pz = mz + (1.0 / l) * side_s * (road_half + 1.95)
        py, _ = terrain_height_and_river(px, pz)
        add_tj_box(dst, px - 0.36, px + 0.36, py - 0.25, py + 0.30, pz - 0.36, pz + 0.36, MAT_WEATHERED)
        add_tj_cyl(dst, px, py + 0.30, py + 1.72, pz, 0.22, 0.19, 10, MAT_LIMESTONE)
        add_tj_cyl(dst, px, py + 1.72, py + 1.88, pz, 0.20, 0.06, 10, MAT_LIMESTONE)


def build_riverside_quay_wall(dst: bmesh.types.BMesh):
    """
    Curved Roman ashlar stone retaining embankment quay wall, flagstone promenade &
    2 riverside mooring stair flights hugging the West bank of the River Avon (Z = -18..+12).
    """
    n_seg = 18
    z_start, z_end = -18.0, 12.0
    quay_offset = 10.1  # distance West of River Avon centerline (right along waterline!)
    deck_w = 3.20       # promenade deck width extending West into the bank

    quay_pts = []
    for i in range(n_seg + 1):
        z = z_start + (z_end - z_start) * (i / n_seg)
        rx, _, tx, tz, nx_w, nz_w = river_point_at_z(z)
        # Front face of quay wall (facing river East)
        fx = rx + nx_w * quay_offset
        fz = z + nz_w * quay_offset
        # Back edge of flagstone promenade deck (West inland)
        bx = rx + nx_w * (quay_offset + deck_w)
        bz = z + nz_w * (quay_offset + deck_w)
        # Front edge of stone coping overhang
        cx = rx + nx_w * (quay_offset - 0.18)
        cz = z + nz_w * (quay_offset - 0.18)
        # Inner edge of masonry wall
        wx = rx + nx_w * (quay_offset + 0.72)
        wz = z + nz_w * (quay_offset + 0.72)
        quay_pts.append((fx, fz, wx, wz, bx, bz, cx, cz, nx_w, nz_w))

    bm_low = bmesh.new()
    bm_up = bmesh.new()
    bm_deck = bmesh.new()

    def add_seg_prism(bm_t, p0_a, p0_b, p1_a, p1_b, y0, y1):
        v0 = bm_t.verts.new(tj(p0_a[0], y0, p0_a[1]))
        v1 = bm_t.verts.new(tj(p0_b[0], y0, p0_b[1]))
        v2 = bm_t.verts.new(tj(p1_b[0], y0, p1_b[1]))
        v3 = bm_t.verts.new(tj(p1_a[0], y0, p1_a[1]))
        t0 = bm_t.verts.new(tj(p0_a[0], y1, p0_a[1]))
        t1 = bm_t.verts.new(tj(p0_b[0], y1, p0_b[1]))
        t2 = bm_t.verts.new(tj(p1_b[0], y1, p1_b[1]))
        t3 = bm_t.verts.new(tj(p1_a[0], y1, p1_a[1]))
        for q in [
            (t0, t1, t2, t3),
            (v0, v3, v2, v1),
            (v0, v1, t1, t0),
            (v1, v2, t2, t1),
            (v2, v3, t3, t2),
            (v3, v0, t0, t3),
        ]:
            try:
                bm_t.faces.new(q)
            except ValueError:
                pass

    for i in range(n_seg):
        fx0, fz0, wx0, wz0, bx0, bz0, cx0, cz0, _, _ = quay_pts[i]
        fx1, fz1, wx1, wz1, bx1, bz1, cx1, cz1, _, _ = quay_pts[i + 1]
        # Deep weathered masonry underwater/waterline base (Y = -4.25..-1.45)
        add_seg_prism(bm_low, (fx0, fz0), (wx0, wz0), (fx1, fz1), (wx1, wz1), -4.25, -1.45)
        # Upper Bath limestone ashlar quay wall (Y = -1.45..-0.24)
        add_seg_prism(bm_up, (fx0, fz0), (wx0, wz0), (fx1, fz1), (wx1, wz1), -1.45, -0.24)
        # Projecting flagstone quay coping & wide lakeside promenade deck (Y = -0.38..-0.14)
        add_seg_prism(bm_deck, (cx0, cz0), (bx0, bz0), (cx1, cz1), (bx1, bz1), -0.40, -0.14)

    merge_bm(dst, bm_low, MAT_WEATHERED)
    merge_bm(dst, bm_up, MAT_LIMESTONE)
    merge_bm(dst, bm_deck, MAT_FLAGSTONE)

    # Mooring bollards along the quay rim
    for idx in (2, 5, 9, 13, 16):
        fx, fz, _, _, _, _, _, _, nx_w, nz_w = quay_pts[idx]
        bx = fx + nx_w * 0.45
        bz = fz + nz_w * 0.45
        add_tj_cyl(dst, bx, -0.16, 0.56, bz, 0.22, 0.18, 10, MAT_WEATHERED)
        add_tj_cyl(dst, bx, 0.56, 0.68, bz, 0.24, 0.16, 10, MAT_LIMESTONE)

    # Two stepped Bath-stone river mooring stair flights projecting out into the waterline (at Z=-12.5 and Z=+7.0)!
    for z_step in (-12.5, 7.0):
        rx, _, tx, tz, nx_w, nz_w = river_point_at_z(z_step)
        # Project East from quay wall face (d=10.1 down to d=8.3) as 6 broad stone landing steps
        n_steps = 6
        for s in range(n_steps):
            t = s / (n_steps - 1)
            d_out = 10.1 - 0.34 * (s + 1)
            d_in = 10.2
            sy_top = -0.22 - t * 1.85  # descends cleanly to Y = -2.07 (just above river water -2.15!)
            # Build oriented box along tangent (tx, tz) of width 2.6m
            hw = 1.30
            c_in = (rx + nx_w * d_in, z_step + nz_w * d_in)
            c_out = (rx + nx_w * d_out, z_step + nz_w * d_out)
            pts_step = [
                (c_in[0] - tx * hw, c_in[1] - tz * hw),
                (c_out[0] - tx * hw, c_out[1] - tz * hw),
                (c_out[0] + tx * hw, c_out[1] + tz * hw),
                (c_in[0] + tx * hw, c_in[1] + tz * hw),
            ]
            add_tj_quad_prism(dst, pts_step, -3.6, sy_top, MAT_WEATHERED)


# ==============================================================================
# PART 4: SURROUNDING ROMANO-BRITISH AQUAE SULIS TOWN CONTEXT BUILDINGS
# ==============================================================================

def build_ne_basilica_courtyard(dst: bmesh.types.BMesh):
    """
    North-East Precinct Colonnade & Roman Basilica / Guest Courtyard:
    Footprint strictly within X[12..34], Z[-56..-41] (clear of Temple Precinct, Fosse Way & River!).
    """
    x0, x1 = 12.0, 34.0
    z0, z1 = -56.0, -41.0

    # 1. Raised Bath-stone courtyard terrace & flagstone paving
    add_tj_box(dst, x0, x1, TERRACE_Y - 0.10, -0.04, z0, z1, MAT_WEATHERED)
    add_tj_box(dst, x0 + 0.25, x1 - 0.25, -0.04, 0.04, z0 + 0.25, z1 - 0.25, MAT_FLAGSTONE)

    # 2. North Civic Basilica / Guest Hall Wing: X[12.2..33.8], Z[-55.8..-49.4]
    bz0, bz1 = -55.8, -49.4
    bh = 6.10
    # North rear wall, West & East gable end walls
    add_tj_box(dst, 12.2, 33.8, 0.0, bh, bz0, bz0 + 0.55, MAT_LIMESTONE)
    add_tj_box(dst, 12.2, 12.75, 0.0, bh, bz0, bz1, MAT_LIMESTONE)
    add_tj_box(dst, 33.25, 33.8, 0.0, bh, bz0, bz1, MAT_LIMESTONE)
    # South courtyard facade: rhythmic 5-bay arched arcade opening into the Basilica!
    pier_xs = [12.5, 16.7, 20.9, 25.1, 29.3, 33.5]
    for px in pier_xs:
        add_tj_box(dst, px - 0.42, px + 0.42, 0.0, bh, bz1 - 0.52, bz1, MAT_LIMESTONE)
        add_tj_box(dst, px - 0.48, px + 0.48, 0.0, 0.55, bz1 - 0.58, bz1 + 0.06, MAT_WEATHERED)
    for i in range(len(pier_xs) - 1):
        mx = 0.5 * (pier_xs[i] + pier_xs[i + 1])
        add_tj_arch_bay(dst, mx, bz1 - 0.26, "x", span_clear=3.36, thickness=0.52, spring_y=3.10, top_y=bh, segs=10)
    # Carved entablature cornice around Basilica
    add_tj_box(dst, 12.0, 34.0, bh, bh + 0.55, bz0 - 0.16, bz1 + 0.16, MAT_FRIEZE)
    # Triangular limestone gable tympanums on West & East ends
    z_mid = 0.5 * (bz0 + bz1)
    ridge_y = bh + 2.55
    for gx0, gx1 in [(12.2, 12.75), (33.25, 33.8)]:
        bm_g = bmesh.new()
        v0 = bm_g.verts.new(tj(gx0, bh + 0.50, bz0))
        v1 = bm_g.verts.new(tj(gx0, bh + 0.50, bz1))
        v2 = bm_g.verts.new(tj(gx0, ridge_y, z_mid))
        u0 = bm_g.verts.new(tj(gx1, bh + 0.50, bz0))
        u1 = bm_g.verts.new(tj(gx1, bh + 0.50, bz1))
        u2 = bm_g.verts.new(tj(gx1, ridge_y, z_mid))
        for q in [(v0, v1, v2), (u1, u0, u2), (v0, u0, u2, v2), (v2, u2, u1, v1), (v1, u1, u0, v0)]:
            bm_g.faces.new(q)
        merge_bm(dst, bm_g, MAT_LIMESTONE)
    # Pitched terracotta gable roofs + ridge tile beam
    add_tj_sloped_roof_z(dst, 11.8, 34.2, bz0 - 0.45, z_mid, bh + 0.42, ridge_y + 0.18, 0.26, MAT_ROOF_TILE)
    add_tj_sloped_roof_z(dst, 11.8, 34.2, z_mid, bz1 + 0.45, ridge_y + 0.18, bh + 0.42, 0.26, MAT_ROOF_TILE)
    add_tj_box(dst, 11.75, 34.25, ridge_y + 0.05, ridge_y + 0.32, z_mid - 0.22, z_mid + 0.22, MAT_ROOF_TILE)

    # 3. West & East Colonnaded Courtyard Porticoes (Z[-49.4..-41.2])
    port_h = 4.30
    add_tj_box(dst, 12.2, 12.72, 0.0, port_h + 0.55, -49.4, -41.2, MAT_LIMESTONE)  # West outer wall
    add_tj_box(dst, 33.28, 33.8, 0.0, port_h + 0.55, -49.4, -41.2, MAT_LIMESTONE)  # East outer wall
    for cz in (-47.6, -45.2, -42.8):
        add_tj_roman_column(dst, 15.2, 0.04, cz, port_h - 0.42, 0.24, 0.20)
        add_tj_roman_column(dst, 30.8, 0.04, cz, port_h - 0.42, 0.24, 0.20)
    add_tj_box(dst, 14.9, 15.5, port_h - 0.42, port_h + 0.12, -49.4, -41.4, MAT_FRIEZE)
    add_tj_box(dst, 30.5, 31.1, port_h - 0.42, port_h + 0.12, -49.4, -41.4, MAT_FRIEZE)
    add_tj_sloped_roof_x(dst, 12.0, 15.8, -49.4, -41.0, port_h + 1.05, port_h + 0.05, 0.24, MAT_ROOF_TILE)
    add_tj_sloped_roof_x(dst, 30.2, 34.0, -49.4, -41.0, port_h + 0.05, port_h + 1.05, 0.24, MAT_ROOF_TILE)

    # 4. South Precinct Enclosure Screen Wall & Monumental Arched Gateway facing Fosse Way (Z = -41.2)
    add_tj_box(dst, 12.2, 21.1, 0.0, 3.80, -41.65, -41.15, MAT_LIMESTONE)
    add_tj_box(dst, 24.9, 33.8, 0.0, 3.80, -41.65, -41.15, MAT_LIMESTONE)
    add_tj_box(dst, 12.1, 21.2, 3.80, 4.02, -41.75, -41.05, MAT_WEATHERED)
    add_tj_box(dst, 24.8, 33.9, 3.80, 4.02, -41.75, -41.05, MAT_WEATHERED)
    # Central entrance archway (X = 23.0, clear span 3.8m)
    add_tj_box(dst, 20.6, 21.2, 0.0, 4.95, -41.80, -41.00, MAT_LIMESTONE)
    add_tj_box(dst, 24.8, 25.4, 0.0, 4.95, -41.80, -41.00, MAT_LIMESTONE)
    add_tj_arch_bay(dst, 23.0, -41.40, "x", span_clear=3.60, thickness=0.68, spring_y=2.95, top_y=4.95, segs=10)
    add_tj_box(dst, 20.4, 25.6, 4.95, 5.42, -41.90, -40.90, MAT_FRIEZE)
    # Flagstone connector apron leading South to the Fosse Way sidewalk
    add_tj_box(dst, 20.8, 25.2, -0.38, -0.04, -41.15, -36.8, MAT_FLAGSTONE)

    # 5. Central Courtyard Stone Fountain Plinth
    add_tj_cyl(dst, 23.0, 0.04, 0.58, -45.4, 1.45, 1.35, 12, MAT_WEATHERED)
    add_tj_cyl(dst, 23.0, 0.58, 1.45, -45.4, 0.42, 0.34, 10, MAT_LIMESTONE)
    add_tj_cyl(dst, 23.0, 1.45, 1.72, -45.4, 0.85, 0.92, 12, MAT_FRIEZE)


def build_se_mansio_thermal_garden(dst: bmesh.types.BMesh):
    """
    South-East Thermal Garden & Roman Mansio Guest Villa:
    Footprint strictly within X[14..34], Z[-23..-12], overlooking the River Avon!
    """
    x0, x1 = 14.0, 34.0
    z0, z1 = -23.0, -12.0

    # 1. Stepped Bath-stone garden terrace podium + low dwarf perimeter garden walls
    add_tj_box(dst, x0, x1, TERRACE_Y - 0.08, -0.02, z0, z1, MAT_WEATHERED)
    add_tj_box(dst, x0 + 0.25, x1 - 0.25, -0.02, 0.08, z0 + 0.25, z1 - 0.25, MAT_FLAGSTONE)

    # Low Bath-stone dwarf walls enclosing the garden courtyard on South, East & North-East
    wall_y1 = 0.92
    add_tj_box(dst, 14.2, 33.8, 0.06, wall_y1, z1 - 0.45, z1 - 0.12, MAT_LIMESTONE)  # South garden wall
    add_tj_box(dst, 24.4, 33.8, 0.06, wall_y1, z0 + 0.12, z0 + 0.45, MAT_LIMESTONE)  # North-East garden wall
    # East riverside wall with central 3.4m opening + stone steps descending toward the River Avon quay!
    add_tj_box(dst, x1 - 0.45, x1 - 0.12, 0.06, wall_y1, z0 + 0.12, -19.2, MAT_LIMESTONE)
    add_tj_box(dst, x1 - 0.45, x1 - 0.12, 0.06, wall_y1, -15.8, z1 - 0.12, MAT_LIMESTONE)
    # Beveled coping stone along dwarf walls
    add_tj_box(dst, 14.1, 33.9, wall_y1, wall_y1 + 0.12, z1 - 0.52, z1 - 0.06, MAT_WEATHERED)
    add_tj_box(dst, 24.3, 33.9, wall_y1, wall_y1 + 0.12, z0 + 0.06, z0 + 0.52, MAT_WEATHERED)
    add_tj_box(dst, x1 - 0.52, x1 - 0.06, wall_y1, wall_y1 + 0.12, z0 + 0.06, -19.1, MAT_WEATHERED)
    add_tj_box(dst, x1 - 0.52, x1 - 0.06, wall_y1, wall_y1 + 0.12, -15.9, z1 - 0.06, MAT_WEATHERED)
    # Broad steps down East garden entrance
    for s in range(3):
        add_tj_box(dst, x1 + s * 0.38, x1 + (s + 1) * 0.40, TERRACE_Y, 0.06 - s * 0.14, -19.2, -15.8, MAT_WEATHERED)

    # 2. Roman Mansio Villa Wing (West-North L-block: X[14.4..24.6], Z[-22.6..-16.0])
    vx0, vx1 = 14.4, 24.6
    vz0, vz1 = -22.6, -16.0
    vh = 5.40
    # Solid limestone villa walls with arched lower loggia facing South (+Z) into the garden!
    add_tj_box(dst, vx0, vx1, 0.08, vh, vz0, vz0 + 0.48, MAT_LIMESTONE)
    add_tj_box(dst, vx0, vx0 + 0.48, 0.08, vh, vz0, vz1, MAT_LIMESTONE)
    add_tj_box(dst, vx1 - 0.48, vx1, 0.08, vh, vz0, vz1 - 2.6, MAT_LIMESTONE)
    # Upper story front wall over loggia arcade
    add_tj_box(dst, vx0, vx1, 3.15, vh, vz1 - 0.48, vz1, MAT_LIMESTONE)
    # Ground-floor Roman loggia columns along Z = -16.25
    for cx in (16.4, 18.8, 21.2, 23.6):
        add_tj_roman_column(dst, cx, 0.08, vz1 - 0.25, 3.07, 0.22, 0.18)
    # Molded frieze & pitched terracotta villa gable roof
    add_tj_box(dst, vx0 - 0.14, vx1 + 0.14, vh, vh + 0.42, vz0 - 0.14, vz1 + 0.14, MAT_FRIEZE)
    v_zmid = 0.5 * (vz0 + vz1)
    v_ridge = vh + 2.15
    for gx0, gx1 in [(vx0, vx0 + 0.48), (vx1 - 0.48, vx1)]:
        bm_g = bmesh.new()
        a0 = bm_g.verts.new(tj(gx0, vh + 0.36, vz0))
        a1 = bm_g.verts.new(tj(gx0, vh + 0.36, vz1))
        a2 = bm_g.verts.new(tj(gx0, v_ridge, v_zmid))
        b0 = bm_g.verts.new(tj(gx1, vh + 0.36, vz0))
        b1 = bm_g.verts.new(tj(gx1, vh + 0.36, vz1))
        b2 = bm_g.verts.new(tj(gx1, v_ridge, v_zmid))
        for q in [(a0, a1, a2), (b1, b0, b2), (a0, b0, b2, a2), (a2, b2, b1, a1), (a1, b1, b0, a0)]:
            bm_g.faces.new(q)
        merge_bm(dst, bm_g, MAT_LIMESTONE)
    add_tj_sloped_roof_z(dst, vx0 - 0.40, vx1 + 0.40, vz0 - 0.42, v_zmid, vh + 0.32, v_ridge + 0.15, 0.24, MAT_ROOF_TILE)
    add_tj_sloped_roof_z(dst, vx0 - 0.40, vx1 + 0.40, v_zmid, vz1 + 0.42, v_ridge + 0.15, vh + 0.32, 0.24, MAT_ROOF_TILE)
    add_tj_box(dst, vx0 - 0.42, vx1 + 0.42, v_ridge + 0.04, v_ridge + 0.26, v_zmid - 0.18, v_zmid + 0.18, MAT_ROOF_TILE)

    # 3. Formal Thermal Garden Parterre Beds + Central Octagonal Reflection Basin + Riverside Timber Pergola!
    # Lush raised grass parterre beds framed by Bath-stone kerbs
    for bx0, bx1, bz0, bz1 in [
        (25.4, 30.8, -21.8, -19.2),
        (25.4, 30.8, -15.8, -13.2),
        (15.4, 23.6, -15.0, -13.0),
    ]:
        add_tj_box(dst, bx0 - 0.18, bx1 + 0.18, 0.08, 0.30, bz0 - 0.18, bz1 + 0.18, MAT_WEATHERED)
        add_tj_box(dst, bx0, bx1, 0.12, 0.26, bz0, bz1, MAT_GRASS)

    # Octagonal ornamental garden stone basin at (28.1, -17.5)
    add_tj_cyl(dst, 28.1, 0.08, 0.56, -17.5, 1.35, 1.35, 8, MAT_LIMESTONE)
    add_tj_cyl(dst, 28.1, 0.56, 0.68, -17.5, 1.44, 1.44, 8, MAT_FRIEZE)
    add_tj_cyl(dst, 28.1, 0.56, 1.35, -17.5, 0.26, 0.20, 8, MAT_WEATHERED)

    # Riverside viewing timber pergola along East garden terrace (X=31.4..33.4, Z=-22.2..-19.4 and -15.6..-12.8)
    for pz0, pz1 in [(-22.2, -19.4), (-15.6, -12.8)]:
        for px in (31.6, 33.2):
            for pz in (pz0 + 0.2, pz1 - 0.2):
                add_tj_roman_column(dst, px, 0.08, pz, 2.85, 0.14, 0.12)
        add_tj_box(dst, 31.4, 33.4, 2.93, 3.08, pz0, pz1, MAT_WOOD)
        for rz in range(5):
            z_beam = pz0 + 0.2 + (pz1 - pz0 - 0.4) * (rz / 4.0)
            add_tj_box(dst, 31.2, 33.6, 3.08, 3.22, z_beam - 0.07, z_beam + 0.07, MAT_WOOD)


def build_west_palaestra_colonnade(dst: bmesh.types.BMesh):
    """
    West Precinct Roman Theatre / Palaestra Colonnade Wall & Central Pedimented Pavilion:
    Footprint strictly within X[-54..-43], Z[-36..-12].
    """
    x_back = -53.2
    x_col = -46.8
    z0, z1 = -35.6, -12.4
    h = 5.20

    # 1. Raised Bath-stone podium & flagstone gallery terrace
    add_tj_box(dst, -53.8, -43.2, TERRACE_Y - 0.08, -0.02, z0 - 0.3, z1 + 0.3, MAT_WEATHERED)
    add_tj_box(dst, -53.4, -43.5, -0.02, 0.08, z0, z1, MAT_FLAGSTONE)

    # 2. Rear Western Perimeter Ashlar Wall with Engaged Pilasters + North & South End Return Walls
    add_tj_box(dst, x_back - 0.55, x_back, 0.08, h + 0.55, z0, z1, MAT_LIMESTONE)
    add_tj_box(dst, x_back - 0.55, x_col + 0.45, 0.08, h + 0.45, z0, z0 + 0.52, MAT_LIMESTONE)
    add_tj_box(dst, x_back - 0.55, x_col + 0.45, 0.08, h + 0.45, z1 - 0.52, z1, MAT_LIMESTONE)

    # 3. 6-Bay Semicircular Roman Arched East Colonnade Gallery (facing Aquae Sulis!)
    n_bays = 6
    bay_len = (z1 - z0 - 0.6) / n_bays
    pier_zs = [z0 + 0.3 + i * bay_len for i in range(n_bays + 1)]
    for pz in pier_zs:
        add_tj_box(dst, x_col - 0.38, x_col + 0.38, 0.08, h, pz - 0.38, pz + 0.38, MAT_LIMESTONE)
        add_tj_box(dst, x_col - 0.45, x_col + 0.45, 0.08, 0.52, pz - 0.45, pz + 0.45, MAT_WEATHERED)
        # Rear matching buttress pilaster
        add_tj_box(dst, x_back - 0.78, x_back - 0.52, 0.08, h + 0.45, pz - 0.34, pz + 0.34, MAT_WEATHERED)
    for i in range(n_bays):
        mz = 0.5 * (pier_zs[i] + pier_zs[i + 1])
        add_tj_arch_bay(
            dst, x_col, mz, "z",
            span_clear=bay_len - 0.76, thickness=0.62, spring_y=2.85, top_y=h, segs=10
        )

    # Entablature & continuous sloped terracotta roof along the arcade gallery
    add_tj_box(dst, x_col - 0.45, x_col + 0.52, h, h + 0.48, z0 - 0.12, z1 + 0.12, MAT_FRIEZE)
    add_tj_sloped_roof_x(dst, x_back - 0.85, x_col + 0.85, z0 - 0.25, z1 + 0.25, h + 1.85, h + 0.38, 0.26, MAT_ROOF_TILE)

    # 4. Central Monumental Theatre / Palaestra Exedra Pavilion (Z[-27.8..-20.2], X[-54.0..-46.4])
    pz0, pz1 = -27.8, -20.2
    ph = 6.85
    p_zmid = 0.5 * (pz0 + pz1)
    p_ridge = ph + 2.15
    add_tj_box(dst, -54.0, -46.4, h + 0.2, ph, pz0, pz0 + 0.50, MAT_LIMESTONE)
    add_tj_box(dst, -54.0, -46.4, h + 0.2, ph, pz1 - 0.50, pz1, MAT_LIMESTONE)
    add_tj_box(dst, -54.0, -53.45, 0.08, ph, pz0, pz1, MAT_LIMESTONE)
    add_tj_box(dst, -46.95, -46.4, h + 0.2, ph, pz0, pz1, MAT_LIMESTONE)
    add_tj_box(dst, -54.15, -46.20, ph, ph + 0.46, pz0 - 0.16, pz1 + 0.16, MAT_FRIEZE)
    # East & West triangular pavilion pediments
    for gx0, gx1 in [(-54.0, -53.45), (-46.95, -46.40)]:
        bm_g = bmesh.new()
        a0 = bm_g.verts.new(tj(gx0, ph + 0.42, pz0))
        a1 = bm_g.verts.new(tj(gx0, ph + 0.42, pz1))
        a2 = bm_g.verts.new(tj(gx0, p_ridge, p_zmid))
        b0 = bm_g.verts.new(tj(gx1, ph + 0.42, pz0))
        b1 = bm_g.verts.new(tj(gx1, ph + 0.42, pz1))
        b2 = bm_g.verts.new(tj(gx1, p_ridge, p_zmid))
        for q in [(a0, a1, a2), (b1, b0, b2), (a0, b0, b2, a2), (a2, b2, b1, a1), (a1, b1, b0, a0)]:
            bm_g.faces.new(q)
        merge_bm(dst, bm_g, MAT_LIMESTONE)
    add_tj_sloped_roof_z(dst, -54.35, -46.05, pz0 - 0.42, p_zmid, ph + 0.38, p_ridge + 0.16, 0.26, MAT_ROOF_TILE)
    add_tj_sloped_roof_z(dst, -54.35, -46.05, p_zmid, pz1 + 0.42, p_ridge + 0.16, ph + 0.38, 0.26, MAT_ROOF_TILE)
    add_tj_box(dst, -54.40, -46.00, p_ridge + 0.04, p_ridge + 0.28, p_zmid - 0.20, p_zmid + 0.20, MAT_ROOF_TILE)


def build_riverside_wharf_and_barge(dst: bmesh.types.BMesh):
    """
    Riverside Roman Wharf Shed, Wooden Timber Pier & Moored Roman River Barge
    hugging the West bank of the River Avon (X = 35..46, Z = -8..+4).
    """
    # 1. Roman Wharf Warehouse Shed on the solid quay terrace (X[34.6..38.4], Z[-7.8..-1.2])
    sx0, sx1 = 34.6, 38.4
    sz0, sz1 = -7.8, -1.2
    y_base = -0.16
    # Bath-stone foundation plinth & dwarf walls
    add_tj_box(dst, sx0, sx1, -0.45, y_base + 0.14, sz0, sz1, MAT_FLAGSTONE)
    add_tj_box(dst, sx0, sx0 + 0.36, y_base, y_base + 2.85, sz0, sz1, MAT_LIMESTONE)  # West back wall
    add_tj_box(dst, sx0, sx1, y_base, y_base + 1.15, sz0, sz0 + 0.36, MAT_WEATHERED)  # North dwarf wall
    add_tj_box(dst, sx0, sx1, y_base, y_base + 1.15, sz1 - 0.36, sz1, MAT_WEATHERED)  # South dwarf wall
    # Heavy Roman cedar timber posts supporting open East river-loading bays
    for pz in (sz0 + 0.22, -5.6, -3.4, sz1 - 0.22):
        add_tj_box(dst, sx1 - 0.26, sx1, y_base, y_base + 2.95, pz - 0.13, pz + 0.13, MAT_WOOD)
    add_tj_box(dst, sx1 - 0.28, sx1 + 0.02, y_base + 2.85, y_base + 3.12, sz0, sz1, MAT_WOOD)
    # Gable timber walls & pitched terracotta tile roof with wide riverside eaves
    s_xmid = 0.5 * (sx0 + sx1)
    add_tj_sloped_roof_x(dst, sx0 - 0.45, s_xmid, sz0 - 0.40, sz1 + 0.40, y_base + 2.82, y_base + 4.30, 0.20, MAT_ROOF_TILE)
    add_tj_sloped_roof_x(dst, s_xmid, sx1 + 0.65, sz0 - 0.40, sz1 + 0.40, y_base + 4.30, y_base + 2.75, 0.20, MAT_ROOF_TILE)
    add_tj_box(dst, s_xmid - 0.14, s_xmid + 0.14, y_base + 4.22, y_base + 4.44, sz0 - 0.42, sz1 + 0.42, MAT_ROOF_TILE)
    # Cargo crates & stacked Bath limestone blocks under the shed roof
    add_tj_box(dst, 35.4, 36.6, y_base + 0.14, y_base + 1.05, -6.8, -5.6, MAT_WOOD)
    add_tj_box(dst, 35.5, 36.5, y_base + 1.05, y_base + 1.75, -6.7, -5.7, MAT_WOOD)
    add_tj_box(dst, 35.5, 37.1, y_base + 0.14, y_base + 0.88, -4.6, -3.0, MAT_LIMESTONE)

    # 2. Wooden Timber Jetty / Pier projecting East out over the River Avon (X = 38.6..44.2, Z = -3.8..+1.2)
    px0, px1 = 38.4, 44.0
    pz0, pz1 = -3.6, 1.0
    pier_y = -0.88  # 1.27m above River Avon water surface Y = -2.15!
    # Driven vertical timber pilings anchored deep into riverbed Y = -4.25
    for px in (39.3, 41.4, 43.6):
        for pz in (pz0 + 0.35, 0.5 * (pz0 + pz1), pz1 - 0.35):
            top_p = pier_y + (0.78 if (px > 43.0 and abs(pz - 0.5 * (pz0 + pz1)) > 1.0) else 0.02)
            add_tj_cyl(dst, px, -4.25, top_p, pz, 0.16, 0.14, 8, MAT_WOOD)
        # Transverse timber cap beam across each piling bent
        add_tj_box(dst, px - 0.14, px + 0.14, pier_y - 0.24, pier_y - 0.06, pz0 + 0.15, pz1 - 0.15, MAT_WOOD)
    # Longitudinal stringer joists
    for pz in (pz0 + 0.40, -1.3, pz1 - 0.40):
        add_tj_box(dst, px0, px1, pier_y - 0.36, pier_y - 0.18, pz - 0.10, pz + 0.10, MAT_WOOD)
    # Planked cedar pier decking
    n_planks = 12
    plank_w = (px1 - px0) / n_planks
    for i in range(n_planks):
        ax0 = px0 + i * plank_w + 0.02
        ax1 = px0 + (i + 1) * plank_w - 0.02
        add_tj_box(dst, ax0, ax1, pier_y - 0.08, pier_y + 0.04, pz0, pz1, MAT_WOOD)
    # Low timber edge stringers & steps connecting quay terrace (Y=-0.16) down onto the wooden pier (Y=-0.88)
    add_tj_box(dst, px0, px1, pier_y + 0.04, pier_y + 0.18, pz0, pz0 + 0.16, MAT_WOOD)
    add_tj_box(dst, px0, px1, pier_y + 0.04, pier_y + 0.18, pz1 - 0.16, pz1, MAT_WOOD)
    for s in range(4):
        sy = -0.22 - s * 0.18
        add_tj_box(dst, 38.2 + s * 0.28, 38.52 + s * 0.28, pier_y - 0.20, sy, -2.5, -0.1, MAT_WOOD)

    # 3. Moored Roman Wooden River Barge (navis caudicaria) floating at water level Y = -2.15 beside the pier!
    bx_c, bz_c = 45.65, -0.8
    yaw = math.radians(-11.0)  # aligned gently with River Avon flow tangent
    cy, sy = math.cos(yaw), math.sin(yaw)

    def barge_pt(lx, ly, lz):
        # Local barge: lx = beam (-1.2..+1.2), lz = length (-4.2..+4.2), ly = vertical
        wx = bx_c + lx * cy - lz * sy
        wz = bz_c + lx * sy + lz * cy
        return tj(wx, ly, wz)

    # Smooth curved hull profile across 7 longitudinal stations
    stations = [
        (-4.3, 0.10, -1.95, -0.92),  # High curved prow
        (-3.2, 0.82, -2.42, -1.24),
        (-1.6, 1.18, -2.52, -1.36),
        ( 0.0, 1.24, -2.54, -1.40),  # Midships
        ( 1.6, 1.18, -2.52, -1.36),
        ( 3.2, 0.80, -2.42, -1.22),
        ( 4.3, 0.12, -1.92, -0.88),  # High curved sternpost
    ]
    bm_hull = bmesh.new()
    rings_out = []
    rings_in = []
    for lz, hw, yk, yg in stations:
        bw = hw * 0.68
        # Outer cross-section: port gunwale -> port bilge -> keel -> stbd bilge -> stbd gunwale
        ro = [
            bm_hull.verts.new(barge_pt(-hw, yg, lz)),
            bm_hull.verts.new(barge_pt(-bw, yk + 0.16, lz)),
            bm_hull.verts.new(barge_pt( 0.0, yk, lz)),
            bm_hull.verts.new(barge_pt(+bw, yk + 0.16, lz)),
            bm_hull.verts.new(barge_pt(+hw, yg, lz)),
        ]
        # Inner hull hollow
        ihw = max(0.03, hw - 0.14)
        ibw = max(0.02, bw - 0.12)
        ri = [
            bm_hull.verts.new(barge_pt(-ihw, yg, lz)),
            bm_hull.verts.new(barge_pt(-ibw, yk + 0.30, lz)),
            bm_hull.verts.new(barge_pt( 0.0, yk + 0.22, lz)),
            bm_hull.verts.new(barge_pt(+ibw, yk + 0.30, lz)),
            bm_hull.verts.new(barge_pt(+ihw, yg, lz)),
        ]
        rings_out.append(ro)
        rings_in.append(ri)

    for i in range(len(stations) - 1):
        for j in range(4):
            # Outer hull planks
            bm_hull.faces.new((rings_out[i][j], rings_out[i + 1][j], rings_out[i + 1][j + 1], rings_out[i][j + 1]))
            # Inner hull planks
            bm_hull.faces.new((rings_in[i][j + 1], rings_in[i + 1][j + 1], rings_in[i + 1][j], rings_in[i][j]))
        # Gunwale top rails (port & starboard)
        bm_hull.faces.new((rings_out[i][0], rings_in[i][0], rings_in[i + 1][0], rings_out[i + 1][0]))
        bm_hull.faces.new((rings_in[i][4], rings_out[i][4], rings_out[i + 1][4], rings_in[i + 1][4]))

    # Bow & stern end caps
    for end_idx in (0, -1):
        for j in range(4):
            bm_hull.faces.new((
                rings_out[end_idx][j], rings_out[end_idx][j + 1],
                rings_in[end_idx][j + 1], rings_in[end_idx][j]
            ))
    merge_bm(dst, bm_hull, MAT_WOOD)

    # Barge cross-thwarts, low timber cargo crates & dressed Bath-stone cargo blocks inside the hold!
    def add_barge_box(lx0, lx1, ly0, ly1, lz0, lz1, mat_idx):
        bm_b = bmesh.new()
        v = [
            bm_b.verts.new(barge_pt(lx0, ly0, lz0)),
            bm_b.verts.new(barge_pt(lx1, ly0, lz0)),
            bm_b.verts.new(barge_pt(lx1, ly0, lz1)),
            bm_b.verts.new(barge_pt(lx0, ly0, lz1)),
            bm_b.verts.new(barge_pt(lx0, ly1, lz0)),
            bm_b.verts.new(barge_pt(lx1, ly1, lz0)),
            bm_b.verts.new(barge_pt(lx1, ly1, lz1)),
            bm_b.verts.new(barge_pt(lx0, ly1, lz1)),
        ]
        for q in [
            (v[4], v[5], v[6], v[7]), (v[3], v[2], v[1], v[0]),
            (v[0], v[1], v[5], v[4]), (v[1], v[2], v[6], v[5]),
            (v[2], v[3], v[7], v[6]), (v[3], v[0], v[4], v[7]),
        ]:
            bm_b.faces.new(q)
        merge_bm(dst, bm_b, mat_idx)

    for tz in (-2.2, 0.0, 2.2):
        add_barge_box(-0.98, 0.98, -1.58, -1.48, tz - 0.12, tz + 0.12, MAT_WOOD)
    # Cargo: quarried Bath limestone blocks & wooden shipping crates
    add_barge_box(-0.72, 0.72, -2.26, -1.52, -1.65, -0.35, MAT_LIMESTONE)
    add_barge_box(-0.58, 0.62, -2.26, -1.38, 0.35, 1.55, MAT_WOOD)
    # Short towing mast & stern steering rudder oar
    add_barge_box(-0.08, 0.08, -2.25, 0.45, -0.10, 0.08, MAT_WOOD)
    add_barge_box(0.55, 0.72, -2.35, -0.95, 2.85, 3.35, MAT_WOOD)


# ==============================================================================
# World-Scale UV Projection & Clean Finalize / GLB Export
# ==============================================================================

def apply_landscape_uvs(mesh):
    uv_layer = mesh.uv_layers.get("UVMap") or mesh.uv_layers.new(name="UVMap")
    mesh.uv_layers.active = uv_layer
    verts = mesh.vertices
    mats = mesh.materials

    mat_scales = {
        "SomersetGrass":      0.09,   # 1 tile ~ 11.1m across rolling valley & meadows
        "SomersetRiverbank":  0.12,   # 1 tile ~ 8.3m along wet muddy/pebbly riverbanks
        "RomanCobbleRoad":    0.26,   # 1 tile ~ 3.8m crisp Roman cobblestones
        "BathLimestone":      0.34,
        "BathWeatheredStone": 0.36,
        "BathFlagstone":      0.34,
        "BathTerracottaRoof": 0.42,
        "BathCarvedFrieze":   0.45,
        "BathCedarWood":      0.55,
    }

    for poly in mesh.polygons:
        m_name = mats[poly.material_index].name if poly.material_index < len(mats) else ""
        scale = mat_scales.get(m_name, 0.34)
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = verts[mesh.loops[li].vertex_index].co
            if m_name in ("SomersetGrass", "SomersetRiverbank"):
                # Clean world-planar top-down UVs so hills & riverbanks tile seamlessly without seams
                u, v = co.x * scale, co.y * scale
            elif az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay and ax >= az:
                u = (co.y if n.x >= 0 else -co.y) * scale
                v = co.z * scale
            else:
                u = (co.x if n.y < 0 else -co.x) * scale
                v = co.z * scale
            uv_layer.data[li].uv = (u, v)


def finalize_and_export(bm: bmesh.types.BMesh):
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
    deg = [f for f in bm.faces if f.calc_area() < 1e-7]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context="FACES")

    mesh = bpy.data.meshes.new("BathSomersetLandscape_Mesh")
    for mat in get_or_create_materials():
        mesh.materials.append(mat)
    bm.to_mesh(mesh)
    bm.free()

    # Smooth terrain & curved arches; crisp sharp architectural stone edges via auto-smooth (42 deg)
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.use_auto_smooth = True
    mesh.auto_smooth_angle = math.radians(42.0)

    bm_chk = bmesh.new()
    bm_chk.from_mesh(mesh)
    thresh = math.radians(42.0)
    for e in bm_chk.edges:
        # Keep terrain faces ultra-smooth; sharpen architectural stone creases > 42 deg
        is_terrain = any(f.material_index in (MAT_GRASS, MAT_RIVERBANK) for f in e.link_faces)
        if is_terrain:
            e.smooth = True
        else:
            e.smooth = (len(e.link_faces) == 2 and e.calc_face_angle(0.0) <= thresh)
    bm_chk.to_mesh(mesh)
    bm_chk.free()

    apply_landscape_uvs(mesh)
    mesh.validate(verbose=False)
    mesh.update()

    obj = bpy.data.objects.new("BathSomersetLandscape", mesh)
    bpy.context.collection.objects.link(obj)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    filepath = os.path.join(OUT_DIR, "bath_somerset_landscape.glb")
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
    )

    mesh.calc_loop_triangles()
    tris = len(mesh.loop_triangles)
    kb = os.path.getsize(filepath) / 1024.0
    print(f"[EXPORTED] bath_somerset_landscape.glb | {tris:6d} tris | {kb:7.1f} KB")
    return obj, tris


def main():
    print("=== Building Sculpted Somerset Valley, River Avon, 3-Arch Bridge & Aquae Sulis Town ===")
    reset_scene()
    bm = bmesh.new()

    def count_tris():
        return sum(max(1, len(f.verts) - 2) for f in bm.faces)

    t0 = count_tris()
    build_somerset_terrain(bm)
    t1 = count_tris()
    build_roman_bridge(bm)
    t2 = count_tris()
    build_fosse_way_road(bm)
    t3 = count_tris()
    build_riverside_quay_wall(bm)
    t4 = count_tris()
    build_ne_basilica_courtyard(bm)
    t5 = count_tris()
    build_se_mansio_thermal_garden(bm)
    t6 = count_tris()
    build_west_palaestra_colonnade(bm)
    t7 = count_tris()
    build_riverside_wharf_and_barge(bm)
    t8 = count_tris()

    print(
        f"[BREAKDOWN] Terrain={t1-t0} | Bridge={t2-t1} | Road={t3-t2} | Quay={t4-t3} | "
        f"NE_Basilica={t5-t4} | SE_Mansio={t6-t5} | W_Palaestra={t7-t6} | Wharf_Barge={t8-t7} | RawTotal={t8}"
    )

    finalize_and_export(bm)

    # Print exact sampled River Avon centerline points for live water shader placement
    print("=== RIVER AVON CENTERLINE SAMPLES (Three.js X, Z; Water Surface Y = -2.15, Half-Width ~11.5m) ===")
    step = max(1, len(RIVER_POLY) // 24)
    for i in range(0, len(RIVER_POLY), step):
        px, pz = RIVER_POLY[i]
        print(f"  ({px:7.2f}, {pz:7.2f})")
    px, pz = RIVER_POLY[-1]
    print(f"  ({px:7.2f}, {pz:7.2f})")


if __name__ == "__main__":
    main()
