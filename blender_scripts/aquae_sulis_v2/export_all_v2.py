#!/usr/bin/env python3
"""
Master Blender 4.0 regeneration script for the 1:1 4th-century AD Aquae Sulis
(Roman Baths of Bath) v2 reconstruction.

Rebuilds and exports all 9 modular watertight GLB assets:
  1. as_great_bath.glb
  2. as_sacred_spring.glb
  3. as_temple_precinct.glb
  4. as_north_plaza_tholos.glb
  5. as_west_baths_mens.glb
  6. as_east_baths_womens.glb
  7. as_south_gym_palaestra.glb
  8. as_subterranean_hypocausts.glb
  9. as_somerset_town_valley.glb

Usage:
  blender --background --python blender_scripts/aquae_sulis_v2/export_all_v2.py
"""
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from build_great_bath import build_great_bath
from build_sacred_spring import build_sacred_spring
from build_temple_precinct import build_temple_precinct
from build_north_plaza import build_north_plaza
from build_west_baths import build_west_baths
from build_east_baths import build_east_baths
from build_south_gym import build_south_gym
from build_hypocausts import build_hypocausts
from build_somerset_town_valley import build_somerset_town_valley


def main():
    t0 = time.time()
    builders = [
        ("Great Bath Basilica Hall", build_great_bath),
        ("Sacred Spring Reservoir", build_sacred_spring),
        ("Temple Sanctuary of Sulis Minerva", build_temple_precinct),
        ("NE Civic Plaza & Freestanding Tholos", build_north_plaza),
        ("Men's West Baths & SW Domed Laconicum", build_west_baths),
        ("Women's East Baths & Lucas Bath", build_east_baths),
        ("South Outdoor Roman Gym & Flushed Latrines", build_south_gym),
        ("Dual Subterranean Hypocausts & Great Drain", build_hypocausts),
        ("Walled Aquae Sulis Town & Somerset Valley", lambda: build_somerset_town_valley(render_preview=False)),
    ]

    print("=" * 72)
    print("AQUAE SULIS v2 — MASTER 1:1 BLENDER REBUILD & GLB EXPORT")
    print("=" * 72)
    for idx, (label, fn) in enumerate(builders, 1):
        ts = time.time()
        print(f"\n[{idx}/{len(builders)}] Building {label}...")
        res = fn()
        print(f"    -> Done in {time.time() - ts:.1f}s: {res}")

    print("\n" + "=" * 72)
    print(f"ALL {len(builders)} AQUAE SULIS v2 GLB WINGS EXPORTED IN {time.time() - t0:.1f}s")
    print("=" * 72)


if __name__ == "__main__":
    main()
