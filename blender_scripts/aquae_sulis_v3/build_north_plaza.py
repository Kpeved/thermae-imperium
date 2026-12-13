#!/usr/bin/env python3
"""
aquae_sulis_v3/build_north_plaza.py — Stage 1 (Open-Top Architectural Floor-Level
+ Cutaway Walls Preview) of the TRUE 1:1 Metric North-East Civic Plaza, Freestanding
12-Column Corinthian Tholos & Market Shops Portico at Aquae Sulis (Bath).

Strictly imports every coordinate, elevation, doorway, and helper from
`aquae_sulis_v3/spec.py` (Single Source of Truth):
  - NE Civic Plaza (`NP_X0..X1 = -12.3..40.7`, `NP_Z0 = -56.0`, South border `Z = -17.8`
    cleanly North of the open-top walkable North Great Drain `GD_Z = -17.0, GD_W = 1.50`):
      * Upper West Terrace (`X = -12.3..15.6, Y = +1.15 m`): Bath flagstone paving matching
        Temple East Gateway `T1`, deep stone retaining wall skirt along South edge (`Z = -17.8`,
        dropping below `Y_GREAT_DRAIN = -2.00 m`), and Knowles's `R` terrace (`STONE PAVING` +
        `STEPS` + `DWARF WALL` / `RETAINING WALL`) along `Z = -18.0..-22.0`
      * Monumental 4-Step N-S Plaza Stairway (`X = 15.6..17.7, Z = -55.5..-17.8,
        Y = +1.15 -> +0.45 m`) matching the Roman Baths Museum scale model
      * Lower East Terrace (`X = 17.7..45.0, Z = -55.5..-17.8, Y = +0.45 m`): Flagstone civic
        terrace connecting seamlessly to the East Street ramp (`X = 40.7..45.0, Z = -18.5..-12.2`)
  - Freestanding Corinthian Tholos Monument (`THOLOS_CX = 9.5, THOLOS_CZ = -32.0,
    THOLOS_R = 4.6 m, Y = +1.15 m`): 3-step circular stylobate plinth + circular ring of 12
    fluted Corinthian column bases & cutaway shafts (`CUT_WALL_H`) + central carved marble pedestal
  - Market Shops Colonnaded Portico (`X = -11.5..-4.5, Z = -33.0..-18.6, Y = +1.15 m`):
    Cutaway rear shop wall along `X = -11.5` (cleanly East of Temple Precinct wall), dividing
    shop stall walls, front timber/stone colonnade along `X = -5.2`, and carved Roman market counters

Exports:
  /home/antigravity/Kpeved/thermae-imperium/public/assets/models/as_north_plaza_tholos.glb

Run:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/aquae_sulis_v3/build_north_plaza.py
"""

import math
import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS_DIR = os.path.dirname(_THIS_DIR)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import bpy
import bmesh
from mathutils import Vector

from aquae_sulis_v3.spec import (
    CAP_H,
    CUTAWAY_MODE,
    CUT_WALL_H,
    DOORWAYS,
    E_STREET_X0,
    E_STREET_X1,
    GD_W,
    GD_Z,
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_WEATHERED,
    MAT_WOOD,
    NP_STEP_X,
    NP_X0,
    NP_X1,
    NP_Z0,
    THOLOS_CX,
    THOLOS_CZ,
    THOLOS_R,
    Y_DATUM,
    Y_GREAT_DRAIN,
    Y_PLAZA_EAST,
    Y_TEMPLE_COURT,
    add_cutaway_wall,
    add_stone_steps,
    add_tj_box,
    add_tj_cyl,
    add_tj_fluted_column,
    add_tj_lathe,
    export_objects_glb,
    get_or_create_materials_v2,
    merge_bm,
    reset_scene,
    tj,
    verify_watertight_mesh,
)


# ==============================================================================
# Watertight Cutaway Column, Sloped Ramp & Market Prop Helpers
# ==============================================================================

