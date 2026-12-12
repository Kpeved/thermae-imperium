#!/usr/bin/env python3
"""
optimize_glbs.py — Production GLB Triangle & File-Size Optimizer for Thermae Imperium.

Runs headlessly in Blender 4.0+:
    blender --background --python /home/antigravity/thermae-imperium/blender_scripts/optimize_glbs.py

Preserves:
  - Sculpted visual beauty, crisp architectural creases, and smooth organic shading
  - Per-loop UVs (TEXCOORD_0), embedded texture bytes (JPEG/PNG via AUTO), and material names
  - Exact pivot node names, transforms, and hierarchy (FireboxDoor, BellowsTop,
    LootPurse_0..5, TowelStack_0..2, ValveWheel, DamperLever, WatchSpear)
  - Full 20-joint Armature skinning, vertex weights, facial eye/lip geometry, and all
    10 named NLA animation clips on every rigged character (char_*.glb)
"""

import glob
import json
import math
import os
import struct
import sys

import bmesh
import bpy

MODELS_DIR = "/home/antigravity/thermae-imperium/public/assets/models"
CHAR_FPS = 20  # Matches gen_characters.py exact integer-frame animation rate

EXPECTED_ANIMS = [
    "idle",
    "walk",
    "soak",
    "lounge",
    "sweat_cough",
    "stagger",
    "panic_run",
    "collapse",
    "dead_prone",
    "work_chore",
]

REQUIRED_NAMED_NODES = {
    "hypocaust_furnace.glb": ["FireboxDoor", "BellowsTop"],
    "cubby_rack.glb": [f"LootPurse_{i}" for i in range(6)],
    "linen_stand.glb": [f"TowelStack_{i}" for i in range(3)],
    "aqueduct_valve.glb": ["ValveWheel"],
    "steam_damper.glb": ["DamperLever"],
    "char_guard.glb": ["WatchSpear"],
}

