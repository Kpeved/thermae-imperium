#!/usr/bin/env python3
"""
aquae_sulis_v2/spec.py — Single Source of Truth for the 1:1 4th-Century AD
Roman Baths at Bath (Aquae Sulis) Blueprint & Shared Exposed-Vault Toolkit.

Directly surveyed from:
  - W.H. Knowles (1923/1926) Archaeologia Vol. LXXV, Plates I & II
  - Official 4th-Century AD Roman Baths Museum Floor Plan & Tactile Map
  - 4th-Century Roman Baths Museum Architectural Scale Model (exposed pale-plaster
    concrete barrel vaults, terracotta ridge spines, mullioned semicircular Diocletian
    thermal windows, smooth domed exedrae & hot plunges, terracotta-tiled Temple,
    Outer Peristyle, South Exercise Courtyard portico & NE Market Shops)
  - 2021 Archway Project Roman Gym (Exercise Yard + Circular Laconicum + Roman Doorway)

Three.js World Coordinates:
  X: West (-X) .. East (+X)
  Y: Up (+Y), Main Roman Pavement = 0.0, Subterranean Hypocausts = -4.0
  Z: North (-Z) .. South (+Z)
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

# Re-export our battle-tested watertight classical primitives & material constants
from wings.bath_common import (
    OUT_DIR,
    SUB_Y,
    MAT_LIMESTONE,
    MAT_WEATHERED,
    MAT_FLAGSTONE,
    MAT_LEAD,
    MAT_OPUS_RED,
    MAT_SINTER,
    MAT_VAULT,
    MAT_ROOF_TILE,
    MAT_GORGON,
    MAT_HIPPOCAMP,
    MAT_FRIEZE,
    MAT_SOOT_BRICK,
    MAT_BRONZE,
    MAT_GOLD,
    MAT_WOOD,
    MATERIAL_SPECS as BASE_MATERIAL_SPECS,
    reset_scene,
    tj,
    merge_bm,
    merge_bm_multimat,
    add_tj_box,
    add_tj_quad_prism,
    add_tj_cyl,
    add_tj_lathe,
    add_tj_beam_3d,
    add_tj_molded_cornice,
    add_tj_arch_bay,
    add_tj_fluted_column,
    add_tj_coffered_barrel_vault,
    add_tj_half_dome_apse,
    add_tj_tiled_roof_slope,
    add_tj_carved_baluster,
    add_tj_wall_niche,
    add_tj_annular_ring,
    export_objects_glb,
)

# New Material Slot 15: Authentic 4th-century Roman pale cream lime-concrete vault plaster
# (Matches the iconic smooth pale vaults & domes on the Bath Roman Baths Museum scale model!)
MAT_VAULT_PLASTER = 15

# New Material Slot 16: Golden athletic wrestling/gym sand for the South Palaestra Exercise Yard
MAT_GYM_SAND = 16

MATERIAL_SPECS_V2 = list(BASE_MATERIAL_SPECS) + [
    ("BathVaultPlaster", (0.86, 0.81, 0.72, 1.0), 0.00, 0.76),  # 15: Pale Roman concrete/lime vault plaster
    ("BathGymSand",      (0.76, 0.64, 0.44, 1.0), 0.00, 0.94),  # 16: Fine golden palaestra athletic sand
]


def get_or_create_materials_v2():
    """Returns the ordered list of 17 Aquae Sulis v2 Blender materials."""
    mats = []
    for name, col, metal, rough in MATERIAL_SPECS_V2:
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


def finalize_wing_v2(
    bm: bmesh.types.BMesh,
    name: str,
    uv_scale: float = 0.24,
    special_uv_mats=None,
):
    """
    Finalizes a multi-material Aquae Sulis v2 wing mesh with all 17 material slots,
    weighted face-normal smoothing (35 deg), and box-projected UVs (preserving special UV mats).
    """
    if special_uv_mats is None:
        special_uv_mats = {MAT_GORGON, MAT_HIPPOCAMP}

    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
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

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    mats = get_or_create_materials_v2()
    for m in mats:
        mesh.materials.append(m)

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(38.0)
    mesh.update()
    return obj


# ==============================================================================
# MASTER 1:1 SPATIAL COORDINATES (SHARED WITH src/world/blueprint.ts!)
# ==============================================================================

# 1. Great Bath Basilica Hall (Center)
GB_X0, GB_X1 = -14.0, 14.0
GB_Z0, GB_Z1 = -9.0, 9.0
GB_POOL = (-10.0, 10.0, -5.0, 5.0)  # x0, x1, z0, z1
GB_PIER_XS = (-10.35, -6.21, -2.07, 2.07, 6.21, 10.35)
GB_PIER_Z = 5.35
GB_EXEDRA_WEST_X = -9.0
GB_EXEDRA_EAST_X = 9.0
GB_EXEDRA_R = 2.9
GB_EXEDRA_RECT_X0, GB_EXEDRA_RECT_X1 = -3.0, 3.0
GB_EXEDRA_RECT_D = 2.6  # reaches Z = +/-11.6

# 2. Sacred Spring Reservoir (Center-NW)
SS_X0, SS_X1 = -25.6, -13.6
SS_Z0, SS_Z1 = -24.2, -12.2
SS_PASSAGE_Z0, SS_PASSAGE_Z1 = -12.2, -8.4  # Vaulted viewing passage between Spring & Circular Bath

# 3. West Baths — Men's Bathing Suite (West)
CB_X0, CB_X1 = -24.6, -14.0
CB_Z0, CB_Z1 = -8.4, 4.8
CB_POOL_CX, CB_POOL_CZ, CB_POOL_R = -19.3, -1.4, 3.45

OBLONG_X0, OBLONG_X1 = -32.6, -24.6
OBLONG_Z0, OBLONG_Z1 = -8.4, -1.4
BOILER_Z0, BOILER_Z1 = -11.0, -8.4

W_TEP_X0, W_TEP_X1 = -32.6, -24.6  # Room L
W_TEP_Z0, W_TEP_Z1 = -1.4, 5.4

LAC_CX, LAC_CZ, LAC_R = -29.0, 8.8, 2.85  # Room M (Circular Domed Laconicum, SW!)
LAC_X0, LAC_X1 = -32.6, -25.4
LAC_Z0, LAC_Z1 = 5.4, 12.2

W_CALD_X0, W_CALD_X1 = -39.6, -32.6  # Rooms O & P + SW Furnace
W_CALD_Z0, W_CALD_Z1 = 4.2, 12.2

W_ANTE_X0, W_ANTE_X1 = -36.8, -32.6  # Room N
W_ANTE_Z0, W_ANTE_Z1 = -3.2, 4.2

W_BATH_X0, W_BATH_X1 = -43.4, -36.8  # Far-West Rectangular Bath
W_BATH_Z0, W_BATH_Z1 = -4.2, 4.2

# 4. South Outdoor Roman Gym (Palaestra), Vestibule & Flushed Latrines
VEST_X0, VEST_X1 = -24.6, -14.0
VEST_Z0, VEST_Z1 = 4.8, 9.0

FORECOURT_X0, FORECOURT_X1 = -24.6, -18.8
FORECOURT_Z0, FORECOURT_Z1 = 9.0, 17.4

LATRINE_X0, LATRINE_X1 = -18.8, -14.0
LATRINE_Z0, LATRINE_Z1 = 12.4, 17.4  # leaves Z=9.0..12.4 wide open connector passage!

GYM_X0, GYM_X1 = -14.0, 25.0
GYM_Z0, GYM_Z1 = 9.0, 20.6
GYM_PORTICO_Z0 = 16.8  # South colonnaded portico Z=16.8..20.6

# 5. East Baths — Women's Bathing Suite (East)
LUCAS_X0, LUCAS_X1 = 14.0, 24.6
LUCAS_Z0, LUCAS_Z1 = -9.0, 9.0
LUCAS_POOL = (16.8, 21.8, -5.2, 5.2)
LUCAS_APSE_CX, LUCAS_APSE_R = 19.3, 2.9  # Both North (Z=-9.0) & South (Z=+9.0) domed apses!

E_SUITE_X0, E_SUITE_X1 = 24.6, 36.4
E_NORTH_Z0, E_NORTH_Z1 = -11.4, -6.4  # Twin domed hot plunges + East Furnace (F)
E_CALD_Z0, E_CALD_Z1 = -6.4, 0.6      # Room F (Women's Caldarium, paired E-W vaults)
E_TEP_Z0, E_TEP_Z1 = 0.6, 7.6         # Room E (Women's Tepidarium & Hippocamp Massage Hall)
E_APOD_Z0, E_APOD_Z1 = 7.6, 13.6      # Room D (Women's Changing Room & Cistern)
E_SE_HALL_X0, E_SE_HALL_X1 = 28.4, 36.4
E_SE_HALL_Z0, E_SE_HALL_Z1 = 13.6, 22.4  # SE N-S Barrel-Vaulted Hall

# 6. Temple Sanctuary of Sulis Minerva (NW)
TP_OUTER_X0, TP_OUTER_X1 = -54.0, -13.6
TP_OUTER_Z0, TP_OUTER_Z1 = -56.0, -24.2
TP_PORTICO_W = 4.4  # Outer U-shaped peristyle width

TEMPLE_CZ = -38.0
TEMPLE_PODIUM_X0, TEMPLE_PODIUM_X1 = -43.2, -31.2
TEMPLE_PODIUM_Z0, TEMPLE_PODIUM_Z1 = -43.2, -32.8
TEMPLE_PODIUM_Y = 2.2
TEMPLE_STEPS_X1 = -28.0
ALTAR_CX, ALTAR_CZ = -21.5, -38.0

# 7. North-East Civic Plaza, Freestanding Tholos & Market Shops
NP_X0, NP_X1 = -13.6, 28.0
NP_Z0, NP_Z1 = -52.0, -11.9
THOLOS_CX, THOLOS_CZ, THOLOS_R = 6.5, -26.5, 4.4

# 8. Exact Shared Doorways (verified across both Blender walls & blueprint.ts!)
DOORWAYS = {
    "gb_to_cb":        {"axis": "z", "pos": -14.0, "c0": -2.0,  "c1": 2.0,   "h": 4.6},
    "gb_to_ss_pass":   {"axis": "z", "pos": -14.0, "c0": -8.2,  "c1": -6.4,  "h": 3.4},
    "gb_to_lucas":     {"axis": "z", "pos": 14.0,  "c0": -2.0,  "c1": 2.0,   "h": 4.6},
    "gb_to_gym":       {"axis": "x", "pos": 11.6,  "c0": -1.8,  "c1": 1.8,   "h": 3.8},
    "gb_staff_stair":  {"axis": "x", "pos": 9.0,   "c0": -13.5, "c1": -11.9, "h": 2.8},
    "tp_to_spring":    {"axis": "x", "pos": -24.2, "c0": -21.2, "c1": -18.0, "h": 4.4},
    "ss_to_cb":        {"axis": "x", "pos": -8.4,  "c0": -21.0, "c1": -17.6, "h": 4.0},
    "cb_to_vest":      {"axis": "x", "pos": 4.8,   "c0": -21.2, "c1": -17.4, "h": 3.8},
    "cb_to_wtep":      {"axis": "z", "pos": -24.6, "c0": 0.8,   "c1": 2.8,   "h": 3.0},
    "wtep_to_oblong":  {"axis": "x", "pos": -1.4,  "c0": -29.6, "c1": -27.4, "h": 3.2},
    "wtep_to_lac":     {"axis": "x", "pos": 5.4,   "c0": -30.0, "c1": -28.0, "h": 3.0},
    "wtep_to_ante":    {"axis": "z", "pos": -32.6, "c0": 0.4,   "c1": 2.4,   "h": 3.0},
    "ante_to_wbath":   {"axis": "z", "pos": -36.8, "c0": -0.8,  "c1": 1.2,   "h": 3.2},
    "ante_to_wcald":   {"axis": "x", "pos": 4.2,   "c0": -35.8, "c1": -33.6, "h": 3.0},
    "wcald_to_lac":    {"axis": "z", "pos": -32.6, "c0": 7.8,   "c1": 9.8,   "h": 3.0},
    "lac_to_vest":     {"axis": "z", "pos": -24.6, "c0": 6.4,   "c1": 8.4,   "h": 3.0},
    "vest_to_fore":    {"axis": "x", "pos": 9.0,   "c0": -22.6, "c1": -20.0, "h": 3.4},
    "fore_to_latrine": {"axis": "z", "pos": -18.8, "c0": 13.6,  "c1": 15.6,  "h": 2.8},
    "vest_to_gym":     {"axis": "z", "pos": -14.0, "c0": 9.6,   "c1": 12.0,  "h": 3.4},
    "lucas_to_ecald":  {"axis": "z", "pos": 24.6,  "c0": -4.0,  "c1": -1.8,  "h": 3.2},
    "lucas_to_etep":   {"axis": "z", "pos": 24.6,  "c0": 3.0,   "c1": 5.2,   "h": 3.2},
    "ecald_to_etep":   {"axis": "x", "pos": 0.6,   "c0": 29.2,  "c1": 31.6,  "h": 3.2},
    "etep_to_eapod":   {"axis": "x", "pos": 7.6,   "c0": 29.2,  "c1": 31.6,  "h": 3.2},
    "eapod_to_sehall": {"axis": "x", "pos": 13.6,  "c0": 31.2,  "c1": 33.6,  "h": 3.2},
    "gym_to_sehall":   {"axis": "z", "pos": 28.4,  "c0": 14.6,  "c1": 17.0,  "h": 3.2},
    "tp_to_nplaza":    {"axis": "z", "pos": -13.6, "c0": -40.2, "c1": -35.8, "h": 4.6},
}


# ==============================================================================
# AUTHENTIC 4TH-CENTURY MUSEUM-MODEL ROMAN VAULT & DIOCLETIAN WINDOW BUILDERS
# ==============================================================================

def add_tj_wall_with_openings(
    dst,
    axis: str,
    fixed_coord: float,
    span0: float,
    span1: float,
    y0: float,
    y1: float,
    thickness: float,
    openings=None,
    mat_idx=MAT_LIMESTONE,
    dado_h: float = 0.0,
    dado_mat=MAT_WEATHERED,
):
    """
    Builds a clean watertight wall along `axis` ('x' means wall runs along X at fixed Z;
    'z' means wall runs along Z at fixed X) with arbitrary doorway/window openings
    `[(c0, c1, oy0, oy1), ...]` and optional lower weathered/red dado band.
    """
    t2 = thickness * 0.5
    s0, s1 = min(span0, span1), max(span0, span1)
    if not openings:
        openings = []
    # Sort openings along span
    ops = sorted([(max(s0, min(o[0], o[1])), min(s1, max(o[0], o[1])), o[2], o[3]) for o in openings], key=lambda o: o[0])

    def _emit_panel(p0, p1, py0, py1):
        if p1 - p0 < 1e-3 or py1 - py0 < 1e-3:
            return
        if dado_h > 0.0 and py0 < y0 + dado_h and py1 > y0:
            split_y = min(py1, y0 + dado_h)
            if axis == "x":
                add_tj_box(dst, p0, p1, py0, split_y, fixed_coord - t2, fixed_coord + t2, dado_mat)
                if py1 > split_y + 1e-3:
                    add_tj_box(dst, p0, p1, split_y, py1, fixed_coord - t2, fixed_coord + t2, mat_idx)
            else:
                add_tj_box(dst, fixed_coord - t2, fixed_coord + t2, py0, split_y, p0, p1, dado_mat)
                if py1 > split_y + 1e-3:
                    add_tj_box(dst, fixed_coord - t2, fixed_coord + t2, split_y, py1, p0, p1, mat_idx)
        else:
            if axis == "x":
                add_tj_box(dst, p0, p1, py0, py1, fixed_coord - t2, fixed_coord + t2, mat_idx)
            else:
                add_tj_box(dst, fixed_coord - t2, fixed_coord + t2, py0, py1, p0, p1, mat_idx)

    cursor = s0
    for (c0, c1, oy0, oy1) in ops:
        if c0 > cursor + 1e-3:
            _emit_panel(cursor, c0, y0, y1)
        # Sill below opening
        if oy0 > y0 + 1e-3:
            _emit_panel(c0, c1, y0, oy0)
        # Lintel/wall above opening
        if oy1 < y1 - 1e-3:
            _emit_panel(c0, c1, oy1, y1)
        # Molded architrave lintel & jamb trim
        if oy0 <= y0 + 0.05 and oy1 < y1:
            jt = 0.14
            if axis == "x":
                add_tj_box(dst, c0 - jt, c1 + jt, oy1, min(y1, oy1 + 0.22), fixed_coord - t2 - 0.06, fixed_coord + t2 + 0.06, MAT_FRIEZE)
                add_tj_box(dst, c0 - jt, c0 + 0.02, y0, oy1, fixed_coord - t2 - 0.04, fixed_coord + t2 + 0.04, MAT_WEATHERED)
                add_tj_box(dst, c1 - 0.02, c1 + jt, y0, oy1, fixed_coord - t2 - 0.04, fixed_coord + t2 + 0.04, MAT_WEATHERED)
            else:
                add_tj_box(dst, fixed_coord - t2 - 0.06, fixed_coord + t2 + 0.06, oy1, min(y1, oy1 + 0.22), c0 - jt, c1 + jt, MAT_FRIEZE)
                add_tj_box(dst, fixed_coord - t2 - 0.04, fixed_coord + t2 + 0.04, y0, oy1, c0 - jt, c0 + 0.02, MAT_WEATHERED)
                add_tj_box(dst, fixed_coord - t2 - 0.04, fixed_coord + t2 + 0.04, y0, oy1, c1 - 0.02, c1 + jt, MAT_WEATHERED)
        cursor = max(cursor, c1)

    if s1 > cursor + 1e-3:
        _emit_panel(cursor, s1, y0, y1)


def add_tj_exposed_barrel_vault(
    dst,
    axis: str,
    length0: float,
    length1: float,
    center_perp: float,
    spring_y: float,
    inner_r: float,
    thickness: float = 0.52,
    segs: int = 20,
    bays: int = 4,
    ext_mat=MAT_VAULT_PLASTER,
    int_mat=MAT_VAULT,
    ridge_spine: bool = True,
    end_windows: tuple = ("both",),
    mullions: int = 5,
):
    """
    Builds the signature 4th-century Bath Roman Baths EXPOSED PALE-PLASTER BARREL VAULT:
      - Watertight thick semicircular concrete shell (ext_mat outside, int_mat inside with 3D rib bands!)
      - Raised terracotta tile ridge spine along the outer crown (matches museum scale model!)
      - Molded limestone eaves cornices along both springing lines
      - Optional mullioned semicircular Diocletian thermal windows on one or both ends!

    `axis`: 'x' means barrel runs along X (length0..length1), curving across Z around center_perp.
            'z' means barrel runs along Z (length0..length1), curving across X around center_perp.
    `end_windows`: subset/flags: ('both',), ('start',), ('end',), or ('none',) / ()
    """
    l0, l1 = min(length0, length1), max(length0, length1)
    r_in = inner_r
    r_out = inner_r + thickness

    # 1. Watertight curved barrel shell (outer plaster + inner coffered vault + end arch faces)
    bm = bmesh.new()
    span_slices = max(2, bays * 2)
    l_pts = [l0 + (l1 - l0) * i / span_slices for i in range(span_slices + 1)]

    # Build rings of (inner, outer) verts along length
    in_grid = []
    out_grid = []
    for lv in l_pts:
        in_ring = []
        out_ring = []
        for s in range(segs + 1):
            ang = math.pi * s / segs  # 0 (+perp) -> pi (-perp)
            cp = math.cos(ang)
            sp = math.sin(ang)
            if axis == "x":
                vi = bm.verts.new(tj(lv, spring_y + r_in * sp, center_perp + r_in * cp))
                vo = bm.verts.new(tj(lv, spring_y + r_out * sp, center_perp + r_out * cp))
            else:
                vi = bm.verts.new(tj(center_perp + r_in * cp, spring_y + r_in * sp, lv))
                vo = bm.verts.new(tj(center_perp + r_out * cp, spring_y + r_out * sp, lv))
            in_ring.append(vi)
            out_ring.append(vo)
        in_grid.append(in_ring)
        out_grid.append(out_ring)

    for i in range(span_slices):
        for s in range(segs):
            # Outer curved plaster face
            try:
                fo = bm.faces.new((out_grid[i][s], out_grid[i + 1][s], out_grid[i + 1][s + 1], out_grid[i][s + 1]))
                fo.material_index = ext_mat
            except ValueError:
                pass
            # Inner curved coffered vault face
            try:
                fi = bm.faces.new((in_grid[i][s], in_grid[i][s + 1], in_grid[i + 1][s + 1], in_grid[i + 1][s]))
                fi.material_index = int_mat
            except ValueError:
                pass
        # Bottom springing caps (s=0 and s=segs)
        for s_idx in (0, segs):
            try:
                fb = bm.faces.new((in_grid[i][s_idx], in_grid[i + 1][s_idx], out_grid[i + 1][s_idx], out_grid[i][s_idx]))
                fb.material_index = MAT_LIMESTONE
            except ValueError:
                pass

    # End arch thickness rims at l0 and l1
    for end_i in (0, span_slices):
        for s in range(segs):
            try:
                if end_i == 0:
                    fe = bm.faces.new((out_grid[end_i][s], out_grid[end_i][s + 1], in_grid[end_i][s + 1], in_grid[end_i][s]))
                else:
                    fe = bm.faces.new((in_grid[end_i][s], in_grid[end_i][s + 1], out_grid[end_i][s + 1], out_grid[end_i][s]))
                fe.material_index = ext_mat
            except ValueError:
                pass

    merge_bm_multimat(dst, bm)

    # 2. Interior transverse stone arch ribs (gives dramatic 3D coffered vault rhythm!)
    if bays >= 2:
        rib_t = 0.24
        rib_d = 0.16
        for b in range(1, bays):
            lv = l0 + (l1 - l0) * b / bays
            bm_r = bmesh.new()
            r0 = r_in - rib_d
            r1 = r_in + 0.04
            ringA, ringB, ringC, ringD = [], [], [], []
            for s in range(segs + 1):
                ang = math.pi * s / segs
                cp, sp = math.cos(ang), math.sin(ang)
                if axis == "x":
                    ringA.append(bm_r.verts.new(tj(lv - rib_t * 0.5, spring_y + r0 * sp, center_perp + r0 * cp)))
                    ringB.append(bm_r.verts.new(tj(lv + rib_t * 0.5, spring_y + r0 * sp, center_perp + r0 * cp)))
                    ringC.append(bm_r.verts.new(tj(lv + rib_t * 0.5, spring_y + r1 * sp, center_perp + r1 * cp)))
                    ringD.append(bm_r.verts.new(tj(lv - rib_t * 0.5, spring_y + r1 * sp, center_perp + r1 * cp)))
                else:
                    ringA.append(bm_r.verts.new(tj(center_perp + r0 * cp, spring_y + r0 * sp, lv - rib_t * 0.5)))
                    ringB.append(bm_r.verts.new(tj(center_perp + r0 * cp, spring_y + r0 * sp, lv + rib_t * 0.5)))
                    ringC.append(bm_r.verts.new(tj(center_perp + r1 * cp, spring_y + r1 * sp, lv + rib_t * 0.5)))
                    ringD.append(bm_r.verts.new(tj(center_perp + r1 * cp, spring_y + r1 * sp, lv - rib_t * 0.5)))
            for s in range(segs):
                for quad in (
                    (ringA[s], ringA[s + 1], ringB[s + 1], ringB[s]),
                    (ringB[s], ringB[s + 1], ringC[s + 1], ringC[s]),
                    (ringC[s], ringC[s + 1], ringD[s + 1], ringD[s]),
                    (ringD[s], ringD[s + 1], ringA[s + 1], ringA[s]),
                ):
                    try:
                        bm_r.faces.new(quad)
                    except ValueError:
                        pass
            for s_idx in (0, segs):
                try:
                    bm_r.faces.new((ringA[s_idx], ringB[s_idx], ringC[s_idx], ringD[s_idx]))
                except ValueError:
                    pass
            merge_bm(dst, bm_r, MAT_LIMESTONE)

    # 3. Exterior terracotta ridge spine along the crown (signature Bath Museum scale model detail!)
    if ridge_spine:
        ry0 = spring_y + r_out - 0.04
        ry1 = spring_y + r_out + 0.16
        rw = min(0.36, r_out * 0.11)
        if axis == "x":
            add_tj_box(dst, l0 - 0.08, l1 + 0.08, ry0, ry1, center_perp - rw, center_perp + rw, MAT_ROOF_TILE, bevel=0.05)
            # Molded outer eaves drip moldings along both vault sides
            for side in (-1.0, 1.0):
                ez = center_perp + side * (r_out + 0.06)
                add_tj_box(dst, l0 - 0.12, l1 + 0.12, spring_y - 0.24, spring_y + 0.10, ez - 0.16, ez + 0.16, MAT_FRIEZE)
        else:
            add_tj_box(dst, center_perp - rw, center_perp + rw, ry0, ry1, l0 - 0.08, l1 + 0.08, MAT_ROOF_TILE, bevel=0.05)
            for side in (-1.0, 1.0):
                ex = center_perp + side * (r_out + 0.06)
                add_tj_box(dst, ex - 0.16, ex + 0.16, spring_y - 0.24, spring_y + 0.10, l0 - 0.12, l1 + 0.12, MAT_FRIEZE)

    # 4. Mullioned Semicircular Diocletian Thermal Windows at Vault Ends!
    win_flags = set(end_windows) if end_windows else set()
    do_start = "both" in win_flags or "start" in win_flags
    do_end = "both" in win_flags or "end" in win_flags
    if do_start:
        add_tj_diocletian_end_gable(dst, axis, l0 + 0.24, center_perp, spring_y, r_in, mullions=mullions)
    if do_end:
        add_tj_diocletian_end_gable(dst, axis, l1 - 0.24, center_perp, spring_y, r_in, mullions=mullions)


def add_tj_diocletian_end_gable(
    dst,
    axis: str,
    end_coord: float,
    center_perp: float,
    spring_y: float,
    radius: float,
    mullions: int = 5,
    solid_tympanum: bool = False,
):
    """
    Adds a realistic Roman Diocletian semicircular mullioned thermal window filling the end of a barrel vault.
    Matches the museum scale model's iconic vertical limestone mullions inside semicircular vaulted gables!
    """
    t = 0.36
    # Sill beam
    if axis == "x":
        add_tj_box(dst, end_coord - t * 0.6, end_coord + t * 0.6, spring_y - 0.18, spring_y + 0.24,
                   center_perp - radius - 0.12, center_perp + radius + 0.12, MAT_LIMESTONE)
    else:
        add_tj_box(dst, center_perp - radius - 0.12, center_perp + radius + 0.12, spring_y - 0.18, spring_y + 0.24,
                   end_coord - t * 0.6, end_coord + t * 0.6, MAT_LIMESTONE)

    if solid_tympanum:
        # Solid semicircular plaster lunette wall
        bm = bmesh.new()
        segs = 18
        v_f = []
        v_b = []
        for s in range(segs + 1):
            ang = math.pi * s / segs
            p = center_perp + radius * math.cos(ang)
            y = spring_y + radius * math.sin(ang)
            if axis == "x":
                v_f.append(bm.verts.new(tj(end_coord - t * 0.5, y, p)))
                v_b.append(bm.verts.new(tj(end_coord + t * 0.5, y, p)))
            else:
                v_f.append(bm.verts.new(tj(p, y, end_coord - t * 0.5)))
                v_b.append(bm.verts.new(tj(p, y, end_coord + t * 0.5)))
        try:
            bm.faces.new(v_f)
            bm.faces.new(list(reversed(v_b)))
        except ValueError:
            pass
        for s in range(segs):
            try:
                bm.faces.new((v_f[s], v_f[s + 1], v_b[s + 1], v_b[s]))
            except ValueError:
                pass
        try:
            bm.faces.new((v_f[-1], v_f[0], v_b[0], v_b[-1]))
        except ValueError:
            pass
        merge_bm(dst, bm, MAT_VAULT_PLASTER)
        return

    # Vertical stone mullions spanning cleanly up to the vault intrados + transom bar!
    mw = max(0.14, min(0.24, radius * 0.055))
    for i in range(1, mullions + 1):
        frac = -1.0 + 2.0 * i / (mullions + 1)  # -1..+1
        offset = frac * (radius * 0.90)
        h_max = math.sqrt(max(0.05, radius * radius - offset * offset))
        if h_max < 0.35:
            continue
        if axis == "x":
            add_tj_box(dst, end_coord - t * 0.45, end_coord + t * 0.45, spring_y + 0.18, spring_y + h_max + 0.10,
                       center_perp + offset - mw, center_perp + offset + mw, MAT_LIMESTONE)
        else:
            add_tj_box(dst, center_perp + offset - mw, center_perp + offset + mw, spring_y + 0.18, spring_y + h_max + 0.10,
                       end_coord - t * 0.45, end_coord + t * 0.45, MAT_LIMESTONE)

    # Outer & corner spandrel side-stops near springing for authentic framed Roman thermal window look
    for side in (-1.0, 1.0):
        p_in = center_perp + side * (radius * 0.86)
        p_out = center_perp + side * (radius + 0.05)
        h_s = math.sqrt(max(0.05, radius * radius - (radius * 0.86) ** 2))
        if axis == "x":
            add_tj_box(dst, end_coord - t * 0.5, end_coord + t * 0.5, spring_y, spring_y + h_s + 0.15,
                       min(p_in, p_out), max(p_in, p_out), MAT_VAULT_PLASTER)
        else:
            add_tj_box(dst, min(p_in, p_out), max(p_in, p_out), spring_y, spring_y + h_s + 0.15,
                       end_coord - t * 0.5, end_coord + t * 0.5, MAT_VAULT_PLASTER)

    # Horizontal bronze mid-transom bar (subtle classical Roman window framing)
    trans_y = spring_y + radius * 0.42
    trans_half = math.sqrt(max(0.1, radius * radius - (radius * 0.42) ** 2))
    if axis == "x":
        add_tj_box(dst, end_coord - 0.06, end_coord + 0.06, trans_y - 0.05, trans_y + 0.05,
                   center_perp - trans_half, center_perp + trans_half, MAT_BRONZE)
    else:
        add_tj_box(dst, center_perp - trans_half, center_perp + trans_half, trans_y - 0.05, trans_y + 0.05,
                   end_coord - 0.06, end_coord + 0.06, MAT_BRONZE)


def add_tj_exposed_half_dome_apse(
    dst,
    cx: float,
    cz: float,
    inner_r: float,
    y_floor: float,
    y_spring: float,
    dir_angle: float,
    wall_t: float = 0.55,
    ext_mat=MAT_VAULT_PLASTER,
    int_mat=MAT_OPUS_RED,
    segs: int = 16,
    rings: int = 8,
    plunge_depth: float = 0.0,
):
    """
    Watertight semicircular apse drum + exposed smooth pale-plaster half-dome cupola
    (matches the 6 Great Bath exedrae and the North & South Lucas Bath domed plunge apses!).
    `dir_angle`: outward bulge direction in Three.js XZ (0=+X, pi/2=+Z South, -pi/2=-Z North, pi=-X).
    """
    r_in = inner_r
    r_out = inner_r + wall_t
    ang0 = dir_angle - math.pi * 0.5
    ang1 = dir_angle + math.pi * 0.5

    # 1. Semicircular drum wall (y_floor .. y_spring)
    bm = bmesh.new()
    yb = y_floor - plunge_depth
    in_bot, in_top, out_bot, out_top = [], [], [], []
    for s in range(segs + 1):
        a = ang0 + (ang1 - ang0) * s / segs
        ca, sa = math.cos(a), math.sin(a)
        in_bot.append(bm.verts.new(tj(cx + r_in * ca, yb, cz + r_in * sa)))
        in_top.append(bm.verts.new(tj(cx + r_in * ca, y_spring, cz + r_in * sa)))
        out_bot.append(bm.verts.new(tj(cx + r_out * ca, yb, cz + r_out * sa)))
        out_top.append(bm.verts.new(tj(cx + r_out * ca, y_spring, cz + r_out * sa)))

    for s in range(segs):
        for quad, mat in (
            ((out_bot[s], out_bot[s + 1], out_top[s + 1], out_top[s]), MAT_LIMESTONE),
            ((in_bot[s], in_top[s], in_top[s + 1], in_bot[s + 1]), int_mat),
            ((in_top[s], out_top[s], out_top[s + 1], in_top[s + 1]), MAT_LIMESTONE),
            ((in_bot[s], in_bot[s + 1], out_bot[s + 1], out_bot[s]), MAT_WEATHERED),
        ):
            try:
                f = bm.faces.new(quad)
                f.material_index = mat
            except ValueError:
                pass
    for idx in (0, segs):
        try:
            f = bm.faces.new((in_bot[idx], out_bot[idx], out_top[idx], in_top[idx]))
            f.material_index = MAT_LIMESTONE
        except ValueError:
            pass
    merge_bm_multimat(dst, bm)

    # 2. Watertight smooth pale-plaster half-dome shell (y_spring .. y_spring + r_out)
    bm_d = bmesh.new()
    in_rings = []
    out_rings = []
    for r_i in range(rings + 1):
        phi = (math.pi * 0.5) * r_i / rings  # 0 (equator) -> pi/2 (pole)
        cp = math.cos(phi)
        sp = math.sin(phi)
        if r_i == rings:
            # Tiny pole radius avoids degenerate zero-area cap while staying watertight
            cp_eff = 0.02
        else:
            cp_eff = cp
        ir = []
        or_ = []
        for s in range(segs + 1):
            a = ang0 + (ang1 - ang0) * s / segs
            ca, sa = math.cos(a), math.sin(a)
            ir.append(bm_d.verts.new(tj(cx + r_in * cp_eff * ca, y_spring + r_in * sp, cz + r_in * cp_eff * sa)))
            or_.append(bm_d.verts.new(tj(cx + r_out * cp_eff * ca, y_spring + r_out * sp, cz + r_out * cp_eff * sa)))
        in_rings.append(ir)
        out_rings.append(or_)

    for r_i in range(rings):
        for s in range(segs):
            try:
                fo = bm_d.faces.new((out_rings[r_i][s], out_rings[r_i][s + 1], out_rings[r_i + 1][s + 1], out_rings[r_i + 1][s]))
                fo.material_index = ext_mat
            except ValueError:
                pass
            try:
                fi = bm_d.faces.new((in_rings[r_i][s], in_rings[r_i + 1][s], in_rings[r_i + 1][s + 1], in_rings[r_i][s + 1]))
                fi.material_index = int_mat
            except ValueError:
                pass
        # Front vertical arch cut thickness caps at s=0 and s=segs
        for s_idx in (0, segs):
            try:
                fc = bm_d.faces.new((in_rings[r_i][s_idx], out_rings[r_i][s_idx], out_rings[r_i + 1][s_idx], in_rings[r_i + 1][s_idx]))
                fc.material_index = ext_mat
            except ValueError:
                pass
    # Base ring cap & tiny top pole cap
    for s in range(segs):
        try:
            fb = bm_d.faces.new((in_rings[0][s], in_rings[0][s + 1], out_rings[0][s + 1], out_rings[0][s]))
            fb.material_index = MAT_LIMESTONE
        except ValueError:
            pass
        try:
            ft = bm_d.faces.new((in_rings[rings][s], out_rings[rings][s], out_rings[rings][s + 1], in_rings[rings][s + 1]))
            ft.material_index = ext_mat
        except ValueError:
            pass

    merge_bm_multimat(dst, bm_d)

    # Molded exterior cornice ring at drum springing
    bm_c = bmesh.new()
    cr0 = r_out - 0.02
    cr1 = r_out + 0.16
    for s in range(segs):
        a0 = ang0 + (ang1 - ang0) * s / segs
        a1 = ang0 + (ang1 - ang0) * (s + 1) / segs
        pts = [
            (cx + cr0 * math.cos(a0), cz + cr0 * math.sin(a0)),
            (cx + cr1 * math.cos(a0), cz + cr1 * math.sin(a0)),
            (cx + cr1 * math.cos(a1), cz + cr1 * math.sin(a1)),
            (cx + cr0 * math.cos(a1), cz + cr0 * math.sin(a1)),
        ]
        add_tj_quad_prism(dst, pts, y_spring - 0.22, y_spring + 0.08, MAT_FRIEZE)
    bm_c.free()


def add_tj_exposed_dome(
    dst,
    cx: float,
    cz: float,
    inner_r: float,
    y_spring: float,
    thickness: float = 0.45,
    oculus_r: float = 0.0,
    segs: int = 24,
    rings: int = 10,
    ext_mat=MAT_VAULT_PLASTER,
    int_mat=MAT_VAULT,
):
    """
    Watertight full 360-deg Roman hemispherical dome with smooth pale-plaster exterior
    and coffered interior (optional central skylight oculus for the Circular Laconicum!).
    """
    r_in = inner_r
    r_out = inner_r + thickness
    phi_max = math.pi * 0.5 - (math.asin(min(0.85, oculus_r / max(0.2, r_in))) if oculus_r > 0.05 else 0.04)

    bm = bmesh.new()
    in_rings, out_rings = [], []
    for r_i in range(rings + 1):
        phi = phi_max * r_i / rings
        cp, sp = math.cos(phi), math.sin(phi)
        ir, or_ = [], []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            ir.append(bm.verts.new(tj(cx + r_in * cp * ca, y_spring + r_in * sp, cz + r_in * cp * sa)))
            or_.append(bm.verts.new(tj(cx + r_out * cp * ca, y_spring + r_out * sp, cz + r_out * cp * sa)))
        in_rings.append(ir)
        out_rings.append(or_)

    for r_i in range(rings):
        for s in range(segs):
            ns = (s + 1) % segs
            try:
                fo = bm.faces.new((out_rings[r_i][s], out_rings[r_i][ns], out_rings[r_i + 1][ns], out_rings[r_i + 1][s]))
                fo.material_index = ext_mat
            except ValueError:
                pass
            try:
                fi = bm.faces.new((in_rings[r_i][s], in_rings[r_i + 1][s], in_rings[r_i + 1][ns], in_rings[r_i][ns]))
                fi.material_index = int_mat
            except ValueError:
                pass
    # Bottom ring & top oculus/pole cap
    for s in range(segs):
        ns = (s + 1) % segs
        try:
            fb = bm.faces.new((in_rings[0][s], in_rings[0][ns], out_rings[0][ns], out_rings[0][s]))
            fb.material_index = MAT_LIMESTONE
        except ValueError:
            pass
        try:
            ft = bm.faces.new((in_rings[rings][s], out_rings[rings][s], out_rings[rings][ns], in_rings[rings][ns]))
            ft.material_index = MAT_FRIEZE if oculus_r > 0.05 else ext_mat
        except ValueError:
            pass
    if oculus_r <= 0.05:
        try:
            fc_out = bm.faces.new(out_rings[rings])
            fc_out.material_index = ext_mat
            fc_in = bm.faces.new(list(reversed(in_rings[rings])))
            fc_in.material_index = int_mat
        except ValueError:
            pass

    merge_bm_multimat(dst, bm)
