#!/usr/bin/env python3
"""
wings/wing_hypocaust.py — Museum-Grade 3D Builder for the Subterranean West Hypocaust,
Praefurnium Furnace Vault & Roman Great Drain Tunnels (Aquae Sulis).

Preserves 100% of blueprint.ts & bathhouse.ts coordinates, colliders & prop clearances:
  - Main West Hypocaust & Praefurnium: X[-35.2..-24.4], Z[-5.8..+5.8], SUB_Y = -4.0, H = 2.65 (ceiling -1.35)
  - 13 Real Stacked Individual Roman Bessales Brick Pilae Stacks (exact collider coords!)
  - 4 Carved Bath-Stone Column Drum Pilae (exact Aquae Sulis collider coords!)
  - Monumental Arched Bath-Stone Praefurnium Surround (X=-34.75, Z=0.0) framing interactive hypocaust_furnace.glb
  - Overhead Roman Bronze Testudo Hot-Water Boiler Tank (MAT_BRONZE) + Mendip-Lead Distribution Pipes (MAT_LEAD)
    with bronze flange couplings, pipe hangers & T-handle stopcock valves
  - Tunnel A: Great Bath SW Door (-12.8, 0, +8.8) -> Ramp X[-13.8..-21.8] -> Praefurnium SE
  - Tunnel B: East Baths South Door (+15.8, 0, +6.6) -> Ramp X[14.8..6.8] -> Vaulted Roman Great Drain (Z=+12.9)
  - Tunnel C: Caldarium North Door (-26.0, 0, -6.2) -> Ramp X[-27.0..-33.0] -> Praefurnium NW

Run standalone:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/wings/wing_hypocaust.py
"""

import math
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

import bmesh

from wings.bath_common import (
    MAT_BRONZE,
    MAT_FRIEZE,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_SINTER,
    MAT_SOOT_BRICK,
    MAT_WEATHERED,
    SUB_Y,
    add_tj_arch_bay,
    add_tj_barrel_vault_solid,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_lathe,
    add_tj_ramp_corridor,
    add_tj_vault_rib,
    export_objects_glb,
    finalize_wing,
    merge_bm,
    reset_scene,
    tj,
)


# ==============================================================================
# Subterranean Roman Engineering Builders
# ==============================================================================

def _add_bessales_brick_pila(bm, px, pz, y_floor, h_total):
    """
    Historically authentic Roman Hypocaust Brick Pila Stack:
      - Broad square pedalis base tile (0.60m x 0.60m, weathered Roman tile),
      - 8 staggered slightly irregular individual square terracotta bessales bricks
        (~0.40m x 0.195m with recessed dark mortar shadow joints between courses!),
      - Stepped corbelled bridging bipedalis capital (0.54m -> 0.68m) supporting the suspensura!
    """
    # 1. Broad square pedalis base tile (0.60m)
    add_tj_box(bm, px - 0.30, px + 0.30, y_floor, y_floor + 0.14, pz - 0.30, pz + 0.30, MAT_WEATHERED, bevel=0.010)

    # 2. Central recessed mortar core column tying the 8 bricks cleanly with deep shadow grooves
    y_stack0 = y_floor + 0.14
    y_stack1 = y_floor + h_total - 0.38  # 2.13m tall stack for 8 courses (~0.266m pitch: 0.195m brick + 0.071m mortar!)
    add_tj_box(bm, px - 0.155, px + 0.155, y_stack0, y_stack1, pz - 0.155, pz + 0.155, MAT_SOOT_BRICK)

    # 8 staggered slightly irregular individual square terracotta bessales bricks (~0.40m x 0.195m)
    n_bricks = 8
    pitch = (y_stack1 - y_stack0) / n_bricks
    seed_base = int(round((px * 37.0 + pz * 53.0) * 10.0))
    for i in range(n_bricks):
        # Deterministic organic horizontal stagger & width variation per brick course
        h_val = math.sin(seed_base * 0.73 + i * 2.17)
        h_val2 = math.cos(seed_base * 1.13 + i * 3.41)
        ox = h_val * 0.016
        oz = h_val2 * 0.016
        hw = 0.200 + (0.008 if (i % 2 == 0) else -0.006)
        by0 = y_stack0 + i * pitch + 0.032
        by1 = y_stack0 + (i + 1) * pitch - 0.032
        b_mat = MAT_SOOT_BRICK if (i % 3 != 1) else MAT_OPUS_RED
        add_tj_box(bm, px + ox - hw, px + ox + hw, by0, by1, pz + oz - hw, pz + oz + hw, b_mat)

    # 3. Stepped corbelled bridging bipedalis capital (0.54m intermediate + 0.68m wide bipedalis cap slab!)
    add_tj_box(bm, px - 0.27, px + 0.27, y_stack1, y_stack1 + 0.16, pz - 0.27, pz + 0.27, MAT_SOOT_BRICK, bevel=0.008)
    add_tj_box(bm, px - 0.34, px + 0.34, y_stack1 + 0.16, y_floor + h_total, pz - 0.34, pz + 0.34, MAT_WEATHERED, bevel=0.010)