def _add_cutaway_fluted_column(
    dst,
    cx: float,
    y_base: float,
    cz: float,
    y_cut: float,
    r_bot: float = 0.27,
    r_top: float = 0.24,
    flutes: int = 16,
    mat_idx=MAT_LIMESTONE,
    base_mat=MAT_WEATHERED,
    cap_mat=MAT_FRIEZE,
):
    """
    Watertight Stage 1 architectural cutaway Corinthian column:
      - Stepped square Bath-stone plinth
      - Double Attic torus / scotia lathe base
      - Fluted classical entasis shaft cleanly cut at `y_cut`
      - Crisp `MAT_FRIEZE` architectural section-cut cap (`y_cut .. y_cut + CAP_H`)
    """
    height = y_cut - y_base
    if height < 0.30:
        return
    if not CUTAWAY_MODE:
        add_tj_fluted_column(
            dst, cx, y_base, cz, height, r_bot=r_bot, r_top=r_top,
            mat_idx=mat_idx, base_mat=base_mat, mat_cap=cap_mat, flutes=flutes,
        )
        return

    scale = max(0.45, r_bot / 0.38)
    plinth_h = min(0.22 * scale, height * 0.12)
    attic_h = min(0.32 * scale, height * 0.14)
    shaft_y0 = y_base + plinth_h + attic_h
    shaft_y1 = y_cut

    pw = r_bot * 1.34
    add_tj_box(dst, cx - pw, cx + pw, y_base, y_base + plinth_h * 0.72, cz - pw, cz + pw, base_mat, bevel=0.008)
    add_tj_box(
        dst,
        cx - pw * 0.92, cx + pw * 0.92,
        y_base + plinth_h * 0.72, y_base + plinth_h,
        cz - pw * 0.92, cz + pw * 0.92,
        base_mat,
    )

    ay0 = y_base + plinth_h
    attic_profile = [
        (r_bot * 1.26, ay0),
        (r_bot * 1.30, ay0 + attic_h * 0.18),
        (r_bot * 1.20, ay0 + attic_h * 0.36),
        (r_bot * 1.07, ay0 + attic_h * 0.54),
        (r_bot * 1.18, ay0 + attic_h * 0.76),
        (r_bot * 1.10, ay0 + attic_h * 0.90),
        (r_bot * 1.02, shaft_y0),
    ]
    add_tj_lathe(dst, cx, cz, attic_profile, segs=16, mat_idx=base_mat)

    n_rad = flutes * 2
    bm = bmesh.new()
    v_rings = []
    for k in range(4):
        t = k / 3.0
        y = shaft_y0 + (shaft_y1 - shaft_y0) * t
        entasis = 1.0 + 0.025 * math.sin(t * math.pi * 0.85)
        r_mid = (r_bot + (r_top - r_bot) * t) * entasis
        ring = []
        for i in range(n_rad):
            ang = 2.0 * math.pi * i / n_rad
            r = r_mid if (i % 2 == 0) else r_mid * 0.915
            ring.append(bm.verts.new(tj(cx + r * math.cos(ang), y, cz + r * math.sin(ang))))
        v_rings.append(ring)
    for k in range(len(v_rings) - 1):
        for i in range(n_rad):
            ni = (i + 1) % n_rad
            bm.faces.new((v_rings[k][i], v_rings[k][ni], v_rings[k + 1][ni], v_rings[k + 1][i]))
    bm.faces.new(list(reversed(v_rings[0])))
    bm.faces.new(v_rings[-1])
    merge_bm(dst, bm, mat_idx)

    r_cap = r_top * 1.04
    add_tj_cyl(dst, cx, y_cut, y_cut + CAP_H, cz, r_cap, r_cap * 0.98, segs=flutes, mat_idx=cap_mat)


def _add_sloped_ramp_z(dst, x0: float, x1: float, z0: float, z1: float, y_z0: float, y_z1: float, y_bot: float, mat_idx=MAT_FLAGSTONE):
    """Watertight solid sloped stone ramp prism from (z0, y_z0) to (z1, y_z1) down to flat base y_bot."""
    bm = bmesh.new()
    b00 = bm.verts.new(tj(x0, y_bot, z0))
    b10 = bm.verts.new(tj(x1, y_bot, z0))
    b11 = bm.verts.new(tj(x1, y_bot, z1))
    b01 = bm.verts.new(tj(x0, y_bot, z1))
    t00 = bm.verts.new(tj(x0, y_z0, z0))
    t10 = bm.verts.new(tj(x1, y_z0, z0))
    t11 = bm.verts.new(tj(x1, y_z1, z1))
    t01 = bm.verts.new(tj(x0, y_z1, z1))
    for q in (
        (t00, t01, t11, t10),
        (b00, b10, b11, b01),
        (b00, t00, t10, b10),
        (b11, t11, t01, b01),
        (b01, t01, t00, b00),
        (b10, t10, t11, b11),
    ):
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def _add_roman_amphora(bm, cx: float, y_base: float, cz: float, scale: float = 1.0):
    """Watertight turned terracotta Roman Dressel amphora."""
    s = scale
    profile = [
        (0.015 * s, y_base + 0.00),
        (0.060 * s, y_base + 0.05 * s),
        (0.145 * s, y_base + 0.24 * s),
        (0.185 * s, y_base + 0.44 * s),
        (0.165 * s, y_base + 0.62 * s),
        (0.078 * s, y_base + 0.72 * s),
        (0.068 * s, y_base + 0.88 * s),
        (0.102 * s, y_base + 0.94 * s),
        (0.072 * s, y_base + 0.96 * s),
        (0.048 * s, y_base + 0.91 * s),
    ]
    add_tj_lathe(bm, cx, cz, profile, segs=10, mat_idx=MAT_ROOF_TILE)


def _add_wine_barrel(bm, cx: float, y_base: float, cz: float, scale: float = 1.0):
    """Watertight Roman oak wine cask with bronze hoops."""
    s = scale
    profile = [
        (0.24 * s, y_base),
        (0.30 * s, y_base + 0.24 * s),
        (0.32 * s, y_base + 0.45 * s),
        (0.30 * s, y_base + 0.66 * s),
        (0.24 * s, y_base + 0.88 * s),
    ]
    add_tj_lathe(bm, cx, cz, profile, segs=12, mat_idx=MAT_WOOD)
    for dy, hr in ((0.14, 0.285), (0.38, 0.324), (0.72, 0.285)):
        add_tj_cyl(bm, cx, y_base + dy * s, y_base + (dy + 0.045) * s, cz, hr * s, hr * s, segs=12, mat_idx=MAT_BRONZE)


