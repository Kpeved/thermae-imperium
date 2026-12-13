#!/usr/bin/env python3
"""
aquae_sulis_v3/build_hypocausts_drain.py — Stage 1 (Open-Top Architectural Floor-Level +
Cutaway Walls Preview) of the 100% Historically Accurate Staff & Hydraulic Infrastructure
of Aquae Sulis (ZERO fictional -4.0 m cavern!).

Strictly imports every coordinate, elevation, doorway, and helper from
`aquae_sulis_v3/spec.py` (digitized from Knowles 1926 Plate I & BaNES HER 67986):
  1. Real Walkable NORTH GREAT DRAIN (GD_Z = -17.0, Y_GREAT_DRAIN = -2.00 m):
     - Stone-flagged culvert floor (Y = -2.00 m, width 1.50 m) from X = -12.3 to X = +35.6,
       angling SE from (35.6, -17.0) to (44.0, -9.5) toward the River Avon
     - Central recessed 0.35 m-deep running water channel (Y = -2.35 m), coursed weathered
       stone side walls rising to Y = +0.25 m with crisp MAT_FRIEZE coping caps
     - Open-top cutaway with transverse stone voussoir arch ribs every 4.0 m
     - West headwall sinter-stone cascade directly under Sacred Spring East SLUICE -> ARCH
     - Diagonal feeder drain branch from Great Bath NE bronze sluice (11.2, -5.4) -> (14.2, -17.0)
     - Stone maintenance stair stepping down from NE Furnace Yard
       (X = 33.0..35.4, Z = -15.5..-17.0, Y = -1.52 -> -2.00)
  2. NE East FURNACE Stoking Yard (S1, Y_FURNACE_E = -1.52 m = Knowles 5'-0" below Z):
     - Exterior sunken stone-paved stoking yard (X = 28.0..38.5, Z = -16.0..-13.2, Y = -1.52 m)
       + cement-floored furnace chamber (X = 32.5..36.1, Z = -13.2..-7.7, Y = -1.52 m)
       tucked directly between the two NE domed hot plunges
     - Tapered brick furnace firebox flue (MAT_SOOT_BRICK + glowing ember bed) firing South
       into the exposed brick pilae void (Y = -0.35..+0.55) beneath Room F & Room E
       (X = 28.4..40.2, Z = -7.4..+6.2)
     - Exterior stone steps climbing East (X = 38.3..41.7, Z = -15.6..-13.4, Y = -1.52 -> +0.45)
       up to the East Street + doorway S1_ne_furnace (Z = -13.2, X = 33.0..35.4)
  3. SW West Furnace Stoking Yard (S2, Y_FURNACE_W = -1.30 m):
     - Exterior sunken brick/stone stoking court (X = -50.5..-44.9, Z = 7.5..15.4, Y = -1.30 m)
       outside Rooms O/P & South of WEST BATH
     - Arched brick furnace flue firing East into the exposed brick pilae void
       (Y = -0.35..+0.55) beneath Rooms O/P, Laconicum M, and Room L
     - Exterior stone steps climbing West (X = -53.1..-50.3, Z = 10.0..12.4, Y = 0.00 -> -1.30)
       down through S2_sw_furnace + cutaway retaining walls around the SW stoking pit

Exports: public/assets/models/as_subterranean_hypocausts.glb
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

from aquae_sulis_v3.spec import (
    CAP_H,
    CUTAWAY_MODE,
    DOORWAYS,
    E_CALD_Z0,
    E_CALD_Z1,
    E_FURN_X0,
    E_FURN_X1,
    E_FURN_YARD_X0,
    E_FURN_YARD_X1,
    E_FURN_YARD_Z0,
    E_FURN_YARD_Z1,
    E_NORTH_Z0,
    E_NORTH_Z1,
    E_SUITE_X0,
    E_SUITE_X1,
    E_TEP_Z0,
    E_TEP_Z1,
    GD_W,
    GD_X0,
    GD_X1,
    GD_Z,
    LAC_CX,
    LAC_CZ,
    LAC_R,
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_SINTER,
    MAT_SOOT_BRICK,
    MAT_WEATHERED,
    MAT_WOOD,
    W_ATT_Z0,
    W_ATT_Z1,
    W_CALD_X0,
    W_CALD_X1,
    W_CALD_Z0,
    W_CALD_Z1,
    W_FURN_X0,
    W_FURN_X1,
    W_FURN_Z0,
    W_FURN_Z1,
    W_TEP_X0,
    W_TEP_X1,
    W_TEP_Z0,
    W_TEP_Z1,
    Y_DATUM,
    Y_FURNACE_E,
    Y_FURNACE_W,
    Y_GREAT_DRAIN,
    Y_PLAZA_EAST,
    add_cutaway_wall,
    add_pilae_grid,
    add_stone_steps,
    add_tj_box,
    add_tj_cyl,
    add_tj_quad_prism,
    export_objects_glb,
    get_or_create_materials_v2,
    merge_bm,
    merge_bm_multimat,
    reset_scene,
    tj,
    verify_watertight_mesh,
)


# ==============================================================================
# Watertight Culvert, Arch Rib, & Furnace Firebox Helpers
# ==============================================================================

def _lerp_pt(p0, p1, t: float):
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


def _add_angled_strip(
    dst,
    p0_xz: tuple,
    p1_xz: tuple,
    perp0: float,
    perp1: float,
    y0: float,
    y1: float,
    mat_idx: int,
):
    """Watertight extruded strip running from p0_xz to p1_xz, offset laterally by perp0..perp1."""
    x0, z0 = p0_xz
    x1, z1 = p1_xz
    dx, dz = x1 - x0, z1 - z0
    ln = math.hypot(dx, dz)
    if ln < 1e-4:
        return
    # Right-hand perpendicular in XZ
    nx, nz = -dz / ln, dx / ln
    pts = [
        (x0 + nx * perp0, z0 + nz * perp0),
        (x1 + nx * perp0, z1 + nz * perp0),
        (x1 + nx * perp1, z1 + nz * perp1),
        (x0 + nx * perp1, z0 + nz * perp1),
    ]
    add_tj_quad_prism(dst, pts, y0, y1, mat_idx)


def _add_sloped_angled_prism(
    dst,
    p0_xz: tuple,
    p1_xz: tuple,
    perp0: float,
    perp1: float,
    y0_bot: float,
    y0_top: float,
    y1_bot: float,
    y1_top: float,
    mat_idx: int,
):
    """Watertight 8-vertex sloped box prism from p0_xz (y0_bot..y0_top) to p1_xz (y1_bot..y1_top)."""
    x0, z0 = p0_xz
    x1, z1 = p1_xz
    dx, dz = x1 - x0, z1 - z0
    ln = math.hypot(dx, dz)
    if ln < 1e-4:
        return
    nx, nz = -dz / ln, dx / ln

    bm = bmesh.new()
    v = [
        bm.verts.new(tj(x0 + nx * perp0, y0_bot, z0 + nz * perp0)),  # 0
        bm.verts.new(tj(x0 + nx * perp1, y0_bot, z0 + nz * perp1)),  # 1
        bm.verts.new(tj(x0 + nx * perp1, y0_top, z0 + nz * perp1)),  # 2
        bm.verts.new(tj(x0 + nx * perp0, y0_top, z0 + nz * perp0)),  # 3
        bm.verts.new(tj(x1 + nx * perp0, y1_bot, z1 + nz * perp0)),  # 4
        bm.verts.new(tj(x1 + nx * perp1, y1_bot, z1 + nz * perp1)),  # 5
        bm.verts.new(tj(x1 + nx * perp1, y1_top, z1 + nz * perp1)),  # 6
        bm.verts.new(tj(x1 + nx * perp0, y1_top, z1 + nz * perp0)),  # 7
    ]
    for q in (
        (v[0], v[1], v[2], v[3]),
        (v[7], v[6], v[5], v[4]),
        (v[0], v[4], v[5], v[1]),
        (v[1], v[5], v[6], v[2]),
        (v[2], v[6], v[7], v[3]),
        (v[3], v[7], v[4], v[0]),
    ):
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def _add_transverse_arch_rib(
    dst,
    cx: float,
    cz: float,
    dir_x: float,
    dir_z: float,
    r_in: float = 0.75,
    r_out: float = 1.06,
    y_spring: float = -0.45,
    axial_t: float = 0.44,
    segs: int = 14,
    mat_arch: int = MAT_LIMESTONE,
    mat_keystone: int = MAT_FRIEZE,
):
    """
    Watertight semicircular transverse stone voussoir arch rib spanning perpendicular
    to (dir_x, dir_z), leaving clean walkable headroom underneath while giving iconic
    cutaway structural rhythm along the North Great Drain!
    """
    ln = math.hypot(dir_x, dir_z)
    if ln < 1e-5:
        return
    ux, uz = dir_x / ln, dir_z / ln       # along drain axis
    px, pz = -uz, ux                      # across drain span
    ht = axial_t * 0.5

    bm = bmesh.new()
    in_a, in_b, out_a, out_b = [], [], [], []
    for s in range(segs + 1):
        ang = math.pi * s / segs  # 0 (+perp) -> pi (-perp)
        ca, sa = math.cos(ang), math.sin(ang)
        xi = cx + px * (r_in * ca)
        zi = cz + pz * (r_in * ca)
        yi = y_spring + r_in * sa
        xo = cx + px * (r_out * ca)
        zo = cz + pz * (r_out * ca)
        yo = y_spring + r_out * sa
        in_a.append(bm.verts.new(tj(xi - ux * ht, yi, zi - uz * ht)))
        in_b.append(bm.verts.new(tj(xi + ux * ht, yi, zi + uz * ht)))
        out_a.append(bm.verts.new(tj(xo - ux * ht, yo, zo - uz * ht)))
        out_b.append(bm.verts.new(tj(xo + ux * ht, yo, zo + uz * ht)))

    mid_lo = segs // 2 - 1
    mid_hi = segs // 2
    for s in range(segs):
        m = mat_keystone if (mid_lo <= s <= mid_hi) else mat_arch
        for q in (
            (out_a[s], out_a[s + 1], in_a[s + 1], in_a[s]),
            (in_b[s], in_b[s + 1], out_b[s + 1], out_b[s]),
            (in_a[s], in_a[s + 1], in_b[s + 1], in_b[s]),
            (out_b[s], out_b[s + 1], out_a[s + 1], out_a[s]),
        ):
            f = bm.faces.new(q)
            f.material_index = m
    for idx in (0, segs):
        f = bm.faces.new((in_a[idx], out_a[idx], out_b[idx], in_b[idx]))
        f.material_index = MAT_WEATHERED
    merge_bm_multimat(dst, bm)


def _add_firewood_and_ash_props(dst, cx: float, cz: float, y_floor: float, orient: str = "x"):
    """Authentic Roman praefurnium stacked firewood logs & stone charcoal/ash bunker."""
    if orient == "x":
        # Stone fuel bunker curb
        add_tj_box(dst, cx - 1.10, cx + 1.10, y_floor, y_floor + 0.36, cz - 0.56, cz - 0.44, MAT_WEATHERED)
        add_tj_box(dst, cx - 1.10, cx + 1.10, y_floor, y_floor + 0.36, cz + 0.44, cz + 0.56, MAT_WEATHERED)
        add_tj_box(dst, cx - 1.10, cx - 0.98, y_floor, y_floor + 0.36, cz - 0.44, cz + 0.44, MAT_WEATHERED)
        # Stacked timber logs in 3 neat tiers
        for row in range(3):
            y_log = y_floor + 0.08 + row * 0.14
            count = 4 - row
            for k in range(count):
                lz = cz - 0.28 + (k + 0.5 * row) * 0.18
                add_tj_box(dst, cx - 0.92, cx + 0.88, y_log - 0.065, y_log + 0.065,
                           lz - 0.065, lz + 0.065, MAT_WOOD, bevel=0.015)
    else:
        add_tj_box(dst, cx - 0.56, cx - 0.44, y_floor, y_floor + 0.36, cz - 1.05, cz + 1.05, MAT_WEATHERED)
        add_tj_box(dst, cx + 0.44, cx + 0.56, y_floor, y_floor + 0.36, cz - 1.05, cz + 1.05, MAT_WEATHERED)
        add_tj_box(dst, cx - 0.44, cx + 0.44, y_floor, y_floor + 0.36, cz + 0.93, cz + 1.05, MAT_WEATHERED)
        for row in range(3):
            y_log = y_floor + 0.08 + row * 0.14
            count = 4 - row
            for k in range(count):
                lx = cx - 0.28 + (k + 0.5 * row) * 0.18
                add_tj_box(dst, lx - 0.065, lx + 0.065, y_log - 0.065, y_log + 0.065,
                           cz - 0.88, cz + 0.86, MAT_WOOD, bevel=0.015)


def _finalize_watertight_v3(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.32):
    """Watertight multi-material finalizer preserving strict 2-manifoldness across all solids."""
    deg = [f for f in bm.faces if f.calc_area() < 1e-7]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context="FACES")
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
                u = (co.y if n.x >= 0 else -co.y) * uv_scale
                v = co.z * uv_scale
            else:
                u = (co.x if n.y < 0 else -co.x) * uv_scale
                v = co.z * uv_scale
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


# ==============================================================================
# 1. REAL WALKABLE NORTH GREAT DRAIN (Z = -17.0, Y = -2.00 m)
# ==============================================================================

def _build_north_great_drain(bm):
    gd_x0 = GD_X0           # -12.3 (Sacred Spring East SLUICE -> ARCH)
    gd_x1 = GD_X1 + 0.10    # +35.6 (elbow turning SE toward River Avon)
    hw = GD_W * 0.5         # 0.75 m (interior Z = -17.75 .. -16.25)
    wt = 0.48               # coursed stone side wall thickness
    y_fl = Y_GREAT_DRAIN    # -2.00 m
    y_ch = y_fl - 0.35      # -2.35 m (central recessed 0.35 m-deep running water channel)
    y_bed = y_ch - 0.35     # -2.70 m (sub-bedding slab)
    y_wall_top = 0.25       # cutaway wall height up to Y = +0.25 m
    ch_hw = 0.31            # central water channel half-width (0.62 m wide; 0.44 m walkways each side)

    # 1a. Straight East-West North Great Drain Culvert (X = -12.3 .. +35.6, Z = -17.0)
    # Continuous thick stone bedding & recessed central running water trough invert
    add_tj_box(bm, gd_x0, gd_x1, y_bed, y_ch, GD_Z - hw - wt, GD_Z + hw + wt, MAT_WEATHERED)
    add_tj_box(bm, gd_x0, gd_x1, y_ch - 0.04, y_ch + 0.02, GD_Z - ch_hw, GD_Z + ch_hw, MAT_SINTER)
    # Flanking walkable Roman flagstone culvert ledges (Y = -2.00 m) on both N & S sides
    add_tj_box(bm, gd_x0, gd_x1, y_ch, y_fl, GD_Z - hw, GD_Z - ch_hw, MAT_FLAGSTONE)
    add_tj_box(bm, gd_x0, gd_x1, y_ch, y_fl, GD_Z + ch_hw, GD_Z + hw, MAT_FLAGSTONE)
    # Subtle stone kerb lips along water trough edges
    add_tj_box(bm, gd_x0, gd_x1, y_fl - 0.04, y_fl + 0.02, GD_Z - ch_hw - 0.07, GD_Z - ch_hw, MAT_WEATHERED)
    add_tj_box(bm, gd_x0, gd_x1, y_fl - 0.04, y_fl + 0.02, GD_Z + ch_hw, GD_Z + ch_hw + 0.07, MAT_WEATHERED)

    # West headwall cascade directly below Sacred Spring East SLUICE -> ARCH (X = -12.3..-11.1)
    # Central headwall stays strictly below sluice floor (Y <= -0.35) so SLUICE -> ARCH discharges
    # unobstructed onto the stepped sinter-stone waterfall cascade (Y = -0.35 -> -2.35)!
    add_tj_box(bm, gd_x0 - 0.36, gd_x0 + 0.05, y_bed, -0.35, -17.60, -16.20, MAT_WEATHERED)
    for hz0, hz1 in ((GD_Z - hw - wt, -17.60), (-16.20, GD_Z + hw + wt)):
        add_tj_box(bm, gd_x0 - 0.36, gd_x0 + 0.05, y_bed, y_wall_top, hz0, hz1, MAT_WEATHERED)
        add_tj_box(bm, gd_x0 - 0.40, gd_x0 + 0.08, y_wall_top, y_wall_top + CAP_H,
                   hz0 - 0.04, hz1 + 0.04, MAT_FRIEZE)
    for si in range(5):
        sx0 = gd_x0 + 0.05 + si * 0.22
        sx1 = sx0 + 0.24
        sy_top = -0.38 - si * 0.38
        add_tj_box(bm, sx0, sx1, y_ch, sy_top, GD_Z - hw + 0.02, GD_Z + hw - 0.02, MAT_SINTER)

    # Coursed weathered stone North side wall (continuous X = -12.3 .. +35.6, Y = -2.35 .. +0.25 + CAP_H)
    add_tj_box(bm, gd_x0, gd_x1, y_ch, y_wall_top, GD_Z - hw - wt, GD_Z - hw, MAT_WEATHERED)
    add_tj_box(bm, gd_x0 - 0.04, gd_x1 + 0.04, y_wall_top, y_wall_top + CAP_H,
               GD_Z - hw - wt - 0.04, GD_Z - hw + 0.04, MAT_FRIEZE)

    # Coursed weathered stone South side wall (split cleanly around Great Bath feeder X=13.75..14.65
    # AND NE Furnace Yard maintenance stair X=33.0..35.4!)
    south_wall_spans = [
        (gd_x0, 13.75),
        (14.65, 33.00),
        (35.40, gd_x1),
    ]
    for sx0, sx1 in south_wall_spans:
        add_tj_box(bm, sx0, sx1, y_ch, y_wall_top, GD_Z + hw, GD_Z + hw + wt, MAT_WEATHERED)
        add_tj_box(bm, sx0, sx1, y_wall_top, y_wall_top + CAP_H,
                   GD_Z + hw - 0.04, GD_Z + hw + wt + 0.04, MAT_FRIEZE)

    # Transverse stone voussoir arch ribs every 4.0 m along the straight open-top Great Drain!
    # (Skip X = 34.0 where the NE Furnace maintenance stair enters; place ribs at 32.6 & 35.45 instead)
    rib_xs = (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.0, 18.0, 22.0, 26.0, 30.0, 32.6, 35.45)
    for rx in rib_xs:
        _add_transverse_arch_rib(
            bm, rx, GD_Z, 1.0, 0.0,
            r_in=hw, r_out=hw + 0.32, y_spring=-0.45, axial_t=0.44, segs=14,
            mat_arch=MAT_LIMESTONE, mat_keystone=MAT_FRIEZE
        )

    # 1b. Angled SE Outfall Leg toward River Avon: (35.6, -17.0) -> (44.0, -9.5)
    se_p0 = (gd_x1, GD_Z)   # (35.6, -17.0)
    se_p1 = (44.0, -9.5)
    se_dx, se_dz = se_p1[0] - se_p0[0], se_p1[1] - se_p0[1]

    # Elbow floor junction disc/octagon filling the bend cleanly at (35.6, -17.0)
    add_tj_cyl(bm, gd_x1, y_bed, y_ch, GD_Z, hw + wt, hw + wt, segs=12, mat_idx=MAT_WEATHERED)
    add_tj_cyl(bm, gd_x1, y_ch, y_fl, GD_Z, hw + 0.05, hw + 0.05, segs=12, mat_idx=MAT_FLAGSTONE)
    add_tj_cyl(bm, gd_x1, y_ch, y_ch + 0.04, GD_Z, ch_hw, ch_hw, segs=10, mat_idx=MAT_SINTER)

    # Continuous recessed water channel & flanking walkway ledges along full SE outfall
    _add_angled_strip(bm, se_p0, se_p1, -(hw + wt), (hw + wt), y_bed, y_ch, MAT_WEATHERED)
    _add_angled_strip(bm, se_p0, se_p1, -ch_hw, ch_hw, y_ch - 0.04, y_ch + 0.02, MAT_SINTER)
    _add_angled_strip(bm, se_p0, se_p1, -hw, -ch_hw, y_ch, y_fl, MAT_FLAGSTONE)
    _add_angled_strip(bm, se_p0, se_p1, ch_hw, hw, y_ch, y_fl, MAT_FLAGSTONE)

    # Split SE outfall into 2 clean zones so it NEVER collides with NE Furnace Yard (Y=-1.52) or East Street (Y=0.00)!
    # Zone A (t=0.00..0.14): open elbow north of Furnace Yard
    # Zone B (t=0.14..1.00): stone-bridged subterranean culvert passing strictly UNDER NE Furnace corner & East Street to Avon!
    p_a = _lerp_pt(se_p0, se_p1, 0.14)  # (36.78, -15.95)

    # Zone A walls & coping cap
    _add_angled_strip(bm, se_p0, p_a, -(hw + wt), -hw, y_ch, y_wall_top, MAT_WEATHERED)
    _add_angled_strip(bm, se_p0, p_a, -(hw + wt + 0.04), -(hw - 0.04), y_wall_top, y_wall_top + CAP_H, MAT_FRIEZE)
    _add_angled_strip(bm, se_p0, p_a, hw, hw + wt, y_ch, y_wall_top, MAT_WEATHERED)
    _add_angled_strip(bm, se_p0, p_a, hw - 0.04, hw + wt + 0.04, y_wall_top, y_wall_top + CAP_H, MAT_FRIEZE)

    # Zone B subterranean stone-bridged culvert strictly below Y = -1.56 (clears both Furnace Yard & East Street!)
    y_bridge_top = Y_FURNACE_E - 0.04  # -1.56 m
    _add_angled_strip(bm, p_a, se_p1, -(hw + wt), -hw, y_ch, y_bridge_top, MAT_WEATHERED)
    _add_angled_strip(bm, p_a, se_p1, hw, hw + wt, y_ch, y_bridge_top, MAT_WEATHERED)
    _add_angled_strip(bm, p_a, se_p1, -(hw + wt), hw + wt, y_bridge_top - 0.18, y_bridge_top, MAT_FLAGSTONE)

    # 1c. Diagonal Feeder Drain Branch from Great Bath NE Bronze Sluice (11.2, -5.4) -> (14.2, -17.0)
    f_p0 = (11.20, -5.40)
    f_p1 = (14.20, -16.45)  # meets Great Drain South wall cleanly at X = 14.2
    f_mid = _lerp_pt(f_p0, f_p1, 0.77)  # ~(13.51, -13.91), safely outside Great Bath NE apse outer drum!
    f_hw = 0.32
    f_wt = 0.24
    # Subterranean covered feeder culvert under Great Bath & NE apse (top Y <= -0.58, well below floor Y=-0.35!)
    _add_sloped_angled_prism(bm, f_p0, f_mid, -(f_hw + f_wt), f_hw + f_wt, -1.75, -1.45, -2.20, -1.90, MAT_WEATHERED)
    _add_sloped_angled_prism(bm, f_p0, f_mid, -(f_hw + f_wt), -f_hw, -1.45, -0.78, -1.90, -0.82, MAT_WEATHERED)
    _add_sloped_angled_prism(bm, f_p0, f_mid, f_hw, f_hw + f_wt, -1.45, -0.78, -1.90, -0.82, MAT_WEATHERED)
    _add_sloped_angled_prism(bm, f_p0, f_mid, -(f_hw + f_wt), f_hw + f_wt, -0.78, -0.58, -0.82, -0.62, MAT_FLAGSTONE)
    # Open-top cutaway feeder channel North of Great Bath NE apse -> North Great Drain!
    _add_sloped_angled_prism(bm, f_mid, f_p1, -(f_hw + f_wt), f_hw + f_wt, -2.20, -1.90, y_bed, y_fl, MAT_WEATHERED)
    _add_sloped_angled_prism(bm, f_mid, f_p1, -f_hw, f_hw, -1.92, -1.88, y_ch, y_ch + 0.04, MAT_SINTER)
    _add_angled_strip(bm, f_mid, f_p1, -(f_hw + f_wt), -f_hw, -2.05, y_wall_top, MAT_WEATHERED)
    _add_angled_strip(bm, f_mid, f_p1, -(f_hw + f_wt + 0.03), -(f_hw - 0.03), y_wall_top, y_wall_top + CAP_H, MAT_FRIEZE)
    _add_angled_strip(bm, f_mid, f_p1, f_hw, f_hw + f_wt, -2.05, y_wall_top, MAT_WEATHERED)
    _add_angled_strip(bm, f_mid, f_p1, f_hw - 0.03, f_hw + f_wt + 0.03, y_wall_top, y_wall_top + CAP_H, MAT_FRIEZE)
    # Small stone arch rib spanning the feeder junction where it meets the Great Drain
    _add_transverse_arch_rib(
        bm, f_p1[0], f_p1[1] + 0.30, f_p1[0] - f_p0[0], f_p1[1] - f_p0[1],
        r_in=f_hw, r_out=f_hw + 0.24, y_spring=-0.55, axial_t=0.34, segs=10,
        mat_arch=MAT_LIMESTONE, mat_keystone=MAT_FRIEZE
    )

    # 1d. Stone Maintenance Stair stepping down from NE Furnace Yard into North Great Drain
    #     (X = 33.0..35.4, Z = -15.5..-16.45, Y = -1.52 -> -2.00)
    add_stone_steps(
        bm,
        axis="z",
        start_coord=-15.40,
        end_coord=-16.45,
        perp0=33.00,
        perp1=35.40,
        y_start=Y_FURNACE_E,
        y_end=Y_GREAT_DRAIN,
        num_steps=4,
        mat_idx=MAT_FRIEZE,
    )
    # Flanking weathered stone cheek curbs framing the maintenance stair
    add_tj_box(bm, 32.68, 33.00, y_ch, y_wall_top, -16.25, -15.35, MAT_WEATHERED)
    add_tj_box(bm, 32.64, 33.04, y_wall_top, y_wall_top + CAP_H, -16.29, -15.31, MAT_FRIEZE)
    add_tj_box(bm, 35.40, 35.72, y_ch, y_wall_top, -16.25, -15.35, MAT_WEATHERED)
    add_tj_box(bm, 35.36, 35.76, y_wall_top, y_wall_top + CAP_H, -16.29, -15.31, MAT_FRIEZE)


# ==============================================================================
# 2. NE EAST FURNACE STOKING YARD (S1, Y = -1.52 m) & EAST HYPOCAUST PILAE VOID
# ==============================================================================

def _build_ne_furnace_and_east_hypocaust(bm):
    y_f = Y_FURNACE_E  # -1.52 m (Knowles: "STONE FL. 5'-0\" BELOW Z")
    s1 = DOORWAYS["S1_ne_furnace"]

    # 2a. Exterior sunken stone-paved stoking yard (X = 28.0..38.5, Z = -16.0..-13.2, Y = -1.52)
    # Keep slab thickness 0.24 m above bridged Great Drain SE corner at X > 36.4
    add_tj_box(bm, E_FURN_YARD_X0, 36.45, y_f - 0.36, y_f, E_FURN_YARD_Z0, E_FURN_YARD_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, 36.45, E_FURN_YARD_X1, y_f - 0.08, y_f, E_FURN_YARD_Z0, E_FURN_YARD_Z1, MAT_FLAGSTONE)

    # Stacked Roman firewood & stone ash bin at the quiet West end of the stoking yard
    _add_firewood_and_ash_props(bm, 29.6, -14.6, y_f, orient="x")

    # West cutaway retaining wall enclosing the sunken NE stoking yard (X = 28.0, Z = -16.0..-13.2)
    add_cutaway_wall(
        bm,
        axis="z",
        fixed_coord=E_FURN_YARD_X0,
        span0=E_FURN_YARD_Z0,
        span1=E_FURN_YARD_Z1,
        y_floor=y_f,
        wall_h=2.45,  # rises cleanly from -1.52 up to +0.93 m (+0.48 m above East Plaza)
        thickness=0.60,
        openings=None,
        mat_idx=MAT_LIMESTONE,
        dado_h=1.52,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=0.40,
    )
    # Subterranean retaining aprons along South of yard under the twin NE hot plunges (strictly Y <= -0.02,
    # zero z-fighting with build_east_baths.py upper plunge walls!)
    add_tj_box(bm, E_FURN_YARD_X0, E_FURN_X0, y_f - 0.30, -0.02, E_FURN_YARD_Z1 - 0.10, E_FURN_YARD_Z1 + 0.35, MAT_WEATHERED)
    add_tj_box(bm, E_FURN_X1, E_FURN_YARD_X1, y_f - 0.30, -0.02, E_FURN_YARD_Z1 - 0.10, E_FURN_YARD_Z1 + 0.35, MAT_WEATHERED)

    # 2b. Sunken Furnace Chamber tucked directly BETWEEN the two NE domed hot plunges
    #     (X = 32.5..36.1, Z = -13.2..-7.7, Y = -1.52 m, Knowles "CEMENT FL.")
    add_tj_box(bm, E_FURN_X0, E_FURN_X1, y_f - 0.36, y_f, E_NORTH_Z0, E_NORTH_Z1, MAT_OPUS_RED)

    # North doorway wall at Z = -13.2 with exact S1_ne_furnace portal (X = 33.0..35.4, h = 2.60)
    add_cutaway_wall(
        bm,
        axis="x",
        fixed_coord=E_NORTH_Z0,
        span0=E_FURN_X0 - 0.24,
        span1=E_FURN_X1 + 0.24,
        y_floor=y_f,
        wall_h=2.95,  # top = +1.43 m
        thickness=0.60,
        openings=[(s1["c0"], s1["c1"], s1["y"], s1["y"] + s1["h"])],
        mat_idx=MAT_LIMESTONE,
        dado_h=1.10,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=0.35,
    )
    # Brick-lined East & West furnace chamber retaining walls (X = 32.5 & 36.1, Z = -13.2..-7.7)
    for fx in (E_FURN_X0, E_FURN_X1):
        add_cutaway_wall(
            bm,
            axis="z",
            fixed_coord=fx,
            span0=E_NORTH_Z0 + 0.30,
            span1=E_NORTH_Z1,
            y_floor=y_f,
            wall_h=2.95,
            thickness=0.48,
            openings=None,
            mat_idx=MAT_SOOT_BRICK,
            dado_h=1.00,
            dado_mat=MAT_WEATHERED,
            cap_mat=MAT_FRIEZE,
            skirt_depth=0.35,
        )

    # 2c. Tapered Brick Furnace Firebox Flue (MAT_SOOT_BRICK + glowing ember bed)
    #     Firing South from Z = -10.8 through Z = -7.7 into the exposed pilae void beneath Room F!
    f_cx = 0.5 * (E_FURN_X0 + E_FURN_X1)  # 34.30
    # Left (West) and Right (East) tapered brick firebox cheeks funneling down to 0.90 m flue throat
    w_cheek = [(32.78, -10.85), (33.52, -10.85), (33.85, -7.40), (32.78, -7.40)]
    e_cheek = [(35.08, -10.85), (35.82, -10.85), (35.82, -7.40), (34.75, -7.40)]
    add_tj_quad_prism(bm, w_cheek, y_f, 0.55, MAT_SOOT_BRICK)
    add_tj_quad_prism(bm, e_cheek, y_f, 0.55, MAT_SOOT_BRICK)
    # Sloping brick hearth bed rising from stoking floor (-1.52) into hypocaust subfloor (-0.35)
    add_tj_box(bm, 33.48, 35.12, y_f, y_f + 0.42, -10.85, -9.20, MAT_SOOT_BRICK)
    add_tj_box(bm, 33.70, 34.90, y_f, -0.72, -9.20, -8.25, MAT_SOOT_BRICK)
    add_tj_box(bm, 33.82, 34.78, y_f, -0.35, -8.25, -7.35, MAT_SOOT_BRICK)
    # Arched brick furnace hood vault & bronze stoking damper frame over the firebox throat
    _add_transverse_arch_rib(
        bm, f_cx, -10.50, 0.0, 1.0,
        r_in=0.76, r_out=1.10, y_spring=-0.55, axial_t=0.52, segs=12,
        mat_arch=MAT_SOOT_BRICK, mat_keystone=MAT_WEATHERED
    )
    _add_transverse_arch_rib(
        bm, f_cx, -9.10, 0.0, 1.0,
        r_in=0.60, r_out=0.92, y_spring=-0.30, axial_t=1.20, segs=12,
        mat_arch=MAT_SOOT_BRICK, mat_keystone=MAT_SOOT_BRICK
    )
    add_tj_box(bm, 32.78, 35.82, 0.35, 0.58, -9.80, -7.45, MAT_SOOT_BRICK)
    add_tj_box(bm, 32.74, 35.86, 0.58, 0.66, -9.84, -7.42, MAT_FRIEZE)
    # Bronze furnace mouth frame + glowing ember charcoal bed!
    add_tj_box(bm, 33.44, 33.54, y_f + 0.40, -0.30, -10.88, -10.76, MAT_BRONZE)
    add_tj_box(bm, 35.06, 35.16, y_f + 0.40, -0.30, -10.88, -10.76, MAT_BRONZE)
    add_tj_box(bm, 33.44, 35.16, -0.34, -0.24, -10.88, -10.76, MAT_BRONZE)
    # Glowing ember bed & red-hot coals inside firebox mouth
    add_tj_box(bm, 33.62, 34.98, y_f + 0.42, y_f + 0.54, -10.65, -9.35, MAT_ROOF_TILE)
    for ex, ez, er in ((33.95, -10.25, 0.24), (34.35, -9.90, 0.30), (34.68, -10.30, 0.22), (34.25, -9.55, 0.26)):
        add_tj_cyl(bm, ex, y_f + 0.48, y_f + 0.64, ez, er, er * 0.62, segs=8, mat_idx=MAT_GOLD)

    # 2d. Exposed Brick PILAE Void (Y = -0.35..+0.55) beneath Room F & Room E
    #     Bounds: X = 28.4..40.2, Z = -7.4..+6.2 (strictly below Y_HYP_FLOOR = +0.65 m!)
    y_sub = -0.35
    y_ptop = 0.55
    # Continuous terracotta brick hypocaust subfloor bed beneath Room F & Room E
    add_tj_box(bm, 28.25, 40.35, y_sub - 0.30, y_sub, -7.55, 6.35, MAT_SOOT_BRICK)
    # Room F (Women's Caldarium, Z = -7.4..-0.75) dense brick pilae stacks
    add_pilae_grid(bm, 28.4, 40.2, -7.4, -0.75, y_sub=y_sub, y_top=y_ptop, spacing=0.88)
    # Room E (Women's Tepidarium, Z = -0.05..+6.2) dense brick pilae stacks
    add_pilae_grid(bm, 28.4, 40.2, -0.05, 6.2, y_sub=y_sub, y_top=y_ptop, spacing=0.88)
    # Brick hot-air connecting flue piers under partition wall Z = -0.4 linking Room F -> Room E
    for fx_flue in (29.8, 32.1, 34.3, 36.5, 38.8):
        add_tj_box(bm, fx_flue - 0.34, fx_flue + 0.34, y_sub, y_ptop, -0.72, -0.08, MAT_SOOT_BRICK)

    # 2e. Exterior Stone Steps Climbing East (X = 38.3..40.7, Z = -15.6..-13.4, Y = -1.52 -> +0.16)
    #     Meets the West edge of the East Street Ramp (X = 40.70) flush without protruding into the carriageway!
    n_steps = 8
    sx0_all, sx1_all = 38.3, 40.70
    sz0, sz1 = -15.6, -13.4
    y_step_top = 0.16
    for i in range(n_steps):
        t0 = i / n_steps
        t1 = (i + 1) / n_steps
        ca = sx0_all + (sx1_all - sx0_all) * t0
        cb = sx0_all + (sx1_all - sx0_all) * t1
        y_step = y_f + (y_step_top - y_f) * ((i + 0.5) / n_steps)
        # Keep stair underside safely above the angled SE Great Drain culvert bridge (Y = -1.56)!
        y_soffit = max(y_f - 0.04, y_step - 0.42)
        add_tj_box(bm, ca, cb, y_soffit, y_step, sz0, sz1, MAT_FRIEZE)
    # Solid flanking limestone stairwell retaining walls (North & South of East Steps)
    for wz0, wz1 in ((-16.02, sz0), (sz1, -12.98)):
        add_tj_box(bm, sx0_all, sx1_all, y_f - 0.04, y_step_top + 0.52, wz0, wz1, MAT_WEATHERED)
        add_tj_box(bm, sx0_all - 0.04, sx1_all + 0.04, y_step_top + 0.52, y_step_top + 0.52 + CAP_H,
                   wz0 - 0.04, wz1 + 0.04, MAT_FRIEZE)


# ==============================================================================
# 3. SW WEST FURNACE STOKING YARD (S2, Y = -1.30 m) & WEST HYPOCAUST PILAE VOID
# ==============================================================================

def _build_sw_furnace_and_west_hypocaust(bm):
    y_f = Y_FURNACE_W  # -1.30 m
    s2 = DOORWAYS["S2_sw_furnace"]

    # 3a. Exterior sunken brick/stone stoking court (X = -50.5..-44.9, Z = 7.5..15.4, Y = -1.30 m)
    add_tj_box(bm, W_FURN_X0, -46.80, y_f - 0.36, y_f, W_FURN_Z0, W_FURN_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, -46.80, W_FURN_X1, y_f - 0.36, y_f, W_FURN_Z0, W_FURN_Z1, MAT_SOOT_BRICK)

    # Stacked timber fuel crib & stone ash bin at South end of SW stoking yard
    _add_firewood_and_ash_props(bm, -48.4, 14.1, y_f, orient="x")

    # 3b. Cutaway Retaining Walls around SW Stoking Pit (X = -50.5..-44.9, Z = 7.5..15.4)
    # West wall at X = -50.5 pierced ONLY by S2_sw_furnace (Z = 10.0..12.4, Y = -1.30..+1.30)
    add_cutaway_wall(
        bm,
        axis="z",
        fixed_coord=W_FURN_X0,
        span0=W_FURN_Z0 - 0.30,
        span1=W_FURN_Z1 + 0.32,
        y_floor=y_f,
        wall_h=2.95,  # rises from -1.30 up to +1.65 m (+ CAP_H)
        thickness=0.64,
        openings=[(s2["c0"], s2["c1"], s2["y"], s2["y"] + s2["h"])],
        mat_idx=MAT_LIMESTONE,
        dado_h=1.30,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=0.40,
    )
    # North retaining wall at Z = 7.5 (thickness = 0.60 -> Z = 7.20..7.80, cleanly clear of WEST BATH Z = 6.8!)
    add_cutaway_wall(
        bm,
        axis="x",
        fixed_coord=W_FURN_Z0,
        span0=W_FURN_X0,
        span1=W_FURN_X1,
        y_floor=y_f,
        wall_h=2.95,
        thickness=0.60,
        openings=None,
        mat_idx=MAT_LIMESTONE,
        dado_h=1.30,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=0.40,
    )
    # South retaining wall at Z = 15.4 (solid!)
    add_cutaway_wall(
        bm,
        axis="x",
        fixed_coord=W_FURN_Z1,
        span0=W_FURN_X0,
        span1=W_FURN_X1,
        y_floor=y_f,
        wall_h=2.95,
        thickness=0.64,
        openings=None,
        mat_idx=MAT_LIMESTONE,
        dado_h=1.30,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=0.40,
    )
    # East subterranean retaining foundation wall along X = -44.9 (strictly Y <= +0.06, zero z-fighting
    # with build_west_baths.py upper Caldarium O/P wall!), split cleanly around main & secondary furnace flues
    for ez0, ez1 in ((W_FURN_Z0, 8.40), (9.35, 10.65), (11.75, W_FURN_Z1)):
        add_tj_box(bm, W_FURN_X1 - 0.34, W_FURN_X1 + 0.16, y_f - 0.35, 0.06, ez0, ez1, MAT_WEATHERED)

    # 3c. Exterior Stone Steps Climbing West (X = -53.1..-50.3, Z = 10.0..12.4, Y = 0.00 -> -1.30)
    #     from the West service lane down through S2_sw_furnace!
    add_stone_steps(
        bm,
        axis="x",
        start_coord=-53.10,
        end_coord=-50.30,
        perp0=s2["c0"],
        perp1=s2["c1"],
        y_start=Y_DATUM,
        y_end=y_f,
        num_steps=7,
        mat_idx=MAT_FRIEZE,
    )
    # Flanking stairwell retaining cheek walls on North (Z = 9.54..10.0) & South (Z = 12.4..12.86)
    for cz0, cz1 in ((9.54, s2["c0"]), (s2["c1"], 12.86)):
        add_tj_box(bm, -53.20, W_FURN_X0 - 0.30, y_f - 0.35, 0.72, cz0, cz1, MAT_WEATHERED)
        add_tj_box(bm, -53.24, W_FURN_X0 - 0.26, 0.72, 0.72 + CAP_H, cz0 - 0.04, cz1 + 0.04, MAT_FRIEZE)

    # 3d. Arched Brick Furnace Firebox Flue Firing East (X = -46.8..-44.5, centered at Z = 11.2)
    #     into the exposed brick pilae void beneath Rooms O/P, Laconicum M, and Room L!
    flue_cz = 11.20
    # Tapered brick firebox cheeks funneling East from stoking court into 0.96 m arched flue throat
    n_cheek = [(-46.85, 9.75), (-44.55, 9.75), (-44.55, 10.72), (-46.85, 10.30)]
    s_cheek = [(-46.85, 12.10), (-44.55, 11.68), (-44.55, 12.65), (-46.85, 12.65)]
    add_tj_quad_prism(bm, n_cheek, y_f, 0.55, MAT_SOOT_BRICK)
    add_tj_quad_prism(bm, s_cheek, y_f, 0.55, MAT_SOOT_BRICK)
    # Stepped hearth rising from -1.30 up to hypocaust subfloor -0.35
    add_tj_box(bm, -46.85, -45.65, y_f, y_f + 0.36, 10.25, 12.15, MAT_SOOT_BRICK)
    add_tj_box(bm, -45.65, -44.55, y_f, -0.35, 10.68, 11.72, MAT_SOOT_BRICK)
    # Semicircular brick furnace arch mouth & vaulted flue hood
    _add_transverse_arch_rib(
        bm, -46.60, flue_cz, 1.0, 0.0,
        r_in=0.82, r_out=1.18, y_spring=-0.42, axial_t=0.52, segs=12,
        mat_arch=MAT_SOOT_BRICK, mat_keystone=MAT_WEATHERED
    )
    _add_transverse_arch_rib(
        bm, -45.55, flue_cz, 1.0, 0.0,
        r_in=0.60, r_out=0.92, y_spring=-0.22, axial_t=1.20, segs=12,
        mat_arch=MAT_SOOT_BRICK, mat_keystone=MAT_SOOT_BRICK
    )
    add_tj_box(bm, -46.20, -44.55, 0.35, 0.56, 9.75, 12.65, MAT_SOOT_BRICK)
    add_tj_box(bm, -46.24, -44.52, 0.56, 0.64, 9.71, 12.69, MAT_FRIEZE)
    # Bronze furnace stoking frame & glowing red-hot ember bed!
    add_tj_box(bm, -46.88, -46.78, y_f + 0.34, -0.18, 10.25, 10.35, MAT_BRONZE)
    add_tj_box(bm, -46.88, -46.78, y_f + 0.34, -0.18, 12.05, 12.15, MAT_BRONZE)
    add_tj_box(bm, -46.88, -46.78, -0.22, -0.12, 10.25, 12.15, MAT_BRONZE)
    add_tj_box(bm, -46.68, -45.65, y_f + 0.36, y_f + 0.48, 10.48, 11.92, MAT_ROOF_TILE)
    for ex, ez, er in ((-46.35, 10.90, 0.24), (-46.05, 11.25, 0.30), (-46.40, 11.60, 0.22), (-45.80, 11.15, 0.25)):
        add_tj_cyl(bm, ex, y_f + 0.44, y_f + 0.60, ez, er, er * 0.60, segs=8, mat_idx=MAT_GOLD)

    # Secondary auxiliary boiler flue North of main firebox (Z = 8.40..9.35, X = -46.1..-44.55)
    add_tj_box(bm, -46.10, -44.55, y_f, -0.35, 8.40, 9.35, MAT_SOOT_BRICK)
    _add_transverse_arch_rib(
        bm, -45.75, 8.88, 1.0, 0.0,
        r_in=0.40, r_out=0.66, y_spring=-0.28, axial_t=0.72, segs=10,
        mat_arch=MAT_SOOT_BRICK, mat_keystone=MAT_WEATHERED
    )

    # 3e. Exposed Brick PILAE Void (Y = -0.35..+0.55) beneath Rooms O/P, Laconicum M, and Room L!
    y_sub = -0.35
    y_ptop = 0.55

    # (i) Rooms O/P (West Caldarium: X = -44.5..-38.4, Z = 6.7..15.0)
    add_tj_box(bm, W_CALD_X0 + 0.25, W_CALD_X1 - 0.25, y_sub - 0.30, y_sub,
               W_CALD_Z0 + 0.25, W_CALD_Z1 - 0.25, MAT_SOOT_BRICK)
    add_pilae_grid(bm, W_CALD_X0 + 0.40, W_CALD_X1 - 0.40,
                   W_CALD_Z0 + 0.40, W_CALD_Z1 - 0.40, y_sub=y_sub, y_top=y_ptop, spacing=0.86)

    # (ii) Laconicum M (Circular Domed Hot Dry Sauna: cx = -35.2, cz = 13.7, r = 2.95)
    add_tj_cyl(bm, LAC_CX, y_sub - 0.30, y_sub, LAC_CZ, LAC_R, LAC_R, segs=24, mat_idx=MAT_SOOT_BRICK)
    # Brick pilae array strictly within circular radius r <= 2.48 m
    r_lim = LAC_R - 0.46
    for ix in range(-3, 4):
        for iz in range(-3, 4):
            px = LAC_CX + ix * 0.80
            pz = LAC_CZ + iz * 0.80
            if math.hypot(px - LAC_CX, pz - LAC_CZ) <= r_lim:
                add_tj_box(bm, px - 0.14, px + 0.14, y_sub, y_ptop, pz - 0.14, pz + 0.14, MAT_SOOT_BRICK)
    # Underfloor hot-air flue duct connecting Rooms O/P -> Laconicum M (X = -38.5..-37.4, Z = 12.8..14.6)
    add_tj_box(bm, -38.55, -37.20, y_sub - 0.30, y_sub, 12.75, 14.65, MAT_SOOT_BRICK)
    add_tj_box(bm, -38.40, -37.50, y_sub, y_ptop, 12.78, 13.08, MAT_SOOT_BRICK)
    add_tj_box(bm, -38.40, -37.50, y_sub, y_ptop, 14.32, 14.62, MAT_SOOT_BRICK)

    # (iii) Connecting hypocaust hot-air pilae channel under W_ATT (X = -37.6..-34.2, Z = 6.2..10.4)
    #       feeding exhaust heat smoothly from Caldarium O/P & Laconicum M northward into Room L!
    add_tj_box(bm, -38.45, -33.80, y_sub - 0.30, y_sub, W_ATT_Z0 - 0.25, W_ATT_Z1 - 0.25, MAT_SOOT_BRICK)
    add_pilae_grid(bm, -37.60, -34.10, W_ATT_Z0 + 0.35, W_ATT_Z1 - 0.45, y_sub=y_sub, y_top=y_ptop, spacing=0.88)

    # (iv) Room L (Men's Tepidarium: X = -37.6..-28.5, Z = 0.5..5.9)
    add_tj_box(bm, W_TEP_X0 + 0.25, W_TEP_X1 - 0.25, y_sub - 0.30, y_sub,
               W_TEP_Z0 + 0.25, W_TEP_Z1 - 0.25, MAT_SOOT_BRICK)
    add_pilae_grid(bm, W_TEP_X0 + 0.40, W_TEP_X1 - 0.40,
                   W_TEP_Z0 + 0.40, W_TEP_Z1 - 0.40, y_sub=y_sub, y_top=y_ptop, spacing=0.88)


# ==============================================================================
# Main Subterranean Staff Infrastructure Stage 1 Builder
# ==============================================================================

def build_hypocausts_drain():
    assert CUTAWAY_MODE, "build_hypocausts_drain.py Stage 1 requires CUTAWAY_MODE = True"
    bm = bmesh.new()

    _build_north_great_drain(bm)
    _build_ne_furnace_and_east_hypocaust(bm)
    _build_sw_furnace_and_west_hypocaust(bm)

    return _finalize_watertight_v3(bm, "AS_Subterranean_Hypocausts")


if __name__ == "__main__":
    reset_scene()
    obj = build_hypocausts_drain()
    res = verify_watertight_mesh(obj, "AS_Subterranean_Hypocausts")
    export_objects_glb([obj], "as_subterranean_hypocausts.glb")
    if res["open_edges"] > 0 or res["non_manifold"] > 0:
        sys.exit(f"ERROR: AS_Subterranean_Hypocausts not watertight: {res}")
