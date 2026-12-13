#!/usr/bin/env python3
"""
aquae_sulis_v3/build_south_gym.py — Stage 1 (Open-Top Architectural Floor-Level +
Cutaway Walls Preview) of the TRUE 1:1 Metric South Vestibule, Forecourt, Sunken
Flushed Latrine, South Outdoor Roman Gym (Palaestra), and Connecting Roman Streets:
  - South Vestibule (X = -28.1..-16.8, Z = 6.3..10.5, Y = 0.00):
      * North (Z=6.3) & West (X=-28.1) owned by West Baths; East (X=-16.8) owned by Great Bath!
      * South wall (Z = 10.5) with Main Entrance E1_forecourt_vest (-24.6..-22.0) &
        D9_vest_latrine (-18.8..-16.6, Knowles "DOOR ?")!
  - Paved Forecourt (X = -28.1..-19.5, Z = 10.5..23.4, Y = 0.00):
      * Solid West wall (-28.1), solid East dividing wall (-19.5), South wall (23.4) with
        Main SW Public Street Entrance E0_street_forecourt (-25.4..-22.2)!
  - Latrine Passage (X = -19.5..-13.7, Z = 10.5..17.1, Y = 0.00) & Sunken Flushed Latrine
    (Z = 17.1..23.4, Y_LATRINE = -0.76 m):
      * East wall (X = -13.7) with South Gym West Entrance G1_pass_south_gym (Z = 13.8..16.4)
      * 4 stone steps descending South (Z = 16.6 -> 18.1, Y = 0.00 -> -0.76 m)
      * Authentic U-shaped Roman stone keyhole latrine benches along W/S/E walls with
        recessed running flush trough (Y = -1.08 m) & shallow tersorium gutter (Y = -0.74 m)!
  - South Outdoor Roman Gym / Palaestra (X = -13.7..32.0, Z = 13.6..22.5, Y = 0.00):
      * Golden athletic wrestling sand (MAT_GYM_SAND, Z = 13.6..18.3) + curved-edge flagstone
        infill aprons between Great Bath & Lucas South exedrae (Z = 10.5..13.6)
      * Authentic E-W DWARF WALL colonnade along Z = 18.3 with 13 fluted Bath-stone column
        bases & cutaway shafts along X = -11.5..+29.5
      * Shaded flagstone South Portico (Z = 18.3..22.5) + solid South Gym perimeter wall
        (Z = 22.5, height CUT_LOW_H = 1.85 m with coping cap)!
  - Roman Connecting Streets (Y = 0.00):
      * South Street (X = -54.0..+45.0, Z = 23.4..29.0) + West Service Lane (-54.0..-50.5,
        Z = 7.5..23.4) up to SW Furnace S2
      * Paved East Street (X = 40.7..45.0, Z = -12.2..23.4) + smooth stepped ramp
        (Z = -18.5..-12.2, Y = +0.45 -> 0.00) linking down from the NE Civic Plaza!

Exports: /home/antigravity/Kpeved/thermae-imperium/public/assets/models/as_south_gym_palaestra.glb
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
    CUT_LOW_H,
    CAP_H,
    Y_DATUM,
    Y_LATRINE,
    Y_PLAZA_EAST,
    GB_Z1,
    GB_EXEDRA_WEST_X,
    GB_EXEDRA_EAST_X,
    GB_EXEDRA_R,
    GB_EXEDRA_RECT_X0,
    GB_EXEDRA_RECT_X1,
    LUCAS_APSE_CX,
    LUCAS_APSE_R,
    E_SUITE_X0,
    E_APOD_Z1,
    E_SE_X0,
    VEST_X0, VEST_X1, VEST_Z0, VEST_Z1,
    FORE_X0, FORE_X1, FORE_Z0, FORE_Z1,
    LPASS_X0, LPASS_X1, LPASS_Z0, LPASS_Z1,
    LATRINE_X0, LATRINE_X1, LATRINE_Z0, LATRINE_Z1,
    GYM_X0, GYM_X1, GYM_Z0, GYM_Z1, GYM_PORTICO_Z0,
    E_STREET_X0, E_STREET_X1,
    S_STREET_X0, S_STREET_X1, S_STREET_Z0, S_STREET_Z1,
    W_FURN_X0, W_FURN_Z0,
    DOORWAYS,
    MAT_LIMESTONE,
    MAT_WEATHERED,
    MAT_FLAGSTONE,
    MAT_LEAD,
    MAT_SINTER,
    MAT_FRIEZE,
    MAT_GYM_SAND,
    get_or_create_materials_v2,
    reset_scene,
    tj,
    merge_bm,
    add_tj_box,
    add_tj_quad_prism,
    add_tj_cyl,
    add_tj_lathe,
    add_cutaway_wall,
    add_stone_steps,
    verify_watertight_mesh,
    export_objects_glb,
)


# ==============================================================================
# Watertight Stage-1 Architectural Helpers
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


def _add_cutaway_fluted_column(
    dst, cx: float, cz: float, y_base: float, y_ped_top: float, y_cut_top: float,
    r_bot: float = 0.27, r_top: float = 0.24, flutes: int = 16,
):
    """
    Watertight Stage-1 cutaway fluted Bath-stone column seated on an integrated dwarf-wall
    pedestal: square pedestal -> Attic double-torus base -> 16-flute entasis cutaway shaft ->
    clean circular architectural section-cut cap!
    """
    # 1. Square limestone pedestal integrated into the dwarf wall
    pw = r_bot * 1.32
    add_tj_box(dst, cx - pw - 0.04, cx + pw + 0.04, y_base - 0.35, y_base + 0.14,
               cz - pw - 0.04, cz + pw + 0.04, MAT_WEATHERED)
    add_tj_box(dst, cx - pw, cx + pw, y_base + 0.14, y_ped_top - 0.06,
               cz - pw, cz + pw, MAT_LIMESTONE)
    add_tj_box(dst, cx - pw - 0.04, cx + pw + 0.04, y_ped_top - 0.06, y_ped_top,
               cz - pw - 0.04, cz + pw + 0.04, MAT_FRIEZE, bevel=0.012)

    # 2. Attic torus/scotia base (watertight lathe)
    attic_h = 0.26
    ay0 = y_ped_top
    shaft_y0 = ay0 + attic_h
    attic_profile = [
        (r_bot * 1.28, ay0),
        (r_bot * 1.32, ay0 + attic_h * 0.20),
        (r_bot * 1.18, ay0 + attic_h * 0.42),
        (r_bot * 1.08, ay0 + attic_h * 0.58),
        (r_bot * 1.18, ay0 + attic_h * 0.78),
        (r_bot * 1.03, shaft_y0),
    ]
    add_tj_lathe(dst, cx, cz, attic_profile, segs=16, mat_idx=MAT_WEATHERED)

    # 3. 16-flute classical entasis cutaway shaft (closed solid!)
    n_rad = flutes * 2
    bm = bmesh.new()
    v_rings = []
    for k in range(4):
        t = k / 3.0
        y = shaft_y0 + (y_cut_top - shaft_y0) * t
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
    merge_bm(dst, bm, MAT_LIMESTONE)

    # 4. Crisp architectural cutaway section cap disc
    add_tj_cyl(dst, cx, y_cut_top, y_cut_top + 0.05, cz, r_top * 1.02, r_top * 1.02, segs=20, mat_idx=MAT_FRIEZE)


def _add_sloped_ramp_z(dst, x0: float, x1: float, z0: float, z1: float, y_z0: float, y_z1: float, y_bot: float, mat_idx=MAT_FLAGSTONE):
    """Watertight solid stone ramp sloping along Z from y_z0 (at z0) to y_z1 (at z1), flat bottom at y_bot."""
    bm = bmesh.new()
    v00 = bm.verts.new(tj(x0, y_z0, z0))
    v10 = bm.verts.new(tj(x1, y_z0, z0))
    v11 = bm.verts.new(tj(x1, y_z1, z1))
    v01 = bm.verts.new(tj(x0, y_z1, z1))
    b00 = bm.verts.new(tj(x0, y_bot, z0))
    b10 = bm.verts.new(tj(x1, y_bot, z0))
    b11 = bm.verts.new(tj(x1, y_bot, z1))
    b01 = bm.verts.new(tj(x0, y_bot, z1))
    for q in (
        (v00, v01, v11, v10),
        (b00, b10, b11, b01),
        (v00, v10, b10, b00),
        (v11, v01, b01, b11),
        (v01, v00, b00, b01),
        (v10, v11, b11, b10),
    ):
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def _add_latrine_keyhole_bench_run(
    dst, axis: str, wall_inner: float, dir_in: int, run0: float, run1: float,
    y_floor: float, num_seats: int = 5,
):
    """
    Watertight authentic Roman stone keyhole latrine bench (forica) along one wall:
      - Solid back strip against wall,
      - Carved seat dividers flanking each circular/square seat opening,
      - Slotted front seat lip + vertical stone front apron with authentic vertical keyhole
        sponge-stick slot directly beneath each seat opening!
    axis == 'z': bench runs along Z (run0..run1) against wall at X = wall_inner, projecting in +dir_in X.
    axis == 'x': bench runs along X (run0..run1) against wall at Z = wall_inner, projecting in +dir_in Z.
    """
    depth = 0.60
    seat_y0 = y_floor + 0.43
    seat_y1 = y_floor + 0.50
    apron_t = 0.09
    back_d = 0.16
    front_edge = wall_inner + dir_in * depth

    def _emit_local(u0, u1, d0, d1, yy0, yy1, mat_idx):
        a0, a1 = min(wall_inner + dir_in * d0, wall_inner + dir_in * d1), max(wall_inner + dir_in * d0, wall_inner + dir_in * d1)
        if axis == "z":
            add_tj_box(dst, a0, a1, yy0, yy1, min(u0, u1), max(u0, u1), mat_idx)
        else:
            add_tj_box(dst, min(u0, u1), max(u0, u1), yy0, yy1, a0, a1, mat_idx)

    # Continuous back stone seat ledge against wall
    _emit_local(run0, run1, 0.0, back_d, seat_y0, seat_y1, MAT_FRIEZE)
    # Continuous bottom stone curb rail supporting the front apron above the flush trough
    _emit_local(run0, run1, depth - apron_t, depth, y_floor - 0.06, y_floor + 0.05, MAT_WEATHERED)

    span = (run1 - run0) / num_seats
    hole_half = 0.125
    slot_half = 0.055

    for i in range(num_seats):
        s0 = run0 + i * span
        s1 = run0 + (i + 1) * span
        sc = 0.5 * (s0 + s1)
        # Left & right solid seat cheek slabs flanking the seat hole
        _emit_local(s0, sc - hole_half, back_d, depth, seat_y0, seat_y1, MAT_FRIEZE)
        _emit_local(sc + hole_half, s1, back_d, depth, seat_y0, seat_y1, MAT_FRIEZE)
        # Front cheek lips flanking the narrow keyhole slot on the seat surface
        _emit_local(sc - hole_half, sc - slot_half, depth - 0.16, depth, seat_y0, seat_y1, MAT_FRIEZE)
        _emit_local(sc + slot_half, sc + hole_half, depth - 0.16, depth, seat_y0, seat_y1, MAT_FRIEZE)
        # Vertical stone front apron piers flanking the vertical keyhole sponge-stick slot
        _emit_local(s0, sc - slot_half, depth - apron_t, depth, y_floor + 0.05, seat_y0, MAT_LIMESTONE)
        _emit_local(sc + slot_half, s1, depth - apron_t, depth, y_floor + 0.05, seat_y0, MAT_LIMESTONE)
        # Lower apron sill beneath the vertical keyhole slot (authentic key-shaped cutout!)
        _emit_local(sc - slot_half, sc + slot_half, depth - apron_t, depth, y_floor + 0.05, y_floor + 0.16, MAT_LIMESTONE)


def _add_exedra_spandrel_apron(
    dst, x_left: float, x_right: float, z_north: float, z_south: float,
    left_circle=None, right_circle=None, y0: float = -0.35, y1: float = 0.00,
    segs: int = 12, mat_idx=MAT_FLAGSTONE,
):
    """
    Watertight curved-edge flagstone infill apron between Great Bath & Lucas solid South exedrae
    (Z = 10.5..13.6). Cleanly hugs outer circular apse drums without protruding inside any exedra!
    Each optional circle is (cx, cz, r_outer_tuck).
    """
    pts = []
    # Left boundary going North -> South
    if left_circle is not None:
        cx, cz, r = left_circle
        a_start = max(0.0, math.asin(max(-1.0, min(1.0, (z_north - cz) / r))))
        a_end = math.asin(max(-1.0, min(1.0, (z_south - cz) / r)))
        for i in range(segs + 1):
            a = a_start + (a_end - a_start) * (i / segs)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    else:
        pts.append((x_left, z_north))
        pts.append((x_left, z_south))

    # Right boundary going South -> North
    if right_circle is not None:
        cx, cz, r = right_circle
        a_south = math.pi - math.asin(max(-1.0, min(1.0, (z_south - cz) / r)))
        a_north = math.pi - max(0.0, math.asin(max(-1.0, min(1.0, (z_north - cz) / r))))
        for i in range(segs + 1):
            a = a_south + (a_north - a_south) * (i / segs)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    else:
        pts.append((x_right, z_south))
        pts.append((x_right, z_north))

    add_tj_quad_prism(dst, pts, y0, y1, mat_idx)


# ==============================================================================
# Main Wing Builder: South Vestibule, Forecourt, Latrine, South Gym & Streets
# ==============================================================================

def build_south_gym():
    bm = bmesh.new()
    wt = 0.72  # Standard Roman masonry cutaway wall thickness

    # Locked archaeological doorways from spec.DOORWAYS
    e0 = DOORWAYS["E0_street_forecourt"]
    e1 = DOORWAYS["E1_forecourt_vest"]
    d9 = DOORWAYS["D9_vest_latrine"]
    g1 = DOORWAYS["G1_pass_south_gym"]
    e2 = DOORWAYS["E2_street_se_hall"]

    # ==========================================================================
    # 1. SOUTH VESTIBULE (X = -28.1..-16.8, Z = 6.3..10.5, Y = 0.00)
    #    (North Z=6.3 & West X=-28.1 owned by West Baths; East X=-16.8 owned by Great Bath!)
    # ==========================================================================
    add_tj_box(bm, VEST_X0, VEST_X1, Y_DATUM - 0.35, Y_DATUM, VEST_Z0, VEST_Z1, MAT_FLAGSTONE)

    # South wall (Z = 10.5, X = -28.1..-16.6):
    #   Main Entrance E1_forecourt_vest (-24.6..-22.0) + D9_vest_latrine (-18.8..-16.6, Knowles "DOOR ?")
    #   Stops cleanly at X = -16.6 so there is ZERO overlap with Great Bath South wall!
    add_cutaway_wall(
        bm, "x", VEST_Z1, VEST_X0, d9["c1"], Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[
            (e1["c0"], e1["c1"], e1["y"], e1["y"] + e1["h"]),
            (d9["c0"], d9["c1"], d9["y"], d9["y"] + d9["h"]),
        ],
        dado_h=0.92,
    )

    # ==========================================================================
    # 2. PAVED FORECOURT (X = -28.1..-19.5, Z = 10.5..23.4, Y = 0.00)
    # ==========================================================================
    add_tj_box(bm, FORE_X0, FORE_X1, Y_DATUM - 0.35, Y_DATUM, FORE_Z0, FORE_Z1, MAT_FLAGSTONE)

    # Solid West exterior wall (X = -28.1, Z = 10.5..23.4)
    add_cutaway_wall(
        bm, "z", FORE_X0, FORE_Z0, FORE_Z1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92,
    )
    # Solid East dividing wall (X = -19.5, Z = 10.5..23.4) separating Forecourt from Latrine Passage & Sunken Latrine
    # Deep skirt (-1.35 m) along Latrine ensures full enclosure below Y_LATRINE = -0.76 m & trough (-1.08 m)!
    add_cutaway_wall(
        bm, "z", FORE_X1, FORE_Z0, FORE_Z1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt, openings=None, dado_h=0.92, skirt_depth=1.35,
    )
    # South wall (Z = 23.4, X = -28.1..-19.5): Main SW Public Street Entrance E0_street_forecourt (-25.4..-22.2)!
    add_cutaway_wall(
        bm, "x", FORE_Z1, FORE_X0, FORE_X1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(e0["c0"], e0["c1"], e0["y"], e0["y"] + e0["h"])],
        dado_h=0.92,
    )
    # Monumental Bath-stone entry pilasters flanking E0 facing South Street
    for jx in (e0["c0"] - 0.44, e0["c1"] + 0.04):
        add_tj_box(bm, jx, jx + 0.40, Y_DATUM, Y_DATUM + CUT_WALL_H, FORE_Z1 + 0.28, FORE_Z1 + 0.58, MAT_FRIEZE)
        add_tj_box(bm, jx - 0.05, jx + 0.45, Y_DATUM + CUT_WALL_H, Y_DATUM + CUT_WALL_H + CAP_H,
                   FORE_Z1 + 0.24, FORE_Z1 + 0.62, MAT_FRIEZE)
    # Two Roman arrival stone benches against Forecourt West wall
    for (bz0, bz1) in ((13.2, 16.0), (17.8, 20.6)):
        add_tj_box(bm, FORE_X0 + 0.38, FORE_X0 + 0.94, Y_DATUM, Y_DATUM + 0.42, bz0, bz1, MAT_WEATHERED)
        add_tj_box(bm, FORE_X0 + 0.36, FORE_X0 + 1.00, Y_DATUM + 0.42, Y_DATUM + 0.49, bz0 - 0.04, bz1 + 0.04, MAT_FRIEZE, bevel=0.012)

    # ==========================================================================
    # 3. LATRINE PASSAGE (X = -19.5..-13.7, Z = 10.5..17.1, Y = 0.00) &
    #    SUNKEN FLUSHED ROMAN LATRINE (Z = 17.1..23.4, Y_LATRINE = -0.76 m)
    # ==========================================================================
    # 3a. Latrine Passage flagstone floor (Z = 10.5..16.6, stopping cleanly at stair top!)
    step_z0, step_z1 = 16.6, 18.1
    step_x0, step_x1 = -18.2, -15.0  # 3.2 m wide centered stair flight down into Sunken Latrine
    add_tj_box(bm, LPASS_X0, LPASS_X1, Y_DATUM - 0.35, Y_DATUM, LPASS_Z0, step_z0, MAT_FLAGSTONE)
    # Flanking landing cheeks & low stone stair balustrades on West & East of the 4 descending steps
    add_tj_box(bm, LPASS_X0, step_x0, Y_LATRINE - 0.60, Y_DATUM, step_z0, LATRINE_Z0, MAT_WEATHERED)
    add_tj_box(bm, step_x1, LPASS_X1, Y_LATRINE - 0.60, Y_DATUM, step_z0, LATRINE_Z0, MAT_WEATHERED)
    add_tj_box(bm, step_x0 - 0.24, step_x0, Y_LATRINE, Y_DATUM + 0.38, step_z0, step_z1, MAT_LIMESTONE)
    add_tj_box(bm, step_x1, step_x1 + 0.24, Y_LATRINE, Y_DATUM + 0.38, step_z0, step_z1, MAT_LIMESTONE)
    add_tj_box(bm, step_x0 - 0.28, step_x0 + 0.03, Y_DATUM + 0.38, Y_DATUM + 0.45, step_z0 - 0.04, step_z1 + 0.04, MAT_FRIEZE)
    add_tj_box(bm, step_x1 - 0.03, step_x1 + 0.28, Y_DATUM + 0.38, Y_DATUM + 0.45, step_z0 - 0.04, step_z1 + 0.04, MAT_FRIEZE)

    # 4 crisp stone steps descending South from Z = 16.6 (Y = 0.00) -> Z = 18.1 (Y = -0.76 m)!
    add_stone_steps(
        bm, "z", start_coord=step_z0, end_coord=step_z1,
        perp0=step_x0, perp1=step_x1,
        y_start=Y_DATUM, y_end=Y_LATRINE, num_steps=4, mat_idx=MAT_FRIEZE,
    )

    # 3b. East wall of Latrine Passage & Sunken Latrine (X = -13.7, Z = 12.85..23.4):
    #     Starts cleanly at Z = 12.85 where Great Bath SW exedra outer drum intersects X = -13.7!
    #     Pierced by South Gym West Entrance G1_pass_south_gym (Z = 13.8..16.4), solid along Sunken Latrine!
    add_cutaway_wall(
        bm, "z", LPASS_X1, 12.85, LATRINE_Z1, Y_DATUM,
        wall_h=CUT_WALL_H, thickness=wt,
        openings=[(g1["c0"], g1["c1"], g1["y"], g1["y"] + g1["h"])],
        dado_h=0.92, skirt_depth=1.35,
    )
    # Solid South exterior wall of Sunken Latrine (Z = 23.4, X = -19.5..-13.7): top flush at Y = 2.95 m!
    add_cutaway_wall(
        bm, "x", LATRINE_Z1, LATRINE_X0, LATRINE_X1, Y_LATRINE,
        wall_h=CUT_WALL_H - Y_LATRINE, thickness=wt, openings=None, dado_h=0.95, skirt_depth=0.60,
    )

    # 3c. Sunken Flushed Latrine Interior (Y_LATRINE = -0.76 m, flush trough = -1.08 m, tersorium = -0.74 m)
    lat_in_x0 = LATRINE_X0 + wt * 0.5   # -19.14
    lat_in_x1 = LATRINE_X1 - wt * 0.5   # -14.06
    lat_in_z0 = LATRINE_Z0              #  17.10
    lat_in_z1 = LATRINE_Z1 - wt * 0.5   #  23.04
    trough_w = 0.60
    y_trough = -1.08
    y_ters_rim = -0.74
    y_ters_bot = -0.84

    # Continuous recessed running flush trough bottom slab (Y = -1.35..-1.08) beneath U-shaped channel
    add_tj_box(bm, lat_in_x0 - 0.15, lat_in_x1 + 0.15, y_trough - 0.28, y_trough,
               lat_in_z0 - 0.10, lat_in_z1 + 0.15, MAT_SINTER)

    # Raised sunken floor platform inside the U-trough (X = -18.54..-14.66, Z = 17.10..22.44)
    # Split cleanly around the shallow U-shaped tersorium hand-washing/sponge gutter!
    fl_x0 = lat_in_x0 + trough_w   # -18.54
    fl_x1 = lat_in_x1 - trough_w   # -14.66
    fl_z1 = lat_in_z1 - trough_w   #  22.44

    # Trough inner retaining walls & walkway strip between bench front and tersorium gutter (0.34 m wide)
    walk_w = 0.34
    gut_w = 0.18
    gx0_out, gx0_in = fl_x0 + walk_w, fl_x0 + walk_w + gut_w
    gx1_in, gx1_out = fl_x1 - walk_w - gut_w, fl_x1 - walk_w
    gz_in, gz_out = fl_z1 - walk_w - gut_w, fl_z1 - walk_w

    # Disjoint outer walkway strips around the tersorium U-gutter (Y = -1.08..-0.76)
    add_tj_box(bm, fl_x0, gx0_out, y_trough, Y_LATRINE, lat_in_z0, fl_z1, MAT_FLAGSTONE)
    add_tj_box(bm, gx1_out, fl_x1, y_trough, Y_LATRINE, lat_in_z0, fl_z1, MAT_FLAGSTONE)
    add_tj_box(bm, gx0_out, gx1_out, y_trough, Y_LATRINE, gz_out, fl_z1, MAT_FLAGSTONE)
    # North landing strip at bottom of steps (Z = 17.10..18.50)
    add_tj_box(bm, gx0_out, gx1_out, y_trough, Y_LATRINE, lat_in_z0, 18.50, MAT_FLAGSTONE)
    # Central stone floor inside the U-shaped tersorium gutter (Y = -1.08..-0.76)
    add_tj_box(bm, gx0_in, gx1_in, y_trough, Y_LATRINE, 18.50, gz_in, MAT_FLAGSTONE)

    # Recessed shallow tersorium hand-washing gutter bed (Y = -1.08..-0.84) + raised rim curbs (Y = -0.74 m!)
    add_tj_box(bm, gx0_out, gx0_in, y_trough, y_ters_bot, 18.50, gz_out, MAT_LEAD)
    add_tj_box(bm, gx1_in, gx1_out, y_trough, y_ters_bot, 18.50, gz_out, MAT_LEAD)
    add_tj_box(bm, gx0_in, gx1_in, y_trough, y_ters_bot, gz_in, gz_out, MAT_LEAD)
    # Crisp carved tersorium stone rim lips at exact Y = -0.74 m framing the gutter
    lip = 0.05
    add_tj_box(bm, gx0_out - lip, gx0_out, Y_LATRINE, y_ters_rim, 18.46, gz_out + lip, MAT_FRIEZE)
    add_tj_box(bm, gx1_out, gx1_out + lip, Y_LATRINE, y_ters_rim, 18.46, gz_out + lip, MAT_FRIEZE)
    add_tj_box(bm, gx0_out, gx1_out, Y_LATRINE, y_ters_rim, gz_out, gz_out + lip, MAT_FRIEZE)
    add_tj_box(bm, gx0_in, gx0_in + lip, Y_LATRINE, y_ters_rim, 18.50, gz_in, MAT_FRIEZE)
    add_tj_box(bm, gx1_in - lip, gx1_in, Y_LATRINE, y_ters_rim, 18.50, gz_in, MAT_FRIEZE)
    add_tj_box(bm, gx0_in + lip, gx1_in - lip, Y_LATRINE, y_ters_rim, gz_in - lip, gz_in, MAT_FRIEZE)

    # Authentic U-shaped Roman stone keyhole latrine benches along West, South, and East walls!
    bench_z_start = 18.25
    bench_corner_z = lat_in_z1 - trough_w  # 22.44
    _add_latrine_keyhole_bench_run(bm, "z", lat_in_x0, +1, bench_z_start, bench_corner_z, Y_LATRINE, num_seats=5)
    _add_latrine_keyhole_bench_run(bm, "z", lat_in_x1, -1, bench_z_start, bench_corner_z, Y_LATRINE, num_seats=5)
    _add_latrine_keyhole_bench_run(bm, "x", lat_in_z1, -1, lat_in_x0 + trough_w, lat_in_x1 - trough_w, Y_LATRINE, num_seats=5)
    # Solid corner capstone blocks cleanly joining West-South & South-East bench runs
    for cx0, cx1 in ((lat_in_x0, lat_in_x0 + trough_w), (lat_in_x1 - trough_w, lat_in_x1)):
        add_tj_box(bm, cx0, cx1, Y_LATRINE + 0.43, Y_LATRINE + 0.50, bench_corner_z, lat_in_z1, MAT_FRIEZE)
        add_tj_box(bm, cx0, cx1, Y_LATRINE, Y_LATRINE + 0.43, bench_corner_z, bench_corner_z + 0.10, MAT_LIMESTONE)

    # ==========================================================================
    # 4. SOUTH OUTDOOR ROMAN GYM (PALAESTRA, X = -13.7..32.0, Z = 13.6..22.5, Y = 0.00)
    # ==========================================================================
    # 4a. Golden athletic wrestling sand floor (MAT_GYM_SAND) across open exercise yard (Z = 13.6..18.3)
    add_tj_box(bm, GYM_X0, GYM_X1, Y_DATUM - 0.35, Y_DATUM, GYM_Z0, GYM_PORTICO_Z0, MAT_GYM_SAND)

    # 4b. Clean curved-edge flagstone infill aprons between the Great Bath & Lucas solid South exedrae (Z = 10.5..13.6)!
    #     Uses r = 3.55 m (tucked safely inside outer exedra masonry wall, strictly outside inner radius 3.1/3.0!)
    gb_ex_r_tuck = GB_EXEDRA_R + 0.42     # 3.52 m (strictly outside inner 3.10 m, tucked into wall!)
    luc_ex_r_tuck = LUCAS_APSE_R + 0.42   # 3.42 m (strictly outside inner 3.00 m, tucked into wall!)
    # SW corner sliver West of SW Circular Exedra (-13.7 to exedra West arc, Z = 12.8..13.6)
    _add_exedra_spandrel_apron(
        bm, GYM_X0, GB_EXEDRA_WEST_X, 12.80, GYM_Z0,
        left_circle=None, right_circle=(GB_EXEDRA_WEST_X, GB_Z1, gb_ex_r_tuck),
        y0=Y_DATUM - 0.35, y1=Y_DATUM, segs=8, mat_idx=MAT_FLAGSTONE,
    )
    # Pocket 1: Between SW Circular Exedra (-10.8) & Central Rectangular Exedra (-3.8)
    _add_exedra_spandrel_apron(
        bm, GB_EXEDRA_WEST_X, GB_EXEDRA_RECT_X0 - 0.34, GB_Z1, GYM_Z0,
        left_circle=(GB_EXEDRA_WEST_X, GB_Z1, gb_ex_r_tuck), right_circle=None,
        y0=Y_DATUM - 0.35, y1=Y_DATUM, segs=12, mat_idx=MAT_FLAGSTONE,
    )
    # Pocket 2: Between Central Rectangular Exedra (+3.8) & SE Circular Exedra (+10.8)
    _add_exedra_spandrel_apron(
        bm, GB_EXEDRA_RECT_X1 + 0.34, GB_EXEDRA_EAST_X, GB_Z1, GYM_Z0,
        left_circle=None, right_circle=(GB_EXEDRA_EAST_X, GB_Z1, gb_ex_r_tuck),
        y0=Y_DATUM - 0.35, y1=Y_DATUM, segs=12, mat_idx=MAT_FLAGSTONE,
    )
    # Pocket 3: Between Great Bath SE Circular Exedra (+10.8) & Lucas Bath South Apse (+22.35)
    _add_exedra_spandrel_apron(
        bm, GB_EXEDRA_EAST_X, LUCAS_APSE_CX, GB_Z1, GYM_Z0,
        left_circle=(GB_EXEDRA_EAST_X, GB_Z1, gb_ex_r_tuck),
        right_circle=(LUCAS_APSE_CX, GB_Z1, luc_ex_r_tuck),
        y0=Y_DATUM - 0.35, y1=Y_DATUM, segs=12, mat_idx=MAT_FLAGSTONE,
    )
    # Pocket 4a: Between Lucas Bath South Apse (+22.35) & Room D West corner (X = 27.9, Z = 10.5..13.6)
    _add_exedra_spandrel_apron(
        bm, LUCAS_APSE_CX, E_SUITE_X0, GB_Z1, GYM_Z0,
        left_circle=(LUCAS_APSE_CX, GB_Z1, luc_ex_r_tuck), right_circle=None,
        y0=Y_DATUM - 0.35, y1=Y_DATUM, segs=12, mat_idx=MAT_FLAGSTONE,
    )
    # Pocket 4b: Between Room D South wall (Z = 11.5) & Gym yard (X = 27.9..32.0, Z = 11.5..13.6)
    add_tj_box(bm, E_SUITE_X0, E_SE_X0, Y_DATUM - 0.35, Y_DATUM, E_APOD_Z1, GYM_Z0, MAT_FLAGSTONE)

    # 4c. Shaded flagstone South Portico (X = -13.7..32.0, Z = 18.3..22.5, Y = 0.00)
    add_tj_box(bm, GYM_X0, GYM_X1, Y_DATUM - 0.35, Y_DATUM, GYM_PORTICO_Z0, GYM_Z1, MAT_FLAGSTONE)
    # Paved street verge sidewalk strip cleanly bridging South Gym wall (Z = 22.5) to South Street (Z = 23.4)
    add_tj_box(bm, GYM_X0, GYM_X1, Y_DATUM - 0.35, Y_DATUM - 0.01, GYM_Z1, S_STREET_Z0, MAT_WEATHERED)

    # 4d. Authentic East-West DWARF WALL colonnade along Z = 18.3:
    #     13 fluted Bath-stone column bases & cutaway shafts along X = -11.5..+29.5!
    n_cols = 13
    col_x0, col_x1 = -11.5, 29.5
    col_xs = [col_x0 + i * (col_x1 - col_x0) / (n_cols - 1) for i in range(n_cols)]
    dwarf_h = 0.76
    col_cut_y = 2.65

    # Low stone curb edging the sand yard along the full E-W colonnade line (Z = 18.3)
    add_tj_box(bm, GYM_X0, GYM_X1, Y_DATUM - 0.12, Y_DATUM + 0.04, GYM_PORTICO_Z0 - 0.30, GYM_PORTICO_Z0 + 0.30, MAT_WEATHERED)

    # Dwarf wall segments between columns (leaving open walk-through entries at West end, East end, and central bay i=5..6!)
    for i in range(n_cols - 1):
        if i == 5:  # Central walk-through opening into South Portico
            continue
        sx0 = col_xs[i] + 0.34
        sx1 = col_xs[i + 1] - 0.34
        add_tj_box(bm, sx0, sx1, Y_DATUM - 0.30, Y_DATUM + dwarf_h - 0.06, GYM_PORTICO_Z0 - 0.22, GYM_PORTICO_Z0 + 0.22, MAT_LIMESTONE)
        add_tj_box(bm, sx0 - 0.02, sx1 + 0.02, Y_DATUM + dwarf_h - 0.06, Y_DATUM + dwarf_h,
                   GYM_PORTICO_Z0 - 0.27, GYM_PORTICO_Z0 + 0.27, MAT_FRIEZE, bevel=0.012)

    # 13 fluted Bath-stone column bases & cutaway shafts!
    for cx in col_xs:
        _add_cutaway_fluted_column(
            bm, cx, GYM_PORTICO_Z0, Y_DATUM, Y_DATUM + dwarf_h, col_cut_y,
            r_bot=0.27, r_top=0.24, flutes=16,
        )

    # 4e. Solid South Gym perimeter wall (Z = 22.5, X = -13.7..32.0, height CUT_LOW_H = 1.85 m with coping cap!)
    add_cutaway_wall(
        bm, "x", GYM_Z1, GYM_X0, GYM_X1, Y_DATUM,
        wall_h=CUT_LOW_H, thickness=0.68, openings=None, dado_h=0.65,
    )

    # ==========================================================================
    # 5. ROMAN SOUTH & EAST CONNECTING STREETS + WEST SERVICE LANE (Y = 0.00)
    # ==========================================================================

    # 5a. Roman South Street (X = -54.0..+45.0, Z = 23.4..29.0, Y = 0.00)
    #     Flagstone/cobble carriageway (Z = 24.3..28.1) + raised Roman stone sidewalks & curbs!
    add_tj_box(bm, S_STREET_X0, S_STREET_X1, Y_DATUM - 0.35, Y_DATUM, S_STREET_Z0, S_STREET_Z1, MAT_FLAGSTONE)
    # Subtle Roman stone carriageway kerbs & central drainage crown borders
    add_tj_box(bm, S_STREET_X0, S_STREET_X1, Y_DATUM, Y_DATUM + 0.06, S_STREET_Z1 - 0.90, S_STREET_Z1, MAT_WEATHERED)
    add_tj_box(bm, S_STREET_X0, S_STREET_X1, Y_DATUM, Y_DATUM + 0.32, S_STREET_Z1 - 0.34, S_STREET_Z1, MAT_WEATHERED)
    # North street sidewalk curb segments (cleanly dropped flush to 0.00 in front of West Lane, E0, E2, & East Street!)
    north_curb_runs = [
        (W_FURN_X0, e0["c0"] - 0.45),        # -50.5 .. -25.85
        (e0["c1"] + 0.45, e2["c0"] - 0.45),  # -21.75 .. +34.35
        (e2["c1"] + 0.45, E_STREET_X0),      # +38.45 .. +40.70
    ]
    for (cx0, cx1) in north_curb_runs:
        add_tj_box(bm, cx0, cx1, Y_DATUM, Y_DATUM + 0.06, S_STREET_Z0, S_STREET_Z0 + 0.85, MAT_WEATHERED)

    # 5b. West Service Lane (X = -54.0..-50.5, Z = 7.5..23.4, Y = 0.00) linking South Street -> SW Furnace S2!
    #     Cleanly split around SW Furnace exterior staircase (X = -53.20..-50.50, Z = 9.54..12.86) so steps stay 100% open!
    add_tj_box(bm, S_STREET_X0, W_FURN_X0, Y_DATUM - 0.35, Y_DATUM, W_FURN_Z0, 9.54, MAT_FLAGSTONE)
    add_tj_box(bm, S_STREET_X0, -53.20,    Y_DATUM - 0.35, Y_DATUM, 9.54, 12.86, MAT_FLAGSTONE)
    add_tj_box(bm, S_STREET_X0, W_FURN_X0, Y_DATUM - 0.35, Y_DATUM, 12.86, S_STREET_Z0, MAT_FLAGSTONE)
    # Low Roman stone outer boundary curb along the West edge of the Service Lane
    add_tj_box(bm, S_STREET_X0, S_STREET_X0 + 0.42, Y_DATUM, Y_DATUM + 0.32, W_FURN_Z0, S_STREET_Z1, MAT_WEATHERED)
    add_tj_box(bm, S_STREET_X0 + 0.42, S_STREET_X0 + 0.95, Y_DATUM, Y_DATUM + 0.05, W_FURN_Z0, S_STREET_Z0, MAT_WEATHERED)

    # 5c. Paved East Street (X = 40.7..45.0, Z = -12.2..23.4, Y = 0.00)
    ramp_z0, ramp_z1 = -18.5, -12.2
    add_tj_box(bm, E_STREET_X0, E_STREET_X1, Y_DATUM - 0.35, Y_DATUM, ramp_z1, S_STREET_Z0, MAT_FLAGSTONE)
    # Raised outer East sidewalk & low street parapet curb along X = 45.0
    add_tj_box(bm, E_STREET_X1 - 0.85, E_STREET_X1, Y_DATUM, Y_DATUM + 0.06, ramp_z1, S_STREET_Z1, MAT_WEATHERED)
    add_tj_box(bm, E_STREET_X1 - 0.34, E_STREET_X1, Y_DATUM, Y_DATUM + 0.32, ramp_z1, S_STREET_Z1, MAT_WEATHERED)

    # 5d. Smooth Stepped Ramp (X = 40.7..45.0, Z = -18.5..-12.2, Y = +0.45 -> 0.00) linking down from NE Civic Plaza!
    # Central smooth stone wheeled carriageway ramp (X = 41.55..44.15)
    _add_sloped_ramp_z(
        bm, E_STREET_X0 + 0.85, E_STREET_X1 - 0.85,
        ramp_z0, ramp_z1, Y_PLAZA_EAST, Y_DATUM, Y_DATUM - 0.35, mat_idx=MAT_FLAGSTONE,
    )
    # Flanking 4-step limestone pedestrian flights on West & East sidewalks of the stepped ramp
    add_stone_steps(
        bm, "z", start_coord=ramp_z0, end_coord=ramp_z1,
        perp0=E_STREET_X0, perp1=E_STREET_X0 + 0.85,
        y_start=Y_PLAZA_EAST, y_end=Y_DATUM, num_steps=4, mat_idx=MAT_FRIEZE,
    )
    add_stone_steps(
        bm, "z", start_coord=ramp_z0, end_coord=ramp_z1,
        perp0=E_STREET_X1 - 0.85, perp1=E_STREET_X1,
        y_start=Y_PLAZA_EAST, y_end=Y_DATUM, num_steps=4, mat_idx=MAT_FRIEZE,
    )
    # Matching sloped low East parapet curb along X = 44.66..45.0
    _add_sloped_ramp_z(
        bm, E_STREET_X1 - 0.34, E_STREET_X1,
        ramp_z0, ramp_z1, Y_PLAZA_EAST + 0.32, Y_DATUM + 0.32, Y_DATUM - 0.35, mat_idx=MAT_WEATHERED,
    )

    # ==========================================================================
    # 6. EXTERIOR GROUND TERRACE INFILL APRONS (Y = -0.45..-0.04)
    #    Eliminates every sky-showing void inside Somerset Valley cutout
    #    ([-56.2..+44.8] x [-56.2..+29.2]) while staying 100% clear of all pools,
    #    apses, sunken furnace pits (S1/S2), diagonal sluice, and North Great Drain!
    # ==========================================================================
    y_ap0, y_ap1 = -0.45, -0.04

    # 6a. Far-West & South Valley Border Skirts (closing exact cutout edges at -56.2 & +29.2)
    add_tj_box(bm, -56.40, S_STREET_X0, y_ap0, y_ap1, -24.60, 29.35, MAT_WEATHERED)
    add_tj_box(bm, -56.40, -56.00,      y_ap0, y_ap1, -56.40, -24.60, MAT_WEATHERED)
    add_tj_box(bm, S_STREET_X0, E_STREET_X1 + 0.25, y_ap0, y_ap1, S_STREET_Z1, 29.35, MAT_WEATHERED)

    # 6b. NW West Exterior Yard (South of Temple Precinct, West of Sacred Spring & West Baths)
    #     Cleanly clears Temple (-24.6), Sacred Spring (-33.7), Oblong North Bath/Boiler (-8.4),
    #     Far-West Bath (-52.0..-44.9, -4.3..6.8), Room N (-44.9..-38.0, -0.4..6.3), & SW Furnace (7.5)!
    add_tj_box(bm, S_STREET_X0, -33.70, y_ap0, y_ap1, -24.60, -8.40, MAT_WEATHERED)
    add_tj_box(bm, -33.70,      -28.10, y_ap0, y_ap1, -10.50, -8.40, MAT_WEATHERED)
    add_tj_box(bm, -31.20,      -28.10, y_ap0, y_ap1,  -8.40, -6.30, MAT_WEATHERED)
    add_tj_box(bm, S_STREET_X0, -38.00, y_ap0, y_ap1,  -8.40, -4.30, MAT_WEATHERED)
    add_tj_box(bm, -44.90,      -38.00, y_ap0, y_ap1,  -4.30, -0.40, MAT_WEATHERED)
    add_tj_box(bm, S_STREET_X0, -52.00, y_ap0, y_ap1,  -4.30,  7.50, MAT_WEATHERED)
    add_tj_box(bm, -52.00,      -44.90, y_ap0, y_ap1,   6.80,  7.50, MAT_WEATHERED)

    # 6c. SW Exterior Yard (South of SW Furnace & Caldarium P, West of Forecourt, North of South Street)
    #     Curves cleanly outside Circular Laconicum M drum (cx=-35.2, cz=13.7, r_tuck=3.45 vs inner 2.95 / outer 3.57)!
    lac_cx, lac_cz, lac_r_tuck = -35.2, 13.7, 3.45
    add_tj_box(bm, W_FURN_X0, FORE_X0, y_ap0, y_ap1, 17.25, FORE_Z1, MAT_WEATHERED)
    add_tj_box(bm, W_FURN_X0, -38.75,  y_ap0, y_ap1, 15.40, 17.25,   MAT_WEATHERED)
    add_tj_box(bm, -31.65,    FORE_X0, y_ap0, y_ap1, 10.80, 17.25,   MAT_WEATHERED)
    # Curved spandrel SW of Laconicum M (Z = 15.40..17.25)
    _add_exedra_spandrel_apron(
        bm, -38.75, lac_cx, 15.40, 17.25,
        left_circle=None, right_circle=(lac_cx, lac_cz, lac_r_tuck),
        y0=y_ap0, y1=y_ap1, segs=10, mat_idx=MAT_WEATHERED,
    )
    # Curved spandrel SE of Laconicum M (Z = 13.70..17.25)
    _add_exedra_spandrel_apron(
        bm, lac_cx, -31.65, 13.70, 17.25,
        left_circle=(lac_cx, lac_cz, lac_r_tuck), right_circle=None,
        y0=y_ap0, y1=y_ap1, segs=12, mat_idx=MAT_WEATHERED,
    )
    # Curved spandrel NE of Laconicum M (Z = 10.80..13.70, East of Laconicum arc & South of W_ATT wall Z=10.8)
    ne_lac_pts = []
    a_ne0 = -math.asin(min(1.0, (lac_cz - 10.80) / lac_r_tuck))
    for i in range(11):
        a = a_ne0 + (0.0 - a_ne0) * (i / 10.0)
        ne_lac_pts.append((lac_cx + lac_r_tuck * math.cos(a), lac_cz + lac_r_tuck * math.sin(a)))
    ne_lac_pts.append((-31.65, 13.70))
    ne_lac_pts.append((-31.65, 10.80))
    add_tj_quad_prism(bm, ne_lac_pts, y_ap0, y_ap1, MAT_WEATHERED)

    # 6d. North Service Strip between Great Bath / Lucas Bath North Exedrae (Z = -10.5) &
    #     North Great Drain South Wall (Z = -15.80), notched cleanly around open diagonal feeder!
    def _add_north_spandrel(x_left, x_right, z_n, z_s, left_circle=None, right_circle=None, segs=12):
        """Curved-edge North terrace spandrel between z_s (Great Bath N wall) & z_n (North apse crown)."""
        pts = []
        # Left edge going South -> North
        if left_circle is not None:
            cx, cz, r = left_circle
            a_s = -max(0.0, math.asin(max(-1.0, min(1.0, (cz - z_s) / r))))
            a_n = -math.asin(max(-1.0, min(1.0, (cz - z_n) / r)))
            for i in range(segs + 1):
                a = a_s + (a_n - a_s) * (i / segs)
                pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        else:
            pts.append((x_left, z_s))
            pts.append((x_left, z_n))
        # Right edge going North -> South
        if right_circle is not None:
            cx, cz, r = right_circle
            a_n = -math.pi + math.asin(max(-1.0, min(1.0, (cz - z_n) / r)))
            a_s = -math.pi + max(0.0, math.asin(max(-1.0, min(1.0, (cz - z_s) / r))))
            for i in range(segs + 1):
                a = a_n + (a_s - a_n) * (i / segs)
                pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        else:
            pts.append((x_right, z_n))
            pts.append((x_right, z_s))
        add_tj_quad_prism(bm, pts, y_ap0, y_ap1, MAT_WEATHERED)

    gb_zn = -GB_Z1  # -10.50
    z_ex_n = -13.92
    z_gd_s = -15.80

    # North service promenade flanking the open-top diagonal Great Bath NE feeder (Z = -15.80..-13.92)
    add_tj_quad_prism(
        bm,
        [(-12.30, z_gd_s), (13.52, z_gd_s), (13.00, z_ex_n), (-12.30, z_ex_n)],
        y_ap0, y_ap1, MAT_WEATHERED,
    )
    add_tj_quad_prism(
        bm,
        [(14.68, z_gd_s), (27.78, z_gd_s), (27.78, z_ex_n), (14.12, z_ex_n)],
        y_ap0, y_ap1, MAT_WEATHERED,
    )
    # North spandrel pockets cleanly hugging all 4 North circular apses + North Central Rect Alcove!
    _add_north_spandrel(-12.30, GB_EXEDRA_WEST_X, z_ex_n, -13.55,
                        left_circle=None, right_circle=(GB_EXEDRA_WEST_X, gb_zn, gb_ex_r_tuck), segs=8)
    _add_north_spandrel(GB_EXEDRA_WEST_X, GB_EXEDRA_RECT_X0 - 0.34, z_ex_n, gb_zn,
                        left_circle=(GB_EXEDRA_WEST_X, gb_zn, gb_ex_r_tuck), right_circle=None)
    _add_north_spandrel(GB_EXEDRA_RECT_X1 + 0.34, GB_EXEDRA_EAST_X, z_ex_n, gb_zn,
                        left_circle=None, right_circle=(GB_EXEDRA_EAST_X, gb_zn, gb_ex_r_tuck))
    _add_north_spandrel(GB_EXEDRA_EAST_X, LUCAS_APSE_CX, z_ex_n, gb_zn,
                        left_circle=(GB_EXEDRA_EAST_X, gb_zn, gb_ex_r_tuck),
                        right_circle=(LUCAS_APSE_CX, gb_zn, luc_ex_r_tuck))
    _add_north_spandrel(LUCAS_APSE_CX, E_SUITE_X0 - 0.12, z_ex_n, gb_zn,
                        left_circle=(LUCAS_APSE_CX, gb_zn, luc_ex_r_tuck), right_circle=None)

    # 6e. NE Corner Service Verge between North Great Drain elbow & East Street Ramp (Z = -18.5..-16.0, X = 37.3..40.7)
    add_tj_quad_prism(
        bm,
        [(36.60, -17.85), (E_STREET_X0, -17.85), (E_STREET_X0, -15.95), (37.80, -15.95)],
        y_ap0, y_ap1, MAT_WEATHERED,
    )

    return _finalize_v3_wing(bm, "AsSouthGymPalaestraV3", uv_scale=0.26)


if __name__ == "__main__":
    reset_scene()
    obj = build_south_gym()
    stats = verify_watertight_mesh(obj, "as_south_gym_palaestra")
    if stats["open_edges"] != 0 or stats["non_manifold"] != 0:
        raise RuntimeError(f"Watertightness FAILED for as_south_gym_palaestra: {stats}")
    export_objects_glb([obj], "as_south_gym_palaestra.glb")
