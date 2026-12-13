#!/usr/bin/env python3
"""
aquae_sulis_v3/spec.py — Single Source of Truth for the TRUE 1:1 Metric 4th-Century AD
Roman Baths at Bath (Aquae Sulis), directly digitized from:
  - W.H. Knowles (1926), Archaeologia Vol. LXXV, Plate I (exact 9.80 px/m scale)
  - Barry Cunliffe & Peter Davenport (1985/1988), The Temple of Sulis Minerva at Bath
  - Eleri H. Cousins (2020), The Sanctuary at Bath in the Roman Empire (Ch. 3 & Ch. 5)
  - Official Roman Baths Museum Tactile Floorplan & 4th-Century Scale Model
  - BaNES HER 61600, 67986 (Great Drain), 70340 (Sacred Spring), 61603 (Temple)

STAGE 1 (CUTAWAY_MODE = True):
  Open-top architectural floor-level + cutaway walls (height = 2.95 m above local floor)
  with crisp limestone section-cap coping, exact floor elevations, stone steps, recessed
  pools, 3 Sacred Spring South viewing windows, exposed hypocaust brick pilae, exterior
  sunken stoking yards (S1 NE & S2 SW), and the open-top walkable NORTH Great Drain!
STAGE 2 (CUTAWAY_MODE = False):
  Same exact locked floor & doorway coordinates with full upper masonry, clerestories,
  exposed pale-plaster barrel vaults, domes, Corinthian columns, Gorgon pediment & roofs.

Three.js World Coordinates (meters, Y-up):
  X: West (-X) .. East (+X)   (Origin X=0 = center of Great Bath)
  Y: Up (+Y)                  (Datum Z = 0.00 m = Great Bath Roman Pavement)
  Z: North (-Z) .. South (+Z) (Origin Z=0 = center of Great Bath)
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

# Reuse battle-tested watertight primitives & 17-slot v2 material pipeline
from aquae_sulis_v2.spec import (
    OUT_DIR,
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
    MAT_VAULT_PLASTER,
    MAT_GYM_SAND,
    MATERIAL_SPECS_V2,
    get_or_create_materials_v2,
    finalize_wing_v2,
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
    add_tj_tiled_roof_slope,
    add_tj_carved_baluster,
    add_tj_wall_niche,
    add_tj_annular_ring,
    add_tj_wall_with_openings,
    export_objects_glb,
)

# ==============================================================================
# STAGE FLAG & ARCHITECTURAL CUTAWAY HEIGHT
# ==============================================================================
CUTAWAY_MODE = True       # Stage 1: Open-top floorplan + cutaway walls for review!
CUT_WALL_H = 2.95         # Height of cutaway masonry walls above local floor
CUT_LOW_H = 1.85          # Cutaway height for outer courtyard / garden perimeter walls
CAP_H = 0.08              # Crisp architectural section-cut cap thickness

# ==============================================================================
# 1. VERIFIED FLOOR ELEVATIONS (METERS RELATIVE TO KNOWLES DATUM Z = 0.00 m)
# ==============================================================================
Y_TEMPLE_PODIUM = 3.35    # >2.2 m above Temple Courtyard (+1.15 m)
Y_TEMPLE_COURT  = 1.15    # Temple Inner Courtyard, Outer Peristyle, W. NE Plaza & Spring N. Ledge
Y_PLAZA_EAST    = 0.45    # Lower East terrace of NE Civic Plaza (below 4-step N-S stair flight)
Y_HYP_FLOOR     = 0.65    # Raised suspensura hypocaust floors (Rooms L, Oblong, Ante, M, O/P, F, E)
Y_SPRING_WATER  = 0.55    # Sacred Spring 46C water surface (hydrostatic head feeding Great Bath!)
Y_DATUM         = 0.00    # Main Bath House Roman Pavement (Datum Z)
Y_LATRINE       = -0.76   # Knowles Plate I: "FLOOR 2'-6\" BELOW GENERAL LEVEL"
Y_FURNACE_W     = -1.30   # Exterior SW West Furnace stoking pit (S2)
Y_FURNACE_E     = -1.52   # Knowles Plate I: "STONE FL. 5'-0\" BELOW Z" (S1)
Y_GREAT_DRAIN   = -2.00   # Walkable vaulted North Great Drain culvert floor (BaNES HER 67986)

# ==============================================================================
# 2. TRUE 1:1 METRIC SPATIAL COORDINATES (DIGITIZED FROM KNOWLES PLATE I, 9.80 px/m)
# ==============================================================================

# --- A. Great Bath Basilica Hall (Center, Y = 0.00) ---
GB_X0, GB_X1 = -16.8, 16.8           # 33.6 m E-W (110 Roman ft)
GB_Z0, GB_Z1 = -10.5, 10.5           # 21.0 m N-S (68 Roman ft)
GB_POOL = (-11.8, 11.8, -5.4, 5.4)   # 23.6 m x 10.8 m stepped lead pool (water Y=-0.18, floor Y=-1.50)
GB_PIER_XS = (-12.2, -7.32, -2.44, 2.44, 7.32, 12.2)
GB_PIER_Z = 5.85
# All 6 Exedrae are 100% SOLID-BACKED!
GB_EXEDRA_WEST_X = -10.8
GB_EXEDRA_EAST_X =  10.8
GB_EXEDRA_R = 3.1                    # 4 semicircular apses reaching Z = +/-13.6
GB_EXEDRA_RECT_X0, GB_EXEDRA_RECT_X1 = -3.8, 3.8
GB_EXEDRA_RECT_D = 3.1               # 2 rectangular alcoves reaching Z = +/-13.6

# --- B. Sacred Spring Reservoir Enclosure (NW, RESTRICTED!) ---
SS_X0, SS_X1 = -33.7, -12.3          # 21.4 m E-W massive vaulted enclosure
SS_Z0, SS_Z1 = -24.6, -10.5          # 14.1 m N-S enclosure
# Irregular octagonal lead-lined tank filling enclosure wall-to-wall (water Y = +0.55 m!)
SS_TANK_POLY = [
    (-30.5, -22.8),
    (-21.0, -23.4),
    (-14.8, -20.5),
    (-14.2, -14.2),
    (-17.8, -11.5),
    (-26.5, -11.4),
    (-31.4, -15.2),
    (-31.5, -20.2),
]
# Narrow Priest / Solitary Offering Ledge inside North Door P1 ONLY (Y = +1.15 m, NO loop!)
SS_LEDGE_X0, SS_LEDGE_X1 = -24.8, -21.4
SS_LEDGE_Z0, SS_LEDGE_Z1 = -24.5, -23.1
# Vaulted Dead-End Viewing Passage South of Sacred Spring (Y = 0.00 m, entered ONLY via D1 from GB NW!)
SS_PASS_X0, SS_PASS_X1 = -28.1, -16.8
SS_PASS_Z0, SS_PASS_Z1 = -10.5, -6.3

# --- C. Circular Bath (Frigidarium, Y = 0.00) ---
CB_X0, CB_X1 = -28.1, -16.8          # 11.3 m wide (Knowles: 36'-8")
CB_Z0, CB_Z1 = -6.3, 6.3             # 12.6 m N-S
CB_POOL_CX, CB_POOL_CZ, CB_POOL_R = -22.45, 0.0, 4.25

# --- D. South Vestibule, Paved Forecourt, Latrine Passage, Sunken Latrine & South Gym ---
VEST_X0, VEST_X1 = -28.1, -16.8      # Y = 0.00 (Hub South of Circular Bath)
VEST_Z0, VEST_Z1 = 6.3, 10.5

FORE_X0, FORE_X1 = -28.1, -19.5      # Paved Forecourt (Y = 0.00, Main SW Entry E0 -> E1)
FORE_Z0, FORE_Z1 = 10.5, 23.4

LPASS_X0, LPASS_X1 = -19.5, -13.7    # Latrine & Gym Connector Passage (Y = 0.00, D9 -> G1)
LPASS_Z0, LPASS_Z1 = 10.5, 17.1

LATRINE_X0, LATRINE_X1 = -19.5, -13.7  # Sunken Flushed Latrine (Y = -0.76 m!)
LATRINE_Z0, LATRINE_Z1 = 17.1, 23.4

GYM_X0, GYM_X1 = -13.7, 32.0         # South Outdoor Roman Gym (Palaestra, Y = 0.00)
GYM_Z0, GYM_Z1 = 13.6, 22.5          # South Dwarf-Wall Colonnaded Portico at Z = 18.3..22.5
GYM_PORTICO_Z0 = 18.3

# --- E. Men's West Heated Suite ---
# Raised Hypocaust Rooms (Y = +0.65 m):
OBLONG_X0, OBLONG_X1 = -38.0, -28.1  # Oblong Hot Bath + North Apse + NW Boiler
OBLONG_Z0, OBLONG_Z1 = -6.3, 0.1
OBLONG_POOL = (-36.5, -29.6, -5.0, -1.2)

W_TEP_X0, W_TEP_X1 = -38.0, -28.1    # Room L (Men's Tepidarium, Y = +0.65)
W_TEP_Z0, W_TEP_Z1 = 0.1, 6.3

W_ATT_X0, W_ATT_X1 = -38.0, -28.1    # Small SW Bath + Laconicum Ante (C/A) + Attendant? (B)
W_ATT_Z0, W_ATT_Z1 = 6.3, 10.8

LAC_CX, LAC_CZ, LAC_R = -35.2, 13.7, 2.95  # Room M (Circular Domed Laconicum, Y = +0.65)

W_CALD_X0, W_CALD_X1 = -44.9, -38.0  # Rooms O & P (West Caldarium, Y = +0.65)
W_CALD_Z0, W_CALD_Z1 = 6.3, 15.4

# Ground-Level West Rooms (Y = 0.00 m):
W_ANTE_X0, W_ANTE_X1 = -44.9, -38.0  # Room N (Ante Room + North Passage, Y = 0.00)
W_ANTE_Z0, W_ANTE_Z1 = -0.4, 6.3

W_BATH_X0, W_BATH_X1 = -52.0, -44.9  # Far-West Swimming Bath (Y = 0.00, SE steps!)
W_BATH_Z0, W_BATH_Z1 = -4.3, 6.8
W_BATH_POOL = (-50.8, -46.1, -3.1, 5.6)

# Staff-Only Exterior SW Furnace Stoking Yard (Y = -1.30 m):
W_FURN_X0, W_FURN_X1 = -50.5, -44.9
W_FURN_Z0, W_FURN_Z1 = 7.5, 15.4

# --- F. East / Lucas Bath & Women's East Suite ---
LUCAS_X0, LUCAS_X1 = 16.8, 27.9      # 11.1 m wide symmetrical twin of Circular Bath! (Y = 0.00)
LUCAS_Z0, LUCAS_Z1 = -10.5, 10.5
LUCAS_POOL = (19.6, 25.1, -5.5, 5.5)
LUCAS_APSE_CX, LUCAS_APSE_R = 22.35, 3.0  # North (Z=-10.5) & South (Z=+10.5) domed plunges, 5'-0" deep!

E_SUITE_X0, E_SUITE_X1 = 27.9, 40.7  # 12.8 m wide Women's East Suite
# North Twin Hot Plunges (+0.50m) & Central Staff Furnace (Y = -1.52m):
E_NORTH_Z0, E_NORTH_Z1 = -13.2, -7.7
E_PLUNGE_W_CX, E_PLUNGE_E_CX, E_PLUNGE_CZ, E_PLUNGE_R = 30.2, 38.4, -9.8, 1.95
E_FURN_X0, E_FURN_X1 = 32.5, 36.1
E_FURN_YARD_X0, E_FURN_YARD_X1 = 28.0, 38.5
E_FURN_YARD_Z0, E_FURN_YARD_Z1 = -16.0, -13.2

# Raised Hypocaust Rooms (Y = +0.65 m):
E_CALD_Z0, E_CALD_Z1 = -7.7, -0.4    # Room F (Women's Caldarium, Y = +0.65)
E_TEP_Z0,  E_TEP_Z1  = -0.4,  6.5    # Room E (Women's Tepidarium & Hippocamp Mosaic, Y = +0.65)

# Ground-Level East Rooms (Y = 0.00 m):
E_APOD_Z0, E_APOD_Z1 =  6.5, 11.5    # Room D (Women's Apodyterium & Cistern, Y = 0.00)
E_SE_X0,   E_SE_X1   = 32.0, 40.7    # SE Barrel-Vaulted Entrance Hall (Y = 0.00, E2 + G2 + D19)
E_SE_Z0,   E_SE_Z1   = 11.5, 22.5

# --- G. Temple Precinct of Sulis Minerva (NW, Y = +1.15 m, SEALED from Baths!) ---
TP_X0, TP_X1 = -56.0, -12.3
TP_Z0, TP_Z1 = -56.0, -24.6
TP_PORTICO_W = 4.6
TEMPLE_CZ = -38.0
TEMPLE_POD_X0, TEMPLE_POD_X1 = -45.0, -32.0
TEMPLE_POD_Z0, TEMPLE_POD_Z1 = -44.0, -32.0
TEMPLE_STEPS_X1 = -28.5
ALTAR_CX, ALTAR_CZ = -22.0, -38.0
N_CHAPEL = (-32.5, -28.0, -47.0, -43.5)
S_CHAPEL = (-32.5, -28.0, -32.5, -29.0)

# --- H. NE Civic Plaza, Tholos, Market Portico & Exterior Connecting Streets ---
NP_X0, NP_X1 = -12.3, 40.7
NP_Z0, NP_Z1 = -56.0, -17.0
NP_STEP_X = 16.5                     # Monumental 4-step N-S stair flight: West (+1.15m) -> East (+0.45m)
THOLOS_CX, THOLOS_CZ, THOLOS_R = 9.5, -32.0, 4.6

# Exterior East & South Streets connecting Temple East Gate -> SW & SE Bath Entrances!
E_STREET_X0, E_STREET_X1 = 40.7, 45.0
E_STREET_Z0, E_STREET_Z1 = -17.0, 23.4
S_STREET_X0, S_STREET_X1 = -54.0, 45.0
S_STREET_Z0, S_STREET_Z1 = 23.4, 29.0

# --- I. Real Walkable NORTH Great Drain Culvert (Z = -17.0 m, Y = -2.00 m!) ---
GD_Z = -17.0
GD_W = 1.50                          # 1.50 m interior width (Z = -17.75 .. -16.25)
GD_X0, GD_X1 = -12.3, 35.5           # Sacred Spring East ARCH -> NE Furnace -> curves SE to Avon!

# ==============================================================================
# 3. COMPLETE VERIFIED DOORWAY & OPENING REGISTRY (29 ARCHAEOLOGICAL OPENINGS!)
#    (axis='z': wall runs along Z at fixed X='pos', opening spans Z=c0..c1)
#    (axis='x': wall runs along X at fixed Z='pos', opening spans X=c0..c1)
# ==============================================================================
DOORWAYS = {
    # Temple Precinct & Sacred Spring
    "T1_tp_east_gate":     {"axis": "z", "pos": -12.3, "c0": -40.0, "c1": -36.0, "y": Y_TEMPLE_COURT,  "h": 2.95, "access": "public_worship"},
    "P0_temple_cella":     {"axis": "z", "pos": -32.0, "c0": -39.2, "c1": -36.8, "y": Y_TEMPLE_PODIUM, "h": 2.95, "access": "priests_only"},
    "P1_spring_north":     {"axis": "x", "pos": -24.6, "c0": -24.0, "c1": -22.2, "y": Y_TEMPLE_COURT,  "h": 2.80, "access": "priests_solitary"},
    # 3 Elevated South Viewing Windows from Viewing Passage -> Sacred Spring (NOT floor doorways!)
    "W3_spring_win_w":     {"axis": "x", "pos": -10.5, "c0": -25.2, "c1": -23.6, "y": 1.15,            "h": 1.65, "access": "window_only"},
    "W3_spring_win_c":     {"axis": "x", "pos": -10.5, "c0": -22.9, "c1": -21.3, "y": 1.15,            "h": 1.65, "access": "window_only"},
    "W3_spring_win_e":     {"axis": "x", "pos": -10.5, "c0": -20.6, "c1": -19.0, "y": 1.15,            "h": 1.65, "access": "window_only"},
    # Main Public Bath House Street Entrances (SW Forecourt & SE East Baths Hall)
    "E0_street_forecourt": {"axis": "x", "pos":  23.4, "c0": -25.4, "c1": -22.2, "y": Y_DATUM,         "h": 2.85, "access": "public_bathers"},
    "E1_forecourt_vest":   {"axis": "x", "pos":  10.5, "c0": -24.6, "c1": -22.0, "y": Y_DATUM,         "h": 2.85, "access": "public_bathers"},
    "E2_street_se_hall":   {"axis": "x", "pos":  22.5, "c0":  34.8, "c1":  38.0, "y": Y_DATUM,         "h": 2.85, "access": "public_bathers"},
    # Great Bath 4 Symmetrical Corner Aisle Portals (ALL 6 EXEDRAE & CENTER W/E WALLS ARE SOLID!)
    "D1_gb_nw_passage":    {"axis": "z", "pos": -16.8, "c0":  -9.6, "c1":  -6.8, "y": Y_DATUM,         "h": 2.95, "access": "public_bathers"},
    "D2_gb_sw_vestibule":  {"axis": "z", "pos": -16.8, "c0":   6.8, "c1":   9.6, "y": Y_DATUM,         "h": 2.95, "access": "public_bathers"},
    "D3_gb_ne_lucas":      {"axis": "z", "pos":  16.8, "c0":  -9.6, "c1":  -6.8, "y": Y_DATUM,         "h": 2.95, "access": "public_bathers"},
    "D4_gb_se_lucas":      {"axis": "z", "pos":  16.8, "c0":   6.8, "c1":   9.6, "y": Y_DATUM,         "h": 2.95, "access": "public_bathers"},
    # Circular Bath Piered South Arcade (North & East walls SOLID!) + SW Door to Men's Suite
    "D5_cb_south_w":       {"axis": "x", "pos":   6.3, "c0": -27.2, "c1": -24.2, "y": Y_DATUM,         "h": 2.95, "access": "public_bathers"},
    "D6_cb_south_e":       {"axis": "x", "pos":   6.3, "c0": -20.5, "c1": -17.6, "y": Y_DATUM,         "h": 2.95, "access": "public_bathers"},
    "D7_cb_sw_to_L":       {"axis": "z", "pos": -28.1, "c0":   3.9, "c1":   5.8, "y": Y_DATUM,         "h": 2.95, "access": "mens_bathers"},
    # Vestibule -> Latrine Passage -> South Gym West & Attendant/Laconicum
    "D9_vest_latrine":     {"axis": "x", "pos":  10.5, "c0": -18.8, "c1": -16.6, "y": Y_DATUM,         "h": 2.85, "access": "public_bathers"},
    "G1_pass_south_gym":   {"axis": "z", "pos": -13.7, "c0":  13.8, "c1":  16.4, "y": Y_DATUM,         "h": 2.85, "access": "public_bathers"},
    "D10_vest_attendant":  {"axis": "z", "pos": -28.1, "c0":   7.2, "c1":   9.2, "y": Y_DATUM,         "h": 2.85, "access": "mens_bathers"},
    # Men's West Heated Suite (Room L, Oblong, Laconicum M, Ante N, West Bath, Caldarium O/P)
    "D11_L_to_oblong":     {"axis": "x", "pos":   0.1, "c0": -33.2, "c1": -31.0, "y": Y_HYP_FLOOR,     "h": 2.75, "access": "mens_bathers"},
    "D12_L_nw_to_N":       {"axis": "z", "pos": -38.0, "c0":   0.4, "c1":   2.4, "y": Y_DATUM,         "h": 2.95, "access": "mens_bathers"},
    "D13_L_to_lac_ante":   {"axis": "x", "pos":   6.3, "c0": -34.2, "c1": -32.2, "y": Y_HYP_FLOOR,     "h": 2.75, "access": "mens_bathers"},
    "D14_N_sw_to_wbath":   {"axis": "z", "pos": -44.9, "c0":   3.4, "c1":   5.6, "y": Y_DATUM,         "h": 2.85, "access": "mens_bathers"},
    "D15_N_to_cald_O":     {"axis": "x", "pos":   6.3, "c0": -43.0, "c1": -40.8, "y": Y_DATUM,         "h": 2.95, "access": "mens_bathers"},
    # Women's East Suite (Lucas SE -> Room D -> Room E -> Room F -> Twin NE Plunges; SE Hall <-> Gym)
    "D16_lucas_se_to_D":   {"axis": "z", "pos":  27.9, "c0":   7.2, "c1":   9.6, "y": Y_DATUM,         "h": 2.85, "access": "womens_bathers"},
    "D17_D_to_E":          {"axis": "x", "pos":   6.5, "c0":  31.2, "c1":  33.6, "y": Y_DATUM,         "h": 2.95, "access": "womens_bathers"},
    "D18_E_to_F":          {"axis": "x", "pos":  -0.4, "c0":  33.2, "c1":  35.6, "y": Y_HYP_FLOOR,     "h": 2.75, "access": "womens_bathers"},
    "D19_D_to_se_hall":    {"axis": "x", "pos":  11.5, "c0":  34.2, "c1":  36.8, "y": Y_DATUM,         "h": 2.85, "access": "womens_bathers"},
    "G2_se_hall_gym":      {"axis": "z", "pos":  32.0, "c0":  15.0, "c1":  17.8, "y": Y_DATUM,         "h": 2.85, "access": "public_bathers"},
    # Staff-Only Exterior Sunken Furnaces
    "S1_ne_furnace":       {"axis": "x", "pos": -13.2, "c0":  33.0, "c1":  35.4, "y": Y_FURNACE_E,     "h": 2.60, "access": "staff_only"},
    "S2_sw_furnace":       {"axis": "z", "pos": -50.5, "c0":  10.0, "c1":  12.4, "y": Y_FURNACE_W,     "h": 2.60, "access": "staff_only"},
}


# ==============================================================================
# 4. FLOOR-UP ARCHITECTURAL CUTAWAY PRIMITIVES (STAGE 1 & STAGE 2 READY)
# ==============================================================================

def add_cutaway_wall(
    dst,
    axis: str,
    fixed_coord: float,
    span0: float,
    span1: float,
    y_floor: float,
    wall_h: float = CUT_WALL_H,
    thickness: float = 0.72,
    openings=None,
    mat_idx=MAT_LIMESTONE,
    dado_h: float = 0.92,
    dado_mat=MAT_WEATHERED,
    cap_mat=MAT_FRIEZE,
    skirt_depth: float = 0.55,
):
    """
    Watertight floor-up Roman wall with exact openings `[(c0, c1, oy0, oy1), ...]`,
    molded jambs/thresholds, lower weathered dado, underground foundation skirt,
    and a crisp architectural section-cut top coping cap (Stage 1 cutaway clarity!).
    """
    y0 = y_floor
    y1 = y_floor + wall_h
    t2 = thickness * 0.5
    s0, s1 = min(span0, span1), max(span0, span1)

    # Continuous solid foundation skirt below floor level (prevents any seam gaps on stepped rooms!)
    if skirt_depth > 0.01:
        if axis == "x":
            add_tj_box(dst, s0, s1, y0 - skirt_depth, y0 + 0.01, fixed_coord - t2, fixed_coord + t2, MAT_WEATHERED)
        else:
            add_tj_box(dst, fixed_coord - t2, fixed_coord + t2, y0 - skirt_depth, y0 + 0.01, s0, s1, MAT_WEATHERED)

    ops = []
    if openings:
        for o in openings:
            c0, c1, oy0, oy1 = o
            ops.append((max(s0, min(c0, c1)), min(s1, max(c0, c1)), oy0, min(y1, oy1)))
        ops.sort(key=lambda x: x[0])

    # Emit clean wall segments & jambs without zero-height lintels on full-height cutaway openings!
    def _emit_wall_seg(p0, p1, py0, py1):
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

    cur = s0
    for (c0, c1, oy0, oy1) in ops:
        if c0 > cur + 1e-3:
            _emit_wall_seg(cur, c0, y0, y1)
        if oy0 > y0 + 1e-3:
            _emit_wall_seg(c0, c1, y0, oy0)
        if oy1 < y1 - 1e-3:
            _emit_wall_seg(c0, c1, oy1, y1)
        # Molded jambs (strictly stopping 0.01m below y1 so zero Z-fighting with top cap!)
        if oy0 <= y0 + 0.08:
            jt = 0.12
            j_top = min(oy1, y1 - 0.01)
            if j_top > y0 + 0.10:
                if axis == "x":
                    add_tj_box(dst, c0 - jt, c0 + 0.01, y0, j_top, fixed_coord - t2 - 0.03, fixed_coord + t2 + 0.03, MAT_WEATHERED)
                    add_tj_box(dst, c1 - 0.01, c1 + jt, y0, j_top, fixed_coord - t2 - 0.03, fixed_coord + t2 + 0.03, MAT_WEATHERED)
                else:
                    add_tj_box(dst, fixed_coord - t2 - 0.03, fixed_coord + t2 + 0.03, y0, j_top, c0 - jt, c0 + 0.01, MAT_WEATHERED)
                    add_tj_box(dst, fixed_coord - t2 - 0.03, fixed_coord + t2 + 0.03, y0, j_top, c1 - 0.01, c1 + jt, MAT_WEATHERED)
            # Only emit architrave lintel when there is actual solid wall above the opening (never zero-height!)
            if y1 - oy1 >= 0.14:
                l_top = min(y1 - 0.01, oy1 + 0.20)
                if axis == "x":
                    add_tj_box(dst, c0 - jt, c1 + jt, oy1, l_top, fixed_coord - t2 - 0.05, fixed_coord + t2 + 0.05, MAT_FRIEZE)
                else:
                    add_tj_box(dst, fixed_coord - t2 - 0.05, fixed_coord + t2 + 0.05, oy1, l_top, c0 - jt, c1 + jt, MAT_FRIEZE)
        cur = max(cur, c1)
    if s1 > cur + 1e-3:
        _emit_wall_seg(cur, s1, y0, y1)

    # Architectural section-cut top coping cap ONLY along solid wall spans (cleanly skipped over full-height doorways!)
    cap_w = t2 + 0.04
    cursor = s0
    for (c0, c1, oy0, oy1) in ops:
        if c0 > cursor + 0.02:
            if axis == "x":
                add_tj_box(dst, cursor, c0, y1, y1 + CAP_H, fixed_coord - cap_w, fixed_coord + cap_w, cap_mat)
            else:
                add_tj_box(dst, fixed_coord - cap_w, fixed_coord + cap_w, y1, y1 + CAP_H, cursor, c0, cap_mat)
        # If there's masonry wall lintel above a window/short opening, cap it too
        if oy1 < y1 - 0.12:
            if axis == "x":
                add_tj_box(dst, c0, c1, y1, y1 + CAP_H, fixed_coord - cap_w, fixed_coord + cap_w, cap_mat)
            else:
                add_tj_box(dst, fixed_coord - cap_w, fixed_coord + cap_w, y1, y1 + CAP_H, c0, c1, cap_mat)
        # Threshold slab at floor level for floor doorways
        if oy0 <= y0 + 0.08:
            if axis == "x":
                add_tj_box(dst, c0, c1, y0 - 0.06, y0 + 0.015, fixed_coord - t2 - 0.05, fixed_coord + t2 + 0.05, MAT_FRIEZE)
            else:
                add_tj_box(dst, fixed_coord - t2 - 0.05, fixed_coord + t2 + 0.05, y0 - 0.06, y0 + 0.015, c0, c1, MAT_FRIEZE)
        cursor = max(cursor, c1)
    if s1 > cursor + 0.02:
        if axis == "x":
            add_tj_box(dst, cursor, s1, y1, y1 + CAP_H, fixed_coord - cap_w, fixed_coord + cap_w, cap_mat)
        else:
            add_tj_box(dst, fixed_coord - cap_w, fixed_coord + cap_w, y1, y1 + CAP_H, cursor, s1, cap_mat)


def add_cutaway_apse_drum(
    dst,
    cx: float,
    cz: float,
    inner_r: float,
    y_floor: float,
    wall_h: float = CUT_WALL_H,
    dir_angle: float = -math.pi * 0.5,
    wall_t: float = 0.65,
    int_mat=MAT_OPUS_RED,
    ext_mat=MAT_LIMESTONE,
    cap_mat=MAT_FRIEZE,
    segs: int = 18,
    plunge_depth: float = 0.0,
):
    """
    Watertight 100% SOLID-BACKED semicircular exedra / plunge apse drum (cutaway height)
    with crisp architectural coping cap and curved interior floor/basin!
    `dir_angle`: outward bulge in Three.js XZ (0=+X, pi/2=+Z South, -pi/2=-Z North, pi=-X).
    """
    r_in = inner_r
    r_out = inner_r + wall_t
    ang0 = dir_angle - math.pi * 0.5
    ang1 = dir_angle + math.pi * 0.5
    y_bot = y_floor - plunge_depth - 0.35
    y_top = y_floor + wall_h

    bm = bmesh.new()
    in_b, in_t, out_b, out_t = [], [], [], []
    for s in range(segs + 1):
        a = ang0 + (ang1 - ang0) * s / segs
        ca, sa = math.cos(a), math.sin(a)
        in_b.append(bm.verts.new(tj(cx + r_in * ca, y_bot, cz + r_in * sa)))
        in_t.append(bm.verts.new(tj(cx + r_in * ca, y_top, cz + r_in * sa)))
        out_b.append(bm.verts.new(tj(cx + r_out * ca, y_bot, cz + r_out * sa)))
        out_t.append(bm.verts.new(tj(cx + r_out * ca, y_top, cz + r_out * sa)))

    for s in range(segs):
        for quad, mat in (
            ((out_b[s], out_b[s + 1], out_t[s + 1], out_t[s]), ext_mat),
            ((in_b[s], in_t[s], in_t[s + 1], in_b[s + 1]), int_mat),
            ((in_t[s], out_t[s], out_t[s + 1], in_t[s + 1]), cap_mat),
            ((in_b[s], in_b[s + 1], out_b[s + 1], out_b[s]), MAT_WEATHERED),
        ):
            try:
                f = bm.faces.new(quad)
                f.material_index = mat
            except ValueError:
                pass
    for idx in (0, segs):
        try:
            f = bm.faces.new((in_b[idx], out_b[idx], out_t[idx], in_t[idx]))
            f.material_index = ext_mat
        except ValueError:
            pass
    merge_bm_multimat(dst, bm)

    # Semicircular floor slab (or sunken plunge floor) inside the apse
    y_f = y_floor - plunge_depth
    floor_thick = 0.30
    pts = [(cx, cz)]
    for s in range(segs + 1):
        a = ang0 + (ang1 - ang0) * s / segs
        pts.append((cx + (r_in + 0.08) * math.cos(a), cz + (r_in + 0.08) * math.sin(a)))
    for s in range(segs):
        add_tj_quad_prism(dst, [pts[0], pts[s + 1], pts[s + 2], pts[0]], y_f - floor_thick, y_f,
                          MAT_LEAD if plunge_depth > 0.3 else MAT_FLAGSTONE)


def add_stone_steps(
    dst,
    axis: str,
    start_coord: float,
    end_coord: float,
    perp0: float,
    perp1: float,
    y_start: float,
    y_end: float,
    num_steps: int = 4,
    mat_idx=MAT_FRIEZE,
):
    """
    Watertight stepped Roman limestone stair flight rising or descending cleanly along `axis`
    ('x' or 'z') from (start_coord, y_start) to (end_coord, y_end), spanning perp0..perp1.
    """
    p0, p1 = min(perp0, perp1), max(perp0, perp1)
    y_base = min(y_start, y_end) - 0.35
    for i in range(num_steps):
        t0 = i / num_steps
        t1 = (i + 1) / num_steps
        c0 = start_coord + (end_coord - start_coord) * t0
        c1 = start_coord + (end_coord - start_coord) * t1
        # Step top surface smoothly interpolates between y_start and y_end
        y_step = y_start + (y_end - y_start) * ((i + 0.5) / num_steps)
        ca, cb = min(c0, c1), max(c0, c1)
        if axis == "x":
            add_tj_box(dst, ca, cb, y_base, y_step, p0, p1, mat_idx)
        else:
            add_tj_box(dst, p0, p1, y_base, y_step, ca, cb, mat_idx)


def add_recessed_pool_basin(
    dst,
    x0: float,
    x1: float,
    z0: float,
    z1: float,
    y_rim: float,
    depth: float,
    step_sides=("all",),
    num_steps: int = 4,
    floor_mat=MAT_LEAD,
    step_mat=MAT_SINTER,
):
    """
    Watertight rectangular recessed Roman thermal pool basin with stone steps descending
    from y_rim down to y_rim - depth, lined with lead or opus signinum.
    """
    y_bot = y_rim - depth
    # Thick pool floor slab
    add_tj_box(dst, x0 - 0.35, x1 + 0.35, y_bot - 0.35, y_bot, z0 - 0.35, z1 + 0.35, floor_mat)
    # Perimeter vertical basin retaining walls (top stopped 0.025m below y_rim -> ZERO coplanar Z-fighting with paving!)
    wt = 0.32
    y_wall_top = y_rim - 0.025
    add_tj_box(dst, x0 - wt, x0, y_bot - 0.25, y_wall_top, z0 - wt, z1 + wt, step_mat)
    add_tj_box(dst, x1, x1 + wt, y_bot - 0.25, y_wall_top, z0 - wt, z1 + wt, step_mat)
    add_tj_box(dst, x0, x1, y_bot - 0.25, y_wall_top, z0 - wt, z0, step_mat)
    add_tj_box(dst, x0, x1, y_bot - 0.25, y_wall_top, z1, z1 + wt, step_mat)

    sides = set(step_sides)
    all_s = "all" in sides
    step_w = 0.32
    for i in range(num_steps):
        sy = y_rim - (depth * (i + 1) / (num_steps + 1))
        inset = (i + 1) * step_w
        prev = i * step_w
        if all_s or "north" in sides:
            add_tj_box(dst, x0 + (prev if all_s else 0), x1 - (prev if all_s else 0), y_bot, sy, z0 + prev, z0 + inset, step_mat)
        if all_s or "south" in sides:
            add_tj_box(dst, x0 + (prev if all_s else 0), x1 - (prev if all_s else 0), y_bot, sy, z1 - inset, z1 - prev, step_mat)
        if all_s or "west" in sides:
            add_tj_box(dst, x0 + prev, x0 + inset, y_bot, sy, z0 + (inset if all_s else 0), z1 - (inset if all_s else 0), step_mat)
        if all_s or "east" in sides:
            add_tj_box(dst, x1 - inset, x1 - prev, y_bot, sy, z0 + (inset if all_s else 0), z1 - (inset if all_s else 0), step_mat)


def add_pilae_grid(dst, x0: float, x1: float, z0: float, z1: float, y_sub: float, y_top: float, spacing: float = 0.85):
    """
    Populates a realistic Roman hypocaust brick pilae array (0.28 m square terracotta tile stacks)
    beneath raised heated rooms so the cutaway underfloor heating structure is genuinely modeled!
    """
    nx = max(1, int((x1 - x0) / spacing))
    nz = max(1, int((z1 - z0) / spacing))
    for ix in range(nx):
        px = x0 + (ix + 0.5) * (x1 - x0) / nx
        for iz in range(nz):
            pz = z0 + (iz + 0.5) * (z1 - z0) / nz
            add_tj_box(dst, px - 0.14, px + 0.14, y_sub, y_top, pz - 0.14, pz + 0.14, MAT_SOOT_BRICK)


def verify_watertight_mesh(obj, name: str):
    """Quick manifold / open-edge check for every exported v3 wing."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    non_man = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    bm.free()
    print(f"[v3-VERIFY] {name}: {tris} tris | open_edges={open_edges} | non_manifold={non_man}")
    return {"tris": tris, "open_edges": open_edges, "non_manifold": non_man}
