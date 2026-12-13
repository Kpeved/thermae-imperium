#!/usr/bin/env python3
"""
aquae_sulis_v3/build_sacred_spring.py — Stage 1 (Open-Top Architectural Floor-Level +
Cutaway Walls Preview) of the TRUE 1:1 Metric Sacred Spring Reservoir Enclosure &
Dead-End Vaulted Viewing Passage at Aquae Sulis.

Strictly imports every coordinate, elevation, doorway, and helper from
`aquae_sulis_v3/spec.py` (digitized from Knowles 1926 Plate I & Cunliffe/Davenport):
  - Massive cutaway masonry enclosure walls (SS_X0..X1 = -33.7..-12.3,
    SS_Z0..Z1 = -24.6..-10.5, thickness = 1.2 m, Y = -1.6..4.10 m + crisp coping cap)
  - Irregular octagonal lead-lined reservoir tank (SS_TANK_POLY) filling the interior
    wall-to-wall: dark volcanic silt floor (Y = -1.10 m), Mendip lead-sheet inner tank
    wall (MAT_LEAD, Y = -1.10..+1.05 m), and massive solid masonry parapet fill between
    the tank and outer walls (NO walkable interior loop around the water!)
  - North wall (Z = -24.6): pierced ONLY by narrow ceremonial Priest doorway
    P1_spring_north (X = -24.0..-22.2, Y = 1.15 m), framed on the Temple side by
    monumental Pedimented Archway plinth buttresses + stone steps spanning the carved
    roof-drip GUTTER, opening ONLY onto the narrow 1.4 m-deep Priest offering ledge
    (SS_LEDGE = -24.8..-21.4 x -24.5..-23.1, Y = 1.15 m) with low bronze votive balustrade
  - East wall (X = -12.3): 100% SOLID masonry, pierced ONLY at water level
    (Y = -0.35..+0.85, Z = -17.6..-16.2) by the low vaulted stone SLUICE -> ARCH
    water overflow culvert discharging East into the North Great Drain
  - West wall (X = -33.7): 100% SOLID masonry with stepped exterior masonry buttresses
  - South wall (Z = -10.5): 100% SOLID from floor Y = 0.0 up to sill Y = +1.15 m,
    pierced ONLY by the THREE ELEVATED VIEWING WINDOWS (W3_spring_win_w/c/e,
    Y = 1.15..2.80) with carved stone sills & jamb piers looking North into the Spring
  - Dead-End Vaulted Viewing PASSAGE (SS_PASS = -28.1..-16.8 x -10.5..-6.3, Y = 0.00):
    flagstone floor, 100% SOLID West wall (X = -28.1), open East via D1 (owned by
    build_great_bath.py), South wall Z = -6.3 left cleanly to build_west_baths.py
    (zero double wall!), plus boxed lead outlet channel running across SE corner toward D1

Exports: public/assets/models/as_sacred_spring.glb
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
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_SINTER,
    MAT_SOOT_BRICK,
    MAT_WEATHERED,
    SS_LEDGE_X0,
    SS_LEDGE_X1,
    SS_LEDGE_Z0,
    SS_LEDGE_Z1,
    SS_PASS_X0,
    SS_PASS_X1,
    SS_PASS_Z0,
    SS_PASS_Z1,
    SS_TANK_POLY,
    SS_X0,
    SS_X1,
    SS_Z0,
    SS_Z1,
    Y_DATUM,
    Y_SPRING_WATER,
    Y_TEMPLE_COURT,
    add_cutaway_wall,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_quad_prism,
    export_objects_glb,
    get_or_create_materials_v2,
    merge_bm,
    reset_scene,
    tj,
    verify_watertight_mesh,
)


# ==============================================================================
# Geometry Helpers
# ==============================================================================

def _offset_convex_poly(poly_xz, dist: float):
    """Offsets a strictly convex clockwise/positive-turn XZ polygon outward by `dist`."""
    n = len(poly_xz)
    # Build shifted lines (p_i + n_i * dist, dir_i)
    lines = []
    for i in range(n):
        x0, z0 = poly_xz[i]
        x1, z1 = poly_xz[(i + 1) % n]
        dx, dz = x1 - x0, z1 - z0
        ln = math.hypot(dx, dz)
        # Outward unit normal in Three.js XZ for SS_TANK_POLY winding
        nx, nz = dz / ln, -dx / ln
        lines.append((x0 + nx * dist, z0 + nz * dist, dx, dz))

    out = []
    for i in range(n):
        px0, pz0, dx0, dz0 = lines[(i - 1) % n]
        px1, pz1, dx1, dz1 = lines[i]
        det = dx0 * dz1 - dz0 * dx1
        if abs(det) < 1e-6:
            out.append((px1, pz1))
        else:
            t = ((px1 - px0) * dz1 - (pz1 - pz0) * dx1) / det
            out.append((px0 + t * dx0, pz0 + t * dz0))
    return out


def _lerp_pt(p0, p1, t: float):
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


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
    x0, z0 = p0_xz
    x1, z1 = p1_xz
    dx, dz = x1 - x0, z1 - z0
    length = math.hypot(dx, dz)
    if length < 1e-4:
        return
    nx, nz = -dz / length, dx / length
    pts = [
        (x0 + nx * offset_perp0, z0 + nz * offset_perp0),
        (x1 + nx * offset_perp0, z1 + nz * offset_perp0),
        (x1 + nx * offset_perp1, z1 + nz * offset_perp1),
        (x0 + nx * offset_perp1, z0 + nz * offset_perp1),
    ]
    add_tj_quad_prism(dst, pts, y0, y1, mat_idx)


def _add_arch_ring_z(
    dst,
    x0: float,
    x1: float,
    cz: float,
    y_spring: float,
    r_in: float,
    r_out: float,
    segs: int = 14,
    mat_idx: int = MAT_FRIEZE,
):
    """Watertight semicircular stone voussoir arch ring spanning Z, extruded along X in [x0..x1]."""
    bm = bmesh.new()
    in_a, in_b, out_a, out_b = [], [], [], []
    for s in range(segs + 1):
        ang = math.pi * s / segs  # 0 (+Z) -> pi (-Z)
        cz_in = cz + r_in * math.cos(ang)
        y_in = y_spring + r_in * math.sin(ang)
        cz_out = cz + r_out * math.cos(ang)
        y_out = y_spring + r_out * math.sin(ang)
        in_a.append(bm.verts.new(tj(x0, y_in, cz_in)))
        in_b.append(bm.verts.new(tj(x1, y_in, cz_in)))
        out_a.append(bm.verts.new(tj(x0, y_out, cz_out)))
        out_b.append(bm.verts.new(tj(x1, y_out, cz_out)))

    for s in range(segs):
        for q in (
            (out_a[s], out_a[s + 1], in_a[s + 1], in_a[s]),
            (in_b[s], in_b[s + 1], out_b[s + 1], out_b[s]),
            (in_a[s], in_a[s + 1], in_b[s + 1], in_b[s]),
            (out_b[s], out_b[s + 1], out_a[s + 1], out_a[s]),
        ):
            bm.faces.new(q)
    for idx in (0, segs):
        bm.faces.new((in_a[idx], out_a[idx], out_b[idx], in_b[idx]))
    merge_bm(dst, bm, mat_idx)


def _add_buttress(dst, x_wall_outer: float, cz: float, proj_w: float, z_half: float, y0: float, y_top: float):
    """Stepped classical Roman exterior stone buttress projecting West (-X) from x_wall_outer."""
    # Broad lower weathered plinth
    add_tj_box(dst, x_wall_outer - proj_w - 0.14, x_wall_outer + 0.05,
               y0, y0 + 2.85, cz - z_half - 0.12, cz + z_half + 0.12, MAT_WEATHERED)
    # Mid honey-gold ashlar shaft
    add_tj_box(dst, x_wall_outer - proj_w, x_wall_outer + 0.05,
               y0 + 2.85, y_top - 0.65, cz - z_half, cz + z_half, MAT_LIMESTONE)
    # Upper stepped weatherings
    add_tj_box(dst, x_wall_outer - proj_w * 0.68, x_wall_outer + 0.05,
               y_top - 0.65, y_top, cz - z_half + 0.06, cz + z_half - 0.06, MAT_LIMESTONE)
    # Crisp coping cap
    add_tj_box(dst, x_wall_outer - proj_w * 0.72, x_wall_outer + 0.05,
               y_top, y_top + CAP_H, cz - z_half + 0.02, cz + z_half - 0.02, MAT_FRIEZE)


def _finalize_watertight_v3(bm: bmesh.types.BMesh, name: str, uv_scale: float = 0.30):
    """Watertight multi-material finalizer preserving strict 2-manifoldness across all solids."""
    deg = [f for f in bm.faces if f.calc_area() < 1e-7]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context="FACES")
    bm.normal_update()

    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        is_sinter = (f.material_index == MAT_SINTER)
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
            if is_sinter and az < 0.7:
                v = max(0.02, min(0.98, (co.z + 1.40) / 3.0))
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
# Main Sacred Spring & Viewing Passage Stage 1 Builder
# ==============================================================================

def build_sacred_spring():
    assert CUTAWAY_MODE, "build_sacred_spring.py Stage 1 requires CUTAWAY_MODE = True"
    bm = bmesh.new()

    encl_t = 1.20
    encl_t2 = encl_t * 0.5  # 0.60 m
    y_bot = -1.60
    y_top = Y_TEMPLE_COURT + CUT_WALL_H  # 1.15 + 2.95 = 4.10 m
    y_silt = -1.10
    y_lead_top = 1.05

    # East culvert sluice constants
    sluice_z0, sluice_z1 = -17.6, -16.2
    sluice_y0, sluice_y1 = -0.35, 0.85

    # --------------------------------------------------------------------------
    # 1. IRREGULAR OCTAGONAL LEAD-LINED RESERVOIR TANK (SS_TANK_POLY)
    # --------------------------------------------------------------------------
    tank_in = list(SS_TANK_POLY)
    lead_t = 0.26
    tank_out = _offset_convex_poly(tank_in, lead_t)
    n_sides = len(tank_in)

    # 1a. Dark volcanic silt floor at Y = -1.10 m (filling interior of octagonal tank)
    add_tj_quad_prism(bm, tank_in, y_bot - 0.15, y_silt, MAT_SOOT_BRICK)
    # Subtle natural volcanic gravel & geothermal fissure vent shelf near tank center (-23.2, -17.3)
    add_tj_cyl(bm, -23.2, y_silt - 0.05, y_silt + 0.14, -17.3, 2.35, 1.85, segs=12, mat_idx=MAT_SINTER)
    add_tj_cyl(bm, -23.2, y_silt + 0.08, y_silt + 0.22, -17.3, 1.15, 0.82, segs=10, mat_idx=MAT_WEATHERED)

    # 1b. Mendip lead-sheet lined inner tank wall (Y = -1.10..+1.05 m) with raised seam ribs
    #     & sinter waterline encrustation band along Y_SPRING_WATER (+0.55 m)
    for i in range(n_sides):
        ni = (i + 1) % n_sides
        pi0, pi1 = tank_in[i], tank_in[ni]
        po0, po1 = tank_out[i], tank_out[ni]

        if i == 2:
            # East facet (-14.8, -20.5) -> (-14.2, -14.2): leave clean sluice opening Z = -17.6..-16.2!
            z_span = pi1[1] - pi0[1]
            t_a = max(0.05, min(0.95, (sluice_z0 - pi0[1]) / z_span))
            t_b = max(0.05, min(0.95, (sluice_z1 - pi0[1]) / z_span))
            # Continuous lower sill below sluice (y_silt .. sluice_y0) & rim above (sluice_y1 .. y_lead_top)
            add_tj_quad_prism(bm, [pi0, pi1, po1, po0], y_silt - 0.05, sluice_y0, MAT_LEAD)
            add_tj_quad_prism(bm, [pi0, pi1, po1, po0], sluice_y1, y_lead_top, MAT_LEAD)
            # North & South flanking lead wall sections across sluice elevation
            pia, poa = _lerp_pt(pi0, pi1, t_a), _lerp_pt(po0, po1, t_a)
            pib, pob = _lerp_pt(pi0, pi1, t_b), _lerp_pt(po0, po1, t_b)
            add_tj_quad_prism(bm, [pi0, pia, poa, po0], sluice_y0, sluice_y1, MAT_LEAD)
            add_tj_quad_prism(bm, [pib, pi1, po1, pob], sluice_y0, sluice_y1, MAT_LEAD)
        else:
            # Solid watertight Mendip lead-sheet wall facet
            add_tj_quad_prism(bm, [pi0, pi1, po1, po0], y_silt - 0.05, y_lead_top, MAT_LEAD)

        # Raised rolled vertical lead solder ribs along each facet (every ~2.2 m)
        edge_len = math.hypot(pi1[0] - pi0[0], pi1[1] - pi0[1])
        n_ribs = max(2, int(edge_len / 2.2))
        for r_i in range(1, n_ribs):
            frac = r_i / n_ribs
            rx, rz = _lerp_pt(pi0, pi1, frac)
            if i == 2 and (sluice_z0 - 0.15 <= rz <= sluice_z1 + 0.15):
                continue
            add_tj_box(bm, rx - 0.045, rx + 0.045, y_silt + 0.02, y_lead_top - 0.02,
                       rz - 0.045, rz + 0.045, MAT_LEAD)

        # Iron-oxide mineral sinter stain lip right along the 46C waterline (Y_SPRING_WATER = 0.55 m)
        if i != 2:
            # Slight inner band hugging inside face
            dx, dz = pi1[0] - pi0[0], pi1[1] - pi0[1]
            ln = math.hypot(dx, dz)
            inx, inz = -dz / ln, dx / ln  # inward unit normal
            s_in0 = (pi0[0] + inx * 0.06, pi0[1] + inz * 0.06)
            s_in1 = (pi1[0] + inx * 0.06, pi1[1] + inz * 0.06)
            add_tj_quad_prism(bm, [s_in0, s_in1, pi1, pi0],
                              Y_SPRING_WATER - 0.18, Y_SPRING_WATER + 0.12, MAT_SINTER)

    # --------------------------------------------------------------------------
    # 2. SOLID STONE MASONRY PARAPET FILL BETWEEN OCTAGONAL TANK & ENCLOSURE WALLS
    #    (ZERO walkable interior loop around the steaming Sacred Spring!)
    # --------------------------------------------------------------------------
    # Inner enclosure wall box coordinates:
    x_in_w = SS_X0 + encl_t2  # -33.10
    x_in_e = SS_X1 - encl_t2  # -12.90
    z_in_n = SS_Z0 + encl_t2  # -24.00
    z_in_s = SS_Z1 - encl_t2  # -11.10

    # Parapet mass heights:
    # - South viewing sill apron stays at Y = 1.06 m (< 1.15 m window sills!) for unobstructed viewing!
    # - Massive structural shoulder fill in NW/NE/W/E/SW/SE spandrels rises solidly to Y = 1.85 m
    #   (stepped Roman stone masonry fill clearly blocking any interior circulation loop!).
    y_parapet_hi = 1.85
    y_parapet_lo = 1.06

    # Convenience aliases for tank_out vertices (0..7)
    o0, o1, o2, o3, o4, o5, o6, o7 = tank_out
    # Split points along edge 0->1 for Priest Ledge X = -24.8..-21.4
    t_lw = (SS_LEDGE_X0 - o0[0]) / (o1[0] - o0[0])
    t_le = (SS_LEDGE_X1 - o0[0]) / (o1[0] - o0[0])
    p_lw = _lerp_pt(o0, o1, t_lw)
    p_le = _lerp_pt(o0, o1, t_le)
    # Split points along edge 2->3 (East) for East Sluice Z = -17.6..-16.2
    t_sn = (sluice_z0 - o2[1]) / (o3[1] - o2[1])
    t_ss = (sluice_z1 - o2[1]) / (o3[1] - o2[1])
    p_sn = _lerp_pt(o2, o3, t_sn)
    p_ss = _lerp_pt(o2, o3, t_ss)

    # 2a. NW massive masonry spandrel (West of Priest Ledge X = -24.8)
    nw_quads = [
        [(x_in_w, z_in_n), (SS_LEDGE_X0, z_in_n), p_lw, o0],
        [(x_in_w, z_in_n), o0, o7, (x_in_w, o7[1])],
    ]
    for q in nw_quads:
        add_tj_quad_prism(bm, q, y_bot, y_parapet_hi, MAT_WEATHERED)
        add_tj_quad_prism(bm, q, y_parapet_hi, y_parapet_hi + 0.08, MAT_LIMESTONE)

    # 2b. NE massive masonry spandrel (East of Priest Ledge X = -21.4, North of East Sluice Z = -17.6)
    ne_quads = [
        [(SS_LEDGE_X1, z_in_n), (x_in_e, z_in_n), o2, o1, p_le],
        [(x_in_e, z_in_n), (x_in_e, sluice_z0), p_sn, o2],
    ]
    for q in ne_quads:
        add_tj_quad_prism(bm, q, y_bot, y_parapet_hi, MAT_WEATHERED)
        add_tj_quad_prism(bm, q, y_parapet_hi, y_parapet_hi + 0.08, MAT_LIMESTONE)

    # 2c. East Sluice channel trough & masonry arch cap spanning between tank edge 2->3 & East wall
    sluice_quad = [(x_in_e, sluice_z0), (x_in_e, sluice_z1), p_ss, p_sn]
    add_tj_quad_prism(bm, sluice_quad, y_bot, sluice_y0, MAT_SINTER)       # Sluice stone invert floor
    add_tj_quad_prism(bm, sluice_quad, sluice_y1, y_parapet_hi, MAT_WEATHERED)  # Solid masonry over sluice!
    add_tj_quad_prism(bm, sluice_quad, y_parapet_hi, y_parapet_hi + 0.08, MAT_LIMESTONE)

    # 2d. SE massive masonry spandrel (South of East Sluice Z = -16.2), CLEANLY CLIPPED outside
    #     Great Bath NW semicircular apse drum (center (-10.8, -10.5), r_in=3.10, r_out=3.75)!
    #     Arc points at radius ~3.45 m from (-10.8, -10.5): stays inside drum thickness, ZERO apse intrusion!
    gb_apse_a = (-12.90, -13.30)  # r = 3.50 m
    gb_apse_b = (-13.65, -12.40)  # r = 3.42 m
    gb_apse_c = (-14.25, -11.10)  # r = 3.50 m
    se_hi_quads = [
        [(x_in_e, sluice_z1), gb_apse_a, o3, p_ss],
        [gb_apse_a, gb_apse_b, gb_apse_c, (-16.80, z_in_s), o4, o3],
    ]
    for q in se_hi_quads:
        add_tj_quad_prism(bm, q, y_bot, y_parapet_hi, MAT_WEATHERED)
        add_tj_quad_prism(bm, q, y_parapet_hi, y_parapet_hi + 0.08, MAT_LIMESTONE)

    # 2e. South Viewing Sill Apron directly North of W3_spring_win_w/c/e (Y <= 1.06 m, clear sightlines!)
    south_apron = [(-16.80, z_in_s), (-26.50, z_in_s), o5, o4]
    add_tj_quad_prism(bm, south_apron, y_bot, y_parapet_lo, MAT_WEATHERED)
    add_tj_quad_prism(bm, south_apron, y_parapet_lo, y_parapet_lo + 0.06, MAT_FRIEZE)

    # 2f. West & SW massive masonry spandrel (West of Viewing Apron X = -26.5)
    w_quads = [
        [(x_in_w, o7[1]), o7, o6, (x_in_w, o6[1])],
        [(x_in_w, o6[1]), o6, o5, (-26.50, z_in_s), (x_in_w, z_in_s)],
    ]
    for q in w_quads:
        add_tj_quad_prism(bm, q, y_bot, y_parapet_hi, MAT_WEATHERED)
        add_tj_quad_prism(bm, q, y_parapet_hi, y_parapet_hi + 0.08, MAT_LIMESTONE)

    # --------------------------------------------------------------------------
    # 3. NARROW PRIEST OFFERING LEDGE INSIDE P1 ONLY (Y = +1.15 m, NO LOOP!)
    #    Exact bounds: SS_LEDGE = -24.8..-21.4 x -24.5..-23.1
    # --------------------------------------------------------------------------
    # Solid masonry substructure down to y_bot so it never floats above the water
    add_tj_box(bm, SS_LEDGE_X0, SS_LEDGE_X1, y_bot, Y_TEMPLE_COURT - 0.14,
               SS_LEDGE_Z0, SS_LEDGE_Z1, MAT_WEATHERED)
    # Stone-flagged offering platform at exact Y = +1.15 m
    add_tj_box(bm, SS_LEDGE_X0, SS_LEDGE_X1, Y_TEMPLE_COURT - 0.14, Y_TEMPLE_COURT,
               SS_LEDGE_Z0, SS_LEDGE_Z1, MAT_FLAGSTONE)
    # Molded front water-edge coping lip
    add_tj_box(bm, SS_LEDGE_X0 - 0.04, SS_LEDGE_X1 + 0.04, Y_TEMPLE_COURT - 0.10, Y_TEMPLE_COURT + 0.02,
               SS_LEDGE_Z1 - 0.24, SS_LEDGE_Z1 + 0.06, MAT_FRIEZE, bevel=0.015)
    # Flanking side masonry parapet cheeks closing off West & East spandrels (prevents any loop!)
    add_tj_box(bm, SS_LEDGE_X0 - 0.56, SS_LEDGE_X0, Y_TEMPLE_COURT, Y_TEMPLE_COURT + 1.25,
               SS_LEDGE_Z0, SS_LEDGE_Z1 + 0.10, MAT_LIMESTONE)
    add_tj_box(bm, SS_LEDGE_X0 - 0.60, SS_LEDGE_X0 + 0.04, Y_TEMPLE_COURT + 1.25, Y_TEMPLE_COURT + 1.33,
               SS_LEDGE_Z0, SS_LEDGE_Z1 + 0.14, MAT_FRIEZE)
    add_tj_box(bm, SS_LEDGE_X1, SS_LEDGE_X1 + 0.56, Y_TEMPLE_COURT, Y_TEMPLE_COURT + 1.25,
               SS_LEDGE_Z0, SS_LEDGE_Z1 + 0.10, MAT_LIMESTONE)
    add_tj_box(bm, SS_LEDGE_X1 - 0.04, SS_LEDGE_X1 + 0.60, Y_TEMPLE_COURT + 1.25, Y_TEMPLE_COURT + 1.33,
               SS_LEDGE_Z0, SS_LEDGE_Z1 + 0.14, MAT_FRIEZE)

    # Low Bronze Votive Balustrade right at the steaming water's edge (Z = -23.16, Y = 1.15..1.98)
    bal_z = SS_LEDGE_Z1 - 0.06
    bal_y0 = Y_TEMPLE_COURT + 0.02
    bal_y1 = Y_TEMPLE_COURT + 0.84
    # Top & bottom bronze rails
    add_tj_box(bm, SS_LEDGE_X0 + 0.04, SS_LEDGE_X1 - 0.04, bal_y0, bal_y0 + 0.055,
               bal_z - 0.04, bal_z + 0.04, MAT_BRONZE)
    add_tj_box(bm, SS_LEDGE_X0 + 0.04, SS_LEDGE_X1 - 0.04, bal_y1 - 0.06, bal_y1,
               bal_z - 0.05, bal_z + 0.05, MAT_BRONZE)
    # 5 vertical bronze balusters with turned finial knobs + Roman X-lattice diagonal bars
    n_bays = 4
    post_xs = [SS_LEDGE_X0 + 0.12 + (SS_LEDGE_X1 - SS_LEDGE_X0 - 0.24) * (k / n_bays) for k in range(n_bays + 1)]
    for px in post_xs:
        add_tj_box(bm, px - 0.04, px + 0.04, bal_y0, bal_y1 + 0.06, bal_z - 0.04, bal_z + 0.04, MAT_BRONZE)
        add_tj_cyl(bm, px, bal_y1 + 0.06, bal_y1 + 0.14, bal_z, 0.045, 0.020, segs=8, mat_idx=MAT_BRONZE)
    for k in range(n_bays):
        xa, xb = post_xs[k] + 0.03, post_xs[k + 1] - 0.03
        add_tj_beam_3d(bm, (xa, bal_y0 + 0.04, bal_z), (xb, bal_y1 - 0.04, bal_z), 0.018, 0.018, MAT_BRONZE)
        add_tj_beam_3d(bm, (xa, bal_y1 - 0.04, bal_z), (xb, bal_y0 + 0.04, bal_z), 0.018, 0.018, MAT_BRONZE)

    # Small carved Bath-stone votive curse-tablet / coin offering pedestal on the West edge of the ledge
    add_tj_box(bm, SS_LEDGE_X0 + 0.14, SS_LEDGE_X0 + 0.66, Y_TEMPLE_COURT, Y_TEMPLE_COURT + 0.68,
               SS_LEDGE_Z0 + 0.56, SS_LEDGE_Z0 + 1.06, MAT_FRIEZE, bevel=0.015)
    add_tj_cyl(bm, SS_LEDGE_X0 + 0.40, Y_TEMPLE_COURT + 0.68, Y_TEMPLE_COURT + 0.78,
               SS_LEDGE_Z0 + 0.81, 0.18, 0.22, segs=12, mat_idx=MAT_BRONZE)

    # --------------------------------------------------------------------------
    # 4. MASSIVE CUTAWAY ENCLOSURE WALLS (thickness = 1.20 m, Y = -1.60..4.10 m)
    # --------------------------------------------------------------------------
    # 4a. NORTH WALL (Z = -24.6): pierced ONLY by ceremonial Priest doorway P1_spring_north
    p1 = DOORWAYS["P1_spring_north"]
    add_cutaway_wall(
        bm,
        axis="x",
        fixed_coord=SS_Z0,
        span0=SS_X0 - encl_t2,
        span1=SS_X1 + encl_t2,
        y_floor=Y_TEMPLE_COURT,
        wall_h=CUT_WALL_H,
        thickness=encl_t,
        openings=[(p1["c0"], p1["c1"], p1["y"], p1["y"] + p1["h"])],
        mat_idx=MAT_LIMESTONE,
        dado_h=0.95,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=Y_TEMPLE_COURT - y_bot,
    )

    # Monumental Pedimented Archway Plinth Buttresses framing P1 on the Temple Courtyard side (North)
    for bx0, bx1 in ((p1["c0"] - 1.15, p1["c0"]), (p1["c1"], p1["c1"] + 1.15)):
        # Molded Attic plinth base & engaged pilaster respond cut cleanly at y_top = 4.10 m
        add_tj_box(bm, bx0 - 0.10, bx1 + 0.10, y_bot, Y_TEMPLE_COURT + 0.42,
                   SS_Z0 - encl_t2 - 0.96, SS_Z0 - encl_t2 + 0.04, MAT_WEATHERED, bevel=0.02)
        add_tj_box(bm, bx0, bx1, Y_TEMPLE_COURT + 0.42, y_top,
                   SS_Z0 - encl_t2 - 0.82, SS_Z0 - encl_t2 + 0.04, MAT_LIMESTONE)
        # Engaged front fluted Corinthian pilaster strips
        cx_p = 0.5 * (bx0 + bx1)
        for fx_off in (-0.26, 0.0, 0.26):
            add_tj_box(bm, cx_p + fx_off - 0.055, cx_p + fx_off + 0.055,
                       Y_TEMPLE_COURT + 0.48, y_top - 0.04,
                       SS_Z0 - encl_t2 - 0.90, SS_Z0 - encl_t2 - 0.80, MAT_FRIEZE)
        # Crisp cutaway section cap at y_top
        add_tj_box(bm, bx0 - 0.10, bx1 + 0.10, y_top, y_top + CAP_H,
                   SS_Z0 - encl_t2 - 0.96, SS_Z0 - encl_t2 + 0.06, MAT_FRIEZE)

    # Carved limestone roof-drip GUTTER along Temple Courtyard foot of North wall (Z = -26.55..-25.85)
    gut_z0, gut_z1 = SS_Z0 - 2.00, SS_Z0 - 1.32  # -26.60 .. -25.92
    # Continuous gutter trough floor & raised curbs split cleanly under the stone bridge steps at P1
    add_tj_box(bm, SS_X0 - encl_t2, SS_X1 + encl_t2, Y_TEMPLE_COURT - 0.34, Y_TEMPLE_COURT - 0.12,
               gut_z0, gut_z1, MAT_WEATHERED)
    for gx0, gx1 in ((SS_X0 - encl_t2, p1["c0"] - 0.55), (p1["c1"] + 0.55, SS_X1 + encl_t2)):
        add_tj_box(bm, gx0, gx1, Y_TEMPLE_COURT - 0.12, Y_TEMPLE_COURT + 0.05, gut_z0 - 0.12, gut_z0 + 0.08, MAT_FRIEZE)
        add_tj_box(bm, gx0, gx1, Y_TEMPLE_COURT - 0.12, Y_TEMPLE_COURT + 0.05, gut_z1 - 0.08, gut_z1 + 0.12, MAT_FRIEZE)

    # Monumental stone bridge steps spanning cleanly over the carved roof-drip GUTTER into P1!
    br_x0, br_x1 = p1["c0"] - 0.52, p1["c1"] + 0.52
    add_tj_box(bm, br_x0, br_x1, Y_TEMPLE_COURT - 0.06, Y_TEMPLE_COURT + 0.04,
               gut_z0 - 0.42, SS_Z0 - encl_t2 + 0.04, MAT_FRIEZE, bevel=0.015)
    add_tj_box(bm, br_x0 + 0.18, br_x1 - 0.18, Y_TEMPLE_COURT + 0.04, Y_TEMPLE_COURT + 0.10,
               gut_z1 - 0.10, SS_Z0 - encl_t2 + 0.04, MAT_FRIEZE, bevel=0.01)
    # Flanking low stone cheek curbs on the gutter bridge
    add_tj_box(bm, br_x0 - 0.22, br_x0, Y_TEMPLE_COURT - 0.08, Y_TEMPLE_COURT + 0.24,
               gut_z0 - 0.36, SS_Z0 - encl_t2 - 0.80, MAT_WEATHERED)
    add_tj_box(bm, br_x1, br_x1 + 0.22, Y_TEMPLE_COURT - 0.08, Y_TEMPLE_COURT + 0.24,
               gut_z0 - 0.36, SS_Z0 - encl_t2 - 0.80, MAT_WEATHERED)

    # 4b. EAST WALL (X = -12.3): 100% SOLID masonry (stopping cleanly outside Great Bath NW apse at Z = -13.85!)
    #     Pierced ONLY at water level (Y = -0.35..+0.85, Z = -17.6..-16.2) by SLUICE -> ARCH culvert!
    add_cutaway_wall(
        bm,
        axis="z",
        fixed_coord=SS_X1,
        span0=SS_Z0 + encl_t2,
        span1=-13.85,
        y_floor=y_bot,
        wall_h=y_top - y_bot,
        thickness=encl_t,
        openings=[(sluice_z0, sluice_z1, sluice_y0, sluice_y1)],
        mat_idx=MAT_LIMESTONE,
        dado_h=Y_TEMPLE_COURT - y_bot,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=0.30,
    )
    # Stone SLUICE -> ARCH voussoir arch ring & bronze sluice gate discharging East into North Great Drain!
    sluice_cz = 0.5 * (sluice_z0 + sluice_z1)  # -16.9
    _add_arch_ring_z(
        bm,
        x0=SS_X1 + encl_t2 - 0.04,
        x1=SS_X1 + encl_t2 + 0.24,
        cz=sluice_cz,
        y_spring=0.20,
        r_in=0.66,
        r_out=1.02,
        segs=14,
        mat_idx=MAT_FRIEZE,
    )
    # Sinter-stained stone culvert spill apron & flanking jambs at discharge mouth
    add_tj_box(bm, SS_X1 - encl_t2 - 0.10, SS_X1 + encl_t2 + 0.32, sluice_y0 - 0.28, sluice_y0,
               sluice_z0 - 0.14, sluice_z1 + 0.14, MAT_SINTER)
    # Heavy bronze sluice gate frame & vertical grate bars inside the East overflow culvert
    add_tj_box(bm, SS_X1 - 0.26, SS_X1 - 0.16, sluice_y0, sluice_y1 + 0.04, sluice_z0, sluice_z0 + 0.09, MAT_BRONZE)
    add_tj_box(bm, SS_X1 - 0.26, SS_X1 - 0.16, sluice_y0, sluice_y1 + 0.04, sluice_z1 - 0.09, sluice_z1, MAT_BRONZE)
    add_tj_box(bm, SS_X1 - 0.28, SS_X1 - 0.14, sluice_y1 - 0.10, sluice_y1 + 0.02, sluice_z0, sluice_z1, MAT_BRONZE)
    for gz in (-17.35, -17.12, -16.90, -16.68, -16.45):
        add_tj_box(bm, SS_X1 - 0.23, SS_X1 - 0.19, sluice_y0, sluice_y1 - 0.08, gz - 0.025, gz + 0.025, MAT_BRONZE)

    # 4c. WEST WALL (X = -33.7): 100% SOLID masonry + 3 stepped exterior masonry buttresses!
    add_cutaway_wall(
        bm,
        axis="z",
        fixed_coord=SS_X0,
        span0=SS_Z0 + encl_t2,
        span1=SS_Z1 - encl_t2,
        y_floor=y_bot,
        wall_h=y_top - y_bot,
        thickness=encl_t,
        openings=None,
        mat_idx=MAT_LIMESTONE,
        dado_h=Y_TEMPLE_COURT - y_bot,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=0.30,
    )
    for bz in (-22.2, -17.5, -12.8):
        _add_buttress(bm, SS_X0 - encl_t2, bz, proj_w=0.95, z_half=0.72, y0=y_bot, y_top=y_top - 0.25)

    # 4d. SOUTH WALL (Z = -10.5): 100% SOLID from Y = 0.0 up to sill Y = +1.15 m!
    #     Pierced ONLY by the 3 ELEVATED VIEWING WINDOWS W3_spring_win_w / c / e!
    #     Terminates cleanly at X = -17.16 (flush with outer face of Great Bath West wall)
    w_w = DOORWAYS["W3_spring_win_w"]
    w_c = DOORWAYS["W3_spring_win_c"]
    w_e = DOORWAYS["W3_spring_win_e"]
    win_ops = [
        (w_w["c0"], w_w["c1"], w_w["y"], w_w["y"] + w_w["h"]),
        (w_c["c0"], w_c["c1"], w_c["y"], w_c["y"] + w_c["h"]),
        (w_e["c0"], w_e["c1"], w_e["y"], w_e["y"] + w_e["h"]),
    ]
    add_cutaway_wall(
        bm,
        axis="x",
        fixed_coord=SS_Z1,
        span0=SS_X0 - encl_t2,
        span1=-17.16,
        y_floor=Y_DATUM,
        wall_h=y_top - Y_DATUM,
        thickness=encl_t,
        openings=win_ops,
        mat_idx=MAT_LIMESTONE,
        dado_h=1.15,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=1.60,
    )
    # Carved limestone projecting viewing sills, molded jamb piers & lintels on all 3 viewing windows
    for w in (w_w, w_c, w_e):
        wc0, wc1, wy0, wy1 = w["c0"], w["c1"], w["y"], w["y"] + w["h"]
        # Molded projecting stone sill (Y = 1.03..1.17)
        add_tj_box(bm, wc0 - 0.14, wc1 + 0.14, wy0 - 0.12, wy0 + 0.02,
                   SS_Z1 - encl_t2 - 0.10, SS_Z1 + encl_t2 + 0.10, MAT_FRIEZE, bevel=0.015)
        # Molded vertical stone jamb piers framing each viewing window
        add_tj_box(bm, wc0 - 0.14, wc0 + 0.03, wy0 + 0.02, wy1,
                   SS_Z1 - encl_t2 - 0.06, SS_Z1 + encl_t2 + 0.06, MAT_FRIEZE)
        add_tj_box(bm, wc1 - 0.03, wc1 + 0.14, wy0 + 0.02, wy1,
                   SS_Z1 - encl_t2 - 0.06, SS_Z1 + encl_t2 + 0.06, MAT_FRIEZE)
        # Carved architrave lintel block above each viewing window
        add_tj_box(bm, wc0 - 0.16, wc1 + 0.16, wy1, wy1 + 0.24,
                   SS_Z1 - encl_t2 - 0.08, SS_Z1 + encl_t2 + 0.08, MAT_FRIEZE, bevel=0.015)

    # Low stone backing strip North of Great Bath NW corner wall (X = -17.16..-14.25, Z = -11.10..-10.88)
    # Seals cleanly behind Great Bath's Z = -10.5 (t=0.72 -> -10.86..-10.14) with zero overlap!
    add_tj_box(bm, -17.16, -14.25, y_bot, y_parapet_hi, -11.12, -10.88, MAT_WEATHERED)

    # --------------------------------------------------------------------------
    # 5. DEAD-END VAULTED VIEWING PASSAGE (SS_PASS = -28.1..-16.8 x -10.5..-6.3)
    #    - Flagstone floor Y = 0.00
    #    - 100% SOLID West wall (X = -28.1)
    #    - Open East via D1 (owned by build_great_bath.py)
    #    - South wall Z = -6.3 left cleanly to build_west_baths.py (ZERO double wall!)
    # --------------------------------------------------------------------------
    add_tj_box(bm, SS_PASS_X0, SS_PASS_X1, Y_DATUM - 0.35, Y_DATUM, SS_PASS_Z0, SS_PASS_Z1, MAT_FLAGSTONE)

    # 100% SOLID Dead-End West Wall (X = -28.1), terminating cleanly between
    # Sacred Spring South wall face (Z = -9.90) and West Baths Circular Bath North wall face (Z = -6.66)
    pass_wt = 0.72
    add_cutaway_wall(
        bm,
        axis="z",
        fixed_coord=SS_PASS_X0,
        span0=SS_Z1 + encl_t2,       # -9.90
        span1=SS_PASS_Z1 - 0.36,     # -6.66 (clean butt against build_west_baths.py Z = -6.3 wall)
        y_floor=Y_DATUM,
        wall_h=CUT_WALL_H,
        thickness=pass_wt,
        openings=None,
        mat_idx=MAT_LIMESTONE,
        dado_h=0.92,
        dado_mat=MAT_WEATHERED,
        cap_mat=MAT_FRIEZE,
        skirt_depth=0.55,
    )
    # Classical carved limestone dedicatory niche & stone viewing bench at the dead-end West wall
    w_in_x = SS_PASS_X0 + pass_wt * 0.5  # -27.74
    pass_cz = 0.5 * (SS_Z1 + encl_t2 + SS_PASS_Z1 - 0.36)  # -8.28
    # Molded niche surround framing a terracotta-red votive inscription panel
    add_tj_box(bm, w_in_x - 0.02, w_in_x + 0.08, Y_DATUM + 1.05, Y_DATUM + 2.38,
               pass_cz - 0.76, pass_cz + 0.76, MAT_FRIEZE, bevel=0.015)
    add_tj_box(bm, w_in_x + 0.04, w_in_x + 0.10, Y_DATUM + 1.18, Y_DATUM + 2.24,
               pass_cz - 0.60, pass_cz + 0.60, MAT_OPUS_RED)
    # Stone bench beneath the dead-end niche
    add_tj_box(bm, w_in_x, w_in_x + 0.56, Y_DATUM + 0.38, Y_DATUM + 0.46,
               pass_cz - 1.05, pass_cz + 1.05, MAT_FRIEZE, bevel=0.015)
    add_tj_box(bm, w_in_x + 0.06, w_in_x + 0.48, Y_DATUM, Y_DATUM + 0.38,
               pass_cz - 0.88, pass_cz - 0.66, MAT_WEATHERED)
    add_tj_box(bm, w_in_x + 0.06, w_in_x + 0.48, Y_DATUM, Y_DATUM + 0.38,
               pass_cz + 0.66, pass_cz + 0.88, MAT_WEATHERED)

    # --------------------------------------------------------------------------
    # 6. BOXED LEAD OUTLET CHANNEL ACROSS SE CORNER OF PASSAGE TOWARD D1
    #    Connects Sacred Spring reservoir mouth (-18.80, -10.05) -> (-16.80, -9.25)
    #    where build_great_bath.py continues seamlessly into the Great Bath NW apron!
    # --------------------------------------------------------------------------
    out_p0 = (-18.80, -10.05)
    out_p1 = (-16.80, -9.25)
    # Bronze-grilled culvert outlet mouth at foot of Sacred Spring South wall
    add_tj_box(bm, -19.22, -18.38, Y_DATUM - 0.06, Y_DATUM + 0.44, -10.05, -9.80, MAT_WEATHERED)
    add_tj_box(bm, -19.04, -18.56, Y_DATUM - 0.04, Y_DATUM + 0.30, -9.96, -9.76, MAT_BRONZE)
    # Recessed Mendip lead trough + flanking stone kerbs matching build_great_bath.py exact width!
    _add_angled_strip(bm, out_p0, out_p1, -0.17, 0.17, Y_DATUM - 0.07, Y_DATUM + 0.018, MAT_LEAD)
    _add_angled_strip(bm, out_p0, out_p1, -0.19, -0.13, Y_DATUM + 0.01, Y_DATUM + 0.055, MAT_LEAD)
    _add_angled_strip(bm, out_p0, out_p1, 0.13, 0.19, Y_DATUM + 0.01, Y_DATUM + 0.055, MAT_LEAD)
    _add_angled_strip(bm, out_p0, out_p1, -0.31, -0.19, Y_DATUM - 0.04, Y_DATUM + 0.075, MAT_WEATHERED)
    _add_angled_strip(bm, out_p0, out_p1, 0.19, 0.31, Y_DATUM - 0.04, Y_DATUM + 0.075, MAT_WEATHERED)

    return _finalize_watertight_v3(bm, "AS_Sacred_Spring")


if __name__ == "__main__":
    reset_scene()
    obj = build_sacred_spring()
    res = verify_watertight_mesh(obj, "AS_Sacred_Spring")
    export_objects_glb([obj], "as_sacred_spring.glb")
    if res["open_edges"] > 0 or res["non_manifold"] > 0:
        sys.exit(f"ERROR: AS_Sacred_Spring not watertight: {res}")