# Per-model optimization specification:
#   target:           Target total scene triangle budget (only decimate if current > target * 1.03)
#   kind:             "arch" (WeightedNormal + sharp creases), "prop", or "char"
#   auto_smooth_deg:  Auto-smooth crease angle (degrees) for non-skinned meshes
#   node_targets:     Optional per-object target triangle overrides for hero sub-nodes
MODEL_SPECS = {
    # --- Architecture (8) ---
    "column_corinthian.glb": {"target": 3200, "kind": "arch", "auto_smooth_deg": 44.0},
    "arch_colonnade.glb":    {"target": 2800, "kind": "arch", "auto_smooth_deg": 38.0},
    "alcove_niche.glb":      {"target": 2400, "kind": "arch", "auto_smooth_deg": 42.0},
    "roman_door_frame.glb":  {"target": 1800, "kind": "arch", "auto_smooth_deg": 38.0},
    "roman_door_leaf.glb":   {"target": 2600, "kind": "arch", "auto_smooth_deg": 38.0},
    "door_bar.glb":          {"target": 900,  "kind": "arch", "auto_smooth_deg": 38.0},
    "hypocaust_furnace.glb": {
        "target": 4000,
        "kind": "arch",
        "auto_smooth_deg": 38.0,
        "node_targets": {
            "HypocaustFurnace": 3020,
            "FireboxDoor": 620,
            "BellowsTop": 360,
        },
    },
    "hypocaust_pilae.glb":   {"target": 900,  "kind": "arch", "auto_smooth_deg": 38.0},

    # --- Props (19) ---
    "statue_classical.glb":  {"target": 3800, "kind": "prop", "auto_smooth_deg": 75.0},
    "bust_imperial.glb":     {"target": 3400, "kind": "prop", "auto_smooth_deg": 75.0},
    "lion_spout.glb":        {"target": 2600, "kind": "prop", "auto_smooth_deg": 72.0},
    "brazier_iron.glb":      {"target": 2200, "kind": "prop", "auto_smooth_deg": 48.0},
    "oil_lamp_hanging.glb":  {"target": 2200, "kind": "prop", "auto_smooth_deg": 52.0},
    "amphora_oil.glb":       {"target": 1600, "kind": "prop", "auto_smooth_deg": 65.0},
    "bench_marble.glb":      {"target": 1600, "kind": "prop", "auto_smooth_deg": 48.0},
    "cubby_rack.glb": {
        "target": 3800,
        "kind": "prop",
        "auto_smooth_deg": 48.0,
        "node_targets": {
            "CubbyFrame": 680,
            "CubbyClothes": 1680,
            "LootPurse_0": 240,
            "LootPurse_1": 240,
            "LootPurse_2": 240,
            "LootPurse_3": 240,
            "LootPurse_4": 240,
            "LootPurse_5": 240,
        },
    },
    "linen_stand.glb":       {"target": 2400, "kind": "prop", "auto_smooth_deg": 52.0},
    "aqueduct_valve.glb":    {"target": 1800, "kind": "prop", "auto_smooth_deg": 48.0},
    "steam_damper.glb":      {"target": 1400, "kind": "prop", "auto_smooth_deg": 48.0},
    "firewood_bundle.glb":   {"target": 1400, "kind": "prop", "auto_smooth_deg": 55.0},
    "linen_towel.glb":       {"target": 600,  "kind": "prop", "auto_smooth_deg": 75.0},
    "contract_scroll.glb":   {"target": 1200, "kind": "prop", "auto_smooth_deg": 55.0},
    "tool_skimmer.glb":      {"target": 1800, "kind": "prop", "auto_smooth_deg": 48.0},
    # Small tools kept as-is when <= 3,000 tris
    "tool_hemlock.glb":      {"target": 3000, "kind": "prop", "auto_smooth_deg": 48.0},
    "tool_mallet.glb":       {"target": 3000, "kind": "prop", "auto_smooth_deg": 48.0},
    "tool_pugio.glb":        {"target": 3000, "kind": "prop", "auto_smooth_deg": 48.0},
    "tool_strigil.glb":      {"target": 3000, "kind": "prop", "auto_smooth_deg": 48.0},

    # --- Rigged Characters (6) ---
    "char_plebeian.glb":     {"target": 6800, "kind": "char", "auto_smooth_deg": 52.0},
    "char_servus.glb":       {"target": 7000, "kind": "char", "auto_smooth_deg": 52.0},
    "char_merchant.glb":     {"target": 7200, "kind": "char", "auto_smooth_deg": 52.0},
    "char_gaius.glb":        {"target": 7400, "kind": "char", "auto_smooth_deg": 52.0},
    "char_senator.glb":      {"target": 7500, "kind": "char", "auto_smooth_deg": 52.0},
    "char_guard.glb": {
        "target": 7800,
        "kind": "char",
        "auto_smooth_deg": 52.0,
        "node_targets": {
            "Mesh_RomanGuard": 7350,
            "WatchSpear": 450,
        },
    },
}

# Character micro-feature materials protected from quadric collapse so eyes/lips/signet stay crisp
PROTECTED_CHAR_MAT_SUBSTRINGS = (
    "EyePupil",
    "EyeIris",
    "EyeSclera",
    "Lips",
    "Carnelian",
)


