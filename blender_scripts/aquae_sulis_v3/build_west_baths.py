#!/usr/bin/env python3
"""
aquae_sulis_v3/build_west_baths.py — Stage 1 (Open-Top Architectural Floor-Level +
Cutaway Walls Preview) of the TRUE 1:1 Metric Men's West Baths Wing:
  - Circular Bath (Frigidarium, Y = 0.00, stepped circular plunge, 100% SOLID North wall,
    piered South arcade D5/D6, SW corner doorway D7 + 3 steps ascending West to Room L)
  - Raised Hypocaust Rooms (Y_HYP_FLOOR = +0.65 m, clean suspensura slab +0.55..+0.65
    leaving subterranean brick pilae void open below for build_hypocausts_drain.py!):
      * Room L (Men's Tepidarium: D11 -> Oblong, D13 -> Laconicum Ante, SW heated BATH,
        NW D12 + 3 steps descending West to Room N)
      * Oblong Bath (stadium-shaped immersion basin + projecting North hot BATH + NW BOILER)
      * Attendant? & Laconicum Ante (D10 + 3 steps down East to Vestibule + Preserved Roman
        Doorway archway + Opening A -> Circular Laconicum M)
      * Circular Laconicum M (watertight cutaway circular drum + curved bench ring)
      * Rooms O & P (West Caldarium: D15 + 3 steps down North to Room N, East opening into
        Laconicum Ante, 2 West semicircular hot plunge apses + low brick flue arches at
        Y = -0.35..+0.45 connecting to SW Furnace)
  - Ground-Level West Rooms (Y = 0.00):
      * Room N (Ante Room: solid North wall, SW doorway D14 -> West Bath)
      * Far-West Swimming Bath (recessed pool with authentic SE & NW corner stone steps!)

Exports: /home/antigravity/Kpeved/thermae-imperium/public/assets/models/as_west_baths_mens.glb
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
    Y_FURNACE_W,
    CB_X0, CB_X1, CB_Z0, CB_Z1,
    CB_POOL_CX, CB_POOL_CZ, CB_POOL_R,
    OBLONG_X0, OBLONG_X1, OBLONG_Z0, OBLONG_Z1, OBLONG_POOL,
    W_TEP_X0, W_TEP_X1, W_TEP_Z0, W_TEP_Z1,
    W_ATT_X0, W_ATT_X1, W_ATT_Z0, W_ATT_Z1,
    LAC_CX, LAC_CZ, LAC_R,
    W_CALD_X0, W_CALD_X1, W_CALD_Z0, W_CALD_Z1,
    W_ANTE_X0, W_ANTE_X1, W_ANTE_Z0, W_ANTE_Z1,
    W_BATH_X0, W_BATH_X1, W_BATH_Z0, W_BATH_Z1, W_BATH_POOL,
    DOORWAYS,
    MAT_LIMESTONE,
    MAT_WEATHERED,
    MAT_FLAGSTONE,
    MAT_LEAD,
    MAT_OPUS_RED,
    MAT_SINTER,
    MAT_FRIEZE,
    MAT_SOOT_BRICK,
    MAT_BRONZE,
    get_or_create_materials_v2,
    reset_scene,
    tj,
    merge_bm,
    merge_bm_multimat,
    add_tj_box,
    add_tj_quad_prism,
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
# Watertight Stage-1 Architectural Helpers (Zero Non-Manifold Global Welding)
# ==============================================================================

def _finalize_v3_wing(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.24, special_uv_mats=None):
    """
    Finalizes a multi-material v3 wing mesh WITHOUT global vertex welding across separate
    closed solids, guaranteeing open_edges=0, non_manifold=0, crisp stone edges, and
    clean box-projected UVs across all 17 Aquae Sulis materials.
    """
    if special_uv_mats is None:
        special_uv_mats = set()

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


def _ray_rect_hit(cx: float, cz: float, dx: float, dz: float, x0: float, x1: float, z0: float, z1: float):
    """Returns exact intersection point of ray (cx,cz)+t*(dx,dz) with rectangle [x0,x1]x[z0,z1]."""
    ts = []
    if abs(dx) > 1e-9:
        for bx in (x0, x1):
            t = (bx - cx) / dx
            if t > 0.0:
                z = cz + t * dz
                if z0 - 1e-6 <= z <= z1 + 1e-6:
                    ts.append(t)
    if abs(dz) > 1e-9:
        for bz in (z0, z1):
            t = (bz - cz) / dz
            if t > 0.0:
                x = cx + t * dx
                if x0 - 1e-6 <= x <= x1 + 1e-6:
                    ts.append(t)
    t_min = min(ts)
    return (
        max(x0, min(x1, cx + t_min * dx)),
        max(z0, min(z1, cz + t_min * dz)),
    )


def _add_rect_with_circle_cutout(
    dst, x0: float, x1: float, z0: float, z1: float,
    cx: float, cz: float, r: float, y0: float, y1: float,
    segs: int = 48, mat_idx=MAT_FLAGSTONE,
):
    """
    Watertight rectangular slab [x0..x1] x [z0..z1] with an exact circular hole centered at
    (cx, cz) of radius r. Includes exact rectangle corner angles so outer edges are razor-clean.
    """
    angles = [2.0 * math.pi * i / segs for i in range(segs)]
    for (kx, kz) in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):
        a = math.atan2(kz - cz, kx - cx)
        if a < 0.0:
            a += 2.0 * math.pi
        angles.append(a)
    angles.sort()
    dedup = []
    for a in angles:
        if not dedup or (a - dedup[-1]) > 1e-4:
            dedup.append(a)
    if len(dedup) > 1 and (2.0 * math.pi - dedup[-1] + dedup[0]) < 1e-4:
        dedup.pop()

    n = len(dedup)
    bm = bmesh.new()
    in_b, in_t, out_b, out_t = [], [], [], []
    for a in dedup:
        ca, sa = math.cos(a), math.sin(a)
        ix, iz = cx + r * ca, cz + r * sa
        ox, oz = _ray_rect_hit(cx, cz, ca, sa, x0, x1, z0, z1)
        in_b.append(bm.verts.new(tj(ix, y0, iz)))
        in_t.append(bm.verts.new(tj(ix, y1, iz)))
        out_b.append(bm.verts.new(tj(ox, y0, oz)))
        out_t.append(bm.verts.new(tj(ox, y1, oz)))

    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((in_t[i], out_t[i], out_t[ni], in_t[ni]))
        bm.faces.new((out_b[i], in_b[i], in_b[ni], out_b[ni]))
        bm.faces.new((out_b[i], out_b[ni], out_t[ni], out_t[i]))
        bm.faces.new((in_b[ni], in_b[i], in_t[i], in_t[ni]))

    merge_bm(dst, bm, mat_idx)


def _stadium_loop_pts(x0: float, x1: float, z0: float, z1: float, arc_segs: int = 16):
    """
    Returns ordered 2D XZ points around an E-W stadium shape inscribed in [x0..x1] x [z0..z1]
    (semicircular ends on West & East of radius r = (z1 - z0) / 2).
    """
    r = 0.5 * (z1 - z0)
    cz = 0.5 * (z0 + z1)
    cx_w = x0 + r
    cx_e = x1 - r
    pts = []
    # East semicircle: North (-pi/2) -> East (0) -> South (+pi/2)
    for i in range(arc_segs + 1):
        a = -0.5 * math.pi + math.pi * (i / arc_segs)
        pts.append((cx_e + r * math.cos(a), cz + r * math.sin(a)))
    # West semicircle: South (+pi/2) -> West (pi) -> North (3*pi/2)
    for i in range(arc_segs + 1):
        a = 0.5 * math.pi + math.pi * (i / arc_segs)
        pts.append((cx_w + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def _add_stadium_ring(dst, x0_in, x1_in, z0_in, z1_in, radial_thick: float, y0: float, y1: float, arc_segs: int = 16, mat_idx=MAT_SINTER):
    """Watertight hollow stadium ring (inner stadium -> outer stadium expanded by radial_thick)."""
    r_in = 0.5 * (z1_in - z0_in)
    r_out = r_in + radial_thick
    cz = 0.5 * (z0_in + z1_in)
    cx_w = x0_in + r_in
    cx_e = x1_in - r_in

    in_pts = []
    out_pts = []
    for i in range(arc_segs + 1):
        a = -0.5 * math.pi + math.pi * (i / arc_segs)
        ca, sa = math.cos(a), math.sin(a)
        in_pts.append((cx_e + r_in * ca, cz + r_in * sa))
        out_pts.append((cx_e + r_out * ca, cz + r_out * sa))
    for i in range(arc_segs + 1):
        a = 0.5 * math.pi + math.pi * (i / arc_segs)
        ca, sa = math.cos(a), math.sin(a)
        in_pts.append((cx_w + r_in * ca, cz + r_in * sa))
        out_pts.append((cx_w + r_out * ca, cz + r_out * sa))

    n = len(in_pts)
    bm = bmesh.new()
    in_b = [bm.verts.new(tj(px, y0, pz)) for (px, pz) in in_pts]
    in_t = [bm.verts.new(tj(px, y1, pz)) for (px, pz) in in_pts]
    out_b = [bm.verts.new(tj(px, y0, pz)) for (px, pz) in out_pts]
    out_t = [bm.verts.new(tj(px, y1, pz)) for (px, pz) in out_pts]

    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((in_t[i], out_t[i], out_t[ni], in_t[ni]))
        bm.faces.new((out_b[i], in_b[i], in_b[ni], out_b[ni]))
        bm.faces.new((out_b[i], out_b[ni], out_t[ni], out_t[i]))
        bm.faces.new((in_b[ni], in_b[i], in_t[i], in_t[ni]))

    merge_bm(dst, bm, mat_idx)


def _add_rect_with_stadium_cutout(
    dst, rx0: float, rx1: float, rz0: float, rz1: float,
    px0: float, px1: float, pz0: float, pz1: float,
    y0: float, y1: float, arc_segs: int = 16, mat_idx=MAT_FLAGSTONE,
):
    """
    Watertight rectangular slab [rx0..rx1] x [rz0..rz1] with an exact E-W stadium cutout
    [px0..px1] x [pz0..pz1]. Built cleanly as 4 disjoint watertight sectors (North straight,
    South straight, East semicircle-to-rect, West semicircle-to-rect)!
    """
    r = 0.5 * (pz1 - pz0)
    cz = 0.5 * (pz0 + pz1)
    cx_w = px0 + r
    cx_e = px1 - r

    # 1. North & South rectangular aprons along the straight midsection [cx_w..cx_e]
    add_tj_box(dst, cx_w, cx_e, y0, y1, rz0, pz0, mat_idx)
    add_tj_box(dst, cx_w, cx_e, y0, y1, pz1, rz1, mat_idx)

    # 2. East & West end blocks with exact semicircular cutouts
    def _half_rect_cutout(cx, bx0, bx1, ang_start, ang_end):
        angles = [ang_start + (ang_end - ang_start) * (i / arc_segs) for i in range(arc_segs + 1)]
        # Inject exact outer corner angles strictly within (ang_start, ang_end)
        for (kx, kz) in ((bx0, rz0), (bx1, rz0), (bx1, rz1), (bx0, rz1)):
            a = math.atan2(kz - cz, kx - cx)
            # Map angle into [ang_start, ang_end] if equivalent mod 2pi
            for shift in (-2.0 * math.pi, 0.0, 2.0 * math.pi):
                aa = a + shift
                if ang_start + 1e-4 < aa < ang_end - 1e-4:
                    angles.append(aa)
        angles.sort()
        dedup = []
        for a in angles:
            if not dedup or (a - dedup[-1]) > 1e-4:
                dedup.append(a)

        bm = bmesh.new()
        in_b, in_t, out_b, out_t = [], [], [], []
        for a in dedup:
            ca, sa = math.cos(a), math.sin(a)
            ix, iz = cx + r * ca, cz + r * sa
            ox, oz = _ray_rect_hit(cx, cz, ca, sa, bx0, bx1, rz0, rz1)
            in_b.append(bm.verts.new(tj(ix, y0, iz)))
            in_t.append(bm.verts.new(tj(ix, y1, iz)))
            out_b.append(bm.verts.new(tj(ox, y0, oz)))
            out_t.append(bm.verts.new(tj(ox, y1, oz)))

        m = len(dedup) - 1
        for i in range(m):
            bm.faces.new((in_t[i], out_t[i], out_t[i + 1], in_t[i + 1]))
            bm.faces.new((out_b[i], in_b[i], in_b[i + 1], out_b[i + 1]))
            bm.faces.new((out_b[i], out_b[i + 1], out_t[i + 1], out_t[i]))
            bm.faces.new((in_b[i + 1], in_b[i], in_t[i], in_t[i + 1]))
        # Cap start & end radial seam faces
        bm.faces.new((in_b[0], out_b[0], out_t[0], in_t[0]))
        bm.faces.new((out_b[m], in_b[m], in_t[m], out_t[m]))
        merge_bm(dst, bm, mat_idx)

    _half_rect_cutout(cx_e, cx_e, rx1, -0.5 * math.pi, 0.5 * math.pi)
    _half_rect_cutout(cx_w, rx0, cx_w, 0.5 * math.pi, 1.5 * math.pi)


def _add_suspensura_slab(dst, x0: float, x1: float, z0: float, z1: float, top_mat=MAT_FLAGSTONE):
    """
    Authentic Roman raised hypocaust suspensura floor slab (+0.55..+0.65 m ONLY — leaves
    subterranean hypocaust void open underneath so brick pilae show clearly in cross-section!).
    """
    add_tj_box(dst, x0, x1, Y_HYP_FLOOR - 0.10, Y_HYP_FLOOR - 0.05, z0, z1, MAT_OPUS_RED)
    add_tj_box(dst, x0, x1, Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR, z0, z1, top_mat)


def _add_cutaway_laconicum_drum(
    dst, cx: float, cz: float, r_in: float, r_out: float,
    y_bot: float, y_top: float, open_half_ang: float,
    segs: int = 44,
):
    """
    Watertight circular cutaway stone drum for Circular Laconicum M, opening North (-pi/2)
    with half-angle `open_half_ang`, red opus signinum interior, Bath limestone exterior,
    and crisp carved frieze coping cap on top.
    """
    a0 = -0.5 * math.pi + open_half_ang
    a1 = 1.5 * math.pi - open_half_ang
    bm = bmesh.new()
    in_b, in_t, out_b, out_t = [], [], [], []
    for s in range(segs + 1):
        a = a0 + (a1 - a0) * (s / segs)
        ca, sa = math.cos(a), math.sin(a)
        in_b.append(bm.verts.new(tj(cx + r_in * ca, y_bot, cz + r_in * sa)))
        in_t.append(bm.verts.new(tj(cx + r_in * ca, y_top, cz + r_in * sa)))
        out_b.append(bm.verts.new(tj(cx + r_out * ca, y_bot, cz + r_out * sa)))
        out_t.append(bm.verts.new(tj(cx + r_out * ca, y_top, cz + r_out * sa)))

    for s in range(segs):
        for quad, mat in (
            ((out_b[s], out_b[s + 1], out_t[s + 1], out_t[s]), MAT_LIMESTONE),
            ((in_b[s], in_t[s], in_t[s + 1], in_b[s + 1]), MAT_OPUS_RED),
            ((in_t[s], out_t[s], out_t[s + 1], in_t[s + 1]), MAT_FRIEZE),
            ((in_b[s], in_b[s + 1], out_b[s + 1], out_b[s]), MAT_WEATHERED),
        ):
            f = bm.faces.new(quad)
            f.material_index = mat
    for idx in (0, segs):
        f = bm.faces.new((in_b[idx], out_b[idx], out_t[idx], in_t[idx]))
        f.material_index = MAT_LIMESTONE
    merge_bm_multimat(dst, bm)

    # Crisp overhanging architectural section-cut cap ring
    add_tj_annular_ring(dst, cx, cz, y_top, y_top + CAP_H, r_in - 0.04, r_out + 0.04,
                        segs=segs, a0=a0, a1=a1, mat_idx=MAT_FRIEZE)


def _add_pier_pilaster_trim(dst, x0: float, x1: float, z_center: float, y0: float, y1: float, thickness: float = 0.72):
    """Adds molded Bath-stone plinths & projecting impost capitals flanking an arcade pier."""
    t2 = thickness * 0.5
    # Molded base plinth
    add_tj_box(dst, x0 - 0.06, x1 + 0.06, y0, y0 + 0.34, z_center - t2 - 0.08, z_center + t2 + 0.08, MAT_WEATHERED, bevel=0.015)
    # Molded impost cornice band near cutaway springing height
    add_tj_box(dst, x0 - 0.08, x1 + 0.08, y1 - 0.52, y1 - 0.34, z_center - t2 - 0.09, z_center + t2 + 0.09, MAT_FRIEZE, bevel=0.015)


# ==============================================================================
# Main Wing Builder: Men's West Baths (Stage 1 Cutaway)
# ==============================================================================

def build_west_baths():
    bm = bmesh.new()
    wt = 0.72  # Standard Roman masonry wall thickness (matches spec.add_cutaway_wall)
    y_hyp_top = Y_HYP_FLOOR + CUT_WALL_H  # 3.60 m (cutaway top for raised heated rooms)
    hyp_wall_from_datum_h = y_hyp_top - Y_DATUM  # 3.60 m for transition walls seated at Y_DATUM

    # Lookup locked archaeological doorways from spec.DOORWAYS
    d5 = DOORWAYS["D5_cb_south_w"]
    d6 = DOORWAYS["D6_cb_south_e"]
    d7 = DOORWAYS["D7_cb_sw_to_L"]
    d10 = DOORWAYS["D10_vest_attendant"]
    d11 = DOORWAYS["D11_L_to_oblong"]
    d12 = DOORWAYS["D12_L_nw_to_N"]
    d13 = DOORWAYS["D13_L_to_lac_ante"]
    d14 = DOORWAYS["D14_N_sw_to_wbath"]
    d15 = DOORWAYS["D15_N_to_cald_O"]

    # ==========================================================================
    # 1. CIRCULAR BATH (FRIGIDARIUM, X = -28.1..-16.8, Z = -6.3..+6.3, Y = 0.00)
    #    (East wall X = -16.8 is owned by build_great_bath.py — DO NOT duplicate!)
    # ==========================================================================
    cb_depth = 1.45
    cb_y_bot = Y_DATUM - cb_depth

    # 1a. Watertight flagstone surround with exact circular plunge cutout (R = 4.25 m)
    _add_rect_with_circle_cutout(
        bm, CB_X0, CB_X1, CB_Z0, CB_Z1,
        CB_POOL_CX, CB_POOL_CZ, CB_POOL_R,
        Y_DATUM - 0.35, Y_DATUM, segs=48, mat_idx=MAT_FLAGSTONE,
    )

    # 1b. Stepped circular plunge basin: thick lead/stone floor + perimeter liner + 4 concentric stone steps
    add_tj_cyl(bm, CB_POOL_CX, cb_y_bot - 0.35, cb_y_bot, CB_POOL_CZ,
               CB_POOL_R + 0.40, CB_POOL_R + 0.40, segs=48, mat_idx=MAT_LEAD)
    add_tj_annular_ring(bm, CB_POOL_CX, CB_POOL_CZ, cb_y_bot - 0.25, Y_DATUM,
                        CB_POOL_R - 0.01, CB_POOL_R + 0.34, segs=48, mat_idx=MAT_SINTER)
    # Molded Bath-stone coping curb around the circular plunge rim
    add_tj_annular_ring(bm, CB_POOL_CX, CB_POOL_CZ, Y_DATUM, Y_DATUM + 0.06,
                        CB_POOL_R - 0.02, CB_POOL_R + 0.34, segs=48, mat_idx=MAT_FRIEZE)
    # 4 concentric descending stone steps around full 360 degrees
    n_cb_steps = 4
    step_w = 0.36
    for i in range(n_cb_steps):
        sy = Y_DATUM - cb_depth * ((i + 1) / (n_cb_steps + 1))
        r_outer = CB_POOL_R - i * step_w + 0.01
        r_inner = CB_POOL_R - (i + 1) * step_w
        add_tj_annular_ring(bm, CB_POOL_CX, CB_POOL_CZ, cb_y_bot, sy,
                            r_inner, r_outer, segs=48, mat_idx=MAT_SINTER)

    # 1c. North Wall (Z = -6.3): 100% SOLID! (ZERO doorway into Viewing Passage!)
    add_cutaway_wall(
        bm, "x", CB_Z0, CB_X0, CB_X1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92,
    )

    # 1d. South Wall (Z = +6.3): Authentic Piered South Arcade with D5 & D6 flanking central pier (-24.2..-20.5)
    add_cutaway_wall(
        bm, "x", CB_Z1, CB_X0, CB_X1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[
            (d5["c0"], d5["c1"], d5["y"], d5["y"] + d5["h"]),
            (d6["c0"], d6["c1"], d6["y"], d6["y"] + d6["h"]),
        ],
        dado_h=0.92,
    )
    # Classical arcade pier plinths, impost bands, and subtle arch-springer voussoirs on the 3 South piers
    _add_pier_pilaster_trim(bm, CB_X0, d5["c0"], CB_Z1, Y_DATUM, Y_DATUM + CUT_WALL_H, wt)
    _add_pier_pilaster_trim(bm, d5["c1"], d6["c0"], CB_Z1, Y_DATUM, Y_DATUM + CUT_WALL_H, wt)
    _add_pier_pilaster_trim(bm, d6["c1"], CB_X1, CB_Z1, Y_DATUM, Y_DATUM + CUT_WALL_H, wt)
    # Projecting stone arch-springer blocks rising above the imposts into each wide arcade opening
    for (open_c0, open_c1) in ((d5["c0"], d5["c1"]), (d6["c0"], d6["c1"])):
        add_tj_box(bm, open_c0, open_c0 + 0.22, Y_DATUM + 2.61, Y_DATUM + CUT_WALL_H,
                   CB_Z1 - wt * 0.5 - 0.04, CB_Z1 + wt * 0.5 + 0.04, MAT_FRIEZE)
        add_tj_box(bm, open_c1 - 0.22, open_c1, Y_DATUM + 2.61, Y_DATUM + CUT_WALL_H,
                   CB_Z1 - wt * 0.5 - 0.04, CB_Z1 + wt * 0.5 + 0.04, MAT_FRIEZE)

    # 1e. West Wall (X = -28.1, spanning Z = -6.3..+10.8):
    #     100% SOLID along Oblong & Circular Bath EXCEPT SW doorway D7_cb_sw_to_L (Z = 3.9..5.8),
    #     continuing South along W_ATT/Vestibule with East doorway D10_vest_attendant (Z = 7.2..9.2)!
    add_cutaway_wall(
        bm, "z", CB_X0, CB_Z0, W_ATT_Z1, Y_DATUM,
        wall_h=hyp_wall_from_datum_h, thickness=wt,
        openings=[
            (d7["c0"], d7["c1"], d7["y"], d7["y"] + d7["h"]),
            (d10["c0"], d10["c1"], d10["y"], d10["y"] + d10["h"]),
        ],
        dado_h=0.92, skirt_depth=0.55,
    )
    # 3 crisp stone steps at D7 ascending West from Circular Bath (Y=0.00) -> Room L (Y=+0.65)
    add_stone_steps(
        bm, "x", start_coord=CB_X0 + 0.85, end_coord=CB_X0 - 0.36,
        perp0=d7["c0"] + 0.02, perp1=d7["c1"] - 0.02,
        y_start=Y_DATUM, y_end=Y_HYP_FLOOR, num_steps=3, mat_idx=MAT_FRIEZE,
    )
    # 3 crisp stone steps at D10 descending East from W_ATT (Y=+0.65) -> Vestibule (Y=0.00)
    add_stone_steps(
        bm, "x", start_coord=CB_X0 - 0.36, end_coord=CB_X0 + 0.85,
        perp0=d10["c0"] + 0.02, perp1=d10["c1"] - 0.02,
        y_start=Y_HYP_FLOOR, y_end=Y_DATUM, num_steps=3, mat_idx=MAT_FRIEZE,
    )

    # ==========================================================================
    # 2. MEN'S WEST HEATED SUITE (RAISED Y_HYP_FLOOR = +0.65 m)
    #    Suspensura slab +0.55..+0.65 ONLY — subterranean pilae built by hypocausts script!
    # ==========================================================================

    # --- 2A. ROOM L (MEN'S TEPIDARIUM, X = -38.0..-28.1, Z = 0.1..6.3, Y = +0.65) ---
    _add_suspensura_slab(bm, W_TEP_X0, W_TEP_X1, W_TEP_Z0, W_TEP_Z1, top_mat=MAT_FLAGSTONE)

    # North wall (Z = 0.1) between Room L & Oblong Bath: doorway D11_L_to_oblong
    add_cutaway_wall(
        bm, "x", W_TEP_Z0, W_TEP_X0, W_TEP_X1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=0.64,
        openings=[(d11["c0"], d11["c1"], d11["y"], d11["y"] + d11["h"])],
        dado_h=0.85, skirt_depth=0.10,
    )

    # Small recessed rectangular heated BATH at SW corner of Room L (X = -38.0..-35.2, Z = 6.3..7.95)
    # Opens wide North into Room L; kept cleanly clear of the Caldarium O -> Laconicum Ante passage (Z = 8.1..10.4)!
    sw_bath_x0, sw_bath_x1 = W_TEP_X0, -35.2
    sw_bath_z0, sw_bath_z1 = W_TEP_Z1, 7.95
    sw_pool_x0, sw_pool_x1 = sw_bath_x0 + 0.42, sw_bath_x1 - 0.34
    sw_pool_z0, sw_pool_z1 = sw_bath_z0 + 0.18, sw_bath_z1 - 0.32
    sw_bath_depth = 0.85

    # South wall of Room L (Z = 6.3): SW heated BATH alcove opening + doorway D13_L_to_lac_ante
    add_cutaway_wall(
        bm, "x", W_TEP_Z1, W_TEP_X0, W_TEP_X1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=0.64,
        openings=[
            (sw_pool_x0, sw_pool_x1, Y_HYP_FLOOR, y_hyp_top),
            (d13["c0"], d13["c1"], d13["y"], d13["y"] + d13["h"]),
        ],
        dado_h=0.85, skirt_depth=0.10,
    )
    # Recessed SW heated BATH basin + North steps facing Room L + enclosing South & East walls
    add_recessed_pool_basin(
        bm, sw_pool_x0, sw_pool_x1, sw_pool_z0, sw_pool_z1,
        y_rim=Y_HYP_FLOOR, depth=sw_bath_depth, step_sides=("north",), num_steps=2,
        floor_mat=MAT_OPUS_RED, step_mat=MAT_SINTER,
    )
    add_cutaway_wall(
        bm, "x", sw_bath_z1, sw_bath_x0, sw_bath_x1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=0.48, openings=None, dado_h=0.85, skirt_depth=0.10,
    )
    add_cutaway_wall(
        bm, "z", sw_bath_x1, sw_bath_z0, sw_bath_z1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=0.48, openings=None, dado_h=0.85, skirt_depth=0.10,
    )

    # West wall of Room L (X = -38.0, Z = 0.1..6.3): doorway D12_L_nw_to_N + 3 steps descending West to Room N
    add_cutaway_wall(
        bm, "z", W_TEP_X0, W_TEP_Z0, W_TEP_Z1, Y_DATUM,
        wall_h=hyp_wall_from_datum_h, thickness=wt,
        openings=[(d12["c0"], d12["c1"], d12["y"], d12["y"] + d12["h"])],
        dado_h=0.92, skirt_depth=0.55,
    )
    add_stone_steps(
        bm, "x", start_coord=W_TEP_X0 + 0.36, end_coord=W_TEP_X0 - 0.88,
        perp0=d12["c0"] + 0.02, perp1=d12["c1"] - 0.02,
        y_start=Y_HYP_FLOOR, y_end=Y_DATUM, num_steps=3, mat_idx=MAT_FRIEZE,
    )

    # --- 2B. OBLONG BATH (X = -38.0..-28.1, Z = -6.3..0.1, Y = +0.65) ---
    ob_x0, ob_x1, ob_z0, ob_z1 = OBLONG_POOL  # (-36.5, -29.6, -5.0, -1.2)
    ob_depth = 1.05
    ob_y_bot = Y_HYP_FLOOR - ob_depth  # -0.40 m

    # Raised suspensura floor with exact stadium-shaped pool cutout (+0.55..+0.65)
    _add_rect_with_stadium_cutout(
        bm, OBLONG_X0, OBLONG_X1, OBLONG_Z0, OBLONG_Z1,
        ob_x0, ob_x1, ob_z0, ob_z1,
        Y_HYP_FLOOR - 0.10, Y_HYP_FLOOR - 0.05, arc_segs=16, mat_idx=MAT_OPUS_RED,
    )
    _add_rect_with_stadium_cutout(
        bm, OBLONG_X0, OBLONG_X1, OBLONG_Z0, OBLONG_Z1,
        ob_x0, ob_x1, ob_z0, ob_z1,
        Y_HYP_FLOOR - 0.05, Y_HYP_FLOOR, arc_segs=16, mat_idx=MAT_FLAGSTONE,
    )
    # Stadium hot immersion basin floor + retaining wall + 3 concentric stadium steps + stone lip
    stadium_floor_pts = _stadium_loop_pts(ob_x0 - 0.30, ob_x1 + 0.30, ob_z0 - 0.30, ob_z1 + 0.30, arc_segs=16)
    add_tj_quad_prism(bm, stadium_floor_pts, ob_y_bot - 0.25, ob_y_bot, MAT_LEAD)
    _add_stadium_ring(bm, ob_x0 - 0.01, ob_x1 + 0.01, ob_z0 - 0.01, ob_z1 + 0.01,
                      0.32, ob_y_bot - 0.20, Y_HYP_FLOOR, arc_segs=16, mat_idx=MAT_SINTER)
    _add_stadium_ring(bm, ob_x0 - 0.02, ob_x1 + 0.02, ob_z0 - 0.02, ob_z1 + 0.02,
                      0.30, Y_HYP_FLOOR, Y_HYP_FLOOR + 0.06, arc_segs=16, mat_idx=MAT_FRIEZE)
    for i in range(3):
        ins = (i + 1) * 0.30
        sy = Y_HYP_FLOOR - ob_depth * ((i + 1) / 4.0)
        _add_stadium_ring(bm, ob_x0 + ins, ob_x1 - ins, ob_z0 + ins, ob_z1 - ins,
                          0.31, ob_y_bot, sy, arc_segs=16, mat_idx=MAT_SINTER)

    # Projecting North hot BATH (X = -33.8..-31.2, Z = -8.4..-6.3, opening South into Oblong)
    nb_x0, nb_x1, nb_z0, nb_z1 = -33.8, -31.2, -8.4, OBLONG_Z0
    nb_open_x0, nb_open_x1 = nb_x0 + 0.36, nb_x1 - 0.36
    add_recessed_pool_basin(
        bm, nb_open_x0, nb_open_x1, nb_z0 + 0.36, nb_z1 - 0.15,
        y_rim=Y_HYP_FLOOR, depth=0.90, step_sides=("south",), num_steps=2,
        floor_mat=MAT_OPUS_RED, step_mat=MAT_SINTER,
    )
    add_cutaway_wall(bm, "x", nb_z0, nb_x0, nb_x1, Y_HYP_FLOOR, wall_h=CUT_WALL_H, thickness=0.64, dado_h=0.90, skirt_depth=1.10)
    add_cutaway_wall(bm, "z", nb_x0, nb_z0, nb_z1, Y_HYP_FLOOR, wall_h=CUT_WALL_H, thickness=0.64, dado_h=0.90, skirt_depth=1.10)
    add_cutaway_wall(bm, "z", nb_x1, nb_z0, nb_z1, Y_HYP_FLOOR, wall_h=CUT_WALL_H, thickness=0.64, dado_h=0.90, skirt_depth=1.10)

    # NW BOILER masonry plinth (X = -38.0..-34.2, Z = -8.4..-6.3) with brick firebox & bronze cauldron collar
    bx0, bx1, bz0, bz1 = -38.0, -34.2, -8.4, OBLONG_Z0
    add_tj_box(bm, bx0, bx1, -0.45, 1.55, bz0, bz1, MAT_WEATHERED)
    add_tj_box(bm, bx0 + 0.18, bx1 - 0.18, 1.55, 2.05, bz0 + 0.18, bz1 - 0.18, MAT_SOOT_BRICK)
    add_tj_box(bm, bx0 - 0.04, bx1 + 0.04, 1.50, 1.62, bz0 - 0.04, bz1 + 0.04, MAT_FRIEZE)
    # Recessed bronze circular water-heater cauldron seat on top of boiler plinth
    add_tj_annular_ring(bm, 0.5 * (bx0 + bx1), 0.5 * (bz0 + bz1), 2.05, 2.48, 0.72, 0.92, segs=24, mat_idx=MAT_BRONZE)
    add_tj_cyl(bm, 0.5 * (bx0 + bx1), 2.00, 2.16, 0.5 * (bz0 + bz1), 0.74, 0.74, segs=24, mat_idx=MAT_LEAD)
    # Soot-brick stoking firebox opening surround on North face of boiler
    add_tj_box(bm, -36.75, -35.45, -0.35, 0.85, bz0 - 0.08, bz0 + 0.12, MAT_SOOT_BRICK)

    # Oblong Bath North & West solid cutaway exterior walls
    add_cutaway_wall(
        bm, "x", OBLONG_Z0, OBLONG_X0, OBLONG_X1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(nb_open_x0, nb_open_x1, Y_HYP_FLOOR, y_hyp_top)],
        dado_h=0.92, skirt_depth=1.10,
    )
    add_cutaway_wall(
        bm, "z", OBLONG_X0, OBLONG_Z0, OBLONG_Z1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92, skirt_depth=1.10,
    )

    # --- 2C. LACONICUM ANTE, ATTENDANT ? & CIRCULAR LACONICUM M (Y = +0.65) ---
    # Disjoint suspensura slabs for W_ATT cleanly framing the small SW heated BATH
    _add_suspensura_slab(bm, sw_bath_x1, W_ATT_X1, W_ATT_Z0, W_ATT_Z1, top_mat=MAT_FLAGSTONE)
    _add_suspensura_slab(bm, W_ATT_X0, sw_bath_x1, sw_bath_z1, W_ATT_Z1, top_mat=MAT_FLAGSTONE)

    # Dividing wall between Laconicum Ante (West) & Attendant? (East) at X = -31.6
    # Featuring the famed "Preserved Roman Doorway" framed stone archway (Z = 7.4..9.4)!
    att_div_x = -31.6
    rom_door_z0, rom_door_z1 = 7.4, 9.4
    add_cutaway_wall(
        bm, "z", att_div_x, W_ATT_Z0, W_ATT_Z1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=0.60,
        openings=[(rom_door_z0, rom_door_z1, Y_HYP_FLOOR, Y_HYP_FLOOR + 2.65)],
        dado_h=0.85, skirt_depth=0.10,
    )
    # Heavy monolithic Bath-stone jamb blocks & projecting Roman arch lintel framing the Preserved Doorway
    for jz in (rom_door_z0 - 0.16, rom_door_z1 + 0.02):
        add_tj_box(bm, att_div_x - 0.38, att_div_x + 0.38, Y_HYP_FLOOR, Y_HYP_FLOOR + 2.65,
                   jz, jz + 0.18, MAT_FRIEZE, bevel=0.015)
    add_tj_box(bm, att_div_x - 0.42, att_div_x + 0.42, Y_HYP_FLOOR + 2.62, Y_HYP_FLOOR + 2.92,
               rom_door_z0 - 0.24, rom_door_z1 + 0.24, MAT_FRIEZE, bevel=0.018)

    # South exterior wall of W_ATT (Z = 10.8): Opening A (X = -36.2..-34.2) -> Circular Laconicum M!
    lac_open_x0, lac_open_x1 = LAC_CX - 1.00, LAC_CX + 1.00
    add_cutaway_wall(
        bm, "x", W_ATT_Z1, W_ATT_X0, W_ATT_X1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(lac_open_x0, lac_open_x1, Y_HYP_FLOOR, Y_HYP_FLOOR + 2.75)],
        dado_h=0.92, skirt_depth=1.10,
    )

    # Circular Laconicum M (CX = -35.2, CZ = 13.7, R = 2.95 m, Y = +0.65)
    lac_open_half = math.asin(1.00 / LAC_R)  # exact angle matching X = -36.2..-34.2
    _add_cutaway_laconicum_drum(
        bm, LAC_CX, LAC_CZ, r_in=LAC_R, r_out=LAC_R + 0.62,
        y_bot=-0.45, y_top=y_hyp_top, open_half_ang=lac_open_half, segs=44,
    )
    # Cheek jambs seamlessly bonding the circular drum's North cut edges to the Z = 10.8 wall
    z_drum_meet = LAC_CZ - math.sqrt(LAC_R * LAC_R - 1.00 * 1.00)
    for jx in (lac_open_x0 - 0.34, lac_open_x1):
        add_tj_box(bm, jx, jx + 0.34, -0.45, y_hyp_top, W_ATT_Z1, z_drum_meet + 0.16, MAT_LIMESTONE)
        add_tj_box(bm, jx - 0.03, jx + 0.37, y_hyp_top, y_hyp_top + CAP_H, W_ATT_Z1, z_drum_meet + 0.16, MAT_FRIEZE)

    # Terracotta suspensura floor disc (+0.55..+0.65) + threshold bridge into Laconicum M
    add_tj_cyl(bm, LAC_CX, Y_HYP_FLOOR - 0.10, Y_HYP_FLOOR, LAC_CZ,
               LAC_R + 0.12, LAC_R + 0.12, segs=44, mat_idx=MAT_OPUS_RED)
    _add_suspensura_slab(bm, lac_open_x0 - 0.05, lac_open_x1 + 0.05, W_ATT_Z1 - 0.10, z_drum_meet + 0.25, top_mat=MAT_OPUS_RED)

    # Curved stone bench ring inside Circular Laconicum M (clear of North Opening A)
    bench_a0 = -0.5 * math.pi + lac_open_half + 0.14
    bench_a1 = 1.5 * math.pi - lac_open_half - 0.14
    add_tj_annular_ring(bm, LAC_CX, LAC_CZ, Y_HYP_FLOOR, Y_HYP_FLOOR + 0.42,
                        LAC_R - 0.46, LAC_R - 0.04, segs=36, a0=bench_a0, a1=bench_a1, mat_idx=MAT_WEATHERED)
    add_tj_annular_ring(bm, LAC_CX, LAC_CZ, Y_HYP_FLOOR + 0.42, Y_HYP_FLOOR + 0.50,
                        LAC_R - 0.54, LAC_R - 0.02, segs=36, a0=bench_a0, a1=bench_a1, mat_idx=MAT_FRIEZE)
    # Central dry-heat laconicum stone plinth & bronze brazier ring
    add_tj_cyl(bm, LAC_CX, Y_HYP_FLOOR, Y_HYP_FLOOR + 0.18, LAC_CZ, 0.52, 0.48, segs=12, mat_idx=MAT_WEATHERED)
    add_tj_annular_ring(bm, LAC_CX, LAC_CZ, Y_HYP_FLOOR + 0.18, Y_HYP_FLOOR + 0.46, 0.30, 0.38, segs=16, mat_idx=MAT_BRONZE)

    # --- 2D. ROOMS O & P (WEST CALDARIUM, X = -44.9..-38.0, Z = 6.3..15.4, Y = +0.65) ---
    # Suspensura floor slab (+0.55..+0.65), cleanly trimmed East at X = -38.30 for Z > 10.8 so
    # it never protrudes into the Circular Laconicum M drum!
    _add_suspensura_slab(bm, W_CALD_X0, W_CALD_X1, W_CALD_Z0, W_ATT_Z1, top_mat=MAT_FLAGSTONE)
    _add_suspensura_slab(bm, W_CALD_X0, W_CALD_X1 - 0.32, W_ATT_Z1, W_CALD_Z1, top_mat=MAT_FLAGSTONE)

    # North wall (Z = 6.3) shared with ground-level Room N: doorway D15_N_to_cald_O + 3 steps descending North
    add_cutaway_wall(
        bm, "x", W_CALD_Z0, W_CALD_X0, W_CALD_X1, Y_DATUM,
        wall_h=hyp_wall_from_datum_h, thickness=wt,
        openings=[(d15["c0"], d15["c1"], d15["y"], d15["y"] + d15["h"])],
        dado_h=0.92, skirt_depth=0.55,
    )
    add_stone_steps(
        bm, "z", start_coord=W_CALD_Z0 + 0.36, end_coord=W_CALD_Z0 - 0.88,
        perp0=d15["c0"] + 0.02, perp1=d15["c1"] - 0.02,
        y_start=Y_HYP_FLOOR, y_end=Y_DATUM, num_steps=3, mat_idx=MAT_FRIEZE,
    )

    # East wall of Caldarium O/P (X = -38.0):
    #   - Z = 6.3..11.4: doorway (Z = 8.2..10.1) opening East into Laconicum Ante, solid north of 8.2 & south of 10.1
    #   - Z = 11.4..15.1: Laconicum M's circular drum itself bonds cleanly as the shared masonry mass!
    #   - Z = 15.1..15.4: short SE corner stub closing onto the South exterior wall
    add_cutaway_wall(
        bm, "z", W_CALD_X1, W_CALD_Z0, 11.45, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(8.2, 10.1, Y_HYP_FLOOR, Y_HYP_FLOOR + 2.75)],
        dado_h=0.92, skirt_depth=0.10,
    )
    add_cutaway_wall(
        bm, "z", W_CALD_X1, 15.05, W_CALD_Z1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92, skirt_depth=1.10,
    )

    # Internal pier responds at Z = 10.8 dividing Room O (North) and Room P (South)
    add_cutaway_wall(bm, "x", 10.8, W_CALD_X0, W_CALD_X0 + 1.05, Y_HYP_FLOOR, wall_h=CUT_WALL_H, thickness=0.64, dado_h=0.85, skirt_depth=0.10)
    add_cutaway_wall(bm, "x", 10.8, W_CALD_X1 - 1.05, W_CALD_X1, Y_HYP_FLOOR, wall_h=CUT_WALL_H, thickness=0.64, dado_h=0.85, skirt_depth=0.10)

    # South exterior wall of Caldarium P (Z = 15.4): 100% solid cutaway wall
    add_cutaway_wall(
        bm, "x", W_CALD_Z1, W_CALD_X0, W_CALD_X1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92, skirt_depth=1.10,
    )

    # West exterior wall of Caldarium O/P (X = -44.9):
    #   2 projecting semicircular hot plunge apses at Z = 8.4 & Z = 13.0 (R = 1.45 m)
    #   + low brick flue arches at Y = -0.35..+0.45 connecting to SW Furnace!
    cald_apse_r = 1.45
    cald_apse_zs = (8.4, 13.0)
    cald_apse_depth = 0.85
    # Upper cutaway wall (Y = +0.65..3.60) open across both semicircular plunges
    add_cutaway_wall(
        bm, "z", W_CALD_X0, W_CALD_Z0, W_CALD_Z1, Y_HYP_FLOOR,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[
            (cald_apse_zs[0] - cald_apse_r, cald_apse_zs[0] + cald_apse_r, Y_HYP_FLOOR, y_hyp_top),
            (cald_apse_zs[1] - cald_apse_r, cald_apse_zs[1] + cald_apse_r, Y_HYP_FLOOR, y_hyp_top),
        ],
        dado_h=0.92, skirt_depth=0.0,
    )
    # Subterranean foundation/furnace-interface wall (Y = -1.45..+0.65) with LOW BRICK FLUE ARCHES (Y = -0.35..+0.45)!
    flue_openings = [
        (10.20, 11.20, -0.35, 0.45),  # Main central praefurnium flue between the 2 plunges
        (14.55, 15.15, -0.35, 0.45),  # South auxiliary hypocaust flue
    ]
    add_tj_wall_with_openings(
        bm, "z", W_CALD_X0, W_CALD_Z0, W_CALD_Z1, Y_FURNACE_W - 0.15, Y_HYP_FLOOR, wt,
        openings=flue_openings, mat_idx=MAT_WEATHERED,
    )
    # Soot-brick flue arch jambs & lintel collars projecting slightly West into SW Furnace stoking yard
    for (fz0, fz1, fy0, fy1) in flue_openings:
        add_tj_box(bm, W_CALD_X0 - 0.48, W_CALD_X0 + 0.36, fy0 - 0.08, fy0, fz0 - 0.14, fz1 + 0.14, MAT_SOOT_BRICK)
        add_tj_box(bm, W_CALD_X0 - 0.48, W_CALD_X0 + 0.36, fy1, fy1 + 0.18, fz0 - 0.18, fz1 + 0.18, MAT_SOOT_BRICK)
        add_tj_box(bm, W_CALD_X0 - 0.48, W_CALD_X0 + 0.36, fy0, fy1, fz0 - 0.16, fz0, MAT_SOOT_BRICK)
        add_tj_box(bm, W_CALD_X0 - 0.48, W_CALD_X0 + 0.36, fy0, fy1, fz1, fz1 + 0.16, MAT_SOOT_BRICK)

    # 2 projecting semicircular hot plunge apses bulging West (-X, dir_angle = pi)
    for az in cald_apse_zs:
        add_cutaway_apse_drum(
            bm, W_CALD_X0, az, inner_r=cald_apse_r, y_floor=Y_HYP_FLOOR,
            wall_h=CUT_WALL_H, dir_angle=math.pi, wall_t=0.58,
            int_mat=MAT_OPUS_RED, ext_mat=MAT_LIMESTONE, cap_mat=MAT_FRIEZE,
            segs=18, plunge_depth=cald_apse_depth,
        )
        # Deep weathered masonry foundation drum grounding the plunge cleanly down to SW Furnace floor (-1.45 m)
        add_tj_annular_ring(
            bm, W_CALD_X0, az, Y_FURNACE_W - 0.15, Y_HYP_FLOOR - cald_apse_depth - 0.34,
            cald_apse_r, cald_apse_r + 0.58, segs=18, a0=0.5 * math.pi, a1=1.5 * math.pi, mat_idx=MAT_WEATHERED,
        )
        # Retaining step cheek along the East chord + 2 stone entry steps descending West into the hot plunge
        add_tj_box(bm, W_CALD_X0 - 0.02, W_CALD_X0 + 0.28, Y_HYP_FLOOR - cald_apse_depth - 0.30, Y_HYP_FLOOR,
                   az - cald_apse_r, az + cald_apse_r, MAT_SINTER)
        add_stone_steps(
            bm, "x", start_coord=W_CALD_X0, end_coord=W_CALD_X0 - 0.68,
            perp0=az - 0.95, perp1=az + 0.95,
            y_start=Y_HYP_FLOOR, y_end=Y_HYP_FLOOR - cald_apse_depth, num_steps=2, mat_idx=MAT_SINTER,
        )

    # ==========================================================================
    # 3. GROUND-LEVEL WEST ROOMS (Y_DATUM = 0.00 m): ROOM N & FAR-WEST SWIMMING BATH
    # ==========================================================================

    # --- 3A. ROOM N (ANTE?, X = -44.9..-38.0, Z = -0.4..6.3, Y = 0.00) ---
    add_tj_box(bm, W_ANTE_X0, W_ANTE_X1, Y_DATUM - 0.35, Y_DATUM, W_ANTE_Z0, W_ANTE_Z1, MAT_FLAGSTONE)
    # Solid North wall (Z = -0.4)
    add_cutaway_wall(
        bm, "x", W_ANTE_Z0, W_ANTE_X0, W_ANTE_X1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92,
    )
    # East wall (X = -38.0) already built by Room L + Oblong; South wall (Z = 6.3) already built by Caldarium O!

    # West wall of Room N / East wall of WEST BATH (X = -44.9, Z = -4.3..6.8):
    # Pierced ONLY by SW-corner doorway D14_N_sw_to_wbath (Z = 3.4..5.6)!
    add_cutaway_wall(
        bm, "z", W_ANTE_X0, W_BATH_Z0, W_BATH_Z1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(d14["c0"], d14["c1"], d14["y"], d14["y"] + d14["h"])],
        dado_h=0.92,
    )

    # --- 3B. FAR-WEST SWIMMING BATH (WEST BATH, X = -52.0..-44.9, Z = -4.3..6.8, Y = 0.00) ---
    wp_x0, wp_x1, wp_z0, wp_z1 = W_BATH_POOL  # (-50.8, -46.1, -3.1, 5.6)
    wb_depth = 1.15

    # 4 disjoint flagstone surround walkways cleanly framing W_BATH_POOL
    add_tj_box(bm, W_BATH_X0, wp_x0, Y_DATUM - 0.35, Y_DATUM, W_BATH_Z0, W_BATH_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, wp_x1, W_BATH_X1, Y_DATUM - 0.35, Y_DATUM, W_BATH_Z0, W_BATH_Z1, MAT_FLAGSTONE)
    add_tj_box(bm, wp_x0, wp_x1, Y_DATUM - 0.35, Y_DATUM, W_BATH_Z0, wp_z0, MAT_FLAGSTONE)
    add_tj_box(bm, wp_x0, wp_x1, Y_DATUM - 0.35, Y_DATUM, wp_z1, W_BATH_Z1, MAT_FLAGSTONE)

    # Recessed swimming basin (lead floor + sinter retaining walls)
    add_recessed_pool_basin(
        bm, wp_x0, wp_x1, wp_z0, wp_z1,
        y_rim=Y_DATUM, depth=wb_depth, step_sides=(), num_steps=0,
        floor_mat=MAT_LEAD, step_mat=MAT_SINTER,
    )
    # Authentic SE corner stone steps right inside D14 (Z = 3.4..5.6) descending West into pool!
    add_stone_steps(
        bm, "x", start_coord=wp_x1, end_coord=wp_x1 - 1.45,
        perp0=3.45, perp1=wp_z1,
        y_start=Y_DATUM, y_end=Y_DATUM - wb_depth, num_steps=4, mat_idx=MAT_SINTER,
    )
    # Authentic NW corner stone steps (Knowles Plate I!) descending East into pool!
    add_stone_steps(
        bm, "x", start_coord=wp_x0, end_coord=wp_x0 + 1.45,
        perp0=wp_z0, perp1=wp_z0 + 2.05,
        y_start=Y_DATUM, y_end=Y_DATUM - wb_depth, num_steps=4, mat_idx=MAT_SINTER,
    )
    # Subtle Bath-stone coping curb along non-step rims of WEST BATH
    add_tj_box(bm, wp_x0 - 0.28, wp_x0, Y_DATUM, Y_DATUM + 0.05, wp_z0 + 2.05, wp_z1 + 0.28, MAT_FRIEZE)
    add_tj_box(bm, wp_x1, wp_x1 + 0.28, Y_DATUM, Y_DATUM + 0.05, wp_z0 - 0.28, 3.45, MAT_FRIEZE)
    add_tj_box(bm, wp_x0, wp_x1, Y_DATUM, Y_DATUM + 0.05, wp_z0 - 0.28, wp_z0, MAT_FRIEZE)
    add_tj_box(bm, wp_x0, wp_x1, Y_DATUM, Y_DATUM + 0.05, wp_z1, wp_z1 + 0.28, MAT_FRIEZE)

    # Solid cutaway exterior walls on North (Z=-4.3), West (X=-52.0), and South (Z=6.8)
    add_cutaway_wall(bm, "x", W_BATH_Z0, W_BATH_X0, W_BATH_X1, Y_DATUM, wall_h=CUT_WALL_H, thickness=wt, dado_h=0.92)
    add_cutaway_wall(bm, "z", W_BATH_X0, W_BATH_Z0, W_BATH_Z1, Y_DATUM, wall_h=CUT_WALL_H, thickness=wt, dado_h=0.92)
    add_cutaway_wall(bm, "x", W_BATH_Z1, W_BATH_X0, W_BATH_X1, Y_DATUM, wall_h=CUT_WALL_H, thickness=wt, dado_h=0.92)

    return _finalize_v3_wing(bm, "AsWestBathsMensV3", uv_scale=0.26)


if __name__ == "__main__":
    reset_scene()
    obj = build_west_baths()
    stats = verify_watertight_mesh(obj, "as_west_baths_mens")
    if stats["open_edges"] != 0 or stats["non_manifold"] != 0:
        raise RuntimeError(f"Watertightness FAILED for as_west_baths_mens: {stats}")
    export_objects_glb([obj], "as_west_baths_mens.glb")