def _add_stone_drum_pila(bm, px, pz, y_floor, h_total):
    """
    Carved Bath-Stone Column Drum Pila (historically unique to Aquae Sulis West Hypocaust!):
      - Broad weathered stone square plinth + molded Attic torus collar,
      - 4 stacked cylindrical weathered Bath-stone column drums with recessed mortar bed-joints,
      - Turned echinus necking + heavy square Bath-stone abacus cap meeting the suspensura!
    """
    # 1. Square weathered stone base plinth & turned Attic base collar
    add_tj_box(bm, px - 0.32, px + 0.32, y_floor, y_floor + 0.16, pz - 0.32, pz + 0.32, MAT_WEATHERED, bevel=0.012)
    add_tj_lathe(
        bm, px, pz,
        [
            (0.285, y_floor + 0.16),
            (0.295, y_floor + 0.21),
            (0.255, y_floor + 0.27),
            (0.238, y_floor + 0.32),
        ],
        segs=14, mat_idx=MAT_WEATHERED,
    )

    # 2. 4 Stacked Cylindrical Weathered Bath-Stone Column Drums (reused classical drums!)
    y_d0 = y_floor + 0.32
    y_d1 = y_floor + h_total - 0.32
    n_drums = 4
    drum_h = (y_d1 - y_d0) / n_drums
    # Recessed inner mortar spine between drums
    add_tj_cyl(bm, px, y_d0, y_d1, pz, 0.195, 0.195, 12, MAT_SOOT_BRICK)
    for d in range(n_drums):
        dy0 = y_d0 + d * drum_h + 0.016
        dy1 = y_d0 + (d + 1) * drum_h - 0.016
        r_b = 0.242 - d * 0.006 + (0.005 if d % 2 == 0 else -0.004)
        r_t = r_b - 0.005
        ox = math.sin(px * 13.0 + d * 2.1) * 0.008
        oz = math.cos(pz * 17.0 + d * 1.7) * 0.008
        d_mat = MAT_WEATHERED if (d % 2 == 0) else MAT_LIMESTONE
        add_tj_cyl(bm, px + ox, dy0, dy1, pz + oz, r_b, r_t, 14, d_mat)

    # 3. Carved echinus collar & wide square Bath-stone abacus capital
    add_tj_lathe(
        bm, px, pz,
        [
            (0.220, y_d1),
            (0.265, y_d1 + 0.08),
            (0.295, y_d1 + 0.13),
        ],
        segs=14, mat_idx=MAT_LIMESTONE,
    )
    add_tj_box(bm, px - 0.34, px + 0.34, y_d1 + 0.13, y_floor + h_total, pz - 0.34, pz + 0.34, MAT_WEATHERED, bevel=0.012)


def _add_horizontal_cyl(bm, p0, p1, radius, segs=12, mat_idx=MAT_LEAD):
    """Watertight capped cylinder connecting arbitrary 3D Three.js points p0 -> p1."""
    v0 = tj(*p0)
    v1 = tj(*p1)
    d = v1 - v0
    length = d.length
    if length < 1e-4:
        return
    fwd = d / length
    from mathutils import Vector
    ref = Vector((0.0, 0.0, 1.0)) if abs(fwd.z) < 0.96 else Vector((1.0, 0.0, 0.0))
    u_vec = fwd.cross(ref).normalized() * radius
    v_vec = fwd.cross(u_vec).normalized() * radius

    bm_c = bmesh.new()
    r0, r1 = [], []
    for i in range(segs):
        ang = 2.0 * math.pi * (i / segs)
        off = u_vec * math.cos(ang) + v_vec * math.sin(ang)
        r0.append(bm_c.verts.new(v0 + off))
        r1.append(bm_c.verts.new(v1 + off))
    for i in range(segs):
        ni = (i + 1) % segs
        bm_c.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    bm_c.faces.new(list(reversed(r0)))
    bm_c.faces.new(r1)
    merge_bm(bm, bm_c, mat_idx)