def _add_woven_basket(bm, cx: float, y_base: float, cz: float, scale: float = 1.0, goods_mat=MAT_OPUS_RED):
    """Watertight tapered Roman market basket heaped with goods."""
    s = scale
    add_tj_lathe(bm, cx, cz, [(0.16 * s, y_base), (0.21 * s, y_base + 0.20 * s), (0.23 * s, y_base + 0.34 * s)], segs=10, mat_idx=MAT_WOOD)
    add_tj_lathe(bm, cx, cz, [(0.19 * s, y_base + 0.33 * s), (0.14 * s, y_base + 0.42 * s), (0.02 * s, y_base + 0.46 * s)], segs=10, mat_idx=goods_mat)


# ==============================================================================
# 1. FREESTANDING 12-COLUMN CORINTHIAN THOLOS (THOLOS_CX = 9.5, THOLOS_CZ = -32.0)
# ==============================================================================

def _build_corinthian_tholos_cutaway(bm, th_x: float, th_z: float, y_floor: float):
    """
    Freestanding Corinthian Tholos Monument (Stage 1 Cutaway):
      - 3-step circular stylobate plinth (`THOLOS_R = 4.6 m`, Y = y_floor .. y_floor + 0.54 m)
      - Circular ring of 12 fluted Corinthian column bases & cutaway shafts (`CUT_WALL_H`)
      - Central carved fluted marble/frieze pedestal & turned bronze libation basin
    """
    # 1. 3-Step Circular Stylobate Plinth (R = 4.60 -> 4.28 -> 3.96 m)
    y_st1 = y_floor + 0.18
    y_st2 = y_floor + 0.36
    y_st3 = y_floor + 0.54
    add_tj_cyl(bm, th_x, y_floor, y_st1, th_z, THOLOS_R,        THOLOS_R,        32, MAT_WEATHERED)
    add_tj_cyl(bm, th_x, y_st1,   y_st2, th_z, THOLOS_R - 0.32, THOLOS_R - 0.32, 32, MAT_WEATHERED)
    add_tj_cyl(bm, th_x, y_st2,   y_st3, th_z, THOLOS_R - 0.64, THOLOS_R - 0.64, 32, MAT_LIMESTONE)
    # Recessed circular inner floor paving disk
    add_tj_cyl(bm, th_x, y_st3, y_st3 + 0.03, th_z, 3.22, 3.22, 28, MAT_FLAGSTONE)

    # 2. Circular Ring of 12 Fluted Corinthian Column Bases & Cutaway Shafts (`CUT_WALL_H`)
    col_r_ring = 3.60
    col_y0 = y_st3
    col_y_cut = col_y0 + CUT_WALL_H  # 1.69 + 2.95 = 4.64 m (+ CAP_H cap)
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        _add_cutaway_fluted_column(
            bm,
            th_x + col_r_ring * math.cos(ang),
            col_y0,
            th_z + col_r_ring * math.sin(ang),
            col_y_cut,
            r_bot=0.27,
            r_top=0.24,
            flutes=16,
        )

    # 3. Central Carved Marble/Limestone Fluted Pedestal & Bronze Votive Basin
    py0 = y_st3 + 0.03
    add_tj_cyl(bm, th_x, py0,        py0 + 0.14, th_z, 0.94, 0.88, 20, MAT_WEATHERED)
    add_tj_cyl(bm, th_x, py0 + 0.14, py0 + 0.26, th_z, 0.80, 0.72, 20, MAT_FRIEZE)
    # Bold 12-flute carved marble/frieze cylindrical altar-pedestal drum
    n_rad = 24
    bm_pd = bmesh.new()
    rb, rt = [], []
    for i in range(n_rad):
        a = 2.0 * math.pi * i / n_rad
        r = 0.62 if (i % 2 == 0) else 0.56
        rb.append(bm_pd.verts.new(tj(th_x + r * math.cos(a), py0 + 0.26, th_z + r * math.sin(a))))
        rt.append(bm_pd.verts.new(tj(th_x + r * math.cos(a), py0 + 1.24, th_z + r * math.sin(a))))
    for i in range(n_rad):
        ni = (i + 1) % n_rad
        bm_pd.faces.new((rb[i], rb[ni], rt[ni], rt[i]))
    bm_pd.faces.new(list(reversed(rb)))
    bm_pd.faces.new(rt)
    merge_bm(bm, bm_pd, MAT_FRIEZE)
    # Molded cornice cap & bronze sacrificial libation bowl
    add_tj_lathe(bm, th_x, th_z, [(0.62, py0 + 1.24), (0.78, py0 + 1.38), (0.75, py0 + 1.48)], segs=18, mat_idx=MAT_LIMESTONE)
    add_tj_lathe(
        bm, th_x, th_z,
        [(0.28, py0 + 1.48), (0.20, py0 + 1.54), (0.48, py0 + 1.66), (0.44, py0 + 1.69), (0.22, py0 + 1.60), (0.01, py0 + 1.62)],
        segs=16, mat_idx=MAT_BRONZE,
    )


