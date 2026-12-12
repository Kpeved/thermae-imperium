"""
Master Blender 4.0 Exporter for the Museum-Grade Bath Roman Baths (Aquae Sulis, c. 3rd-4th c. AD).

Imports all 6 modular high-detail architectural wing builders under `blender_scripts/wings/`,
exports each wing cleanly as an individual `.glb` for portal-aware streaming & culling,
and also exports the complete unified Aquae Sulis complex as `aquae_sulis_complete.glb`!

Run with:
  blender --background --python blender_scripts/gen_bath_roman_baths.py
"""
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from wings.bath_common import export_objects_glb, reset_scene
from wings.wing_great_hall import build_great_bath_hall
from wings.wing_sacred_spring import build_sacred_spring
from wings.wing_temple_precinct import build_temple_precinct
from wings.wing_west_baths import build_west_baths
from wings.wing_east_baths import build_east_baths
from wings.wing_hypocaust import build_subterranean_hypocaust


def main():
    print("=== Exporting Museum-Grade Bath Roman Baths (Aquae Sulis) 3D Complex ===")
    builders = [
        ("bath_great_hall.glb", build_great_bath_hall),
        ("bath_sacred_spring.glb", build_sacred_spring),
        ("bath_temple_precinct.glb", build_temple_precinct),
        ("bath_west_baths.glb", build_west_baths),
        ("bath_east_baths.glb", build_east_baths),
        ("bath_subterranean_hypocaust.glb", build_subterranean_hypocaust),
    ]

    # 1. Export each modular wing cleanly
    for filename, fn in builders:
        reset_scene()
        obj = fn()
        export_objects_glb([obj], filename)

    # 2. Export the unified standalone Aquae Sulis complete complex .glb
    reset_scene()
    all_objs = [fn() for _, fn in builders]
    export_objects_glb(all_objs, "aquae_sulis_complete.glb")
    print("=== ALL MUSEUM-GRADE AQUAE SULIS 3D MODELS EXPORTED SUCCESSFULLY! ===")


if __name__ == "__main__":
    main()