def _add_bronze_testudo_and_pipes(bm, y_floor, h_total):
    """
    Overhead Roman Bronze Testudo Hot-Water Boiler Tank (MAT_BRONZE) cradled on stepped
    masonry corbel brackets above the Praefurnium furnace flue + heavy Mendip-lead
    distribution pipes (MAT_LEAD) with cast-bronze stopcock flanges & pipe hangers!
    """
    # 1. Stepped Bath-stone Masonry Cradle Corbel Piers projecting from Praefurnium piers
    #    at Y = SUB_Y + 1.68..2.32 (strictly ABOVE bellows at SUB_Y+0.9 and clear of furnace barrel!)
    for sgn_z in (-1.0, 1.0):
        z_in = sgn_z * 1.04
        z_out = sgn_z * 1.46
        zlo, zhi = min(z_in, z_out), max(z_in, z_out)
        # Corbel step 1 (anchored back into surround pier X[-34.40..-33.40])
        add_tj_box(bm, -34.40, -33.35, y_floor + 1.66, y_floor + 1.88, zlo, zhi, MAT_WEATHERED)
        # Corbel step 2 reaching forward under testudo cradle (X[-34.40..-32.86])
        add_tj_box(bm, -34.40, -32.86, y_floor + 1.88, y_floor + 2.16, zlo, zhi, MAT_LIMESTONE, bevel=0.010)
        # Saddle block cradling the curved bronze boiler end-collar
        add_tj_box(bm, -33.62, -32.88, y_floor + 2.14, y_floor + 2.34, zlo, min(zhi, zlo + 0.24) if sgn_z > 0 else max(zlo, zhi - 0.24), MAT_WEATHERED)

    # 2. Overhead Cast-Bronze Testudo Hot-Water Boiler Tank (centered X=-33.24, Y=SUB_Y+2.29, Z[-1.08..+1.08])
    #    Bottom Y = SUB_Y+2.035 (cleanly clears furnace vault top SUB_Y+2.02!), Back X=-33.50 (clears chimney -33.82!)
    tx = -33.24
    ty = y_floor + 2.29
    tr = 0.255
    _add_horizontal_cyl(bm, (tx, ty, -1.06), (tx, ty, 1.06), tr, segs=18, mat_idx=MAT_BRONZE)
    # Domed bronze boiler end-caps & bolted flange rims at Z = ±1.06
    for sgn_z in (-1.0, 1.0):
        ze = sgn_z * 1.06
        _add_horizontal_cyl(bm, (tx, ty, ze - sgn_z * 0.04), (tx, ty, ze + sgn_z * 0.04), tr + 0.032, segs=18, mat_idx=MAT_BRONZE)
        _add_horizontal_cyl(bm, (tx, ty, ze + sgn_z * 0.04), (tx, ty, ze + sgn_z * 0.13), tr * 0.72, segs=14, mat_idx=MAT_BRONZE)
    # 4 Raised forged-bronze boiler reinforcement hoop bands wrapping the barrel
    for bz in (-0.76, -0.26, 0.26, 0.76):
        _add_horizontal_cyl(bm, (tx, ty, bz - 0.032), (tx, ty, bz + 0.032), tr + 0.022, segs=18, mat_idx=MAT_BRONZE)
    # Top steam-expansion dome neck rising into the suspensura ceiling slab + rear heat flue bridge to chimney
    add_tj_cyl(bm, tx, ty + tr - 0.04, y_floor + h_total + 0.02, 0.0, 0.16, 0.19, 14, MAT_BRONZE)
    add_tj_cyl(bm, tx, y_floor + h_total - 0.09, y_floor + h_total, 0.0, 0.25, 0.25, 14, MAT_BRONZE)
    _add_horizontal_cyl(bm, (-33.84, ty, 0.0), (tx - tr + 0.04, ty, 0.0), 0.14, segs=12, mat_idx=MAT_BRONZE)
    # Front riveted bronze inspection hatch boss facing East (+X) catching the roaring firelight!
    _add_horizontal_cyl(bm, (tx + tr - 0.04, ty, 0.0), (tx + tr + 0.055, ty, 0.0), 0.14, segs=12, mat_idx=MAT_BRONZE)

    # 3. Heavy Mendip-Lead Distribution Pipes (MAT_LEAD) Snaking Along Ceiling with Bronze Stopcock Flanges!
    py_pipe = y_floor + h_total - 0.17  # Y = -1.52m (cleanly hugged to ceiling beams, clear of head & lamps!)
    pr = 0.082

    def add_pipe_flange_and_hanger(fx, fz, axis="x", with_stopcock=False):
        if axis == "x":
            _add_horizontal_cyl(bm, (fx - 0.045, py_pipe, fz), (fx + 0.045, py_pipe, fz), pr + 0.038, segs=12, mat_idx=MAT_BRONZE)
        else:
            _add_horizontal_cyl(bm, (fx, py_pipe, fz - 0.045), (fx, py_pipe, fz + 0.045), pr + 0.038, segs=12, mat_idx=MAT_BRONZE)
        # Ceiling bronze hanger bracket suspending pipe from suspensura slab
        add_tj_box(bm, fx - 0.03, fx + 0.03, py_pipe + pr * 0.5, y_floor + h_total + 0.01, fz - 0.03, fz + 0.03, MAT_BRONZE)
        # Prominent rotary cast-bronze T-handle stopcock valve beneath flange!
        if with_stopcock:
            add_tj_cyl(bm, fx, py_pipe - pr - 0.16, py_pipe - pr + 0.02, fz, 0.034, 0.044, 10, MAT_BRONZE)
            add_tj_box(bm, fx - 0.15, fx + 0.15, py_pipe - pr - 0.18, py_pipe - pr - 0.13, fz - 0.025, fz + 0.025, MAT_BRONZE)

    # Branch A: North Caldarium Hot-Plunge Supply Pipe (Z = -1.16 -> -3.85, rising into caldarium_west!)
    _add_horizontal_cyl(bm, (tx, py_pipe, -1.12), (tx, py_pipe, -3.85), pr, segs=10, mat_idx=MAT_LEAD)
    _add_horizontal_cyl(bm, (tx, py_pipe, -3.85), (-32.10, py_pipe, -3.85), pr, segs=10, mat_idx=MAT_LEAD)
    add_tj_cyl(bm, -32.10, py_pipe - 0.04, y_floor + h_total + 0.04, -3.85, pr + 0.01, pr + 0.03, 10, MAT_LEAD)
    add_tj_cyl(bm, -32.10, y_floor + h_total - 0.08, y_floor + h_total + 0.01, -3.85, pr + 0.06, pr + 0.06, 10, MAT_BRONZE)
    add_pipe_flange_and_hanger(tx, -2.45, axis="z", with_stopcock=True)
    add_pipe_flange_and_hanger(-32.65, -3.85, axis="x", with_stopcock=False)

    # Branch B: South Caldarium Hot-Plunge Supply Pipe (Z = +1.12 -> +2.15 -> East to -29.6 -> South to +3.85!)
    _add_horizontal_cyl(bm, (tx, py_pipe, 1.12), (tx, py_pipe, 2.15), pr, segs=10, mat_idx=MAT_LEAD)
    _add_horizontal_cyl(bm, (tx, py_pipe, 2.15), (-29.60, py_pipe, 2.15), pr, segs=10, mat_idx=MAT_LEAD)
    _add_horizontal_cyl(bm, (-29.60, py_pipe, 2.15), (-29.60, py_pipe, 3.85), pr, segs=10, mat_idx=MAT_LEAD)
    add_tj_cyl(bm, -29.60, py_pipe - 0.04, y_floor + h_total + 0.04, 3.85, pr + 0.01, pr + 0.03, 10, MAT_LEAD)
    add_tj_cyl(bm, -29.60, y_floor + h_total - 0.08, y_floor + h_total + 0.01, 3.85, pr + 0.06, pr + 0.06, 10, MAT_BRONZE)
    add_pipe_flange_and_hanger(-31.30, 2.15, axis="x", with_stopcock=True)
    add_pipe_flange_and_hanger(-29.60, 2.95, axis="z", with_stopcock=False)

    # Branch C: Main East Thermal Distribution Line running from Boiler East face along Z=+1.05 -> East Wall (-24.45)!
    _add_horizontal_cyl(bm, (tx + 0.12, py_pipe, 0.92), (-24.42, py_pipe, 0.92), pr * 0.94, segs=10, mat_idx=MAT_LEAD)
    # Bronze wall collar plate where main lead pipe exits through East brick wall toward Circular/Great Bath!
    add_tj_box(bm, -24.52, -24.42, py_pipe - 0.16, py_pipe + 0.16, 0.76, 1.08, MAT_BRONZE)
    for fx in (-31.60, -28.60, -25.90):
        add_pipe_flange_and_hanger(fx, 0.92, axis="x", with_stopcock=(abs(fx - (-28.60)) < 0.2))


