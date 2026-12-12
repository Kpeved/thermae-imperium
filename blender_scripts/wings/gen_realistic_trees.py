#!/usr/bin/env python3
"""
gen_realistic_trees.py — Organic Multi-Branch 3D Tree & Foliage .glb Library
for Aquae Sulis / Somerset River Avon Valley in Blender 4.0.2.

NO CONES! NO ICOSPHERES!
Every tree combines genuine branching tapered-limb bark geometry with lush,
multi-layered, randomly oriented, 3D curved/cupped UV-mapped leaf-cluster branch cards
(strict UV [0..1] x [0..1], double-sided alpha-clip materials, and soft spherical
canopy split normals so trees look natural and airy from BOTH ground level and Aerial Overview!).

Coordinate convention:
  - All builders use Three.js Y-up coordinates with origin (0, 0, 0) and base at Y = 0.0
    (roots/reeds tuck -0.10..-0.18m below Y=0 so placement on sloped hillsides never floats!).
  - Mapped to Blender Z-up via tj(x, y, z) = (x, -z, y) and exported with export_yup=True.

Exact Material Names (bound to RGBA alpha-cutout branch & bark textures in src/core/assets.ts):
  - TreeBarkOak, TreeBarkCypress
  - LeavesOak, LeavesCypress, LeavesWillow, RiverReeds

UV Orientation Convention (Blender UV space):
  - LeavesOak / LeavesCypress: UV [0..1] x [0..1], v=0 at branch stem base, v=1 at outer tip.
  - LeavesWillow: UV [0..1] x [0..1], v=1 at TOP attachment, v=0 at BOTTOM drooping tip!
  - RiverReeds: UV [0..1] x [0..1], v=0 at base (water/ground), v=1 at arching reed tip!
  (Note: Blender's glTF exporter flips V to glTF top-left convention: v_gltf = 1.0 - v_blender.)

Exports 5 standalone instancing-ready .glb models to public/assets/models/:
  1. tree_oak.glb       (~1,400-2,400 tris, height ~9.5m)
  2. tree_cypress.glb   (~900-1,500 tris,   height ~10.5m)
  3. tree_willow.glb    (~1,400-2,200 tris, height ~8.5m)
  4. bush_hedgerow.glb  (~350-600 tris,     height ~1.6m)
  5. river_reeds.glb    (~160-300 tris,     height ~1.5m)

Run:
  blender --background --python /home/antigravity/Kpeved/thermae-imperium/blender_scripts/wings/gen_realistic_trees.py
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = "/home/antigravity/Kpeved/thermae-imperium/public/assets/models"
os.makedirs(OUT_DIR, exist_ok=True)

# ==============================================================================
# Exact Foliage & Bark Materials
# ==============================================================================

MATERIAL_SPECS = {
    # name: (base_color_rgba, roughness, is_foliage_card)
    "TreeBarkOak":     ((0.23, 0.16, 0.10, 1.0), 0.90, False),
    "TreeBarkCypress": ((0.30, 0.19, 0.12, 1.0), 0.88, False),
    "LeavesOak":       ((0.22, 0.36, 0.14, 1.0), 0.68, True),
    "LeavesCypress":   ((0.14, 0.27, 0.15, 1.0), 0.72, True),
    "LeavesWillow":    ((0.30, 0.42, 0.18, 1.0), 0.66, True),
    "RiverReeds":      ((0.28, 0.36, 0.16, 1.0), 0.74, True),
}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name: str):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    col, rough, is_foliage = MATERIAL_SPECS[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = rough
    if is_foliage:
        mat.use_backface_culling = False
        mat.blend_method = "CLIP"
        mat.alpha_threshold = 0.45
    else:
        mat.use_backface_culling = True
        mat.blend_method = "OPAQUE"
    return mat


# ==============================================================================
# Three.js Y-up -> Blender Z-up Helpers
# ==============================================================================

def tj(x: float, y: float, z: float) -> Vector:
    """Maps Three.js (x, y, z) to Blender (x, -z, y)."""
    return Vector((x, -z, y))


def tjv(v: Vector) -> Vector:
    """Maps Three.js Vector(x, y, z) to Blender Vector(x, -z, y)."""
    return Vector((v.x, -v.z, v.y))


def safe_norm(v: Vector, fallback: Vector) -> Vector:
    l = v.length
    if l < 1e-6:
        return fallback.copy()
    return v / l


def eval_cubic_bezier(p0: Vector, p1: Vector, p2: Vector, p3: Vector, t: float) -> Vector:
    u = 1.0 - t
    return (u * u * u) * p0 + (3.0 * u * u * t) * p1 + (3.0 * u * t * t) * p2 + (t * t * t) * p3


# ==============================================================================
# Organic Branching Tapered-Limb Bark Geometry (Parallel Transport Frame + Cylindrical UVs)
# ==============================================================================

def add_tapered_limb(
    bm: bmesh.types.BMesh,
    uv_layer,
    points_tj: list,
    radii: list,
    radial_segs: int,
    mat_idx: int,
    cap_tip: bool = True,
    cap_base: bool = False,
    root_flutes: int = 0,
    root_flare_amp: float = 0.0,
    uv_v_scale: float = 0.45,
):
    """
    Sweeps a smooth, organically tapering bark limb along a 3D Three.js polyline `points_tj`
    with matching `radii`. Uses Parallel Transport Frames so limbs never kink or pinch,
    and writes seamless cylindrical UVs (u in [0..1] around girth, v along limb length).
    """
    n_rings = len(points_tj)
    if n_rings < 2:
        return

    # Compute tangents in Three.js space
    tangents = []
    for i in range(n_rings):
        if i == 0:
            t = safe_norm(points_tj[1] - points_tj[0], Vector((0, 1, 0)))
        elif i == n_rings - 1:
            t = safe_norm(points_tj[-1] - points_tj[-2], Vector((0, 1, 0)))
        else:
            t = safe_norm(points_tj[i + 1] - points_tj[i - 1], Vector((0, 1, 0)))
        tangents.append(t)

    # Initial orthonormal frame (N, B) perpendicular to tangents[0]
    ref = Vector((1, 0, 0)) if abs(tangents[0].x) < 0.85 else Vector((0, 0, 1))
    norm_vec = safe_norm(tangents[0].cross(ref), Vector((0, 0, 1)))
    binorm_vec = safe_norm(tangents[0].cross(norm_vec), Vector((1, 0, 0)))

    rings = []
    v_coords = [0.0]
    for i in range(1, n_rings):
        seg_len = (points_tj[i] - points_tj[i - 1]).length
        v_coords.append(v_coords[-1] + seg_len * uv_v_scale)

    for i in range(n_rings):
        if i > 0:
            # Parallel transport previous normal onto plane perpendicular to tangents[i]
            t_cur = tangents[i]
            proj = norm_vec - t_cur * norm_vec.dot(t_cur)
            norm_vec = safe_norm(proj, norm_vec)
            binorm_vec = safe_norm(t_cur.cross(norm_vec), binorm_vec)

        p = points_tj[i]
        r_base = radii[i]
        # Root buttress fluting fades cleanly from ring 0 up to ring 2
        flare_w = max(0.0, 1.0 - i / 2.2) if root_flutes > 0 else 0.0

        ring_verts = []
        for s in range(radial_segs):
            ang = 2.0 * math.pi * (s / radial_segs)
            flute = 1.0 + flare_w * root_flare_amp * (0.5 + 0.5 * math.cos(ang * root_flutes))
            r = r_base * flute
            offset = (norm_vec * math.cos(ang) + binorm_vec * math.sin(ang)) * r
            ring_verts.append(bm.verts.new(tjv(p + offset)))
        rings.append(ring_verts)

    # Connect rings with quads and write continuous cylindrical UVs
    for i in range(n_rings - 1):
        r0 = rings[i]
        r1 = rings[i + 1]
        v0, v1 = v_coords[i], v_coords[i + 1]
        for s in range(radial_segs):
            ns = (s + 1) % radial_segs
            u0 = s / radial_segs
            u1 = (s + 1) / radial_segs
            try:
                f = bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
                f.material_index = mat_idx
                f.smooth = True
                loops = f.loops
                loops[0][uv_layer].uv = (u0, v0)
                loops[1][uv_layer].uv = (u1, v0)
                loops[2][uv_layer].uv = (u1, v1)
                loops[3][uv_layer].uv = (u0, v1)
            except ValueError:
                pass

    if cap_tip and radii[-1] > 1e-4:
        tip_center = bm.verts.new(tjv(points_tj[-1] + tangents[-1] * (radii[-1] * 0.6)))
        last_ring = rings[-1]
        for s in range(radial_segs):
            ns = (s + 1) % radial_segs
            try:
                f = bm.faces.new((last_ring[s], last_ring[ns], tip_center))
                f.material_index = mat_idx
                f.smooth = True
                for lp in f.loops:
                    lp[uv_layer].uv = (0.5, v_coords[-1])
            except ValueError:
                pass

    if cap_base:
        try:
            f = bm.faces.new(list(reversed(rings[0])))
            f.material_index = mat_idx
            for lp in f.loops:
                lp[uv_layer].uv = (0.5, 0.0)
        except ValueError:
            pass


# ==============================================================================
# Organic 3D Curved / Cupped Foliage Card Builders (STRICT UV [0..1] x [0..1])
# ==============================================================================

def add_cupped_leaf_card(
    bm: bmesh.types.BMesh,
    uv_layer,
    center_tj: Vector,
    forward_tj: Vector,
    up_hint_tj: Vector,
    width: float,
    height: float,
    cup_depth: float,
    arch_depth: float,
    mat_idx: int,
    nu: int = 2,
    nv: int = 2,
    anchor_mode: str = "center",
):
    """
    Creates a 3D cupped & gently arched foliage branch card (nu x nv quads) with STRICT UV [0..1] x [0..1].
      - `forward_tj` is the primary outward/upward normal of the card face.
      - `up_hint_tj` aligns the card's V-axis (v=0 base -> v=1 tip).
      - `anchor_mode`: "center" centers card on center_tj; "base" anchors v=0 edge at center_tj.
    """
    n_dir = safe_norm(forward_tj, Vector((0, 1, 0)))
    # Build orthonormal basis (right_u, axis_v, n_dir) in Three.js space
    ref_u = up_hint_tj
    if abs(n_dir.dot(safe_norm(ref_u, Vector((0, 1, 0))))) > 0.96:
        ref_u = Vector((1, 0, 0)) if abs(n_dir.x) < 0.8 else Vector((0, 0, 1))
    right_u = safe_norm(ref_u.cross(n_dir), Vector((1, 0, 0)))
    axis_v = safe_norm(n_dir.cross(right_u), Vector((0, 1, 0)))

    grid = []
    for j in range(nv + 1):
        v = j / nv  # 0..1
        v_off = (v - 0.5) * height if anchor_mode == "center" else v * height
        # Parabolic arch along length (positive bow along n_dir in center, dipping gently at tip)
        arch = arch_depth * (4.0 * v * (1.0 - v) - 0.35 * v * v)
        row = []
        for i in range(nu + 1):
            u = i / nu  # 0..1
            u_off = (u - 0.5) * width
            # Gentle concave/convex dome cup across width
            u_norm = 2.0 * u - 1.0  # -1..+1
            cup = -cup_depth * (u_norm * u_norm)
            pt = center_tj + right_u * u_off + axis_v * v_off + n_dir * (arch + cup)
            row.append(bm.verts.new(tjv(pt)))
        grid.append(row)

    for j in range(nv):
        for i in range(nu):
            v00 = grid[j][i]
            v10 = grid[j][i + 1]
            v11 = grid[j + 1][i + 1]
            v01 = grid[j + 1][i]
            try:
                f = bm.faces.new((v00, v10, v11, v01))
                f.material_index = mat_idx
                f.smooth = True
                u0, u1 = i / nu, (i + 1) / nu
                vv0, vv1 = j / nv, (j + 1) / nv
                f.loops[0][uv_layer].uv = (u0, vv0)
                f.loops[1][uv_layer].uv = (u1, vv0)
                f.loops[2][uv_layer].uv = (u1, vv1)
                f.loops[3][uv_layer].uv = (u0, vv1)
            except ValueError:
                pass


def add_drooping_willow_frond(
    bm: bmesh.types.BMesh,
    uv_layer,
    attach_tj: Vector,
    out_horiz_tj: Vector,
    width: float,
    length: float,
    arch_out: float,
    cup_depth: float,
    sway_tj: Vector,
    mat_idx: int,
    nu: int = 2,
    nv: int = 3,
):
    """
    Creates a curtain-like hanging weeping willow frond card (nu x nv quads):
      - TOP attachment (j=0) at `attach_tj` has EXACT UV v = 1.0!
      - BOTTOM drooping tips (j=nv) hanging cleanly downward have EXACT UV v = 0.0!
      - Gently arches outward at the top shoulder then drapes gracefully downward with breezy sway.
    """
    out_dir = safe_norm(Vector((out_horiz_tj.x, 0.0, out_horiz_tj.z)), Vector((1, 0, 0)))
    side_u = safe_norm(Vector((-out_dir.z, 0.0, out_dir.x)), Vector((0, 0, 1)))

    grid = []
    for j in range(nv + 1):
        t = j / nv  # 0 at top attachment -> 1 at bottom drooping tip
        v_uv = 1.0 - t  # STRICT: v=1.0 at top attachment, v=0.0 at bottom tip!

        # Arch outward quickly near the top shoulder, then hang almost vertically with gentle sway
        horiz_reach = arch_out * math.sin(min(1.0, t * 1.45) * 0.5 * math.pi)
        drop_y = -length * (0.18 * t + 0.82 * (t ** 1.25))
        # Subtle breezy drift near the lower tips
        sway = sway_tj * (t * t)
        # Slight width taper toward the wispy bottom tips
        w_t = width * (0.85 + 0.25 * math.sin(t * math.pi) - 0.12 * t)

        spine = attach_tj + out_dir * horiz_reach + Vector((0.0, drop_y, 0.0)) + sway
        row = []
        for i in range(nu + 1):
            u = i / nu
            u_norm = 2.0 * u - 1.0  # -1..+1
            # Slight concave V-cup so curtain has real 3D fullness from oblique angles
            cup = -cup_depth * (u_norm * u_norm)
            pt = spine + side_u * (u_norm * 0.5 * w_t) + out_dir * cup
            row.append(bm.verts.new(tjv(pt)))
        grid.append(row)

    for j in range(nv):
        for i in range(nu):
            # Outward-facing winding (+out_dir normal in Blender Z-up!)
            v00 = grid[j][i]
            v10 = grid[j][i + 1]
            v11 = grid[j + 1][i + 1]
            v01 = grid[j + 1][i]
            try:
                f = bm.faces.new((v00, v10, v11, v01))
                f.material_index = mat_idx
                f.smooth = True
                u0, u1 = i / nu, (i + 1) / nu
                vt0 = 1.0 - (j / nv)
                vt1 = 1.0 - ((j + 1) / nv)
                f.loops[0][uv_layer].uv = (u0, vt0)
                f.loops[1][uv_layer].uv = (u1, vt0)
                f.loops[2][uv_layer].uv = (u1, vt1)
                f.loops[3][uv_layer].uv = (u0, vt1)
            except ValueError:
                pass


def add_arched_reed_card(
    bm: bmesh.types.BMesh,
    uv_layer,
    base_tj: Vector,
    out_horiz_tj: Vector,
    width: float,
    height: float,
    bend_out: float,
    cup_depth: float,
    mat_idx: int,
    nu: int = 2,
    nv: int = 4,
):
    """
    Creates an arched marsh reed clump card (nu x nv quads):
      - BASE (j=0) at `base_tj` has EXACT UV v = 0.0!
      - TOP nodding reed tip (j=nv) has EXACT UV v = 1.0!
    """
    out_dir = safe_norm(Vector((out_horiz_tj.x, 0.0, out_horiz_tj.z)), Vector((1, 0, 0)))
    side_u = safe_norm(Vector((-out_dir.z, 0.0, out_dir.x)), Vector((0, 0, 1)))

    grid = []
    for j in range(nv + 1):
        t = j / nv  # 0 at base -> 1 at tip
        v_uv = t    # STRICT: v=0.0 at base, v=1.0 at tip!

        # Grows steeply upright at base, gracefully curving outward at the upper tips
        y_off = height * (t - 0.14 * (t ** 3))
        out_off = bend_out * (t ** 1.85)
        w_t = width * (0.82 + 0.28 * math.sin(t * math.pi * 0.85))
        spine = base_tj + Vector((0.0, y_off, 0.0)) + out_dir * out_off

        row = []
        for i in range(nu + 1):
            u = i / nu
            u_norm = 2.0 * u - 1.0
            cup = cup_depth * (u_norm * u_norm)
            pt = spine + side_u * (u_norm * 0.5 * w_t) - out_dir * cup
            row.append(bm.verts.new(tjv(pt)))
        grid.append(row)

    for j in range(nv):
        for i in range(nu):
            v00 = grid[j][i]
            v10 = grid[j][i + 1]
            v11 = grid[j + 1][i + 1]
            v01 = grid[j + 1][i]
            try:
                f = bm.faces.new((v00, v10, v11, v01))
                f.material_index = mat_idx
                f.smooth = True
                u0, u1 = i / nu, (i + 1) / nu
                vv0, vv1 = j / nv, (j + 1) / nv
                f.loops[0][uv_layer].uv = (u0, vv0)
                f.loops[1][uv_layer].uv = (u1, vv0)
                f.loops[2][uv_layer].uv = (u1, vv1)
                f.loops[3][uv_layer].uv = (u0, vv1)
            except ValueError:
                pass


# ==============================================================================
# Soft Spherical Canopy Normals & Clean GLB Export
# ==============================================================================

def finalize_and_export_foliage(
    name: str,
    filename: str,
    bm: bmesh.types.BMesh,
    mat_names: list,
    canopy_center_tj: Vector,
    foliage_mat_indices: set,
    normal_blend: float = 0.62,
    up_bias: float = 0.35,
):
    """
    Converts BMesh -> Blender Mesh, orients every foliage face outward from canopy center
    (preserving exact loop UVs!), applies smooth hemisphere-safe spherical canopy split normals
    (ZERO black terminator faces in Cycles or WebGL!), verifies strict [0..1] UVs, and exports Y-up GLB.
    """
    canopy_b = tjv(canopy_center_tj)
    up_b = Vector((0.0, 0.0, 1.0))  # Blender +Z == Three.js +Y

    # Orient every foliage face outward from canopy center BEFORE converting to Mesh
    # (BMFace.normal_flip() preserves per-vertex loop UVs automatically!)
    bm.normal_update()
    for f in bm.faces:
        if f.material_index in foliage_mat_indices:
            radial = f.calc_center_median() - canopy_b
            radial.z += up_bias * max(0.8, radial.length * 0.35)
            if f.normal.dot(radial) < 0.0:
                f.normal_flip()

    mesh = bpy.data.meshes.new(name + "_Mesh")
    for m_name in mat_names:
        mesh.materials.append(make_material(m_name))

    bm.to_mesh(mesh)
    bm.free()

    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.use_auto_smooth = True
    mesh.auto_smooth_angle = math.radians(180.0)
    mesh.calc_normals_split()

    # Build hemisphere-safe blended custom split normals: bark keeps tubular normals; foliage blends
    # gently toward outward+upward spherical canopy normals while ALWAYS staying in front hemisphere of poly.normal!
    verts = mesh.vertices
    custom_normals = [None] * len(mesh.loops)

    for poly in mesh.polygons:
        is_foliage = poly.material_index in foliage_mat_indices
        n_geom = poly.normal.copy()
        for li in poly.loop_indices:
            lp = mesh.loops[li]
            n_orig = lp.normal.copy()
            if is_foliage:
                v_co = verts[lp.vertex_index].co
                radial = v_co - canopy_b
                radial.z += up_bias * max(0.8, radial.length * 0.40)
                n_sph = safe_norm(radial, n_geom)
                # Ensure spherical target is in the same hemisphere as the polygon geometric normal!
                if n_sph.dot(n_geom) < 0.15:
                    n_sph = safe_norm(n_sph + n_geom * (0.35 - n_sph.dot(n_geom)), n_geom)
                n_final = safe_norm(n_sph * normal_blend + n_orig * (1.0 - normal_blend), n_geom)
                # Final terminator guard: keep shading normal within ~60 deg of geometric face normal
                if n_final.dot(n_geom) < 0.45:
                    n_final = safe_norm(n_final * 0.55 + n_geom * 0.45, n_geom)
                custom_normals[li] = n_final
            else:
                custom_normals[li] = safe_norm(n_orig, up_b)

    mesh.normals_split_custom_set(custom_normals)
    mesh.validate(verbose=False)
    mesh.update()

    # Verify strict UV bounds [0..1] on foliage faces and compute bounding box in Three.js coords
    uv_data = mesh.uv_layers.active.data
    u_min, u_max, v_min, v_max = 1e9, -1e9, 1e9, -1e9
    for poly in mesh.polygons:
        if poly.material_index in foliage_mat_indices:
            for li in poly.loop_indices:
                u, v = uv_data[li].uv
                u_min, u_max = min(u_min, u), max(u_max, u)
                v_min, v_max = min(v_min, v), max(v_max, v)

    ys = [v.co.z for v in mesh.vertices]
    xs = [v.co.x for v in mesh.vertices]
    zs = [-v.co.y for v in mesh.vertices]

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    filepath = os.path.join(OUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
    )

    mesh.calc_loop_triangles()
    tris = len(mesh.loop_triangles)
    kb = os.path.getsize(filepath) / 1024.0
    print(
        f"[EXPORTED] {filename:20s} | {tris:5d} tris | {kb:6.1f} KB | "
        f"H=[{min(ys):+.2f}..{max(ys):.2f}]m W={max(xs)-min(xs):.2f}x{max(zs)-min(zs):.2f}m | "
        f"FoliageUV u[{u_min:.2f}..{u_max:.2f}] v[{v_min:.2f}..{v_max:.2f}]"
    )
    return tris, kb


# ==============================================================================
# 1. TREE_OAK.GLB (~1,400-2,400 tris, height ~9.5m)
# ==============================================================================

def build_tree_oak():
    reset_scene()
    rng = random.Random(1042)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    MAT_BARK = 0
    MAT_LEAF = 1

    # 1. Gnarled gently curving Somerset English Oak trunk with flared root buttresses
    trunk_p0 = Vector((0.00, -0.18, 0.00))
    trunk_p1 = Vector((0.12,  1.05, -0.06))
    trunk_p2 = Vector((-0.08, 2.35,  0.10))
    trunk_p3 = Vector((0.05,  3.55,  0.02))
    trunk_pts = [eval_cubic_bezier(trunk_p0, trunk_p1, trunk_p2, trunk_p3, i / 6.0) for i in range(7)]
    trunk_rads = [0.54, 0.44, 0.39, 0.35, 0.32, 0.29, 0.25]
    add_tapered_limb(
        bm, uv_layer, trunk_pts, trunk_rads,
        radial_segs=8, mat_idx=MAT_BARK, cap_tip=True, cap_base=False,
        root_flutes=5, root_flare_amp=0.22, uv_v_scale=0.55,
    )

    # 5 heavy gnarled surface root buttresses flaring outward into the turf
    for i in range(5):
        ang = (2.0 * math.pi * i / 5.0) + rng.uniform(-0.22, 0.22)
        dir_r = Vector((math.cos(ang), 0.0, math.sin(ang)))
        r_pts = [
            Vector((0.0, 0.65, 0.0)) + dir_r * 0.22,
            Vector((0.0, 0.28, 0.0)) + dir_r * 0.54,
            Vector((0.0, -0.02, 0.0)) + dir_r * 0.88,
            Vector((0.0, -0.22, 0.0)) + dir_r * 1.15,
        ]
        add_tapered_limb(bm, uv_layer, r_pts, [0.22, 0.16, 0.11, 0.05], radial_segs=5, mat_idx=MAT_BARK)

    # 2. 6 Spreading Primary Oak Boughs + 16 Crooked Secondary Branches
    canopy_anchors = []  # (pos_tj, out_dir_tj, scale)
    n_boughs = 6
    for b in range(n_boughs):
        az = (2.0 * math.pi * b / n_boughs) + rng.uniform(-0.18, 0.18)
        start_t = 0.66 + (b % 3) * 0.14
        p_start = eval_cubic_bezier(trunk_p0, trunk_p1, trunk_p2, trunk_p3, start_t)
        reach = rng.uniform(2.8, 3.65)
        climb = rng.uniform(2.6, 3.85)
        d_hor = Vector((math.cos(az), 0.0, math.sin(az)))
        d_side = Vector((-math.sin(az), 0.0, math.cos(az)))

        bp0 = p_start
        bp1 = p_start + d_hor * (reach * 0.34) + Vector((0.0, climb * 0.42, 0.0)) + d_side * rng.uniform(-0.25, 0.25)
        bp2 = p_start + d_hor * (reach * 0.72) + Vector((0.0, climb * 0.82, 0.0)) + d_side * rng.uniform(-0.35, 0.35)
        bp3 = p_start + d_hor * reach + Vector((0.0, climb, 0.0))
        b_pts = [eval_cubic_bezier(bp0, bp1, bp2, bp3, k / 5.0) for k in range(6)]
        b_rads = [0.20, 0.16, 0.13, 0.10, 0.07, 0.045]
        add_tapered_limb(bm, uv_layer, b_pts, b_rads, radial_segs=6, mat_idx=MAT_BARK)

        # Record outer bough tip cluster anchor
        canopy_anchors.append((bp3, safe_norm(bp3 - Vector((0, 5.4, 0)), Vector((0, 1, 0))), 1.15))

        # Fork 2-3 crooked secondary branches off each primary bough (total 16 secondary limbs!)
        n_sec = 3 if b < 4 else 2
        for s in range(n_sec):
            t_fork = 0.38 + s * 0.24 + rng.uniform(-0.04, 0.04)
            sp0 = eval_cubic_bezier(bp0, bp1, bp2, bp3, t_fork)
            s_az = az + (s - 0.8) * 0.65 + rng.uniform(-0.22, 0.22)
            s_hor = Vector((math.cos(s_az), 0.0, math.sin(s_az)))
            s_len = rng.uniform(1.35, 2.05)
            s_up = rng.uniform(0.75, 1.75)
            sp1 = sp0 + s_hor * (s_len * 0.45) + Vector((0.0, s_up * 0.55, 0.0))
            sp2 = sp0 + s_hor * (s_len * 0.80) + Vector((0.0, s_up * 0.90, 0.0))
            sp3 = sp0 + s_hor * s_len + Vector((0.0, s_up, 0.0))
            s_pts = [eval_cubic_bezier(sp0, sp1, sp2, sp3, k / 3.0) for k in range(4)]
            s_rads = [0.095, 0.072, 0.048, 0.025]
            add_tapered_limb(bm, uv_layer, s_pts, s_rads, radial_segs=5, mat_idx=MAT_BARK)
            canopy_anchors.append((sp2, safe_norm(sp2 - Vector((0, 5.6, 0)), Vector((0, 1, 0))), 0.98))
            canopy_anchors.append((sp3, safe_norm(sp3 - Vector((0, 5.6, 0)), Vector((0, 1, 0))), 1.08))

    # Central upper crown leader fork so the oak dome reaches a lush ~9.5m apex
    crown_pts = [
        trunk_p3,
        trunk_p3 + Vector((-0.18, 1.45, 0.14)),
        trunk_p3 + Vector((0.12,  2.85, -0.10)),
        trunk_p3 + Vector((0.04,  4.10, 0.06)),
    ]
    add_tapered_limb(bm, uv_layer, crown_pts, [0.19, 0.14, 0.09, 0.04], radial_segs=6, mat_idx=MAT_BARK)

    # 3. 58 Crossed & Cupped Domed Oak Leaf-Cluster Canopy Cards (LeavesOak, strict UV [0..1])
    # Layer A: Rich crossed pairs clustered around all 38 branch/bough anchors
    card_count = 0
    for idx, (pos, out_dir, sc) in enumerate(canopy_anchors):
        if card_count >= 44:
            break
        w = rng.uniform(1.85, 2.55) * sc
        h = rng.uniform(1.65, 2.35) * sc
        # Tilt gently outward & upward for airy sunlit volume
        n1 = safe_norm(out_dir + Vector((rng.uniform(-0.3, 0.3), rng.uniform(0.25, 0.65), rng.uniform(-0.3, 0.3))), Vector((0, 1, 0)))
        up1 = Vector((rng.uniform(-0.4, 0.4), 1.0, rng.uniform(-0.4, 0.4)))
        add_cupped_leaf_card(
            bm, uv_layer,
            pos + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.15, 0.25), rng.uniform(-0.25, 0.25))),
            n1, up1, w, h, cup_depth=0.34 * sc, arch_depth=0.28 * sc,
            mat_idx=MAT_LEAF, nu=2, nv=2, anchor_mode="center",
        )
        card_count += 1

        # Add orthogonal crossed spray on every 3rd anchor to give solid interior depth from all angles
        if idx % 3 == 0 and card_count < 44:
            n2 = safe_norm(Vector((-out_dir.z, 0.45, out_dir.x)) + Vector((rng.uniform(-0.25, 0.25), 0.2, rng.uniform(-0.25, 0.25))), Vector((0, 1, 0)))
            add_cupped_leaf_card(
                bm, uv_layer,
                pos + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.2, 0.3), rng.uniform(-0.3, 0.3))),
                n2, Vector((0, 1, 0)), w * 0.92, h * 0.92, cup_depth=0.30 * sc, arch_depth=0.24 * sc,
                mat_idx=MAT_LEAF, nu=2, nv=2, anchor_mode="center",
            )
            card_count += 1

    # Layer B: 14 Billowing Upper-Crown & Top-Dome Canopy Cards (Y = 7.4..9.45m)
    # Ensures an ultra-lush, rounded English oak silhouette from the high Aerial Overview!
    dome_ring = [
        (0.0,  8.75, 0.0,  2.75, 2.55, 0.08),
        (1.6,  8.25, 0.5,  2.50, 2.30, 0.28),
        (-1.5, 8.30, 0.8,  2.45, 2.25, 0.30),
        (0.5,  8.35, -1.6, 2.55, 2.30, 0.28),
        (-0.8, 8.15, -1.5, 2.40, 2.20, 0.32),
        (2.4,  7.45, -1.2, 2.35, 2.15, 0.42),
        (-2.3, 7.50, -0.9, 2.35, 2.15, 0.42),
        (1.8,  7.40, 1.9,  2.30, 2.10, 0.44),
        (-1.7, 7.35, 2.0,  2.35, 2.15, 0.44),
        (0.2,  7.60, 2.4,  2.25, 2.05, 0.46),
        (-0.3, 7.55, -2.5, 2.30, 2.10, 0.45),
        (0.9,  8.85, -0.4, 2.20, 2.05, 0.22),
        (-0.8, 8.80, 0.6,  2.15, 2.00, 0.24),
        (0.1,  9.05, 0.2,  2.10, 1.95, 0.10),
    ]
    for dx, dy, dz, w, h, tilt in dome_ring:
        pos = Vector((dx, dy, dz))
        out_h = safe_norm(Vector((dx, 0.0, dz)), Vector((1, 0, 0)))
        n_dome = safe_norm(Vector((0.0, 1.0, 0.0)) + out_h * tilt, Vector((0, 1, 0)))
        ang_u = rng.uniform(0.0, 2.0 * math.pi)
        up_rand = Vector((math.cos(ang_u), 0.15, math.sin(ang_u)))
        add_cupped_leaf_card(
            bm, uv_layer, pos, n_dome, up_rand, w, h,
            cup_depth=0.40, arch_depth=0.34,
            mat_idx=MAT_LEAF, nu=2, nv=2, anchor_mode="center",
        )

    return finalize_and_export_foliage(
        "TreeOak", "tree_oak.glb", bm,
        mat_names=["TreeBarkOak", "LeavesOak"],
        canopy_center_tj=Vector((0.0, 6.2, 0.0)),
        foliage_mat_indices={MAT_LEAF},
        normal_blend=0.76, up_bias=0.38,
    )


# ==============================================================================
# 2. TREE_CYPRESS.GLB (~900-1,500 tris, height ~10.5m)
# ==============================================================================

def build_tree_cypress():
    reset_scene()
    rng = random.Random(2042)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    MAT_BARK = 0
    MAT_LEAF = 1

    # 1. Tall tapering Mediterranean cypress trunk with gentle organic windswept curve
    p0 = Vector((0.00, -0.16, 0.00))
    p1 = Vector((0.05,  3.20, -0.04))
    p2 = Vector((-0.04, 6.60,  0.08))
    p3 = Vector((0.14,  9.45,  0.12))
    trunk_pts = [eval_cubic_bezier(p0, p1, p2, p3, i / 8.0) for i in range(9)]
    trunk_rads = [0.28, 0.22, 0.19, 0.16, 0.135, 0.11, 0.085, 0.058, 0.028]
    add_tapered_limb(
        bm, uv_layer, trunk_pts, trunk_rads,
        radial_segs=7, mat_idx=MAT_BARK, cap_tip=True,
        root_flutes=4, root_flare_amp=0.16, uv_v_scale=0.60,
    )

    # 2. 14 Short Fastigiate Upward-Sweeping Cypress Limbs (hugging the column!)
    n_limbs = 14
    for i in range(n_limbs):
        t = 0.14 + 0.74 * (i / (n_limbs - 1))
        az = i * 2.39996 + rng.uniform(-0.18, 0.18)  # golden angle spiral!
        base_p = eval_cubic_bezier(p0, p1, p2, p3, t)
        d_hor = Vector((math.cos(az), 0.0, math.sin(az)))
        # Natural columnar cypress envelope radius (broadest at lower-mid, tapering organically to spire)
        env_r = 0.55 + 0.65 * math.sin(t * math.pi * 0.88) * (1.0 - 0.55 * t)
        lp = [
            base_p,
            base_p + d_hor * (env_r * 0.45) + Vector((0.0, 0.38, 0.0)),
            base_p + d_hor * (env_r * 0.68) + Vector((0.0, 0.92, 0.0)),
            base_p + d_hor * (env_r * 0.55) + Vector((0.0, 1.48, 0.0)),
        ]
        add_tapered_limb(bm, uv_layer, lp, [0.075 * (1.1 - 0.5 * t), 0.055, 0.036, 0.018], radial_segs=4, mat_idx=MAT_BARK)

    # 3. 48 Overlapping Upward-Angled Feathery Foliage Plume Cards (LeavesCypress, strict UV [0..1])
    # Organic Roman Mediterranean cypress silhouette: fullest at lower-mid, tapering gracefully into a feathery spire!
    n_whorls = 44
    for i in range(n_whorls):
        u_h = i / (n_whorls - 1)  # 0 at lower skirt (Y=1.2m) -> 1 at crown spire (Y=9.4m)
        y_center = 1.15 + u_h * 8.15
        spine_p = eval_cubic_bezier(p0, p1, p2, p3, min(1.0, y_center / 9.45))
        az = i * 2.399963 + rng.uniform(-0.22, 0.22)
        d_hor = Vector((math.cos(az), 0.0, math.sin(az)))

        # Authentic Mediterranean cypress flame/plume taper: swells quickly then tapers smoothly to apex!
        taper_top = (1.0 - u_h) ** 0.72
        swell_low = 0.55 + 0.55 * math.sin(min(1.0, u_h * 1.45) * math.pi * 0.65)
        profile = swell_low * taper_top
        tuft_var = rng.uniform(0.84, 1.16)
        r_off = max(0.03, profile * tuft_var * 0.92)

        card_base = spine_p + d_hor * (r_off * 0.50) + Vector((0.0, rng.uniform(-0.14, 0.14), 0.0))
        side_tan = Vector((-math.sin(az), 0.0, math.cos(az)))
        n_card = safe_norm(d_hor * 0.85 + Vector((0.0, 0.38 + 0.30 * u_h, 0.0)) + side_tan * rng.uniform(-0.22, 0.22), d_hor)
        up_v = safe_norm(Vector((0.0, 1.0, 0.0)) + d_hor * (0.24 * (1.0 - u_h)) + side_tan * rng.uniform(-0.12, 0.12), Vector((0, 1, 0)))

        card_w = (0.34 + 0.98 * taper_top) * rng.uniform(0.88, 1.14)
        card_h = (0.95 + 1.05 * taper_top) * rng.uniform(0.88, 1.14)
        add_cupped_leaf_card(
            bm, uv_layer, card_base, n_card, up_v, card_w, card_h,
            cup_depth=0.22 * (0.35 + 0.65 * taper_top), arch_depth=0.18,
            mat_idx=MAT_LEAF, nu=2, nv=3, anchor_mode="base",
        )

    # 4 Slender Crossed Plume Spire Cards crowning the tip cleanly at Y = 10.55m!
    apex_base = eval_cubic_bezier(p0, p1, p2, p3, 0.93)
    for k in range(4):
        az = k * (math.pi * 0.5) + 0.35
        d_h = Vector((math.cos(az), 0.0, math.sin(az)))
        n_sp = safe_norm(d_h + Vector((0.0, 0.35, 0.0)), d_h)
        up_sp = safe_norm(Vector((0.07, 1.0, 0.05)) + d_h * 0.06, Vector((0, 1, 0)))
        add_cupped_leaf_card(
            bm, uv_layer, apex_base + Vector((0.0, -0.35 + k * 0.10, 0.0)),
            n_sp, up_sp, 0.44, 1.75, cup_depth=0.08, arch_depth=0.10,
            mat_idx=MAT_LEAF, nu=2, nv=3, anchor_mode="base",
        )

    return finalize_and_export_foliage(
        "TreeCypress", "tree_cypress.glb", bm,
        mat_names=["TreeBarkCypress", "LeavesCypress"],
        canopy_center_tj=Vector((0.04, 4.8, 0.04)),
        foliage_mat_indices={MAT_LEAF},
        normal_blend=0.62, up_bias=0.30,
    )


# ==============================================================================
# 3. TREE_WILLOW.GLB (~1,400-2,200 tris, height ~8.5m)
# ==============================================================================

def build_tree_willow():
    reset_scene()
    rng = random.Random(3042)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    MAT_BARK = 0
    MAT_LEAF = 1

    # 1. Gracefully leaning riverside weeping willow trunk + gnarly waterside roots
    tp0 = Vector((0.00, -0.22, 0.00))
    tp1 = Vector((0.24,  0.95, 0.10))
    tp2 = Vector((0.44,  2.05, 0.18))
    tp3 = Vector((0.56,  3.15, 0.22))
    trunk_pts = [eval_cubic_bezier(tp0, tp1, tp2, tp3, i / 5.0) for i in range(6)]
    trunk_rads = [0.50, 0.42, 0.37, 0.33, 0.30, 0.26]
    add_tapered_limb(
        bm, uv_layer, trunk_pts, trunk_rads,
        radial_segs=8, mat_idx=MAT_BARK, cap_tip=True,
        root_flutes=5, root_flare_amp=0.20, uv_v_scale=0.55,
    )

    for i in range(5):
        ang = (2.0 * math.pi * i / 5.0) + rng.uniform(-0.20, 0.20)
        d_r = Vector((math.cos(ang), 0.0, math.sin(ang)))
        r_pts = [
            Vector((0.08, 0.58, 0.04)) + d_r * 0.20,
            Vector((0.06, 0.22, 0.02)) + d_r * 0.56,
            Vector((0.04, -0.08, 0.0)) + d_r * 0.92,
            Vector((0.02, -0.26, 0.0)) + d_r * 1.18,
        ]
        add_tapered_limb(bm, uv_layer, r_pts, [0.20, 0.15, 0.10, 0.045], radial_segs=5, mat_idx=MAT_BARK)

    # 2. 5 Wide Arching Primary Limbs + 14 Cohesive Secondary Branches
    frond_anchors = []  # (attach_pos, out_dir, hang_len)
    n_prim = 5
    for b in range(n_prim):
        az = (2.0 * math.pi * b / n_prim) + rng.uniform(-0.16, 0.16)
        d_hor = Vector((math.cos(az), 0.0, math.sin(az)))
        d_side = Vector((-math.sin(az), 0.0, math.cos(az)))
        p_s = eval_cubic_bezier(tp0, tp1, tp2, tp3, 0.72 + (b % 2) * 0.22)
        reach = rng.uniform(2.55, 3.15)
        apex_y = rng.uniform(3.25, 4.15)
        bp0 = p_s
        bp1 = p_s + d_hor * (reach * 0.34) + Vector((0.0, apex_y * 0.78, 0.0)) + d_side * rng.uniform(-0.20, 0.20)
        bp2 = p_s + d_hor * (reach * 0.72) + Vector((0.0, apex_y * 1.05, 0.0)) + d_side * rng.uniform(-0.24, 0.24)
        bp3 = p_s + d_hor * reach + Vector((0.0, apex_y * 0.76, 0.0))
        b_pts = [eval_cubic_bezier(bp0, bp1, bp2, bp3, k / 5.0) for k in range(6)]
        add_tapered_limb(bm, uv_layer, b_pts, [0.19, 0.15, 0.12, 0.09, 0.065, 0.04], radial_segs=6, mat_idx=MAT_BARK)

        for tf in (0.58, 0.80, 1.0):
            fp = eval_cubic_bezier(bp0, bp1, bp2, bp3, tf)
            frond_anchors.append((fp, d_hor, rng.uniform(3.3, 4.4)))

        n_sec = 3 if b < 4 else 2
        for s in range(n_sec):
            t_fork = 0.34 + s * 0.22 + rng.uniform(-0.04, 0.04)
            sp0 = eval_cubic_bezier(bp0, bp1, bp2, bp3, t_fork)
            s_az = az + (s - 0.9) * 0.56 + rng.uniform(-0.18, 0.18)
            s_hor = Vector((math.cos(s_az), 0.0, math.sin(s_az)))
            s_len = rng.uniform(1.05, 1.55)
            s_rise = rng.uniform(0.95, 1.60)
            sp1 = sp0 + s_hor * (s_len * 0.42) + Vector((0.0, s_rise * 0.88, 0.0))
            sp2 = sp0 + s_hor * (s_len * 0.78) + Vector((0.0, s_rise * 0.96, 0.0))
            sp3 = sp0 + s_hor * s_len + Vector((0.0, s_rise * 0.56, 0.0))
            s_pts = [eval_cubic_bezier(sp0, sp1, sp2, sp3, k / 3.0) for k in range(4)]
            add_tapered_limb(bm, uv_layer, s_pts, [0.09, 0.065, 0.042, 0.022], radial_segs=5, mat_idx=MAT_BARK)
            frond_anchors.append((sp2, s_hor, rng.uniform(3.0, 4.2)))
            frond_anchors.append((sp3, s_hor, rng.uniform(2.8, 4.0)))

    # 3. 64 Hanging Curtain-Like Drooping Willow Frond Cards (LeavesWillow, STRICT v=1 top -> v=0 bottom!)
    breeze = Vector((0.20, 0.0, 0.12))
    fronds_built = 0

    # Curtain ring A: 42 hanging weeping fronds draped cleanly around primary & secondary limbs
    for idx, (pos, out_d, hang_len) in enumerate(frond_anchors):
        if fronds_built >= 42:
            break
        max_len = max(1.9, pos.y - rng.uniform(0.65, 1.45))
        use_len = min(hang_len, max_len)
        w = rng.uniform(1.25, 1.72)
        add_drooping_willow_frond(
            bm, uv_layer,
            pos + Vector((rng.uniform(-0.18, 0.18), rng.uniform(-0.06, 0.16), rng.uniform(-0.18, 0.18))),
            out_d, width=w, length=use_len,
            arch_out=rng.uniform(0.45, 0.80), cup_depth=0.22,
            sway_tj=breeze * rng.uniform(0.6, 1.3),
            mat_idx=MAT_LEAF, nu=2, nv=3,
        )
        fronds_built += 1

        if idx % 3 == 0 and fronds_built < 42:
            perp_d = Vector((-out_d.z, 0.0, out_d.x)) * (1.0 if idx % 2 == 0 else -1.0)
            add_drooping_willow_frond(
                bm, uv_layer,
                pos + Vector((0.0, -0.10, 0.0)),
                safe_norm(out_d * 0.55 + perp_d * 0.80, out_d),
                width=w * 0.90, length=use_len * 0.88,
                arch_out=0.38, cup_depth=0.18,
                sway_tj=breeze * rng.uniform(0.7, 1.2),
                mat_idx=MAT_LEAF, nu=2, nv=3,
            )
            fronds_built += 1

    # Curtain ring B: 22 Upper-Crown Fountain-Like Arching Willow Dome Fronds (Y = 6.6..8.52m)
    # Tightly woven central rosette + outer cascading umbrella tier so Aerial Overview is lush & seamless!
    crown_c = Vector((0.52, 8.35, 0.18))
    for k in range(22):
        if k < 8:
            az = (2.0 * math.pi * k / 8.0) + rng.uniform(-0.15, 0.15)
            r_ring = rng.uniform(0.10, 0.55)
            y_top = 8.48 - r_ring * 0.35 + rng.uniform(-0.12, 0.12)
            arch_o = rng.uniform(1.35, 1.75)
            hang_l = rng.uniform(2.2, 2.9)
            w_f = rng.uniform(1.45, 1.85)
        else:
            az = (2.0 * math.pi * (k - 8) / 14.0) + 0.22 + rng.uniform(-0.12, 0.12)
            r_ring = rng.uniform(1.15, 2.25)
            y_top = 8.15 - (r_ring - 1.0) * 0.55 + rng.uniform(-0.16, 0.16)
            arch_o = rng.uniform(0.95, 1.45)
            hang_l = rng.uniform(2.9, 3.8)
            w_f = rng.uniform(1.35, 1.75)
        d_h = Vector((math.cos(az), 0.0, math.sin(az)))
        att = Vector((crown_c.x + d_h.x * r_ring, y_top, crown_c.z + d_h.z * r_ring))
        add_drooping_willow_frond(
            bm, uv_layer,
            att, d_h,
            width=w_f, length=hang_l, arch_out=arch_o,
            cup_depth=0.26, sway_tj=breeze * 0.85,
            mat_idx=MAT_LEAF, nu=2, nv=3,
        )

    return finalize_and_export_foliage(
        "TreeWillow", "tree_willow.glb", bm,
        mat_names=["TreeBarkOak", "LeavesWillow"],
        canopy_center_tj=Vector((0.52, 5.2, 0.18)),
        foliage_mat_indices={MAT_LEAF},
        normal_blend=0.60, up_bias=0.35,
    )


# ==============================================================================
# 4. BUSH_HEDGEROW.GLB (~350-600 tris, height ~1.6m)
# ==============================================================================

def build_bush_hedgerow():
    reset_scene()
    rng = random.Random(4042)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    MAT_BARK = 0
    MAT_LEAF = 1

    # 1. Multi-stem woody shrub base (8 crooked branching stems)
    for i in range(8):
        az = (2.0 * math.pi * i / 8.0) + rng.uniform(-0.22, 0.22)
        d_h = Vector((math.cos(az), 0.0, math.sin(az)))
        reach = rng.uniform(0.55, 0.88)
        h_tip = rng.uniform(0.78, 1.15)
        pts = [
            Vector((rng.uniform(-0.08, 0.08), -0.10, rng.uniform(-0.08, 0.08))),
            d_h * (reach * 0.35) + Vector((0.0, h_tip * 0.38, 0.0)),
            d_h * (reach * 0.72) + Vector((0.0, h_tip * 0.74, 0.0)),
            d_h * reach + Vector((0.0, h_tip, 0.0)),
        ]
        add_tapered_limb(bm, uv_layer, pts, [0.058, 0.044, 0.028, 0.015], radial_segs=4, mat_idx=MAT_BARK)

    # 2. 24 Crossed Cupped Foliage Cards (LeavesOak, strict UV [0..1]) forming a lush ~1.6m hedgerow mound
    # Lower & mid perimeter skirt (15 cards)
    for i in range(15):
        az = (2.0 * math.pi * i / 15.0) + rng.uniform(-0.18, 0.18)
        d_h = Vector((math.cos(az), 0.0, math.sin(az)))
        r = rng.uniform(0.42, 0.80)
        y = rng.uniform(0.48, 1.04)
        pos = d_h * r + Vector((0.0, y, 0.0))
        n_c = safe_norm(d_h * 0.85 + Vector((0.0, rng.uniform(0.35, 0.75), 0.0)), Vector((0, 1, 0)))
        up_v = Vector((rng.uniform(-0.3, 0.3), 1.0, rng.uniform(-0.3, 0.3)))
        add_cupped_leaf_card(
            bm, uv_layer, pos, n_c, up_v,
            width=rng.uniform(0.98, 1.34), height=rng.uniform(0.88, 1.22),
            cup_depth=0.22, arch_depth=0.18,
            mat_idx=MAT_LEAF, nu=2, nv=2, anchor_mode="center",
        )

    # Upper mound crown & crossed top cards (9 cards reaching ~1.62m, lush from Aerial view!)
    for i in range(9):
        az = (2.0 * math.pi * i / 9.0) + rng.uniform(-0.22, 0.22)
        d_h = Vector((math.cos(az), 0.0, math.sin(az)))
        r = rng.uniform(0.06, 0.48)
        y = rng.uniform(1.12, 1.48)
        pos = d_h * r + Vector((0.0, y, 0.0))
        n_c = safe_norm(Vector((0.0, 1.0, 0.0)) + d_h * rng.uniform(0.15, 0.45), Vector((0, 1, 0)))
        up_v = Vector((math.cos(az + 1.1), 0.25, math.sin(az + 1.1)))
        add_cupped_leaf_card(
            bm, uv_layer, pos, n_c, up_v,
            width=rng.uniform(0.94, 1.26), height=rng.uniform(0.88, 1.14),
            cup_depth=0.24, arch_depth=0.20,
            mat_idx=MAT_LEAF, nu=2, nv=2, anchor_mode="center",
        )

    return finalize_and_export_foliage(
        "BushHedgerow", "bush_hedgerow.glb", bm,
        mat_names=["TreeBarkOak", "LeavesOak"],
        canopy_center_tj=Vector((0.0, 0.78, 0.0)),
        foliage_mat_indices={MAT_LEAF},
        normal_blend=0.78, up_bias=0.40,
    )


# ==============================================================================
# 5. RIVER_REEDS.GLB (~160-300 tris, height ~1.5m)
# ==============================================================================

def build_river_reeds():
    reset_scene()
    rng = random.Random(5042)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    MAT_REEDS = 0

    # 13 Fanned & Gracefully Arched Marsh Reed-Card Blades (STRICT UV [0..1], v=0 at base!)
    # Outer fanning ring (9 blades) + inner upright crossed core (4 blades)
    for i in range(9):
        az = (2.0 * math.pi * i / 9.0) + rng.uniform(-0.18, 0.18)
        d_h = Vector((math.cos(az), 0.0, math.sin(az)))
        base = d_h * rng.uniform(0.14, 0.34) + Vector((0.0, -0.08, 0.0))
        add_arched_reed_card(
            bm, uv_layer, base, d_h,
            width=rng.uniform(0.48, 0.66),
            height=rng.uniform(1.42, 1.78),
            bend_out=rng.uniform(0.36, 0.60),
            cup_depth=0.07,
            mat_idx=MAT_REEDS, nu=2, nv=4,
        )

    for i in range(4):
        az = (2.0 * math.pi * i / 4.0) + 0.42 + rng.uniform(-0.20, 0.20)
        d_h = Vector((math.cos(az), 0.0, math.sin(az)))
        base = d_h * rng.uniform(0.03, 0.12) + Vector((0.0, -0.08, 0.0))
        add_arched_reed_card(
            bm, uv_layer, base, d_h,
            width=rng.uniform(0.50, 0.64),
            height=rng.uniform(1.62, 1.88),
            bend_out=rng.uniform(0.16, 0.30),
            cup_depth=0.06,
            mat_idx=MAT_REEDS, nu=2, nv=4,
        )

    return finalize_and_export_foliage(
        "RiverReeds", "river_reeds.glb", bm,
        mat_names=["RiverReeds"],
        canopy_center_tj=Vector((0.0, 0.62, 0.0)),
        foliage_mat_indices={MAT_REEDS},
        normal_blend=0.60, up_bias=0.55,
    )


def main():
    print("=== Generating Organic Multi-Branch 3D Trees & Somerset Foliage Library ===")
    build_tree_oak()
    build_tree_cypress()
    build_tree_willow()
    build_bush_hedgerow()
    build_river_reeds()
    print("=== ALL 5 REALISTIC 3D TREE & FOLIAGE .GLB ASSETS GENERATED SUCCESSFULLY! ===")


if __name__ == "__main__":
    main()