def parse_glb_header(filepath: str) -> dict:
    """Strictly parses a GLB binary header and returns glTF 2.0 metadata & stats."""
    size_bytes = os.path.getsize(filepath)
    with open(filepath, "rb") as f:
        header = f.read(12)
        if len(header) < 12:
            raise ValueError(f"Truncated GLB header: {filepath}")
        magic, version, total_len = struct.unpack("<4sII", header)
        if magic != b"glTF" or version != 2:
            raise ValueError(f"Invalid glTF 2.0 header ({magic!r}, v{version}): {filepath}")
        if total_len != size_bytes:
            raise ValueError(f"GLB length mismatch ({total_len} vs {size_bytes}): {filepath}")
        chunk_hdr = f.read(8)
        chunk_len, chunk_type = struct.unpack("<I4s", chunk_hdr)
        if chunk_type != b"JSON":
            raise ValueError(f"First GLB chunk is not JSON ({chunk_type!r}): {filepath}")
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))

    accessors = gltf.get("accessors", [])
    tris = 0
    has_uv = True
    has_normals = True
    bbox_min = [1e9, 1e9, 1e9]
    bbox_max = [-1e9, -1e9, -1e9]
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            attrs = prim.get("attributes", {})
            if "TEXCOORD_0" not in attrs:
                has_uv = False
            if "NORMAL" not in attrs:
                has_normals = False
            if "POSITION" in attrs:
                pa = accessors[attrs["POSITION"]]
                if "min" in pa and "max" in pa:
                    for i in range(3):
                        bbox_min[i] = min(bbox_min[i], float(pa["min"][i]))
                        bbox_max[i] = max(bbox_max[i], float(pa["max"][i]))
            mode = prim.get("mode", 4)
            if mode == 4:
                if "indices" in prim:
                    cnt = accessors[prim["indices"]]["count"]
                else:
                    cnt = accessors[attrs["POSITION"]]["count"]
                tris += cnt // 3

    nodes = gltf.get("nodes", [])
    node_map = {}
    parent_map = {}
    for idx, n in enumerate(nodes):
        name = n.get("name", "")
        if name:
            node_map[name] = {
                "translation": n.get("translation"),
                "rotation": n.get("rotation"),
                "scale": n.get("scale"),
            }
        for child_idx in n.get("children", []):
            child_name = nodes[child_idx].get("name", "")
            if child_name:
                parent_map[child_name] = name

    skins = [len(s.get("joints", [])) for s in gltf.get("skins", [])]
    anims = {}
    for anim in gltf.get("animations", []):
        t_min = None
        t_max = 0.0
        for sampler in anim.get("samplers", []):
            acc = accessors[sampler["input"]]
            if "min" in acc and acc["min"]:
                v_min = float(acc["min"][0])
                t_min = v_min if t_min is None else min(t_min, v_min)
            if "max" in acc and acc["max"]:
                t_max = max(t_max, float(acc["max"][0]))
        anims[anim.get("name", "")] = {
            "channels": len(anim.get("channels", [])),
            "t_min": round(t_min if t_min is not None else 0.0, 4),
            "duration": round(t_max, 4),
        }

    mats = [m.get("name", "") for m in gltf.get("materials", [])]

    return {
        "file": os.path.basename(filepath),
        "bytes": size_bytes,
        "tris": tris,
        "has_uv": has_uv,
        "has_normals": has_normals,
        "bbox_min": bbox_min,
        "bbox_max": bbox_max,
        "node_names": set(node_map.keys()),
        "node_transforms": node_map,
        "parent_map": parent_map,
        "materials": mats,
        "skins": skins,
        "anims": anims,
    }


def _get_exportable_scene_objects():
    """Returns scene objects excluding Blender glTF importer's helper glTF_not_exported collection."""
    excluded = set()
    if "glTF_not_exported" in bpy.data.collections:
        excluded.update(bpy.data.collections["glTF_not_exported"].objects)
    return [obj for obj in bpy.context.scene.objects if obj not in excluded]