def _add_wall_relieving_arch(bm, cx, cz, axis, span_w, y_floor, h_total, wall_in_sgn):
    """Recessed blind Roman brick relieving arch + engaged brick impost piers articulating soot walls."""
    hw = span_w * 0.5
    spring_y = y_floor + h_total - hw * 0.85 - 0.18
    depth_p = 0.12
    # Flanking engaged brick impost piers
    for sgn in (-1.0, 1.0):
        u_c = sgn * (hw + 0.14)
        if axis == "x":
            z0, z1 = min(cz, cz + wall_in_sgn * depth_p), max(cz, cz + wall_in_sgn * depth_p)
            add_tj_box(bm, cx + u_c - 0.14, cx + u_c + 0.14, y_floor, spring_y, z0, z1, MAT_SOOT_BRICK)
            add_tj_box(bm, cx + u_c - 0.17, cx + u_c + 0.17, spring_y - 0.08, spring_y + 0.04, min(cz, cz + wall_in_sgn * (depth_p + 0.04)), max(cz, cz + wall_in_sgn * (depth_p + 0.04)), MAT_WEATHERED)
        else:
            x0, x1 = min(cx, cx + wall_in_sgn * depth_p), max(cx, cx + wall_in_sgn * depth_p)
            add_tj_box(bm, x0, x1, y_floor, spring_y, cz + u_c - 0.14, cz + u_c + 0.14, MAT_SOOT_BRICK)
            add_tj_box(bm, min(cx, cx + wall_in_sgn * (depth_p + 0.04)), max(cx, cx + wall_in_sgn * (depth_p + 0.04)), spring_y - 0.08, spring_y + 0.04, cz + u_c - 0.17, cz + u_c + 0.17, MAT_WEATHERED)

    # Projecting semicircular brick relieving arch ring
    arch_c = cz + wall_in_sgn * (depth_p * 0.5) if axis == "x" else cx + wall_in_sgn * (depth_p * 0.5)
    add_tj_arch_bay(
        bm,
        cx if axis == "x" else arch_c,
        arch_c if axis == "x" else cz,
        axis,
        span_clear=span_w,
        thickness=depth_p,
        spring_y=spring_y,
        top_y=y_floor + h_total,
        segs=7,
        mat_spandrel=MAT_SOOT_BRICK,
        mat_voussoir=MAT_OPUS_RED,
        with_keystone=True,
        with_archivolt=False,
        arch_depth=0.22,
    )


def _add_tunnel_portal_arch(bm, cx, cz, axis, clear_w, y_floor, h_total, thickness=0.34, mat_v=MAT_WEATHERED):
    """Arched brick & stone tunnel portal framing doorways, bends and junctions."""
    hw = clear_w * 0.5
    spring_y = y_floor + h_total - hw - 0.06
    # Low jamb pilaster trims framing the portal
    for sgn in (-1.0, 1.0):
        u_c = sgn * (hw + 0.12)
        if axis == "x":
            add_tj_box(bm, cx + u_c - 0.12, cx + u_c + 0.12, y_floor, spring_y, cz - thickness * 0.5, cz + thickness * 0.5, MAT_SOOT_BRICK)
            add_tj_box(bm, cx + u_c - 0.15, cx + u_c + 0.15, spring_y - 0.07, spring_y + 0.04, cz - thickness * 0.56, cz + thickness * 0.56, mat_v)
        else:
            add_tj_box(bm, cx - thickness * 0.5, cx + thickness * 0.5, y_floor, spring_y, cz + u_c - 0.12, cz + u_c + 0.12, MAT_SOOT_BRICK)
            add_tj_box(bm, cx - thickness * 0.56, cx + thickness * 0.56, spring_y - 0.07, spring_y + 0.04, cz + u_c - 0.15, cz + u_c + 0.15, mat_v)
    add_tj_arch_bay(
        bm, cx, cz, axis,
        span_clear=clear_w, thickness=thickness,
        spring_y=spring_y, top_y=y_floor + h_total,
        segs=7, mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=mat_v,
        with_keystone=True, with_archivolt=False, arch_depth=0.22,
    )


