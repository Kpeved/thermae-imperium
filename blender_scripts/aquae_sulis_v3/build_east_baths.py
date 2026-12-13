#!/usr/bin/env python3
"""
aquae_sulis_v3/build_east_baths.py — Stage 1 (Open-Top Architectural Floor-Level +
Cutaway Walls Preview) of the TRUE 1:1 Metric Women's East Baths Wing:
  - East / Lucas Bath (X = 16.8..27.9, Z = -10.5..+10.5, Y = 0.00):
      * West wall (X = 16.8) owned by build_great_bath.py (NOT duplicated!)
      * Flagstone surround + recessed warm pool (19.6..25.1, -5.5..5.5, depth 1.15 m, West steps)
      * 4 masonry corner piers framing the vault bays
      * North & South solid-backed semicircular plunge apses (BATH 5'-0" DEEP, R = 3.0 m, depth 1.52 m)
      * East wall (X = 27.9): 100% SOLID opposite Rooms F & E (-10.5..+7.2), pierced ONLY by
        SE-corner doorway D16_lucas_se_to_D (Z = 7.2..9.6)!
  - Women's East Suite (X = 27.9..40.7):
      * Room D (Apodyterium & Cistern, Z = 6.5..11.5, Y = 0.00): stone water cistern,
        D19 -> SE Hall, D17 -> Room E with 3 stone steps ascending North to +0.65 m
      * Room E (Tepidarium & Hippocamp Mosaic, Z = -0.4..6.5, Y = +0.65 m): raised suspensura
        (+0.55..+0.65 leaving pilae void open below!), UV-mapped 0..1 Hippocamp Mosaic panel
        centered at X = 31.5..36.5, Z = 1.0..5.2, East interior flue pilaster, D18 -> Room F
      * Room F (Caldarium, Z = -7.7..-0.4, Y = +0.65 m): raised suspensura (+0.55..+0.65),
        opening wide North into Twin NE Hot Plunges (W: CX=30.2, E: CX=38.4, CZ=-9.8, R=1.95 m,
        depth 1.05 m) flanking central FURNACE bay (X = 32.5..36.1) with low brick stoking flue
      * SE Barrel-Vaulted Entrance Hall (X = 32.0..40.7, Z = 11.5..22.5, Y = 0.00):
        G2_se_hall_gym (West -> South Gym), E2_street_se_hall (South -> East Baths street entry)

Exports: /home/antigravity/Kpeved/thermae-imperium/public/assets/models/as_east_baths_womens.glb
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

from aquae_sulis_v3.spec import (
    CUT_WALL_H,
    CAP_H,
    Y_DATUM,
    Y_HYP_FLOOR,
    Y_FURNACE_E,
    LUCAS_X0, LUCAS_X1, LUCAS_Z0, LUCAS_Z1, LUCAS_POOL,
    LUCAS_APSE_CX, LUCAS_APSE_R,
    E_SUITE_X0, E_SUITE_X1,
    E_PLUNGE_W_CX, E_PLUNGE_E_CX, E_PLUNGE_CZ, E_PLUNGE_R,
    E_FURN_X0, E_FURN_X1,
    E_CALD_Z0, E_CALD_Z1,
    E_TEP_Z0, E_TEP_Z1,
    E_APOD_Z0, E_APOD_Z1,
    E_SE_X0, E_SE_X1, E_SE_Z0, E_SE_Z1,
    S_STREET_Z0,
    DOORWAYS,
    MAT_LIMESTONE,
    MAT_WEATHERED,
    MAT_FLAGSTONE,
    MAT_LEAD,
    MAT_OPUS_RED,
    MAT_SINTER,
    MAT_HIPPOCAMP,
    MAT_FRIEZE,
    MAT_SOOT_BRICK,
    MAT_BRONZE,
    get_or_create_materials_v2,
    reset_scene,
    add_tj_box,
    add_tj_cyl,
    add_tj_annular_ring,
    add_tj_wall_with_openings,
    add_cutaway_wall,
    add_cutaway_apse_drum,
    add_stone_steps,
    add_recessed_pool_basin,
    verify_watertight_mesh,
    export_objects_glb,
)


# ==============================================================================
# Watertight Stage-1 Finalizer & Helpers
# ==============================================================================

def _finalize_v3_wing(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.24, special_uv_mats=None):
    """
    Finalizes a multi-material v3 wing mesh WITHOUT global vertex welding across separate
    closed solids, guaranteeing open_edges=0, non_manifold=0, crisp stone edges, and
    clean box-projected UVs (strictly preserving pre-assigned special_uv_mats!).
    """
    if special_uv_mats is None:
        special_uv_mats = {MAT_HIPPOCAMP}

    bm.normal_update()
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        if f.material_index in special_uv_mats:
            continue
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co  # Blender coords (x, -z, y)
            if az >= ax and az >= ay:
                u, v = co.x * uv_scale, co.y * uv_scale
            elif ax >= ay and ax >= az:
                u, v = co.y * uv_scale, co.z * uv_scale
            else:
                u, v = co.x * uv_scale, co.z * uv_scale
            loop[uv_layer].uv = (u, v)

    thresh = math.radians(36.0)
    for e in bm.edges:
        e.smooth = (len(e.link_faces) == 2 and e.calc_face_angle(0.0) <= thresh)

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
    mesh.update()
    return obj


def _add_suspensura_slab(dst, x0: float, x1: float, z0: float, z1: float, top_mat=MAT_FLAGSTONE):
    """
    Raised Roman hypocaust suspensura floor slab (+0.55..+0.65 m ONLY — leaves subterranean
    brick pilae void cleanly open below for build_hypocausts_drain.py!).
    """
    add_tj_box(dst, x0, x1, Y_HYP_FLOOR - 0.10, Y_HYP_FLOOR - 0.05, z0, z1, MAT_OPUS_RED)
    add_tj_box(dst, x0, x1, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR, z0, z1, top_mat)


def _add_masonry_pier(dst, cx: float, cz: float, half_w: float, half_d: float, y0: float, wall_h: float):
    """Watertight Roman masonry bay pier with weathered base plinth, limestone shaft & cutaway cap."""
    y1 = y0 + wall_h
    add_tj_box(dst, cx - half_w, cx + half_w, y0 - 0.40, y0, cz - half_d, cz + half_d, MAT_WEATHERED)
    add_tj_box(dst, cx - half_w - 0.08, cx + half_w + 0.08, y0, y0 + 0.36, cz - half_d - 0.08, cz + half_d + 0.08, MAT_WEATHERED, bevel=0.015)
    add_tj_box(dst, cx - half_w, cx + half_w, y0 + 0.36, y1, cz - half_d, cz + half_d, MAT_LIMESTONE)
    add_tj_box(dst, cx - half_w - 0.05, cx + half_w + 0.05, y1, y1 + CAP_H, cz - half_d - 0.05, cz + half_d + 0.05, MAT_FRIEZE)


# ==============================================================================
# Main Wing Builder: Women's East Baths (Stage 1 Cutaway)
# ==============================================================================

def build_east_baths():
    bm = bmesh.new()
    wt = 0.72  # Standard Roman cutaway wall thickness
    y_hyp_top = Y_HYP_FLOOR + CUT_WALL_H  # 3.60 m
    hyp_wall_from_datum_h = y_hyp_top - Y_DATUM  # 3.60 m for raised-to-datum transition walls

    # Locked archaeological doorways from spec.DOORWAYS
    d16 = DOORWAYS["D16_lucas_se_to_D"]
    d17 = DOORWAYS["D17_D_to_E"]
    d18 = DOORWAYS["D18_E_to_F"]
    d19 = DOORWAYS["D19_D_to_se_hall"]
    g2 = DOORWAYS["G2_se_hall_gym"]
    e2 = DOORWAYS["E2_street_se_hall"]

    # ==========================================================================
    # 1. EAST / LUCAS BATH (X = 16.8..27.9, Z = -10.5..+10.5, Y_DATUM = 0.00)
    #    (West wall X = 16.8 is owned by build_great_bath.py — DO NOT duplicate!)
    # ==========================================================================
    lp_x0, lp_x1, lp_z0, lp_z1 = LUCAS_POOL  # (19.6, 25.1, -5.5, 5.5)
    lucas_depth = 1.15

    # 1a. 4 disjoint flagstone surround walkways cleanly framing LUCAS_POOL
    add_tj_box(bm, LUCAS_X0, lp_x0, Y_DATUM - 0.35, Y_DATUM, LUCAS_Z0, LUCAS_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, lp_x1, LUCAS_X1, Y_DATUM - 0.35, Y_DATUM, LUCAS_Z0, LUCAS_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, lp_x0, lp_x1, Y_DATUM - 0.35, Y_DATUM, LUCAS_Z0, lp_z0, MAT_FLAGSTONE)
    add_tj_box(bm, lp_x0, lp_x1, Y_DATUM - 0.35, Y_DATUM, lp_z1, LUCAS_Z1, MAT_FLAGSTONE)

    # 1b. Recessed rectangular warm pool (depth 1.15 m, West entry steps!)
    add_recessed_pool_basin(
        bm, lp_x0, lp_x1, lp_z0, lp_z1,
        y_rim=Y_DATUM, depth=lucas_depth, step_sides=("west",), num_steps=4,
        floor_mat=MAT_LEAD, step_mat=MAT_SINTER,
    )
    # Subtle stone coping curb along North, South, and East pool edges (West edge open for steps!)
    add_tj_box(bm, lp_x1, lp_x1 + 0.30, Y_DATUM + 0.003, Y_DATUM + 0.065, lp_z0 - 0.30, lp_z1 + 0.30, MAT_FRIEZE)
    add_tj_box(bm, lp_x0, lp_x1, Y_DATUM + 0.003, Y_DATUM + 0.065, lp_z0 - 0.30, lp_z0, MAT_FRIEZE)
    add_tj_box(bm, lp_x0, lp_x1, Y_DATUM + 0.003, Y_DATUM + 0.065, lp_z1, lp_z1 + 0.30, MAT_FRIEZE)

    # 1c. 4 massive masonry corner piers framing the Lucas Bath vault bays (Knowles Plate I)
    for px in (19.05, 25.65):
        for pz in (-6.25, 6.25):
            _add_masonry_pier(bm, px, pz, half_w=0.46, half_d=0.46, y0=Y_DATUM, wall_h=CUT_WALL_H)

    # 1d. North & South Walls (Z = -10.5 & Z = +10.5) + Semicircular Plunge Apses (BATH 5'-0" DEEP!)
    apse_open_x0 = LUCAS_APSE_CX - LUCAS_APSE_R  # 19.35
    apse_open_x1 = LUCAS_APSE_CX + LUCAS_APSE_R  # 25.35
    apse_plunge_depth = 1.52  # Knowles Plate I: "BATH 5'-0" DEEP"

    # North wall (Z = -10.5) & North semicircular plunge apse (bulging North, dir_angle = -pi/2)
    # Start cleanly at LUCAS_X0 + 0.36 so it butts flush against Great Bath East wall with zero overlap!
    add_cutaway_wall(
        bm, "x", LUCAS_Z0, LUCAS_X0 + 0.36, LUCAS_X1 - 0.36, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(apse_open_x0, apse_open_x1, Y_DATUM, Y_DATUM + CUT_WALL_H)],
        dado_h=0.92,
    )
    add_cutaway_apse_drum(
        bm, LUCAS_APSE_CX, LUCAS_Z0, inner_r=LUCAS_APSE_R, y_floor=Y_DATUM,
        wall_h=CUT_WALL_H, dir_angle=-0.5 * math.pi, wall_t=0.68,
        int_mat=MAT_OPUS_RED, ext_mat=MAT_LIMESTONE, cap_mat=MAT_FRIEZE,
        segs=22, plunge_depth=apse_plunge_depth,
    )
    # Seal front chord vertical retaining basin wall + 4 stone steps descending North into 1.52 m plunge
    add_tj_box(bm, apse_open_x0, apse_open_x1, Y_DATUM - apse_plunge_depth - 0.35, Y_DATUM,
               LUCAS_Z0 - 0.02, LUCAS_Z0 + 0.32, MAT_SINTER)
    add_stone_steps(
        bm, "z", start_coord=LUCAS_Z0, end_coord=LUCAS_Z0 - 1.35,
        perp0=LUCAS_APSE_CX - 1.65, perp1=LUCAS_APSE_CX + 1.65,
        y_start=Y_DATUM, y_end=Y_DATUM - apse_plunge_depth, num_steps=4, mat_idx=MAT_SINTER,
    )

    # South wall (Z = +10.5) & South semicircular plunge apse (bulging South, dir_angle = +pi/2)
    add_cutaway_wall(
        bm, "x", LUCAS_Z1, LUCAS_X0 + 0.36, LUCAS_X1 - 0.36, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(apse_open_x0, apse_open_x1, Y_DATUM, Y_DATUM + CUT_WALL_H)],
        dado_h=0.92,
    )
    add_cutaway_apse_drum(
        bm, LUCAS_APSE_CX, LUCAS_Z1, inner_r=LUCAS_APSE_R, y_floor=Y_DATUM,
        wall_h=CUT_WALL_H, dir_angle=0.5 * math.pi, wall_t=0.68,
        int_mat=MAT_OPUS_RED, ext_mat=MAT_LIMESTONE, cap_mat=MAT_FRIEZE,
        segs=22, plunge_depth=apse_plunge_depth,
    )
    # Seal front chord vertical retaining basin wall + 4 stone steps descending South into 1.52 m plunge
    add_tj_box(bm, apse_open_x0, apse_open_x1, Y_DATUM - apse_plunge_depth - 0.35, Y_DATUM,
               LUCAS_Z1 - 0.32, LUCAS_Z1 + 0.02, MAT_SINTER)
    add_stone_steps(
        bm, "z", start_coord=LUCAS_Z1, end_coord=LUCAS_Z1 + 1.35,
        perp0=LUCAS_APSE_CX - 1.65, perp1=LUCAS_APSE_CX + 1.65,
        y_start=Y_DATUM, y_end=Y_DATUM - apse_plunge_depth, num_steps=4, mat_idx=MAT_SINTER,
    )

    # 1e. East Wall of Lucas Bath (X = 27.9):
    #     100% SOLID opposite Rooms F & E (Z = -10.5..+6.5, rising to Y = 3.60 matching heated suite!),
    #     pierced ONLY by SE-corner doorway D16_lucas_se_to_D (Z = 7.2..9.6) into Room D!
    add_cutaway_wall(
        bm, "z", LUCAS_X1, LUCAS_Z0, E_APOD_Z0, Y_DATUM,
        wall_h=hyp_wall_from_datum_h, thickness=wt, openings=None, dado_h=0.92, skirt_depth=0.55,
    )
    add_cutaway_wall(
        bm, "z", LUCAS_X1, E_APOD_Z0, E_APOD_Z1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(d16["c0"], d16["c1"], d16["y"], d16["y"] + d16["h"])],
        dado_h=0.92, skirt_depth=0.55,
    )

    # ==========================================================================
    # 2. WOMEN'S EAST SUITE (X = 27.9..40.7)
    # ==========================================================================

    # --- 2A. ROOM D (WOMEN'S APODYTERIUM & CISTERN, Z = 6.5..11.5, Y_DATUM = 0.00) ---
    add_tj_box(bm, E_SUITE_X0, E_SUITE_X1, Y_DATUM - 0.35, Y_DATUM, E_APOD_Z0, E_APOD_Z1, MAT_FLAGSTONE)

    # Carved Roman stone water CISTERN (X = 28.6..31.0, Z = 10.2..11.2, Knowles CISTERN)
    cx0, cx1, cz0, cz1 = 28.6, 31.0, 10.2, 11.2
    ct = 0.18
    add_tj_box(bm, cx0, cx1, Y_DATUM, Y_DATUM + 0.18, cz0, cz1, MAT_WEATHERED)
    add_tj_box(bm, cx0 + ct, cx1 - ct, Y_DATUM + 0.18, Y_DATUM + 0.22, cz0 + ct, cz1 - ct, MAT_LEAD)
    # 4 hollow tank walls + beveled frieze rim + bronze water spout
    add_tj_box(bm, cx0, cx1, Y_DATUM + 0.18, Y_DATUM + 1.04, cz0, cz0 + ct, MAT_LIMESTONE)
    add_tj_box(bm, cx0, cx1, Y_DATUM + 0.18, Y_DATUM + 1.04, cz1 - ct, cz1, MAT_LIMESTONE)
    add_tj_box(bm, cx0, cx0 + ct, Y_DATUM + 0.18, Y_DATUM + 1.04, cz0 + ct, cz1 - ct, MAT_LIMESTONE)
    add_tj_box(bm, cx1 - ct, cx1, Y_DATUM + 0.18, Y_DATUM + 1.04, cz0 + ct, cz1 - ct, MAT_LIMESTONE)
    add_tj_box(bm, cx0 - 0.04, cx1 + 0.04, Y_DATUM + 1.04, Y_DATUM + 1.12, cz0 - 0.04, cz0 + ct + 0.03, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, cx0 - 0.04, cx1 + 0.04, Y_DATUM + 1.04, Y_DATUM + 1.12, cz1 - ct - 0.03, cz1 + 0.04, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, cx0 - 0.04, cx0 + ct + 0.03, Y_DATUM + 1.04, Y_DATUM + 1.12, cz0 + ct, cz1 - ct, MAT_FRIEZE, bevel=0.012)
    add_tj_box(bm, cx1 - ct - 0.03, cx1 + 0.04, Y_DATUM + 1.04, Y_DATUM + 1.12, cz0 + ct, cz1 - ct, MAT_FRIEZE, bevel=0.012)
    add_tj_cyl(bm, 0.5 * (cx0 + cx1), Y_DATUM + 0.96, Y_DATUM + 1.18, cz0 + 0.08, 0.06, 0.06, segs=12, mat_idx=MAT_BRONZE)

    # Apodyterium stone changing bench along East wall of Room D
    add_tj_box(bm, E_SUITE_X1 - 0.96, E_SUITE_X1 - 0.38, Y_DATUM, Y_DATUM + 0.42, E_APOD_Z0 + 0.85, E_APOD_Z1 - 0.85, MAT_WEATHERED)
    add_tj_box(bm, E_SUITE_X1 - 1.02, E_SUITE_X1 - 0.36, Y_DATUM + 0.42, Y_DATUM + 0.49, E_APOD_Z0 + 0.80, E_APOD_Z1 - 0.80, MAT_FRIEZE, bevel=0.012)

    # Room D South wall (Z = 11.5): doorway D19_D_to_se_hall (X = 34.2..36.8)
    add_cutaway_wall(
        bm, "x", E_APOD_Z1, E_SUITE_X0, E_SUITE_X1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(d19["c0"], d19["c1"], d19["y"], d19["y"] + d19["h"])],
        dado_h=0.92,
    )
    # Room D North wall (Z = 6.5): doorway D17_D_to_E (X = 31.2..33.6) + 3 steps ascending North to +0.65 m
    add_cutaway_wall(
        bm, "x", E_APOD_Z0, E_SUITE_X0, E_SUITE_X1, Y_DATUM,
        wall_h=hyp_wall_from_datum_h, thickness=wt,
        openings=[(d17["c0"], d17["c1"], d17["y"], d17["y"] + d17["h"])],
        dado_h=0.92, skirt_depth=0.55,
    )
    add_stone_steps(
        bm, "z", start_coord=E_APOD_Z0 + 0.88, end_coord=E_APOD_Z0 - 0.36,
        perp0=d17["c0"] + 0.02, perp1=d17["c1"] - 0.02,
        y_start=Y_DATUM, y_end=Y_HYP_FLOOR, num_steps=3, mat_idx=MAT_FRIEZE,
    )
    # Room D East exterior wall (X = 40.7, Z = 6.5..11.5): 100% SOLID
    add_cutaway_wall(
        bm, "z", E_SUITE_X1, E_APOD_Z0, E_APOD_Z1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92,
    )

    # --- 2B. ROOM E (WOMEN'S TEPIDARIUM & HIPPOCAMP MOSAIC, Z = -0.4..6.5, Y = +0.65 m) ---
    # Exact Hippocamp Mosaic coordinates (UV-mapped 0..1!)
    mx0, mx1, mz0, mz1 = 31.5, 36.5, 1.0, 5.2
    bz_in = 0.06
    bz_out = 0.20

    # 4 disjoint raised suspensura slabs (+0.55..+0.65 ONLY!) cleanly framing Hippocamp Mosaic + bezel
    _add_suspensura_slab(bm, E_SUITE_X0, mx0 - bz_out, E_TEP_Z0, E_TEP_Z1, top_mat=MAT_FLAGSTONE)
    _add_suspensura_slab(bm, mx1 + bz_out, E_SUITE_X1, E_TEP_Z0, E_TEP_Z1, top_mat=MAT_FLAGSTONE)
    _add_suspensura_slab(bm, mx0 - bz_out, mx1 + bz_out, E_TEP_Z0, mz0 - bz_out, top_mat=MAT_FLAGSTONE)
    _add_suspensura_slab(bm, mx0 - bz_out, mx1 + bz_out, mz1 + bz_out, E_TEP_Z1, top_mat=MAT_FLAGSTONE)

    # Suspensura backing slab (+0.55..+0.60) + inlaid Hippocamp Mosaic (+0.60..+0.662) + two-tone stone bezel
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, Y_HYP_FLOOR - 0.10, Y_HYP_FLOOR - 0.05,
               mz0 - bz_out, mz1 + bz_out, MAT_OPUS_RED)
    add_tj_box(bm, mx0, mx1, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.012, mz0, mz1, MAT_HIPPOCAMP)
    # Inner frieze lip bezel
    add_tj_box(bm, mx0 - bz_in, mx1 + bz_in, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.018, mz0 - bz_in, mz0, MAT_FRIEZE)
    add_tj_box(bm, mx0 - bz_in, mx1 + bz_in, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.018, mz1, mz1 + bz_in, MAT_FRIEZE)
    add_tj_box(bm, mx0 - bz_in, mx0,         Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.018, mz0, mz1,         MAT_FRIEZE)
    add_tj_box(bm, mx1,         mx1 + bz_in, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.018, mz0, mz1,         MAT_FRIEZE)
    # Outer weathered beveled stone frame
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.024, mz0 - bz_out, mz0 - bz_in, MAT_WEATHERED, bevel=0.010)
    add_tj_box(bm, mx0 - bz_out, mx1 + bz_out, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.024, mz1 + bz_in,  mz1 + bz_out, MAT_WEATHERED, bevel=0.010)
    add_tj_box(bm, mx0 - bz_out, mx0 - bz_in,  Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.024, mz0 - bz_in,  mz1 + bz_in, MAT_WEATHERED, bevel=0.010)
    add_tj_box(bm, mx1 + bz_in,  mx1 + bz_out, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR + 0.024, mz0 - bz_in,  mz1 + bz_in, MAT_WEATHERED, bevel=0.010)

    # Room E East wall (X = 40.7, Z = -0.4..6.5): 100% SOLID + iconic interior masonry flue pilaster!
    add_cutaway_wall(
        bm, "z", E_SUITE_X1, E_TEP_Z0, E_TEP_Z1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92, skirt_depth=1.10,
    )
    # Interior masonry flue pilaster centered at Z = 3.05 (Knowles Plate I & Museum Tactile Plan!)
    flue_cz = 0.5 * (E_TEP_Z0 + E_TEP_Z1)  # 3.05 m
    add_tj_box(bm, E_SUITE_X1 - 0.96, E_SUITE_X1 - 0.36, -0.45, y_hyp_top, flue_cz - 0.68, flue_cz + 0.68, MAT_LIMESTONE)
    add_tj_box(bm, E_SUITE_X1 - 1.02, E_SUITE_X1 - 0.34, y_hyp_top, y_hyp_top + CAP_H, flue_cz - 0.72, flue_cz + 0.72, MAT_FRIEZE)
    # Recessed terracotta box-flue vent slot inside the pilaster face
    add_tj_box(bm, E_SUITE_X1 - 1.00, E_SUITE_X1 - 0.92, Y_HYP_FLOOR + 0.45, y_hyp_top - 0.15, flue_cz - 0.22, flue_cz + 0.22, MAT_SOOT_BRICK)

    # Room E North wall (Z = -0.4): central doorway D18_E_to_F (X = 33.2..35.6), stops at +0.55 for pilae void!
    add_cutaway_wall(
        bm, "x", E_TEP_Z0, E_SUITE_X0, E_SUITE_X1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=0.64,
        openings=[(d18["c0"], d18["c1"], d18["y"], d18["y"] + d18["h"])],
        dado_h=0.85, skirt_depth=0.10,
    )

    # --- 2C. ROOM F (WOMEN'S CALDARIUM, Z = -7.7..-0.4, Y = +0.65 m) + TWIN NE HOT PLUNGES ---
    _add_suspensura_slab(bm, E_SUITE_X0, E_SUITE_X1, E_CALD_Z0, E_CALD_Z1, top_mat=MAT_FLAGSTONE)

    # Room F solid East exterior wall (X = 40.7, running cleanly North to E_PLUNGE_CZ = -9.8 where E.Plunge curves!)
    add_cutaway_wall(
        bm, "z", E_SUITE_X1, E_PLUNGE_CZ, E_CALD_Z1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92, skirt_depth=1.10,
    )

    # Twin NE Hot Plunges (W.Plunge: CX=30.2, E.Plunge: CX=38.4, CZ=-9.8, R=1.95 m, depth=1.05 m)
    # flanking the central FURNACE bay (X = 32.5..36.1)!
    ne_plunge_depth = 1.05
    ne_plunge_y_bot = Y_HYP_FLOOR - ne_plunge_depth  # -0.40 m
    plunge_wall_t = 0.62

    for pcx in (E_PLUNGE_W_CX, E_PLUNGE_E_CX):
        px0 = pcx - E_PLUNGE_R
        px1 = pcx + E_PLUNGE_R
        # 100% solid-backed semicircular cutaway plunge apse drum bulging North (-Z) from CZ = -9.8
        add_cutaway_apse_drum(
            bm, pcx, E_PLUNGE_CZ, inner_r=E_PLUNGE_R, y_floor=Y_HYP_FLOOR,
            wall_h=CUT_WALL_H, dir_angle=-0.5 * math.pi, wall_t=plunge_wall_t,
            int_mat=MAT_OPUS_RED, ext_mat=MAT_LIMESTONE, cap_mat=MAT_FRIEZE,
            segs=20, plunge_depth=ne_plunge_depth,
        )
        # Deep weathered masonry foundation drum grounding the plunge cleanly down to NE Furnace floor (-1.67 m)
        add_tj_annular_ring(
            bm, pcx, E_PLUNGE_CZ, Y_FURNACE_E - 0.15, Y_HYP_FLOOR - ne_plunge_depth - 0.34,
            E_PLUNGE_R, E_PLUNGE_R + plunge_wall_t, segs=20, a0=-math.pi, a1=0.0, mat_idx=MAT_WEATHERED,
        )
        # Rectangular plunge continuation from CZ = -9.8 South to Room F edge (Z = -7.7)
        add_tj_box(bm, px0 - 0.20, px1 + 0.20, ne_plunge_y_bot - 0.30, ne_plunge_y_bot,
                   E_PLUNGE_CZ - 0.05, E_CALD_Z0 + 0.10, MAT_LEAD)
        # South plunge retaining wall along Z = -7.7 + 3 stone entry steps descending North from Room F!
        add_tj_box(bm, px0, px1, ne_plunge_y_bot - 0.30, Y_HYP_FLOOR,
                   E_CALD_Z0 - 0.04, E_CALD_Z0 + 0.28, MAT_SINTER)
        add_stone_steps(
            bm, "z", start_coord=E_CALD_Z0, end_coord=E_CALD_Z0 - 1.08,
            perp0=px0 + 0.15, perp1=px1 - 0.15,
            y_start=Y_HYP_FLOOR, y_end=ne_plunge_y_bot, num_steps=3, mat_idx=MAT_SINTER,
        )

    # Straight masonry flank walls separating the two plunges from the central FURNACE bay (Z = -9.8..-7.7)
    w_cheek_x = E_PLUNGE_W_CX + E_PLUNGE_R + plunge_wall_t * 0.5  # 32.46 (matches E_FURN_X0 = 32.5!)
    e_cheek_x = E_PLUNGE_E_CX - E_PLUNGE_R - plunge_wall_t * 0.5  # 36.14 (matches E_FURN_X1 = 36.1!)
    add_cutaway_wall(bm, "z", w_cheek_x, E_PLUNGE_CZ, E_CALD_Z0, Y_HYP_FLOOR, wall_h=CUT_WALL_H, thickness=plunge_wall_t, dado_h=0.92, skirt_depth=2.20)
    add_cutaway_wall(bm, "z", e_cheek_x, E_PLUNGE_CZ, E_CALD_Z0, Y_HYP_FLOOR, wall_h=CUT_WALL_H, thickness=plunge_wall_t, dado_h=0.92, skirt_depth=2.20)

    # Central FURNACE headwall along Room F North edge (Z = -7.7, X = 32.15..36.45)
    # Upper cutaway wall (Y = +0.65..3.60) solid; lower subterranean wall (-1.55..+0.65) pierced by brick stoking flue!
    add_cutaway_wall(
        bm, "x", E_CALD_Z0, w_cheek_x - plunge_wall_t * 0.5, e_cheek_x + plunge_wall_t * 0.5, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92, skirt_depth=0.0,
    )
    ne_flue_x0, ne_flue_x1 = 0.5 * (E_FURN_X0 + E_FURN_X1) - 0.85, 0.5 * (E_FURN_X0 + E_FURN_X1) + 0.85
    add_tj_wall_with_openings(
        bm, "x", E_CALD_Z0, w_cheek_x - plunge_wall_t * 0.5, e_cheek_x + plunge_wall_t * 0.5,
        Y_FURNACE_E - 0.15, Y_HYP_FLOOR, wt,
        openings=[(ne_flue_x0, ne_flue_x1, -0.35, 0.48)],
        mat_idx=MAT_WEATHERED,
    )
    # Brick stoking arch collar framing the NE furnace flue mouth
    add_tj_box(bm, ne_flue_x0 - 0.18, ne_flue_x1 + 0.18, 0.48, 0.65, E_CALD_Z0 - 0.46, E_CALD_Z0 + 0.36, MAT_SOOT_BRICK)
    add_tj_box(bm, ne_flue_x0 - 0.18, ne_flue_x0, -0.45, 0.48, E_CALD_Z0 - 0.46, E_CALD_Z0 + 0.36, MAT_SOOT_BRICK)
    add_tj_box(bm, ne_flue_x1, ne_flue_x1 + 0.18, -0.45, 0.48, E_CALD_Z0 - 0.46, E_CALD_Z0 + 0.36, MAT_SOOT_BRICK)

    # --- 2D. SE BARREL-VAULTED ENTRANCE HALL (X = 32.0..40.7, Z = 11.5..22.5, Y_DATUM = 0.00) ---
    add_tj_box(bm, E_SE_X0, E_SE_X1, Y_DATUM - 0.35, Y_DATUM, E_SE_Z0, E_SE_Z1, MAT_FLAGSTONE)
    # Street entrance threshold paving apron bridging Z = 22.5..23.4 seamlessly to South Street!
    add_tj_box(bm, E_SE_X0, E_SE_X1, Y_DATUM - 0.35, Y_DATUM, E_SE_Z1, S_STREET_Z0, MAT_FLAGSTONE)

    # Solid East exterior wall (X = 40.7, Z = 11.5..22.5)
    add_cutaway_wall(
        bm, "z", E_SE_X1, E_SE_Z0, E_SE_Z1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92,
    )
    # West wall (X = 32.0, Z = 11.5..22.5): doorway G2_se_hall_gym (Z = 15.0..17.8) into South Gym!
    add_cutaway_wall(
        bm, "z", E_SE_X0, E_SE_Z0, E_SE_Z1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(g2["c0"], g2["c1"], g2["y"], g2["y"] + g2["h"])],
        dado_h=0.92,
    )
    # South wall (Z = 22.5, X = 32.0..40.7): Public East Baths Street Entrance E2_street_se_hall (X = 34.8..38.0)!
    add_cutaway_wall(
        bm, "x", E_SE_Z1, E_SE_X0, E_SE_X1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(e2["c0"], e2["c1"], e2["y"], e2["y"] + e2["h"])],
        dado_h=0.92,
    )
    # Classical exterior entrance pilasters flanking E2 facing South Street
    for jx in (e2["c0"] - 0.42, e2["c1"] + 0.04):
        add_tj_box(bm, jx, jx + 0.38, Y_DATUM, Y_DATUM + CUT_WALL_H, E_SE_Z1 + 0.28, E_SE_Z1 + 0.56, MAT_FRIEZE)
        add_tj_box(bm, jx - 0.05, jx + 0.43, Y_DATUM + CUT_WALL_H, Y_DATUM + CUT_WALL_H + CAP_H,
                   E_SE_Z1 + 0.24, E_SE_Z1 + 0.60, MAT_FRIEZE)
    # Interior barrel-vault bay wall pilasters along East wall of SE Entrance Hall
    for pz in (14.2, 17.0, 19.8):
        add_tj_box(bm, E_SE_X1 - 0.60, E_SE_X1 - 0.36, Y_DATUM, Y_DATUM + CUT_WALL_H, pz - 0.28, pz + 0.28, MAT_FRIEZE)

    # ==========================================================================
    # 3. ASSIGN EXACT 0..1 UVs TO AQUAE SULIS HIPPOCAMP MOSAIC & FINALIZE!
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

    return _finalize_v3_wing(bm, "AsEastBathsWomensV3", uv_scale=0.26, special_uv_mats={MAT_HIPPOCAMP})


def _verify_hippocamp_uv(obj):
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj.data)
    uv_layer = bm_chk.loops.layers.uv.active
    us, vs = [], []
    for f in bm_chk.faces:
        if f.material_index == MAT_HIPPOCAMP and uv_layer is not None:
            for lp in f.loops:
                us.append(lp[uv_layer].uv[0])
                vs.append(lp[uv_layer].uv[1])
    bm_chk.free()
    if not us or min(us) > 0.01 or max(us) < 0.99 or min(vs) > 0.01 or max(vs) < 0.99:
        raise RuntimeError(f"Hippocamp Mosaic UV check FAILED: u={us[:4]} v={vs[:4]}")
    print(f"[v3-VERIFY] Hippocamp Mosaic UV: u=[{min(us):.2f}..{max(us):.2f}] v=[{min(vs):.2f}..{max(vs):.2f}]")


if __name__ == "__main__":
    reset_scene()
    obj = build_east_baths()
    stats = verify_watertight_mesh(obj, "as_east_baths_womens")
    _verify_hippocamp_uv(obj)
    if stats["open_edges"] != 0 or stats["non_manifold"] != 0:
        raise RuntimeError(f"Watertightness FAILED for as_east_baths_womens: {stats}")
    export_objects_glb([obj], "as_east_baths_womens.glb")