# ==============================================================================
# 2. MARKET SHOPS COLONNADED PORTICO (X = -11.5..-4.5, Z = -33.0..-18.6)
# ==============================================================================

def _build_market_shops_cutaway(bm, y_floor: float):
    """
    Market Shops Colonnaded Portico (`X = -11.5..-4.5, Z = -33.0..-18.6, Y = +1.15 m`):
      - Cutaway rear shop wall along `X = -11.5` (cleanly East of Temple Precinct East wall `-12.3`)
      - Cutaway North & South end walls + 3 dividing shop stall walls (4 Roman tabernae bays)
      - Carved Roman stone market counters (thermopolia), timber display shelves & merchant wares
      - Front timber/stone colonnade along `X = -5.2` on raised stone stylobate kerb
    """
    x_rear = -11.50
    wt_rear = 0.54
    x_rear_in = x_rear + wt_rear * 0.5  # -11.23
    x_shop_front = -8.40
    x_col = -5.20
    z0, z1 = -33.00, -18.60
    wall_top = y_floor + CUT_WALL_H     # 1.15 + 2.95 = 4.10 m

    # 1. Cutaway Rear Shop Wall along X = -11.5 (leaves T1 gateway Z = -40..-36 100% clear!)
    add_cutaway_wall(bm, "z", x_rear, z0, z1, y_floor, wall_h=CUT_WALL_H, thickness=wt_rear, skirt_depth=0.20)

    # 2. Cutaway End Walls & 3 Dividing Stall Walls (4 equal 3.60 m shop bays!)
    n_bays = 4
    bay_zs = [z0 + (z1 - z0) * i / n_bays for i in range(n_bays + 1)]
    for idx, bz in enumerate(bay_zs):
        wt_div = 0.44 if idx in (0, n_bays) else 0.36
        # Keep wall span strictly East of rear wall inner face (`x_rear_in + 0.04`) -> zero overlap!
        add_cutaway_wall(bm, "x", bz, x_rear_in + 0.04, x_shop_front, y_floor, wall_h=CUT_WALL_H, thickness=wt_div, skirt_depth=0.10)

    # 3. Carved Roman Market Counters, Interior Shop Fittings & Wares inside each of the 4 bays
    for idx in range(n_bays):
        bz0 = bay_zs[idx] + (0.24 if idx == 0 else 0.20)
        bz1 = bay_zs[idx + 1] - (0.24 if idx == n_bays - 1 else 0.20)
        b_mid = 0.5 * (bz0 + bz1)

        # Interior red opus signinum wall accent & wooden merchant display shelves
        add_tj_box(bm, x_rear_in + 0.02, x_rear_in + 0.10, y_floor + 0.92, wall_top - 0.15, bz0 + 0.06, bz1 - 0.06, MAT_OPUS_RED)
        add_tj_box(bm, x_rear_in + 0.10, x_rear_in + 0.56, y_floor + 1.38, y_floor + 1.46, bz0 + 0.14, bz1 - 0.14, MAT_WOOD)
        add_tj_box(bm, x_rear_in + 0.10, x_rear_in + 0.56, y_floor + 2.08, y_floor + 2.16, bz0 + 0.14, bz1 - 0.14, MAT_WOOD)

        # Timber front shopframe posts flanking the open shopfront
        add_tj_box(bm, x_shop_front - 0.22, x_shop_front + 0.02, y_floor, wall_top, bz0, bz0 + 0.20, MAT_WOOD)
        add_tj_box(bm, x_shop_front - 0.22, x_shop_front + 0.02, y_floor, wall_top, bz1 - 0.20, bz1, MAT_WOOD)

        # Carved Roman Stone Market Counter (Thermopolium / Merchant Counter, leaves 1.05 m South doorway!)
        cnt_z0 = bz0 + 0.24
        cnt_z1 = bz1 - 1.10
        cnt_cz = 0.5 * (cnt_z0 + cnt_z1)
        add_tj_box(bm, x_shop_front - 0.86, x_shop_front - 0.08, y_floor, y_floor + 0.88, cnt_z0, cnt_z1, MAT_WEATHERED)
        add_tj_box(bm, x_shop_front - 0.94, x_shop_front + 0.00, y_floor + 0.88, y_floor + 0.98, cnt_z0 - 0.04, cnt_z1 + 0.04, MAT_FRIEZE, bevel=0.01)
        # Carved marble recessed dolia jar ring detail on counter top
        add_tj_cyl(bm, x_shop_front - 0.46, y_floor + 0.98, y_floor + 1.03, cnt_cz, 0.20, 0.18, 12, MAT_ROOF_TILE)

        # Stock counters & stalls with amphorae, hooped wine barrels & baskets
        if idx % 2 == 0:
            _add_woven_basket(bm, x_shop_front - 0.46, y_floor + 0.98, cnt_z0 + 0.42, scale=0.84, goods_mat=MAT_OPUS_RED)
            _add_roman_amphora(bm, x_shop_front - 0.26, y_floor, bz1 - 0.56, scale=0.92)
            _add_wine_barrel(bm, x_rear_in + 1.15, y_floor, b_mid, scale=0.92)
        else:
            _add_woven_basket(bm, x_shop_front - 0.46, y_floor + 0.98, cnt_z1 - 0.40, scale=0.84, goods_mat=MAT_GOLD)
            _add_wine_barrel(bm, x_shop_front - 0.34, y_floor, bz1 - 0.58, scale=0.84)
            _add_roman_amphora(bm, x_rear_in + 1.05, y_floor, bz0 + 0.65, scale=0.96)
            _add_roman_amphora(bm, x_rear_in + 1.32, y_floor, bz0 + 1.10, scale=0.86)

    # 4. Front Timber/Stone Colonnade along X = -5.2 (Stylobate Kerb + Step Apron + 6 Cutaway Columns!)
    stylo_top = y_floor + 0.14
    add_tj_box(bm, x_col - 0.34, x_col + 0.34, y_floor, stylo_top, z0 - 0.08, z1 + 0.08, MAT_WEATHERED)
    # Outer East step edge reaching X = -4.50 cleanly
    add_tj_box(bm, x_col + 0.34, -4.50, y_floor, y_floor + 0.07, z0 - 0.08, z1 + 0.08, MAT_LIMESTONE)

    n_cols = 6
    for i in range(n_cols):
        cz = (z0 + 0.32) + ((z1 - 0.32) - (z0 + 0.32)) * (i / (n_cols - 1))
        # Stone plinth & Attic base with fluted cutaway limestone shaft
        _add_cutaway_fluted_column(bm, x_col, stylo_top, cz, wall_top, r_bot=0.22, r_top=0.19, flutes=12)
        # Warm cedar timber tie-corbel / lintel-stub brackets at cutaway top hinting at portico timbering
        add_tj_box(bm, x_col - 0.32, x_col - 0.18, wall_top - 0.24, wall_top - 0.06, cz - 0.10, cz + 0.10, MAT_WOOD)