# ==============================================================================
# MAIN WING BUILDER: SUBTERRANEAN HYPOCAUST, PRAEFURNIUM & GREAT DRAIN
# ==============================================================================

def build_subterranean_hypocaust():
    bm = bmesh.new()
    H = 2.65  # floor SUB_Y=-4.0 -> ceiling Y = -1.35

    # ==========================================================================
    # 1. MAIN WEST HYPOCAUST & PRAEFURNIUM CHAMBER: X[-35.2..-24.4], Z[-5.8..+5.8]
    # ==========================================================================
    # Floor & heavy brick suspensura ceiling slab
    add_tj_box(bm, -35.60, -24.00, SUB_Y - 0.30, SUB_Y, -6.20, 6.20, MAT_SOOT_BRICK)
    # Subtle weathered stone ash-sweep hearth apron in front of the furnace mouth
    add_tj_box(bm, -32.75, -30.40, SUB_Y - 0.01, SUB_Y + 0.014, -1.65, 1.65, MAT_WEATHERED)
    add_tj_box(bm, -35.60, -24.00, SUB_Y + H, SUB_Y + H + 0.35, -6.20, 6.20, MAT_SOOT_BRICK)

    # Transverse brick suspensura floor-support vault beams overhead
    for rx in (-34.2, -31.8, -29.4, -27.0, -24.8):
        add_tj_box(bm, rx - 0.22, rx + 0.22, SUB_Y + H - 0.22, SUB_Y + H, -5.80, 5.80, MAT_SOOT_BRICK)

    # Outer soot-darkened Hypocaust chamber walls (preserving exact Tunnel C & Tunnel A+B openings!)
    add_tj_box(bm, -35.60, -35.15, SUB_Y, SUB_Y + H, -6.20, 6.20, MAT_SOOT_BRICK)
    add_tj_box(bm, -24.45, -24.00, SUB_Y, SUB_Y + H, -6.20, 6.20, MAT_SOOT_BRICK)
    # North wall (Z=-5.8) with Tunnel C entry at X[-34.8..-33.0]
    add_tj_box(bm, -35.50, -34.80, SUB_Y, SUB_Y + H, -6.15, -5.75, MAT_SOOT_BRICK)
    add_tj_box(bm, -33.00, -24.10, SUB_Y, SUB_Y + H, -6.15, -5.75, MAT_SOOT_BRICK)
    # South wall (Z=+5.8) with Great Drain / Tunnel A+B entry at X[-26.7..-24.9]
    add_tj_box(bm, -35.50, -26.70, SUB_Y, SUB_Y + H, 5.75, 6.15, MAT_SOOT_BRICK)
    add_tj_box(bm, -24.90, -24.10, SUB_Y, SUB_Y + H, 5.75, 6.15, MAT_SOOT_BRICK)

    # Arched brick tunnel portals framing Tunnel C (North) and Tunnel A+B (South) openings!
    _add_tunnel_portal_arch(bm, -33.90, -5.92, "x", clear_w=1.80, y_floor=SUB_Y, h_total=H, thickness=0.40, mat_v=MAT_WEATHERED)
    _add_tunnel_portal_arch(bm, -25.80,  5.92, "x", clear_w=1.80, y_floor=SUB_Y, h_total=H, thickness=0.40, mat_v=MAT_WEATHERED)

    # Brick Relieving Arches along the soot-darkened chamber walls
    _add_wall_relieving_arch(bm, -31.20, -5.75, "x", span_w=2.10, y_floor=SUB_Y, h_total=H, wall_in_sgn=+1.0)
    _add_wall_relieving_arch(bm, -27.20, -5.75, "x", span_w=2.10, y_floor=SUB_Y, h_total=H, wall_in_sgn=+1.0)
    _add_wall_relieving_arch(bm, -32.40,  5.75, "x", span_w=2.20, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)
    _add_wall_relieving_arch(bm, -28.80,  5.75, "x", span_w=2.20, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)
    _add_wall_relieving_arch(bm, -24.45, -2.60, "z", span_w=2.30, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)
    _add_wall_relieving_arch(bm, -24.45,  0.00, "z", span_w=2.30, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)
    _add_wall_relieving_arch(bm, -24.45,  2.60, "z", span_w=2.30, y_floor=SUB_Y, h_total=H, wall_in_sgn=-1.0)
    _add_wall_relieving_arch(bm, -35.15, -4.10, "z", span_w=2.00, y_floor=SUB_Y, h_total=H, wall_in_sgn=+1.0)
    _add_wall_relieving_arch(bm, -35.15,  4.10, "z", span_w=2.00, y_floor=SUB_Y, h_total=H, wall_in_sgn=+1.0)

    # 2. REAL STACKED INDIVIDUAL ROMAN BESSALES BRICK PILAE STACKS (exact bathhouse.ts collider coords!)
    brick_pilae_coords = [
        (-28.4, -4.6), (-27.0, -4.6), (-25.6, -4.6),
        (-28.4, -3.2), (-27.0, -3.2), (-25.6, -3.2),
        (-33.6,  4.6), (-32.2,  4.6), (-30.8,  4.6), (-29.4,  4.6),
        (-33.6,  3.2), (-32.2,  3.2), (-30.8,  3.2),
    ]
    for (px, pz) in brick_pilae_coords:
        _add_bessales_brick_pila(bm, px, pz, SUB_Y, H)

    # Heavy Brick Suspensura Floor Bridging Arches connecting adjacent pilae overhead!
    arch_bridges_x = [
        (-27.7, -4.6), (-26.3, -4.6), (-27.7, -3.2), (-26.3, -3.2),
        (-32.9,  4.6), (-31.5,  4.6), (-30.1,  4.6),
        (-32.9,  3.2), (-31.5,  3.2), (-30.1,  3.2),
    ]
    for (ax, az) in arch_bridges_x:
        add_tj_arch_bay(
            bm, ax, az, "x", span_clear=0.82, thickness=0.38,
            spring_y=SUB_Y + H - 0.56, top_y=SUB_Y + H,
            segs=5, mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_OPUS_RED,
            with_keystone=False, with_archivolt=False, arch_depth=0.14,
        )

    # 3. CARVED BATH-STONE COLUMN DRUM PILAE (exact Aquae Sulis collider coords!)
    stone_drum_coords = [(-25.6, -1.6), (-25.6, 1.6), (-29.4, 3.2), (-30.2, -4.6)]
    for (px, pz) in stone_drum_coords:
        _add_stone_drum_pila(bm, px, pz, SUB_Y, H)

    # 4. MONUMENTAL ARCHED BATH-STONE PRAEFURNIUM FURNACE SURROUND (X=-34.75, Z=0.0)
    #    + OVERHEAD ROMAN BRONZE TESTUDO BOILER TANK + MENDIP-LEAD DISTRIBUTION PIPES!
    for sgn_z in (-1.0, 1.0):
        z0 = sgn_z * 1.25
        z1 = sgn_z * 2.40
        zlo, zhi = min(z0, z1), max(z0, z1)
        # Stepped Bath-stone pier plinth, ashlar masonry pier shaft & carved impost capital
        add_tj_box(bm, -35.15, -34.28, SUB_Y, SUB_Y + 0.24, zlo - 0.05, zhi + 0.05, MAT_WEATHERED, bevel=0.012)
        add_tj_box(bm, -35.15, -34.35, SUB_Y + 0.24, SUB_Y + H, zlo, zhi, MAT_WEATHERED)
        # Rusticated ashlar quoin bands on front face of surround piers
        for qy in (0.45, 0.90, 1.65, 2.15):
            add_tj_box(bm, -34.36, -34.28, SUB_Y + qy, SUB_Y + qy + 0.26, zlo + 0.04, zhi - 0.04, MAT_LIMESTONE)
        # Carved impost block carrying the Praefurnium stone arch springing (Y = SUB_Y + 1.35)
        add_tj_box(bm, -35.15, -34.24, SUB_Y + 1.24, SUB_Y + 1.40, zlo - 0.06, zhi + 0.06, MAT_FRIEZE, bevel=0.010)

    add_tj_arch_bay(
        bm, -34.75, 0.0, "z", span_clear=2.50, thickness=0.80,
        spring_y=SUB_Y + 1.35, top_y=SUB_Y + H,
        segs=11, mat_spandrel=MAT_SOOT_BRICK, mat_voussoir=MAT_LIMESTONE,
        with_keystone=True, with_archivolt=True, arch_depth=0.34,
    )

    # Overhead Roman Bronze Testudo Boiler Tank & Mendip-Lead Distribution Pipes!
    _add_bronze_testudo_and_pipes(bm, SUB_Y, H)

    # ==========================================================================
    # 2. TUNNEL A: Great Bath SW Service Door (-12.8, Z=+8.8, Y=0) -> Ramp -> Praefurnium SE
    # ==========================================================================
    # Upper brick landing right behind door_staff_atrium
    add_tj_box(bm, -13.90, -11.70, -0.25, 0.0, 8.80, 11.70, MAT_WEATHERED)
    add_tj_box(bm, -13.90, -11.70, 2.70, 2.95, 8.80, 11.70, MAT_SOOT_BRICK)
    add_tj_box(bm, -14.05, -13.75, -0.25, 2.95, 8.80, 9.80, MAT_SOOT_BRICK)
    add_tj_box(bm, -11.85, -11.55, -0.25, 2.95, 8.80, 11.70, MAT_SOOT_BRICK)
    add_tj_box(bm, -13.90, -11.60, -0.25, 2.95, 11.55, 11.85, MAT_SOOT_BRICK)
    _add_tunnel_portal_arch(bm, -13.78, 10.70, "z", clear_w=1.80, y_floor=0.0, h_total=2.70, thickness=0.30)

    # Vaulted brick stair ramp descending West X[-13.8..-21.8], Z=10.7, Y=0 -> -4.0
    add_tj_ramp_corridor(bm, -13.80, -21.80, 10.70, 0.0, SUB_Y, width=1.85, height=2.65, steps=16)

    # Lower Tunnel A corridor X[-26.9..-21.6], Z=10.7 -> N-S junction corridor X[-26.9..-24.75], Z[5.7..11.9]
    add_tj_box(bm, -26.90, -21.60, SUB_Y - 0.25, SUB_Y, 9.65, 11.75, MAT_WEATHERED)
    add_tj_box(bm, -26.90, -21.60, SUB_Y + 2.65, SUB_Y + 2.95, 9.65, 11.75, MAT_SOOT_BRICK)
    add_tj_box(bm, -24.90, -21.60, SUB_Y, SUB_Y + 2.70, 9.45, 9.75, MAT_SOOT_BRICK)
    add_tj_box(bm, -24.90, -21.60, SUB_Y, SUB_Y + 2.70, 11.65, 11.95, MAT_SOOT_BRICK)
    _add_tunnel_portal_arch(bm, -21.85, 10.70, "z", clear_w=1.80, y_floor=SUB_Y, h_total=H, thickness=0.30)
    _add_tunnel_portal_arch(bm, -24.78, 10.70, "z", clear_w=1.80, y_floor=SUB_Y, h_total=H, thickness=0.30)

    # N-S Subterranean Connector (X[-26.9..-24.75], Z[5.7..13.95]) uniting Hypocaust, Tunnel A & Great Drain!
    add_tj_box(bm, -26.90, -24.75, SUB_Y - 0.25, SUB_Y, 5.70, 13.95, MAT_WEATHERED)
    add_tj_box(bm, -26.90, -24.75, SUB_Y + 2.65, SUB_Y + 2.95, 5.70, 13.95, MAT_SOOT_BRICK)
    add_tj_box(bm, -27.05, -26.75, SUB_Y, SUB_Y + 2.75, 5.70, 14.15, MAT_SOOT_BRICK)
    add_tj_box(bm, -24.90, -24.65, SUB_Y, SUB_Y + 2.70, 5.70, 9.75, MAT_SOOT_BRICK)
    for gz_rib in (7.10, 8.50, 9.65):
        add_tj_vault_rib(
            bm, "z", -25.82, gz_rib, SUB_Y + 1.68, 0.96,
            rib_w=0.28, rib_d=0.14, theta0=0.0, theta1=math.pi, segs=10,
            mat_idx=MAT_WEATHERED, stepped=False,
        )

    # ==========================================================================
    # 3. TUNNEL B & HERO ROMAN GREAT DRAIN CULVERT:
    #    East Baths South Door (+15.8, Z=+6.6) -> Ramp X[+14.8..+6.8] ->
    #    Vaulted Bath-Stone Roman Great Drain (Z=+12.9, X=-26.9..+7.0)!
    # ==========================================================================
    # Upper landing behind door_staff_tepidarium
    add_tj_box(bm, 14.70, 16.90, -0.25, 0.0, 6.60, 14.00, MAT_WEATHERED)
    add_tj_box(bm, 14.70, 16.90, 2.70, 2.95, 6.60, 14.00, MAT_SOOT_BRICK)
    add_tj_box(bm, 16.75, 17.05, -0.25, 2.95, 6.60, 14.00, MAT_SOOT_BRICK)
    add_tj_box(bm, 14.55, 14.85, -0.25, 2.95, 6.60, 11.95, MAT_SOOT_BRICK)
    add_tj_box(bm, 14.70, 17.00, -0.25, 2.95, 13.80, 14.10, MAT_SOOT_BRICK)
    _add_tunnel_portal_arch(bm, 14.82, 12.90, "z", clear_w=1.80, y_floor=0.0, h_total=2.70, thickness=0.30)

    # Vaulted brick stair ramp descending West X[14.8..6.8], Z=12.9, Y=0 -> -4.0
    add_tj_ramp_corridor(bm, 14.80, 6.80, 12.90, 0.0, SUB_Y, width=1.85, height=2.65, steps=16)

    # --- HERO ROMAN GREAT DRAIN CULVERT: X[-24.80..+6.90], Z_center=+12.90, Y=-4.0 ---
    gd_x0, gd_x1 = -24.80, 6.95
    gd_zc = 12.90

    # Stepped stone inspection walkway ledges flanking the recessed central stone drainage channel!
    # North walkway ledge (Z[11.80..12.60]) + beveled Bath-stone channel edge curb
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y - 0.36, SUB_Y, 11.80, 12.60, MAT_WEATHERED)
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y - 0.04, SUB_Y + 0.025, 12.48, 12.62, MAT_LIMESTONE)
    # South walkway ledge (Z[13.20..14.00]) + beveled Bath-stone channel edge curb
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y - 0.36, SUB_Y, 13.20, 14.00, MAT_WEATHERED)
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y - 0.04, SUB_Y + 0.025, 13.18, 13.32, MAT_LIMESTONE)
    # Recessed central stone drainage channel (Z[12.60..13.20], recessed 0.22m deep, sinter/lead-lined bed!)
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y - 0.40, SUB_Y - 0.22, 12.58, 13.22, MAT_SINTER)
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y - 0.225, SUB_Y - 0.195, 12.74, 13.06, MAT_LEAD)
    # Periodic flat Bath-stone cross-channel inspection bridging slabs every 4.0m
    for bx in range(-22, 6, 4):
        add_tj_box(bm, bx - 0.32, bx + 0.32, SUB_Y - 0.08, SUB_Y + 0.005, 12.56, 13.24, MAT_LIMESTONE)

    # Lower Bath-stone ashlar culvert side walls + projecting stone springing impost ledges (Y=SUB_Y..SUB_Y+1.72)
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y - 0.20, SUB_Y + 1.72, 11.58, 11.88, MAT_WEATHERED)
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y - 0.20, SUB_Y + 1.72, 13.92, 14.22, MAT_WEATHERED)
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y + 1.60, SUB_Y + 1.74, 11.82, 11.96, MAT_LIMESTONE)
    add_tj_box(bm, gd_x0, gd_x1, SUB_Y + 1.60, SUB_Y + 1.74, 13.84, 13.98, MAT_LIMESTONE)

    # True Curved Bath-Stone Barrel Vault enclosing the Roman Great Drain (crown Y = -1.25m, well below lawn -0.38m!)
    add_tj_barrel_vault_solid(
        bm, "x", gd_zc, gd_x0, gd_x1,
        spring_y=SUB_Y + 1.68, r_inner=1.04, thickness=0.30,
        theta0=0.0, theta1=math.pi, segs=12,
        mat_inner=MAT_WEATHERED, mat_outer=MAT_SOOT_BRICK,
    )

    # 11 Curved Bath-Stone Vaulted Arch Ribs (add_tj_vault_rib) marching rhythmically along the Roman Great Drain!
    for idx in range(11):
        gx = -24.20 + idx * 3.05
        add_tj_vault_rib(
            bm, "x", gd_zc, gx,
            spring_y=SUB_Y + 1.68, r_inner=1.04,
            rib_w=0.34, rib_d=0.14, theta0=0.0, theta1=math.pi,
            segs=10, mat_idx=MAT_LIMESTONE, stepped=True,
        )
        # Engaged stone wall buttress pilaster directly beneath each vaulted arch rib!
        add_tj_box(bm, gx - 0.16, gx + 0.16, SUB_Y, SUB_Y + 1.62, 11.84, 11.95, MAT_LIMESTONE)
        add_tj_box(bm, gx - 0.16, gx + 0.16, SUB_Y, SUB_Y + 1.62, 13.85, 13.96, MAT_LIMESTONE)

    # Arched stone & brick portals framing both ends of the Roman Great Drain (X=-24.75 & X=+6.85)
    _add_tunnel_portal_arch(bm, -24.75, gd_zc, "z", clear_w=1.88, y_floor=SUB_Y, h_total=H, thickness=0.34, mat_v=MAT_LIMESTONE)
    _add_tunnel_portal_arch(bm,   6.82, gd_zc, "z", clear_w=1.84, y_floor=SUB_Y, h_total=H, thickness=0.34, mat_v=MAT_LIMESTONE)
    # South closure wall at SW Great Drain junction (X[-26.9..-24.75], Z=13.92..14.22)
    add_tj_box(bm, -27.05, -24.75, SUB_Y - 0.20, SUB_Y + 2.85, 13.90, 14.22, MAT_SOOT_BRICK)

    # ==========================================================================
    # 4. TUNNEL C: West Caldarium North Door (-26.0, Z=-6.2, Y=0) -> Ramp -> Praefurnium NW
    # ==========================================================================
    add_tj_box(bm, -27.10, -24.90, -0.25, 0.0, -8.50, -6.20, MAT_WEATHERED)
    add_tj_box(bm, -27.10, -24.90, 2.70, 2.95, -8.50, -6.20, MAT_SOOT_BRICK)
    add_tj_box(bm, -25.05, -24.75, -0.25, 2.95, -8.50, -6.20, MAT_SOOT_BRICK)
    add_tj_box(bm, -27.25, -26.95, -0.25, 2.95, -6.60, -6.20, MAT_SOOT_BRICK)
    add_tj_box(bm, -27.10, -24.80, -0.25, 2.95, -8.65, -8.35, MAT_SOOT_BRICK)
    _add_tunnel_portal_arch(bm, -26.98, -7.50, "z", clear_w=1.80, y_floor=0.0, h_total=2.70, thickness=0.30)

    add_tj_ramp_corridor(bm, -27.00, -33.00, -7.50, 0.0, SUB_Y, width=1.85, height=2.65, steps=16)

    add_tj_box(bm, -34.90, -32.90, SUB_Y - 0.25, SUB_Y, -8.50, -5.70, MAT_WEATHERED)
    add_tj_box(bm, -34.90, -32.90, SUB_Y + 2.65, SUB_Y + 2.95, -8.50, -5.70, MAT_SOOT_BRICK)
    add_tj_box(bm, -35.05, -34.75, SUB_Y, SUB_Y + 2.70, -8.50, -5.70, MAT_SOOT_BRICK)
    add_tj_box(bm, -35.05, -32.90, SUB_Y, SUB_Y + 2.70, -8.65, -8.35, MAT_SOOT_BRICK)
    _add_tunnel_portal_arch(bm, -32.95, -7.50, "z", clear_w=1.80, y_floor=SUB_Y, h_total=H, thickness=0.30)

    return finalize_wing("BathSubterraneanHypocaust", bm)


def _audit_mesh(obj):
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj.data)
    open_edges = sum(1 for e in bm_chk.edges if len(e.link_faces) == 1)
    non_manif = sum(1 for e in bm_chk.edges if len(e.link_faces) > 2)
    bm_chk.free()
    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    print(f"[AUDIT] {obj.name:28s} | tris={tris:6d} | open_boundary_edges={open_edges} | non_manifold_edges={non_manif}")
    return tris, open_edges


if __name__ == "__main__":
    reset_scene()
    obj = build_subterranean_hypocaust()
    _audit_mesh(obj)
    export_objects_glb([obj], "bath_subterranean_hypocaust.glb")
