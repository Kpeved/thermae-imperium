#!/usr/bin/env python3
"""
aquae_sulis_v2/build_south_gym.py — Museum-Grade 1:1 4th-Century AD Blender 4.0 Builder
for the South Outdoor Roman Gym (Palaestra), South Vestibule, SW Paved Forecourt,
and Flushed Roman Latrines at Aquae Sulis (Bath).

Directly matches:
  - aquae_sulis_v2/spec.py (Single Source of Truth coordinates & DOORWAYS)
  - src/world/blueprint.ts (walkable zones & doorways)
  - Roman Baths Museum 4th-Century Architectural Scale Model (ref_model_south_gym.png)
  - W.H. Knowles (1923/1926) Plate I General Plan (ref_plan_knowles_1926.png)

Exports:
  /home/antigravity/Kpeved/thermae-imperium/public/assets/models/as_south_gym_palaestra.glb

Run standalone:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/aquae_sulis_v2/build_south_gym.py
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

from aquae_sulis_v2.spec import (
    DOORWAYS,
    FORECOURT_X0,
    FORECOURT_X1,
    FORECOURT_Z0,
    FORECOURT_Z1,
    GYM_PORTICO_Z0,
    GYM_X0,
    GYM_X1,
    GYM_Z0,
    GYM_Z1,
    LATRINE_X0,
    LATRINE_X1,
    LATRINE_Z0,
    LATRINE_Z1,
    MAT_BRONZE,
    MAT_FLAGSTONE,
    MAT_FRIEZE,
    MAT_GOLD,
    MAT_GYM_SAND,
    MAT_LEAD,
    MAT_LIMESTONE,
    MAT_OPUS_RED,
    MAT_ROOF_TILE,
    MAT_SINTER,
    MAT_VAULT,
    MAT_VAULT_PLASTER,
    MAT_WEATHERED,
    MAT_WOOD,
    VEST_X0,
    VEST_X1,
    VEST_Z0,
    VEST_Z1,
    add_tj_arch_bay,
    add_tj_beam_3d,
    add_tj_box,
    add_tj_cyl,
    add_tj_diocletian_end_gable,
    add_tj_exposed_barrel_vault,
    add_tj_fluted_column,
    add_tj_lathe,
    add_tj_molded_cornice,
    add_tj_quad_prism,
    add_tj_tiled_roof_slope,
    add_tj_wall_niche,
    add_tj_wall_with_openings,
    export_objects_glb,
    finalize_wing_v2,
    merge_bm,
    reset_scene,
    tj,
)


# ==============================================================================
# Sculptural Roman Palaestra & Latrine Furniture / Prop Builders
# ==============================================================================

def _add_sphere(bm, cx, cy, cz, r, segs=10, rings=7, mat_idx=MAT_OPUS_RED):
    """Watertight UV sphere centered at Three.js (cx, cy, cz)."""
    src = bmesh.new()
    bmesh.ops.create_uvsphere(src, u_segments=segs, v_segments=rings, radius=r)
    bmesh.ops.translate(src, vec=tj(cx, cy, cz), verts=list(src.verts))
    merge_bm(bm, src, mat_idx)


def _add_roman_stone_bench(bm, cx, cz, length=2.8, depth=0.58, axis="x", y0=0.0):
    """
    Classical Roman carved Bath-stone spectator bench:
      - Molded overhanging stone seat slab with subtle bevel,
      - Carved lion-paw / volute stepped trestle supports,
      - Connecting stone stretcher plinth.
    """
    seat_y0 = y0 + 0.43
    seat_y1 = y0 + 0.52
    hl = length * 0.5
    hd = depth * 0.5

    if axis == "x":
        # Overhanging beveled seat slab + subtle under-molding fillet
        add_tj_box(bm, cx - hl, cx + hl, seat_y0, seat_y1, cz - hd, cz + hd, MAT_LIMESTONE, bevel=0.015)
        add_tj_box(bm, cx - hl + 0.06, cx + hl - 0.06, seat_y0 - 0.05, seat_y0, cz - hd + 0.05, cz + hd - 0.05, MAT_FRIEZE)
        # Carved stepped stone leg supports (2 or 3 depending on length)
        leg_xs = [cx - hl + 0.34, cx + hl - 0.34] if length < 3.4 else [cx - hl + 0.32, cx, cx + hl - 0.32]
        for lx in leg_xs:
            # Lion-paw plinth foot
            add_tj_box(bm, lx - 0.14, lx + 0.14, y0, y0 + 0.11, cz - hd + 0.03, cz + hd - 0.03, MAT_WEATHERED, bevel=0.01)
            # Fluted/molded upright leg block
            add_tj_box(bm, lx - 0.10, lx + 0.10, y0 + 0.11, seat_y0 - 0.09, cz - hd + 0.08, cz + hd - 0.08, MAT_LIMESTONE)
            # Scroll volute capital pad under seat
            add_tj_box(bm, lx - 0.13, lx + 0.13, seat_y0 - 0.09, seat_y0 - 0.04, cz - hd + 0.04, cz + hd - 0.04, MAT_FRIEZE)
        # Low longitudinal stone stretcher tie-rail
        add_tj_box(bm, leg_xs[0] + 0.10, leg_xs[-1] - 0.10, y0 + 0.14, y0 + 0.24, cz - 0.06, cz + 0.06, MAT_WEATHERED)
    else:
        add_tj_box(bm, cx - hd, cx + hd, seat_y0, seat_y1, cz - hl, cz + hl, MAT_LIMESTONE, bevel=0.015)
        add_tj_box(bm, cx - hd + 0.05, cx + hd - 0.05, seat_y0 - 0.05, seat_y0, cz - hl + 0.06, cz + hl - 0.06, MAT_FRIEZE)
        leg_zs = [cz - hl + 0.34, cz + hl - 0.34] if length < 3.4 else [cz - hl + 0.32, cz, cz + hl - 0.32]
        for lz in leg_zs:
            add_tj_box(bm, cx - hd + 0.03, cx + hd - 0.03, y0, y0 + 0.11, lz - 0.14, lz + 0.14, MAT_WEATHERED, bevel=0.01)
            add_tj_box(bm, cx - hd + 0.08, cx + hd - 0.08, y0 + 0.11, seat_y0 - 0.09, lz - 0.10, lz + 0.10, MAT_LIMESTONE)
            add_tj_box(bm, cx - hd + 0.04, cx + hd - 0.04, seat_y0 - 0.09, seat_y0 - 0.04, lz - 0.13, lz + 0.13, MAT_FRIEZE)
        add_tj_box(bm, cx - 0.06, cx + 0.06, y0 + 0.14, y0 + 0.24, leg_zs[0] + 0.10, leg_zs[-1] - 0.10, MAT_WEATHERED)


def _add_roman_halter_dumbbell(bm, cx, cy, cz, scale=1.0, rot_y=0.0, mat_idx=MAT_LEAD):
    """
    Authentic carved Roman Haltere (curved stone/lead long-jump weight & athletic dumbbell):
      - Twin bulbous weighted end lobes (carved stone or cast Mendip lead),
      - Curved ergonomic grip bar arching cleanly between the two lobes.
    """
    ca, sa = math.cos(rot_y), math.sin(rot_y)

    def to_w(lx, ly, lz):
        return (cx + lx * ca - lz * sa, cy + ly, cz + lx * sa + lz * ca)

    # Twin bulbous lobes (front & rear weighted ends)
    lobe_off = 0.125 * scale
    for sgn in (-1.0, 1.0):
        px, py, pz = to_w(sgn * lobe_off, 0.055 * scale, 0.0)
        _add_sphere(bm, px, py, pz, 0.062 * scale, segs=8, rings=6, mat_idx=mat_idx)
        # Subtle weighted nose taper
        nx, ny, nz = to_w(sgn * (lobe_off + 0.035 * scale), 0.042 * scale, 0.0)
        _add_sphere(bm, nx, ny, nz, 0.044 * scale, segs=8, rings=5, mat_idx=mat_idx)

    # Arched central grip bar spanning smoothly between the lobes
    p0 = to_w(-lobe_off, 0.065 * scale, 0.0)
    pm = to_w(0.0, 0.098 * scale, 0.0)
    p1 = to_w(+lobe_off, 0.065 * scale, 0.0)
    add_tj_beam_3d(bm, p0, pm, 0.022 * scale, 0.020 * scale, mat_idx)
    add_tj_beam_3d(bm, pm, p1, 0.022 * scale, 0.020 * scale, mat_idx)


def _add_bronze_discus(bm, cx, cy, cz, radius=0.14, tilt_z=0.14, mat_idx=MAT_BRONZE):
    """Lenticular cast-bronze Roman athletic discus plate standing on edge in a rack."""
    # Build upright disc in XY plane tilted slightly along Z
    bm_d = bmesh.new()
    segs = 14
    thick_edge = 0.008
    thick_hub = 0.024
    ct, st = math.cos(tilt_z), math.sin(tilt_z)

    def pt_disc(lx, ly, lz):
        # Tilt around X axis so discus leans gently back against the rack
        ry = ly * ct - lz * st
        rz = ly * st + lz * ct
        return tj(cx + lx, cy + ry, cz + rz)

    hub_f = bm_d.verts.new(pt_disc(0.0, 0.0, +thick_hub))
    hub_b = bm_d.verts.new(pt_disc(0.0, 0.0, -thick_hub))
    mid_f, mid_b, rim_f, rim_b = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        mid_f.append(bm_d.verts.new(pt_disc(radius * 0.55 * ca, radius * 0.55 * sa, +thick_hub * 0.72)))
        mid_b.append(bm_d.verts.new(pt_disc(radius * 0.55 * ca, radius * 0.55 * sa, -thick_hub * 0.72)))
        rim_f.append(bm_d.verts.new(pt_disc(radius * ca, radius * sa, +thick_edge)))
        rim_b.append(bm_d.verts.new(pt_disc(radius * ca, radius * sa, -thick_edge)))

    for i in range(segs):
        ni = (i + 1) % segs
        bm_d.faces.new((hub_f, mid_f[i], mid_f[ni]))
        bm_d.faces.new((mid_f[i], rim_f[i], rim_f[ni], mid_f[ni]))
        bm_d.faces.new((hub_b, mid_b[ni], mid_b[i]))
        bm_d.faces.new((mid_b[ni], rim_b[ni], rim_b[i], mid_b[i]))
        bm_d.faces.new((rim_f[i], rim_b[i], rim_b[ni], rim_f[ni]))
    merge_bm(bm, bm_d, mat_idx)


def _add_gym_equipment_rack(bm, cx, cz, y0=0.0):
    """
    Cedar timber Roman Palaestra athletic rack standing against the South portico wall:
      - Sturdy mortised cedar post-and-shelf frame,
      - Lower & upper shelves stocked with carved stone & lead Roman Halteres (jumping weights),
      - Top slotted rail displaying gleaming cast-bronze athletic discus plates!
    """
    w = 1.90
    d = 0.48
    hw, hd = w * 0.5, d * 0.5

    # Corner upright cedar posts + stone shoe pads
    for sx in (-1.0, 1.0):
        px = cx + sx * (hw - 0.06)
        for sz in (-1.0, 1.0):
            pz = cz + sz * (hd - 0.06)
            add_tj_box(bm, px - 0.055, px + 0.055, y0, y0 + 0.06, pz - 0.055, pz + 0.055, MAT_WEATHERED)
            add_tj_box(bm, px - 0.045, px + 0.045, y0 + 0.06, y0 + 1.48, pz - 0.045, pz + 0.045, MAT_WOOD)
        # Side crossbars
        for sy in (0.34, 0.86, 1.38):
            add_tj_box(bm, px - 0.04, px + 0.04, y0 + sy - 0.035, y0 + sy + 0.035, cz - hd + 0.06, cz + hd - 0.06, MAT_WOOD)

    # Three timber shelves (lower heavy lead weights, middle stone halteres, top bronze discus rail)
    for sy in (0.34, 0.86, 1.38):
        add_tj_box(bm, cx - hw + 0.02, cx + hw - 0.02, y0 + sy, y0 + sy + 0.055, cz - hd + 0.02, cz + hd - 0.02, MAT_WOOD, bevel=0.006)
    # Back lip slats keeping weights & discus plates cleanly seated
    for sy in (0.40, 0.92, 1.44):
        add_tj_box(bm, cx - hw + 0.04, cx + hw - 0.04, y0 + sy, y0 + sy + 0.08, cz + hd - 0.08, cz + hd - 0.02, MAT_WOOD)

    # Lower shelf (Y = 0.40): 3 pairs of heavy Mendip-lead Halteres dumbbells
    for i, ox in enumerate((-0.62, -0.20, 0.22, 0.62)):
        _add_roman_halter_dumbbell(bm, cx + ox, y0 + 0.395, cz - 0.02, scale=1.08, rot_y=0.18 * (1 if i % 2 == 0 else -1), mat_idx=MAT_LEAD)

    # Middle shelf (Y = 0.92): 4 carved Bath-stone jumping Halteres
    for i, ox in enumerate((-0.60, -0.18, 0.24, 0.64)):
        _add_roman_halter_dumbbell(bm, cx + ox, y0 + 0.915, cz - 0.02, scale=0.96, rot_y=-0.15 * (1 if i % 2 == 0 else -1), mat_idx=MAT_LIMESTONE)

    # Top shelf (Y = 1.44): 4 gleaming cast-bronze athletic Discus plates + front retaining timber rail
    add_tj_box(bm, cx - hw + 0.08, cx + hw - 0.08, y0 + 1.435, y0 + 1.47, cz - 0.08, cz - 0.04, MAT_WOOD)
    for ox in (-0.64, -0.22, 0.20, 0.62):
        _add_bronze_discus(bm, cx + ox, y0 + 1.57, cz + 0.03, radius=0.145, tilt_z=0.16, mat_idx=MAT_BRONZE)


def _add_physician_table(bm, cx, cz, y0=0.0):
    """
    Roman Physician's (*Medicus*) & Masseur's Table under the shaded South Portico:
      - Sculpted Bath-stone tabletop resting on twin fluted stone trestle pedestals,
      - Turned bronze olive-oil jugs (*ampullae*) with curved handles,
      - Terracotta herbal apothecary vessels (*unguentaria*),
      - Cast-bronze surgical/ointment tray & bronze massage oil flasks!
    """
    w = 2.10
    d = 0.74
    hw, hd = w * 0.5, d * 0.5
    top_y0 = y0 + 0.78
    top_y1 = y0 + 0.88

    # Sculpted Bath-stone tabletop + molded frieze apron
    add_tj_box(bm, cx - hw, cx + hw, top_y0, top_y1, cz - hd, cz + hd, MAT_LIMESTONE, bevel=0.015)
    add_tj_box(bm, cx - hw + 0.06, cx + hw - 0.06, top_y0 - 0.07, top_y0, cz - hd + 0.06, cz + hd - 0.06, MAT_FRIEZE)

    # Twin carved classical stone trestle pedestals
    for sx in (-1.0, 1.0):
        px = cx + sx * (hw - 0.34)
        add_tj_box(bm, px - 0.16, px + 0.16, y0, y0 + 0.12, cz - hd + 0.06, cz + hd - 0.06, MAT_WEATHERED, bevel=0.01)
        add_tj_box(bm, px - 0.11, px + 0.11, y0 + 0.12, top_y0 - 0.14, cz - hd + 0.12, cz + hd - 0.12, MAT_LIMESTONE)
        add_tj_box(bm, px - 0.15, px + 0.15, top_y0 - 0.14, top_y0 - 0.07, cz - hd + 0.08, cz + hd - 0.08, MAT_FRIEZE)
    # Lower cedar apothecary storage shelf between pedestals
    add_tj_box(bm, cx - hw + 0.42, cx + hw - 0.42, y0 + 0.24, y0 + 0.29, cz - hd + 0.14, cz + hd - 0.14, MAT_WOOD)

    # Bronze oil jugs (*ampullae* / *oenochoe*) on tabletop (Y = 0.88)
    for (jx, jz, sc, mat_j) in [
        (cx - 0.74, cz + 0.06, 1.05, MAT_BRONZE),
        (cx - 0.46, cz - 0.08, 0.88, MAT_BRONZE),
        (cx + 0.56, cz + 0.08, 1.00, MAT_BRONZE),
    ]:
        prof = [
            (0.068 * sc, top_y1),
            (0.055 * sc, top_y1 + 0.04 * sc),
            (0.105 * sc, top_y1 + 0.16 * sc),
            (0.082 * sc, top_y1 + 0.26 * sc),
            (0.036 * sc, top_y1 + 0.33 * sc),
            (0.056 * sc, top_y1 + 0.40 * sc),
            (0.042 * sc, top_y1 + 0.42 * sc),
        ]
        add_tj_lathe(bm, jx, jz, prof, segs=12, mat_idx=mat_j)
        # Arched bronze jug handle
        add_tj_beam_3d(bm, (jx + 0.045 * sc, top_y1 + 0.38 * sc, jz), (jx + 0.135 * sc, top_y1 + 0.30 * sc, jz), 0.012, 0.012, mat_j)
        add_tj_beam_3d(bm, (jx + 0.135 * sc, top_y1 + 0.30 * sc, jz), (jx + 0.095 * sc, top_y1 + 0.18 * sc, jz), 0.012, 0.012, mat_j)

    # Terracotta herbal apothecary jars (*unguentaria* & mortar bowl)
    for (ax, az, sc) in [
        (cx + 0.18, cz + 0.12, 0.95),
        (cx + 0.36, cz - 0.10, 0.78),
        (cx + 0.78, cz - 0.06, 0.86),
        (cx - 0.22, cz + 0.14, 0.72),
    ]:
        prof_jar = [
            (0.052 * sc, top_y1),
            (0.084 * sc, top_y1 + 0.11 * sc),
            (0.076 * sc, top_y1 + 0.20 * sc),
            (0.044 * sc, top_y1 + 0.25 * sc),
            (0.060 * sc, top_y1 + 0.28 * sc),
        ]
        add_tj_lathe(bm, ax, az, prof_jar, segs=10, mat_idx=MAT_OPUS_RED)
        # Waxed cork/wood stopper lid
        add_tj_cyl(bm, ax, top_y1 + 0.27 * sc, top_y1 + 0.31 * sc, az, 0.036 * sc, 0.042 * sc, 8, MAT_WOOD)

    # Central bronze apothecary tray + carved limestone mortar & pestle
    add_tj_box(bm, cx - 0.22, cx + 0.12, top_y1, top_y1 + 0.025, cz - 0.24, cz + 0.04, MAT_BRONZE, bevel=0.005)
    # Small bronze strigils / surgical instruments resting on tray
    for sz in (-0.18, -0.10, -0.02):
        add_tj_beam_3d(bm, (cx - 0.18, top_y1 + 0.035, cz + sz), (cx + 0.06, top_y1 + 0.035, cz + sz), 0.010, 0.008, MAT_BRONZE)
    # Limestone herbal mortar bowl on lower shelf
    add_tj_lathe(
        bm, cx - 0.18, cz,
        [(0.09, y0 + 0.29), (0.14, y0 + 0.41), (0.15, y0 + 0.45), (0.11, y0 + 0.45), (0.09, y0 + 0.35)],
        segs=10, mat_idx=MAT_LIMESTONE,
    )
    # Extra olive oil amphorae resting on lower shelf
    for ax in (cx + 0.24, cx + 0.50):
        add_tj_lathe(
            bm, ax, cz,
            [(0.05, y0 + 0.29), (0.11, y0 + 0.42), (0.10, y0 + 0.54), (0.045, y0 + 0.62), (0.062, y0 + 0.66)],
            segs=10, mat_idx=MAT_ROOF_TILE,
        )


def _add_stone_labrum_basin(bm, cx, cz, y0=0.0, scale=1.0, mat_basin=MAT_LIMESTONE):
    """Turned classical Roman stone washbasin (*labrum*) on a fluted pedestal."""
    prof = [
        (0.28 * scale, y0),
        (0.28 * scale, y0 + 0.08 * scale),
        (0.22 * scale, y0 + 0.14 * scale),
        (0.14 * scale, y0 + 0.24 * scale),
        (0.12 * scale, y0 + 0.62 * scale),
        (0.18 * scale, y0 + 0.72 * scale),
        (0.36 * scale, y0 + 0.82 * scale),
        (0.46 * scale, y0 + 0.94 * scale),
        (0.49 * scale, y0 + 0.98 * scale),
        (0.42 * scale, y0 + 0.98 * scale),
        (0.34 * scale, y0 + 0.86 * scale),
        (0.16 * scale, y0 + 0.80 * scale),
        (0.01 * scale, y0 + 0.80 * scale),
    ]
    add_tj_lathe(bm, cx, cz, prof, segs=16, mat_idx=mat_basin)


def _add_latrine_seat_unit(bm, cx, cz, facing: str, width=0.84, depth=0.58, y0=0.0):
    """
    Authentic watertight Roman communal stone latrine seat (*forica*) with:
      - Molded Bath-stone seat top framing an octagonal keyhole seat opening,
      - Carved vertical front keyhole sponge-stick slot cut cleanly through the front riser slab!
    `facing`: direction the seated user faces ('+z', '-z', '-x', '+x').
    """
    if facing == "+z":
        fx, fz, tx, tz = 0.0, 1.0, 1.0, 0.0
    elif facing == "-z":
        fx, fz, tx, tz = 0.0, -1.0, -1.0, 0.0
    elif facing == "-x":
        fx, fz, tx, tz = -1.0, 0.0, 0.0, 1.0
    else:  # '+x'
        fx, fz, tx, tz = 1.0, 0.0, 0.0, -1.0

    def local_box(u0, u1, ay0, ay1, d0, d1, mat_i, bevel=0.0):
        # u: along bench width [-hw..+hw], d: from back wall (0) toward front edge (+depth)
        x_a = cx + tx * u0 + fx * d0
        x_b = cx + tx * u1 + fx * d1
        z_a = cz + tz * u0 + fz * d0
        z_b = cz + tz * u1 + fz * d1
        add_tj_box(bm, min(x_a, x_b), max(x_a, x_b), ay0, ay1, min(z_a, z_b), max(z_a, z_b), mat_i, bevel=bevel)

    hw = width * 0.5
    seat_y0 = y0 + 0.43
    seat_y1 = y0 + 0.51
    hole_hu = 0.135  # 27cm wide seat opening
    slot_hu = 0.048  # 9.6cm wide front sponge-stick keyhole slot!
    hole_d0 = 0.16   # back of circular seat hole
    hole_d1 = 0.43   # front of circular seat hole
    front_d0 = depth - 0.08
    front_d1 = depth

    # 1. Carved limestone seat top framing the keyhole opening (solid watertight blocks!)
    # Back strip behind seat hole
    local_box(-hw, +hw, seat_y0, seat_y1, 0.0, hole_d0, MAT_LIMESTONE, bevel=0.008)
    # Left & right cheek slabs flanking the circular opening
    local_box(-hw, -hole_hu, seat_y0, seat_y1, hole_d0, hole_d1, MAT_LIMESTONE, bevel=0.006)
    local_box(+hole_hu, +hw, seat_y0, seat_y1, hole_d0, hole_d1, MAT_LIMESTONE, bevel=0.006)
    # Front lip segments flanking the keyhole front notch (continues the keyhole slot into front riser!)
    local_box(-hw, -slot_hu, seat_y0, seat_y1, hole_d1, depth + 0.03, MAT_LIMESTONE, bevel=0.008)
    local_box(+slot_hu, +hw, seat_y0, seat_y1, hole_d1, depth + 0.03, MAT_LIMESTONE, bevel=0.008)

    # Diagonal corner bevel wedges rounding the seat hole into an authentic carved oval/octagon!
    cham = 0.055
    for su in (-1.0, 1.0):
        for sd_pos, sd_dir in ((hole_d0, +1.0), (hole_d1, -1.0)):
            u_out = su * hole_hu
            u_in = su * (hole_hu - cham)
            d_out = sd_pos
            d_in = sd_pos + sd_dir * cham
            pts_xz = [
                (cx + tx * u_out + fx * d_out, cz + tz * u_out + fz * d_out),
                (cx + tx * u_in  + fx * d_out, cz + tz * u_in  + fz * d_out),
                (cx + tx * u_out + fx * d_in,  cz + tz * u_out + fz * d_in),
            ]
            add_tj_quad_prism(bm, pts_xz, seat_y0, seat_y1, MAT_LIMESTONE)

    # 2. Front stone riser slab descending to floor, pierced by the vertical keyhole sponge-stick slot!
    # Lower solid plinth below the vertical keyhole slot (Y = 0.0 .. 0.19)
    local_box(-hw, +hw, y0, y0 + 0.19, front_d0, front_d1, MAT_WEATHERED)
    # Left & right vertical riser panels flanking the keyhole slot (Y = 0.19 .. 0.43)
    local_box(-hw, -slot_hu, y0 + 0.19, seat_y0, front_d0, front_d1, MAT_LIMESTONE)
    local_box(+slot_hu, +hw, y0 + 0.19, seat_y0, front_d0, front_d1, MAT_LIMESTONE)
    # Subtle carved stone corbel dividers at seat edges
    local_box(-hw, -hw + 0.05, y0 + 0.06, seat_y0, front_d1, front_d1 + 0.035, MAT_FRIEZE)
    local_box(+hw - 0.05, +hw, y0 + 0.06, seat_y0, front_d1, front_d1 + 0.035, MAT_FRIEZE)


# ==============================================================================
# MAIN WING BUILDER: SOUTH OUTDOOR ROMAN GYM, VESTIBULE, FORECOURT & LATRINES
# ==============================================================================

def build_south_gym():
    bm = bmesh.new()

    # ==========================================================================
    # 1. MAIN SOUTH OUTDOOR ROMAN GYM / EXERCISE COURTYARD (PALAESTRA)
    #    X: -14.0 .. +25.0 (39m long), Z: +9.0 .. +20.6
    # ==========================================================================

    # --- 1A. Flagstone Courtyard Paving (cut cleanly around Sand Ring & Trigon Court) ---
    # Sunken Wrestling Sand Ring bounds: X [+4.5..+12.5], Z [+12.6..+16.2]
    # Inlaid Trigon Ball Game Court bounds: X [-8.5..-2.5], Z [+12.6..+16.2]
    # Continuous shaded South Portico paving (Z: +16.5..+20.6)
    add_tj_box(bm, GYM_X0, GYM_X1, -0.32, 0.0, 16.50, GYM_Z1, MAT_FLAGSTONE)
    # Rainwater stone drip-gutter running along the portico eaves (Z: +16.20..+16.50, recessed 4cm!)
    add_tj_box(bm, GYM_X0, GYM_X1, -0.32, -0.045, 16.20, 16.50, MAT_WEATHERED)
    add_tj_box(bm, GYM_X0, GYM_X1, -0.045, 0.005, 16.16, 16.22, MAT_LIMESTONE)
    add_tj_box(bm, GYM_X0, GYM_X1, -0.045, 0.005, 16.48, 16.54, MAT_LIMESTONE)

    # North open-air promenade along Great Bath & Lucas Bath South Exedrae (Z: +11.9..+12.6)
    add_tj_box(bm, GYM_X0, GYM_X1, -0.32, 0.0, 11.90, 12.60, MAT_FLAGSTONE)

    # Flagstone walkways between & around the Trigon Court and Wrestling Sand Ring (Z: +12.6..+16.2)
    add_tj_box(bm, GYM_X0, -8.50, -0.32, 0.0, 12.60, 16.20, MAT_FLAGSTONE)   # West court apron
    add_tj_box(bm, -2.50,   4.50, -0.32, 0.0, 12.60, 16.20, MAT_FLAGSTONE)   # Central Great Bath approach plaza
    add_tj_box(bm, 12.50, GYM_X1, -0.32, 0.0, 12.60, 16.20, MAT_FLAGSTONE)   # East athletic approach plaza

    # Walkable aprons tucked cleanly between the Great Bath & Lucas Bath South domed exedrae (Z: +9.0..+11.9)
    for (ax0, ax1) in [(-6.0, -3.0), (3.0, 6.0), (12.0, 16.3), (22.3, 25.0)]:
        add_tj_box(bm, ax0, ax1, -0.32, 0.0, GYM_Z0, 11.90, MAT_FLAGSTONE)
    # Threshold apron meeting Great Bath South-Central Rectangular Exedra doorway (gb_to_gym: Z=11.6, X=-1.8..+1.8)
    add_tj_box(bm, -2.40, 2.40, -0.32, 0.0, 11.50, 11.90, MAT_FLAGSTONE)
    # Subtle stone threshold curb framing gb_to_gym entrance
    add_tj_box(bm, -2.05, 2.05, -0.01, 0.012, 11.52, 11.72, MAT_WEATHERED)

    # --- 1B. Sunken Golden Sand Wrestling & Boxing Ring (*Skamma*, X: +4.5..+12.5, Z: +12.6..+16.2) ---
    wr_x0, wr_x1, wr_z0, wr_z1 = 4.5, 12.5, 12.6, 16.2
    # Structural stone sub-base & recessed golden palaestra athletic sand bed (Y = -0.065)
    add_tj_box(bm, wr_x0, wr_x1, -0.32, -0.14, wr_z0, wr_z1, MAT_WEATHERED)
    add_tj_box(bm, wr_x0 + 0.16, wr_x1 - 0.16, -0.14, -0.06, wr_z0 + 0.16, wr_z1 - 0.16, MAT_GYM_SAND)
    # Gentle raked central athletic sand crown (+2.5cm subtle mound catching raking sunlight!)
    add_tj_box(bm, wr_x0 + 0.65, wr_x1 - 0.65, -0.062, -0.036, wr_z0 + 0.48, wr_z1 - 0.48, MAT_GYM_SAND, bevel=0.020)
    add_tj_box(bm, wr_x0 + 1.65, wr_x1 - 1.65, -0.040, -0.022, wr_z0 + 0.92, wr_z1 - 0.92, MAT_GYM_SAND, bevel=0.016)

    # Heavy Beveled Bath-Stone Kerbs surrounding the Wrestling Ring (Y = -0.08..+0.09, zero trip height!)
    kb_w = 0.24
    add_tj_box(bm, wr_x0 - 0.06, wr_x1 + 0.06, -0.14, 0.09, wr_z0 - 0.04, wr_z0 + kb_w, MAT_LIMESTONE, bevel=0.025)
    add_tj_box(bm, wr_x0 - 0.06, wr_x1 + 0.06, -0.14, 0.09, wr_z1 - kb_w, wr_z1 + 0.04, MAT_LIMESTONE, bevel=0.025)
    add_tj_box(bm, wr_x0 - 0.04, wr_x0 + kb_w, -0.14, 0.09, wr_z0 + kb_w, wr_z1 - kb_w, MAT_LIMESTONE, bevel=0.025)
    add_tj_box(bm, wr_x1 - kb_w, wr_x1 + 0.04, -0.14, 0.09, wr_z0 + kb_w, wr_z1 - kb_w, MAT_LIMESTONE, bevel=0.025)
    # Corner carved Bath-stone arena bollards with bronze ring bosses
    for cx_b in (wr_x0 + 0.08, wr_x1 - 0.08):
        for cz_b in (wr_z0 + 0.08, wr_z1 - 0.08):
            add_tj_box(bm, cx_b - 0.16, cx_b + 0.16, 0.09, 0.24, cz_b - 0.16, cz_b + 0.16, MAT_FRIEZE, bevel=0.018)
            add_tj_cyl(bm, cx_b, 0.24, 0.28, cz_b, 0.06, 0.04, 10, MAT_BRONZE)

    # Athletic oil-rubbing & washing pedestal *labrum* beside East kerb of Wrestling Ring
    _add_stone_labrum_basin(bm, 13.65, 14.40, y0=0.0, scale=0.95, mat_basin=MAT_LIMESTONE)
    # Stone water/oil amphora resting at the base of the labrum
    add_tj_lathe(
        bm, 14.35, 14.10,
        [(0.07, 0.0), (0.14, 0.18), (0.17, 0.38), (0.12, 0.56), (0.06, 0.66), (0.09, 0.72)],
        segs=10, mat_idx=MAT_OPUS_RED,
    )

    # --- 1C. Inlaid Stone *Trigon* 3-Player Ball Game Court (X: -8.5..-2.5, Z: +12.6..+16.2) ---
    tr_x0, tr_x1, tr_z0, tr_z1 = -8.5, -2.5, 12.6, 16.2
    tr_cx, tr_cz = 0.5 * (tr_x0 + tr_x1), 0.5 * (tr_z0 + tr_z1)  # (-5.5, 14.4)
    # Base court paving slab + flush red *opus signinum* outer border frame
    add_tj_box(bm, tr_x0, tr_x1, -0.32, 0.0, tr_z0, tr_z1, MAT_WEATHERED)
    add_tj_box(bm, tr_x0 + 0.04, tr_x1 - 0.04, -0.02, 0.010, tr_z0 + 0.04, tr_z0 + 0.20, MAT_OPUS_RED)
    add_tj_box(bm, tr_x0 + 0.04, tr_x1 - 0.04, -0.02, 0.010, tr_z1 - 0.20, tr_z1 - 0.04, MAT_OPUS_RED)
    add_tj_box(bm, tr_x0 + 0.04, tr_x0 + 0.20, -0.02, 0.010, tr_z0 + 0.20, tr_z1 - 0.20, MAT_OPUS_RED)
    add_tj_box(bm, tr_x1 - 0.20, tr_x1 - 0.04, -0.02, 0.010, tr_z0 + 0.20, tr_z1 - 0.20, MAT_OPUS_RED)

    # Bold equilateral triangular inlaid Bath-limestone & red *opus signinum* Trigon marker slab!
    tri_outer = [(-7.85, 15.72), (-3.15, 15.72), (-5.50, 13.02)]
    tri_inner = [(-7.35, 15.46), (-3.65, 15.46), (-5.50, 13.42)]
    add_tj_quad_prism(bm, tri_outer, -0.01, 0.018, MAT_OPUS_RED)
    add_tj_quad_prism(bm, tri_inner, 0.010, 0.024, MAT_LIMESTONE)

    # Central bronze/limestone rosette target disc + 3 corner player stance pads + 3 Roman handballs!
    add_tj_cyl(bm, tr_cx, 0.015, 0.032, tr_cz + 0.35, 0.34, 0.32, 16, MAT_OPUS_RED)
    add_tj_cyl(bm, tr_cx, 0.024, 0.038, tr_cz + 0.35, 0.14, 0.14, 12, MAT_BRONZE)
    for idx_v, (vx, vz) in enumerate(tri_outer):
        # Circular carved limestone player stance pad at each Trigon vertex
        add_tj_cyl(bm, vx, -0.005, 0.028, vz, 0.42, 0.40, 14, MAT_LIMESTONE)
        add_tj_cyl(bm, vx, 0.020, 0.034, vz, 0.26, 0.26, 12, MAT_OPUS_RED)
        # Roman *trigon* / *pila* leather & stitched balls resting near the court stance pads!
        b_mat = MAT_WOOD if idx_v == 0 else (MAT_OPUS_RED if idx_v == 1 else MAT_LIMESTONE)
        _add_sphere(bm, vx + (0.24 if idx_v != 1 else -0.24), 0.115, vz + (-0.18 if idx_v < 2 else 0.22), 0.092, segs=10, rings=7, mat_idx=b_mat)

    # --- 1D. High Bath-Stone Southern Enclosure Wall (Z = +20.6, X: -14.0..+25.0, Y = 0..4.8) ---
    WALL_H = 4.80
    add_tj_wall_with_openings(
        bm,
        axis="x",
        fixed_coord=GYM_Z1,
        span0=GYM_X0 - 0.30,
        span1=GYM_X1 + 0.30,
        y0=0.0,
        y1=WALL_H,
        thickness=0.62,
        openings=[],
        mat_idx=MAT_LIMESTONE,
        dado_h=0.95,
        dado_mat=MAT_WEATHERED,
    )
    # Crowning Bath-stone parapet coping & exterior cornice along Z = +20.6
    add_tj_molded_cornice(
        bm, "x", GYM_Z1, GYM_X0 - 0.36, GYM_X1 + 0.36,
        y_bot=WALL_H - 0.22, total_h=0.34, proj_dir=0, depth=0.16,
        with_dentils=False, core_half=0.31, mat_main=MAT_LIMESTONE, mat_trim=MAT_FRIEZE,
    )
    # Exterior Bath-stone structural buttress pilasters along South facade (Z = +20.91)
    for bx in (-13.6, -7.5, -1.5, 4.5, 10.5, 16.5, 22.5, 24.9):
        add_tj_box(bm, bx - 0.26, bx + 0.26, 0.0, 0.95, GYM_Z1 + 0.30, GYM_Z1 + 0.48, MAT_WEATHERED)
        add_tj_box(bm, bx - 0.22, bx + 0.22, 0.95, WALL_H - 0.22, GYM_Z1 + 0.30, GYM_Z1 + 0.44, MAT_LIMESTONE)

    # Interior red *opus signinum* wainscot dado panels + 3 classical aedicula niches along South portico wall
    add_tj_box(bm, GYM_X0 + 0.32, GYM_X1 - 0.32, 0.95, 2.65, GYM_Z1 - 0.34, GYM_Z1 - 0.30, MAT_OPUS_RED)
    add_tj_box(bm, GYM_X0 + 0.32, GYM_X1 - 0.32, 0.92, 1.02, GYM_Z1 - 0.38, GYM_Z1 - 0.30, MAT_FRIEZE)
    add_tj_box(bm, GYM_X0 + 0.32, GYM_X1 - 0.32, 2.62, 2.72, GYM_Z1 - 0.38, GYM_Z1 - 0.30, MAT_FRIEZE)
    for nx in (-5.5, 8.5, 19.8):
        add_tj_wall_niche(bm, nx, 1.02, GYM_Z1 - 0.34, facing="-z", w=1.18, h=2.10, d=0.28)

    # --- 1E. East End Enclosure Wall (X = +25.0, Z: +9.0..+20.28, Y = 0..4.8) + Open Portal to Women's SE Porch ---
    add_tj_wall_with_openings(
        bm,
        axis="z",
        fixed_coord=GYM_X1,
        span0=GYM_Z0,
        span1=GYM_Z1 - 0.315,
        y0=0.0,
        y1=WALL_H,
        thickness=0.60,
        openings=[(14.6, 17.0, 0.0, WALL_H - 0.22)],
        mat_idx=MAT_LIMESTONE,
        dado_h=0.95,
        dado_mat=MAT_WEATHERED,
    )
    add_tj_molded_cornice(
        bm, "z", GYM_X1, GYM_Z0 - 0.05, GYM_Z1 - 0.475,
        y_bot=WALL_H - 0.22, total_h=0.34, proj_dir=0, depth=0.16,
        with_dentils=False, core_half=0.30, mat_main=MAT_LIMESTONE, mat_trim=MAT_FRIEZE,
    )
    # True open semicircular Roman masonry arch over East portal (Z = 14.6..17.0, clear crown Y = 4.20m!)
    for pz_imp in (14.56, 17.04):
        add_tj_box(bm, GYM_X1 - 0.36, GYM_X1 + 0.36, 2.88, 3.02, pz_imp - 0.14, pz_imp + 0.14, MAT_FRIEZE)
    add_tj_arch_bay(
        bm, GYM_X1, 15.80, "z", span_clear=2.40, thickness=0.60,
        spring_y=3.00, top_y=WALL_H - 0.22, segs=9,
        mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=True, arch_depth=0.28,
    )

    # --- 1F. Women's SE Connector Porch (X: +25.0..+28.4, Z: +13.9..+17.6) ---
    # Connects South Gym East portal (X=+25.0) smoothly to Women's SE Hall portal (gym_to_sehall at X=+28.4)!
    add_tj_box(bm, 24.70, 28.50, -0.32, 0.0, 13.90, 17.60, MAT_FLAGSTONE)
    # Low flanking Bath-stone porch parapet walls & corner piers (leaving X=+28.4 wide open!)
    for pz in (14.05, 17.45):
        add_tj_box(bm, 25.30, 28.10, 0.0, 0.92, pz - 0.18, pz + 0.18, MAT_WEATHERED)
        add_tj_box(bm, 25.28, 28.12, 0.92, 1.04, pz - 0.22, pz + 0.22, MAT_FRIEZE)
        add_tj_fluted_column(bm, 26.70, 1.04, pz, height=2.22, r_bot=0.18, r_top=0.15, flutes=12, detail="low")
        add_tj_box(bm, 25.30, 28.12, 3.26, 3.54, pz - 0.20, pz + 0.20, MAT_LIMESTONE)
    # Terracotta-tiled porch roof sloping Southward cleanly (matches far-right edge of ref_model_south_gym.png!)
    add_tj_tiled_roof_slope(
        bm, x0=25.25, x1=28.18, z0=13.78, z1=17.85,
        y0=4.22, y1=3.58, slope_axis="z", thickness=0.22,
        imbrex_spacing=0.52, with_rafters=True, rafter_spacing=0.95,
        with_eaves=True, with_ridge=False,
    )

    # --- 1G. West Closure Wall of South Gym Portico (X = -14.0, Z: +17.4..+20.28, Y = 0..4.8) ---
    add_tj_wall_with_openings(
        bm,
        axis="z",
        fixed_coord=GYM_X0,
        span0=LATRINE_Z1 + 0.315,
        span1=GYM_Z1 - 0.315,
        y0=0.0,
        y1=WALL_H,
        thickness=0.60,
        openings=[],
        mat_idx=MAT_LIMESTONE,
        dado_h=0.95,
        dado_mat=MAT_WEATHERED,
    )
    add_tj_molded_cornice(
        bm, "z", GYM_X0, LATRINE_Z1 + 0.315, GYM_Z1 - 0.475,
        y_bot=WALL_H - 0.22, total_h=0.34, proj_dir=0, depth=0.16,
        with_dentils=False, core_half=0.30, mat_main=MAT_LIMESTONE, mat_trim=MAT_FRIEZE,
    )

    # --- 1H. Continuous South Colonnaded Portico (Z: +16.8..+20.6, X: -14.0..+25.0) ---
    # 12 Classical Fluted Bath-Stone Columns along Z = +16.8 + engaged pilasters along South wall!
    col_h = 3.16
    n_cols = 12
    col_xs = [-12.10 + i * (35.20 / (n_cols - 1)) for i in range(n_cols)]  # -12.10 .. +23.10 (3.20m pitch!)
    for cx_c in col_xs:
        add_tj_fluted_column(
            bm, cx_c, 0.0, GYM_PORTICO_Z0,
            height=col_h, r_bot=0.24, r_top=0.20,
            flutes=14, detail="low",
        )
        # Matching engaged Bath-stone wall pilaster directly opposite on South wall interior (Z = +20.28)
        add_tj_box(bm, cx_c - 0.22, cx_c + 0.22, 0.0, 0.95, GYM_Z1 - 0.42, GYM_Z1 - 0.30, MAT_WEATHERED)
        add_tj_box(bm, cx_c - 0.18, cx_c + 0.18, 0.95, 3.38, GYM_Z1 - 0.40, GYM_Z1 - 0.30, MAT_LIMESTONE)
        add_tj_box(bm, cx_c - 0.24, cx_c + 0.24, 3.38, 3.56, GYM_Z1 - 0.46, GYM_Z1 - 0.30, MAT_FRIEZE)

    # Engaged anta end-pilasters receiving the architrave at X = -13.68 and X = +24.68
    for ex_p in (GYM_X0 + 0.36, GYM_X1 - 0.36):
        add_tj_box(bm, ex_p - 0.24, ex_p + 0.24, 0.0, 0.36, GYM_PORTICO_Z0 - 0.28, GYM_PORTICO_Z0 + 0.28, MAT_WEATHERED)
        add_tj_box(bm, ex_p - 0.20, ex_p + 0.20, 0.36, col_h - 0.20, GYM_PORTICO_Z0 - 0.24, GYM_PORTICO_Z0 + 0.24, MAT_LIMESTONE)
        add_tj_box(bm, ex_p - 0.26, ex_p + 0.26, col_h - 0.20, col_h, GYM_PORTICO_Z0 - 0.30, GYM_PORTICO_Z0 + 0.30, MAT_FRIEZE)

    # Continuous Carved Bath-Stone Architrave, Frieze & Projecting Molded Cornice along Z = +16.8
    add_tj_box(bm, GYM_X0 + 0.28, GYM_X1 - 0.28, col_h, col_h + 0.24, GYM_PORTICO_Z0 - 0.25, GYM_PORTICO_Z0 + 0.25, MAT_LIMESTONE)
    add_tj_box(bm, GYM_X0 + 0.28, GYM_X1 - 0.28, col_h + 0.24, col_h + 0.42, GYM_PORTICO_Z0 - 0.22, GYM_PORTICO_Z0 + 0.22, MAT_FRIEZE)
    add_tj_molded_cornice(
        bm, "x", GYM_PORTICO_Z0 - 0.22, GYM_X0 + 0.28, GYM_X1 - 0.28,
        y_bot=col_h + 0.36, total_h=0.22, proj_dir=-1, depth=0.24,
        with_dentils=True, dentil_spacing=0.48,
        mat_main=MAT_LIMESTONE, mat_trim=MAT_FRIEZE,
    )

    # Exposed Cedar Timber Rafters & Longitudinal Purlins spanning beneath the lean-to roof
    n_rafters = 30
    for i in range(n_rafters):
        rx = (GYM_X0 + 0.65) + (37.70 * i / (n_rafters - 1))
        # Main sloped rafter from South wall wall-plate down to colonnade architrave
        add_tj_beam_3d(bm, (rx, 4.38, GYM_Z1 - 0.32), (rx, 3.44, GYM_PORTICO_Z0 - 0.14), 0.068, 0.088, MAT_WOOD)
        # Horizontal cedar tie-beam at every 3rd bay for authentic Roman timber truss bracing
        if i % 3 == 0:
            add_tj_beam_3d(bm, (rx, 3.44, GYM_PORTICO_Z0 + 0.10), (rx, 3.44, GYM_Z1 - 0.32), 0.075, 0.085, MAT_WOOD)
    # 2 Continuous Longitudinal Cedar Purlins supporting the roof deck
    add_tj_box(bm, GYM_X0 + 0.32, GYM_X1 - 0.32, 3.74, 3.88, 17.95, 18.12, MAT_WOOD)
    add_tj_box(bm, GYM_X0 + 0.32, GYM_X1 - 0.32, 4.06, 4.20, 19.15, 19.32, MAT_WOOD)

    # Continuous 3D *Imbrex*-Ridged Terracotta Lean-To Roof sloping gently INWARD (Northward!)
    # Matches ref_model_south_gym.png literally (high edge tucked neatly inside Z=20.6 parapet, sloping down to Z=16.45 eaves!)
    add_tj_tiled_roof_slope(
        bm,
        x0=GYM_X0 + 0.28, x1=GYM_X1 - 0.28,
        z0=GYM_PORTICO_Z0 - 0.36, z1=GYM_Z1 - 0.24,
        y0=3.74, y1=4.70,
        slope_axis="z",
        thickness=0.22,
        imbrex_spacing=0.58,
        with_rafters=False,  # we built full-length exposed interior cedar rafters above!
        with_eaves=True,
        with_ridge=False,
    )

    # --- 1I. Shaded Portico Fittings (Z: +19.2..+20.2, leaving wide portico promenade Z: +17.2..+19.1 clear!) ---
    # 4 Carved Bath-Stone Spectator Benches facing North toward the athletic courts
    for bx in (-9.6, -2.0, 6.8, 14.8):
        _add_roman_stone_bench(bm, bx, 19.72, length=2.60, depth=0.58, axis="x", y0=0.0)

    # 2 Cedar Timber Athletic Equipment Racks stocked with carved Roman Halteres & Bronze Discus plates!
    _add_gym_equipment_rack(bm,  2.80, 19.86, y0=0.0)
    _add_gym_equipment_rack(bm, 11.20, 19.86, y0=0.0)

    # Roman Physician's (*Medicus*) Table with bronze oil jugs & terracotta apothecary vessels
    _add_physician_table(bm, 19.80, 19.70, y0=0.0)

    # Flanking classical stone entrance urns beside the Great Bath Central Exedra portal (well clear of X=-1.8..+1.8!)
    for ux in (-2.55, 2.55):
        add_tj_box(bm, ux - 0.30, ux + 0.30, 0.0, 0.56, 11.95, 12.55, MAT_WEATHERED, bevel=0.014)
        add_tj_lathe(
            bm, ux, 12.25,
            [(0.18, 0.56), (0.12, 0.68), (0.24, 0.88), (0.26, 1.06), (0.16, 1.22), (0.22, 1.28)],
            segs=12, mat_idx=MAT_LIMESTONE,
        )

    # ==========================================================================
    # 2. SOUTH VESTIBULE, SW PAVED FORECOURT & FLUSHED ROMAN LATRINES
    #    X: -24.6 .. -14.0, Z: +4.8 .. +17.4
    # ==========================================================================
    VAULT_SPRING_Y = 4.60

    # --- 2A. Flagstone Floors ---
    # South Vestibule (X: -24.6..-14.0, Z: +4.8..+9.0)
    add_tj_box(bm, VEST_X0, VEST_X1, -0.32, 0.0, VEST_Z0, VEST_Z1, MAT_FLAGSTONE)
    # SW Paved Forecourt (X: -24.6..-18.8, Z: +9.0..+17.4)
    add_tj_box(bm, FORECOURT_X0, FORECOURT_X1, -0.32, 0.0, FORECOURT_Z0, FORECOURT_Z1, MAT_FLAGSTONE)
    # Connector Passage North of Latrines (X: -18.8..-14.0, Z: +9.0..+12.4)
    add_tj_box(bm, LATRINE_X0, LATRINE_X1, -0.32, 0.0, FORECOURT_Z0, LATRINE_Z0, MAT_FLAGSTONE)

    # Subtle decorative weathered stone border inlay in SW Paved Forecourt
    add_tj_box(bm, -23.75, -19.65, -0.01, 0.008, 10.10, 10.32, MAT_WEATHERED)
    add_tj_box(bm, -23.75, -19.65, -0.01, 0.008, 16.20, 16.42, MAT_WEATHERED)
    add_tj_box(bm, -23.75, -23.53, -0.01, 0.008, 10.32, 16.20, MAT_WEATHERED)
    add_tj_box(bm, -19.87, -19.65, -0.01, 0.008, 10.32, 16.20, MAT_WEATHERED)

    # --- 2B. South Vestibule Walls (X: -24.6..-14.0, Z: +4.8..+9.0) ---
    # North wall lining (Z = +4.82..+5.12, cleanly inset on Vestibule side to prevent z-fighting with Circular Bath!)
    dw_cb = DOORWAYS["cb_to_vest"]  # axis='x', pos=4.8, c0=-21.2, c1=-17.4, h=3.8
    add_tj_wall_with_openings(
        bm, "x", VEST_Z0 + 0.17, VEST_X0 + 0.30, VEST_X1 - 0.30, 0.0, VAULT_SPRING_Y, 0.30,
        openings=[(dw_cb["c0"] - 0.02, dw_cb["c1"] + 0.02, 0.0, dw_cb["h"] + 0.02)],
        mat_idx=MAT_LIMESTONE, dado_h=0.95, dado_mat=MAT_OPUS_RED,
    )
    # West wall lining (X = -24.58..-24.28, Preserved Roman Doorway into Circular Laconicum!)
    dw_lac = DOORWAYS["lac_to_vest"]  # axis='z', pos=-24.6, c0=6.4, c1=8.4, h=3.0
    add_tj_wall_with_openings(
        bm, "z", VEST_X0 + 0.17, VEST_Z0, VEST_Z1, 0.0, VAULT_SPRING_Y, 0.30,
        openings=[(dw_lac["c0"] - 0.02, dw_lac["c1"] + 0.02, 0.0, dw_lac["h"] + 0.02)],
        mat_idx=MAT_LIMESTONE, dado_h=0.95, dado_mat=MAT_OPUS_RED,
    )
    # East wall lining bordering Great Bath West wall (X = -14.32..-14.02) + classical wall niche
    add_tj_wall_with_openings(
        bm, "z", VEST_X1 - 0.17, VEST_Z0, VEST_Z1, 0.0, VAULT_SPRING_Y, 0.30,
        openings=[], mat_idx=MAT_LIMESTONE, dado_h=0.95, dado_mat=MAT_OPUS_RED,
    )
    add_tj_wall_niche(bm, VEST_X1 - 0.33, 0.98, 6.90, facing="-x", w=1.24, h=2.15, d=0.28)

    # South wall of Vestibule (Z = +9.0, 100% owned here!) with open arched doorway vest_to_fore (X = -22.6..-20.0)
    dw_vf = DOORWAYS["vest_to_fore"]
    add_tj_wall_with_openings(
        bm, "x", VEST_Z1, VEST_X0 - 0.30, VEST_X1 + 0.30, 0.0, VAULT_SPRING_Y, 0.60,
        openings=[(dw_vf["c0"], dw_vf["c1"], 0.0, VAULT_SPRING_Y)],
        mat_idx=MAT_LIMESTONE, dado_h=0.95, dado_mat=MAT_WEATHERED,
    )
    for px_imp in (dw_vf["c0"] - 0.04, dw_vf["c1"] + 0.04):
        add_tj_box(bm, px_imp - 0.14, px_imp + 0.14, 2.88, 3.02, VEST_Z1 - 0.36, VEST_Z1 + 0.36, MAT_FRIEZE)
    add_tj_arch_bay(
        bm, 0.5 * (dw_vf["c0"] + dw_vf["c1"]), VEST_Z1, "x",
        span_clear=dw_vf["c1"] - dw_vf["c0"], thickness=0.60,
        spring_y=3.00, top_y=VAULT_SPRING_Y, segs=9,
        mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=False, arch_depth=0.24,
    )

    # --- 2C. SW Paved Forecourt & Connector Passage Walls (Z: +9.0..+17.4) ---
    # West exterior wall of SW Forecourt (X = -24.6, Z: +9.0..+17.4) with 2 arched clerestory windows
    add_tj_wall_with_openings(
        bm, "z", FORECOURT_X0, FORECOURT_Z0, FORECOURT_Z1, 0.0, VAULT_SPRING_Y, 0.60,
        openings=[(11.2, 12.6, 2.35, 3.85), (14.2, 15.6, 2.35, 3.85)],
        mat_idx=MAT_LIMESTONE, dado_h=0.95, dado_mat=MAT_WEATHERED,
    )
    # Bronze vertical window bars inside West clerestory windows
    for wz_mid in (11.9, 14.9):
        for dz in (-0.32, 0.0, 0.32):
            add_tj_box(bm, FORECOURT_X0 - 0.04, FORECOURT_X0 + 0.04, 2.35, 3.85, wz_mid + dz - 0.025, wz_mid + dz + 0.025, MAT_BRONZE)

    # Central Spine Wall dividing SW Forecourt from Connector Passage & Latrines (X = -18.8, Z: +9.0..+17.4)
    # WIDE OPEN Roman archway across Connector Passage (Z = +9.3..+12.1) + doorway fore_to_latrine (Z = +13.6..+15.6)!
    dw_lat = DOORWAYS["fore_to_latrine"]
    add_tj_wall_with_openings(
        bm, "z", FORECOURT_X1, FORECOURT_Z0, FORECOURT_Z1, 0.0, VAULT_SPRING_Y, 0.56,
        openings=[
            (9.30, 12.10, 0.0, VAULT_SPRING_Y),                 # Wide open Roman archway into Connector Passage!
            (dw_lat["c0"], dw_lat["c1"], 0.0, dw_lat["h"]),     # Latrine doorway!
        ],
        mat_idx=MAT_LIMESTONE, dado_h=0.95, dado_mat=MAT_WEATHERED,
    )
    for pz_imp in (9.26, 12.14):
        add_tj_box(bm, FORECOURT_X1 - 0.34, FORECOURT_X1 + 0.34, 2.86, 3.00, pz_imp - 0.14, pz_imp + 0.14, MAT_FRIEZE)
    add_tj_arch_bay(
        bm, FORECOURT_X1, 10.70, "z", span_clear=2.80, thickness=0.56,
        spring_y=2.98, top_y=VAULT_SPRING_Y, segs=9,
        mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=False, arch_depth=0.22,
    )

    # East Wall of Connector Passage & Latrines (X = -14.0, Z: +9.0..+17.4)
    # Open arched portal vest_to_gym (Z = +9.6..+12.0) leading directly into Main Outdoor Roman Gym!
    dw_vg = DOORWAYS["vest_to_gym"]
    add_tj_wall_with_openings(
        bm, "z", LATRINE_X1, FORECOURT_Z0, LATRINE_Z1, 0.0, VAULT_SPRING_Y, 0.60,
        openings=[(dw_vg["c0"], dw_vg["c1"], 0.0, VAULT_SPRING_Y)],
        mat_idx=MAT_LIMESTONE, dado_h=0.95, dado_mat=MAT_WEATHERED,
    )
    for pz_imp in (dw_vg["c0"] - 0.04, dw_vg["c1"] + 0.04):
        add_tj_box(bm, LATRINE_X1 - 0.36, LATRINE_X1 + 0.36, 2.94, 3.08, pz_imp - 0.14, pz_imp + 0.14, MAT_FRIEZE)
    add_tj_arch_bay(
        bm, LATRINE_X1, 0.5 * (dw_vg["c0"] + dw_vg["c1"]), "z",
        span_clear=dw_vg["c1"] - dw_vg["c0"], thickness=0.60,
        spring_y=3.06, top_y=VAULT_SPRING_Y, segs=9,
        mat_spandrel=MAT_LIMESTONE, mat_voussoir=MAT_FRIEZE,
        with_keystone=True, with_archivolt=True, arch_depth=0.26,
    )

    # Partition Wall separating Connector Passage (Z < 12.4) from Flushed Latrines (Z > 12.4)
    # Includes high Roman clerestory ventilation openings (Y = 3.35..4.15)
    add_tj_wall_with_openings(
        bm, "x", LATRINE_Z0, LATRINE_X0 + 0.25, LATRINE_X1 - 0.25, 0.0, VAULT_SPRING_Y, 0.44,
        openings=[(-17.8, -16.8, 3.35, 4.10), (-16.0, -15.0, 3.35, 4.10)],
        mat_idx=MAT_LIMESTONE, dado_h=1.10, dado_mat=MAT_OPUS_RED,
    )

    # South Facade Wall closing SW Forecourt & Flushed Latrines (Z = +17.4, X: -24.6..-14.0)
    # Features the iconic recessed paired lower ventilation windows visible on the left of ref_model_south_gym.png!
    add_tj_wall_with_openings(
        bm, "x", FORECOURT_Z1, FORECOURT_X0 - 0.30, LATRINE_X1 + 0.30, 0.0, VAULT_SPRING_Y, 0.62,
        openings=[
            (-23.0, -22.2, 1.55, 2.35), (-21.2, -20.4, 1.55, 2.35),  # Forecourt South paired windows
            (-17.6, -16.8, 2.40, 3.20), (-15.8, -15.0, 2.40, 3.20),  # Latrine South high ventilation windows
        ],
        mat_idx=MAT_LIMESTONE, dado_h=0.95, dado_mat=MAT_WEATHERED,
    )
    # Bronze mullions in South facade windows
    for (wx0, wx1, wy0, wy1) in [
        (-23.0, -22.2, 1.55, 2.35), (-21.2, -20.4, 1.55, 2.35),
        (-17.6, -16.8, 2.40, 3.20), (-15.8, -15.0, 2.40, 3.20),
    ]:
        wxc = 0.5 * (wx0 + wx1)
        add_tj_box(bm, wxc - 0.03, wxc + 0.03, wy0, wy1, FORECOURT_Z1 - 0.04, FORECOURT_Z1 + 0.04, MAT_BRONZE)

    # Classical exterior stringcourse cornice running along West & South facades of SW Forecourt/Latrines
    add_tj_molded_cornice(
        bm, "x", FORECOURT_Z1 + 0.31, FORECOURT_X0 - 0.53, LATRINE_X1 + 0.34,
        y_bot=VAULT_SPRING_Y - 0.24, total_h=0.28, proj_dir=+1, depth=0.22,
        with_dentils=False, mat_main=MAT_LIMESTONE, mat_trim=MAT_FRIEZE,
    )
    add_tj_molded_cornice(
        bm, "z", FORECOURT_X0 - 0.31, FORECOURT_Z0 - 0.34, FORECOURT_Z1 + 0.24,
        y_bot=VAULT_SPRING_Y - 0.24, total_h=0.28, proj_dir=-1, depth=0.22,
        with_dentils=False, mat_main=MAT_LIMESTONE, mat_trim=MAT_FRIEZE,
    )

    # SW Forecourt interior waiting bench along West wall (keeping central paved court X = -23.3..-19.2 clear!)
    _add_roman_stone_bench(bm, -23.95, 13.20, length=4.20, depth=0.58, axis="z", y0=0.0)

    # --- 2D. EXPOSED PALE-PLASTER BARREL VAULTS & DIOCLETIAN WINDOWS (ref_model_south_gym.png left foreground!) ---
    # 1. West N-S Exposed Pale-Plaster Barrel Vault over SW Paved Forecourt (X: -24.6..-18.8, Z: +9.0..+17.4)
    add_tj_exposed_barrel_vault(
        bm,
        axis="z",
        length0=FORECOURT_Z0,
        length1=FORECOURT_Z1,
        center_perp=0.5 * (FORECOURT_X0 + FORECOURT_X1),  # -21.70
        spring_y=VAULT_SPRING_Y,
        inner_r=2.55,
        thickness=0.36,
        segs=18,
        bays=4,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=("end",),  # Semicircular mullioned Diocletian thermal window on South facade Z = +17.4!
        mullions=5,
    )
    # Solid plaster North gable tympanum closing Forecourt vault cleanly at Z = +9.0
    add_tj_diocletian_end_gable(
        bm, "z", FORECOURT_Z0 + 0.22, 0.5 * (FORECOURT_X0 + FORECOURT_X1),
        VAULT_SPRING_Y, 2.55, solid_tympanum=True,
    )

    # 2. East N-S Exposed Pale-Plaster Barrel Vault over Connector Passage & Flushed Latrines (X: -18.8..-14.0, Z: +9.0..+17.4)
    add_tj_exposed_barrel_vault(
        bm,
        axis="z",
        length0=FORECOURT_Z0,
        length1=LATRINE_Z1,
        center_perp=0.5 * (LATRINE_X0 + LATRINE_X1),  # -16.40
        spring_y=VAULT_SPRING_Y,
        inner_r=2.12,
        thickness=0.34,
        segs=18,
        bays=4,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=("end",),  # Twin South Diocletian thermal window right alongside the Forecourt vault!
        mullions=5,
    )
    # Solid plaster North gable tympanum closing Connector/Latrine vault cleanly at Z = +9.0
    add_tj_diocletian_end_gable(
        bm, "z", FORECOURT_Z0 + 0.22, 0.5 * (LATRINE_X0 + LATRINE_X1),
        VAULT_SPRING_Y, 2.12, solid_tympanum=True,
    )
    # Stone valley rainwater gutter beam joining the twin N-S vaults along X = -18.8
    add_tj_box(bm, FORECOURT_X1 - 0.34, FORECOURT_X1 + 0.34, VAULT_SPRING_Y - 0.16, VAULT_SPRING_Y + 0.28, FORECOURT_Z0 - 0.08, FORECOURT_Z1 + 0.08, MAT_WEATHERED)

    # 3. South Vestibule E-W Exposed Pale-Plaster Barrel Vault (X: -24.6..-14.0, Z: +4.8..+9.0)
    add_tj_exposed_barrel_vault(
        bm,
        axis="x",
        length0=VEST_X0 + 0.04,
        length1=VEST_X1 - 0.04,
        center_perp=0.5 * (VEST_Z0 + VEST_Z1),  # +6.90
        spring_y=VAULT_SPRING_Y,
        inner_r=1.84,
        thickness=0.32,
        segs=16,
        bays=4,
        ext_mat=MAT_VAULT_PLASTER,
        int_mat=MAT_VAULT,
        ridge_spine=True,
        end_windows=(),
        mullions=0,
    )
    # Solid plaster tympanums closing both ends of Vestibule vault cleanly against Laconicum & Great Bath
    add_tj_diocletian_end_gable(bm, "x", VEST_X0 + 0.24, 0.5 * (VEST_Z0 + VEST_Z1), VAULT_SPRING_Y, 1.84, solid_tympanum=True)
    add_tj_diocletian_end_gable(bm, "x", VEST_X1 - 0.24, 0.5 * (VEST_Z0 + VEST_Z1), VAULT_SPRING_Y, 1.84, solid_tympanum=True)

    # ==========================================================================
    # 3. FLUSHED ROMAN LATRINES (*FORICA*) INTERIOR
    #    X: -18.8 .. -14.0, Z: +12.4 .. +17.4 (Doorway West X=-18.8, Z=+13.6..+15.6)
    # ==========================================================================
    # Interior clear room bounds: X = -18.52 .. -14.30 (4.22m), Z = +12.62 .. +17.09 (4.47m)

    # --- 3A. Central Floor Paving & Sunken Dark Stone U-Shaped Running Flush Channel ---
    # Deep structural floor bed beneath the entire Latrine & flush channel (Y = -0.52..-0.32)
    add_tj_box(bm, LATRINE_X0, LATRINE_X1, -0.52, -0.32, LATRINE_Z0, LATRINE_Z1, MAT_WEATHERED)
    # Dark lead/sinter water bed lining the bottom of the U-shaped running flush channel (Y = -0.32..-0.28)
    add_tj_box(bm, -18.52, -14.30, -0.32, -0.28, 12.62, 13.38, MAT_SINTER)   # North flush trough
    add_tj_box(bm, -15.06, -14.30, -0.32, -0.28, 13.38, 16.33, MAT_SINTER)   # East flush trough
    add_tj_box(bm, -18.52, -14.30, -0.32, -0.28, 16.33, 17.09, MAT_SINTER)   # South flush trough
    # Thin shimmering dark water stream strip along center of flush channel
    add_tj_box(bm, -18.48, -14.48, -0.28, -0.24, 12.82, 13.18, MAT_LEAD)
    add_tj_box(bm, -14.86, -14.48, -0.28, -0.24, 13.18, 16.53, MAT_LEAD)
    add_tj_box(bm, -18.48, -14.48, -0.28, -0.24, 16.53, 16.89, MAT_LEAD)

    # Raised central Latrine floor slab (inside the U-shaped flush channel: X = -18.80..-15.06, Z = +13.38..+16.33)
    # Note: extends cleanly under the West doorway (X=-18.8, Z=13.6..15.6)!
    add_tj_box(bm, -18.80, -15.06, -0.32, 0.0, 13.38, 16.33, MAT_FLAGSTONE)
    # Solid dark stone retaining kerb walls strictly bordering the flush channel (zero overlap with floor slab!)
    add_tj_box(bm, -17.64, -15.06, -0.32, -0.004, 13.26, 13.375, MAT_WEATHERED)
    add_tj_box(bm, -15.055, -14.94, -0.32, -0.004, 13.26, 16.45, MAT_WEATHERED)
    add_tj_box(bm, -17.64, -15.06, -0.32, -0.004, 16.335, 16.45, MAT_WEATHERED)
    # Entrance side floor aprons along West wall North & South of doorway
    add_tj_box(bm, -18.52, -17.65, -0.32, 0.0, 12.62, 13.375, MAT_FLAGSTONE)
    add_tj_box(bm, -18.52, -17.65, -0.32, 0.0, 16.335, 17.09, MAT_FLAGSTONE)

    # --- 3B. Shallow Carved Limestone Sponge-Stick (*Tersorium*) Hand-Washing Gutter Trough ---
    # Runs right in front of the North, East & South benches with clean non-overlapping mitered L-corners!
    # North gutter (Z = 13.44..13.74)
    add_tj_box(bm, -17.55, -15.18, -0.015, 0.045, 13.44, 13.50, MAT_LIMESTONE, bevel=0.008)  # North outer lip
    add_tj_box(bm, -17.55, -15.46, -0.015, 0.045, 13.68, 13.74, MAT_LIMESTONE, bevel=0.008)  # North inner lip
    add_tj_box(bm, -17.55, -15.465, -0.015, 0.012, 13.50, 13.68, MAT_SINTER)                 # North wet channel
    # East gutter (X = -15.52..-15.18, strictly between North/South lips -> zero corner z-fighting!)
    add_tj_box(bm, -15.52, -15.46, -0.015, 0.045, 13.745, 15.965, MAT_LIMESTONE, bevel=0.008)  # East inner lip
    add_tj_box(bm, -15.24, -15.18, -0.015, 0.045, 13.505, 16.205, MAT_LIMESTONE, bevel=0.008)  # East outer lip
    add_tj_box(bm, -15.46, -15.24, -0.015, 0.012, 13.505, 16.205, MAT_SINTER)                  # East wet channel
    # South gutter (Z = 15.97..16.27)
    add_tj_box(bm, -17.55, -15.46, -0.015, 0.045, 15.97, 16.03, MAT_LIMESTONE, bevel=0.008)  # South inner lip
    add_tj_box(bm, -17.55, -15.18, -0.015, 0.045, 16.21, 16.27, MAT_LIMESTONE, bevel=0.008)  # South outer lip
    add_tj_box(bm, -17.55, -15.465, -0.015, 0.012, 16.03, 16.21, MAT_SINTER)                 # South wet channel

    # --- 3C. Communal Multi-Seat Stone Latrine Benches (Keyhole Openings!) along N, E & S Walls ---
    # North wall bench (3 keyhole seats facing South '+z', X = -17.58 .. -15.06)
    for sx in (-17.16, -16.32, -15.48):
        _add_latrine_seat_unit(bm, sx, 12.64, facing="+z", width=0.84, depth=0.62, y0=0.0)
    # NE corner stone closure slab bridging North & East benches
    add_tj_box(bm, -15.06, -14.32, 0.43, 0.51, 12.64, 13.26, MAT_LIMESTONE, bevel=0.008)
    add_tj_box(bm, -15.06, -14.96, 0.0, 0.43, 12.64, 13.26, MAT_WEATHERED)

    # East wall bench (3 keyhole seats facing West '-x', Z = +13.59 .. +16.11)
    for sz in (14.01, 14.85, 15.69):
        _add_latrine_seat_unit(bm, -14.32, sz, facing="-x", width=0.84, depth=0.62, y0=0.0)
    # Short filler slabs connecting East seats to NE/SE corners
    add_tj_box(bm, -14.94, -14.32, 0.43, 0.51, 13.26, 13.59, MAT_LIMESTONE)
    add_tj_box(bm, -14.94, -14.86, 0.0, 0.43, 13.26, 13.59, MAT_WEATHERED)
    add_tj_box(bm, -14.94, -14.32, 0.43, 0.51, 16.11, 16.45, MAT_LIMESTONE)
    add_tj_box(bm, -14.94, -14.86, 0.0, 0.43, 16.11, 16.45, MAT_WEATHERED)

    # SE corner stone closure slab bridging East & South benches
    add_tj_box(bm, -15.06, -14.32, 0.43, 0.51, 16.45, 17.07, MAT_LIMESTONE, bevel=0.008)
    add_tj_box(bm, -15.06, -14.96, 0.0, 0.43, 16.45, 17.07, MAT_WEATHERED)

    # South wall bench (3 keyhole seats facing North '-z', X = -17.58 .. -15.06)
    for sx in (-17.16, -16.32, -15.48):
        _add_latrine_seat_unit(bm, sx, 17.07, facing="-z", width=0.84, depth=0.62, y0=0.0)

    # Carved stone end-cheek cheekwalls capping the West ends of the North & South benches
    add_tj_box(bm, -17.64, -17.56, 0.0, 0.54, 12.64, 13.30, MAT_FRIEZE, bevel=0.008)
    add_tj_box(bm, -17.64, -17.56, 0.0, 0.54, 16.41, 17.07, MAT_FRIEZE, bevel=0.008)

    # --- 3D. Corner Carved Limestone Hand-Washing Basin (*Labrum*) + Bronze Water Spout ---
    # Tucked neatly in the NW corner of the Latrines (clear of doorway Z=13.6..15.6!)
    _add_stone_labrum_basin(bm, -18.08, 13.06, y0=0.0, scale=0.76, mat_basin=MAT_LIMESTONE)
    # Wall-mounted bronze fountain spout & Mendip lead supply riser feeding the hand-washing trough!
    add_tj_cyl(bm, -18.08, 0.0, 1.08, 12.70, 0.032, 0.032, 8, MAT_LEAD)
    add_tj_box(bm, -18.18, -17.98, 0.96, 1.16, 12.64, 12.74, MAT_BRONZE)
    add_tj_beam_3d(bm, (-18.08, 1.04, 12.72), (-18.08, 0.98, 12.96), 0.026, 0.024, MAT_BRONZE)
    # Wooden sponge-stick (*tersorium*) bucket tucked beside the SW corner of the Latrines
    add_tj_lathe(
        bm, -18.05, 16.62,
        [(0.14, 0.0), (0.17, 0.34), (0.15, 0.34), (0.12, 0.04), (0.01, 0.04)],
        segs=10, mat_idx=MAT_WOOD,
    )
    for (ox, oz, tilt_x) in [(-0.04, -0.02, -0.10), (0.03, 0.04, 0.08), (0.05, -0.04, 0.12)]:
        add_tj_beam_3d(
            bm, (-18.05 + ox, 0.06, 16.62 + oz), (-18.05 + ox + tilt_x, 0.62, 16.62 + oz),
            0.011, 0.011, MAT_WOOD,
        )
        _add_sphere(bm, -18.05 + ox + tilt_x, 0.64, 16.62 + oz, 0.042, segs=7, rings=5, mat_idx=MAT_GYM_SAND)

    # Interior waterproof red *opus signinum* lower wall dado inside the Latrines
    add_tj_box(bm, -18.52, -14.30, 0.51, 1.45, 12.62, 12.66, MAT_OPUS_RED)
    add_tj_box(bm, -14.34, -14.30, 0.51, 1.45, 12.66, 17.05, MAT_OPUS_RED)
    add_tj_box(bm, -18.52, -14.30, 0.51, 1.45, 17.05, 17.09, MAT_OPUS_RED)

    return finalize_wing_v2(bm, "AquaeSulisSouthGymPalaestra")


def _audit_mesh(obj):
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj.data)
    open_edges = sum(1 for e in bm_chk.edges if len(e.link_faces) == 1)
    non_manif = sum(1 for e in bm_chk.edges if len(e.link_faces) > 2)
    bm_chk.free()
    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    print(f"[AUDIT] {obj.name:34s} | tris={tris:6d} | open_boundary_edges={open_edges} | non_manifold_edges={non_manif}")
    return tris, open_edges, non_manif


if __name__ == "__main__":
    reset_scene()
    obj = build_south_gym()
    tris, open_edges, non_manif = _audit_mesh(obj)
    if open_edges > 0:
        raise RuntimeError(f"Watertightness failure: {open_edges} open boundary edges!")
    export_objects_glb([obj], "as_south_gym_palaestra.glb")
