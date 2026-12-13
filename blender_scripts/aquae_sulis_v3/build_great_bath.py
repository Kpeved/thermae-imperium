#!/usr/bin/env python3
"""
aquae_sulis_v3/build_great_bath.py — Stage 1 (Open-Top Architectural Floor-Level +
Cutaway Walls Preview) of the TRUE 1:1 Metric Great Bath Basilica Hall at Aquae Sulis.

Strictly imports every coordinate, elevation, doorway, and architectural primitive from
`aquae_sulis_v3/spec.py` (digitized from Knowles 1926 Plate I, 9.80 px/m):
  - Datum Y_DATUM = 0.00 m
  - Surrounding Roman flagstone ambulatory around recessed Great Bath pool
    GB_POOL = (-11.8, 11.8, -5.4, 5.4), depth 1.50 m, 4 stepped sinter-stone sides,
    Mendip lead-sheet lined floor (MAT_LEAD) with raised rolled lead seam ribs
  - All 12 stepped masonry piers at GB_PIER_XS x (+/-GB_PIER_Z), cut cleanly at
    CUT_WALL_H = 2.95 m with molded bases, weathered plinths, and MAT_FRIEZE section caps
  - Knowles 1926 Hydraulics:
      * Diagonal boxed lead inlet channel (MAT_LEAD + stone kerb) entering through D1
        NW corner into the Great Bath NW apron with carved stone thermal spout hood
      * Carved limestone drinking fountain pedestal midway on North pool edge
        (x = 0.0, z = -5.85) fed by a 2-1/4" lead pipe along the North ambulatory
      * NE Bronze Sluice & grated overflow (x = 11.2, z = -5.4) angling NE toward
        the North Great Drain
  - Gaius's Bathmaster Dais inside the North-Central Rectangular Alcove
    (x = -3.2..3.2, z = -13.1..-10.5, topY = 0.24)
  - ALL 6 EXEDRAE 100% SOLID-BACKED (2 Rectangular Alcoves + 4 Semicircular Apses)
    cut cleanly at CUT_WALL_H = 2.95 m with interior carved stone benches & ZERO
    doorways through any North/South wall
  - WEST (X = -16.8) & EAST (X = +16.8) walls 100% SOLID opposite pool (Z = -6.8..+6.8),
    pierced ONLY by the 4 symmetrical corner aisle portals D1, D2, D3, D4
  - NO ROOFS / NO VAULTS in Stage 1 (CUTAWAY_MODE = True)

Exports: public/assets/models/as_great_bath.glb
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
    CUT_WALL_H,
    DOORWAYS,
    GB_EXEDRA_EAST_X,
    GB_EXEDRA_R,
    GB_EXEDRA_RECT_D,
    GB_EXEDRA_RECT_X0,
    GB_EXEDRA_RECT_X1,
    GB_EXEDRA_WEST_X,
    GB_PIER_XS,
    GB_PIER_Z,
    GB_POOL,
    GB_X0,
    GB_X1,
    GB_Z0,
    GB_Z1,
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_SINTER,
    MAT_WEATHERED,
    Y_DATUM,
    add_cutaway_apse_drum,
    add_cutaway_wall,
    add_recessed_pool_basin,
    add_tj_annular_ring,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_lathe,
    add_tj_quad_prism,
    export_objects_glb,
    get_or_create_materials_v2,
    reset_scene,
    verify_watertight_mesh,
)


# ==============================================================================
# Watertight Architectural Detail Helpers
# ==============================================================================

def _add_angled_strip(
    dst,
    p0_xz: tuple,
    p1_xz: tuple,
    offset_perp0: float,
    offset_perp1: float,
    y0: float,
    y1: float,
    mat_idx: int,
):
    """Extrudes an oriented rectangular strip between p0_xz and p1_xz in XZ."""
    x0, z0 = p0_xz
    x1, z1 = p1_xz
    dx, dz = x1 - x0, z1 - z0
    length = math.hypot(dx, dz)
    if length < 1e-4:
        return
    # Right-hand perpendicular in XZ
    nx, nz = -dz / length, dx / length
    pts = [
        (x0 + nx * offset_perp0, z0 + nz * offset_perp0),
        (x1 + nx * offset_perp0, z1 + nz * offset_perp0),
        (x1 + nx * offset_perp1, z1 + nz * offset_perp1),
        (x0 + nx * offset_perp1, z0 + nz * offset_perp1),
    ]
    add_tj_quad_prism(dst, pts, y0, y1, mat_idx)


def _add_stone_bench(
    dst,
    x0: float,
    x1: float,
    z0: float,
    z1: float,
    y_floor: float = Y_DATUM,
    seat_h: float = 0.46,
    axis: str = "x",
):
    """Carved Roman Bath-stone bench with molded seat slab and stone lion-paw supports."""
    ax0, ax1 = min(x0, x1), max(x0, x1)
    az0, az1 = min(z0, z1), max(z0, z1)
    slab_t = 0.09
    # Molded seat slab
    add_tj_box(dst, ax0, ax1, y_floor + seat_h - slab_t, y_floor + seat_h, az0, az1, MAT_FRIEZE, bevel=0.015)
    # Carved block legs recessed slightly inward
    if axis == "x":
        length = ax1 - ax0
        n_legs = max(2, int(round(length / 1.45)) + 1)
        for i in range(n_legs):
            frac = 0.12 + 0.76 * (i / max(1, n_legs - 1))
            lx = ax0 + length * frac
            add_tj_box(dst, lx - 0.11, lx + 0.11, y_floor, y_floor + seat_h - slab_t, az0 + 0.06, az1 - 0.06, MAT_WEATHERED)
            add_tj_box(dst, lx - 0.14, lx + 0.14, y_floor, y_floor + 0.08, az0 + 0.03, az1 - 0.03, MAT_WEATHERED)
    else:
        length = az1 - az0
        n_legs = max(2, int(round(length / 1.45)) + 1)
        for i in range(n_legs):
            frac = 0.12 + 0.76 * (i / max(1, n_legs - 1))
            lz = az0 + length * frac
            add_tj_box(dst, ax0 + 0.06, ax1 - 0.06, y_floor, y_floor + seat_h - slab_t, lz - 0.11, lz + 0.11, MAT_WEATHERED)
            add_tj_box(dst, ax0 + 0.03, ax1 - 0.03, y_floor, y_floor + 0.08, lz - 0.14, lz + 0.14, MAT_WEATHERED)


def _add_curved_apse_bench(
    dst,
    cx: float,
    cz: float,
    inner_r: float,
    dir_angle: float,
    y_floor: float = Y_DATUM,
    seat_h: float = 0.46,
    bench_d: float = 0.56,
    segs: int = 16,
):
    """Continuous curved carved stone bench hugging the inside of a semicircular apse."""
    ang0 = dir_angle - math.pi * 0.5 + 0.12
    ang1 = dir_angle + math.pi * 0.5 - 0.12
    r_outer = inner_r - 0.02
    r_seat_in = r_outer - bench_d
    r_leg_in = r_outer - bench_d + 0.10
    # Curved seat slab
    add_tj_annular_ring(
        dst, cx, cz, y_floor + seat_h - 0.09, y_floor + seat_h,
        r_seat_in, r_outer, segs=segs, a0=ang0, a1=ang1, mat_idx=MAT_FRIEZE
    )
    # Recessed curved plinth support & base shoe
    add_tj_annular_ring(
        dst, cx, cz, y_floor + 0.08, y_floor + seat_h - 0.09,
        r_leg_in, r_outer - 0.06, segs=segs, a0=ang0 + 0.04, a1=ang1 - 0.04, mat_idx=MAT_WEATHERED
    )
    add_tj_annular_ring(
        dst, cx, cz, y_floor, y_floor + 0.08,
        r_leg_in - 0.05, r_outer - 0.02, segs=segs, a0=ang0 + 0.02, a1=ang1 - 0.02, mat_idx=MAT_WEATHERED
    )


def _add_stepped_great_bath_pier(dst, px: float, pz: float, y_floor: float = Y_DATUM):
    """
    Authentic Bath stepped cruciform masonry pier at (px, pz), cleanly cutaway at
    CUT_WALL_H = 2.95 m with weathered lower plinth, Attic base moldings, engaged
    pilaster projections, and crisp MAT_FRIEZE architectural section cap.
    """
    pool_sign = 1.0 if pz < 0.0 else -1.0  # points from pier center toward pool edge
    aisle_sign = -pool_sign

    # Keep pool-facing edge flush on the stone pool kerb (Z = +/-5.40 vs pier center +/-5.85)
    z_pool_base = pz + pool_sign * 0.44
    z_aisle_base = pz + aisle_sign * 0.58
    zb0, zb1 = min(z_pool_base, z_aisle_base), max(z_pool_base, z_aisle_base)

    # 1. Foundation skirt & weathered lower plinth
    add_tj_box(dst, px - 0.56, px + 0.56, y_floor - 0.35, y_floor + 0.24, zb0, zb1, MAT_WEATHERED)
    # Stepped Attic base molding
    z_pool_m = pz + pool_sign * 0.40
    z_aisle_m = pz + aisle_sign * 0.52
    zm0, zm1 = min(z_pool_m, z_aisle_m), max(z_pool_m, z_aisle_m)
    add_tj_box(dst, px - 0.50, px + 0.50, y_floor + 0.24, y_floor + 0.42, zm0, zm1, MAT_WEATHERED, bevel=0.02)

    # 2. Core masonry pier shaft (weathered lower splash dado + honey-gold ashlar shaft)
    z_pool_s = pz + pool_sign * 0.35
    z_aisle_s = pz + aisle_sign * 0.44
    zs0, zs1 = min(z_pool_s, z_aisle_s), max(z_pool_s, z_aisle_s)
    dado_top = y_floor + 0.92
    cut_top = y_floor + CUT_WALL_H
    add_tj_box(dst, px - 0.44, px + 0.44, y_floor + 0.42, dado_top, zs0, zs1, MAT_WEATHERED)
    add_tj_box(dst, px - 0.44, px + 0.44, dado_top, cut_top, zs0, zs1, MAT_LIMESTONE)

    # 3. Engaged E-W arcade respond pilasters (supporting longitudinal bay arches)
    for sx in (-1.0, 1.0):
        ex0 = px + sx * 0.42
        ex1 = px + sx * 0.54
        add_tj_box(dst, min(ex0, ex1), max(ex0, ex1), y_floor + 0.42, dado_top, pz - 0.28, pz + 0.28, MAT_WEATHERED)
        add_tj_box(dst, min(ex0, ex1), max(ex0, ex1), dado_top, cut_top, pz - 0.28, pz + 0.28, MAT_LIMESTONE)

    # 4. Engaged aisle-side transverse pilaster respond (with subtle flute arris ribs!)
    a0 = pz + aisle_sign * 0.42
    a1 = pz + aisle_sign * 0.55
    add_tj_box(dst, px - 0.28, px + 0.28, y_floor + 0.42, dado_top, min(a0, a1), max(a0, a1), MAT_WEATHERED)
    add_tj_box(dst, px - 0.26, px + 0.26, dado_top, cut_top, min(a0, a1), max(a0, a1), MAT_LIMESTONE)
    # 3 vertical pilaster flute ribs facing the ambulatory aisle
    f_edge = pz + aisle_sign * 0.54
    f_tip = pz + aisle_sign * 0.58
    for fx_off in (-0.18, 0.0, 0.18):
        add_tj_box(dst, px + fx_off - 0.035, px + fx_off + 0.035, dado_top + 0.04, cut_top - 0.02,
                   min(f_edge, f_tip), max(f_edge, f_tip), MAT_FRIEZE)

    # 5. Engaged pool-side pilaster respond
    p0 = pz + pool_sign * 0.34
    p1 = pz + pool_sign * 0.42
    add_tj_box(dst, px - 0.26, px + 0.26, y_floor + 0.42, dado_top, min(p0, p1), max(p0, p1), MAT_WEATHERED)
    add_tj_box(dst, px - 0.24, px + 0.24, dado_top, cut_top, min(p0, p1), max(p0, p1), MAT_LIMESTONE)

    # 6. Crisp architectural section-cut coping cap at CUT_WALL_H = 2.95 m
    add_tj_box(dst, px - 0.57, px + 0.57, cut_top, cut_top + CAP_H, zb0 - 0.02, zb1 + 0.02, MAT_FRIEZE)


def _add_portal_jambs(dst, fixed_x: float, z0: float, z1: float, y_floor: float = Y_DATUM, wall_t: float = 0.72):
    """Adds clean classical limestone jamb pilasters framing a full-height cutaway aisle portal."""
    ht = wall_t * 0.5 + 0.05
    jt = 0.18
    cut_top = y_floor + CUT_WALL_H
    for zj in (z0, z1):
        za = zj - jt if zj == z0 else zj - 0.02
        zb = zj + 0.02 if zj == z0 else zj + jt
        add_tj_box(dst, fixed_x - ht, fixed_x + ht, y_floor, y_floor + 0.45, za, zb, MAT_WEATHERED)
        add_tj_box(dst, fixed_x - ht + 0.02, fixed_x + ht - 0.02, y_floor + 0.45, cut_top, za, zb, MAT_FRIEZE)
        add_tj_box(dst, fixed_x - ht - 0.03, fixed_x + ht + 0.03, cut_top, cut_top + CAP_H, za - 0.02, zb + 0.02, MAT_FRIEZE)


def _add_exedra_corner_pilaster(dst, x: float, z: float, y_floor: float = Y_DATUM):
    """Stepped stone respond pilaster cleanly docking straight north/south walls into exedrae."""
    cut_top = y_floor + CUT_WALL_H
    add_tj_box(dst, x - 0.42, x + 0.42, y_floor - 0.35, y_floor + 0.36, z - 0.42, z + 0.42, MAT_WEATHERED)
    add_tj_box(dst, x - 0.38, x + 0.38, y_floor + 0.36, cut_top, z - 0.38, z + 0.38, MAT_LIMESTONE)
    add_tj_box(dst, x - 0.44, x + 0.44, cut_top, cut_top + CAP_H, z - 0.44, z + 0.44, MAT_FRIEZE)


# ==============================================================================
# Watertight Multi-Material Finalizer (Preserves Individual 2-Manifold Solids)
# ==============================================================================

def _finalize_watertight_v3(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.32):
    """
    Finalizes a multi-material Aquae Sulis v3 mesh while strictly preserving 2-manifold
    watertightness across every primitive solid (open_edges=0, non_manifold=0), binding
    all 17 v2/v3 materials with world-scale box-projected UVs and 38-deg auto-smooth.
    """
    deg = [f for f in bm.faces if f.calc_area() < 1e-7]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context="FACES")
    bm.normal_update()

    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co  # Blender coords (x, -z, y)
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
# Main Great Bath Basilica Hall Stage 1 Builder
# ==============================================================================

def build_great_bath():
    assert CUTAWAY_MODE, "build_great_bath.py Stage 1 requires CUTAWAY_MODE = True"
    bm = bmesh.new()

    px0, px1, pz0, pz1 = GB_POOL  # (-11.8, 11.8, -5.4, 5.4)
    pool_depth = 1.50
    pool_floor_y = Y_DATUM - pool_depth  # -1.50 m
    wall_t = 0.72

    # --------------------------------------------------------------------------
    # 1. RECESSED GREAT BATH POOL BASIN + MENDIP LEAD SHEETS & SEAM RIBS
    # --------------------------------------------------------------------------
    add_recessed_pool_basin(
        bm,
        x0=px0,
        x1=px1,
        z0=pz0,
        z1=pz1,
        y_rim=Y_DATUM,
        depth=pool_depth,
        step_sides=("all",),
        num_steps=4,
        floor_mat=MAT_LEAD,
        step_mat=MAT_SINTER,
    )

    # Raised rolled Mendip lead sheet seam ribs (45 historic hand-cast lead sheets: 9 x 5 grid!)
    inner_x0, inner_x1 = px0 + 1.32, px1 - 1.32  # -10.48 .. +10.48 (clear of 4 steps = 1.28 m)
    inner_z0, inner_z1 = pz0 + 1.32, pz1 - 1.32  # -4.08 .. +4.08
    rib_h = 0.028
    rib_hw = 0.024
    # 8 transverse N-S lead sheet seam ribs dividing 9 bays along X
    n_sheets_x = 9
    for i in range(1, n_sheets_x):
        rx = inner_x0 + (inner_x1 - inner_x0) * (i / n_sheets_x)
        add_tj_box(bm, rx - rib_hw, rx + rib_hw, pool_floor_y - 0.005, pool_floor_y + rib_h,
                   inner_z0, inner_z1, MAT_LEAD, bevel=0.006)
    # 4 longitudinal E-W lead sheet seam ribs dividing 5 rows along Z
    n_sheets_z = 5
    for j in range(1, n_sheets_z):
        rz = inner_z0 + (inner_z1 - inner_z0) * (j / n_sheets_z)
        add_tj_box(bm, inner_x0, inner_x1, pool_floor_y - 0.005, pool_floor_y + rib_h,
                   rz - rib_hw, rz + rib_hw, MAT_LEAD, bevel=0.006)

    # --------------------------------------------------------------------------
    # 2. AMBULATORY FLAGSTONE FLOOR & RECTANGULAR ALCOVE PAVEMENTS (Y_DATUM = 0.00)
    # --------------------------------------------------------------------------
    slab_bot = Y_DATUM - 0.35
    # North & South ambulatories
    add_tj_box(bm, GB_X0, GB_X1, slab_bot, Y_DATUM, GB_Z0, pz0, MAT_FLAGSTONE)
    add_tj_box(bm, GB_X0, GB_X1, slab_bot, Y_DATUM, pz1, GB_Z1, MAT_FLAGSTONE)
    # West & East ambulatories
    add_tj_box(bm, GB_X0, px0, slab_bot, Y_DATUM, pz0, pz1, MAT_FLAGSTONE)
    add_tj_box(bm, px1, GB_X1, slab_bot, Y_DATUM, pz0, pz1, MAT_FLAGSTONE)
    # North-Central & South-Central Rectangular Alcove floors
    add_tj_box(bm, GB_EXEDRA_RECT_X0, GB_EXEDRA_RECT_X1, slab_bot, Y_DATUM,
               GB_Z0 - GB_EXEDRA_RECT_D, GB_Z0, MAT_FLAGSTONE)
    add_tj_box(bm, GB_EXEDRA_RECT_X0, GB_EXEDRA_RECT_X1, slab_bot, Y_DATUM,
               GB_Z1, GB_Z1 + GB_EXEDRA_RECT_D, MAT_FLAGSTONE)

    # Subtle weathered Bath-stone kerb lip framing the Great Bath pool rim
    kerb_w = 0.32
    kerb_y0, kerb_y1 = Y_DATUM - 0.02, Y_DATUM + 0.022
    # South kerb (continuous)
    add_tj_box(bm, px0 - kerb_w, px1 + kerb_w, kerb_y0, kerb_y1, pz1, pz1 + kerb_w, MAT_WEATHERED)
    # West & East kerbs (continuous)
    add_tj_box(bm, px0 - kerb_w, px0, kerb_y0, kerb_y1, pz0, pz1, MAT_WEATHERED)
    add_tj_box(bm, px1, px1 + kerb_w, kerb_y0, kerb_y1, pz0, pz1, MAT_WEATHERED)
    # North kerb split cleanly around NW inlet (-9.6), North drinking pedestal (0.0), and NE bronze sluice (+11.2)
    add_tj_box(bm, px0 - kerb_w, -10.25, kerb_y0, kerb_y1, pz0 - kerb_w, pz0, MAT_WEATHERED)
    add_tj_box(bm, -8.95, -0.56, kerb_y0, kerb_y1, pz0 - kerb_w, pz0, MAT_WEATHERED)
    add_tj_box(bm, 0.56, 10.65, kerb_y0, kerb_y1, pz0 - kerb_w, pz0, MAT_WEATHERED)
    add_tj_box(bm, 11.75, px1 + kerb_w, kerb_y0, kerb_y1, pz0 - kerb_w, pz0, MAT_WEATHERED)

    # --------------------------------------------------------------------------
    # 3. ALL 12 STEPPED MASONRY PIERS AT GB_PIER_XS x (+/-GB_PIER_Z)
    # --------------------------------------------------------------------------
    for px in GB_PIER_XS:
        for pz in (-GB_PIER_Z, GB_PIER_Z):
            _add_stepped_great_bath_pier(bm, px, pz, y_floor=Y_DATUM)

    # --------------------------------------------------------------------------
    # 4. HYDRAULICS (KNOWLES 1926): NW LEAD INLET, NORTH FOUNTAIN & NE SLUICE
    # --------------------------------------------------------------------------
    # 4a. Diagonal boxed Mendip lead inlet channel coming through D1 NW corner
    #     Seamlessly connects from build_sacred_spring.py at (-16.8, -9.25) -> (-9.6, -5.4)
    inlet_p0 = (-16.80, -9.25)
    inlet_p1 = (-9.60, -5.40)
    # Central lead channel floor & raised lead trough sides (MAT_LEAD)
    _add_angled_strip(bm, inlet_p0, inlet_p1, -0.17, 0.17, Y_DATUM - 0.07, Y_DATUM + 0.018, MAT_LEAD)
    _add_angled_strip(bm, inlet_p0, inlet_p1, -0.19, -0.13, Y_DATUM + 0.01, Y_DATUM + 0.055, MAT_LEAD)
    _add_angled_strip(bm, inlet_p0, inlet_p1, 0.13, 0.19, Y_DATUM + 0.01, Y_DATUM + 0.055, MAT_LEAD)
    # Flanking carved weathered Bath-stone box kerbs
    _add_angled_strip(bm, inlet_p0, inlet_p1, -0.31, -0.19, Y_DATUM - 0.04, Y_DATUM + 0.075, MAT_WEATHERED)
    _add_angled_strip(bm, inlet_p0, inlet_p1, 0.19, 0.31, Y_DATUM - 0.04, Y_DATUM + 0.075, MAT_WEATHERED)

    # Carved limestone thermal inlet spout hood & bronze cascade apron at NW pool rim (-9.6, -5.4)
    add_tj_box(bm, -10.18, -9.02, Y_DATUM - 0.32, Y_DATUM + 0.18, pz0 - 0.52, pz0 + 0.14, MAT_WEATHERED, bevel=0.015)
    add_tj_box(bm, -10.02, -9.18, Y_DATUM + 0.18, Y_DATUM + 0.82, pz0 - 0.44, pz0 + 0.04, MAT_LIMESTONE)
    add_tj_box(bm, -10.12, -9.08, Y_DATUM + 0.82, Y_DATUM + 0.98, pz0 - 0.50, pz0 + 0.12, MAT_FRIEZE, bevel=0.015)
    # Bronze splash trough & angled hot-spring discharge spout projecting over top step
    add_tj_box(bm, -9.86, -9.34, Y_DATUM + 0.18, Y_DATUM + 0.28, pz0 - 0.08, pz0 + 0.34, MAT_BRONZE)
    add_tj_beam_3d(bm, (-9.60, Y_DATUM + 0.56, pz0 - 0.26), (-9.46, Y_DATUM + 0.44, pz0 + 0.26),
                   0.08, 0.07, MAT_BRONZE)

    # 4b. Carved limestone drinking fountain pedestal midway on North pool edge (x = 0.0, z = -5.85)
    #     Fed by a 2-1/4" Mendip lead pipe running along the North ambulatory!
    # 2-1/4" (~0.057 m outer diameter) lead supply pipe recessed in a narrow stone chase
    # tapping off the NW lead inlet channel at (-10.4, -6.30) -> (0.0, -6.30) -> (0.0, -5.85)
    add_tj_box(bm, -10.45, 0.08, Y_DATUM - 0.03, Y_DATUM + 0.025, -6.42, -6.34, MAT_WEATHERED)
    add_tj_box(bm, -10.45, 0.08, Y_DATUM - 0.03, Y_DATUM + 0.025, -6.26, -6.18, MAT_WEATHERED)
    add_tj_beam_3d(bm, (-10.40, Y_DATUM + 0.018, -6.30), (0.0, Y_DATUM + 0.018, -6.30), 0.032, 0.032, MAT_LEAD)
    add_tj_beam_3d(bm, (0.0, Y_DATUM + 0.018, -6.30), (0.0, Y_DATUM + 0.018, -5.85), 0.032, 0.032, MAT_LEAD)
    # Lead solder collar rings every ~1.8 m along the supply pipe
    for sx in (-9.0, -7.2, -5.4, -3.6, -1.8):
        add_tj_box(bm, sx - 0.04, sx + 0.04, Y_DATUM - 0.01, Y_DATUM + 0.055, -6.345, -6.255, MAT_LEAD)

    # Drinking fountain stepped plinth & lathe-turned classical Bath limestone basin at (0.0, -5.85)
    df_x, df_z = 0.0, -5.85
    add_tj_box(bm, df_x - 0.52, df_x + 0.52, Y_DATUM - 0.06, Y_DATUM + 0.16,
               df_z - 0.48, df_z + 0.45, MAT_WEATHERED, bevel=0.015)
    add_tj_lathe(
        bm,
        df_x,
        df_z,
        [
            (0.40, Y_DATUM + 0.16),
            (0.35, Y_DATUM + 0.28),
            (0.25, Y_DATUM + 0.40),
            (0.22, Y_DATUM + 0.84),
            (0.32, Y_DATUM + 0.94),
            (0.46, Y_DATUM + 1.04),
            (0.50, Y_DATUM + 1.14),
            (0.42, Y_DATUM + 1.16),
            (0.34, Y_DATUM + 1.04),
            (0.01, Y_DATUM + 1.02),
        ],
        segs=16,
        mat_idx=MAT_LIMESTONE,
    )
    add_tj_cyl(bm, df_x, Y_DATUM + 1.02, Y_DATUM + 1.10, df_z, 0.33, 0.39, segs=16, mat_idx=MAT_BRONZE)
    add_tj_cyl(bm, df_x, Y_DATUM + 1.08, Y_DATUM + 1.24, df_z, 0.045, 0.036, segs=10, mat_idx=MAT_BRONZE)

    # 4c. NE Bronze Sluice & grated overflow at (x = 11.2, z = -5.4) angling NE toward North Great Drain
    sl_x, sl_z = 11.2, pz0  # (11.2, -5.4)
    # Stone sluice surround kerb
    add_tj_box(bm, sl_x - 0.55, sl_x + 0.55, Y_DATUM - 0.32, Y_DATUM + 0.04, sl_z - 0.50, sl_z + 0.18, MAT_WEATHERED)
    # Recessed lead-lined sluice weir trough
    add_tj_box(bm, sl_x - 0.36, sl_x + 0.36, Y_DATUM - 0.28, Y_DATUM - 0.06, sl_z - 0.44, sl_z + 0.16, MAT_LEAD)
    # Bronze sluice gate frame, twin upright lifting guides & crossbar
    add_tj_box(bm, sl_x - 0.42, sl_x - 0.33, Y_DATUM - 0.26, Y_DATUM + 0.68, sl_z - 0.12, sl_z + 0.04, MAT_BRONZE)
    add_tj_box(bm, sl_x + 0.33, sl_x + 0.42, Y_DATUM - 0.26, Y_DATUM + 0.68, sl_z - 0.12, sl_z + 0.04, MAT_BRONZE)
    add_tj_box(bm, sl_x - 0.44, sl_x + 0.44, Y_DATUM + 0.60, Y_DATUM + 0.70, sl_z - 0.14, sl_z + 0.06, MAT_BRONZE)
    # Slotted bronze sluice paddle plate + central lifting spindle
    add_tj_box(bm, sl_x - 0.33, sl_x + 0.33, Y_DATUM - 0.18, Y_DATUM + 0.34, sl_z - 0.07, sl_z - 0.01, MAT_BRONZE)
    add_tj_cyl(bm, sl_x, Y_DATUM + 0.34, Y_DATUM + 0.84, sl_z - 0.04, 0.032, 0.032, segs=8, mat_idx=MAT_BRONZE)
    # Angled NE grated overflow channel in the ambulatory pavement heading toward (14.2, -17.0)
    ov_p0 = (11.20, -5.60)
    ov_p1 = (11.86, -8.15)  # angles cleanly NE between Pier 6 (12.2, -5.85) and Pier 5 (7.32, -5.85)
    _add_angled_strip(bm, ov_p0, ov_p1, -0.34, -0.22, Y_DATUM - 0.04, Y_DATUM + 0.045, MAT_WEATHERED)
    _add_angled_strip(bm, ov_p0, ov_p1, 0.22, 0.34, Y_DATUM - 0.04, Y_DATUM + 0.045, MAT_WEATHERED)
    _add_angled_strip(bm, ov_p0, ov_p1, -0.22, 0.22, Y_DATUM - 0.12, Y_DATUM - 0.01, MAT_LEAD)
    # Bronze overflow grate bars across the angled trough
    for gi in range(1, 10):
        t = gi / 10.0
        gx = ov_p0[0] + (ov_p1[0] - ov_p0[0]) * t
        gz = ov_p0[1] + (ov_p1[1] - ov_p0[1]) * t
        add_tj_beam_3d(bm, (gx - 0.22, Y_DATUM + 0.015, gz + 0.055),
                       (gx + 0.22, Y_DATUM + 0.015, gz - 0.055), 0.022, 0.016, MAT_BRONZE)

    # --------------------------------------------------------------------------
    # 5. GAIUS'S BATHMASTER DAIS IN NORTH-CENTRAL RECTANGULAR ALCOVE
    #    Exact bounds: x = -3.2..3.2, z = -13.1..-10.5, topY = 0.24
    # --------------------------------------------------------------------------
    dais_top = 0.24
    # Front half-step rising cleanly from Y = 0.00 to 0.12 along z = -10.82..-10.50
    add_tj_box(bm, -3.2, 3.2, Y_DATUM - 0.04, 0.12, -10.82, -10.50, MAT_WEATHERED, bevel=0.01)
    # Main dais platform at exact topY = 0.24
    add_tj_box(bm, -3.2, 3.2, Y_DATUM - 0.04, 0.18, -13.10, -10.82, MAT_WEATHERED)
    add_tj_box(bm, -3.22, 3.22, 0.18, dais_top, -13.12, -10.80, MAT_FRIEZE, bevel=0.012)
    # Low carved balustrade corner pedestals flanking the dais entry
    for sx in (-1.0, 1.0):
        bx0 = sx * 2.68 if sx > 0 else -3.20
        bx1 = 3.20 if sx > 0 else sx * 2.68
        add_tj_box(bm, bx0, bx1, dais_top, dais_top + 0.36, -11.30, -10.82, MAT_LIMESTONE, bevel=0.015)
        add_tj_box(bm, bx0 - 0.03, bx1 + 0.03, dais_top + 0.36, dais_top + 0.44, -11.33, -10.79, MAT_FRIEZE)
    # Bathmaster ceremonial carved stone seat bench along back North wall of dais
    _add_stone_bench(bm, -2.50, 2.50, -13.06, -12.48, y_floor=dais_top, seat_h=0.46, axis="x")

    # --------------------------------------------------------------------------
    # 6. ALL 6 SOLID-BACKED EXEDRAE (ZERO DOORWAY ON NORTH OR SOUTH!)
    # --------------------------------------------------------------------------
    # 6a. 2 Rectangular Central Alcoves (X = -3.8..3.8, Z = -13.6..-10.5 and +10.5..+13.6)
    n_alc_z = GB_Z0 - GB_EXEDRA_RECT_D  # -13.6
    s_alc_z = GB_Z1 + GB_EXEDRA_RECT_D  # +13.6
    # North-Central Rectangular Alcove (100% solid-backed)
    add_cutaway_wall(bm, "x", n_alc_z, GB_EXEDRA_RECT_X0 - 0.36, GB_EXEDRA_RECT_X1 + 0.36,
                     Y_DATUM, CUT_WALL_H, thickness=wall_t, dado_mat=MAT_WEATHERED)
    add_cutaway_wall(bm, "z", GB_EXEDRA_RECT_X0, n_alc_z, GB_Z0,
                     Y_DATUM, CUT_WALL_H, thickness=wall_t, dado_mat=MAT_WEATHERED)
    add_cutaway_wall(bm, "z", GB_EXEDRA_RECT_X1, n_alc_z, GB_Z0,
                     Y_DATUM, CUT_WALL_H, thickness=wall_t, dado_mat=MAT_WEATHERED)
    # Side stone benches inside North-Central Alcove flanking Gaius's Dais
    _add_stone_bench(bm, -3.42, -2.92, -12.95, -11.35, y_floor=dais_top, seat_h=0.42, axis="z")
    _add_stone_bench(bm, 2.92, 3.42, -12.95, -11.35, y_floor=dais_top, seat_h=0.42, axis="z")

    # South-Central Rectangular Alcove (100% SOLID-BACKED — ZERO doorway!)
    add_cutaway_wall(bm, "x", s_alc_z, GB_EXEDRA_RECT_X0 - 0.36, GB_EXEDRA_RECT_X1 + 0.36,
                     Y_DATUM, CUT_WALL_H, thickness=wall_t, dado_mat=MAT_WEATHERED)
    add_cutaway_wall(bm, "z", GB_EXEDRA_RECT_X0, GB_Z1, s_alc_z,
                     Y_DATUM, CUT_WALL_H, thickness=wall_t, dado_mat=MAT_WEATHERED)
    add_cutaway_wall(bm, "z", GB_EXEDRA_RECT_X1, GB_Z1, s_alc_z,
                     Y_DATUM, CUT_WALL_H, thickness=wall_t, dado_mat=MAT_WEATHERED)
    # Continuous U-shaped stone perimeter benches inside South-Central Alcove
    _add_stone_bench(bm, -3.38, 3.38, s_alc_z - 0.94, s_alc_z - 0.38, y_floor=Y_DATUM, seat_h=0.46, axis="x")
    _add_stone_bench(bm, -3.40, -2.84, GB_Z1 + 0.42, s_alc_z - 0.96, y_floor=Y_DATUM, seat_h=0.46, axis="z")
    _add_stone_bench(bm, 2.84, 3.40, GB_Z1 + 0.42, s_alc_z - 0.96, y_floor=Y_DATUM, seat_h=0.46, axis="z")

    # 6b. 4 Semicircular Solid-Backed Apses (X = +/-10.8, Z = +/-10.5, R = 3.1 m)
    apse_wt = 0.65
    for ax in (GB_EXEDRA_WEST_X, GB_EXEDRA_EAST_X):
        for az, dir_ang in ((GB_Z0, -math.pi * 0.5), (GB_Z1, math.pi * 0.5)):
            add_cutaway_apse_drum(
                bm,
                cx=ax,
                cz=az,
                inner_r=GB_EXEDRA_R,
                y_floor=Y_DATUM,
                wall_h=CUT_WALL_H,
                dir_angle=dir_ang,
                wall_t=apse_wt,
                int_mat=MAT_OPUS_RED,
                ext_mat=MAT_LIMESTONE,
                cap_mat=MAT_FRIEZE,
                segs=20,
                plunge_depth=0.0,
            )
            # Crisp raised section-cut coping cap ring matching straight cutaway walls (+CAP_H)
            add_tj_annular_ring(
                bm,
                cx=ax,
                cz=az,
                y0=Y_DATUM + CUT_WALL_H,
                y1=Y_DATUM + CUT_WALL_H + CAP_H,
                r_in=GB_EXEDRA_R - 0.04,
                r_out=GB_EXEDRA_R + apse_wt + 0.04,
                segs=20,
                a0=dir_ang - math.pi * 0.5,
                a1=dir_ang + math.pi * 0.5,
                mat_idx=MAT_FRIEZE,
            )
            # Curved stone perimeter bench inside every semicircular apse
            _add_curved_apse_bench(bm, ax, az, GB_EXEDRA_R, dir_ang, y_floor=Y_DATUM, segs=16)

    # --------------------------------------------------------------------------
    # 7. SOLID NORTH & SOUTH PERIMETER WALL SEGMENTS BETWEEN EXEDRAE (Z = +/-10.5)
    # --------------------------------------------------------------------------
    w_apse_x0 = GB_EXEDRA_WEST_X - GB_EXEDRA_R  # -13.9
    w_apse_x1 = GB_EXEDRA_WEST_X + GB_EXEDRA_R  # -7.7
    e_apse_x0 = GB_EXEDRA_EAST_X - GB_EXEDRA_R  # +7.7
    e_apse_x1 = GB_EXEDRA_EAST_X + GB_EXEDRA_R  # +13.9

    ns_segments = [
        (GB_X0, w_apse_x0),
        (w_apse_x1, GB_EXEDRA_RECT_X0),
        (GB_EXEDRA_RECT_X1, e_apse_x0),
        (e_apse_x1, GB_X1),
    ]
    for gz in (GB_Z0, GB_Z1):
        for s0, s1 in ns_segments:
            add_cutaway_wall(bm, "x", gz, s0, s1, Y_DATUM, CUT_WALL_H, thickness=wall_t, dado_mat=MAT_WEATHERED)
        # Respond pilasters framing all 6 exedra openings
        for rx in (w_apse_x0, w_apse_x1, GB_EXEDRA_RECT_X0, GB_EXEDRA_RECT_X1, e_apse_x0, e_apse_x1):
            _add_exedra_corner_pilaster(bm, rx, gz, y_floor=Y_DATUM)

    # Stone benches along the solid inner N/S wall bays between apses & central alcoves
    for bx0, bx1 in ((-7.15, -4.35), (4.35, 7.15)):
        _add_stone_bench(bm, bx0, bx1, GB_Z0 + 0.38, GB_Z0 + 0.92, y_floor=Y_DATUM, seat_h=0.46, axis="x")
        _add_stone_bench(bm, bx0, bx1, GB_Z1 - 0.92, GB_Z1 - 0.38, y_floor=Y_DATUM, seat_h=0.46, axis="x")

    # --------------------------------------------------------------------------
    # 8. WEST WALL (X = -16.8) & EAST WALL (X = +16.8)
    #    100% SOLID OPPOSITE POOL (Z = -6.8..+6.8)!
    #    ONLY THE 4 SYMMETRICAL CORNER AISLE PORTALS FROM spec.DOORWAYS!
    # --------------------------------------------------------------------------
    d1 = DOORWAYS["D1_gb_nw_passage"]
    d2 = DOORWAYS["D2_gb_sw_vestibule"]
    d3 = DOORWAYS["D3_gb_ne_lucas"]
    d4 = DOORWAYS["D4_gb_se_lucas"]

    west_openings = [
        (d1["c0"], d1["c1"], d1["y"], d1["y"] + d1["h"]),
        (d2["c0"], d2["c1"], d2["y"], d2["y"] + d2["h"]),
    ]
    east_openings = [
        (d3["c0"], d3["c1"], d3["y"], d3["y"] + d3["h"]),
        (d4["c0"], d4["c1"], d4["y"], d4["y"] + d4["h"]),
    ]

    add_cutaway_wall(
        bm, "z", GB_X0, GB_Z0 - 0.36, GB_Z1 + 0.36,
        Y_DATUM, CUT_WALL_H, thickness=wall_t, openings=west_openings, dado_mat=MAT_WEATHERED
    )
    add_cutaway_wall(
        bm, "z", GB_X1, GB_Z0 - 0.36, GB_Z1 + 0.36,
        Y_DATUM, CUT_WALL_H, thickness=wall_t, openings=east_openings, dado_mat=MAT_WEATHERED
    )

    # Crisp classical jamb pilasters framing all 4 symmetrical corner aisle portals
    _add_portal_jambs(bm, GB_X0, d1["c0"], d1["c1"], y_floor=Y_DATUM, wall_t=wall_t)
    _add_portal_jambs(bm, GB_X0, d2["c0"], d2["c1"], y_floor=Y_DATUM, wall_t=wall_t)
    _add_portal_jambs(bm, GB_X1, d3["c0"], d3["c1"], y_floor=Y_DATUM, wall_t=wall_t)
    _add_portal_jambs(bm, GB_X1, d4["c0"], d4["c1"], y_floor=Y_DATUM, wall_t=wall_t)

    # Engaged decorative pilasters & stone benches along the solid center West & East pool walls
    for wx, inward in ((GB_X0, 1.0), (GB_X1, -1.0)):
        for pz_pil in (-4.4, 0.0, 4.4):
            pxa = wx + inward * 0.34
            pxb = wx + inward * 0.50
            add_tj_box(bm, min(pxa, pxb), max(pxa, pxb), Y_DATUM, Y_DATUM + 0.42,
                       pz_pil - 0.30, pz_pil + 0.30, MAT_WEATHERED)
            add_tj_box(bm, min(pxa, pxb), max(pxa, pxb), Y_DATUM + 0.42, Y_DATUM + CUT_WALL_H,
                       pz_pil - 0.25, pz_pil + 0.25, MAT_LIMESTONE)
            add_tj_box(bm, min(pxa, pxb) - 0.02, max(pxa, pxb) + 0.02,
                       Y_DATUM + CUT_WALL_H, Y_DATUM + CUT_WALL_H + CAP_H,
                       pz_pil - 0.30, pz_pil + 0.30, MAT_FRIEZE)
        # Benches nestled between the pilasters facing the pool
        bx0 = wx + inward * 0.40
        bx1 = wx + inward * 0.94
        _add_stone_bench(bm, bx0, bx1, -3.75, -0.65, y_floor=Y_DATUM, seat_h=0.46, axis="z")
        _add_stone_bench(bm, bx0, bx1, 0.65, 3.75, y_floor=Y_DATUM, seat_h=0.46, axis="z")

    return _finalize_watertight_v3(bm, "AS_Great_Bath")


if __name__ == "__main__":
    reset_scene()
    obj = build_great_bath()
    res = verify_watertight_mesh(obj, "AS_Great_Bath")
    export_objects_glb([obj], "as_great_bath.glb")
    if res["open_edges"] > 0 or res["non_manifold"] > 0:
        sys.exit(f"ERROR: AS_Great_Bath not watertight: {res}")