# ==============================================================================
# 3. CLEAN WATERTIGHT FINALIZER (ZERO GLOBAL WELDING ACROSS INDEPENDENT SOLIDS)
# ==============================================================================

def _finalize_watertight_wing(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.28):
    bm.normal_update()
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * uv_scale, co.y * uv_scale
            elif ax >= ay and ax >= az:
                u, v = co.y * uv_scale, co.z * uv_scale
            else:
                u, v = co.x * uv_scale, co.z * uv_scale
            loop[uv_layer].uv = (u, v)

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    for m in get_or_create_materials_v2():
        mesh.materials.append(m)

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(38.0)
    mesh.validate(verbose=False)
    mesh.update()
    return obj


# ==============================================================================
# 4. MAIN NORTH-EAST CIVIC PLAZA & THOLOS STAGE 1 BUILDER
# ==============================================================================

def build_north_plaza():
    bm = bmesh.new()

    y_west = Y_TEMPLE_COURT      # +1.15 m (Upper West Terrace, matching Temple East Gate T1)
    y_east = Y_PLAZA_EAST        # +0.45 m (Lower East Terrace)
    y_skirt = -0.25              # Outer terrace plinth skirt depth
    y_ret_bot = Y_GREAT_DRAIN - 0.35  # -2.35 m (deep below open-top North Great Drain floor!)

    # Exact South Plaza border strictly North of open-top North Great Drain (GD_Z - GD_W/2 = -17.75)
    plaza_z_south = -17.80
    assert plaza_z_south <= GD_Z - GD_W * 0.5 - 0.04, "Plaza South wall must clear North Great Drain!"
    ret_z0 = plaza_z_south - 0.45  # -18.25 (0.45 m thick South retaining & dwarf wall)

    # Exact 4-step N-S stairway bounds centered around spec.py NP_STEP_X = 16.5
    step_x0, step_x1 = 15.60, 17.70
    assert step_x0 < NP_STEP_X < step_x1
    east_x1 = E_STREET_X1        # 45.0 m

    # Knowles's `R` terrace bounds along Z = -22.0..-18.0 (between Market Portico & N-S stairs)
    r_x0, r_x1 = -4.20, 15.20
    r_z_steps0, r_z_steps1 = -22.00, -21.10
    r_y_pave = 0.85

    # ==========================================================================
    # A. UPPER WEST TERRACE (X = -12.3..15.6, Z = -56.0..-17.8, Y = +1.15 m)
    #    & KNOWLES'S `R` TERRACE (STONE PAVING + STEPS + DWARF/RETAINING WALL)
    # ==========================================================================
    y_w_sub = y_west - 0.16  # +0.99 m

    # 1. Main Upper West Terrace North of `R` (Z = -56.0..-22.0), split cleanly around North Cardo steps (X=3..9, Z=-56..-54.4)
    add_tj_box(bm, NP_X0, step_x0, y_skirt, y_w_sub, -54.40, r_z_steps0, MAT_WEATHERED)
    add_tj_box(bm, NP_X0, step_x0, y_w_sub, y_west,  -54.40, r_z_steps0, MAT_FLAGSTONE)
    # North edge strips flanking the North Cardo civic approach stair (X = 3.0..9.0)
    add_tj_box(bm, NP_X0, 3.00,    y_skirt, y_w_sub, NP_Z0, -54.40, MAT_WEATHERED)
    add_tj_box(bm, NP_X0, 3.00,    y_w_sub, y_west,  NP_Z0, -54.40, MAT_FLAGSTONE)
    add_tj_box(bm, 9.00,  step_x0, y_skirt, y_w_sub, NP_Z0, -54.40, MAT_WEATHERED)
    add_tj_box(bm, 9.00,  step_x0, y_w_sub, y_west,  NP_Z0, -54.40, MAT_FLAGSTONE)
    # North Cardo civic entry steps (X = 3.0..9.0, Z = -56.0..-54.4, Y = 0.00 -> +1.15 m)
    add_stone_steps(bm, "z", NP_Z0, -54.40, 3.00, 9.00, Y_DATUM, y_west, num_steps=5, mat_idx=MAT_FRIEZE)
    # Crisp North perimeter terrace coping curb flanking Cardo opening
    add_tj_box(bm, NP_X0, 3.00,    y_west, y_west + 0.22, NP_Z0, NP_Z0 + 0.45, MAT_WEATHERED)
    add_tj_box(bm, 9.00,  step_x0, y_west, y_west + 0.22, NP_Z0, NP_Z0 + 0.45, MAT_WEATHERED)

    # 2. West Apron (under Market Shops South bay) & Narrow East Cheek flanking `R` terrace (Z = -22.0..-18.25)
    add_tj_box(bm, NP_X0, r_x0,    y_skirt, y_w_sub, r_z_steps0, ret_z0, MAT_WEATHERED)
    add_tj_box(bm, NP_X0, r_x0,    y_w_sub, y_west,  r_z_steps0, ret_z0, MAT_FLAGSTONE)
    add_tj_box(bm, r_x1,  step_x0, y_skirt, y_w_sub, r_z_steps0, ret_z0, MAT_WEATHERED)
    add_tj_box(bm, r_x1,  step_x0, y_w_sub, y_west,  r_z_steps0, ret_z0, MAT_FLAGSTONE)

    # 3. Knowles's `R` Terrace (`STONE PAVING` + `STEPS` along Z = -22.0..-18.25, X = -4.2..15.2)
    add_stone_steps(bm, "z", r_z_steps0, r_z_steps1, r_x0, r_x1, y_west, r_y_pave, num_steps=2, mat_idx=MAT_FRIEZE)
    add_tj_box(bm, r_x0, r_x1, y_skirt, r_y_pave - 0.14, r_z_steps1, ret_z0, MAT_WEATHERED)
    add_tj_box(bm, r_x0, r_x1, r_y_pave - 0.14, r_y_pave, r_z_steps1, ret_z0, MAT_FLAGSTONE)
    # Flanking dressed stone cheek kerbs framing the recessed `R` terrace on West & East
    add_tj_box(bm, r_x0 - 0.28, r_x0, y_west, y_west + 0.16, r_z_steps0, ret_z0, MAT_WEATHERED)
    add_tj_box(bm, r_x1, r_x1 + 0.28, y_west, y_west + 0.16, r_z_steps0, ret_z0, MAT_WEATHERED)

    # Carved Roman stone seating benches along the `R` overlook terrace facing North toward Tholos
    for bx in (1.2, 10.0):
        add_tj_box(bm, bx - 1.25, bx + 1.25, r_y_pave + 0.44, r_y_pave + 0.54, ret_z0 - 0.72, ret_z0 - 0.18, MAT_LIMESTONE)
        for lx in (-0.95, 0.95):
            add_tj_box(bm, bx + lx - 0.12, bx + lx + 0.12, r_y_pave, r_y_pave + 0.44, ret_z0 - 0.68, ret_z0 - 0.22, MAT_FRIEZE)

    # Ceremonial Bath-stone square paving frame around the Freestanding Tholos forecourt
    tf_r = THOLOS_R + 1.35
    add_tj_box(bm, THOLOS_CX - tf_r, THOLOS_CX + tf_r, y_west, y_west + 0.02, THOLOS_CZ - tf_r, THOLOS_CZ - tf_r + 0.22, MAT_WEATHERED)
    add_tj_box(bm, THOLOS_CX - tf_r, THOLOS_CX + tf_r, y_west, y_west + 0.02, THOLOS_CZ + tf_r - 0.22, THOLOS_CZ + tf_r, MAT_WEATHERED)
    add_tj_box(bm, THOLOS_CX - tf_r, THOLOS_CX - tf_r + 0.22, y_west, y_west + 0.02, THOLOS_CZ - tf_r + 0.22, THOLOS_CZ + tf_r - 0.22, MAT_WEATHERED)
    add_tj_box(bm, THOLOS_CX + tf_r - 0.22, THOLOS_CX + tf_r, y_west, y_west + 0.02, THOLOS_CZ - tf_r + 0.22, THOLOS_CZ + tf_r - 0.22, MAT_WEATHERED)

    # ==========================================================================
    # B. MONUMENTAL 4-STEP N-S PLAZA STAIRWAY (X = 15.6..17.7, Z = -55.5..-17.8)
    #    Y = +1.15 m (West) -> +0.45 m (East)
    # ==========================================================================
    add_tj_box(bm, step_x0, step_x1, y_skirt, Y_PLAZA_EAST - 0.28, -55.50, ret_z0, MAT_WEATHERED)
    add_stone_steps(
        bm, "x", step_x1, step_x0, -55.50, ret_z0,
        y_east, y_west, num_steps=4, mat_idx=MAT_FRIEZE,
    )
    # North terminal balustrade cheek pier at Z = -56.0..-55.5
    add_tj_box(bm, step_x0, step_x1, y_skirt, y_west + 0.22, NP_Z0, -55.50, MAT_WEATHERED)
    add_tj_box(bm, step_x0 - 0.04, step_x1 + 0.04, y_west + 0.22, y_west + 0.34, NP_Z0 - 0.04, -55.46, MAT_FRIEZE)

    # ==========================================================================
    # C. LOWER EAST TERRACE (X = 17.7..45.0, Z = -55.5..-17.8, Y = +0.45 m)
    #    & SEAMLESS EAST STREET RAMP (X = 40.7..45.0, Z = -18.5..-12.2)
    # ==========================================================================
    y_e_sub = y_east - 0.14  # +0.31 m
    ramp_z0, ramp_z1 = -18.50, -12.20

    # 1. Lower East Terrace main span (X = 17.7..40.7, Z = -55.5..-18.25)
    add_tj_box(bm, step_x1, NP_X1, y_skirt, y_e_sub, NP_Z0, ret_z0, MAT_WEATHERED)
    add_tj_box(bm, step_x1, NP_X1, y_e_sub, y_east,  -55.50, ret_z0, MAT_FLAGSTONE)
    add_tj_box(bm, step_x1, NP_X1, y_e_sub, y_east + 0.16, NP_Z0, -55.50, MAT_WEATHERED)

    # 2. Lower East Terrace East flank (X = 40.7..45.0, Z = -55.5..-18.50, split cleanly for East Decumanus steps!)
    dec_z0, dec_z1 = -39.20, -32.80
    # North of Decumanus (-55.5..-39.2)
    add_tj_box(bm, E_STREET_X0, east_x1, y_skirt, y_e_sub, NP_Z0, dec_z0, MAT_WEATHERED)
    add_tj_box(bm, E_STREET_X0, east_x1, y_e_sub, y_east,  -55.50, dec_z0, MAT_FLAGSTONE)
    add_tj_box(bm, E_STREET_X0, east_x1, y_e_sub, y_east + 0.16, NP_Z0, -55.50, MAT_WEATHERED)
    # West half of Decumanus approach (X = 40.7..44.0) + 3-step transition down to East Decumanus (X = 44.0..45.0)
    add_tj_box(bm, E_STREET_X0, 44.00,   y_skirt, y_e_sub, dec_z0, dec_z1, MAT_WEATHERED)
    add_tj_box(bm, E_STREET_X0, 44.00,   y_e_sub, y_east,  dec_z0, dec_z1, MAT_FLAGSTONE)
    add_stone_steps(bm, "x", east_x1, 44.00, dec_z0, dec_z1, Y_DATUM, y_east, num_steps=3, mat_idx=MAT_FRIEZE)
    # South of Decumanus (-32.8..-18.5)
    add_tj_box(bm, E_STREET_X0, east_x1, y_skirt, y_e_sub, dec_z1, ramp_z0, MAT_WEATHERED)
    add_tj_box(bm, E_STREET_X0, east_x1, y_e_sub, y_east,  dec_z1, ramp_z0, MAT_FLAGSTONE)
    # East edge retaining curb (broken cleanly at East Decumanus Z = -39.2..-32.8)
    add_tj_box(bm, east_x1 - 0.36, east_x1, y_east, y_east + 0.14, -55.50, dec_z0, MAT_WEATHERED)
    add_tj_box(bm, east_x1 - 0.36, east_x1, y_east, y_east + 0.14, dec_z1, ramp_z0, MAT_WEATHERED)
    # (East Street ramp Z = -18.5..-12.2 is owned solely by build_south_gym.py to avoid Z-fighting!)

    # ==========================================================================
    # D. CONTINUOUS SOUTH RETAINING WALL & DWARF PARAPET BORDERING NORTH GREAT DRAIN
    #    (Z = -18.25..-17.80, X = -12.3..40.7, dropping down to Y = -2.35 m!)
    # ==========================================================================
    # West Terrace retaining wall + dwarf parapet (X = -12.3..15.6)
    add_tj_box(bm, NP_X0, step_x0, y_ret_bot, 0.00,          ret_z0, plaza_z_south, MAT_WEATHERED)
    add_tj_box(bm, NP_X0, step_x0, 0.00,      y_west,        ret_z0, plaza_z_south, MAT_LIMESTONE)
    add_tj_box(bm, NP_X0, step_x0, y_west,    y_west + 0.72, ret_z0, plaza_z_south, MAT_LIMESTONE)
    add_tj_box(bm, NP_X0, step_x0, y_west + 0.72, y_west + 0.84, ret_z0 - 0.05, plaza_z_south + 0.05, MAT_FRIEZE)

    # Stepped transition pier at South end of 4-step N-S stairway (X = 15.6..17.7)
    add_tj_box(bm, step_x0, step_x1, y_ret_bot, 0.00, ret_z0, plaza_z_south, MAT_WEATHERED)
    add_tj_box(bm, step_x0, step_x1, 0.00, y_east + 0.90, ret_z0, plaza_z_south, MAT_LIMESTONE)
    add_tj_box(bm, step_x0, step_x0 + 1.05, y_east + 0.90, y_west + 0.72, ret_z0, plaza_z_south, MAT_LIMESTONE)
    add_tj_box(bm, step_x0 - 0.04, step_x0 + 1.09, y_west + 0.72, y_west + 0.84, ret_z0 - 0.05, plaza_z_south + 0.05, MAT_FRIEZE)
    add_tj_box(bm, step_x0 + 1.05, step_x1 + 0.04, y_east + 0.90, y_east + 1.02, ret_z0 - 0.05, plaza_z_south + 0.05, MAT_FRIEZE)

    # Lower East Terrace retaining wall + dwarf parapet (X = 17.7..40.7)
    add_tj_box(bm, step_x1, NP_X1, y_ret_bot, 0.00,          ret_z0, plaza_z_south, MAT_WEATHERED)
    add_tj_box(bm, step_x1, NP_X1, 0.00,      y_east,        ret_z0, plaza_z_south, MAT_LIMESTONE)
    add_tj_box(bm, step_x1, NP_X1, y_east,    y_east + 0.84, ret_z0, plaza_z_south, MAT_LIMESTONE)
    add_tj_box(bm, step_x1, NP_X1, y_east + 0.84, y_east + 0.96, ret_z0 - 0.05, plaza_z_south + 0.05, MAT_FRIEZE)

    # Rhythmic classical dwarf-wall piers along the South terrace balustrade
    ret_zc = 0.5 * (ret_z0 + plaza_z_south)
    for px in (-11.9, -4.5, 0.6, 5.6, 10.6, 15.3):
        add_tj_box(bm, px - 0.30, px + 0.30, y_west, y_west + 0.94, ret_zc - 0.30, ret_zc + 0.30, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.35, px + 0.35, y_west + 0.94, y_west + 1.06, ret_zc - 0.35, ret_zc + 0.35, MAT_FRIEZE)
    for px in (22.5, 28.5, 34.5, 40.35):
        add_tj_box(bm, px - 0.30, px + 0.30, y_east, y_east + 1.06, ret_zc - 0.30, ret_zc + 0.30, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.35, px + 0.35, y_east + 1.06, y_east + 1.18, ret_zc - 0.35, ret_zc + 0.35, MAT_FRIEZE)

    # ==========================================================================
    # E. FREESTANDING 12-COLUMN CORINTHIAN THOLOS MONUMENT (9.5, 1.15, -32.0)
    # ==========================================================================
    _build_corinthian_tholos_cutaway(bm, THOLOS_CX, THOLOS_CZ, y_west)

    # ==========================================================================
    # F. MARKET SHOPS COLONNADED PORTICO (X = -11.5..-4.5, Z = -33.0..-18.6)
    # ==========================================================================
    _build_market_shops_cutaway(bm, y_west)

    # ==========================================================================
    # G. CIVIC PLAZA MILESTONE STELE ON LOWER EAST TERRACE
    # ==========================================================================
    ms_x, ms_z = 26.5, -36.0
    add_tj_box(bm, ms_x - 0.48, ms_x + 0.48, y_east, y_east + 0.24, ms_z - 0.48, ms_z + 0.48, MAT_WEATHERED)
    add_tj_cyl(bm, ms_x, y_east + 0.24, y_east + 1.85, ms_z, 0.25, 0.22, 14, MAT_LIMESTONE)
    add_tj_lathe(bm, ms_x, ms_z, [(0.22, y_east + 1.85), (0.29, y_east + 1.96), (0.27, y_east + 2.06), (0.04, y_east + 2.20)], segs=14, mat_idx=MAT_FRIEZE)

    obj = _finalize_watertight_wing(bm, "AsNorthPlazaTholos", uv_scale=0.30)
    return obj


def main():
    reset_scene()
    obj = build_north_plaza()
    stats = verify_watertight_mesh(obj, "as_north_plaza_tholos.glb")
    assert stats["open_edges"] == 0, f"FAILED: open_edges={stats['open_edges']}"
    assert stats["non_manifold"] == 0, f"FAILED: non_manifold={stats['non_manifold']}"
    export_objects_glb([obj], "as_north_plaza_tholos.glb")


if __name__ == "__main__":
    main()