def _weld_and_clean_mesh(mesh: bpy.types.Mesh, dist: float = 1e-5):
    """Welds coincident split-seam vertices while preserving per-loop UVs and material slots.
    Splits any resulting non-manifold edges (>2 adjacent faces) so abutting blocks stay
    clean manifold shells without quadric-collapse spikes."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=dist)
    deg_faces = [f for f in bm.faces if f.calc_area() < 1e-9]
    if deg_faces:
        bmesh.ops.delete(bm, geom=deg_faces, context="FACES")
    nm_edges = [e for e in bm.edges if len(e.link_faces) > 2]
    if nm_edges:
        bmesh.ops.split_edges(bm, edges=nm_edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate(verbose=False)
    mesh.update()


def _apply_clean_shading(obj: bpy.types.Object, is_skinned: bool, is_arch: bool, auto_smooth_deg: float):
    """Restores smooth shading, crisp architectural creases, and optional WeightedNormal."""
    mesh = obj.data
    if len(mesh.polygons) > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))

    if is_skinned:
        # Characters use pure smooth shading across skin, face, tunic, and drapery
        mesh.use_auto_smooth = False
        mesh.update()
        return

    mesh.use_auto_smooth = True
    mesh.auto_smooth_angle = math.radians(auto_smooth_deg)

    if is_arch:
        # Mark architectural sharp edges explicitly and attach WeightedNormal (applied on export)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        thresh = math.radians(auto_smooth_deg)
        for edge in bm.edges:
            if len(edge.link_faces) == 2:
                edge.smooth = edge.calc_face_angle(0.0) <= thresh
            else:
                edge.smooth = False
        bm.to_mesh(mesh)
        bm.free()
        mesh.validate(verbose=False)
        mesh.update()

        wn = obj.modifiers.new(name="WeightedNormal", type="WEIGHTED_NORMAL")
        wn.keep_sharp = True
        wn.weight = 50
    else:
        mesh.update()


def _create_char_protection_vgroup(obj: bpy.types.Object) -> str:
    """Creates a temporary vertex group protecting eyes, lips, and tiny signet gems during collapse."""
    mesh = obj.data
    vg = obj.vertex_groups.new(name="_DecimateAllow")

    protected_mat_indices = {
        idx
        for idx, mat in enumerate(mesh.materials)
        if mat and any(sub in mat.name for sub in PROTECTED_CHAR_MAT_SUBSTRINGS)
    }

    protected_verts = set()
    if protected_mat_indices:
        for poly in mesh.polygons:
            if poly.material_index in protected_mat_indices:
                protected_verts.update(poly.vertices)

    for v in mesh.vertices:
        weight = 0.0 if v.index in protected_verts else 1.0
        vg.add([v.index], weight, "REPLACE")

    return vg.name


def optimize_single_glb(filepath: str, spec: dict, before_info: dict) -> bool:
    """Imports, decimates, restores shading, and atomically re-exports a single GLB file."""
    filename = os.path.basename(filepath)
    target_tris = spec["target"]
    kind = spec["kind"]
    auto_smooth_deg = spec["auto_smooth_deg"]
    node_targets = spec.get("node_targets", {})

    # Only decimate files whose total scene triangles exceed their target budget
    if before_info["tris"] <= int(target_tris * 1.03):
        print(f"  [SKIP] {filename:24s} ({before_info['tris']:6d} tris <= {target_tris} target)")
        return False

    bpy.ops.wm.read_factory_settings(use_empty=True)

    # CRITICAL: Match gen_characters.py FPS (20) BEFORE import so NLA durations stay exact!
    if kind == "char":
        bpy.context.scene.render.fps = CHAR_FPS
        bpy.context.scene.render.fps_base = 1.0

    bpy.ops.import_scene.gltf(filepath=filepath, merge_vertices=True)

    scene_objs = _get_exportable_scene_objects()
    mesh_objs = [o for o in scene_objs if o.type == "MESH"]

    # Compute current scene triangle totals per mesh
    mesh_orig_tris = {}
    total_orig_tris = 0
    for obj in mesh_objs:
        obj.data.calc_loop_triangles()
        t = len(obj.data.loop_triangles)
        mesh_orig_tris[obj.name] = t
        total_orig_tris += t

    if total_orig_tris <= int(target_tris * 1.03):
        print(f"  [SKIP] {filename:24s} (Blender scene {total_orig_tris} tris <= {target_tris})")
        return False

    # Compute per-mesh target budgets
    allocated = 0
    unallocated_orig = 0
    for obj in mesh_objs:
        if obj.name in node_targets:
            allocated += min(mesh_orig_tris[obj.name], node_targets[obj.name])
        else:
            unallocated_orig += mesh_orig_tris[obj.name]
    remaining_budget = max(100, target_tris - allocated)

    for obj in mesh_objs:
        me = obj.data
        orig_t = mesh_orig_tris[obj.name]
        if orig_t <= 0:
            continue

        is_skinned = (kind == "char") and any(m.type == "ARMATURE" for m in obj.modifiers)

        if obj.name in node_targets:
            obj_target = node_targets[obj.name]
        elif unallocated_orig > 0:
            obj_target = remaining_budget * (orig_t / unallocated_orig)
        else:
            obj_target = target_tris * (orig_t / total_orig_tris)

        # Weld split-seam vertices on static architecture/props before collapse so zero seams tear
        if not is_skinned:
            _weld_and_clean_mesh(me, dist=1e-5)

        me.calc_loop_triangles()
        cur_t = max(1, len(me.loop_triangles))
        ratio = min(1.0, max(0.05, float(obj_target) / float(cur_t)))

        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj

        # Clear stale custom split normals from original GLB import prior to decimation
        if me.has_custom_normals:
            bpy.ops.mesh.customdata_custom_splitnormals_clear()

        if ratio < 0.995:
            temp_vg_name = None
            if is_skinned:
                temp_vg_name = _create_char_protection_vgroup(obj)

            mod = obj.modifiers.new(name="Decimate", type="DECIMATE")
            mod.decimate_type = "COLLAPSE"
            mod.ratio = ratio
            mod.delimit = {"UV", "MATERIAL"}
            if temp_vg_name:
                mod.vertex_group = temp_vg_name
                mod.invert_vertex_group = False
                mod.vertex_group_factor = 1.0

            # CRITICAL for rigged meshes: move Decimate ABOVE Armature and apply ONLY Decimate!
            if is_skinned:
                bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)

            bpy.ops.object.modifier_apply(modifier=mod.name)

            # Remove temporary protection vertex group so exact 20 bone groups remain
            if temp_vg_name and temp_vg_name in obj.vertex_groups:
                obj.vertex_groups.remove(obj.vertex_groups[temp_vg_name])

        # Validate mesh integrity and strip any degenerate triangles left by collapse
        if not is_skinned:
            bm = bmesh.new()
            bm.from_mesh(me)
            deg_faces = [f for f in bm.faces if f.calc_area() < 1e-9]
            if deg_faces:
                bmesh.ops.delete(bm, geom=deg_faces, context="FACES")
            bm.to_mesh(me)
            bm.free()

        me.validate(verbose=False)
        me.update()

        # Verify & cleanly normalize skinned vertex weights (max 4 influences for WebGL2)
        if is_skinned:
            assert any(m.type == "ARMATURE" for m in obj.modifiers), f"{filename}: Armature modifier lost!"
            bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
            bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
            zero_w = sum(
                1 for v in me.vertices if len(v.groups) == 0 or sum(g.weight for g in v.groups) < 0.01
            )
            assert zero_w == 0, f"{filename}: {zero_w} vertices lost bone weights!"

        _apply_clean_shading(
            obj,
            is_skinned=is_skinned,
            is_arch=(kind == "arch"),
            auto_smooth_deg=auto_smooth_deg,
        )

    # For characters: clear active action on Armature so NLA_TRACKS exports ONLY the 10 named clips
    arm_objs = [o for o in scene_objs if o.type == "ARMATURE"]
    for arm in arm_objs:
        if arm.animation_data:
            arm.animation_data.action = None

    # Select only exportable scene objects (never glTF_not_exported Icosphere)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in scene_objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_objs[0] if arm_objs else scene_objs[0]

    tmp_path = filepath + ".opt.tmp.glb"
    if kind == "char":
        bpy.ops.export_scene.gltf(
            filepath=tmp_path,
            export_format="GLB",
            use_selection=True,
            export_yup=True,
            export_animations=True,
            export_animation_mode="NLA_TRACKS",
            export_nla_strips=True,
            export_nla_strips_merged_animation_name="",
            export_anim_slide_to_zero=True,
            export_force_sampling=True,
            export_skins=True,
            export_materials="EXPORT",
            export_image_format="AUTO",
            export_rest_position_armature=True,
            export_optimize_animation_size=True,
        )
    else:
        bpy.ops.export_scene.gltf(
            filepath=tmp_path,
            export_format="GLB",
            use_selection=True,
            export_yup=True,
            export_apply=True,
            export_normals=True,
            export_texcoords=True,
            export_materials="EXPORT",
            export_image_format="AUTO",
            export_jpeg_quality=88,
        )

    # Validate temp file before atomic swap
    parse_glb_header(tmp_path)
    os.replace(tmp_path, filepath)
    return True


def _transforms_close(t1: dict, t2: dict, tol: float = 1e-4) -> bool:
    """Compares glTF node translation/rotation/scale dicts within float32 round-trip tolerance."""
    defaults = {
        "translation": [0.0, 0.0, 0.0],
        "rotation": [0.0, 0.0, 0.0, 1.0],
        "scale": [1.0, 1.0, 1.0],
    }
    for key, default_val in defaults.items():
        v1 = t1.get(key) if (t1 and t1.get(key) is not None) else default_val
        v2 = t2.get(key) if (t2 and t2.get(key) is not None) else default_val
        if len(v1) != len(v2):
            return False
        if any(abs(a - b) > tol for a, b in zip(v1, v2)):
            return False
    return True


def verify_all(before_map: dict, after_map: dict):
    """Runs strict binary glTF 2.0 header checks across all 33 models."""
    errors = []

    if len(after_map) != 33:
        errors.append(f"Expected 33 .glb files, found {len(after_map)}")

    for filename in sorted(MODEL_SPECS.keys()):
        if filename not in after_map:
            errors.append(f"Missing file: {filename}")
            continue

        b = before_map[filename]
        a = after_map[filename]

        if not a["has_uv"]:
            errors.append(f"{filename}: Missing TEXCOORD_0 UVs")
        if not a["has_normals"]:
            errors.append(f"{filename}: Missing NORMAL attribute")

        # Verify local bounding box extents remained faithful (guards against quadric spikes)
        bbox_drift = max(
            max(abs(x - y) for x, y in zip(b["bbox_min"], a["bbox_min"])),
            max(abs(x - y) for x, y in zip(b["bbox_max"], a["bbox_max"])),
        )
        if bbox_drift > 0.03:
            errors.append(
                f"{filename}: Bounding box drifted by {bbox_drift*1000:.1f} mm "
                f"({b['bbox_min']}..{b['bbox_max']} -> {a['bbox_min']}..{a['bbox_max']})"
            )

        # Verify all material names preserved
        missing_mats = set(b["materials"]) - set(a["materials"])
        if missing_mats:
            errors.append(f"{filename}: Lost materials: {sorted(missing_mats)}")

        # Verify required named pivot/prop nodes & transforms preserved
        for req_node in REQUIRED_NAMED_NODES.get(filename, []):
            if req_node not in a["node_names"]:
                errors.append(f"{filename}: Missing required node '{req_node}'")
            else:
                bt = b["node_transforms"].get(req_node)
                at = a["node_transforms"].get(req_node)
                if not _transforms_close(bt, at):
                    errors.append(f"{filename}: Node '{req_node}' transform changed: {bt} -> {at}")
                bp = b["parent_map"].get(req_node)
                ap = a["parent_map"].get(req_node)
                if bp != ap:
                    errors.append(f"{filename}: Node '{req_node}' parent changed: {bp} -> {ap}")

        # Verify character rigging & all 10 animation clips
        if filename.startswith("char_"):
            if a["skins"] != [20]:
                errors.append(f"{filename}: Expected 1 skin with 20 joints, got {a['skins']}")
            missing_anims = [c for c in EXPECTED_ANIMS if c not in a["anims"]]
            if missing_anims:
                errors.append(f"{filename}: Missing animation clips: {missing_anims}")
            if len(a["anims"]) != len(EXPECTED_ANIMS):
                errors.append(
                    f"{filename}: Expected {len(EXPECTED_ANIMS)} anims, got {len(a['anims'])} ({list(a['anims'].keys())})"
                )
            for clip in EXPECTED_ANIMS:
                if clip in b["anims"] and clip in a["anims"]:
                    bt0 = b["anims"][clip]["t_min"]
                    at0 = a["anims"][clip]["t_min"]
                    bd = b["anims"][clip]["duration"]
                    ad = a["anims"][clip]["duration"]
                    if abs(bt0 - at0) > 0.005:
                        errors.append(f"{filename}: Clip '{clip}' start time drifted {bt0}s -> {at0}s")
                    if abs(bd - ad) > 0.005:
                        errors.append(f"{filename}: Clip '{clip}' duration drifted {bd}s -> {ad}s")

    return errors


def main():
    glb_paths = sorted(glob.glob(os.path.join(MODELS_DIR, "*.glb")))
    filenames = [os.path.basename(p) for p in glb_paths]
    print(f"Found {len(glb_paths)} .glb files in {MODELS_DIR}")

    unknown = [f for f in filenames if f not in MODEL_SPECS]
    if unknown:
        print(f"[WARN] Unlisted models (will be skipped): {unknown}")

    # 1. Capture pre-optimization metrics from GLB JSON headers
    before_map = {}
    for path in glb_paths:
        info = parse_glb_header(path)
        before_map[info["file"]] = info

    # 2. Optimize each model according to its triangle budget
    print("\n=== Optimizing GLB Models ===")
    for filename in sorted(MODEL_SPECS.keys()):
        path = os.path.join(MODELS_DIR, filename)
        if not os.path.exists(path):
            print(f"  [ERROR] Missing {filename}")
            continue
        spec = MODEL_SPECS[filename]
        changed = optimize_single_glb(path, spec, before_map[filename])
        if changed:
            after_now = parse_glb_header(path)
            b = before_map[filename]
            print(
                f"  [OPT ] {filename:24s} | "
                f"{b['tris']:6d} -> {after_now['tris']:5d} tris (target {spec['target']:4d}) | "
                f"{b['bytes']/1024:6.1f} -> {after_now['bytes']/1024:5.1f} KB"
            )

    # 3. Full post-optimization binary glTF 2.0 verification
    after_map = {}
    for path in sorted(glob.glob(os.path.join(MODELS_DIR, "*.glb"))):
        info = parse_glb_header(path)
        after_map[info["file"]] = info

    print("\n=== Summary Table ===")
    print(f"{'Model':25s} | {'Before Tris':>11s} | {'After Tris':>10s} | {'Before KB':>9s} | {'After KB':>8s} | {'Check'}")
    print("-" * 86)
    tot_b_tris = tot_a_tris = tot_b_bytes = tot_a_bytes = 0
    for fn in sorted(after_map.keys()):
        b = before_map[fn]
        a = after_map[fn]
        tot_b_tris += b["tris"]
        tot_a_tris += a["tris"]
        tot_b_bytes += b["bytes"]
        tot_a_bytes += a["bytes"]
        extra = ""
        if fn.startswith("char_"):
            extra = f"skin={a['skins']} anims={len(a['anims'])}"
        elif fn in REQUIRED_NAMED_NODES:
            extra = f"nodes={len(REQUIRED_NAMED_NODES[fn])} OK"
        else:
            extra = "OK"
        print(
            f"{fn:25s} | {b['tris']:11d} | {a['tris']:10d} | "
            f"{b['bytes']/1024:9.1f} | {a['bytes']/1024:8.1f} | {extra}"
        )
    print("-" * 86)
    tri_pct = (1.0 - tot_a_tris / max(1, tot_b_tris)) * 100.0
    mb_pct = (1.0 - tot_a_bytes / max(1, tot_b_bytes)) * 100.0
    print(
        f"{'TOTAL (33 models)':25s} | {tot_b_tris:11d} | {tot_a_tris:10d} | "
        f"{tot_b_bytes/1048576:6.2f} MB | {tot_a_bytes/1048576:5.2f} MB | "
        f"-{tri_pct:.1f}% tris, -{mb_pct:.1f}% MB"
    )

    errors = verify_all(before_map, after_map)
    if errors:
        print("\n[VERIFICATION FAILED]")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    else:
        print("\n[VERIFICATION PASSED] All 33 GLB models valid, named pivots preserved, all 6 characters have 20-joint skins & 10 exact animations!")


if __name__ == "__main__":
    main()
