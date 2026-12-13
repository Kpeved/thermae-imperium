#!/usr/bin/env python3
"""
aquae_sulis_v2/build_somerset_town_valley.py — Walled Romano-British Sanctuary Town of
Aquae Sulis (Bath) & 250m-Radius Rolling Somerset / Cotswold Valley + Sweeping River Avon.

Exposes:
  build_somerset_town_valley(render_preview: bool = False) -> dict

Outputs:
  /home/antigravity/Kpeved/thermae-imperium/public/assets/models/as_somerset_town_valley.glb

================================================================================
EXACT SHARED GEOMETRIC CONSTANTS FOR src/world/bathhouse.ts (v2 ALIGNMENT)
================================================================================

1. Coordinate Convention (Three.js Y-up, meters):
   - X: West (-X) .. East (+X), Domain [-250.0 .. +250.0]
   - Y: Up (+Y), Roman Town Terrace = -0.06, River Avon Water = -2.40, Riverbed = -4.60
   - Z: North (-Z) .. South (+Z), Domain [-250.0 .. +250.0]
   - Internally mapped via tj(x, y, z) = (x, -z, y) and exported with export_yup=True.

2. Sanctuary Complex Bounding Cutout (ZERO terrain vertices inside!):
   - Exact rectangular terrain cutout hole: X [-54.2 .. +36.8], Z [-56.2 .. +22.8]
   - Subterranean hypocaust zone beneath sanctuary: Y = -4.0

3. River Avon Centripetal Catmull-Rom Centerline Spline (Y_water = -2.40, halfWidth = 13.5 m):
   RIVER_CONTROL_POINTS = [
       ( 110.0, -268.0),  # NE horizon extension beyond Z=-250
       ( 118.0, -220.0),  # North-East valley approach
       ( 128.0, -170.0),  # Curving South
       ( 132.0, -120.0),  # East of NE Town Wall
       ( 133.5,  -78.0),  # Approaching Roman Bridge reach
       ( 132.0,  -36.0),  # EXACT 3-Arch Roman Bridge center (X=+132, Z=-36)
       ( 130.5,    6.0),  # Riverside Stone Quay & Wharf reach
       ( 126.0,   55.0),  # Curving South-East past SE Town Wall
       (  96.0,  102.0),  # Rounding South-East horseshoe bend
       (  48.0,  132.0),  # Sweeping South-West around South Town Wall
       (  -4.0,  145.0),  # Broad southern river reach
       ( -55.0,  148.0),  # South-West reach
       (-125.0,  144.0),  # Heading West-South-West
       (-195.0,  138.0),  # Exiting West-South-West
       (-268.0,  132.0),  # WSW horizon extension beyond X=-250
   ]

4. Extra-Mural Roman Approach Roads (Centripetal Catmull-Rom, halfWidth = 3.2 m + 1.4 m verge):
   FOSSE_EAST_CTRL = [
       (148.0, -36.0), (164.0, -37.2), (182.0, -41.5),
       (202.0, -48.5), (224.0, -57.0), (246.0, -65.0),
   ]
   WALCOT_NORTH_CTRL = [
       (  6.0, -108.0), (  6.5, -132.0), (  9.5, -162.0),
       ( 15.5, -196.0), ( 24.0, -238.0),
   ]
   MENDIP_WEST_CTRL = [
       (-104.0, -18.0), (-128.0, -18.5), (-158.0, -21.5),
       (-196.0, -26.5), (-238.0, -32.0),
   ]

5. 3rd-Century Irregular Octagonal Roman Town Wall Polygon (clockwise in Three.js XZ):
   TOWN_WALL_POLY = [
       ( -86.0, -108.0),  # NW Corner
       (  52.0, -108.0),  # NE-North Corner (North Gate at X=+6.0, Z=-108.0)
       ( 102.0,  -76.0),  # NE-East Corner
       ( 102.0,   22.0),  # SE-East Corner  (East Gate at X=+102.0, Z=-36.0)
       (  58.0,   82.0),  # SE-South Corner
       ( -62.0,   82.0),  # SW-South Corner (South Gate at X=-8.0, Z=+82.0)
       (-104.0,   34.0),  # SW-West Corner
       (-104.0,  -74.0),  # NW-West Corner  (West Gate at X=-104.0, Z=-18.0)
   ]

Run:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/aquae_sulis_v2/build_somerset_town_valley.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = "/home/antigravity/Kpeved/thermae-imperium/public/assets/models"
OUT_GLB = os.path.join(OUT_DIR, "as_somerset_town_valley.glb")
PREVIEW_PNG = (
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "16dd2faa-7734-4520-b888-8315d599f70f/scratch/v2_check_valley.png"
)
os.makedirs(OUT_DIR, exist_ok=True)

# ==============================================================================
# Core Elevations & Exact Sanctuary Cutout Footprint
# ==============================================================================

WORLD_HALF = 250.0
TERRACE_Y = -0.06
RIVER_WATER_Y = -2.40
RIVER_BED_Y = -4.60
RIVER_HALF_WIDTH = 13.5

# Exact rectangular terrain cutout hole (ZERO terrain vertices inside!)
CUTOUT_X0, CUTOUT_X1 = -54.2, 36.8
CUTOUT_Z0, CUTOUT_Z1 = -56.2, 22.8

# Verification sub-box required by prompt
VERIFY_X0, VERIFY_X1 = -54.0, 36.5
VERIFY_Z0, VERIFY_Z1 = -56.0, 22.5

# Sanctuary visual center used for Cotswold hill massifs
SANCTUARY_CX, SANCTUARY_CZ = -9.0, -17.0

# ==============================================================================
# Exact Material Library (preserved 1:1 with src/core/assets.ts PBR bindings!)
# ==============================================================================

MATERIAL_SPECS = [
    ("SomersetGrass",      (0.24, 0.36, 0.15, 1.0), 0.00, 0.90),  # 0
    ("SomersetRiverbank",  (0.28, 0.23, 0.16, 1.0), 0.00, 0.80),  # 1
    ("RomanCobbleRoad",    (0.47, 0.43, 0.37, 1.0), 0.00, 0.78),  # 2
    ("BathLimestone",      (0.77, 0.66, 0.49, 1.0), 0.00, 0.64),  # 3
    ("BathWeatheredStone", (0.55, 0.49, 0.40, 1.0), 0.00, 0.72),  # 4
    ("BathFlagstone",      (0.65, 0.57, 0.45, 1.0), 0.00, 0.52),  # 5
    ("BathTerracottaRoof", (0.63, 0.27, 0.16, 1.0), 0.00, 0.78),  # 6
    ("BathCarvedFrieze",   (0.79, 0.69, 0.52, 1.0), 0.00, 0.56),  # 7
    ("BathCedarWood",      (0.24, 0.13, 0.07, 1.0), 0.00, 0.68),  # 8
    ("BathOpusSigninum",   (0.64, 0.34, 0.24, 1.0), 0.00, 0.72),  # 9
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
MAT_OPUS_RED   = 9


# ==============================================================================
# Shared Parametric Splines & Town Wall Polygon (Exported for bathhouse.ts)
# ==============================================================================

RIVER_CONTROL_POINTS = [
    ( 110.0, -268.0),
    ( 118.0, -220.0),
    ( 128.0, -170.0),
    ( 132.0, -120.0),
    ( 133.5,  -78.0),
    ( 132.0,  -36.0),  # 3-Arch Roman Bridge center
    ( 130.5,    6.0),  # Riverside Stone Quay & Wharf reach
    ( 126.0,   55.0),
    (  96.0,  102.0),
    (  48.0,  132.0),
    (  -4.0,  145.0),
    ( -55.0,  148.0),
    (-125.0,  144.0),
    (-195.0,  138.0),
    (-268.0,  132.0),
]

FOSSE_EAST_CTRL = [
    (148.0, -36.0),
    (164.0, -37.2),
    (182.0, -41.5),
    (202.0, -48.5),
    (224.0, -57.0),
    (246.0, -65.0),
]

WALCOT_NORTH_CTRL = [
    (  6.0, -108.0),
    (  6.5, -132.0),
    (  9.5, -162.0),
    ( 15.5, -196.0),
    ( 24.0, -238.0),
]

MENDIP_WEST_CTRL = [
    (-104.0, -18.0),
    (-128.0, -18.5),
    (-158.0, -21.5),
    (-196.0, -26.5),
    (-238.0, -32.0),
]

SOUTH_MEADOW_CTRL = [
    ( -8.0,  82.0),
    ( -8.0,  94.0),
    ( -7.5, 108.0),
    ( -6.5, 121.0),
]

# Irregular 8-sided 3rd-century Roman fortification polygon (strictly convex, clockwise in XZ)
TOWN_WALL_POLY = [
    ( -86.0, -108.0),  # 0: NW Corner
    (  52.0, -108.0),  # 1: NE-North Corner
    ( 102.0,  -76.0),  # 2: NE-East Corner
    ( 102.0,   22.0),  # 3: SE-East Corner
    (  58.0,   82.0),  # 4: SE-South Corner
    ( -62.0,   82.0),  # 5: SW-South Corner
    (-104.0,   34.0),  # 6: SW-West Corner
    (-104.0,  -74.0),  # 7: NW-West Corner
]

# Exclusion footprints recorded for bathhouse.ts foliage scatter (~600 instanced trees)
EXCLUSION_RECTS = {
    "sanctuary_cutout":      (-54.5,  37.0, -56.5,  23.0),
    "ring_road_outer":       (-61.0,  43.5, -63.0,  29.5),
    "nw_theatre":            (-91.5, -56.5, -95.5, -60.5),
    "nw_domus":              (-49.0, -23.0, -100.0, -69.0),
    "nw_tabernae_cardo":     (-15.0,  -0.5, -99.0, -65.0),
    "ne_tabernae_cardo":     ( 11.5,  24.0, -99.0, -65.0),
    "ne_forum_basilica":     ( 27.0,  59.0, -97.0, -65.0),
    "ne_domus_corner":       ( 61.0,  79.0, -85.0, -65.0),
    "ne_mansio_inn":         ( 45.0,  89.0, -62.0, -41.5),
    "se_tabernae_w":         ( 45.0,  68.0, -31.0, -15.0),
    "se_tabernae_e":         ( 70.0,  93.0, -31.0, -15.0),
    "se_noble_domus":        ( 47.0,  89.0, -11.0,  25.0),
    "south_central_domus":   (  1.0,  37.0,  34.0,  69.0),
    "se_horreum_granary":    ( 41.0,  67.0,  32.0,  57.0),
    "sw_noble_domus":        (-55.0, -15.0,  34.0,  71.0),
    "sw_artisan_north":      (-93.0, -63.0, -11.0,   8.0),
    "sw_artisan_south":      (-93.0, -63.0,  10.0,  29.0),
    "west_mansio_tabernae":  (-95.0, -63.0, -55.0, -24.0),
    "bridge_avon":           (112.0, 152.0, -43.0, -29.0),
    "wharf_quay_barge":      (106.0, 129.0, -11.5,  19.5),
    "wharf_spur_road":       (104.5, 113.5, -36.0,   4.0),
    "east_decumanus":        ( 27.5, 117.0, -41.2, -30.8),
    "north_cardo":           (  1.0,  11.0, -112.0, -51.5),
    "south_cardo":           (-12.5,  -3.5,  28.0, 125.0),
    "west_decumanus":        (-108.0, -59.5, -22.5, -13.5),
}


# ==============================================================================
# Math, Spline & Signed-Distance Utilities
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


def _catmull_rom_centripetal(p0, p1, p2, p3, n_samples=14, alpha=0.5):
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
        pts.append(lerp_pt(b1, b2, t1, t2))
    return pts


def build_polyline(ctrl_pts, samples_per_seg=12):
    ext = list(ctrl_pts)
    p_start = (2.0 * ext[0][0] - ext[1][0], 2.0 * ext[0][1] - ext[1][1])
    p_end = (2.0 * ext[-1][0] - ext[-2][0], 2.0 * ext[-1][1] - ext[-2][1])
    full = [p_start] + ext + [p_end]

    poly = []
    for i in range(1, len(full) - 2):
        poly.extend(_catmull_rom_centripetal(full[i - 1], full[i], full[i + 1], full[i + 2], samples_per_seg))
    poly.append(ext[-1])

    s_vals = [0.0]
    for i in range(1, len(poly)):
        s_vals.append(s_vals[-1] + math.hypot(poly[i][0] - poly[i - 1][0], poly[i][1] - poly[i - 1][1]))
    return poly, s_vals


RIVER_POLY, RIVER_S = build_polyline(RIVER_CONTROL_POINTS, samples_per_seg=12)
FOSSE_EAST_POLY, _ = build_polyline(FOSSE_EAST_CTRL, samples_per_seg=10)
WALCOT_NORTH_POLY, _ = build_polyline(WALCOT_NORTH_CTRL, samples_per_seg=10)
MENDIP_WEST_POLY, _ = build_polyline(MENDIP_WEST_CTRL, samples_per_seg=10)
SOUTH_MEADOW_POLY, _ = build_polyline(SOUTH_MEADOW_CTRL, samples_per_seg=8)


def query_polyline_distance(poly, s_vals, x: float, z: float):
    """Returns (dist, signed_side_left, cx, cz, tx, tz, arc_s)."""
    best_d2 = 1e18
    best_cx, best_cz = 0.0, 0.0
    best_tx, best_tz = 0.0, 1.0
    best_s = 0.0

    for i in range(len(poly) - 1):
        ax, az = poly[i]
        bx, bz = poly[i + 1]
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
            best_s = (s_vals[i] + t * math.sqrt(seg_l2)) if s_vals is not None else 0.0

    d = math.sqrt(best_d2)
    # Normal pointing West / North (inner Aquae Sulis side for NE -> SW flow): (-tz, tx)
    nx, nz = -best_tz, best_tx
    side = (x - best_cx) * nx + (z - best_cz) * nz
    return d, side, best_cx, best_cz, best_tx, best_tz, best_s


def query_river_distance(x: float, z: float):
    return query_polyline_distance(RIVER_POLY, RIVER_S, x, z)


def river_point_at_z(z_target: float):
    """Interpolates (x, z, tx, tz, nx_west, nz_west) along the East North-South reach (Z in [-220..+55])."""
    for i in range(len(RIVER_POLY) - 1):
        ax, az = RIVER_POLY[i]
        bx, bz = RIVER_POLY[i + 1]
        if ax < 80.0 and bx < 80.0:
            continue
        if (az <= z_target <= bz) or (bz <= z_target <= az):
            if abs(bz - az) < 1e-6:
                continue
            t = (z_target - az) / (bz - az)
            px = ax + (bx - ax) * t
            dx, dz = bx - ax, bz - az
            l = max(1e-6, math.hypot(dx, dz))
            tx, tz = dx / l, dz / l
            return px, z_target, tx, tz, -tz, tx
    return 130.5, z_target, 0.0, 1.0, -1.0, 0.0


def town_wall_signed_distance(x: float, z: float) -> float:
    """
    Exact signed distance to the convex TOWN_WALL_POLY:
      <= 0 inside town walls (magnitude = inward clearance)
      >  0 outside town walls (distance outside nearest wall edge/corner)
    """
    n = len(TOWN_WALL_POLY)
    inside = True
    max_neg = -1e9
    min_d2 = 1e18

    for i in range(n):
        ax, az = TOWN_WALL_POLY[i]
        bx, bz = TOWN_WALL_POLY[(i + 1) % n]
        dx, dz = bx - ax, bz - az
        l2 = dx * dx + dz * dz
        l = math.sqrt(l2)
        # Outward unit normal for clockwise XZ polygon
        ox, oz = dz / l, -dx / l
        sd = (x - ax) * ox + (z - az) * oz
        if sd > 0.0:
            inside = False
        if sd > max_neg:
            max_neg = sd

        t = clamp(((x - ax) * dx + (z - az) * dz) / l2, 0.0, 1.0)
        cx = ax + dx * t
        cz = az + dz * t
        d2 = (x - cx) ** 2 + (z - cz) ** 2
        if d2 < min_d2:
            min_d2 = d2

    if inside:
        return max_neg  # <= 0
    return math.sqrt(min_d2)


def sample_road_param(poly, axis: str, coord: float):
    """Interpolates perpendicular coordinate & slope along a monotonic road polyline."""
    if axis == "x":
        if coord <= poly[0][0]:
            return poly[0][1], 0.0
        for i in range(len(poly) - 1):
            ax, az = poly[i]
            bx, bz = poly[i + 1]
            if (ax <= coord <= bx) or (bx <= coord <= ax):
                if abs(bx - ax) < 1e-6:
                    continue
                t = (coord - ax) / (bx - ax)
                return az + (bz - az) * t, (bz - az) / (bx - ax)
        return poly[-1][1], 0.0
    else:
        for i in range(len(poly) - 1):
            ax, az = poly[i]
            bx, bz = poly[i + 1]
            if (az <= coord <= bz) or (bz <= coord <= az):
                if abs(bz - az) < 1e-6:
                    continue
                t = (coord - az) / (bz - az)
                return ax + (bx - ax) * t, (bx - ax) / (bz - az)
        return poly[-1][0], 0.0


# ==============================================================================
# Rolling 250m-Radius Somerset / Cotswold Hills + River Avon Heightfield
# ==============================================================================

def _raw_hill_height(x: float, z: float, d_river: float) -> float:
    """
    Organic Cotswold hills rising to Y = +18..+41m beyond the Roman town walls (R = 115..250m):
      - Strictly 0.0 inside town walls & outer 8m defensive berm (flat Y=-0.06 town terrace!).
      - Valley floor remains naturally open along the sweeping River Avon to NE & WSW horizons.
      - Layered rounded Cotswold hill crests (Lansdown N, Bathwick E, Beechen Cliff S, Kelston W)
        with NO flat uniform plateau and broad natural saddles for all 4 Roman approach roads!
    """
    d_wall = town_wall_signed_distance(x, z)
    if d_wall <= 8.0:
        return 0.0

    # Smooth rise from flat outer berm (d_wall = 8m) into rolling Cotswold ridges (d_wall = 150m)
    t_rad = smootherstep(8.0, 150.0, d_wall)
    t_foot = smoothstep(8.0, 78.0, d_wall)

    # Keep the River Avon valley floor broadly open & softly sloped (never steep cliffs at banks!)
    valley_open = smootherstep(21.0, 88.0, d_river)

    # Keep the South Avon flood-meadow between South Gate (Z=+82) and River Avon (Z≈+142) gently flat!
    in_south_meadow = 1.0 - smoothstep(0.0, 1.0, 0.0)
    if -65.0 <= x <= 55.0 and 78.0 <= z <= 135.0:
        meadow_x = smoothstep(-65.0, -35.0, x) * (1.0 - smoothstep(25.0, 55.0, x))
        meadow_z = smoothstep(78.0, 88.0, z) * (1.0 - smoothstep(122.0, 136.0, z))
        in_south_meadow = 1.0 - 0.92 * meadow_x * meadow_z
    else:
        in_south_meadow = 1.0

    # Multi-octave organic rounded Somerset hills + localized sculpted Cotswold hill crests
    w1 = 0.50 + 0.50 * math.sin(x * 0.019 + z * 0.015 + 0.45)
    w2 = 0.50 + 0.50 * math.cos(x * 0.015 - z * 0.024 + 1.30)
    w3 = 0.50 + 0.50 * math.sin(x * 0.032 - z * 0.027 + 2.15)
    w4 = 0.50 + 0.50 * math.cos(x * 0.048 + z * 0.041 - 0.65)
    undulation = 0.42 * w1 + 0.30 * w2 + 0.18 * w3 + 0.10 * w4

    # Named Gaussian Cotswold hill domes around Bath for iconic undulating skyline (never flat tabletop!)
    domes = [
        (-115.0, -210.0, 78.0, 11.5),  # West Lansdown Ridge
        ( -25.0, -225.0, 72.0, 10.5),  # Central Lansdown Crest
        (  65.0, -205.0, 62.0, 11.0),  # Solsbury / NE Hill
        ( 218.0, -145.0, 74.0, 10.5),  # Bathwick North Hill
        ( 225.0,   15.0, 76.0, 11.5),  # Claverton Down East
        ( 185.0,  165.0, 78.0, 10.0),  # SE Valley Spur
        (  35.0,  225.0, 72.0, 13.5),  # Beechen Cliff South
        ( -95.0,  228.0, 76.0, 12.0),  # Odd Down SW Bluff
        (-215.0,   55.0, 78.0, 10.0),  # Twerton West Hill
        (-215.0, -105.0, 78.0, 11.0),  # Kelston Round Hill NW
    ]
    dome_h = 0.0
    for dx_c, dz_c, sig, amp in domes:
        r2 = (x - dx_c) ** 2 + (z - dz_c) ** 2
        dome_h += amp * math.exp(-r2 / (2.0 * sig * sig))

    base_h = 8.5 + 14.5 * undulation + dome_h
    h = (0.16 * t_foot * 8.0 + t_rad * base_h) * valley_open * in_south_meadow

    # Broad natural valley saddles along the extra-mural Roman approach roads
    # 1. East Fosse Way (X = 148..250, climbing gently up into NE Cotswold hills)
    if 144.0 <= x <= 252.0:
        rz, _ = sample_road_param(FOSSE_EAST_POLY, "x", min(x, 246.0))
        dz_r = abs(z - rz)
        if dz_r < 52.0:
            pass_blend = smootherstep(7.5, 52.0, dz_r)
            rt = smoothstep(148.0, 246.0, x)
            pass_h = min(h, 12.5 * rt + 1.2 * math.sin(x * 0.032) * rt)
            h = pass_h + (h - pass_h) * pass_blend

    # 2. North Walcot Road (Z = -108..-250, climbing smoothly up Lansdown slope)
    if -252.0 <= z <= -106.0:
        rx, _ = sample_road_param(WALCOT_NORTH_POLY, "z", max(z, -238.0))
        dx_r = abs(x - rx)
        if dx_r < 46.0:
            pass_blend = smootherstep(7.0, 46.0, dx_r)
            rt = smoothstep(-108.0, -238.0, z)
            pass_h = min(h, 14.0 * rt)
            h = pass_h + (h - pass_h) * pass_blend

    # 3. West Mendip Road (X = -104..-250, gentle rolling road climb)
    if -252.0 <= x <= -102.0:
        rz, _ = sample_road_param(MENDIP_WEST_POLY, "x", max(x, -238.0))
        dz_r = abs(z - rz)
        if dz_r < 44.0:
            pass_blend = smootherstep(7.0, 44.0, dz_r)
            rt = smoothstep(-104.0, -238.0, x)
            pass_h = min(h, 11.5 * rt)
            h = pass_h + (h - pass_h) * pass_blend

    return h


def terrain_height_and_river(x: float, z: float):
    """
    Computes sculpted Somerset / Cotswold terrain Y at (x, z) and River Avon distance.
      - Flat Roman town terrace at Y = -0.06 inside and 8m outside Town Walls.
      - River Avon bed smoothly carved to Y = -4.60 (water at Y = -2.40, half-width 13.5m).
      - Visible waterline sits right at d ≈ 12.8m so the 13.5m water ribbon tucks cleanly
        into the gently sloping mossy SomersetRiverbank shoulders with zero gaps.
    """
    d, side, cx, cz, tx, tz, arc_s = query_river_distance(x, z)
    hill_h = _raw_hill_height(x, z, d)
    terrace_h = TERRACE_Y + hill_h

    # Subtle organic shoreline meandering (damped to 0 near bridge Z=-36 & stone quay Z=-10..+18)
    near_bridge = 1.0 - smoothstep(5.0, 16.0, abs(z + 36.0)) if x > 95.0 else 0.0
    near_quay = (1.0 - smoothstep(15.0, 22.0, abs(z - 4.0))) if (side > 0.0 and x > 95.0) else 0.0
    quiet = max(near_bridge, near_quay)
    bank_wiggle = (1.0 - quiet) * (0.42 * math.sin(arc_s * 0.065) + 0.24 * math.cos(arc_s * 0.145 + 1.1))
    d_eff = max(0.0, d + bank_wiggle)

    # Along West Stone Quay (Z in [-10.0..+18.0], side > 0, East reach X > 95)
    if side > 0.0 and x > 95.0 and -10.5 <= z <= 18.5:
        quay_w = smoothstep(-10.5, -8.8, z) * (1.0 - smoothstep(16.8, 18.5, z))
    else:
        quay_w = 0.0

    # Natural sculpted River Avon cross-section
    if d_eff <= 7.8:
        bed_ripple = 0.12 * math.sin(x * 0.11) * math.cos(z * 0.10)
        y_nat = RIVER_BED_Y + bed_ripple
    elif d_eff < 11.2:
        t = smoothstep(7.8, 11.2, d_eff)
        y_nat = RIVER_BED_Y + (-2.72 - RIVER_BED_Y) * t
    elif d_eff <= 19.2:
        t = smoothstep(11.2, 19.2, d_eff)
        y_nat = -2.72 + (terrace_h - (-2.72)) * t
    else:
        y_nat = terrace_h

    if quay_w > 0.0:
        # Crisp drop right behind the vertical stone quay wall (face at d=12.2m)
        if d <= 11.8:
            y_quay = RIVER_BED_Y + 0.18
        elif d <= 13.4:
            t = smoothstep(11.8, 13.4, d)
            y_quay = (RIVER_BED_Y + 0.18) + (TERRACE_Y - (RIVER_BED_Y + 0.18)) * t
        else:
            y_quay = terrace_h
        y = y_nat * (1.0 - quay_w) + y_quay * quay_w
    else:
        y = y_nat

    # Subtle flat roadbed cradles along all 4 extra-mural approach roads so cobbles sit cleanly
    if 147.0 <= x <= 248.0:
        rz, _ = sample_road_param(FOSSE_EAST_POLY, "x", min(x, 246.0))
        dz_r = abs(z - rz)
        if dz_r < 7.2:
            d_rc, *_ = query_river_distance(x, rz)
            if d_rc > 17.5:
                y_rc = TERRACE_Y + _raw_hill_height(x, rz, d_rc)
                w_r = 1.0 - smoothstep(3.8, 7.2, dz_r)
                y = y * (1.0 - w_r) + y_rc * w_r

    if -242.0 <= z <= -107.0:
        rx, _ = sample_road_param(WALCOT_NORTH_POLY, "z", max(z, -238.0))
        dx_r = abs(x - rx)
        if dx_r < 6.8:
            d_rc, *_ = query_river_distance(rx, z)
            if d_rc > 18.0:
                y_rc = TERRACE_Y + _raw_hill_height(rx, z, d_rc)
                w_r = 1.0 - smoothstep(3.5, 6.8, dx_r)
                y = y * (1.0 - w_r) + y_rc * w_r

    if -242.0 <= x <= -103.0:
        rz, _ = sample_road_param(MENDIP_WEST_POLY, "x", max(x, -238.0))
        dz_r = abs(z - rz)
        if dz_r < 6.8:
            d_rc, *_ = query_river_distance(x, rz)
            if d_rc > 18.0:
                y_rc = TERRACE_Y + _raw_hill_height(x, rz, d_rc)
                w_r = 1.0 - smoothstep(3.5, 6.8, dz_r)
                y = y * (1.0 - w_r) + y_rc * w_r

    if 82.0 <= z <= 125.0:
        rx, _ = sample_road_param(SOUTH_MEADOW_POLY, "z", min(z, 121.0))
        dx_r = abs(x - rx)
        if dx_r < 6.5:
            d_rc, *_ = query_river_distance(rx, z)
            if d_rc > 18.0:
                y_rc = TERRACE_Y + _raw_hill_height(rx, z, d_rc)
                w_r = 1.0 - smoothstep(3.4, 6.5, dx_r)
                y = y * (1.0 - w_r) + y_rc * w_r

    return y, d


# ==============================================================================
# Blender Materials & Watertight BMesh Construction Primitives
# ==============================================================================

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


def add_tj_oriented_box(dst, cx, cz, tx, tz, half_along, half_perp, y0, y1, mat_idx=MAT_LIMESTONE):
    """Watertight vertical prism centered at (cx, cz) aligned to unit tangent (tx, tz)."""
    nx, nz = -tz, tx
    pts = [
        (cx - tx * half_along - nx * half_perp, cz - tz * half_along - nz * half_perp),
        (cx + tx * half_along - nx * half_perp, cz + tz * half_along - nz * half_perp),
        (cx + tx * half_along + nx * half_perp, cz + tz * half_along + nz * half_perp),
        (cx - tx * half_along + nx * half_perp, cz - tz * half_along + nz * half_perp),
    ]
    add_tj_quad_prism(dst, pts, y0, y1, mat_idx)


def add_tj_cyl(dst, cx, y0, y1, cz, r_bot, r_top, segs=12, mat_idx=MAT_LIMESTONE):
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


def add_tj_pyramid_roof(dst, cx, cz, y0, y1, rx, rz=None, segs=4, yaw=0.0, mat_idx=MAT_ROOF_TILE):
    """Watertight polygonal pitched pyramid/cone roof (for watchtowers & gatehouse towers)."""
    if rz is None:
        rz = rx
    bm = bmesh.new()
    ring = []
    for i in range(segs):
        a = yaw + 2.0 * math.pi * i / segs
        ring.append(bm.verts.new(tj(cx + rx * math.cos(a), y0, cz + rz * math.sin(a))))
    apex = bm.verts.new(tj(cx, y1, cz))
    try:
        bm.faces.new(list(reversed(ring)))
    except ValueError:
        pass
    for i in range(segs):
        ni = (i + 1) % segs
        try:
            bm.faces.new((ring[i], ring[ni], apex))
        except ValueError:
            pass
    merge_bm(dst, bm, mat_idx)


def add_tj_sloped_roof_z(dst, x0, x1, z0, z1, y_z0, y_z1, thickness=0.22, mat_idx=MAT_ROOF_TILE):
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
        (v00, v01, v11, v10), (b00, b10, b11, b01),
        (v00, v10, b10, b00), (v11, v01, b01, b11),
        (v01, v00, b00, b01), (v10, v11, b11, b10),
    ]:
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def add_tj_sloped_roof_x(dst, x0, x1, z0, z1, y_x0, y_x1, thickness=0.22, mat_idx=MAT_ROOF_TILE):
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
        (v00, v01, v11, v10), (b00, b10, b11, b01),
        (v00, v10, b10, b00), (v11, v01, b01, b11),
        (v01, v00, b00, b01), (v10, v11, b11, b10),
    ]:
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def add_tj_roman_column(dst, cx, y_base, cz, height, r_bot=0.24, r_top=0.20, mat_idx=MAT_LIMESTONE):
    """Lightweight crisp Roman column (low poly for town colonnades)."""
    pw = r_bot * 1.38
    add_tj_box(dst, cx - pw, cx + pw, y_base, y_base + 0.22, cz - pw, cz + pw, MAT_WEATHERED)
    add_tj_cyl(dst, cx, y_base + 0.22, y_base + height - 0.34, cz, r_bot, r_top, 8, mat_idx)
    aw = r_top * 1.48
    add_tj_box(dst, cx - aw, cx + aw, y_base + height - 0.34, y_base + height, cz - aw, cz + aw, MAT_FRIEZE)


def add_tj_arch_bay(dst, cx, cz, axis, span_clear, thickness, spring_y, top_y, segs=8,
                    mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_WEATHERED):
    """Semicircular Roman arched spandrel & proud archivolt along 'x' or 'z'."""
    r = span_clear * 0.5
    half_t = thickness * 0.5
    v_th = 0.24

    bm_s = bmesh.new()
    bm_v = bmesh.new()

    def pt_3d(along, y, perp):
        if axis == "x":
            return tj(cx + along, y, cz + perp)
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

        vp = half_t + 0.05
        f0, f1 = bm_v.verts.new(pt_3d(x0, yi0, -vp)), bm_v.verts.new(pt_3d(x1, yi1, -vp))
        f2, f3 = bm_v.verts.new(pt_3d(xo1, yo1, -vp)), bm_v.verts.new(pt_3d(xo0, yo0, -vp))
        b0, b1 = bm_v.verts.new(pt_3d(x0, yi0, +vp)), bm_v.verts.new(pt_3d(x1, yi1, +vp))
        b2, b3 = bm_v.verts.new(pt_3d(xo1, yo1, +vp)), bm_v.verts.new(pt_3d(xo0, yo0, +vp))
        for q in [(f0, f1, f2, f3), (b1, b0, b3, b2), (f0, b0, b1, f1), (f3, f2, b2, b3)]:
            try:
                bm_v.faces.new(q)
            except ValueError:
                pass

        sx0 = clamp(xo0, -r - 0.02, r + 0.02)
        sx1 = clamp(xo1, -r - 0.02, r + 0.02)
        sy0 = min(yo0, top_y - 0.02)
        sy1 = min(yo1, top_y - 0.02)
        sf0, sf1 = bm_s.verts.new(pt_3d(sx0, sy0, -half_t)), bm_s.verts.new(pt_3d(sx1, sy1, -half_t))
        sf2, sf3 = bm_s.verts.new(pt_3d(sx1, top_y, -half_t)), bm_s.verts.new(pt_3d(sx0, top_y, -half_t))
        sb0, sb1 = bm_s.verts.new(pt_3d(sx0, sy0, +half_t)), bm_s.verts.new(pt_3d(sx1, sy1, +half_t))
        sb2, sb3 = bm_s.verts.new(pt_3d(sx1, top_y, +half_t)), bm_s.verts.new(pt_3d(sx0, top_y, +half_t))
        for q in [(sf0, sf1, sf2, sf3), (sb1, sb0, sb3, sb2), (sf3, sf2, sb2, sb3)]:
            try:
                bm_s.faces.new(q)
            except ValueError:
                pass

    merge_bm(dst, bm_v, mat_voussoir)
    merge_bm(dst, bm_s, mat_spandrel)


def add_tj_gable_block(dst, x0, x1, z0, z1, y_base, wall_h, ridge_extra, ridge_axis="x",
                       wall_mat=MAT_LIMESTONE, roof_mat=MAT_ROOF_TILE):
    """Crisp Romano-British ashlar building block with weathered plinth, frieze cornice, gables & terracotta roof."""
    ax0, ax1 = min(x0, x1), max(x0, x1)
    az0, az1 = min(z0, z1), max(z0, z1)
    # Plinth + main limestone body + molded frieze cornice
    add_tj_box(dst, ax0 - 0.12, ax1 + 0.12, y_base - 0.30, y_base + 0.45, az0 - 0.12, az1 + 0.12, MAT_WEATHERED)
    add_tj_box(dst, ax0, ax1, y_base + 0.45, y_base + wall_h, az0, az1, wall_mat)
    add_tj_box(dst, ax0 - 0.14, ax1 + 0.14, y_base + wall_h, y_base + wall_h + 0.34, az0 - 0.14, az1 + 0.14, MAT_FRIEZE)

    y_eave = y_base + wall_h + 0.30
    y_ridge = y_eave + ridge_extra
    ov = 0.44

    if ridge_axis == "x":
        zm = 0.5 * (az0 + az1)
        # Triangular limestone gable ends (solid prism from ax0 to ax1)
        bm_g = bmesh.new()
        a0, a1, a2 = bm_g.verts.new(tj(ax0, y_eave, az0)), bm_g.verts.new(tj(ax0, y_eave, az1)), bm_g.verts.new(tj(ax0, y_ridge, zm))
        b0, b1, b2 = bm_g.verts.new(tj(ax1, y_eave, az0)), bm_g.verts.new(tj(ax1, y_eave, az1)), bm_g.verts.new(tj(ax1, y_ridge, zm))
        for q in [(a0, a1, a2), (b1, b0, b2), (a0, b0, b2, a2), (a2, b2, b1, a1), (a1, b1, b0, a0)]:
            bm_g.faces.new(q)
        merge_bm(dst, bm_g, wall_mat)
        # Terracotta pitched roof slopes + ridge beam
        add_tj_sloped_roof_z(dst, ax0 - ov, ax1 + ov, az0 - ov, zm, y_eave - 0.08, y_ridge + 0.16, 0.22, roof_mat)
        add_tj_sloped_roof_z(dst, ax0 - ov, ax1 + ov, zm, az1 + ov, y_ridge + 0.16, y_eave - 0.08, 0.22, roof_mat)
        add_tj_box(dst, ax0 - ov - 0.04, ax1 + ov + 0.04, y_ridge + 0.04, y_ridge + 0.28, zm - 0.18, zm + 0.18, roof_mat)
    else:
        xm = 0.5 * (ax0 + ax1)
        bm_g = bmesh.new()
        a0, a1, a2 = bm_g.verts.new(tj(ax0, y_eave, az0)), bm_g.verts.new(tj(ax1, y_eave, az0)), bm_g.verts.new(tj(xm, y_ridge, az0))
        b0, b1, b2 = bm_g.verts.new(tj(ax0, y_eave, az1)), bm_g.verts.new(tj(ax1, y_eave, az1)), bm_g.verts.new(tj(xm, y_ridge, az1))
        for q in [(a0, a2, a1), (b0, b1, b2), (a0, b0, b2, a2), (a2, b2, b1, a1), (a1, b1, b0, a0)]:
            bm_g.faces.new(q)
        merge_bm(dst, bm_g, wall_mat)
        add_tj_sloped_roof_x(dst, ax0 - ov, xm, az0 - ov, az1 + ov, y_eave - 0.08, y_ridge + 0.16, 0.22, roof_mat)
        add_tj_sloped_roof_x(dst, xm, ax1 + ov, az0 - ov, az1 + ov, y_ridge + 0.16, y_eave - 0.08, 0.22, roof_mat)
        add_tj_box(dst, xm - 0.18, xm + 0.18, y_ridge + 0.04, y_ridge + 0.28, az0 - ov - 0.04, az1 + ov + 0.04, roof_mat)


# ==============================================================================
# PART 1: SCULPTED 250m-RADIUS SOMERSET / COTSWOLD VALLEY TERRAIN + CUTOUT
# ==============================================================================

def _build_graded_axis_v2(anchors, dense_bands, lo=-WORLD_HALF, hi=WORLD_HALF):
    """
    Constructs a smooth ~100-interval coordinate axis over [-250..+250]:
      - Fine ~3.0m spacing inside dense_bands (River Avon channel & sanctuary rim)
      - Medium ~5.4m spacing across the walled Roman town
      - Smooth ~9.5m spacing on the distant rolling Cotswold hills
      - Snapped EXACTLY to architectural cutout anchors!
    """
    coords = []
    cur = lo
    while cur < hi - 1.0:
        coords.append(cur)
        in_dense = any(b0 <= cur <= b1 for (b0, b1) in dense_bands)
        in_town = -112.0 <= cur <= 112.0
        if in_dense:
            step = 3.05
        elif in_town:
            step = 5.4
        else:
            t_far = smoothstep(115.0, 240.0, abs(cur))
            step = 5.8 + 5.6 * t_far
        cur += step
    coords.append(hi)

    merged = sorted(set(coords))
    for a in anchors:
        merged = [v for v in merged if (abs(v - a) >= 1.15 or any(abs(v - b) < 1e-4 for b in anchors))]
        if not any(abs(v - a) < 1e-4 for v in merged):
            merged.append(a)
    merged.sort()
    return merged


def build_somerset_terrain(dst: bmesh.types.BMesh):
    x_anchors = [CUTOUT_X0, CUTOUT_X1, 102.0, 116.0, 132.0, 148.0]
    z_anchors = [CUTOUT_Z0, CUTOUT_Z1, -108.0, -36.0, 82.0, 132.0, 148.0]

    # Fine resolution bands around the River Avon horseshoe bend & sanctuary rim
    xs = _build_graded_axis_v2(x_anchors, dense_bands=[(104.0, 158.0), (-60.0, -48.0), (30.0, 44.0)])
    zs = _build_graded_axis_v2(z_anchors, dense_bands=[(112.0, 170.0), (-62.0, -48.0), (16.0, 30.0)])
    nx, nz = len(xs), len(zs)

    bm = bmesh.new()
    grid_v = [[None] * nz for _ in range(nx)]
    grid_d = [[0.0] * nz for _ in range(nx)]

    # Riverbank-to-meadow contour target (gives a rich ~3.0m mossy shoulder above water at d≈12.8m)
    BANK_CONTOUR_D = 15.8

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
            # Never relax vertices on the world perimeter OR on/near the exact sanctuary cutout border!
            on_cutout_guard = (
                (CUTOUT_X0 - 4.0 <= vx <= CUTOUT_X1 + 4.0)
                and (CUTOUT_Z0 - 4.0 <= vz <= CUTOUT_Z1 + 4.0)
            )
            if 0 < ix < nx - 1 and 0 < iz < nz - 1 and not on_cutout_guard:
                d0, side0, _, _, tx0, tz0, _ = query_river_distance(vx, vz)
                clear_bridge = not (vx > 105.0 and abs(vz + 36.0) < 10.0)
                clear_quay = not (side0 > 0.0 and vx > 105.0 and -12.0 <= vz <= 20.0)
                if clear_bridge and clear_quay and abs(d0 - BANK_CONTOUR_D) < 2.2:
                    sign_out = 1.0 if side0 >= 0.0 else -1.0
                    out_x = (-tz0) * sign_out
                    out_z = tx0 * sign_out
                    cell_lim = 0.34 * min(dx_local, dz_local)
                    shift = clamp((BANK_CONTOUR_D - d0) * 0.80, -cell_lim, cell_lim)
                    vx += out_x * shift
                    vz += out_z * shift

            y, d = terrain_height_and_river(vx, vz)
            grid_v[ix][iz] = bm.verts.new(tj(vx, y, vz))
            grid_d[ix][iz] = d

    kept_quads = 0
    cut_quads = 0
    for ix in range(nx - 1):
        x0, x1 = xs[ix], xs[ix + 1]
        cx = 0.5 * (x0 + x1)
        for iz in range(nz - 1):
            z0, z1 = zs[iz], zs[iz + 1]
            cz = 0.5 * (z0 + z1)

            # EXACT rectangular sanctuary cutout: X [-54.2..+36.8], Z [-56.2..+22.8]
            if CUTOUT_X0 < cx < CUTOUT_X1 and CUTOUT_Z0 < cz < CUTOUT_Z1:
                cut_quads += 1
                continue

            v00 = grid_v[ix][iz]
            v10 = grid_v[ix + 1][iz]
            v11 = grid_v[ix + 1][iz + 1]
            v01 = grid_v[ix][iz + 1]
            d00, d10, d11, d01 = grid_d[ix][iz], grid_d[ix + 1][iz], grid_d[ix + 1][iz + 1], grid_d[ix][iz + 1]

            # Diagonal split along BANK_CONTOUR_D for razor-smooth curved riverbanks!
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
                if (in_flags[0] == in_flags[2]) and (in_flags[1] != in_flags[3]):
                    tris_def = [
                        ((v00, v01, v11), (d00 + d01 + d11) / 3.0),
                        ((v00, v11, v10), (d00 + d11 + d10) / 3.0),
                    ]
                else:
                    tris_def = [
                        ((v00, v01, v10), (d00 + d01 + d10) / 3.0),
                        ((v01, v11, v10), (d01 + d11 + d10) / 3.0),
                    ]
                for tv, dm in tris_def:
                    try:
                        f = bm.faces.new(tv)
                        f.material_index = MAT_RIVERBANK if dm < BANK_CONTOUR_D else MAT_GRASS
                    except ValueError:
                        pass
                kept_quads += 1

    # Purge every orphaned vertex strictly inside the sanctuary cutout!
    orphans = [v for v in bm.verts if len(v.link_faces) == 0]
    if orphans:
        bmesh.ops.delete(bm, geom=orphans, context="VERTS")

    # Verify ZERO terrain vertices inside the sanctuary cutout!
    bad_verts = []
    for v in bm.verts:
        vx, vz = v.co.x, -v.co.y  # Blender -> Three.js XZ
        if VERIFY_X0 < vx < VERIFY_X1 and VERIFY_Z0 < vz < VERIFY_Z1:
            bad_verts.append((vx, vz))
    assert len(bad_verts) == 0, f"Terrain vertices clipped sanctuary cutout: {bad_verts[:5]}"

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
    print(f"[TERRAIN] Grid {nx-1}x{nz-1} | kept {kept_quads} quads | cut {cut_quads} cutout quads | 0 verts in cutout!")


# ==============================================================================
# PART 2: MONUMENTAL 3-ARCH BATH-STONE ROMAN BRIDGE (X = +116..+148, Z = -36)
# ==============================================================================

BRIDGE_Z = -36.0
BRIDGE_X0 = 116.0
BRIDGE_X1 = 148.0
BRIDGE_MID_X = 132.0


def bridge_deck_y(x: float) -> float:
    """Graceful arched Roman carriageway profile from -0.02 at abutments to +1.76 at crown."""
    u = clamp((x - BRIDGE_MID_X) / 16.0, -1.0, 1.0)
    return -0.02 + 1.78 * (1.0 - u * u)


def build_roman_bridge(dst: bmesh.types.BMesh):
    zc = BRIDGE_Z
    road_half = 3.20
    parapet_t = 0.50
    bridge_half = road_half + parapet_t  # 3.70m -> total width 7.40m
    z_n, z_s = zc - bridge_half, zc + bridge_half

    # 3 monumental semicircular arches spanning River Avon (water Y = -2.40, bed Y = -4.60)
    arches = [
        (120.80, 3.85, -3.05),  # West arch:   X[116.95..124.65], crown Y = +0.80
        (132.00, 4.55, -2.95),  # Center arch: X[127.45..136.55], crown Y = +1.60
        (143.20, 3.85, -3.05),  # East arch:   X[139.35..147.05], crown Y = +0.80
    ]

    def add_sloped_pier_block(x0, x1, y_bot, mat_idx=MAT_LIMESTONE):
        yt0 = bridge_deck_y(x0) - 0.04
        yt1 = bridge_deck_y(x1) - 0.04
        bm_p = bmesh.new()
        v = [
            bm_p.verts.new(tj(x0, y_bot, z_n)), bm_p.verts.new(tj(x1, y_bot, z_n)),
            bm_p.verts.new(tj(x1, y_bot, z_s)), bm_p.verts.new(tj(x0, y_bot, z_s)),
            bm_p.verts.new(tj(x0, yt0, z_n)),   bm_p.verts.new(tj(x1, yt1, z_n)),
            bm_p.verts.new(tj(x1, yt1, z_s)),   bm_p.verts.new(tj(x0, yt0, z_s)),
        ]
        for q in [
            (v[4], v[7], v[6], v[5]), (v[0], v[1], v[2], v[3]),
            (v[0], v[4], v[5], v[1]), (v[2], v[6], v[7], v[3]),
            (v[0], v[3], v[7], v[4]), (v[1], v[5], v[6], v[2]),
        ]:
            bm_p.faces.new(q)
        merge_bm(dst, bm_p, mat_idx)

    # 1. Deep-founded Abutments & Splayed Retaining Wing Walls
    add_tj_box(dst, 113.5, 116.95, -5.10, -2.55, z_n - 0.16, z_s + 0.16, MAT_WEATHERED)
    add_sloped_pier_block(113.5, 116.95, -2.55, MAT_LIMESTONE)
    add_tj_box(dst, 147.05, 150.5, -5.10, -2.55, z_n - 0.16, z_s + 0.16, MAT_WEATHERED)
    add_sloped_pier_block(147.05, 150.5, -2.55, MAT_LIMESTONE)

    for sign_z in (-1.0, 1.0):
        w_pts = [
            (116.5, zc + sign_z * (bridge_half - 0.10)),
            (116.5, zc + sign_z * (bridge_half + 0.58)),
            (112.0, zc + sign_z * (bridge_half + 2.10)),
            (112.0, zc + sign_z * (bridge_half + 1.38)),
        ]
        add_tj_quad_prism(dst, w_pts, -3.90, 0.76, MAT_LIMESTONE)
        add_tj_quad_prism(dst, w_pts, 0.76, 0.92, MAT_WEATHERED)
        e_pts = [
            (147.5, zc + sign_z * (bridge_half - 0.10)),
            (147.5, zc + sign_z * (bridge_half + 0.58)),
            (152.0, zc + sign_z * (bridge_half + 2.10)),
            (152.0, zc + sign_z * (bridge_half + 1.38)),
        ]
        add_tj_quad_prism(dst, e_pts, -3.90, 0.76, MAT_LIMESTONE)
        add_tj_quad_prism(dst, e_pts, 0.76, 0.92, MAT_WEATHERED)

    # 2. Two Massive River Piers with Triangular Cutwaters & Engaged Pilasters
    for px0, px1 in [(124.65, 127.45), (136.55, 139.35)]:
        px = 0.5 * (px0 + px1)
        pw = 0.5 * (px1 - px0)  # 1.40m
        add_tj_box(dst, px0 - 0.26, px1 + 0.26, -5.20, -2.50, z_n - 0.26, z_s + 0.26, MAT_WEATHERED)
        add_sloped_pier_block(px0, px1, -2.50, MAT_LIMESTONE)
        add_tj_box(dst, px0 - 0.15, px1 + 0.15, -3.12, -2.85, z_n - 0.10, z_s + 0.10, MAT_WEATHERED)

        y_pil_top = bridge_deck_y(px) - 0.04
        for sign_z in (-1.0, 1.0):
            base_z = zc + sign_z * bridge_half
            tip_z_plinth = zc + sign_z * (bridge_half + 2.85)
            tip_z_body = zc + sign_z * (bridge_half + 2.40)
            add_tj_quad_prism(
                dst,
                [(px - pw - 0.20, base_z), (px + pw + 0.20, base_z), (px, tip_z_plinth)],
                -5.20, -2.25, MAT_WEATHERED,
            )
            add_tj_quad_prism(
                dst,
                [(px - pw, base_z), (px + pw, base_z), (px, tip_z_body)],
                -2.25, -0.35, MAT_LIMESTONE,
            )
            bm_cap = bmesh.new()
            v0 = bm_cap.verts.new(tj(px - pw - 0.08, -0.35, base_z))
            v1 = bm_cap.verts.new(tj(px + pw + 0.08, -0.35, base_z))
            v2 = bm_cap.verts.new(tj(px, -0.35, tip_z_body + sign_z * 0.10))
            vt = bm_cap.verts.new(tj(px, 0.72, base_z + sign_z * 0.18))
            for tri in [(v0, v1, v2), (v0, v2, vt), (v2, v1, vt), (v1, v0, vt)]:
                bm_cap.faces.new(tri)
            merge_bm(dst, bm_cap, MAT_WEATHERED)

            add_tj_box(
                dst, px - 0.52, px + 0.52, -0.20, y_pil_top,
                base_z if sign_z > 0 else base_z - 0.24,
                base_z + 0.24 if sign_z > 0 else base_z,
                MAT_LIMESTONE,
            )

    # 3. Three Full-Width Semicircular Barrel-Vault Arches, Spandrels & Proud Archivolts
    segs = 14
    for ax, r, sy in arches:
        v_th = 0.54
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

            n0, n1 = bm_soffit.verts.new(tj(x0, yi0, z_n)), bm_soffit.verts.new(tj(x1, yi1, z_n))
            sv0, sv1 = bm_soffit.verts.new(tj(x0, yi0, z_s)), bm_soffit.verts.new(tj(x1, yi1, z_s))
            no0, no1 = bm_soffit.verts.new(tj(xo0, yo0, z_n + 0.02)), bm_soffit.verts.new(tj(xo1, yo1, z_n + 0.02))
            so0, so1 = bm_soffit.verts.new(tj(xo0, yo0, z_s - 0.02)), bm_soffit.verts.new(tj(xo1, yo1, z_s - 0.02))
            for q in [(n0, sv0, sv1, n1), (no0, no1, so1, so0)]:
                try:
                    bm_soffit.faces.new(q)
                except ValueError:
                    pass

            for sign_z, z_face in ((-1.0, z_n), (1.0, z_s)):
                z_base = z_face + sign_z * 0.01
                is_key = (i == segs // 2 - 1) or (i == segs // 2)
                k_extra = 0.16 if is_key else 0.0
                z_p = z_face + sign_z * (0.20 if is_key else 0.14)
                kx0, kx1 = ax - (r + v_th + k_extra) * c0, ax - (r + v_th + k_extra) * c1
                ky0, ky1 = sy + (r + v_th + k_extra) * s0, sy + (r + v_th + k_extra) * s1

                fi0, fi1 = bm_archivolt.verts.new(tj(x0, yi0, z_base)), bm_archivolt.verts.new(tj(x1, yi1, z_base))
                fo0, fo1 = bm_archivolt.verts.new(tj(kx0, ky0, z_base)), bm_archivolt.verts.new(tj(kx1, ky1, z_base))
                pi0, pi1 = bm_archivolt.verts.new(tj(x0, yi0, z_p)), bm_archivolt.verts.new(tj(x1, yi1, z_p))
                po0, po1 = bm_archivolt.verts.new(tj(kx0, ky0, z_p)), bm_archivolt.verts.new(tj(kx1, ky1, z_p))
                for q in [
                    (pi0, pi1, po1, po0), (fi0, pi0, pi1, fi1),
                    (fo0, fo1, po1, po0), (fi0, fo0, po0, pi0), (fi1, pi1, po1, fo1),
                ]:
                    try:
                        bm_archivolt.faces.new(q)
                    except ValueError:
                        pass

            yd0, yd1 = bridge_deck_y(x0) - 0.04, bridge_deck_y(x1) - 0.04
            yl0, yl1 = min(yi0, yd0 - 0.06), min(yi1, yd1 - 0.06)
            sn0, sn1 = bm_spandrel.verts.new(tj(x0, yl0, z_n)), bm_spandrel.verts.new(tj(x1, yl1, z_n))
            sn2, sn3 = bm_spandrel.verts.new(tj(x1, yd1, z_n)), bm_spandrel.verts.new(tj(x0, yd0, z_n))
            ss0, ss1 = bm_spandrel.verts.new(tj(x0, yl0, z_s)), bm_spandrel.verts.new(tj(x1, yl1, z_s))
            ss2, ss3 = bm_spandrel.verts.new(tj(x1, yd1, z_s)), bm_spandrel.verts.new(tj(x0, yd0, z_s))
            for q in [(sn0, sn1, sn2, sn3), (ss1, ss0, ss3, ss2), (sn3, sn2, ss2, ss3)]:
                try:
                    bm_spandrel.faces.new(q)
                except ValueError:
                    pass

        merge_bm(dst, bm_soffit, MAT_WEATHERED)
        merge_bm(dst, bm_archivolt, MAT_WEATHERED)
        merge_bm(dst, bm_spandrel, MAT_LIMESTONE)

    # 4. Arched Cobbled Carriageway, Wheel-Guard Curbs, Stringcourse & Parapets
    deck_segs = 22
    xs_deck = [BRIDGE_X0 + (BRIDGE_X1 - BRIDGE_X0) * (k / deck_segs) for k in range(deck_segs + 1)]
    bm_road, bm_curb, bm_frieze, bm_para, bm_cope = (bmesh.new() for _ in range(5))

    def add_arched_extrusion(bm_t, xs_list, z_lo, z_hi, y_bot_fn, y_top_fn):
        for k in range(len(xs_list) - 1):
            x0, x1 = xs_list[k], xs_list[k + 1]
            yb0, yt0 = y_bot_fn(x0), y_top_fn(x0)
            yb1, yt1 = y_bot_fn(x1), y_top_fn(x1)
            v00, v10 = bm_t.verts.new(tj(x0, yb0, z_lo)), bm_t.verts.new(tj(x1, yb1, z_lo))
            v11, v01 = bm_t.verts.new(tj(x1, yb1, z_hi)), bm_t.verts.new(tj(x0, yb0, z_hi))
            t00, t10 = bm_t.verts.new(tj(x0, yt0, z_lo)), bm_t.verts.new(tj(x1, yt1, z_lo))
            t11, t01 = bm_t.verts.new(tj(x1, yt1, z_hi)), bm_t.verts.new(tj(x0, yt0, z_hi))
            for q in [(t00, t01, t11, t10), (v00, v10, v11, v01), (v00, t00, t10, v10), (v11, t11, t01, v01)]:
                try:
                    bm_t.faces.new(q)
                except ValueError:
                    pass
            if k == 0:
                bm_t.faces.new((v01, t01, t00, v00))
            if k == len(xs_list) - 2:
                bm_t.faces.new((v10, t10, t11, v11))

    add_arched_extrusion(bm_road, xs_deck, zc - road_half, zc + road_half,
                         lambda x: bridge_deck_y(x) - 0.14, lambda x: bridge_deck_y(x) + 0.02)
    for sign_z in (-1.0, 1.0):
        c0, c1 = zc + sign_z * (road_half - 0.44), zc + sign_z * road_half
        add_arched_extrusion(bm_curb, xs_deck, min(c0, c1), max(c0, c1),
                             lambda x: bridge_deck_y(x) - 0.02, lambda x: bridge_deck_y(x) + 0.16)
        s0, s1 = zc + sign_z * (bridge_half - 0.10), zc + sign_z * (bridge_half + 0.24)
        add_arched_extrusion(bm_frieze, xs_deck, min(s0, s1), max(s0, s1),
                             lambda x: bridge_deck_y(x) - 0.30, lambda x: bridge_deck_y(x) + 0.04)
        p0, p1 = zc + sign_z * road_half, zc + sign_z * bridge_half
        add_arched_extrusion(bm_para, xs_deck, min(p0, p1), max(p0, p1),
                             lambda x: bridge_deck_y(x), lambda x: bridge_deck_y(x) + 0.88)
        k0, k1 = zc + sign_z * (road_half - 0.06), zc + sign_z * (bridge_half + 0.08)
        add_arched_extrusion(bm_cope, xs_deck, min(k0, k1), max(k0, k1),
                             lambda x: bridge_deck_y(x) + 0.88, lambda x: bridge_deck_y(x) + 1.02)

    merge_bm(dst, bm_road, MAT_COBBLE)
    merge_bm(dst, bm_curb, MAT_WEATHERED)
    merge_bm(dst, bm_frieze, MAT_FRIEZE)
    merge_bm(dst, bm_para, MAT_LIMESTONE)
    merge_bm(dst, bm_cope, MAT_WEATHERED)

    # 5. Four Corner Terminal Bridge Bollards / Pedestals
    for ex in (BRIDGE_X0 - 0.40, BRIDGE_X1 + 0.40):
        ey = bridge_deck_y(ex)
        for sign_z in (-1.0, 1.0):
            pz = zc + sign_z * (road_half + 0.25)
            add_tj_box(dst, ex - 0.46, ex + 0.46, ey - 0.36, ey + 1.24, pz - 0.46, pz + 0.46, MAT_LIMESTONE)
            add_tj_box(dst, ex - 0.52, ex + 0.52, ey + 1.24, ey + 1.40, pz - 0.52, pz + 0.52, MAT_FRIEZE)
            add_tj_cyl(dst, ex, ey + 1.40, ey + 1.70, pz, 0.28, 0.08, 8, MAT_WEATHERED)


# ==============================================================================
# PART 3: COBBLED ROMAN STREETS, RING ROAD, DECUMANUS, CARDO & FOSSE WAY
# ==============================================================================

def _build_draped_road_ribbon(dst, pts_xyz_n, half_w: float, curb_w: float = 0.42):
    bm_road = bmesh.new()
    bm_curb = bmesh.new()

    def emit_strip(bm_t, off_lo, off_hi, dy_bot, dy_top):
        for i in range(len(pts_xyz_n) - 1):
            x0, y0, z0, nx0, nz0 = pts_xyz_n[i]
            x1, y1, z1, nx1, nz1 = pts_xyz_n[i + 1]
            p0l_t = bm_t.verts.new(tj(x0 + nx0 * off_lo, y0 + dy_top, z0 + nz0 * off_lo))
            p0r_t = bm_t.verts.new(tj(x0 + nx0 * off_hi, y0 + dy_top, z0 + nz0 * off_hi))
            p1r_t = bm_t.verts.new(tj(x1 + nx1 * off_hi, y1 + dy_top, z1 + nz1 * off_hi))
            p1l_t = bm_t.verts.new(tj(x1 + nx1 * off_lo, y1 + dy_top, z1 + nz1 * off_lo))
            p0l_b = bm_t.verts.new(tj(x0 + nx0 * off_lo, y0 + dy_bot, z0 + nz0 * off_lo))
            p0r_b = bm_t.verts.new(tj(x0 + nx0 * off_hi, y0 + dy_bot, z0 + nz0 * off_hi))
            p1r_b = bm_t.verts.new(tj(x1 + nx1 * off_hi, y1 + dy_bot, z1 + nz1 * off_hi))
            p1l_b = bm_t.verts.new(tj(x1 + nx1 * off_lo, y1 + dy_bot, z1 + nz1 * off_lo))
            for q in [
                (p0l_t, p0r_t, p1r_t, p1l_t),
                (p0l_b, p0l_t, p1l_t, p1l_b),
                (p0r_t, p0r_b, p1r_b, p1r_t),
            ]:
                try:
                    bm_t.faces.new(q)
                except ValueError:
                    pass

    emit_strip(bm_road, -half_w, +half_w, -0.45, 0.0)
    emit_strip(bm_curb, -half_w - curb_w, -half_w, -0.50, 0.13)
    emit_strip(bm_curb, +half_w, +half_w + curb_w, -0.50, 0.13)
    merge_bm(dst, bm_road, MAT_COBBLE)
    merge_bm(dst, bm_curb, MAT_WEATHERED)


def _add_flat_roman_street(dst, x0, x1, z0, z1, axis: str, sidewalks=True, y_top=-0.02):
    """Flat town cobbled street with raised Bath-stone curbstones & optional flagstone sidewalks."""
    ax0, ax1 = min(x0, x1), max(x0, x1)
    az0, az1 = min(z0, z1), max(z0, z1)
    add_tj_box(dst, ax0, ax1, -0.26, y_top, az0, az1, MAT_COBBLE)
    if axis == "x":
        for s in (-1.0, 1.0):
            cz = az0 if s < 0 else az1
            c0, c1 = min(cz, cz + s * 0.40), max(cz, cz + s * 0.40)
            add_tj_box(dst, ax0, ax1, -0.26, y_top + 0.11, c0, c1, MAT_WEATHERED)
            if sidewalks:
                f0, f1 = min(cz + s * 0.40, cz + s * 1.45), max(cz + s * 0.40, cz + s * 1.45)
                add_tj_box(dst, ax0, ax1, -0.26, y_top - 0.01, f0, f1, MAT_FLAGSTONE)
    else:
        for s in (-1.0, 1.0):
            cx = ax0 if s < 0 else ax1
            c0, c1 = min(cx, cx + s * 0.40), max(cx, cx + s * 0.40)
            add_tj_box(dst, c0, c1, -0.26, y_top + 0.11, az0, az1, MAT_WEATHERED)
            if sidewalks:
                f0, f1 = min(cx + s * 0.40, cx + s * 1.45), max(cx + s * 0.40, cx + s * 1.45)
                add_tj_box(dst, f0, f1, -0.26, y_top - 0.01, az0, az1, MAT_FLAGSTONE)


def build_roman_street_network(dst: bmesh.types.BMesh):
    # 0. Exterior Precinct Flagstone Gasket & Notch Aprons (Y = -0.09, strictly outside all rooms/pools/hypocausts!)
    #    Matched against measured sibling v2 GLB bounding boxes -> ZERO horizon cracks, ZERO Z-fighting!
    add_tj_box(dst, -13.6,  36.8, -0.34, -0.09, -56.2, -52.0, MAT_FLAGSTONE)  # North of NE Plaza
    add_tj_box(dst,  28.0,  36.8, -0.34, -0.09, -52.0, -13.2, MAT_FLAGSTONE)  # East of NE Plaza, North of East Baths
    add_tj_box(dst, -54.2, -44.0, -0.34, -0.09, -24.2,  22.8, MAT_FLAGSTONE)  # West of West Baths
    add_tj_box(dst, -44.0, -25.1, -0.34, -0.09,  14.8,  22.8, MAT_FLAGSTONE)  # South of West Baths / Hypocaust
    add_tj_box(dst, -44.0, -35.3, -0.34, -0.09,  12.2,  14.8, MAT_FLAGSTONE)  # SW outer corner West of SW Hypocaust stair
    add_tj_box(dst, -32.1, -25.1, -0.34, -0.09,  12.3,  14.8, MAT_FLAGSTONE)  # SW outer corner South of Circular Laconicum
    add_tj_box(dst, -44.0, -39.6, -0.34, -0.09,   4.2,  12.2, MAT_FLAGSTONE)  # West notch beside West Caldarium
    add_tj_box(dst, -44.0, -32.6, -0.34, -0.09, -11.6,  -4.2, MAT_FLAGSTONE)  # NW notch North of Far-West Bath
    add_tj_box(dst, -44.0, -26.0, -0.34, -0.09, -24.2, -11.6, MAT_FLAGSTONE)  # Between Temple & West Baths
    add_tj_box(dst, -25.1,  28.5, -0.34, -0.09,  20.9,  22.8, MAT_FLAGSTONE)  # South of South Gym
    #    Cutout perimeter retaining kerb right outside the cutout edge (zero horizon cracks on all 4 sides!)
    add_tj_box(dst, CUTOUT_X0 - 0.55, CUTOUT_X0, -0.45, -0.05, CUTOUT_Z0 - 0.55, CUTOUT_Z1 + 0.55, MAT_WEATHERED)
    add_tj_box(dst, CUTOUT_X1, CUTOUT_X1 + 0.55, -0.45, -0.05, CUTOUT_Z0 - 0.55, CUTOUT_Z1 + 0.55, MAT_WEATHERED)
    add_tj_box(dst, CUTOUT_X0, CUTOUT_X1, -0.45, -0.05, CUTOUT_Z0 - 0.55, CUTOUT_Z0, MAT_WEATHERED)
    add_tj_box(dst, CUTOUT_X0, CUTOUT_X1, -0.45, -0.05, CUTOUT_Z1, CUTOUT_Z1 + 0.55, MAT_WEATHERED)

    # 1. Perimeter Cobbled Sanctuary Ring Road (Y = -0.025, framing all 4 flanks of the Aquae Sulis complex!)
    add_tj_box(dst, -60.2,  42.8, -0.26, -0.025, -62.2, -56.4, MAT_COBBLE)
    add_tj_box(dst, -60.2,  42.8, -0.26, -0.025,  23.0,  28.8, MAT_COBBLE)
    add_tj_box(dst, -60.2, -54.4, -0.26, -0.025, -56.4,  23.0, MAT_COBBLE)
    add_tj_box(dst,  37.0,  42.8, -0.26, -0.025, -56.4,  23.0, MAT_COBBLE)
    # Outer ring road curbs (broken cleanly at the 4 cardinal street junctions)
    for (x0, x1) in [(-60.6, 2.4), (9.6, 43.2)]:
        add_tj_box(dst, x0, x1, -0.26, 0.08, -62.6, -62.2, MAT_WEATHERED)
    for (x0, x1) in [(-60.6, -11.2), (-4.8, 43.2)]:
        add_tj_box(dst, x0, x1, -0.26, 0.08,  28.8,  29.2, MAT_WEATHERED)
    for (z0, z1) in [(-62.6, -21.2), (-14.8, 29.2)]:
        add_tj_box(dst, -60.6, -60.2, -0.26, 0.08, z0, z1, MAT_WEATHERED)
    for (z0, z1) in [(-62.6, -39.6), (-32.4, 29.2)]:
        add_tj_box(dst,  42.8,  43.2, -0.26, 0.08, z0, z1, MAT_WEATHERED)

    # 2. East-West Decumanus / Fosse Way Approach (X = +28.0..+116.2, Z = -36.0)
    _add_flat_roman_street(dst, 28.0, 37.0, -39.1, -32.9, "x", sidewalks=False, y_top=-0.015)
    _add_flat_roman_street(dst, 42.8, 99.0, -39.2, -32.8, "x", sidewalks=True, y_top=-0.015)
    _add_flat_roman_street(dst, 99.0, 116.2, -39.2, -32.8, "x", sidewalks=False, y_top=-0.015)

    # 3. North-South Cardo (X = +6.0, Z = -52.0..-108.0) -> North Town Gate -> Walcot!
    #    Ceremonial 1-step transition down to Lower North Plaza (Y = -0.18 at Z = -52.0)
    add_tj_box(dst, 3.0, 9.0, -0.28, -0.10, -52.6, -52.0, MAT_WEATHERED)
    _add_flat_roman_street(dst, 3.0, 9.0, -56.4, -52.6, "z", sidewalks=False, y_top=-0.015)
    _add_flat_roman_street(dst, 2.9, 9.1, -109.0, -62.2, "z", sidewalks=True, y_top=-0.015)

    # 4. South Road (X = -8.0, Z = +28.8..+83.0 intra-mural; draped beyond South Gate!)
    _add_flat_roman_street(dst, -10.8, -5.2, 28.8, 83.0, "z", sidewalks=True, y_top=-0.015)

    # 5. West Road (Z = -18.0, X = -60.2..-105.0) -> West Town Gate -> Mendip Hills
    _add_flat_roman_street(dst, -105.0, -60.2, -20.8, -15.2, "x", sidewalks=True, y_top=-0.015)

    # 6. Riverside Wharf Spur Road (outside East Town Wall: X = +108.8, Z = -32.8..-6.5)
    _add_flat_roman_street(dst, 106.8, 111.0, -32.8, -8.5, "z", sidewalks=False, y_top=-0.025)
    #    Flagstone wharf forecourt cleanly stopping at X = 112.9 (ZERO coplanar overlap with Stone Quay deck at X>=113.1!)
    add_tj_box(dst, 106.5, 112.9, -0.28, -0.045, -8.5, 15.5, MAT_FLAGSTONE)

    # 7. NW Roman Theatre Approach Plaza (connecting North Ring Road & West Ring Road to Theatre front!)
    add_tj_box(dst, -68.0, -56.0, -0.26, -0.02, -74.0, -62.2, MAT_FLAGSTONE)

    # 8. Draped Extra-Mural Countryside Roman Roads Climbing the Cotswold Hills & South Avon Meadow!
    def build_hill_road(poly, half_w, anchor_end_y, anchor_len=8.0, n_seg=22):
        pts = []
        for i in range(n_seg + 1):
            frac = i / n_seg
            idx_f = frac * (len(poly) - 1)
            i0 = min(len(poly) - 2, int(idx_f))
            t = idx_f - i0
            ax, az = poly[i0]
            bx, bz = poly[i0 + 1]
            px, pz = ax + (bx - ax) * t, az + (bz - az) * t
            tx, tz = bx - ax, bz - az
            l = max(1e-6, math.hypot(tx, tz))
            nx, nz = -tz / l, tx / l
            yt, _ = terrain_height_and_river(px, pz)
            d_start = math.hypot(px - poly[0][0], pz - poly[0][1])
            w_a = 1.0 - smoothstep(0.0, anchor_len, d_start)
            yr = anchor_end_y * w_a + (yt + 0.14) * (1.0 - w_a)
            pts.append((px, yr, pz, nx, nz))
        _build_draped_road_ribbon(dst, pts, half_w, curb_w=0.40)

    build_hill_road(FOSSE_EAST_POLY, half_w=3.20, anchor_end_y=-0.015, anchor_len=7.5, n_seg=24)
    build_hill_road(WALCOT_NORTH_POLY, half_w=2.85, anchor_end_y=-0.015, anchor_len=9.0, n_seg=20)
    build_hill_road(MENDIP_WEST_POLY, half_w=2.80, anchor_end_y=-0.015, anchor_len=9.0, n_seg=20)
    build_hill_road(SOUTH_MEADOW_POLY, half_w=2.65, anchor_end_y=-0.015, anchor_len=6.0, n_seg=14)

    # 9. Roman Limestone Milestones (Miliaria) flanking the Fosse Way!
    for mx, side_s in [(64.0, -1.0), (156.0, 1.0), (186.0, -1.0), (218.0, 1.0)]:
        mz, dz_dx = sample_road_param(FOSSE_EAST_POLY, "x", mx) if mx > 148.0 else (BRIDGE_Z, 0.0)
        l = math.hypot(1.0, dz_dx)
        px = mx - (dz_dx / l) * side_s * 5.2
        pz = mz + (1.0 / l) * side_s * 5.2
        py, _ = terrain_height_and_river(px, pz)
        add_tj_box(dst, px - 0.36, px + 0.36, py - 0.25, py + 0.32, pz - 0.36, pz + 0.36, MAT_WEATHERED)
        add_tj_cyl(dst, px, py + 0.32, py + 1.80, pz, 0.22, 0.19, 8, MAT_LIMESTONE)
        add_tj_cyl(dst, px, py + 1.80, py + 1.96, pz, 0.20, 0.06, 8, MAT_LIMESTONE)


# ==============================================================================
# PART 4: 3RD-CENTURY CRENELLATED TOWN WALLS, BASTION TOWERS & 4 GATEHOUSES
# ==============================================================================

def _add_watchtower(dst, cx, cz, radius=3.4, height=8.2, roof=True):
    """Semi-octagonal / octagonal Roman bastion watchtower projecting beyond the curtain wall."""
    # Weathered chamfered plinth
    add_tj_cyl(dst, cx, -0.55, 1.15, cz, radius + 0.35, radius + 0.12, 8, MAT_WEATHERED)
    # Main Bath limestone ashlar tower drum
    add_tj_cyl(dst, cx, 1.15, height - 0.55, cz, radius, radius * 0.98, 8, MAT_LIMESTONE)
    # Carved stringcourse cornice band
    add_tj_cyl(dst, cx, height - 0.55, height - 0.15, cz, radius + 0.22, radius + 0.22, 8, MAT_FRIEZE)
    if roof:
        # Upper parapet drum + iconic Roman octagonal terracotta pyramidal roof
        add_tj_cyl(dst, cx, height - 0.15, height + 0.55, cz, radius + 0.06, radius + 0.06, 8, MAT_LIMESTONE)
        add_tj_pyramid_roof(dst, cx, cz, height + 0.52, height + 2.75, radius + 0.58, radius + 0.58, 8, 0.0, MAT_ROOF_TILE)
    else:
        add_tj_cyl(dst, cx, height - 0.15, height + 0.85, cz, radius + 0.08, radius + 0.08, 8, MAT_LIMESTONE)


def _add_roman_gatehouse(dst, gx, gz, wall_axis: str, out_sign: float):
    """
    Monumental Twin-Towered Arched Roman Town Gatehouse:
      - Twin projecting octagonal flanking guard towers (9.4m tall + pitched terracotta roofs)
      - Central semicircular arched carriageway portal (clear span 6.4m, height 6.0m)
      - Upper vaulted sentry gallery bridging the towers with terracotta gable roof!
    `wall_axis`: 'x' means wall runs East-West (North/South Gate, road along Z);
                 'z' means wall runs North-South (East/West Gate, road along X).
    """
    span_clear = 6.40
    pier_half_off = span_clear * 0.5 + 1.80  # 5.0m from gate center to each tower center
    tower_r = 2.85
    tower_h = 8.90
    gate_d = 4.20  # wall-through depth of central arch vault

    def place_box(along0, along1, perp0, perp1, y0, y1, mat_idx):
        if wall_axis == "x":
            add_tj_box(dst, gx + along0, gx + along1, y0, y1, gz + perp0 * out_sign, gz + perp1 * out_sign, mat_idx)
        else:
            add_tj_box(dst, gx + perp0 * out_sign, gx + perp1 * out_sign, y0, y1, gz + along0, gz + along1, mat_idx)

    # 1. Twin Flanking Octagonal Guard Towers (projecting 1.4m outward beyond curtain face)
    for side in (-1.0, 1.0):
        if wall_axis == "x":
            tx, tz = gx + side * pier_half_off, gz + out_sign * 1.15
        else:
            tx, tz = gx + out_sign * 1.15, gz + side * pier_half_off
        _add_watchtower(dst, tx, tz, radius=tower_r, height=tower_h, roof=True)

        # Heavy square pier inner abutment framing the carriage arch cleanly
        a0, a1 = side * (span_clear * 0.5), side * (span_clear * 0.5 + 1.55)
        place_box(min(a0, a1), max(a0, a1), -gate_d * 0.5, gate_d * 0.5, -0.45, 7.60, MAT_LIMESTONE)
        place_box(min(a0, a1) - 0.10, max(a0, a1) + 0.10, -gate_d * 0.5 - 0.10, gate_d * 0.5 + 0.10, -0.45, 0.85, MAT_WEATHERED)

    # 2. Central Semicircular Arched Portal (Clear Span 6.4m, Spring Y = 2.8m -> Crown Y = 6.0m)
    add_tj_arch_bay(
        dst, gx, gz, wall_axis,
        span_clear=span_clear, thickness=gate_d, spring_y=2.80, top_y=6.60,
        segs=10, mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_WEATHERED,
    )

    # 3. Upper Guard Gallery Chamber Bridging Twin Towers (Y = 6.60..8.60) + Terracotta Roof
    place_box(-pier_half_off + 1.0, pier_half_off - 1.0, -gate_d * 0.5 - 0.12, gate_d * 0.5 + 0.12, 6.40, 6.76, MAT_FRIEZE)
    place_box(-pier_half_off + 1.2, pier_half_off - 1.2, -gate_d * 0.5, gate_d * 0.5, 6.76, 8.55, MAT_LIMESTONE)
    # Molded upper eaves cornice
    place_box(-pier_half_off + 1.0, pier_half_off - 1.0, -gate_d * 0.5 - 0.18, gate_d * 0.5 + 0.18, 8.55, 8.88, MAT_FRIEZE)
    # Recessed sentry window piers on exterior & interior gallery facade
    for wx in (-2.0, 0.0, 2.0):
        place_box(wx - 0.48, wx + 0.48, gate_d * 0.5 - 0.04, gate_d * 0.5 + 0.16, 7.05, 8.35, MAT_WEATHERED)
    # Pitched terracotta roof over the central gatehouse gallery
    if wall_axis == "x":
        x0, x1 = gx - pier_half_off + 0.8, gx + pier_half_off - 0.8
        z0, z1 = gz - gate_d * 0.5 - 0.45, gz + gate_d * 0.5 + 0.45
        zm = gz
        add_tj_sloped_roof_z(dst, x0, x1, z0, zm, 8.80, 10.35, 0.22, MAT_ROOF_TILE)
        add_tj_sloped_roof_z(dst, x0, x1, zm, z1, 10.35, 8.80, 0.22, MAT_ROOF_TILE)
        add_tj_box(dst, x0 - 0.05, x1 + 0.05, 10.22, 10.46, zm - 0.18, zm + 0.18, MAT_ROOF_TILE)
    else:
        z0, z1 = gz - pier_half_off + 0.8, gz + pier_half_off - 0.8
        x0, x1 = gx - gate_d * 0.5 - 0.45, gx + gate_d * 0.5 + 0.45
        xm = gx
        add_tj_sloped_roof_x(dst, x0, xm, z0, z1, 8.80, 10.35, 0.22, MAT_ROOF_TILE)
        add_tj_sloped_roof_x(dst, xm, x1, z0, z1, 10.35, 8.80, 0.22, MAT_ROOF_TILE)
        add_tj_box(dst, xm - 0.18, xm + 0.18, 10.22, 10.46, z0 - 0.05, z1 + 0.05, MAT_ROOF_TILE)


def build_roman_town_walls(dst: bmesh.types.BMesh):
    """
    Builds the full 3rd-century crenellated Bath-stone polygonal fortification circuit (~685m):
      - Height 5.8m (4.6m wall-walk + 1.2m crenellated battlements with merlons & coping!)
      - 8 Corner Semi-Octagonal Bastion Watchtowers + 4 Interval Bastions
      - 4 Monumental Twin-Towered Arched Gatehouses (North, East, South, West)!
    """
    wall_t = 2.40
    walk_y = 4.60
    battlement_top = 5.80

    # Gate gaps defined per polygon edge index: (gate_pos_xz, axis, out_sign, gap_half)
    edge_gates = {
        0: ((   6.0, -108.0), "x", -1.0, 6.2),  # North Gate (Walcot)
        2: (( 102.0,  -36.0), "z", +1.0, 6.2),  # East Gate (Fosse Way / Avon Bridge)
        4: ((  -8.0,   82.0), "x", +1.0, 6.2),  # South Gate (Avon Meadow)
        6: ((-104.0,  -18.0), "z", -1.0, 6.2),  # West Gate (Mendip Road)
    }
    interval_towers = [
        ( -44.0, -108.0,  0.0, -1.0),  # North-West interval bastion
        ( 102.0,   -6.0,  1.0,  0.0),  # East-South interval bastion
        (  26.0,   82.0,  0.0,  1.0),  # South-East interval bastion
        (-104.0,    8.0, -1.0,  0.0),  # West-South interval bastion
    ]

    def emit_curtain_span(ax, az, bx, bz):
        dx, dz = bx - ax, bz - az
        seg_len = math.hypot(dx, dz)
        if seg_len < 1.0:
            return
        tx, tz = dx / seg_len, dz / seg_len
        # Outward normal for clockwise XZ polygon = (tz, -tx)
        ox, oz = tz, -tx
        mx, mz = 0.5 * (ax + bx), 0.5 * (az + bz)

        # Lower weathered stone plinth (Y = -0.55..+0.90)
        add_tj_oriented_box(dst, mx, mz, tx, tz, seg_len * 0.5, wall_t * 0.5 + 0.16, -0.55, 0.90, MAT_WEATHERED)
        # Main Bath limestone ashlar curtain wall up to wall-walk (Y = 0.90..4.60)
        add_tj_oriented_box(dst, mx, mz, tx, tz, seg_len * 0.5, wall_t * 0.5, 0.90, walk_y, MAT_LIMESTONE)
        # Projecting carved frieze stringcourse along outer wall face (Y = 4.32..4.62)
        add_tj_oriented_box(
            dst, mx + ox * (wall_t * 0.5), mz + oz * (wall_t * 0.5),
            tx, tz, seg_len * 0.5, 0.20, walk_y - 0.28, walk_y + 0.04, MAT_FRIEZE
        )
        # Flagstone patrol wall-walk deck
        add_tj_oriented_box(dst, mx, mz, tx, tz, seg_len * 0.5, wall_t * 0.5 - 0.15, walk_y, walk_y + 0.08, MAT_FLAGSTONE)
        # Rear low safety parapet along inner edge of wall-walk (Y = 4.60..5.12)
        add_tj_oriented_box(
            dst, mx - ox * (wall_t * 0.5 - 0.24), mz - oz * (wall_t * 0.5 - 0.24),
            tx, tz, seg_len * 0.5, 0.24, walk_y, walk_y + 0.52, MAT_LIMESTONE
        )
        # Continuous lower front breastwork parapet (Y = 4.60..5.05)
        front_off = wall_t * 0.5 - 0.28
        add_tj_oriented_box(
            dst, mx + ox * front_off, mz + oz * front_off,
            tx, tz, seg_len * 0.5, 0.28, walk_y, walk_y + 0.45, MAT_LIMESTONE
        )
        # Rhythmic crenellated Bath-stone merlons rising to exact 5.80m height!
        pitch = 3.20
        merlon_half = 0.92
        n_merlons = max(1, int((seg_len - 1.4) / pitch))
        if n_merlons >= 1:
            actual_pitch = (seg_len - 1.6) / n_merlons
            for m in range(n_merlons):
                s = 0.8 + (m + 0.5) * actual_pitch
                px = ax + tx * s + ox * front_off
                pz = az + tz * s + oz * front_off
                add_tj_oriented_box(dst, px, pz, tx, tz, merlon_half, 0.28, walk_y + 0.45, battlement_top - 0.10, MAT_LIMESTONE)
                add_tj_oriented_box(dst, px, pz, tx, tz, merlon_half + 0.06, 0.34, battlement_top - 0.10, battlement_top, MAT_WEATHERED)

    n = len(TOWN_WALL_POLY)
    for i in range(n):
        ax, az = TOWN_WALL_POLY[i]
        bx, bz = TOWN_WALL_POLY[(i + 1) % n]
        dx, dz = bx - ax, bz - az
        seg_len = math.hypot(dx, dz)
        tx, tz = dx / seg_len, dz / seg_len

        if i in edge_gates:
            (gx, gz), axis, out_sign, gap_half = edge_gates[i]
            s_gate = (gx - ax) * tx + (gz - az) * tz
            # Span before gatehouse
            s1 = max(0.0, s_gate - gap_half)
            emit_curtain_span(ax, az, ax + tx * s1, az + tz * s1)
            # Span after gatehouse
            s2 = min(seg_len, s_gate + gap_half)
            emit_curtain_span(ax + tx * s2, az + tz * s2, bx, bz)
            # Monumental Twin-Towered Arched Gatehouse
            _add_roman_gatehouse(dst, gx, gz, axis, out_sign)
        else:
            emit_curtain_span(ax, az, bx, bz)

    # 8 Projecting Corner Bastion Watchtowers (slightly outward along corner bisector)
    for i in range(n):
        px, pz = TOWN_WALL_POLY[i]
        prev_x, prev_z = TOWN_WALL_POLY[(i - 1) % n]
        next_x, next_z = TOWN_WALL_POLY[(i + 1) % n]
        d1x, d1z = px - prev_x, pz - prev_z
        l1 = math.hypot(d1x, d1z)
        o1x, o1z = d1z / l1, -d1x / l1
        d2x, d2z = next_x - px, next_z - pz
        l2 = math.hypot(d2x, d2z)
        o2x, o2z = d2z / l2, -d2x / l2
        bx, bz = o1x + o2x, o1z + o2z
        bl = max(1e-6, math.hypot(bx, bz))
        _add_watchtower(dst, px + (bx / bl) * 1.15, pz + (bz / bl) * 1.15, radius=3.55, height=8.40, roof=True)

    # 4 Interval Semi-Octagonal Bastion Watchtowers projecting beyond the curtain faces
    for tx, tz, ox, oz in interval_towers:
        _add_watchtower(dst, tx + ox * 1.65, tz + oz * 1.65, radius=3.05, height=7.85, roof=True)


# ==============================================================================
# PART 5: SURROUNDING ROMANO-BRITISH TOWN BUILDINGS (NW THEATRE, DOMUS, TABERNAE, MANSIO)
# ==============================================================================

def build_nw_roman_theatre(dst: bmesh.types.BMesh):
    """
    Historically hypothesized NW Roman Theatre of Aquae Sulis at (cx = -74.0, cz = -78.0):
      - Facing South-East (yaw = +38 deg toward Temple of Sulis Minerva & Sanctuary)
      - Semicircular stepped Bath-stone cavea seating tiers + radial stair aisles (scalaria)
      - Curved arcaded exterior Bath limestone drum wall with pilasters & cornice
      - Paved semicircular orchestra + colonnaded scaenae frons stage house with terracotta roof!
    """
    cx, cz = -74.0, -78.0
    # Forward direction = SE (+X, +Z) at +38 deg -> curved cavea wraps around NW!
    facing_ang = math.radians(38.0)
    fx, fz = math.cos(facing_ang), math.sin(facing_ang)   # +local_y (stage direction, SE)
    rx, rz = -fz, fx                                       # +local_x (along stage diameter)

    def t_pt(lx, ly):
        return (cx + rx * lx + fx * ly, cz + rz * lx + fz * ly)

    r_orch = 5.80
    r_out = 15.60
    segs = 14
    n_tiers = 7
    y0 = TERRACE_Y

    # 1. Semicircular Bath-Flagstone Orchestra Floor & Podium Wall (ly <= 0, behind diameter)
    orch_pts = []
    for s in range(segs + 1):
        a = math.pi * s / segs  # 0 (+rx) -> pi (-rx), curving toward -fy (NW)
        orch_pts.append(t_pt(r_orch * math.cos(a), -r_orch * math.sin(a)))
    orch_pts.append(t_pt(-r_orch, 1.4))
    orch_pts.append(t_pt( r_orch, 1.4))
    add_tj_quad_prism(dst, orch_pts, y0 - 0.25, y0 + 0.14, MAT_FLAGSTONE)

    # 2. Stepped Semicircular Stone Cavea Seating Tiers (7 crisp concentric stone steps!)
    dr = (r_out - 1.15 - r_orch) / n_tiers
    for k in range(n_tiers):
        ri = r_orch + k * dr
        ro = r_orch + (k + 1) * dr + 0.08
        yt = y0 + 0.68 + k * 0.72
        yb = y0 - 0.15 if k == 0 else (yt - 0.90)
        bm_tier = bmesh.new()
        in_b, in_t, out_b, out_t = [], [], [], []
        for s in range(segs + 1):
            a = math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            pi_xz = t_pt(ri * ca, -ri * sa)
            po_xz = t_pt(ro * ca, -ro * sa)
            in_b.append(bm_tier.verts.new(tj(pi_xz[0], yb, pi_xz[1])))
            in_t.append(bm_tier.verts.new(tj(pi_xz[0], yt, pi_xz[1])))
            out_b.append(bm_tier.verts.new(tj(po_xz[0], yb, po_xz[1])))
            out_t.append(bm_tier.verts.new(tj(po_xz[0], yt, po_xz[1])))
        for s in range(segs):
            for q in [
                (in_t[s], out_t[s], out_t[s + 1], in_t[s + 1]),
                (in_b[s], in_t[s], in_t[s + 1], in_b[s + 1]),
                (out_b[s], out_b[s + 1], out_t[s + 1], out_t[s]),
            ]:
                try:
                    bm_tier.faces.new(q)
                except ValueError:
                    pass
        for end_s in (0, segs):
            try:
                bm_tier.faces.new((in_b[end_s], out_b[end_s], out_t[end_s], in_t[end_s]))
            except ValueError:
                pass
        merge_bm(dst, bm_tier, MAT_LIMESTONE if k % 2 == 0 else MAT_FLAGSTONE)

    # 2b. Three Radial Stepped Stone Stair Aisles (Scalaria) dividing the Cavea into 4 wedges!
    for a_stair in (math.pi * 0.25, math.pi * 0.50, math.pi * 0.75):
        ca, sa = math.cos(a_stair), math.sin(a_stair)
        rad_x, rad_z = rx * ca - fx * sa, rz * ca - fz * sa
        for k in range(n_tiers):
            r_mid = r_orch + (k + 0.5) * dr
            yt = y0 + 0.68 + k * 0.72
            px, pz = t_pt(r_mid * ca, -r_mid * sa)
            add_tj_oriented_box(dst, px, pz, -rad_z, rad_x, 0.52, dr * 0.50, yt - 0.12, yt + 0.06, MAT_WEATHERED)

    # 3. Curved Exterior Bath-Stone Cavea Drum Wall (r = r_out - 1.15 .. r_out, height = 6.9m) + Cornice + Pilasters!
    drum_h = 6.90
    ri_d = r_out - 1.15
    bm_d = bmesh.new()
    ib, it, ob, ot = [], [], [], []
    for s in range(segs + 1):
        a = math.pi * s / segs
        ca, sa = math.cos(a), math.sin(a)
        pi_xz = t_pt(ri_d * ca, -ri_d * sa)
        po_xz = t_pt(r_out * ca, -r_out * sa)
        ib.append(bm_d.verts.new(tj(pi_xz[0], y0 - 0.35, pi_xz[1])))
        it.append(bm_d.verts.new(tj(pi_xz[0], y0 + drum_h, pi_xz[1])))
        ob.append(bm_d.verts.new(tj(po_xz[0], y0 - 0.35, po_xz[1])))
        ot.append(bm_d.verts.new(tj(po_xz[0], y0 + drum_h, po_xz[1])))
    for s in range(segs):
        for q in [
            (ob[s], ob[s + 1], ot[s + 1], ot[s]),
            (ib[s], it[s], it[s + 1], ib[s + 1]),
            (it[s], ot[s], ot[s + 1], it[s + 1]),
        ]:
            try:
                bm_d.faces.new(q)
            except ValueError:
                pass
    for end_s in (0, segs):
        try:
            bm_d.faces.new((ib[end_s], ob[end_s], ot[end_s], it[end_s]))
        except ValueError:
            pass
    merge_bm(dst, bm_d, MAT_LIMESTONE)

    # Engaged exterior pilasters + upper carved frieze ring around cavea outer curve
    for s in range(0, segs + 1, 2):
        a = math.pi * s / segs
        ca, sa = math.cos(a), math.sin(a)
        px, pz = t_pt((r_out + 0.14) * ca, -(r_out + 0.14) * sa)
        rad_x, rad_z = rx * ca - fx * sa, rz * ca - fz * sa
        add_tj_oriented_box(dst, px, pz, -rad_z, rad_x, 0.36, 0.24, y0 - 0.20, y0 + drum_h + 0.10, MAT_WEATHERED)
    for s in range(segs):
        a0, a1 = math.pi * s / segs, math.pi * (s + 1) / segs
        p0 = t_pt((r_out - 1.25) * math.cos(a0), -(r_out - 1.25) * math.sin(a0))
        p1 = t_pt((r_out + 0.28) * math.cos(a0), -(r_out + 0.28) * math.sin(a0))
        p2 = t_pt((r_out + 0.28) * math.cos(a1), -(r_out + 0.28) * math.sin(a1))
        p3 = t_pt((r_out - 1.25) * math.cos(a1), -(r_out - 1.25) * math.sin(a1))
        add_tj_quad_prism(dst, [p0, p1, p2, p3], y0 + drum_h, y0 + drum_h + 0.42, MAT_FRIEZE)

    # 4. Monumental Scaenae Frons Stage House & Timber Pulpitum Stage (along diameter ly = +1.0..+5.8)
    stage_half_w = r_out - 0.40  # 15.2m -> 30.4m wide facade!
    # Raised Roman timber stage deck (pulpitum)
    sx, sz = t_pt(0.0, 2.0)
    add_tj_oriented_box(dst, sx, sz, rx, rz, stage_half_w - 2.0, 1.35, y0, y0 + 1.05, MAT_WEATHERED)
    add_tj_oriented_box(dst, sx, sz, rx, rz, stage_half_w - 2.1, 1.30, y0 + 1.05, y0 + 1.22, MAT_WOOD)
    # Main Scaenae Frons monumental limestone back wall (ly = +3.4..+5.8, height = 7.4m)
    bx, bz = t_pt(0.0, 4.6)
    add_tj_oriented_box(dst, bx, bz, rx, rz, stage_half_w, 1.25, y0 - 0.30, y0 + 7.40, MAT_LIMESTONE)
    add_tj_oriented_box(dst, bx, bz, rx, rz, stage_half_w + 0.18, 1.42, y0 + 7.40, y0 + 7.82, MAT_FRIEZE)
    # Classical front colonnade ornamenting the Scaenae Frons stage wall
    for lx in (-10.5, -7.0, -3.5, 3.5, 7.0, 10.5):
        col_x, col_z = t_pt(lx, 3.0)
        add_tj_roman_column(dst, col_x, y0 + 1.22, col_z, 5.40, 0.28, 0.23, MAT_LIMESTONE)
    # Side Versurae wing pavilions closing the theatre flanks cleanly
    for side in (-1.0, 1.0):
        vx, vz = t_pt(side * (stage_half_w - 1.4), 1.6)
        add_tj_oriented_box(dst, vx, vz, rx, rz, 1.45, 2.00, y0 - 0.30, y0 + 7.36, MAT_LIMESTONE)
    # Pitched Terracotta Tile Roof crowning the Scaenae Frons stage house!
    bm_r = bmesh.new()
    ro_pts = [
        (t_pt(-stage_half_w - 0.5, 2.75), y0 + 7.70),
        (t_pt( stage_half_w + 0.5, 2.75), y0 + 7.70),
        (t_pt( stage_half_w + 0.5, 4.60), y0 + 9.45),
        (t_pt(-stage_half_w - 0.5, 4.60), y0 + 9.45),
        (t_pt(-stage_half_w - 0.5, 6.45), y0 + 7.70),
        (t_pt( stage_half_w + 0.5, 6.45), y0 + 7.70),
    ]
    top_v = [bm_r.verts.new(tj(p[0], y, p[1])) for (p, y) in ro_pts]
    bot_v = [bm_r.verts.new(tj(p[0], y - 0.24, p[1])) for (p, y) in ro_pts]
    for q in [
        (top_v[0], top_v[1], top_v[2], top_v[3]),
        (top_v[3], top_v[2], top_v[5], top_v[4]),
        (bot_v[1], bot_v[0], bot_v[3], bot_v[2]),
        (bot_v[2], bot_v[3], bot_v[4], bot_v[5]),
        (top_v[0], bot_v[0], bot_v[1], top_v[1]),
        (top_v[5], bot_v[5], bot_v[4], top_v[4]),
        (top_v[0], top_v[3], bot_v[3], bot_v[0]),
        (top_v[3], top_v[4], bot_v[4], bot_v[3]),
        (top_v[2], top_v[1], bot_v[1], bot_v[2]),
        (top_v[5], top_v[2], bot_v[2], bot_v[5]),
    ]:
        bm_r.faces.new(q)
    merge_bm(dst, bm_r, MAT_ROOF_TILE)


def build_domus_courtyard_villa(dst, x0, x1, z0, z1, open_side="s", tall_wing="n", seed_h=0.0):
    """
    Authentic Romano-British Peristyle Courtyard Domus Villa (ZERO coplanar overlaps!):
      - Raised flagstone + Opus Signinum courtyard podium with central lush garden bed & stone basin
      - 3 or 4 Bath-limestone residential wings with pitched terracotta gable roofs
      - Colonnaded peristyle ambulatory wrapping the central garden!
    """
    y0 = TERRACE_Y
    w = x1 - x0
    d = z1 - z0
    wing_d = min(7.2, d * 0.27)
    wing_w = min(6.8, w * 0.24)

    # 1. Courtyard stone podium & Opus Signinum veranda pavement
    add_tj_box(dst, x0, x1, y0 - 0.25, y0 + 0.16, z0, z1, MAT_FLAGSTONE)
    # Inner courtyard coordinates
    ix0, ix1 = x0 + wing_w, x1 - wing_w
    iz0, iz1 = z0 + wing_d, z1 - wing_d
    if ix1 - ix0 > 4.0 and iz1 - iz0 > 4.0:
        add_tj_box(dst, ix0 + 0.15, ix1 - 0.15, y0 + 0.14, y0 + 0.21, iz0 + 0.15, iz1 - 0.15, MAT_OPUS_RED)
        gx0, gx1 = ix0 + 2.2, ix1 - 2.2
        gz0, gz1 = iz0 + 2.2, iz1 - 2.2
        if gx1 - gx0 > 2.4 and gz1 - gz0 > 2.4:
            add_tj_box(dst, gx0 - 0.22, gx1 + 0.22, y0 + 0.21, y0 + 0.42, gz0 - 0.22, gz1 + 0.22, MAT_WEATHERED)
            add_tj_box(dst, gx0, gx1, y0 + 0.24, y0 + 0.36, gz0, gz1, MAT_GRASS)
            gcx, gcz = 0.5 * (gx0 + gx1), 0.5 * (gz0 + gz1)
            add_tj_cyl(dst, gcx, y0 + 0.34, y0 + 0.80, gcz, 1.15, 1.15, 8, MAT_LIMESTONE)
            add_tj_cyl(dst, gcx, y0 + 0.80, y0 + 0.92, gcz, 1.24, 1.24, 8, MAT_FRIEZE)
        for cx_f in (0.18, 0.50, 0.82):
            cx_p = ix0 + (ix1 - ix0) * cx_f
            add_tj_roman_column(dst, cx_p, y0 + 0.21, iz0 + 1.2, 3.10, 0.19, 0.16)
            if open_side != "s":
                add_tj_roman_column(dst, cx_p, y0 + 0.21, iz1 - 1.2, 3.10, 0.19, 0.16)
        add_tj_box(dst, ix0 + 0.6, ix1 - 0.6, y0 + 3.26, y0 + 3.56, iz0 + 0.95, iz0 + 1.45, MAT_FRIEZE)

    # 2. Main Residential Wings with ZERO coplanar overlaps between side wings & screen walls!
    h_main = 5.10 + seed_h
    h_side = 4.15 + seed_h * 0.6
    # North Wing or North Screen Wall (strictly between side wings when open!)
    if open_side != "n":
        h = h_main if tall_wing == "n" else h_side
        add_tj_gable_block(dst, x0, x1, z0, z0 + wing_d, y0 + 0.12, h, 2.05, ridge_axis="x")
    else:
        xm = 0.5 * (x0 + x1)
        sx0 = x0 + wing_w + 0.18
        sx1 = x1 - wing_w - 0.18
        if xm - 2.2 > sx0 + 0.3:
            add_tj_box(dst, sx0, xm - 2.2, y0 + 0.16, y0 + 2.60, z0 + 0.10, z0 + 0.72, MAT_LIMESTONE)
            add_tj_box(dst, sx0, xm - 2.1, y0 + 2.60, y0 + 2.80, z0 + 0.04, z0 + 0.78, MAT_WEATHERED)
        if sx1 > xm + 2.5:
            add_tj_box(dst, xm + 2.2, sx1, y0 + 0.16, y0 + 2.60, z0 + 0.10, z0 + 0.72, MAT_LIMESTONE)
            add_tj_box(dst, xm + 2.1, sx1, y0 + 2.60, y0 + 2.80, z0 + 0.04, z0 + 0.78, MAT_WEATHERED)
    # South Wing or South Screen Wall (strictly between side wings when open!)
    if open_side != "s":
        h = h_main if tall_wing == "s" else h_side
        add_tj_gable_block(dst, x0, x1, z1 - wing_d, z1, y0 + 0.12, h, 2.05, ridge_axis="x")
    else:
        xm = 0.5 * (x0 + x1)
        sx0 = x0 + wing_w + 0.18
        sx1 = x1 - wing_w - 0.18
        if xm - 2.2 > sx0 + 0.3:
            add_tj_box(dst, sx0, xm - 2.2, y0 + 0.16, y0 + 2.65, z1 - 0.72, z1 - 0.10, MAT_LIMESTONE)
            add_tj_box(dst, sx0, xm - 2.1, y0 + 2.65, y0 + 2.85, z1 - 0.78, z1 - 0.04, MAT_WEATHERED)
        if sx1 > xm + 2.5:
            add_tj_box(dst, xm + 2.2, sx1, y0 + 0.16, y0 + 2.65, z1 - 0.72, z1 - 0.10, MAT_LIMESTONE)
            add_tj_box(dst, xm + 2.1, sx1, y0 + 2.65, y0 + 2.85, z1 - 0.78, z1 - 0.04, MAT_WEATHERED)
    # West & East Side Wings (cleanly inset by 0.22m from N/S wings so ZERO wall/plinth coplanarity!)
    zs_lo = (z0 + wing_d + 0.22) if open_side != "n" else z0
    zs_hi = (z1 - wing_d - 0.22) if open_side != "s" else z1
    if zs_hi > zs_lo + 1.0:
        if open_side != "w":
            add_tj_gable_block(dst, x0 + 0.04, x0 + wing_w, zs_lo, zs_hi, y0 + 0.12, h_side, 1.80, ridge_axis="z")
        if open_side != "e":
            add_tj_gable_block(dst, x1 - wing_w, x1 - 0.04, zs_lo, zs_hi, y0 + 0.12, h_side, 1.80, ridge_axis="z")


def build_tabernae_shop_row(dst, x0, x1, z0, z1, front_side="e", wall_h=4.35):
    """
    Romano-British Colonnaded Tabernae Shop Row flanking a main street:
      - Solid Bath limestone shop range with pitched terracotta roof
      - Front colonnaded shopping portico with sloped terracotta lean-to awning!
    """
    y0 = TERRACE_Y
    port_w = 2.60
    add_tj_box(dst, x0, x1, y0 - 0.22, y0 + 0.14, z0, z1, MAT_FLAGSTONE)

    if front_side in ("e", "w"):
        if front_side == "e":
            bx0, bx1 = x0, x1 - port_w
            col_x = x1 - 0.35
            rx0, rx1, y_rx0, y_rx1 = bx1 - 0.10, x1 + 0.35, y0 + 4.15, y0 + 3.25
        else:
            bx0, bx1 = x0 + port_w, x1
            col_x = x0 + 0.35
            rx0, rx1, y_rx0, y_rx1 = x0 - 0.35, bx0 + 0.10, y0 + 3.25, y0 + 4.15
        add_tj_gable_block(dst, bx0, bx1, z0, z1, y0 + 0.10, wall_h, 1.85, ridge_axis="z")
        n_cols = max(3, int((z1 - z0) / 4.2) + 1)
        for i in range(n_cols):
            cz = z0 + 0.55 + (z1 - z0 - 1.10) * (i / max(1, n_cols - 1))
            add_tj_roman_column(dst, col_x, y0 + 0.14, cz, 3.05, 0.20, 0.17)
        add_tj_box(dst, col_x - 0.24, col_x + 0.24, y0 + 3.12, y0 + 3.45, z0 + 0.15, z1 - 0.15, MAT_FRIEZE)
        add_tj_sloped_roof_x(dst, rx0, rx1, z0 - 0.20, z1 + 0.20, y_rx0, y_rx1, 0.20, MAT_ROOF_TILE)
    else:
        if front_side == "s":
            bz0, bz1 = z0, z1 - port_w
            col_z = z1 - 0.35
            rz0, rz1, y_rz0, y_rz1 = bz1 - 0.10, z1 + 0.35, y0 + 4.15, y0 + 3.25
        else:
            bz0, bz1 = z0 + port_w, z1
            col_z = z0 + 0.35
            rz0, rz1, y_rz0, y_rz1 = z0 - 0.35, bz0 + 0.10, y0 + 3.25, y0 + 4.15
        add_tj_gable_block(dst, x0, x1, bz0, bz1, y0 + 0.10, wall_h, 1.85, ridge_axis="x")
        n_cols = max(3, int((x1 - x0) / 4.2) + 1)
        for i in range(n_cols):
            cx = x0 + 0.55 + (x1 - x0 - 1.10) * (i / max(1, n_cols - 1))
            add_tj_roman_column(dst, cx, y0 + 0.14, col_z, 3.05, 0.20, 0.17)
        add_tj_box(dst, x0 + 0.15, x1 - 0.15, y0 + 3.12, y0 + 3.45, col_z - 0.24, col_z + 0.24, MAT_FRIEZE)
        add_tj_sloped_roof_z(dst, x0 - 0.20, x1 + 0.20, rz0, rz1, y_rz0, y_rz1, 0.20, MAT_ROOF_TILE)


def build_mansio_pilgrim_inn(dst, x0, x1, z0, z1, gate_side="s"):
    """
    2-Story Romano-British Mansio Pilgrim Inn & Carriage Courtyard flanking the Fosse Way:
      - Cobbled carriage yard, arched entrance gateway, 2-story Bath limestone guest range & stables!
    """
    y0 = TERRACE_Y
    add_tj_box(dst, x0, x1, y0 - 0.25, y0 + 0.12, z0, z1, MAT_COBBLE)
    wing_t = 6.20
    # Tall 2-story main guest wing on opposite side of entrance (cleanly separated from side wings!)
    if gate_side == "s":
        add_tj_gable_block(dst, x0, x1, z0, z0 + wing_t + 1.2, y0 + 0.08, 6.20, 2.25, ridge_axis="x")
        add_tj_gable_block(dst, x0 + 0.04, x0 + wing_t, z0 + wing_t + 1.42, z1, y0 + 0.08, 4.65, 1.85, ridge_axis="z")
        add_tj_gable_block(dst, x1 - wing_t, x1 - 0.04, z0 + wing_t + 1.42, z1, y0 + 0.08, 4.65, 1.85, ridge_axis="z")
        xm = 0.5 * (x0 + x1)
        add_tj_box(dst, x0 + wing_t + 0.18, xm - 2.3, y0 + 0.08, y0 + 4.40, z1 - 0.76, z1 - 0.06, MAT_LIMESTONE)
        add_tj_box(dst, xm + 2.3, x1 - wing_t - 0.18, y0 + 0.08, y0 + 4.40, z1 - 0.76, z1 - 0.06, MAT_LIMESTONE)
        add_tj_arch_bay(dst, xm, z1 - 0.41, "x", span_clear=4.60, thickness=0.70, spring_y=2.10, top_y=4.40, segs=8)
        add_tj_box(dst, xm - 2.6, xm + 2.6, y0 + 4.40, y0 + 4.82, z1 - 0.88, z1 + 0.08, MAT_FRIEZE)
    else:
        add_tj_gable_block(dst, x0, x0 + wing_t + 0.8, z0, z1, y0 + 0.08, 5.80, 2.15, ridge_axis="z")
        add_tj_gable_block(dst, x0 + wing_t + 1.02, x1, z0 + 0.04, z0 + wing_t, y0 + 0.08, 4.55, 1.80, ridge_axis="x")
        add_tj_gable_block(dst, x0 + wing_t + 1.02, x1, z1 - wing_t, z1 - 0.04, y0 + 0.08, 4.55, 1.80, ridge_axis="x")
        zm = 0.5 * (z0 + z1)
        add_tj_box(dst, x1 - 0.76, x1 - 0.06, y0 + 0.08, y0 + 4.30, z0 + wing_t + 0.18, zm - 2.1, MAT_LIMESTONE)
        add_tj_box(dst, x1 - 0.76, x1 - 0.06, y0 + 0.08, y0 + 4.30, zm + 2.1, z1 - wing_t - 0.18, MAT_LIMESTONE)
        add_tj_arch_bay(dst, x1 - 0.41, zm, "z", span_clear=4.20, thickness=0.70, spring_y=2.05, top_y=4.30, segs=8)
        add_tj_box(dst, x1 - 0.88, x1 + 0.08, y0 + 4.30, y0 + 4.72, zm - 2.4, zm + 2.4, MAT_FRIEZE)


def build_civic_forum_basilica(dst, x0, x1, z0, z1):
    """NE Civic Forum & Market Basilica Hall overlooking a colonnaded flagstone square."""
    y0 = TERRACE_Y
    add_tj_box(dst, x0, x1, y0 - 0.25, y0 + 0.16, z0, z1, MAT_FLAGSTONE)
    # Grand tall Civic Basilica Hall along North side (Z = z0..z0+10.5)
    add_tj_gable_block(dst, x0 + 0.4, x1 - 0.4, z0 + 0.4, z0 + 10.6, y0 + 0.14, 6.75, 2.85, ridge_axis="x")
    # Flanking East & West Colonnaded Market Porticoes (Z = z0+10.6..z1-0.6)
    port_h = 4.10
    add_tj_box(dst, x0 + 0.4, x0 + 1.0, y0 + 0.14, y0 + port_h + 0.55, z0 + 10.6, z1 - 0.6, MAT_LIMESTONE)
    add_tj_box(dst, x1 - 1.0, x1 - 0.4, y0 + 0.14, y0 + port_h + 0.55, z0 + 10.6, z1 - 0.6, MAT_LIMESTONE)
    for i in range(5):
        cz = z0 + 12.2 + (z1 - z0 - 14.0) * (i / 4.0)
        add_tj_roman_column(dst, x0 + 4.0, y0 + 0.16, cz, port_h - 0.35, 0.22, 0.18)
        add_tj_roman_column(dst, x1 - 4.0, y0 + 0.16, cz, port_h - 0.35, 0.22, 0.18)
    add_tj_box(dst, x0 + 3.7, x0 + 4.3, y0 + port_h - 0.25, y0 + port_h + 0.15, z0 + 10.6, z1 - 0.8, MAT_FRIEZE)
    add_tj_box(dst, x1 - 4.3, x1 - 3.7, y0 + port_h - 0.25, y0 + port_h + 0.15, z0 + 10.6, z1 - 0.8, MAT_FRIEZE)
    add_tj_sloped_roof_x(dst, x0 + 0.2, x0 + 4.6, z0 + 10.4, z1 - 0.4, y0 + port_h + 1.10, y0 + port_h + 0.05, 0.22, MAT_ROOF_TILE)
    add_tj_sloped_roof_x(dst, x1 - 4.6, x1 - 0.2, z0 + 10.4, z1 - 0.4, y0 + port_h + 0.05, y0 + port_h + 1.10, 0.22, MAT_ROOF_TILE)
    # Central civic fountain pedestal
    fcx, fcz = 0.5 * (x0 + x1), 0.5 * (z0 + 10.6 + z1)
    add_tj_cyl(dst, fcx, y0 + 0.16, y0 + 0.72, fcz, 1.55, 1.45, 8, MAT_WEATHERED)
    add_tj_cyl(dst, fcx, y0 + 0.72, y0 + 1.85, fcz, 0.45, 0.36, 8, MAT_LIMESTONE)
    add_tj_cyl(dst, fcx, y0 + 1.85, y0 + 2.15, fcz, 0.95, 1.05, 8, MAT_FRIEZE)


def build_aquae_sulis_town_buildings(dst: bmesh.types.BMesh):
    """Builds all surrounding Romano-British town buildings cleanly inside the 3rd-century walls."""
    # --- 1. NORTH-WEST QUARTER ---
    build_nw_roman_theatre(dst)
    build_domus_courtyard_villa(dst, -48.0, -24.0, -99.0, -70.0, open_side="s", tall_wing="n", seed_h=0.2)
    build_tabernae_shop_row(dst, -14.0, -1.5, -98.0, -66.0, front_side="e", wall_h=4.35)

    # --- 2. NORTH-EAST QUARTER ---
    build_tabernae_shop_row(dst, 12.5, 23.2, -98.0, -66.0, front_side="w", wall_h=4.35)
    build_civic_forum_basilica(dst, 28.0, 58.0, -96.0, -66.0)
    # Cozy NE corner townhouse (strictly inside NE diagonal wall!)
    build_domus_courtyard_villa(dst, 62.0, 78.0, -84.0, -66.0, open_side="w", tall_wing="e", seed_h=-0.3)
    # Grand NE Mansio Pilgrim Inn flanking North side of East Decumanus inside East Gate!
    build_mansio_pilgrim_inn(dst, 46.0, 88.0, -61.0, -42.5, gate_side="s")

    # --- 3. SOUTH-EAST QUARTER ---
    # Two colonnaded Tabernae blocks flanking South side of East Decumanus (separated by alley X=67..71)
    build_tabernae_shop_row(dst, 46.0, 67.0, -30.0, -16.0, front_side="n", wall_h=4.45)
    build_tabernae_shop_row(dst, 71.0, 92.0, -30.0, -16.0, front_side="n", wall_h=4.60)
    # Grand SE Noble Magistrate's Peristyle Domus Villa (East of East Baths)
    build_domus_courtyard_villa(dst, 48.0, 88.0, -10.0, 24.0, open_side="w", tall_wing="n", seed_h=0.65)
    # South-Central Peristyle Domus Villa (South of Outdoor Roman Gym)
    build_domus_courtyard_villa(dst, 2.0, 36.0, 35.0, 68.0, open_side="n", tall_wing="s", seed_h=0.35)
    # SE Roman Horreum (Granary) & Bath Supply Storehouses (strictly inside SE diagonal wall!)
    add_tj_box(dst, 42.0, 66.0, TERRACE_Y - 0.20, TERRACE_Y + 0.14, 33.0, 56.0, MAT_FLAGSTONE)
    add_tj_gable_block(dst, 43.0, 65.0, 34.0, 43.5, TERRACE_Y + 0.10, 5.20, 2.15, ridge_axis="x")
    add_tj_gable_block(dst, 43.0, 65.0, 46.5, 55.0, TERRACE_Y + 0.10, 4.40, 1.85, ridge_axis="x")
    # External buttresses along the Roman Horreum grain warehouse
    for bx in (45.5, 50.0, 54.5, 59.0, 63.0):
        add_tj_box(dst, bx - 0.35, bx + 0.35, TERRACE_Y + 0.10, TERRACE_Y + 5.10, 33.5, 34.1, MAT_WEATHERED)
        add_tj_box(dst, bx - 0.35, bx + 0.35, TERRACE_Y + 0.10, TERRACE_Y + 5.10, 43.4, 44.0, MAT_WEATHERED)

    # --- 4. SOUTH-WEST & WEST QUARTERS ---
    # Grand SW Winged-Corridor Domus Villa (West of South Road, South of West Baths)
    build_domus_courtyard_villa(dst, -54.0, -16.0, 35.0, 70.0, open_side="n", tall_wing="s", seed_h=0.45)
    # SW Artisan Workshops & Tabernae Blocks (South of West Road)
    build_tabernae_shop_row(dst, -92.0, -64.0, -10.0, 7.0, front_side="n", wall_h=4.30)
    build_domus_courtyard_villa(dst, -92.0, -64.0, 11.0, 28.0, open_side="e", tall_wing="w", seed_h=-0.15)
    # West Temple Pilgrim Mansio Inn (North of West Road, directly West of Temple of Sulis Minerva!)
    build_mansio_pilgrim_inn(dst, -94.0, -64.0, -54.0, -25.0, gate_side="e")


# ==============================================================================
# PART 6: RIVERSIDE STONE QUAY, WHARF SHED, WOODEN JETTY & MOORED ROMAN BARGE
# ==============================================================================

def build_riverside_quay_wharf_and_barge(dst: bmesh.types.BMesh):
    """
    Solid Ashlar Stone Quay Wall, Flagstone Wharf Promenade, Riverside Warehouse Shed,
    Driven-Piling Cedar Timber Jetty & Moored Roman Navis Caudicaria River Barge
    hugging the West bank of the River Avon just South of the Roman Bridge (X≈+116, Z≈-8..+16).
    """
    n_seg = 16
    z_start, z_end = -9.5, 17.5
    quay_offset = 12.2  # distance West of River Avon centerline (X≈130.5 -> face at X≈118.3!)
    deck_w = 5.20       # broad stone quay deck extending West back to X≈113.1 (centered at X≈116!)

    quay_pts = []
    for i in range(n_seg + 1):
        z = z_start + (z_end - z_start) * (i / n_seg)
        rx, _, tx, tz, nx_w, nz_w = river_point_at_z(z)
        fx, fz = rx + nx_w * quay_offset, z + nz_w * quay_offset
        wx, wz = rx + nx_w * (quay_offset + 0.90), z + nz_w * (quay_offset + 0.90)
        bx, bz = rx + nx_w * (quay_offset + deck_w), z + nz_w * (quay_offset + deck_w)
        cx, cz = rx + nx_w * (quay_offset - 0.16), z + nz_w * (quay_offset - 0.16)
        quay_pts.append((fx, fz, wx, wz, bx, bz, cx, cz, nx_w, nz_w))

    bm_low, bm_up, bm_deck = bmesh.new(), bmesh.new(), bmesh.new()

    def add_seg_prism(bm_t, p0_a, p0_b, p1_a, p1_b, y0, y1, cap_start=False, cap_end=False):
        v0, v1 = bm_t.verts.new(tj(p0_a[0], y0, p0_a[1])), bm_t.verts.new(tj(p0_b[0], y0, p0_b[1]))
        v2, v3 = bm_t.verts.new(tj(p1_b[0], y0, p1_b[1])), bm_t.verts.new(tj(p1_a[0], y0, p1_a[1]))
        t0, t1 = bm_t.verts.new(tj(p0_a[0], y1, p0_a[1])), bm_t.verts.new(tj(p0_b[0], y1, p0_b[1]))
        t2, t3 = bm_t.verts.new(tj(p1_b[0], y1, p1_b[1])), bm_t.verts.new(tj(p1_a[0], y1, p1_a[1]))
        quads = [
            (t0, t1, t2, t3), (v0, v3, v2, v1),
            (v1, v2, t2, t1), (v3, v0, t0, t3),
        ]
        if cap_start:
            quads.append((v0, v1, t1, t0))
        if cap_end:
            quads.append((v2, v3, t3, t2))
        for q in quads:
            try:
                bm_t.faces.new(q)
            except ValueError:
                pass

    for i in range(n_seg):
        fx0, fz0, wx0, wz0, bx0, bz0, cx0, cz0, _, _ = quay_pts[i]
        fx1, fz1, wx1, wz1, bx1, bz1, cx1, cz1, _, _ = quay_pts[i + 1]
        cs = (i == 0)
        ce = (i == n_seg - 1)
        # Manifold solid stone foundation + ashlar wall + flagstone deck (ZERO internal faces!)
        add_seg_prism(bm_low, (fx0, fz0), (bx0, bz0), (fx1, fz1), (bx1, bz1), -5.00, -1.75, cs, ce)
        add_seg_prism(bm_up, (fx0, fz0), (bx0, bz0), (fx1, fz1), (bx1, bz1), -1.75, -0.30, cs, ce)
        add_seg_prism(bm_deck, (cx0, cz0), (bx0, bz0), (cx1, cz1), (bx1, bz1), -0.30, -0.025, cs, ce)

    merge_bm(dst, bm_low, MAT_WEATHERED)
    merge_bm(dst, bm_up, MAT_LIMESTONE)
    merge_bm(dst, bm_deck, MAT_FLAGSTONE)

    # Mooring stone bollards along the quay rim
    for idx in (2, 5, 9, 13, 15):
        fx, fz, _, _, _, _, _, _, nx_w, nz_w = quay_pts[idx]
        bx, bz = fx + nx_w * 0.55, fz + nz_w * 0.55
        add_tj_cyl(dst, bx, -0.04, 0.68, bz, 0.24, 0.19, 8, MAT_WEATHERED)
        add_tj_cyl(dst, bx, 0.68, 0.80, bz, 0.26, 0.16, 8, MAT_LIMESTONE)

    # Two Stepped Bath-Stone River Mooring Stair Flights descending to water level (Y = -2.32)
    for z_step in (-5.0, 13.5):
        rx, _, tx, tz, nx_w, nz_w = river_point_at_z(z_step)
        n_steps = 6
        for s in range(n_steps):
            t = s / (n_steps - 1)
            d_out = quay_offset - 0.36 * (s + 1)
            d_in = quay_offset + 0.15
            sy_top = -0.10 - t * 2.20
            hw = 1.45
            c_in = (rx + nx_w * d_in, z_step + nz_w * d_in)
            c_out = (rx + nx_w * d_out, z_step + nz_w * d_out)
            pts_step = [
                (c_in[0] - tx * hw, c_in[1] - tz * hw),
                (c_out[0] - tx * hw, c_out[1] - tz * hw),
                (c_out[0] + tx * hw, c_out[1] + tz * hw),
                (c_in[0] + tx * hw, c_in[1] + tz * hw),
            ]
            add_tj_quad_prism(dst, pts_step, -4.40, sy_top, MAT_WEATHERED)

    # 2. Riverside Roman Wharf Warehouse Shed (X = +108.4..+112.6, Z = -7.6..+0.4, cleanly on forecourt!)
    sx0, sx1 = 108.4, 112.6
    sz0, sz1 = -7.6, 0.4
    yb = -0.04
    add_tj_box(dst, sx0, sx1, -0.38, yb + 0.14, sz0, sz1, MAT_FLAGSTONE)
    add_tj_box(dst, sx0, sx0 + 0.40, yb + 0.14, yb + 3.05, sz0, sz1, MAT_LIMESTONE)
    add_tj_box(dst, sx0 + 0.42, sx1, yb + 0.14, yb + 1.25, sz0, sz0 + 0.40, MAT_WEATHERED)
    add_tj_box(dst, sx0 + 0.42, sx1, yb + 0.14, yb + 1.25, sz1 - 0.40, sz1, MAT_WEATHERED)
    for pz in (sz0 + 0.22, -5.0, -2.3, sz1 - 0.22):
        add_tj_box(dst, sx1 - 0.28, sx1, yb + 0.14, yb + 3.15, pz - 0.14, pz + 0.14, MAT_WOOD)
    add_tj_box(dst, sx1 - 0.30, sx1 + 0.04, yb + 3.05, yb + 3.32, sz0, sz1, MAT_WOOD)
    s_xmid = 0.5 * (sx0 + sx1)
    add_tj_sloped_roof_x(dst, sx0 - 0.48, s_xmid, sz0 - 0.42, sz1 + 0.42, yb + 3.00, yb + 4.55, 0.20, MAT_ROOF_TILE)
    add_tj_sloped_roof_x(dst, s_xmid, sx1 + 0.65, sz0 - 0.42, sz1 + 0.42, yb + 4.55, yb + 2.95, 0.20, MAT_ROOF_TILE)
    add_tj_box(dst, s_xmid - 0.15, s_xmid + 0.15, yb + 4.46, yb + 4.68, sz0 - 0.44, sz1 + 0.44, MAT_ROOF_TILE)
    # Cargo crates & quarried Bath limestone ashlar blocks stacked inside the wharf shed
    add_tj_box(dst, 109.3, 110.6, yb + 0.14, yb + 1.12, -6.4, -5.1, MAT_WOOD)
    add_tj_box(dst, 109.4, 110.5, yb + 1.12, yb + 1.88, -6.3, -5.2, MAT_WOOD)
    add_tj_box(dst, 109.4, 111.2, yb + 0.14, yb + 0.96, -3.9, -2.1, MAT_LIMESTONE)

    # 3. Driven-Piling Wooden Timber Jetty projecting East out over the River Avon (X=+118.0..+123.6, Z=+2.2..+7.4)
    rx_j, _, _, _, _, _ = river_point_at_z(4.8)
    px0 = rx_j - quay_offset - 0.25  # anchored firmly into stone quay face (~118.0)
    px1 = px0 + 5.80                 # projects cleanly out to ~123.8
    pz0, pz1 = 2.2, 7.4
    pier_y = -1.08  # 1.32m above River Avon water surface Y = -2.40!
    for px in (px0 + 1.0, px0 + 3.2, px1 - 0.45):
        for pz in (pz0 + 0.40, 0.5 * (pz0 + pz1), pz1 - 0.40):
            top_p = pier_y + (0.82 if (px > px1 - 1.0 and abs(pz - 0.5 * (pz0 + pz1)) > 1.2) else 0.02)
            add_tj_cyl(dst, px, -4.90, top_p, pz, 0.17, 0.15, 8, MAT_WOOD)
        add_tj_box(dst, px - 0.15, px + 0.15, pier_y - 0.26, pier_y - 0.06, pz0 + 0.15, pz1 - 0.15, MAT_WOOD)
    for pz in (pz0 + 0.45, 4.8, pz1 - 0.45):
        add_tj_box(dst, px0, px1, pier_y - 0.38, pier_y - 0.18, pz - 0.11, pz + 0.11, MAT_WOOD)
    # Cedar planked deck + edge curbs + stairs up to stone quay
    add_tj_box(dst, px0, px1, pier_y - 0.08, pier_y + 0.05, pz0, pz1, MAT_WOOD)
    add_tj_box(dst, px0, px1, pier_y + 0.05, pier_y + 0.18, pz0, pz0 + 0.16, MAT_WOOD)
    add_tj_box(dst, px0, px1, pier_y + 0.05, pier_y + 0.18, pz1 - 0.16, pz1, MAT_WOOD)
    for s in range(5):
        sy = -0.10 - s * 0.20
        add_tj_box(dst, px0 - 0.15 + s * 0.30, px0 + 0.18 + s * 0.30, pier_y - 0.20, sy, 3.6, 6.0, MAT_WOOD)

    # 4. Moored Roman Wooden River Barge (Navis Caudicaria) floating at water level Y = -2.40!
    bx_c, bz_c = px1 + 1.85, 5.2
    _, _, tx_b, tz_b, _, _ = river_point_at_z(bz_c)
    yaw = math.atan2(-tx_b, tz_b)  # aligned naturally with River Avon flow tangent
    cy, sy = math.cos(yaw), math.sin(yaw)

    def barge_pt(lx, ly, lz):
        wx = bx_c + lx * cy - lz * sy
        wz = bz_c + lx * sy + lz * cy
        return tj(wx, ly, wz)

    stations = [
        (-4.7, 0.12, -2.18, -1.10),  # Curved prow
        (-3.5, 0.88, -2.68, -1.46),
        (-1.8, 1.26, -2.80, -1.60),
        ( 0.0, 1.32, -2.82, -1.64),  # Midships
        ( 1.8, 1.26, -2.80, -1.60),
        ( 3.5, 0.86, -2.68, -1.44),
        ( 4.7, 0.14, -2.15, -1.06),  # Curved sternpost
    ]
    bm_hull = bmesh.new()
    rings_out, rings_in = [], []
    for lz, hw, yk, yg in stations:
        bw = hw * 0.68
        ro = [
            bm_hull.verts.new(barge_pt(-hw, yg, lz)),
            bm_hull.verts.new(barge_pt(-bw, yk + 0.18, lz)),
            bm_hull.verts.new(barge_pt( 0.0, yk, lz)),
            bm_hull.verts.new(barge_pt(+bw, yk + 0.18, lz)),
            bm_hull.verts.new(barge_pt(+hw, yg, lz)),
        ]
        ihw, ibw = max(0.03, hw - 0.15), max(0.02, bw - 0.12)
        ri = [
            bm_hull.verts.new(barge_pt(-ihw, yg, lz)),
            bm_hull.verts.new(barge_pt(-ibw, yk + 0.32, lz)),
            bm_hull.verts.new(barge_pt( 0.0, yk + 0.24, lz)),
            bm_hull.verts.new(barge_pt(+ibw, yk + 0.32, lz)),
            bm_hull.verts.new(barge_pt(+ihw, yg, lz)),
        ]
        rings_out.append(ro)
        rings_in.append(ri)

    for i in range(len(stations) - 1):
        for j in range(4):
            bm_hull.faces.new((rings_out[i][j], rings_out[i + 1][j], rings_out[i + 1][j + 1], rings_out[i][j + 1]))
            bm_hull.faces.new((rings_in[i][j + 1], rings_in[i + 1][j + 1], rings_in[i + 1][j], rings_in[i][j]))
        bm_hull.faces.new((rings_out[i][0], rings_in[i][0], rings_in[i + 1][0], rings_out[i + 1][0]))
        bm_hull.faces.new((rings_in[i][4], rings_out[i][4], rings_out[i + 1][4], rings_in[i + 1][4]))
    for end_idx in (0, -1):
        for j in range(4):
            bm_hull.faces.new((rings_out[end_idx][j], rings_out[end_idx][j + 1], rings_in[end_idx][j + 1], rings_in[end_idx][j]))
    merge_bm(dst, bm_hull, MAT_WOOD)

    def add_barge_box(lx0, lx1, ly0, ly1, lz0, lz1, mat_idx):
        bm_b = bmesh.new()
        v = [
            bm_b.verts.new(barge_pt(lx0, ly0, lz0)), bm_b.verts.new(barge_pt(lx1, ly0, lz0)),
            bm_b.verts.new(barge_pt(lx1, ly0, lz1)), bm_b.verts.new(barge_pt(lx0, ly0, lz1)),
            bm_b.verts.new(barge_pt(lx0, ly1, lz0)), bm_b.verts.new(barge_pt(lx1, ly1, lz0)),
            bm_b.verts.new(barge_pt(lx1, ly1, lz1)), bm_b.verts.new(barge_pt(lx0, ly1, lz1)),
        ]
        for q in [
            (v[4], v[5], v[6], v[7]), (v[3], v[2], v[1], v[0]),
            (v[0], v[1], v[5], v[4]), (v[1], v[2], v[6], v[5]),
            (v[2], v[3], v[7], v[6]), (v[3], v[0], v[4], v[7]),
        ]:
            bm_b.faces.new(q)
        merge_bm(dst, bm_b, mat_idx)

    for tz in (-2.4, 0.0, 2.4):
        add_barge_box(-1.05, 1.05, -1.82, -1.72, tz - 0.13, tz + 0.13, MAT_WOOD)
    add_barge_box(-0.76, 0.76, -2.52, -1.76, -1.80, -0.40, MAT_LIMESTONE)
    add_barge_box(-0.62, 0.66, -2.52, -1.62,  0.40,  1.70, MAT_WOOD)
    add_barge_box(-0.08, 0.08, -2.50,  0.35, -0.10,  0.08, MAT_WOOD)
    add_barge_box( 0.60, 0.78, -2.62, -1.16,  3.10,  3.65, MAT_WOOD)


# ==============================================================================
# World-Scale UV Projection, Validation, Export & Cycles Aerial Preview
# ==============================================================================

def apply_landscape_uvs(mesh):
    uv_layer = mesh.uv_layers.get("UVMap") or mesh.uv_layers.new(name="UVMap")
    mesh.uv_layers.active = uv_layer
    verts = mesh.vertices
    mats = mesh.materials

    mat_scales = {
        "SomersetGrass":      0.08,
        "SomersetRiverbank":  0.11,
        "RomanCobbleRoad":    0.26,
        "BathLimestone":      0.32,
        "BathWeatheredStone": 0.34,
        "BathFlagstone":      0.32,
        "BathTerracottaRoof": 0.40,
        "BathCarvedFrieze":   0.44,
        "BathCedarWood":      0.52,
        "BathOpusSigninum":   0.36,
    }

    for poly in mesh.polygons:
        m_name = mats[poly.material_index].name if poly.material_index < len(mats) else ""
        scale = mat_scales.get(m_name, 0.34)
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = verts[mesh.loops[li].vertex_index].co
            if m_name in ("SomersetGrass", "SomersetRiverbank"):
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


def verify_exported_mesh(mesh):
    """Verifies exact triangle budget (<50k) and 0 terrain vertices inside the sanctuary cutout!"""
    terrain_mats = {MAT_GRASS, MAT_RIVERBANK}
    terrain_vert_indices = set()
    for poly in mesh.polygons:
        if poly.material_index in terrain_mats:
            for vi in poly.vertices:
                terrain_vert_indices.add(vi)

    inside_count = 0
    for vi in terrain_vert_indices:
        co = mesh.vertices[vi].co  # Blender (x, -z, y)
        tx, tz = co.x, -co.y
        if VERIFY_X0 <= tx <= VERIFY_X1 and VERIFY_Z0 <= tz <= VERIFY_Z1:
            inside_count += 1

    mesh.calc_loop_triangles()
    tris = len(mesh.loop_triangles)
    print(f"[VERIFY] Terrain verts inside sanctuary cutout ({VERIFY_X0}..{VERIFY_X1}, {VERIFY_Z0}..{VERIFY_Z1}): {inside_count}")
    print(f"[VERIFY] Total triangles: {tris} (limit < 50000)")
    assert inside_count == 0, f"FAILED: Found {inside_count} terrain vertices inside sanctuary cutout!"
    assert tris < 50000, f"FAILED: Triangle count {tris} exceeds 50000!"
    return tris, inside_count


def render_cycles_aerial_preview(out_png: str):
    """
    Renders a crisp Cycles aerial overview preview showing the 250m Somerset valley,
    sweeping River Avon (with a temporary continuous shared-vertex preview-only water ribbon at Y=-2.40),
    3-arch bridge, wharf/barge, 3rd-century walled Aquae Sulis town, 4 gatehouses,
    NW Roman Theatre, surrounding domus/tabernae/mansio, and any sibling v2 sanctuary GLBs!
    (NOTE: Preview objects are added strictly AFTER exporting as_somerset_town_valley.glb!)
    """
    import glob
    os.makedirs(os.path.dirname(out_png), exist_ok=True)

    # 1. Continuous shared-vertex River Avon water ribbon (preview-only!)
    bm_w = bmesh.new()
    clipped = [(x, z) for (x, z) in RIVER_POLY if -WORLD_HALF <= x <= WORLD_HALF and -WORLD_HALF <= z <= WORLD_HALF]
    left_v, right_v = [], []
    n_c = len(clipped)
    for i in range(n_c):
        p_prev = clipped[max(0, i - 1)]
        p_next = clipped[min(n_c - 1, i + 1)]
        dx, dz = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        l = max(1e-6, math.hypot(dx, dz))
        nx, nz = -dz / l, dx / l
        cx, cz = clipped[i]
        left_v.append(bm_w.verts.new(tj(cx - nx * RIVER_HALF_WIDTH, RIVER_WATER_Y, cz - nz * RIVER_HALF_WIDTH)))
        right_v.append(bm_w.verts.new(tj(cx + nx * RIVER_HALF_WIDTH, RIVER_WATER_Y, cz + nz * RIVER_HALF_WIDTH)))
    for i in range(n_c - 1):
        try:
            bm_w.faces.new((left_v[i], right_v[i], right_v[i + 1], left_v[i + 1]))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm_w, faces=list(bm_w.faces))
    w_mesh = bpy.data.meshes.new("PreviewRiverAvon_Mesh")
    bm_w.to_mesh(w_mesh)
    bm_w.free()
    w_mat = bpy.data.materials.new("PreviewWater")
    w_mat.use_nodes = True
    w_bsdf = w_mat.node_tree.nodes.get("Principled BSDF")
    w_bsdf.inputs["Base Color"].default_value = (0.13, 0.40, 0.47, 1.0)
    w_bsdf.inputs["Roughness"].default_value = 0.16
    w_mesh.materials.append(w_mat)
    w_obj = bpy.data.objects.new("PreviewRiverAvon", w_mesh)
    bpy.context.collection.objects.link(w_obj)

    # 2. Import any sibling v2 upper sanctuary GLBs into preview ONLY to visually verify 0-gap cutout alignment!
    loaded_wings = 0
    for glb_path in sorted(glob.glob(os.path.join(OUT_DIR, "as_*.glb"))):
        base = os.path.basename(glb_path)
        if "somerset" in base or "hypocaust" in base:
            continue
        try:
            bpy.ops.import_scene.gltf(filepath=glb_path)
            loaded_wings += 1
        except Exception:
            pass
    print(f"[PREVIEW] Overlaid {loaded_wings} sibling v2 Aquae Sulis sanctuary GLBs for fit check!")

    # Configure warm afternoon Somerset sun & sky world
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.filepath = out_png

    world = bpy.data.worlds.new("SomersetSky")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.58, 0.72, 0.88, 1.0)
    bg.inputs["Strength"].default_value = 0.78

    sun_data = bpy.data.lights.new("SomersetSun", type="SUN")
    sun_data.energy = 3.8
    sun_data.color = (1.0, 0.93, 0.80)
    sun_data.angle = math.radians(1.6)
    sun_obj = bpy.data.objects.new("SomersetSun", sun_data)
    sun_obj.rotation_euler = (math.radians(48.0), math.radians(12.0), math.radians(-38.0))
    bpy.context.collection.objects.link(sun_obj)

    # High South-East aerial camera showing River Avon horseshoe bend, 3-arch bridge, wharf, walled town, sanctuary & NW theatre!
    cam_data = bpy.data.cameras.new("AerialCam")
    cam_data.lens = 28.0
    cam_data.clip_end = 1500.0
    cam_obj = bpy.data.objects.new("AerialCam", cam_data)
    cam_pos = tj(175.0, 165.0, 175.0)
    target = tj(6.0, 0.0, -14.0)
    cam_obj.location = cam_pos
    direction = target - cam_pos
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
    print(f"[PREVIEW] Rendered Cycles aerial overview -> {out_png}")


def build_somerset_town_valley(render_preview: bool = True):
    """
    Main entry point building & exporting the 250m Somerset River Avon Valley &
    Walled Aquae Sulis Roman Town (`as_somerset_town_valley.glb`).
    """
    print("=== Building Aquae Sulis v2 Walled Roman Town & 250m Somerset River Avon Valley ===")
    reset_scene()
    bm = bmesh.new()

    def count_tris():
        return sum(max(1, len(f.verts) - 2) for f in bm.faces)

    t0 = count_tris()
    build_somerset_terrain(bm)
    t1 = count_tris()
    build_roman_bridge(bm)
    t2 = count_tris()
    build_roman_street_network(bm)
    t3 = count_tris()
    build_roman_town_walls(bm)
    t4 = count_tris()
    build_aquae_sulis_town_buildings(bm)
    t5 = count_tris()
    build_riverside_quay_wharf_and_barge(bm)
    t6 = count_tris()

    print(
        f"[BREAKDOWN] Terrain={t1-t0} | Bridge={t2-t1} | Streets={t3-t2} | "
        f"TownWalls={t4-t3} | TownBuildings={t5-t4} | WharfBarge={t6-t5} | RawTotal={t6}"
    )

    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
    deg = [f for f in bm.faces if f.calc_area() < 1e-7]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context="FACES")

    mesh = bpy.data.meshes.new("AquaeSulisSomersetTownValley_Mesh")
    for mat in get_or_create_materials():
        mesh.materials.append(mat)
    bm.to_mesh(mesh)
    bm.free()

    # Smooth terrain & curved arches; sharp architectural stone creases > 42 deg
    for poly in mesh.polygons:
        poly.use_smooth = True
    if hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(42.0)

    bm_chk = bmesh.new()
    bm_chk.from_mesh(mesh)
    thresh = math.radians(42.0)
    for e in bm_chk.edges:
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

    tris, bad_verts = verify_exported_mesh(mesh)

    obj = bpy.data.objects.new("AquaeSulisSomersetTownValley", mesh)
    bpy.context.collection.objects.link(obj)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
    )

    kb = os.path.getsize(OUT_GLB) / 1024.0
    print(f"[EXPORTED] {OUT_GLB} | {tris:6d} tris | {kb:7.1f} KB")

    # Verify hill elevation range on the outer Cotswold ridges (R = 115..250m)
    max_hill_y = max(v.co.z for v in mesh.vertices)
    min_bed_y = min(v.co.z for v in mesh.vertices)
    print(f"[ELEVATION] Min Y = {min_bed_y:.2f}m (riverbed/foundations) | Max Y = {max_hill_y:.2f}m (Cotswold hills)")

    if render_preview:
        render_cycles_aerial_preview(PREVIEW_PNG)

    return {
        "glb_path": OUT_GLB,
        "tris": tris,
        "cutout_terrain_verts": bad_verts,
        "river_control_points": RIVER_CONTROL_POINTS,
        "town_wall_poly": TOWN_WALL_POLY,
        "exclusion_rects": EXCLUSION_RECTS,
    }


if __name__ == "__main__":
    build_somerset_town_valley(render_preview=True)
