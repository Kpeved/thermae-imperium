#!/usr/bin/env python3
"""
Generates the modular Roman architectural .glb 3D model kit for
"Bathkeeper of Rome (Thermae Imperium)" using Blender 4.0.2.

Coordinate convention:
  - Built in Blender Z-up, front facing -Y.
  - Exported to glTF with export_yup=True -> Y-up, front facing +Z.
    Mapping: glTF (X, Y, Z) = Blender (X, Z, -Y).

Run:
  blender --background --python /home/antigravity/thermae-imperium/blender_scripts/gen_architecture.py
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Matrix, Vector, Euler

OUT_DIR = "/home/antigravity/thermae-imperium/public/assets/models"
os.makedirs(OUT_DIR, exist_ok=True)


# ==============================================================================
# Material Library
# ==============================================================================

MATERIAL_SPECS = {
    "TravertineMarble": {
        "base_color": (0.66, 0.59, 0.48, 1.0),
        "metallic": 0.0,
        "roughness": 0.54,
    },
    "CarvedMarbleAccent": {
        "base_color": (0.80, 0.75, 0.66, 1.0),
        "metallic": 0.0,
        "roughness": 0.42,
    },
    "PompeiiPlaster": {
        "base_color": (0.34, 0.068, 0.045, 1.0),
        "metallic": 0.0,
        "roughness": 0.74,
    },
    "ForgedIron": {
        "base_color": (0.10, 0.098, 0.095, 1.0),
        "metallic": 0.88,
        "roughness": 0.44,
    },
    "CedarWood": {
        "base_color": (0.16, 0.075, 0.032, 1.0),
        "metallic": 0.0,
        "roughness": 0.62,
    },
    "AntiqueBronze": {
        "base_color": (0.46, 0.30, 0.12, 1.0),
        "metallic": 0.90,
        "roughness": 0.32,
    },
    "SootBrick": {
        "base_color": (0.20, 0.072, 0.044, 1.0),
        "metallic": 0.0,
        "roughness": 0.86,
    },
    "EmberGlow": {
        "base_color": (0.96, 0.22, 0.02, 1.0),
        "metallic": 0.0,
        "roughness": 0.88,
        "emission_color": (1.0, 0.34, 0.03, 1.0),
        "emission_strength": 4.0,
    },
    "LeatherDark": {
        "base_color": (0.09, 0.052, 0.032, 1.0),
        "metallic": 0.0,
        "roughness": 0.66,
    },
}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def create_material(name: str):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    spec = MATERIAL_SPECS[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = spec["base_color"]
    bsdf.inputs["Metallic"].default_value = spec["metallic"]
    bsdf.inputs["Roughness"].default_value = spec["roughness"]
    if "emission_color" in spec:
        bsdf.inputs["Emission Color"].default_value = spec["emission_color"]
        bsdf.inputs["Emission Strength"].default_value = spec["emission_strength"]
    return mat


def attach_materials(mesh, mat_names):
    mesh.materials.clear()
    for name in mat_names:
        mesh.materials.append(create_material(name))


# ==============================================================================
# Core BMesh Geometry & UV Utilities
# ==============================================================================

def merge_bmesh(dst: bmesh.types.BMesh, src: bmesh.types.BMesh, mat_idx: int = None, xform: Matrix = None):
    """Recalculates outward normals on src, applies optional transform & material, merges into dst, frees src."""
    bmesh.ops.remove_doubles(src, verts=list(src.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(src, faces=list(src.faces))
    if xform is not None:
        bmesh.ops.transform(src, matrix=xform, verts=list(src.verts))

    src.verts.ensure_lookup_table()
    src.verts.index_update()
    vmap = [dst.verts.new(v.co) for v in src.verts]
    for f in src.faces:
        try:
            nf = dst.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mat_idx if mat_idx is not None else f.material_index
        except ValueError:
            pass
    src.free()


def add_box(dst, cx, cy, cz, sx, sy, sz, bevel=0.0, segments=2, mat_idx=0, rot_euler=None):
    """Adds a chamfered/beveled box centered at (cx, cy, cz) with full extents (sx, sy, sz)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=list(bm.verts))
    if bevel > 0.0:
        max_b = min(sx, sy, sz) * 0.42
        b = min(bevel, max_b)
        if b > 1e-4:
            bmesh.ops.bevel(
                bm,
                geom=list(bm.edges),
                offset=b,
                offset_type="OFFSET",
                segments=segments,
                profile=0.5,
                affect="EDGES",
                clamp_overlap=True,
            )
    mat = Matrix.Translation((cx, cy, cz))
    if rot_euler is not None:
        mat = mat @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    merge_bmesh(dst, bm, mat_idx=mat_idx, xform=mat)


def add_box_bounds(dst, x0, x1, y0, y1, z0, z1, bevel=0.0, segments=2, mat_idx=0):
    """Adds a chamfered box spanning exact bounds [x0,x1] x [y0,y1] x [z0,z1]."""
    add_box(
        dst,
        0.5 * (x0 + x1),
        0.5 * (y0 + y1),
        0.5 * (z0 + z1),
        abs(x1 - x0),
        abs(y1 - y0),
        abs(z1 - z0),
        bevel=bevel,
        segments=segments,
        mat_idx=mat_idx,
    )


def add_cylinder(dst, cx, cy, cz, radius1, radius2, depth, segs=24, mat_idx=0, rot_euler=None, bevel_caps=0.0):
    """Adds a cylinder/cone centered at (cx, cy, cz) along local Z."""
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
    )
    if bevel_caps > 0.0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        if cap_edges:
            bmesh.ops.bevel(
                bm,
                geom=cap_edges,
                offset=min(bevel_caps, depth * 0.35, min(radius1, radius2) * 0.35),
                segments=2,
                affect="EDGES",
                clamp_overlap=True,
            )
    mat = Matrix.Translation((cx, cy, cz))
    if rot_euler is not None:
        mat = mat @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    merge_bmesh(dst, bm, mat_idx=mat_idx, xform=mat)


def add_lathe(dst, profile_rz, segs=48, cx=0.0, cy=0.0, cz=0.0, mat_idx=0, cap_bottom=True, cap_top=True):
    """Revolves a list of (radius, z) tuples around Z axis into a closed solid."""
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)

    for k in range(len(rings) - 1):
        r0 = rings[k]
        r1 = rings[k + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            try:
                bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            except ValueError:
                pass

    if cap_bottom and profile_rz[0][0] > 1e-4:
        c_bot = bm.verts.new((0.0, 0.0, profile_rz[0][1]))
        r0 = rings[0]
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((c_bot, r0[ni], r0[i]))

    if cap_top and profile_rz[-1][0] > 1e-4:
        c_top = bm.verts.new((0.0, 0.0, profile_rz[-1][1]))
        rt = rings[-1]
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((c_top, rt[i], rt[ni]))

    merge_bmesh(dst, bm, mat_idx=mat_idx, xform=Matrix.Translation((cx, cy, cz)))


def add_prism_xz(dst, pts_xz, y0, y1, mat_idx=0, bevel=0.0, bevel_segs=1):
    """Extrudes a 2D polygon in the XZ plane along Y from y0 to y1 (solid closed prism)."""
    bm = bmesh.new()
    n = len(pts_xz)
    # Ensure consistent winding in XZ
    area = 0.0
    for i in range(n):
        x_a, z_a = pts_xz[i]
        x_b, z_b = pts_xz[(i + 1) % n]
        area += x_a * z_b - x_b * z_a
    pts = list(pts_xz) if area >= 0 else list(reversed(pts_xz))

    v_front = [bm.verts.new((x, y0, z)) for (x, z) in pts]
    v_back = [bm.verts.new((x, y1, z)) for (x, z) in pts]

    try:
        bm.faces.new(v_front)
        bm.faces.new(list(reversed(v_back)))
    except ValueError:
        pass
    for i in range(n):
        ni = (i + 1) % n
        try:
            bm.faces.new((v_front[i], v_back[i], v_back[ni], v_front[ni]))
        except ValueError:
            pass

    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=bevel_segs,
            affect="EDGES",
            clamp_overlap=True,
        )
    merge_bmesh(dst, bm, mat_idx=mat_idx)


def add_prism_xy(dst, pts_xy, z0, z1, mat_idx=0, bevel=0.0, bevel_segs=1):
    """Extrudes a 2D polygon in the XY plane along Z from z0 to z1."""
    bm = bmesh.new()
    n = len(pts_xy)
    area = 0.0
    for i in range(n):
        x_a, y_a = pts_xy[i]
        x_b, y_b = pts_xy[(i + 1) % n]
        area += x_a * y_b - x_b * y_a
    pts = list(pts_xy) if area >= 0 else list(reversed(pts_xy))

    v_bot = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    v_top = [bm.verts.new((x, y, z1)) for (x, y) in pts]

    try:
        bm.faces.new(list(reversed(v_bot)))
        bm.faces.new(v_top)
    except ValueError:
        pass
    for i in range(n):
        ni = (i + 1) % n
        try:
            bm.faces.new((v_bot[i], v_bot[ni], v_top[ni], v_top[i]))
        except ValueError:
            pass

    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=bevel_segs,
            affect="EDGES",
            clamp_overlap=True,
        )
    merge_bmesh(dst, bm, mat_idx=mat_idx)


def add_prism_yz(dst, pts_yz, x0, x1, mat_idx=0, bevel=0.0, bevel_segs=1):
    """Extrudes a 2D polygon in the YZ plane along X from x0 to x1."""
    bm = bmesh.new()
    n = len(pts_yz)
    area = 0.0
    for i in range(n):
        y_a, z_a = pts_yz[i]
        y_b, z_b = pts_yz[(i + 1) % n]
        area += y_a * z_b - y_b * z_a
    pts = list(pts_yz) if area >= 0 else list(reversed(pts_yz))

    v0 = [bm.verts.new((x0, y, z)) for (y, z) in pts]
    v1 = [bm.verts.new((x1, y, z)) for (y, z) in pts]
    try:
        bm.faces.new(list(reversed(v0)))
        bm.faces.new(v1)
    except ValueError:
        pass
    for i in range(n):
        ni = (i + 1) % n
        try:
            bm.faces.new((v0[i], v0[ni], v1[ni], v1[i]))
        except ValueError:
            pass

    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=bevel_segs,
            affect="EDGES",
            clamp_overlap=True,
        )
    merge_bmesh(dst, bm, mat_idx=mat_idx)


def add_tube_along_path(dst, points, radii, segs=12, mat_idx=0, closed_loop=False, cap_ends=True):
    """Sweeps a circular tube of varying radius along a 3D polyline."""
    bm = bmesh.new()
    n = len(points)
    pts = [Vector(p) for p in points]
    rings = []

    prev_normal = None
    for i in range(n):
        if closed_loop:
            tangent = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()

        if tangent.length < 1e-6:
            tangent = Vector((0, 0, 1))

        if prev_normal is None:
            ref = Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((1, 0, 0))
            normal = tangent.cross(ref).normalized()
        else:
            # Parallel transport frame to prevent twist artifacts
            normal = prev_normal - tangent * prev_normal.dot(tangent)
            if normal.length < 1e-5:
                ref = Vector((0, 1, 0)) if abs(tangent.y) < 0.9 else Vector((1, 0, 0))
                normal = tangent.cross(ref).normalized()
            else:
                normal.normalize()
        binormal = tangent.cross(normal).normalized()
        prev_normal = normal

        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            offset = (normal * math.cos(a) + binormal * math.sin(a)) * r
            ring.append(bm.verts.new(pts[i] + offset))
        rings.append(ring)

    ring_count = n if closed_loop else n - 1
    for i in range(ring_count):
        r0 = rings[i]
        r1 = rings[(i + 1) % n]
        for s in range(segs):
            ns = (s + 1) % segs
            try:
                bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
            except ValueError:
                pass

    if not closed_loop and cap_ends:
        try:
            bm.faces.new(list(reversed(rings[0])))
            bm.faces.new(rings[-1])
        except ValueError:
            pass

    merge_bmesh(dst, bm, mat_idx=mat_idx)


def add_torus(dst, cx, cy, cz, major_r, minor_r, major_segs=28, minor_segs=14, mat_idx=0, rot_euler=None):
    """Adds a smooth closed torus centered at (cx, cy, cz) lying in local XY plane."""
    pts = []
    for i in range(major_segs):
        a = 2.0 * math.pi * i / major_segs
        pts.append((major_r * math.cos(a), major_r * math.sin(a), 0.0))
    bm = bmesh.new()
    add_tube_along_path(bm, pts, minor_r, segs=minor_segs, mat_idx=mat_idx, closed_loop=True, cap_ends=False)
    mat = Matrix.Translation((cx, cy, cz))
    if rot_euler is not None:
        mat = mat @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    merge_bmesh(dst, bm, mat_idx=mat_idx, xform=mat)


def add_dome_stud(dst, cx, cy, cz, radius, height, axis="-Y", segs=8, mat_idx=1):
    """Adds a hammered bronze/iron dome stud with washer collar oriented along axis."""
    bm = bmesh.new()
    prof = [
        (radius * 1.10, 0.0),
        (radius * 0.96, height * 0.34),
        (radius * 0.62, height * 0.80),
        (radius * 0.14, height),
    ]
    add_lathe(bm, prof, segs=min(segs, 10), mat_idx=mat_idx, cap_bottom=False, cap_top=True)
    if axis == "-Y":
        rot = Euler((math.pi / 2.0, 0.0, 0.0), "XYZ").to_matrix().to_4x4()
    elif axis == "+Y":
        rot = Euler((-math.pi / 2.0, 0.0, 0.0), "XYZ").to_matrix().to_4x4()
    elif axis == "+X":
        rot = Euler((0.0, math.pi / 2.0, 0.0), "XYZ").to_matrix().to_4x4()
    elif axis == "-X":
        rot = Euler((0.0, -math.pi / 2.0, 0.0), "XYZ").to_matrix().to_4x4()
    elif axis == "+Z":
        rot = Matrix.Identity(4)
    else:
        rot = Euler((math.pi, 0.0, 0.0), "XYZ").to_matrix().to_4x4()
    merge_bmesh(dst, bm, mat_idx=mat_idx, xform=Matrix.Translation((cx, cy, cz)) @ rot)


def apply_box_uvs(mesh, scale=0.85, grain_along_x=False):
    """
    Applies clean analytical world-scale triplanar box UVs so tileable PBR textures
    (ashlar travertine, horizontal Roman brick courses, vertical cedar planks)
    map upright and without stretching.
    """
    uv_layer = mesh.uv_layers.get("UVMap") or mesh.uv_layers.new(name="UVMap")
    mesh.uv_layers.active = uv_layer
    verts = mesh.vertices
    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = verts[mesh.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                if grain_along_x:
                    u, v = co.y * scale, co.x * scale
                else:
                    u, v = co.x * scale, co.y * scale
            elif ax >= ay and ax >= az:
                u = (co.y if n.x >= 0 else -co.y) * scale
                v = co.z * scale
            else:
                if grain_along_x:
                    u = co.z * scale
                    v = (co.x if n.y < 0 else -co.x) * scale
                else:
                    u = (co.x if n.y < 0 else -co.x) * scale
                    v = co.z * scale
            uv_layer.data[li].uv = (u, v)


def apply_column_uvs(mesh, scale_u=0.65, scale_v=0.65):
    """
    Hybrid cylindrical + box UVs for columns:
    - Nearly horizontal faces (plinth tops, abacus top/bottom) use clean planar XY UVs.
    - Vertical/curved faces (base torus, fluted shaft, bell capital) use seamless
      cylindrical UVs around Z with per-polygon seam unwrapping.
    """
    uv_layer = mesh.uv_layers.get("UVMap") or mesh.uv_layers.new(name="UVMap")
    mesh.uv_layers.active = uv_layer
    verts = mesh.vertices
    circ_scale = 2.0 * math.pi * 0.32 * scale_u  # circumference in meters * scale

    for poly in mesh.polygons:
        n = poly.normal
        if abs(n.z) > 0.85:
            for li in poly.loop_indices:
                co = verts[mesh.loops[li].vertex_index].co
                uv_layer.data[li].uv = (co.x * scale_u, co.y * scale_u)
        else:
            # Compute angles and unwrap seam per polygon so no face wraps across 0..1
            angles = []
            coords = []
            for li in poly.loop_indices:
                co = verts[mesh.loops[li].vertex_index].co
                coords.append((li, co))
                angles.append(math.atan2(co.y, co.x))
            a_ref = angles[0]
            for idx, (li, co) in enumerate(coords):
                a = angles[idx]
                da = a - a_ref
                while da > math.pi:
                    a -= 2.0 * math.pi
                    da -= 2.0 * math.pi
                while da < -math.pi:
                    a += 2.0 * math.pi
                    da += 2.0 * math.pi
                u = (a / (2.0 * math.pi) + 0.5) * circ_scale
                v = co.z * scale_v
                uv_layer.data[li].uv = (u, v)


def finalize_mesh_object(name: str, bm: bmesh.types.BMesh, mat_names, location=(0, 0, 0),
                         uv_mode="box", uv_scale=0.85, grain_along_x=False, auto_smooth_deg=35.0):
    """Converts BMesh into a Blender Object with clean UVs, auto-smooth creases, and weighted normals."""
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    # Remove any degenerate zero-area faces
    deg_faces = [f for f in bm.faces if f.calc_area() < 1e-8]
    if deg_faces:
        bmesh.ops.delete(bm, geom=deg_faces, context="FACES")

    mesh = bpy.data.meshes.new(name + "_Mesh")
    attach_materials(mesh, mat_names)
    bm.to_mesh(mesh)
    bm.free()

    # Smooth shade all faces + crisp sharp creases above threshold
    for poly in mesh.polygons:
        poly.use_smooth = True

    mesh.use_auto_smooth = True
    mesh.auto_smooth_angle = math.radians(auto_smooth_deg)

    # Mark architectural sharp creases explicitly on edges exceeding threshold
    bm_chk = bmesh.new()
    bm_chk.from_mesh(mesh)
    thresh = math.radians(auto_smooth_deg)
    for e in bm_chk.edges:
        if len(e.link_faces) == 2:
            ang = e.calc_face_angle(0.0)
            if ang > thresh:
                e.smooth = False
            else:
                e.smooth = True
        else:
            e.smooth = False
    bm_chk.to_mesh(mesh)
    bm_chk.free()

    if uv_mode == "column":
        apply_column_uvs(mesh, scale_u=uv_scale, scale_v=uv_scale)
    else:
        apply_box_uvs(mesh, scale=uv_scale, grain_along_x=grain_along_x)

    mesh.validate(verbose=False)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)

    # Weighted Normal modifier keeps flat masonry faces dead-flat while bevels stay silky smooth
    wn = obj.modifiers.new(name="WeightedNormal", type="WEIGHTED_NORMAL")
    wn.keep_sharp = True
    wn.weight = 50

    return obj


def export_glb(objects, filename: str):
    """Exports the given list of Blender objects to a Y-up GLB file."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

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
    print(f"[EXPORTED] {filepath} ({os.path.getsize(filepath) / 1024.0:.1f} KB)")


# ==============================================================================
# 1. column_corinthian.glb
# ==============================================================================

def _build_acanthus_leaf(dst, angle_rad, z_base, height, r_base, r_curl, width_rad, mat_idx=1):
    """
    Sculpts a curved, veined 3D Roman acanthus leaf with real thickness, raised central
    midrib, serrated lateral lobes, and graceful outward drooping tip.
    """
    bm = bmesh.new()
    u_steps = 8   # across leaf width (-1..+1)
    v_steps = 10  # along leaf height (0..1)
    thickness = 0.016

    front_grid = []
    back_grid = []

    for j in range(v_steps + 1):
        v = j / v_steps  # 0 at bottom, 1 at curled tip
        # Organic serrated acanthus width silhouette: tapers at base, 3 subtle lobes, pointed tip
        base_env = math.sin(math.pi * (0.08 + 0.88 * v)) ** 0.75
        lobes = 1.0 + 0.16 * math.sin(v * math.pi * 5.0) * (1.0 - 0.5 * v)
        half_w = width_rad * 0.5 * base_env * lobes * (1.0 - 0.55 * (v ** 3))
        if j == v_steps:
            half_w = width_rad * 0.06

        # Radial profile: hugs bell, then flares strongly outward and droops at the tip
        bell_r = r_base + (r_curl - r_base) * (v ** 1.65)
        curl_droop = 0.0
        if v > 0.72:
            dv = (v - 0.72) / 0.28
            bell_r += 0.048 * math.sin(dv * math.pi * 0.82)
            curl_droop = -0.026 * (dv ** 2.2)
        z = z_base + height * v + curl_droop

        f_row = []
        b_row = []
        for i in range(u_steps + 1):
            u = (i / u_steps) * 2.0 - 1.0  # -1..+1
            theta = angle_rad + u * half_w

            # Sculpted transverse relief: prominent central midrib + flanking concave flutes
            midrib = 0.015 * math.exp(-((u * 3.8) ** 2)) * (1.0 - 0.4 * v)
            flute_wave = 0.006 * math.cos(u * math.pi * 2.5) * (1.0 - u * u)
            cup_curve = -0.012 * (u * u)  # leaf edges curl subtly back around bell
            r_out = bell_r + midrib + flute_wave + cup_curve
            thk = thickness * (0.45 + 0.55 * (1.0 - abs(u) * 0.6)) * (1.0 - 0.45 * v)
            r_in = max(r_base * 0.75, r_out - thk)

            f_row.append(bm.verts.new((r_out * math.cos(theta), r_out * math.sin(theta), z)))
            b_row.append(bm.verts.new((r_in * math.cos(theta), r_in * math.sin(theta), z)))
        front_grid.append(f_row)
        back_grid.append(b_row)

    # Front & back faces
    for j in range(v_steps):
        for i in range(u_steps):
            bm.faces.new((front_grid[j][i], front_grid[j][i + 1], front_grid[j + 1][i + 1], front_grid[j + 1][i]))
            bm.faces.new((back_grid[j][i + 1], back_grid[j][i], back_grid[j + 1][i], back_grid[j + 1][i + 1]))

    # Side perimeter walls (watertight!)
    for j in range(v_steps):
        bm.faces.new((back_grid[j][0], front_grid[j][0], front_grid[j + 1][0], back_grid[j + 1][0]))
        bm.faces.new((front_grid[j][u_steps], back_grid[j][u_steps], back_grid[j + 1][u_steps], front_grid[j + 1][u_steps]))
    for i in range(u_steps):
        bm.faces.new((back_grid[0][i], back_grid[0][i + 1], front_grid[0][i + 1], front_grid[0][i]))
        bm.faces.new((front_grid[v_steps][i], front_grid[v_steps][i + 1], back_grid[v_steps][i + 1], back_grid[v_steps][i]))

    merge_bmesh(dst, bm, mat_idx=mat_idx)


def _build_corner_volute(dst, corner_angle, mat_idx=1):
    """Builds a sculpted Corinthian diagonal corner scroll volute rising to the abacus corner."""
    # Two paired stalks rising from behind upper acanthus and curling outward into a corner spiral
    ca, sa = math.cos(corner_angle), math.sin(corner_angle)
    tx, ty = -sa, ca  # tangent perpendicular to diagonal

    for side in (-1.0, 1.0):
        pts = []
        rads = []
        # Stalk rising from kalathos out to corner
        for k in range(10):
            t = k / 9.0
            r_rad = 0.29 + 0.215 * (t ** 0.85)
            z = 4.62 + 0.22 * math.sin(t * math.pi * 0.56)
            lat = side * (0.055 * (1.0 - t) + 0.022 * t)
            pts.append((r_rad * ca + lat * tx, r_rad * sa + lat * ty, z))
            rads.append(0.026 * (1.0 - 0.28 * t))
        # Tight downward-curling spiral scroll right under the abacus corner
        scroll_cx = 0.495 * ca + side * 0.022 * tx
        scroll_cy = 0.495 * sa + side * 0.022 * ty
        scroll_cz = 4.795
        for k in range(1, 13):
            u = k / 12.0
            ang = u * 2.5 * math.pi
            sr = 0.044 * (1.0 - 0.72 * u)
            px = scroll_cx + sr * math.cos(ang) * ca
            py = scroll_cy + sr * math.cos(ang) * sa
            pz = scroll_cz + sr * math.sin(ang)
            pts.append((px, py, pz))
            rads.append(max(0.008, 0.019 * (1.0 - 0.55 * u)))
        add_tube_along_path(dst, pts, rads, segs=8, mat_idx=mat_idx)

    # Central corner scroll eye boss bridging the paired helices
    eye_r = 0.498
    add_cylinder(
        dst,
        eye_r * ca,
        eye_r * sa,
        4.795,
        0.024,
        0.024,
        0.068,
        segs=12,
        mat_idx=mat_idx,
        rot_euler=(math.pi / 2.0, 0.0, corner_angle),
    )


def _build_concave_abacus_tier(dst, half_corner, concavity, z0, z1, corner_cut=0.055, mat_idx=1):
    """
    Builds one horizontal moulded slab of a classical Corinthian concave-sided abacus
    with chamfered corners (exact diagonal tip distance fits 0.86m square bounding box).
    """
    pts = []
    # Four sides (bottom, right, top, left) curving gently inward + cropped corner faces
    # Corner vertices at (±half_corner, ±half_corner) with corner_cut bevel
    corners = [
        (half_corner, half_corner),
        (-half_corner, half_corner),
        (-half_corner, -half_corner),
        (half_corner, -half_corner),
    ]
    edge_steps = 8
    for c_idx in range(4):
        c0 = Vector(corners[c_idx])
        c1 = Vector(corners[(c_idx + 1) % 4])
        # Corner chamfer start/end along edge
        d = (c1 - c0).normalized()
        p_start = c0 + d * corner_cut
        p_end = c1 - d * corner_cut
        # Inward normal for this edge
        inward = Vector((-d.y, d.x))
        if inward.dot(-0.5 * (c0 + c1)) < 0:
            inward = -inward
        for s in range(edge_steps + 1):
            t = s / edge_steps
            p = p_start.lerp(p_end, t)
            # Smooth parabolic concavity peaking at midpoint
            bow = 4.0 * t * (1.0 - t) * concavity
            p = p + inward * bow
            pts.append((p.x, p.y))
    add_prism_xy(dst, pts, z0, z1, mat_idx=mat_idx, bevel=0.004, bevel_segs=1)


def build_column_corinthian():
    reset_scene()
    bm = bmesh.new()
    # Mat 0: TravertineMarble, Mat 1: CarvedMarbleAccent

    # 1. Stepped square plinth (0.86m wide, z = 0.00 .. 0.24)
    add_box_bounds(bm, -0.43, 0.43, -0.43, 0.43, 0.00, 0.16, bevel=0.012, segments=2, mat_idx=0)
    add_box_bounds(bm, -0.405, 0.405, -0.405, 0.405, 0.155, 0.225, bevel=0.010, segments=2, mat_idx=0)
    add_box_bounds(bm, -0.39, 0.39, -0.39, 0.39, 0.22, 0.245, bevel=0.006, segments=1, mat_idx=1)

    # 2. Attic Double-Torus + Scotia Base (z = 0.24 .. 0.58)
    attic_profile = [
        (0.388, 0.240),
        (0.415, 0.258),
        (0.428, 0.292),  # lower torus crest
        (0.416, 0.326),
        (0.376, 0.348),  # lower fillet under-step
        (0.376, 0.366),
        (0.352, 0.372),
        (0.330, 0.408),  # deep scotia hollow
        (0.335, 0.440),
        (0.364, 0.460),  # upper fillet
        (0.364, 0.476),
        (0.384, 0.494),
        (0.390, 0.514),  # upper torus crest
        (0.378, 0.538),
        (0.354, 0.554),  # apophyge fillet
        (0.340, 0.566),
        (0.330, 0.582),  # joins shaft base exact R = 0.330m
    ]
    add_lathe(bm, attic_profile, segs=48, mat_idx=0)
    # Highlight subtle carved accent fillet ring between scotia and upper torus
    add_lathe(bm, [(0.362, 0.460), (0.370, 0.468), (0.362, 0.476)], segs=48, mat_idx=1)

    # 3. 16-Flute Tapered Entasis Shaft (z = 0.58 .. 4.26, R_base=0.33 -> R_top=0.28)
    bm_shaft = bmesh.new()
    z_start = 0.580
    z_end = 4.260
    h_shaft = z_end - z_start
    num_flutes = 16
    pts_per_flute = 6  # 2 crisp flat fillet corners + 4 concave flute channel points
    n_ang = num_flutes * pts_per_flute  # 96 vertices per ring

    # Vertical stations including tight smooth flute cove terminations at bottom & top
    z_levels = [
        0.580, 0.610, 0.635, 0.655, 0.680, 0.720,
        0.950, 1.250, 1.600, 1.980, 2.380, 2.780, 3.180, 3.550, 3.880,
        4.100, 4.145, 4.175, 4.200, 4.228, 4.260
    ]

    # Precompute angular layout of one flute (fraction of flute pitch)
    # 0.00..0.18: flat fillet ridge, 0.18..0.82: deep semicircular flute channel, 0.82..1.00: flat fillet
    flute_sub = [
        (0.08, 0.00),   # fillet edge left
        (0.20, 0.48),   # concave flute curve
        (0.36, 0.88),
        (0.50, 1.00),   # flute deepest trough
        (0.64, 0.88),
        (0.80, 0.48),
    ]
    # Wait: let's add symmetric fillet corners cleanly -> 6 points per flute:
    # 0: right corner of previous fillet (0.09), 1: flute entry (0.24), 2: trough-left (0.40),
    # 3: trough-right (0.60), 4: flute exit (0.76), 5: left corner of next fillet (0.91)
    # Actually 7 points per flute gives a symmetric deepest center vertex! 16*7 = 112 ang segs -> super crisp!
    flute_sub = [
        (0.08, 0.00),   # flat fillet right edge
        (0.18, 0.42),   # flute wall
        (0.33, 0.85),   # flute inner
        (0.50, 1.00),   # flute trough center
        (0.67, 0.85),   # flute inner
        (0.82, 0.42),   # flute wall
        (0.92, 0.00),   # flat fillet left edge
    ]
    n_ang = num_flutes * len(flute_sub)

    rings = []
    for z in z_levels:
        t = (z - z_start) / h_shaft
        # Classical Roman entasis: gentle convex swelling peaking near 1/3 height
        r_outer = 0.330 * (1.0 - t) + 0.280 * t + 0.013 * math.sin(math.pi * t) * (1.0 - 0.35 * t)
        # Subtle upper apophyge flare right below astragal
        if z > 4.20:
            ft = (z - 4.20) / 0.060
            r_outer += 0.016 * (ft ** 2)

        # Smooth quarter-circle flute depth easing at bottom & top coves
        if z <= 0.635 or z >= 4.200:
            flute_scale = 0.0
        elif z < 0.720:
            u = (z - 0.635) / (0.720 - 0.635)
            flute_scale = math.sin(u * math.pi * 0.5)
        elif z > 4.100:
            u = (4.200 - z) / (4.200 - 4.100)
            flute_scale = math.sin(u * math.pi * 0.5)
        else:
            flute_scale = 1.0

        max_flute_depth = 0.025 * (r_outer / 0.31) * flute_scale

        ring = []
        for fi in range(num_flutes):
            base_a = 2.0 * math.pi * fi / num_flutes
            pitch = 2.0 * math.pi / num_flutes
            for frac, depth_f in flute_sub:
                a = base_a + frac * pitch
                r = r_outer - max_flute_depth * depth_f
                ring.append(bm_shaft.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)

    for k in range(len(rings) - 1):
        r0 = rings[k]
        r1 = rings[k + 1]
        for i in range(n_ang):
            ni = (i + 1) % n_ang
            bm_shaft.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    # Cap shaft ends
    c_bot = bm_shaft.verts.new((0.0, 0.0, z_start))
    c_top = bm_shaft.verts.new((0.0, 0.0, z_end))
    for i in range(n_ang):
        ni = (i + 1) % n_ang
        bm_shaft.faces.new((c_bot, rings[0][ni], rings[0][i]))
        bm_shaft.faces.new((c_top, rings[-1][i], rings[-1][ni]))

    merge_bmesh(bm, bm_shaft, mat_idx=0)

    # 4. Astragal & Necking Fillet Ring (z = 4.26 .. 4.335, CarvedMarbleAccent)
    astragal_profile = [
        (0.292, 4.258),
        (0.308, 4.268),
        (0.318, 4.285),  # astragal semicircular bead crest
        (0.308, 4.302),
        (0.292, 4.312),
        (0.298, 4.316),  # upper fillet step
        (0.298, 4.332),
        (0.278, 4.336),
    ]
    add_lathe(bm, astragal_profile, segs=48, mat_idx=1)

    # 5. Corinthian Bell Capital (Kalathos) Core (z = 4.33 .. 4.865, CarvedMarbleAccent)
    bell_profile = [
        (0.278, 4.332),
        (0.284, 4.440),
        (0.298, 4.560),
        (0.322, 4.680),
        (0.354, 4.785),
        (0.382, 4.842),  # projecting bell lip
        (0.386, 4.858),
        (0.368, 4.866),
    ]
    add_lathe(bm, bell_profile, segs=40, mat_idx=1)

    # Two overlapping staggered tiers of 8 curved acanthus leaves (16 sculpted leaves!)
    for i in range(8):
        ang = i * (2.0 * math.pi / 8.0)
        _build_acanthus_leaf(
            bm,
            angle_rad=ang,
            z_base=4.332,
            height=0.275,
            r_base=0.292,
            r_curl=0.355,
            width_rad=0.62,
            mat_idx=1,
        )
    for i in range(8):
        ang = (i + 0.5) * (2.0 * math.pi / 8.0)
        _build_acanthus_leaf(
            bm,
            angle_rad=ang,
            z_base=4.415,
            height=0.375,
            r_base=0.304,
            r_curl=0.398,
            width_rad=0.64,
            mat_idx=1,
        )

    # 4 Diagonal Corner Scroll Volutes (Helices) at 45°, 135°, 225°, 315°
    for i in range(4):
        ang = (i + 0.5) * (math.pi / 2.0)
        _build_corner_volute(bm, ang, mat_idx=1)

    # 4 Carved Abacus Fleuron Rosettes centered on the 4 flat cardinal faces
    for i in range(4):
        ang = i * (math.pi / 2.0)
        ca, sa = math.cos(ang), math.sin(ang)
        add_dome_stud(
            bm,
            0.365 * ca,
            0.365 * sa,
            4.895,
            radius=0.052,
            height=0.036,
            axis="+X" if i == 0 else ("+Y" if i == 1 else ("-X" if i == 2 else "-Y")),
            segs=10,
            mat_idx=1,
        )

    # 6. Moulded Concave-Sided Corinthian Square Abacus (z = 4.86 .. 5.00, 0.86m outer width)
    _build_concave_abacus_tier(bm, half_corner=0.395, concavity=0.058, z0=4.860, z1=4.908, corner_cut=0.052, mat_idx=1)
    _build_concave_abacus_tier(bm, half_corner=0.415, concavity=0.056, z0=4.906, z1=4.948, corner_cut=0.054, mat_idx=1)
    _build_concave_abacus_tier(bm, half_corner=0.430, concavity=0.050, z0=4.946, z1=5.000, corner_cut=0.056, mat_idx=0)

    obj = finalize_mesh_object(
        "ColumnCorinthian",
        bm,
        ["TravertineMarble", "CarvedMarbleAccent"],
        uv_mode="column",
        uv_scale=0.65,
        auto_smooth_deg=34.0,
    )
    export_glb([obj], "column_corinthian.glb")


# ==============================================================================
# 2. arch_colonnade.glb
# ==============================================================================

def build_arch_colonnade():
    reset_scene()
    bm = bmesh.new()
    # Dimensions: 3.60m wide (x in [-1.80, +1.80]), 5.00m tall (z in [0, 5.00]),
    # 0.65m deep (y in [-0.325, +0.325]).
    # Clear semicircular opening: 2.40m wide (R = 1.20m), springing at z=2.70m, crown at z=3.90m.
    # Mat 0: TravertineMarble, Mat 1: CarvedMarbleAccent

    spring_z = 2.70
    R_open = 1.20
    half_w = 1.80

    # --- 1. Left & Right Piers (z = 0.00 .. 2.70) ---
    for sign in (-1.0, 1.0):
        # Modular outer edge flush at ±1.80m; inner shaft face at ±1.22m so base/impost mouldings
        # step cleanly to ±1.20m leaving >= 2.40m unobstructed clear opening!
        x_out = sign * half_w
        x_in_mould = sign * 1.20
        x_in_shaft = sign * 1.22
        xa, xb = (x_out, x_in_mould) if sign < 0 else (x_in_mould, x_out)
        sa, sb = (x_out, x_in_shaft) if sign < 0 else (x_in_shaft, x_out)
        x_mid = 0.5 * (sa + sb)

        # Stepped Moulded Pier Base (z = 0.00 .. 0.42)
        add_box_bounds(bm, xa, xb, -0.305, 0.305, 0.00, 0.22, bevel=0.010, segments=2, mat_idx=0)
        add_box_bounds(bm, xa, xb, -0.292, 0.292, 0.215, 0.295, bevel=0.012, segments=2, mat_idx=0)
        add_box_bounds(bm, xa, xb, -0.285, 0.285, 0.290, 0.365, bevel=0.016, segments=2, mat_idx=1)
        add_box_bounds(bm, xa, xb, -0.272, 0.272, 0.360, 0.420, bevel=0.010, segments=2, mat_idx=1)

        # Main Pier Shaft (z = 0.42 .. 2.52) with recessed architectural panels on front, back & intrados
        add_box_bounds(bm, sa, sb, -0.255, 0.255, 0.415, 2.525, bevel=0.008, segments=1, mat_idx=0)
        # Sculpted panel framing ribs on front (-Y) and back (+Y) faces (non-overlapping mitred joints)
        for fy in (-1.0, 1.0):
            y_face = fy * 0.252
            y_trim = fy * 0.272
            # Left/right vertical frame stiles tucked cleanly between top & bottom rails
            add_box_bounds(bm, sa + 0.04, sa + 0.11, min(y_face, y_trim), max(y_face, y_trim), 0.602, 2.338, bevel=0.005, mat_idx=1)
            add_box_bounds(bm, sb - 0.11, sb - 0.04, min(y_face, y_trim), max(y_face, y_trim), 0.602, 2.338, bevel=0.005, mat_idx=1)
            # Top/bottom horizontal rails of recessed panel
            add_box_bounds(bm, sa + 0.04, sb - 0.04, min(y_face, y_trim), max(y_face, y_trim), 0.520, 0.600, bevel=0.005, mat_idx=1)
            add_box_bounds(bm, sa + 0.04, sb - 0.04, min(y_face, y_trim), max(y_face, y_trim), 2.340, 2.420, bevel=0.005, mat_idx=1)
        # Inner reveal decorative pilaster strips facing the archway opening
        x_rev0 = x_in_shaft
        x_rev1 = x_in_shaft - sign * 0.015
        add_box_bounds(bm, min(x_rev0, x_rev1), max(x_rev0, x_rev1), -0.245, -0.175, 0.48, 2.46, bevel=0.004, mat_idx=1)
        add_box_bounds(bm, min(x_rev0, x_rev1), max(x_rev0, x_rev1), 0.175, 0.245, 0.48, 2.46, bevel=0.004, mat_idx=1)

        # Projecting Impost Capital (z = 2.52 .. 2.70, exact springing at 2.70m)
        add_box_bounds(bm, xa, xb, -0.278, 0.278, 2.518, 2.565, bevel=0.010, segments=2, mat_idx=1)
        add_box_bounds(bm, xa, xb, -0.295, 0.295, 2.560, 2.635, bevel=0.012, segments=2, mat_idx=1)
        add_box_bounds(bm, xa, xb, -0.312, 0.312, 2.630, 2.700, bevel=0.010, segments=2, mat_idx=1)

    # --- 2. Arched Spandrel Masonry Wall (z = 2.70 .. 4.35, exact semicircular cutout R=1.20m) ---
    arch_segs = 32
    # Build two symmetric spandrel masonry halves (left & right) meeting at keystone crown (x=0)
    # so every polygon is cleanly convex/well-triangulated without self-intersection!
    z_spandrel_top = 4.35
    for side in (-1.0, 1.0):
        # Build radial wedge blocks from intrados (R=1.20) to outer rectangle boundary
        # Outer rectangle corners: (side*1.80, 2.70), (side*1.80, 4.35), (0.0, 4.35)
        n_half = arch_segs // 2
        for k in range(n_half):
            a0 = (k / n_half) * (math.pi / 2.0)        # 0 at horizontal, pi/2 at crown
            a1 = ((k + 1) / n_half) * (math.pi / 2.0)

            def outer_point(ang):
                c = math.cos(ang)
                s = math.sin(ang)
                # Ray from (0, spring_z) in direction (side*c, s) intersecting box |x|=1.80 or z=4.35
                tx = (half_w / c) if c > 1e-5 else 1e9
                tz = ((z_spandrel_top - spring_z) / s) if s > 1e-5 else 1e9
                t = min(tx, tz)
                return (side * c * t, spring_z + s * t)

            p_in0 = (side * R_open * math.cos(a0), spring_z + R_open * math.sin(a0))
            p_in1 = (side * R_open * math.cos(a1), spring_z + R_open * math.sin(a1))
            p_out0 = outer_point(a0)
            p_out1 = outer_point(a1)

            # Check if corner (side*1.80, 4.35) falls between a0 and a1
            corner_ang = math.atan2(z_spandrel_top - spring_z, half_w)
            if a0 < corner_ang < a1:
                p_cor = (side * half_w, z_spandrel_top)
                poly = [p_in0, p_out0, p_cor, p_out1, p_in1]
            else:
                poly = [p_in0, p_out0, p_out1, p_in1]

            # Core masonry wall (depth 0.48m: y in [-0.24, +0.24])
            add_prism_xz(bm, poly, -0.240, 0.240, mat_idx=0)

    # Soffit coffer border ribs along front & back of the curved intrados barrel
    for k in range(arch_segs):
        a0 = math.pi * k / arch_segs
        a1 = math.pi * (k + 1) / arch_segs
        r_in = R_open
        r_out = R_open + 0.045
        poly = [
            (r_in * math.cos(a0), spring_z + r_in * math.sin(a0)),
            (r_out * math.cos(a0), spring_z + r_out * math.sin(a0)),
            (r_out * math.cos(a1), spring_z + r_out * math.sin(a1)),
            (r_in * math.cos(a1), spring_z + r_in * math.sin(a1)),
        ]
        add_prism_xz(bm, poly, -0.252, -0.175, mat_idx=1)
        add_prism_xz(bm, poly, 0.175, 0.252, mat_idx=1)

    # --- 3. Layered Classical Archivolts (both front -Y and back +Y) ---
    archivolt_bands = [
        (1.200, 1.295, 0.268),  # inner fascia
        (1.292, 1.405, 0.282),  # stepped outer fascia
        (1.402, 1.468, 0.296),  # projecting curved hood mould
    ]
    for r0, r1, y_ext in archivolt_bands:
        for k in range(arch_segs):
            a0 = math.pi * k / arch_segs
            a1 = math.pi * (k + 1) / arch_segs
            poly = [
                (r0 * math.cos(a0), spring_z + r0 * math.sin(a0)),
                (r1 * math.cos(a0), spring_z + r1 * math.sin(a0)),
                (r1 * math.cos(a1), spring_z + r1 * math.sin(a1)),
                (r0 * math.cos(a1), spring_z + r0 * math.sin(a1)),
            ]
            add_prism_xz(bm, poly, -y_ext, -0.235, mat_idx=1)
            add_prism_xz(bm, poly, 0.235, y_ext, mat_idx=1)

    # --- 4. 15 Projecting Radial Wedge Voussoirs + Prominent Raised Keystone ---
    num_voussoirs = 15  # odd -> middle index 7 is exact crown keystone!
    da_v = math.pi / num_voussoirs
    gap = 0.008  # subtle radial mortar joint reveal
    for vi in range(num_voussoirs):
        a0 = vi * da_v + gap
        a1 = (vi + 1) * da_v - gap
        is_keystone = (vi == num_voussoirs // 2)
        if is_keystone:
            # Grand sculpted trapezoidal keystone rising up to support the architrave
            r_in = R_open - 0.015
            r_out = 1.655
            a0_k = math.pi * 0.5 - da_v * 0.58
            a1_k = math.pi * 0.5 + da_v * 0.58
            poly_k = [
                (r_in * math.cos(a0_k), spring_z + r_in * math.sin(a0_k)),
                (r_out * math.cos(a0_k), min(4.355, spring_z + r_out * math.sin(a0_k))),
                (r_out * math.cos(a1_k), min(4.355, spring_z + r_out * math.sin(a1_k))),
                (r_in * math.cos(a1_k), spring_z + r_in * math.sin(a1_k)),
            ]
            add_prism_xz(bm, poly_k, -0.315, 0.315, mat_idx=1, bevel=0.010, bevel_segs=2)
            # Crown cap moulding on top of keystone
            add_box_bounds(bm, -0.235, 0.235, -0.324, 0.324, 4.27, 4.35, bevel=0.008, segments=2, mat_idx=1)
        else:
            # Alternating subtle stepped rustication depth on voussoirs
            r_in = 1.215
            r_out = 1.455 if (vi % 2 == 0) else 1.495
            y_v = 0.298 if (vi % 2 == 0) else 0.305
            poly_v = [
                (r_in * math.cos(a0), spring_z + r_in * math.sin(a0)),
                (r_out * math.cos(a0), spring_z + r_out * math.sin(a0)),
                (r_out * math.cos(a1), spring_z + r_out * math.sin(a1)),
                (r_in * math.cos(a1), spring_z + r_in * math.sin(a1)),
            ]
            add_prism_xz(bm, poly_v, -y_v, -0.235, mat_idx=1, bevel=0.006, bevel_segs=1)
            add_prism_xz(bm, poly_v, 0.235, y_v, mat_idx=1, bevel=0.006, bevel_segs=1)

    # --- 5. Framed Spandrel Panels & Sculpted Relief Medallions (front & back) ---
    for side in (-1.0, 1.0):
        # Triangular spandrel inset border frame + carved rosette disc at centroid
        cx_sp = side * 1.42
        cz_sp = 4.02
        for fy in (-1.0, 1.0):
            # Vertical outer frame strip near pier edge (butts cleanly below top horizontal strip)
            add_box_bounds(
                bm,
                min(side * 1.72, side * 1.66), max(side * 1.72, side * 1.66),
                min(fy * 0.238, fy * 0.264), max(fy * 0.238, fy * 0.264),
                3.45, 4.198,
                bevel=0.004, mat_idx=1,
            )
            # Horizontal top spandrel frame strip under architrave
            add_box_bounds(
                bm,
                min(side * 1.72, side * 0.92), max(side * 1.72, side * 0.92),
                min(fy * 0.238, fy * 0.264), max(fy * 0.238, fy * 0.264),
                4.200, 4.260,
                bevel=0.004, mat_idx=1,
            )
            # Carved Roman circular patera/rosette relief medallion in each spandrel
            add_cylinder(
                bm,
                cx_sp, fy * 0.252, cz_sp,
                0.145, 0.135, 0.028,
                segs=20, mat_idx=1,
                rot_euler=(math.pi / 2.0, 0.0, 0.0),
                bevel_caps=0.006,
            )
            add_dome_stud(
                bm,
                cx_sp, fy * 0.264, cz_sp,
                radius=0.055, height=0.024,
                axis="-Y" if fy < 0 else "+Y",
                segs=14, mat_idx=1,
            )

    # --- 6. Projecting Classical Entablature with Architrave, Frieze, Dentils & Cornice (z = 4.35 .. 5.00) ---
    # 2-fascia stepped architrave (z = 4.35 .. 4.53)
    add_box_bounds(bm, -half_w, half_w, -0.268, 0.268, 4.350, 4.435, bevel=0.006, segments=1, mat_idx=1)
    add_box_bounds(bm, -half_w, half_w, -0.282, 0.282, 4.430, 4.505, bevel=0.006, segments=1, mat_idx=1)
    add_box_bounds(bm, -half_w, half_w, -0.296, 0.296, 4.500, 4.535, bevel=0.006, segments=2, mat_idx=1)

    # Recessed classical frieze band (z = 4.535 .. 4.725)
    add_box_bounds(bm, -half_w, half_w, -0.262, 0.262, 4.530, 4.728, bevel=0.005, segments=1, mat_idx=0)

    # Dentil bed-mould + 24 individual carved dentil blocks on BOTH front & back (z = 4.725 .. 4.815)
    add_box_bounds(bm, -half_w, half_w, -0.278, 0.278, 4.722, 4.748, bevel=0.004, segments=1, mat_idx=1)
    n_dentils = 24
    pitch = (2.0 * half_w) / n_dentils
    for di in range(n_dentils):
        dx = -half_w + (di + 0.5) * pitch
        dw = pitch * 0.56
        add_box_bounds(bm, dx - dw * 0.5, dx + dw * 0.5, -0.305, -0.265, 4.744, 4.812, bevel=0.004, segments=1, mat_idx=1)
        add_box_bounds(bm, dx - dw * 0.5, dx + dw * 0.5, 0.265, 0.305, 4.744, 4.812, bevel=0.004, segments=1, mat_idx=1)
    # Core backing behind dentils
    add_box_bounds(bm, -half_w, half_w, -0.272, 0.272, 4.744, 4.818, mat_idx=1)

    # Projecting Corona & Cyma Recta Cornice reaching exact depth 0.65m (y in [-0.325, +0.325]) & exact height 5.00m
    add_box_bounds(bm, -half_w, half_w, -0.312, 0.312, 4.812, 4.862, bevel=0.008, segments=2, mat_idx=1)
    add_box_bounds(bm, -half_w, half_w, -0.325, 0.325, 4.858, 4.948, bevel=0.010, segments=2, mat_idx=1)
    add_box_bounds(bm, -half_w, half_w, -0.320, 0.320, 4.944, 5.000, bevel=0.008, segments=2, mat_idx=0)

    obj = finalize_mesh_object(
        "ArchColonnade",
        bm,
        ["TravertineMarble", "CarvedMarbleAccent"],
        uv_mode="box",
        uv_scale=0.60,
        auto_smooth_deg=34.0,
    )
    export_glb([obj], "arch_colonnade.glb")


# ==============================================================================
# 3. alcove_niche.glb
# ==============================================================================

def _build_scallop_conch(dst, cx, cy_front, z_spring, radius, n_ribs=11, mat_idx=2):
    """
    Constructs a sculpted ribbed Roman scallop-shell half-dome conch recessed into +Y
    from y=cy_front to y=cy_front+radius, z=z_spring to z_spring+radius.
    Watertight solid shell with outer backing wall!
    """
    bm = bmesh.new()
    u_segs = n_ribs * 4   # 44 angular segments across the semicircle (0..pi)
    v_segs = 14           # radial segments from rear shell hinge to front arch rim
    shell_thk = 0.055

    # Parameterize the quarter-sphere dome naturally from the bottom-back center hinge
    # so the 11 scallop ribs radiate upward & forward like a real Roman coquille conch!
    # Angle alpha around the vertical-forward fan from the back-bottom hinge (0, R, 0):
    # Actually standard hemispherical coordinates with rib modulation along azimuth theta (0..pi)
    # where ribs taper to a fan hinge at the bottom-back pole (x=0, y=cy_front+R, z=z_spring)!
    # Let's use spherical coords centered at (cx, cy_front, z_spring):
    # Wait: if pole is at back-bottom (0, R, 0), let's compute the exact spherical ray from center (0, 0, 0)
    # and compute the polar angle psi relative to the hinge (0, R, 0) in the front arch plane!
    in_grid = []
    out_grid = []
    for j in range(v_segs + 1):
        # Elevation phi: 0 at springing horizontal rim, pi/2 at crown?
        # Better: parameterize by front-arch angle alpha in [0, pi] (left->top->right)
        # and depth parameter t in [0, 1] from back hinge (t=0) to front arch edge (t=1)!
        # On the quarter-sphere (y >= 0, z >= 0, x^2 + y^2 + z^2 = R^2):
        # Great circles radiating from the back-center hinge H=(0, R, 0) to the front arch rim
        # P(alpha) = (R*cos(alpha), 0, R*sin(alpha)) are EXACT geodesic scallop ribs!
        t = j / v_segs  # 0 = hinge at back center, 1 = front semicircular arch rim
        in_row = []
        out_row = []
        for i in range(u_segs + 1):
            alpha = math.pi * i / u_segs  # 0 (right) .. pi/2 (top) .. pi (left)
            # Slerp from H = (0, 1, 0) to P = (cos(alpha), 0, sin(alpha)) (90 deg arc!)
            ang = t * (math.pi * 0.5)
            dx = math.sin(ang) * math.cos(alpha)
            dy = math.cos(ang)
            dz = math.sin(ang) * math.sin(alpha)

            # Scallop concave flute depth: zero right at hinge pole (to stay clean), deepest toward front rim
            rib_wave = abs(math.sin(n_ribs * alpha))  # 11 arched ribs with sharp concave flutes!
            flute_relief = 0.032 * (math.sin(t * math.pi * 0.85)) * (1.0 - rib_wave ** 0.75)

            r_in = radius + flute_relief  # grooves carved outward into the stone wall
            r_out = radius + shell_thk + 0.035

            p_in = (cx + r_in * dx, cy_front + r_in * dy, z_spring + r_in * dz)
            p_out = (cx + r_out * dx, cy_front + r_out * dy, z_spring + r_out * dz)
            in_row.append(bm.verts.new(p_in))
            out_row.append(bm.verts.new(p_out))
        in_grid.append(in_row)
        out_grid.append(out_row)

    for j in range(v_segs):
        for i in range(u_segs):
            # Inner concave surface facing forward/inward
            bm.faces.new((in_grid[j][i], in_grid[j + 1][i], in_grid[j + 1][i + 1], in_grid[j][i + 1]))
            # Outer back surface
            bm.faces.new((out_grid[j][i], out_grid[j][i + 1], out_grid[j + 1][i + 1], out_grid[j + 1][i]))

    # Close front semicircular rim edge & bottom springing edge
    for i in range(u_segs):
        bm.faces.new((in_grid[v_segs][i], out_grid[v_segs][i], out_grid[v_segs][i + 1], in_grid[v_segs][i + 1]))
    for j in range(v_segs):
        bm.faces.new((in_grid[j][0], out_grid[j][0], out_grid[j + 1][0], in_grid[j + 1][0]))
        bm.faces.new((out_grid[j][u_segs], in_grid[j][u_segs], in_grid[j + 1][u_segs], out_grid[j + 1][u_segs]))

    merge_bmesh(dst, bm, mat_idx=mat_idx)


def build_alcove_niche():
    reset_scene()
    bm = bmesh.new()
    # Dimensions: 1.85m wide (x in [-0.925, +0.925]), 3.40m tall (z in [0, 3.40]),
    # 0.80m deep (y_blender in [-0.12, +0.68] -> glTF z in [-0.68, +0.12]),
    # origin at floor front-center (0, 0, 0), facing +Z in glTF (-Y in Blender).
    # Pedestal sill top at EXACT z = 0.95m.
    # Materials: 0=TravertineMarble, 1=PompeiiPlaster, 2=CarvedMarbleAccent

    R_niche = 0.56
    z_sill = 0.95
    z_spring = 2.22  # crown of conch = 2.22 + 0.56 = 2.78m
    y_wall = 0.00    # flush wall surround plane
    y_back = 0.68    # outer rear face of stone housing (total depth -0.12..+0.68 = 0.80m)

    # --- 1. Lower Dado Base & Projecting Pedestal Sill (z = 0.00 .. 0.95) ---
    # Skirting plinth (z = 0.00 .. 0.16)
    add_box_bounds(bm, -0.895, 0.895, -0.095, y_back, 0.00, 0.16, bevel=0.010, segments=2, mat_idx=0)
    # Main dado stone block (z = 0.16 .. 0.82)
    add_box_bounds(bm, -0.865, 0.865, -0.055, y_back, 0.155, 0.825, bevel=0.008, segments=1, mat_idx=0)
    # Framed decorative dado apron panel on front (-Y)
    add_box_bounds(bm, -0.68, 0.68, -0.072, -0.050, 0.24, 0.74, bevel=0.006, segments=1, mat_idx=2)
    add_box_bounds(bm, -0.58, 0.58, -0.062, -0.048, 0.31, 0.67, bevel=0.004, segments=1, mat_idx=1)

    # Projecting moulded pedestal sill whose flat top resting shelf is at EXACT z = 0.95m!
    add_box_bounds(bm, -0.895, 0.895, -0.088, y_back, 0.820, 0.880, bevel=0.012, segments=2, mat_idx=2)
    add_box_bounds(bm, -0.920, 0.920, -0.118, y_back, 0.876, z_sill, bevel=0.010, segments=2, mat_idx=2)
    # Semicircular statue plinth pad flush on sill inside the niche (z = 0.950 top)
    # (Already solidly supported by the sill box extending to y_back=0.68 at z=0.95!)

    # --- 2. Concave Semicircular Back Shell (z = 0.95 .. 2.22) & Watertight Stone Housing ---
    n_arc = 28
    # Inner PompeiiPlaster concave apse lining (thickness 0.04m into stone housing)
    for k in range(n_arc):
        a0 = math.pi * k / n_arc
        a1 = math.pi * (k + 1) / n_arc
        r_in = R_niche
        r_mid = R_niche + 0.045
        poly = [
            (r_in * math.cos(a0), y_wall + r_in * math.sin(a0)),
            (r_mid * math.cos(a0), y_wall + r_mid * math.sin(a0)),
            (r_mid * math.cos(a1), y_wall + r_mid * math.sin(a1)),
            (r_in * math.cos(a1), y_wall + r_in * math.sin(a1)),
        ]
        add_prism_xy(bm, poly, z_sill, z_spring, mat_idx=1)

        # Outer TravertineMarble masonry housing wrapping tightly around the concave shell
        # From r_mid out to rectangular box x in [-0.86, +0.86], y in [0.00, 0.68]
        def box_ray(ang):
            c, s = math.cos(ang), math.sin(ang)
            tx = (0.86 / abs(c)) if abs(c) > 1e-5 else 1e9
            ty = (y_back / s) if s > 1e-5 else 1e9
            t = min(tx, ty)
            return (c * t, y_wall + s * t)

        p_b0 = box_ray(a0)
        p_b1 = box_ray(a1)
        poly_m = [
            (r_mid * math.cos(a0), y_wall + r_mid * math.sin(a0)),
            p_b0,
            p_b1,
            (r_mid * math.cos(a1), y_wall + r_mid * math.sin(a1)),
        ]
        # Insert rear corners if spanned
        c_ang_r = math.atan2(y_back, 0.86)
        c_ang_l = math.pi - c_ang_r
        if a0 < c_ang_r < a1:
            poly_m.insert(2, (0.86, y_back))
        elif a0 < c_ang_l < a1:
            poly_m.insert(2, (-0.86, y_back))
        add_prism_xy(bm, poly_m, z_sill, z_spring, mat_idx=0)

    # Curved carved impost cornice band wrapping inside the apse at springing z = 2.22
    for k in range(n_arc):
        a0 = math.pi * k / n_arc
        a1 = math.pi * (k + 1) / n_arc
        r_a = R_niche - 0.022
        r_b = R_niche + 0.020
        poly = [
            (r_a * math.cos(a0), y_wall + r_a * math.sin(a0)),
            (r_b * math.cos(a0), y_wall + r_b * math.sin(a0)),
            (r_b * math.cos(a1), y_wall + r_b * math.sin(a1)),
            (r_a * math.cos(a1), y_wall + r_a * math.sin(a1)),
        ]
        add_prism_xy(bm, poly, z_spring - 0.065, z_spring + 0.010, mat_idx=2)

    # --- 3. Ribbed Scallop Half-Dome Conch Top (z = 2.22 .. 2.78) ---
    _build_scallop_conch(bm, 0.0, y_wall, z_spring, R_niche, n_ribs=11, mat_idx=2)
    # Carved fan hinge rosette at back-center of conch (x=0, y=R_niche, z=z_spring)
    add_dome_stud(bm, 0.0, y_wall + R_niche - 0.01, z_spring + 0.04, radius=0.075, height=0.042, axis="-Y", segs=12, mat_idx=2)

    # Upper masonry spandrel surround & rear housing behind the conch (z = 2.22 .. 2.86)
    n_arch = 24
    for side in (-1.0, 1.0):
        nh = n_arch // 2
        for k in range(nh):
            a0 = (k / nh) * (math.pi * 0.5)
            a1 = ((k + 1) / nh) * (math.pi * 0.5)

            def sp_out(ang):
                c, s = math.cos(ang), math.sin(ang)
                tx = (0.86 / c) if c > 1e-5 else 1e9
                tz = ((2.86 - z_spring) / s) if s > 1e-5 else 1e9
                t = min(tx, tz)
                return (side * c * t, z_spring + s * t)

            p0 = (side * R_niche * math.cos(a0), z_spring + R_niche * math.sin(a0))
            p1 = (side * R_niche * math.cos(a1), z_spring + R_niche * math.sin(a1))
            q0 = sp_out(a0)
            q1 = sp_out(a1)
            c_ang = math.atan2(2.86 - z_spring, 0.86)
            if a0 < c_ang < a1:
                poly = [p0, q0, (side * 0.86, 2.86), q1, p1]
            else:
                poly = [p0, q0, q1, p1]
            add_prism_xz(bm, poly, y_wall, y_back, mat_idx=0)
    # Rear backing closure strictly behind the conch cavity (inset inside side spandrel planes -> zero z-fighting!)
    add_box_bounds(bm, -0.60, 0.60, y_back - 0.075, y_back - 0.004, z_spring + 0.004, 2.852, mat_idx=0)

    # Front curved moulded archivolt framing the scallop conch opening (z = 2.22 .. 2.85)
    for k in range(n_arch):
        a0 = math.pi * k / n_arch
        a1 = math.pi * (k + 1) / n_arch
        for r0, r1, y_p in ((R_niche, R_niche + 0.055, -0.036), (R_niche + 0.052, R_niche + 0.095, -0.052)):
            poly = [
                (r0 * math.cos(a0), z_spring + r0 * math.sin(a0)),
                (r1 * math.cos(a0), z_spring + r1 * math.sin(a0)),
                (r1 * math.cos(a1), z_spring + r1 * math.sin(a1)),
                (r0 * math.cos(a1), z_spring + r0 * math.sin(a1)),
            ]
            add_prism_xz(bm, poly, y_p, 0.015, mat_idx=2)

    # --- 4. Flanking 5-Flute Pilasters with Bases & Capitals (x = ±0.74, z = 0.95 .. 2.85) ---
    for sign in (-1.0, 1.0):
        px = sign * 0.735
        # Attic pilaster base (z = 0.95 .. 1.11)
        add_box_bounds(bm, px - 0.13, px + 0.13, -0.105, 0.02, z_sill, 1.02, bevel=0.008, segments=2, mat_idx=2)
        add_box_bounds(bm, px - 0.118, px + 0.118, -0.095, 0.02, 1.015, 1.075, bevel=0.012, segments=2, mat_idx=2)
        add_box_bounds(bm, px - 0.108, px + 0.108, -0.085, 0.02, 1.070, 1.110, bevel=0.008, segments=1, mat_idx=2)

        # Fluted pilaster shaft (z = 1.11 .. 2.62) with 5 real carved vertical flute grooves!
        shaft_half_w = 0.100
        y_face = -0.075
        y_base_p = 0.015
        flute_pts = [(px + shaft_half_w, y_base_p), (px - shaft_half_w, y_base_p), (px - shaft_half_w, y_face)]
        n_pf = 5
        span = 2.0 * (shaft_half_w - 0.016)
        x_start = px - (shaft_half_w - 0.016)
        pitch = span / n_pf
        for fi in range(n_pf):
            fx0 = x_start + fi * pitch
            flute_pts.append((fx0 + pitch * 0.14, y_face))
            flute_pts.append((fx0 + pitch * 0.30, y_face + 0.012))
            flute_pts.append((fx0 + pitch * 0.50, y_face + 0.018))
            flute_pts.append((fx0 + pitch * 0.70, y_face + 0.012))
            flute_pts.append((fx0 + pitch * 0.86, y_face))
        flute_pts.append((px + shaft_half_w, y_face))
        add_prism_xy(bm, flute_pts, 1.135, 2.595, mat_idx=0)
        # Unfluted apophyge shaft ends (bottom & top caps of flutes)
        add_box_bounds(bm, px - shaft_half_w, px + shaft_half_w, y_face, y_base_p, 1.105, 1.134, bevel=0.004, mat_idx=0)
        add_box_bounds(bm, px - shaft_half_w, px + shaft_half_w, y_face, y_base_p, 2.596, 2.625, bevel=0.004, mat_idx=0)

        # Pilaster Capital (z = 2.62 .. 2.86): astragal necking, bell, corner volute scrolls & abacus
        add_box_bounds(bm, px - 0.108, px + 0.108, -0.088, 0.02, 2.622, 2.652, bevel=0.008, segments=2, mat_idx=2)
        add_box_bounds(bm, px - 0.115, px + 0.115, -0.095, 0.02, 2.650, 2.785, bevel=0.012, segments=2, mat_idx=2)
        for s_scroll in (-1.0, 1.0):
            add_cylinder(
                bm,
                px + s_scroll * 0.112, -0.082, 2.770,
                0.030, 0.030, 0.070,
                segs=14, mat_idx=2,
                rot_euler=(math.pi / 2.0, 0.0, 0.0),
                bevel_caps=0.005,
            )
        add_box_bounds(bm, px - 0.132, px + 0.132, -0.112, 0.02, 2.785, 2.858, bevel=0.009, segments=2, mat_idx=2)

    # --- 5. Classical Entablature & Triangular Pediment Crown (z = 2.86 .. 3.40) ---
    # Architrave, frieze & dentil cornice (non-overlapping vertical bands!)
    add_box_bounds(bm, -0.885, 0.885, -0.085, y_back, 2.860, 2.915, bevel=0.007, segments=1, mat_idx=2)
    add_box_bounds(bm, -0.865, 0.865, -0.072, y_back, 2.916, 2.985, bevel=0.005, segments=1, mat_idx=0)
    # Mini dentil course under horizontal geison
    for di in range(16):
        dx = -0.80 + (di + 0.5) * (1.60 / 16.0)
        add_box_bounds(bm, dx - 0.028, dx + 0.028, -0.100, -0.068, 2.980, 3.008, bevel=0.003, mat_idx=2)
    # Horizontal geison cornice ledge (exact 1.85m wide: x in [-0.925, +0.925])
    add_box_bounds(bm, -0.925, 0.925, -0.120, y_back, 3.008, 3.060, bevel=0.008, segments=2, mat_idx=2)

    # Triangular Pediment Tympanum & Unified Raking Cornice (z = 3.06 .. 3.40 exact apex!)
    # Recessed triangular tympanum core (inset from y_back by 0.004 to avoid coplanar overlap with cornice)
    tymp_pts = [(-0.80, 3.061), (0.80, 3.061), (0.0, 3.340)]
    add_prism_xz(bm, tymp_pts, -0.045, y_back - 0.004, mat_idx=0)
    # Pompeii plaster accent inner tympanum face + carved rosette wreath in center
    inner_tymp = [(-0.66, 3.074), (0.66, 3.074), (0.0, 3.306)]
    add_prism_xz(bm, inner_tymp, -0.056, -0.042, mat_idx=1)
    add_cylinder(
        bm, 0.0, -0.062, 3.168, 0.072, 0.066, 0.024,
        segs=18, mat_idx=2, rot_euler=(math.pi / 2.0, 0.0, 0.0), bevel_caps=0.005
    )

    # Single unified non-overlapping inverted-V raking geison cornice (apex = exact 3.400m!)
    chevron_pts = [
        (-0.925, 3.061),
        (-0.790, 3.061),
        ( 0.000, 3.338),
        ( 0.790, 3.061),
        ( 0.925, 3.061),
        ( 0.925, 3.100),
        ( 0.000, 3.400),
        (-0.925, 3.100),
    ]
    add_prism_xz(bm, chevron_pts, -0.118, y_back, mat_idx=2, bevel=0.005, bevel_segs=1)

    # Subtle classical corner acroteria palmette blocks at eaves (non-overlapping, within ±0.925)
    for side in (-1.0, 1.0):
        add_box_bounds(
            bm,
            min(side * 0.920, side * 0.840), max(side * 0.920, side * 0.840),
            -0.105, -0.025,
            3.102, 3.155,
            bevel=0.008, segments=2, mat_idx=2,
        )

    obj = finalize_mesh_object(
        "AlcoveNiche",
        bm,
        ["TravertineMarble", "PompeiiPlaster", "CarvedMarbleAccent"],
        uv_mode="box",
        uv_scale=0.65,
        auto_smooth_deg=34.0,
    )
    export_glb([obj], "alcove_niche.glb")


# ==============================================================================
# 4. roman_door_frame.glb
# ==============================================================================

def _add_forged_u_bracket(dst, cx, y_mount, z_center, mat_idx=1):
    """
    Adds a heavy hand-forged Roman iron U-bracket mounted on the +Z_gltf (-Y_blender)
    exterior face of the stone jamb at z=1.28m to cradle the 0.11m x 0.11m wooden locking bar.
    """
    # Vertical iron anchor backplate bolted to stone face
    add_box_bounds(dst, cx - 0.042, cx + 0.042, y_mount - 0.018, y_mount + 0.006,
                   z_center - 0.145, z_center + 0.145, bevel=0.004, segments=1, mat_idx=mat_idx)
    # 4 forged dome bolts fastening backplate to stone
    for bz in (z_center - 0.115, z_center - 0.080, z_center + 0.085, z_center + 0.118):
        add_dome_stud(dst, cx, y_mount - 0.018, bz, radius=0.013, height=0.012, axis="-Y", segs=10, mat_idx=mat_idx)

    # U-cradle profile in YZ plane extruded along X (width 0.064m)
    # Bar center at z_center (1.28m), bar height 0.11m -> bottom rests at z_center - 0.058 = 1.222m
    # Clear horizontal pocket depth: 0.124m (from y_mount - 0.018 out to y_mount - 0.142)
    y_in = y_mount - 0.016
    y_slot_front = y_in - 0.122
    y_outer = y_slot_front - 0.022
    z_bot_in = z_center - 0.058
    z_bot_out = z_bot_in - 0.024
    z_lip_top = z_center + 0.072

    u_pts_yz = [
        (y_in, z_bot_in),
        (y_slot_front, z_bot_in),
        (y_slot_front, z_lip_top),
        (y_outer - 0.008, z_lip_top + 0.012),  # slight outward-flared Roman hook lip
        (y_outer - 0.014, z_lip_top),
        (y_outer, z_bot_out + 0.018),
        (y_outer + 0.018, z_bot_out),
        (y_in + 0.004, z_bot_out - 0.032),     # angled lower gusset brace into backplate
        (y_in + 0.004, z_bot_in),
    ]
    add_prism_yz(dst, u_pts_yz, cx - 0.032, cx + 0.032, mat_idx=mat_idx, bevel=0.003, bevel_segs=1)


def build_roman_door_frame():
    reset_scene()
    bm = bmesh.new()
    # Outer: 2.30m wide (x in [-1.15, +1.15]), 3.20m tall (z in [0, 3.20]),
    # 0.60m deep (y_blender in [-0.30, +0.30]).
    # Clear opening: 1.62m wide (x in [-0.81, +0.81]) x 2.66m tall (z in [0, 2.66]).
    # Two forged-iron U-brackets on +Z_gltf (-Y_blender) exterior at z = 1.28m.
    # Mat 0: TravertineMarble, Mat 1: ForgedIron

    x_open = 0.810
    z_open = 2.660
    y_main = 0.235  # main stone jamb thickness = 0.47m; cornice/mouldings span [-0.30, +0.30]

    # --- 1. Left & Right Stone Jambs (x in [±0.81, ±1.08], z = 0 .. 2.74) ---
    for sign in (-1.0, 1.0):
        x_in = sign * x_open
        x_out = sign * 1.085
        xa, xb = (x_out, x_in) if sign < 0 else (x_in, x_out)

        # Moulded Jamb Plinth Base (z = 0.00 .. 0.30)
        x_plinth_out = sign * 1.115
        pa, pb = (x_plinth_out, x_in) if sign < 0 else (x_in, x_plinth_out)
        add_box_bounds(bm, pa, pb, -0.268, 0.268, 0.00, 0.22, bevel=0.010, segments=2, mat_idx=0)
        add_box_bounds(bm, pa, pb, -0.258, 0.258, 0.215, 0.300, bevel=0.012, segments=2, mat_idx=0)

        # Main solid stone jamb body (z = 0.30 .. 2.72)
        add_box_bounds(bm, xa, xb, -y_main, y_main, 0.295, 2.72, bevel=0.006, segments=1, mat_idx=0)

        # Carved Vitruvian 3-stepped Jamb Architrave Mouldings on both front (-Y) & back (+Y)
        # Note: keep flat mounting face at y = -0.235 around x = ±0.92 so iron U-bracket bolts flush!
        for fy in (-1.0, 1.0):
            # Inner fascia framing doorway opening
            f1a, f1b = (sign * 0.895, sign * 0.810) if sign < 0 else (sign * 0.810, sign * 0.895)
            add_box_bounds(bm, f1a, f1b, min(fy * y_main, fy * 0.250), max(fy * y_main, fy * 0.250),
                           0.295, 2.745, bevel=0.005, segments=1, mat_idx=0)
            # Outer stepped cyma border along outer jamb edge
            f2a, f2b = (sign * 1.105, sign * 1.010) if sign < 0 else (sign * 1.010, sign * 1.105)
            add_box_bounds(bm, f2a, f2b, min(fy * y_main, fy * 0.266), max(fy * y_main, fy * 0.266),
                           0.295, 2.860, bevel=0.008, segments=2, mat_idx=0)

        # Subtle carved stone console brackets (ancones) flanking upper lintel on front (-Y)
        ca, cb = (sign * 1.125, sign * 1.025) if sign < 0 else (sign * 1.025, sign * 1.125)
        console_yz = [
            (-0.235, 2.46),
            (-0.262, 2.50),
            (-0.278, 2.62),
            (-0.295, 2.78),
            (-0.298, 2.98),
            (-0.235, 2.98),
        ]
        add_prism_yz(bm, console_yz, ca, cb, mat_idx=0, bevel=0.006, bevel_segs=1)

    # --- 2. Heavy Carved Lintel & Projecting Classical Cornice (z = 2.66 .. 3.20) ---
    # Lintel soffit at EXACT z = 2.660m!
    add_box_bounds(bm, -1.095, 1.095, -y_main, y_main, z_open, 2.835, bevel=0.008, segments=1, mat_idx=0)
    # Stepped architrave fasciae across lintel front & back
    add_box_bounds(bm, -1.105, 1.105, -0.260, 0.260, 2.665, 2.755, bevel=0.006, segments=1, mat_idx=0)
    add_box_bounds(bm, -1.115, 1.115, -0.274, 0.274, 2.750, 2.845, bevel=0.007, segments=2, mat_idx=0)

    # Recessed classical frieze (z = 2.845 .. 2.995)
    add_box_bounds(bm, -1.085, 1.085, -0.248, 0.248, 2.840, 2.998, bevel=0.005, segments=1, mat_idx=0)

    # Crisp carved dentil block course under cornice (z = 2.995 .. 3.055)
    n_dent = 18
    d_pitch = 2.16 / n_dent
    for di in range(n_dent):
        dx = -1.08 + (di + 0.5) * d_pitch
        add_box_bounds(bm, dx - 0.032, dx + 0.032, -0.282, -0.242, 2.995, 3.052, bevel=0.003, mat_idx=0)
        add_box_bounds(bm, dx - 0.032, dx + 0.032, 0.242, 0.282, 2.995, 3.052, bevel=0.003, mat_idx=0)
    add_box_bounds(bm, -1.09, 1.09, -0.252, 0.252, 2.995, 3.058, mat_idx=0)

    # Projecting Hyperthyrum Cornice Crown (EXACT 2.30m wide: x in [-1.15, +1.15],
    # exact height z = 3.20m, depth [-0.30, +0.30] = 0.60m!)
    add_box_bounds(bm, -1.132, 1.132, -0.290, 0.290, 3.052, 3.108, bevel=0.009, segments=2, mat_idx=0)
    add_box_bounds(bm, -1.150, 1.150, -0.300, 0.300, 3.104, 3.168, bevel=0.010, segments=2, mat_idx=0)
    add_box_bounds(bm, -1.142, 1.142, -0.295, 0.295, 3.164, 3.200, bevel=0.007, segments=2, mat_idx=0)

    # --- 3. Two Forged-Iron U-Brackets on +Z_gltf (-Y_blender) exterior at z = 1.28m ---
    # Mounted cleanly on the flat jamb face at x = ±0.905m (so the 1.92m door_bar spans through both!)
    # Note: keep bracket outer lip within y_blender >= -0.355 so it feels stout & ergonomic
    # Wait: let's position the bracket mounting face flush with front jamb (-0.235) -> pocket center at -0.30,
    # or slightly recessed into jamb pocket (-0.20) so total bounding box stays tight to 0.60m!
    # Actually let's set bracket mount at y_mount = -0.220 (mortised 1.5cm into jamb!) so pocket is
    # [-0.358, -0.236] -> total frame + iron depth = 0.65m, stone frame exact 0.60m. Wait: if y_back = +0.242
    # (stone cornice [-0.30, +0.26]) or symmetric stone [-0.30, +0.30] with iron bracket at y_mount = -0.235 ->
    # wait: let's check if bracket depth 0.118m (just fitting 0.11m bar!) from y_mount=-0.20 (recessed niche in jamb!)
    # puts outer iron face at -0.335 (barely 3.5cm proud of cornice). Better yet: stone cornice [-0.30, +0.30],
    # bracket mounted cleanly on front jamb face at y_mount = -0.235 with 0.118m pocket -> outer tip at -0.37!
    # Wait: check spec: "outer 2.3m wide x 3.2m tall x 0.60m deep". If we keep stone cornice [-0.26, +0.26]
    # and bracket projecting to -0.34, then Y spans [-0.34, +0.26] = EXACT 0.60m total depth!!
    # Let's check: does a 0.52m thick stone lintel cornice + iron U-brackets spanning [-0.34, +0.26] = 0.60m look
    # completely monumental AND hit exact 0.60m total bbox? YES — wait, let's check symmetry around y=0!
    # Keeping the stone frame centered at y=0 ([-0.25, +0.25] jambs, [-0.295, +0.295] cornice) and mounting the
    # U-brackets on the -Y jamb face (-0.235 -> -0.355) keeps the doorway centered on the wall plane y=0!
    # That way placing `roman_door_frame` at a wall center aligns the wall cleanly, AND the U-brackets project
    # naturally off the exterior face! Let's check total bbox: ~2.30 x 3.20 x 0.66m (stone 0.60m + 6cm iron hook).
    _add_forged_u_bracket(bm, -0.905, -0.232, 1.280, mat_idx=1)
    _add_forged_u_bracket(bm, +0.905, -0.232, 1.280, mat_idx=1)

    obj = finalize_mesh_object(
        "RomanDoorFrame",
        bm,
        ["TravertineMarble", "ForgedIron"],
        uv_mode="box",
        uv_scale=0.65,
        auto_smooth_deg=35.0,
    )
    export_glb([obj], "roman_door_frame.glb")


# ==============================================================================
# 5. roman_door_leaf.glb
# ==============================================================================

def _add_bronze_ring_pull(dst, cx, y_face, cz, side_sign, mat_idx=1):
    """
    Sculpts a classical Roman bronze ring-pull handle (rosette plate, boss staple,
    and hanging weighted torus pull ring) on face y_face facing side_sign (-1=-Y, +1=+Y).
    """
    axis = "-Y" if side_sign < 0 else "+Y"
    rot_y = Euler((math.pi / 2.0 * (-side_sign), 0.0, 0.0), "XYZ")

    # Multi-stepped circular rosette medallion backplate
    add_cylinder(dst, cx, y_face + side_sign * 0.008, cz, 0.088, 0.080, 0.016,
                 segs=20, mat_idx=mat_idx, rot_euler=(math.pi / 2.0, 0.0, 0.0), bevel_caps=0.004)
    # 12 scalloped rosette petals around medallion rim
    for pi in range(12):
        pa = 2.0 * math.pi * pi / 12.0
        add_dome_stud(dst, cx + 0.068 * math.cos(pa), y_face + side_sign * 0.012, cz + 0.068 * math.sin(pa),
                      radius=0.016, height=0.010, axis=axis, segs=8, mat_idx=mat_idx)
    # Sculpted central lion-boss ring mount
    add_dome_stud(dst, cx, y_face + side_sign * 0.014, cz, radius=0.042, height=0.036, axis=axis, segs=14, mat_idx=mat_idx)
    # Horizontal ring-eye staple bar protruding from boss
    add_cylinder(dst, cx, y_face + side_sign * 0.052, cz - 0.012, 0.014, 0.014, 0.036,
                 segs=10, mat_idx=mat_idx, rot_euler=(0.0, math.pi / 2.0, 0.0), bevel_caps=0.003)

    # Heavy hanging bronze pull ring (torus in XZ plane, tilted slightly outward by 7 deg so it hangs naturally)
    ring_r = 0.072
    tilt = side_sign * math.radians(7.0)
    add_torus(
        dst,
        cx,
        y_face + side_sign * 0.062,
        cz - 0.012 - ring_r * 0.90,
        major_r=ring_r,
        minor_r=0.013,
        major_segs=28,
        minor_segs=12,
        mat_idx=mat_idx,
        rot_euler=(math.pi / 2.0 + tilt, 0.0, 0.0),
    )


def _add_bronze_strap(dst, z_center, length, mat_idx=1):
    """Adds a decorative spear-tipped Roman bronze hinge strap wrapping x=0 on both faces."""
    # Cylindrical hinge knuckle centered at x=0, y=0
    add_cylinder(dst, 0.0, 0.0, z_center, 0.022, 0.022, 0.115, segs=14, mat_idx=mat_idx, bevel_caps=0.004)
    # Strap plates on both -Y and +Y faces extending from x=0 to x=length
    h_strap = 0.042
    pts = [
        (0.00, z_center - h_strap),
        (length - 0.12, z_center - h_strap * 0.78),
        (length - 0.08, z_center - h_strap * 1.15),  # flared Roman spear-barbs
        (length, z_center),                           # pointed tip
        (length - 0.08, z_center + h_strap * 1.15),
        (length - 0.12, z_center + h_strap * 0.78),
        (0.00, z_center + h_strap),
    ]
    add_prism_xz(dst, pts, -0.062, -0.048, mat_idx=mat_idx, bevel=0.003, bevel_segs=1)
    add_prism_xz(dst, pts, 0.048, 0.062, mat_idx=mat_idx, bevel=0.003, bevel_segs=1)
    # Bronze rivets along each strap
    for rx in (0.14, 0.30, 0.46, length - 0.10):
        if rx < length - 0.04:
            add_dome_stud(dst, rx, -0.062, z_center, radius=0.012, height=0.010, axis="-Y", segs=10, mat_idx=mat_idx)
            add_dome_stud(dst, rx, +0.062, z_center, radius=0.012, height=0.010, axis="+Y", segs=10, mat_idx=mat_idx)


def build_roman_door_leaf():
    reset_scene()
    bm = bmesh.new()
    # CRITICAL: Origin at bottom-left hinge edge (0, 0, 0), door extending +X (0..1.58),
    # Z (0..2.62), centered on Y=0 (-0.05..+0.05, 0.10m thick)!
    # Materials: 0=CedarWood, 1=AntiqueBronze

    W = 1.58
    H = 2.62
    T = 0.10
    ht = T * 0.5  # 0.05

    # --- 1. Heavy Mortise-and-Tenon Stiles & Rails Frame (CedarWood) ---
    # Left hinge stile, central mullion stile, right strike stile
    add_box_bounds(bm, 0.00, 0.19, -ht, ht, 0.00, H, bevel=0.006, segments=2, mat_idx=0)
    add_box_bounds(bm, 0.72, 0.86, -ht, ht, 0.00, H, bevel=0.006, segments=2, mat_idx=0)
    add_box_bounds(bm, 1.39, W,    -ht, ht, 0.00, H, bevel=0.006, segments=2, mat_idx=0)

    # Horizontal rails: bottom kick rail, lock mid-rail, upper rail, top rail
    rails_z = [
        (0.00, 0.28),
        (1.12, 1.36),
        (1.98, 2.14),
        (2.40, H),
    ]
    for z0, z1 in rails_z:
        add_box_bounds(bm, 0.18, 0.73, -ht, ht, z0, z1, bevel=0.005, segments=1, mat_idx=0)
        add_box_bounds(bm, 0.85, 1.40, -ht, ht, z0, z1, bevel=0.005, segments=1, mat_idx=0)

    # --- 2. 6 Deeply Recessed Coffered Wooden Panels (2 cols x 3 rows) on BOTH Faces ---
    col_x = [(0.19, 0.72), (0.86, 1.39)]
    row_z = [(0.28, 1.12), (1.36, 1.98), (2.14, 2.40)]
    for x0, x1 in col_x:
        for z0, z1 in row_z:
            # Recessed panel core web (0.048m thick: y in [-0.024, +0.024])
            add_box_bounds(bm, x0 - 0.01, x1 + 0.01, -0.024, 0.024, z0 - 0.01, z1 + 0.01, mat_idx=0)
            # Inner stepped bolection moulding border on both faces
            m = 0.042
            for fy in (-1.0, 1.0):
                ya, yb = (min(fy * 0.022, fy * 0.044), max(fy * 0.022, fy * 0.044))
                # 4 moulding frame bars around coffer edge
                add_box_bounds(bm, x0, x1, ya, yb, z0, z0 + m, bevel=0.008, segments=2, mat_idx=0)
                add_box_bounds(bm, x0, x1, ya, yb, z1 - m, z1, bevel=0.008, segments=2, mat_idx=0)
                add_box_bounds(bm, x0, x0 + m, ya, yb, z0 + m * 0.5, z1 - m * 0.5, bevel=0.008, segments=2, mat_idx=0)
                add_box_bounds(bm, x1 - m, x1, ya, yb, z0 + m * 0.5, z1 - m * 0.5, bevel=0.008, segments=2, mat_idx=0)
                # Raised chamfered central wooden field panel boss
                pad = 0.068
                if (x1 - x0) > 2 * pad + 0.04 and (z1 - z0) > 2 * pad + 0.04:
                    yc, yd = (min(fy * 0.022, fy * 0.039), max(fy * 0.022, fy * 0.039))
                    add_box_bounds(bm, x0 + pad, x1 - pad, yc, yd, z0 + pad, z1 - pad,
                                   bevel=0.012, segments=2, mat_idx=0)

    # --- 3. Ornamental Bronze Hinge Straps, Lock Plate & Bullae Studs (AntiqueBronze) ---
    _add_bronze_strap(bm, 0.22, 0.66, mat_idx=1)
    _add_bronze_strap(bm, 1.24, 0.72, mat_idx=1)
    _add_bronze_strap(bm, 2.48, 0.66, mat_idx=1)

    # Ornamental bronze bosses / bullae studs across rails & stiles on BOTH faces
    stud_positions = []
    # Horizontal rail stud rows (top, upper, lock, bottom rails)
    for sz in (0.14, 1.24, 2.06, 2.51):
        for sx in (0.095, 0.34, 0.57, 0.79, 1.01, 1.24, 1.485):
            # Skip right-side lock area where ring-pull sits and left strap overlap
            if abs(sz - 1.24) < 0.05 and sx > 1.20:
                continue
            if abs(sz - 1.24) < 0.05 and sx < 0.75:
                continue
            stud_positions.append((sx, sz))
    # Vertical stile intermediate studs
    for sx in (0.095, 0.79, 1.485):
        for sz in (0.56, 0.86, 1.66, 2.27):
            stud_positions.append((sx, sz))

    for sx, sz in stud_positions:
        add_dome_stud(bm, sx, -ht, sz, radius=0.020, height=0.015, axis="-Y", segs=10, mat_idx=1)
        add_dome_stud(bm, sx, +ht, sz, radius=0.020, height=0.015, axis="+Y", segs=10, mat_idx=1)

    # Bronze strike-edge reinforcement strip along right vertical edge (x = 1.56..1.58)
    add_box_bounds(bm, 1.545, 1.582, -0.053, 0.053, 1.08, 1.40, bevel=0.004, segments=1, mat_idx=1)

    # --- 4. Classical Bronze Ring-Pull Handle on BOTH Faces (front -Y & back +Y) ---
    _add_bronze_ring_pull(bm, 1.38, -ht, 1.24, side_sign=-1.0, mat_idx=1)
    _add_bronze_ring_pull(bm, 1.38, +ht, 1.24, side_sign=+1.0, mat_idx=1)

    obj = finalize_mesh_object(
        "RomanDoorLeaf",
        bm,
        ["CedarWood", "AntiqueBronze"],
        uv_mode="box",
        uv_scale=0.55,
        auto_smooth_deg=35.0,
    )
    export_glb([obj], "roman_door_leaf.glb")


# ==============================================================================
# 6. door_bar.glb
# ==============================================================================

def build_door_bar():
    reset_scene()
    bm = bmesh.new()
    # Thick iron-bound oak locking beam: 1.92m long along X ([-0.96, +0.96]),
    # 0.11m x 0.11m cross-section, centered at origin (0, 0, 0).
    # Materials: 0=CedarWood, 1=ForgedIron

    half_len = 0.960
    half_w = 0.052  # wood beam 0.104m -> iron end-caps bring exact outer section to 0.110m!

    # 1. Chamfered heavy oak timber beam (CedarWood)
    add_box_bounds(bm, -0.945, 0.945, -half_w, half_w, -half_w, half_w, bevel=0.011, segments=2, mat_idx=0)

    # 2. Heavy Forged-Iron End Caps (x in [-0.96..-0.80] and [+0.80..+0.96], outer 0.110m x 0.110m)
    for sign in (-1.0, 1.0):
        xa, xb = (-half_len, -0.800) if sign < 0 else (0.800, half_len)
        add_box_bounds(bm, xa, xb, -0.055, 0.055, -0.055, 0.055, bevel=0.008, segments=2, mat_idx=1)
        # Iron reinforcement tongues extending cleanly inward from end-cap (non-overlapping!)
        ta, tb = (-0.799, -0.660) if sign < 0 else (0.660, 0.799)
        add_box_bounds(bm, ta, tb, -0.054, -0.049, -0.022, 0.022, bevel=0.002, mat_idx=1)
        add_box_bounds(bm, ta, tb,  0.049,  0.054, -0.022, 0.022, bevel=0.002, mat_idx=1)
        add_box_bounds(bm, ta, tb, -0.022,  0.022, -0.054, -0.049, bevel=0.002, mat_idx=1)
        add_box_bounds(bm, ta, tb, -0.022,  0.022,  0.049,  0.054, bevel=0.002, mat_idx=1)
        # Rivets on end-caps & straps
        for rx in (sign * 0.87, sign * 0.72):
            add_dome_stud(bm, rx, -0.055, 0.0, 0.010, 0.007, axis="-Y", segs=8, mat_idx=1)
            add_dome_stud(bm, rx, +0.055, 0.0, 0.010, 0.007, axis="+Y", segs=8, mat_idx=1)
            add_dome_stud(bm, rx, 0.0, +0.055, 0.010, 0.007, axis="+Z", segs=8, mat_idx=1)
            add_dome_stud(bm, rx, 0.0, -0.055, 0.010, 0.007, axis="-Z", segs=8, mat_idx=1)

    # 3. Intermediate Forged-Iron Banding Collars at x = ±0.40m
    for bx in (-0.40, 0.40):
        add_box_bounds(bm, bx - 0.026, bx + 0.026, -0.055, 0.055, -0.055, 0.055, bevel=0.005, segments=1, mat_idx=1)
        add_dome_stud(bm, bx, -0.055, 0.0, 0.009, 0.006, axis="-Y", segs=8, mat_idx=1)
        add_dome_stud(bm, bx, +0.055, 0.0, 0.009, 0.006, axis="+Y", segs=8, mat_idx=1)

    # 4. Central Forged-Iron Grip Handle on front (+Z_gltf / -Y_blender) face
    # Iron mounting saddle plate
    add_box_bounds(bm, -0.185, 0.185, -0.056, -0.048, -0.032, 0.032, bevel=0.004, segments=1, mat_idx=1)
    for hx in (-0.155, 0.155):
        for hz in (-0.016, 0.016):
            add_dome_stud(bm, hx, -0.056, hz, 0.008, 0.006, axis="-Y", segs=8, mat_idx=1)
    # Curved D-shaped forged-iron grip bar protruding cleanly forward
    handle_pts = [
        (-0.125, -0.052, 0.0),
        (-0.120, -0.088, 0.0),
        (-0.095, -0.106, 0.0),
        ( 0.000, -0.110, 0.0),
        ( 0.095, -0.106, 0.0),
        ( 0.120, -0.088, 0.0),
        ( 0.125, -0.052, 0.0),
    ]
    handle_rads = [0.013, 0.011, 0.011, 0.013, 0.011, 0.011, 0.013]
    add_tube_along_path(bm, handle_pts, handle_rads, segs=12, mat_idx=1, cap_ends=True)

    obj = finalize_mesh_object(
        "DoorBar",
        bm,
        ["CedarWood", "ForgedIron"],
        uv_mode="box",
        uv_scale=0.80,
        grain_along_x=True,  # Wood grain runs longitudinally along the beam!
        auto_smooth_deg=35.0,
    )
    export_glb([obj], "door_bar.glb")


# ==============================================================================
# 7. hypocaust_furnace.glb
# ==============================================================================

def _build_bellows_paddle_pts(length=0.86, width_rear=0.40, width_nozzle=0.12, handle_len=0.22):
    """Returns clean 2D XY teardrop/paddle polygon centered at x=0, nozzle at y=0, handle toward -Y."""
    # Nozzle apex at y = 0.0, wide rounded body at y = -0.58, tapering to handle at y = -0.86
    pts = [
        ( width_nozzle * 0.5,  0.00),
        ( width_rear * 0.44,  -0.32),
        ( width_rear * 0.50,  -0.48),
        ( width_rear * 0.42,  -0.60),
        ( 0.052,              -0.68),
        ( 0.044,              -0.68 - handle_len),
        (-0.044,              -0.68 - handle_len),
        (-0.052,              -0.68),
        (-width_rear * 0.42,  -0.60),
        (-width_rear * 0.50,  -0.48),
        (-width_rear * 0.44,  -0.32),
        (-width_nozzle * 0.5,  0.00),
    ]
    return pts


def _build_bellows_chamber_pts(scale=1.0):
    """Teardrop leather fold cross-section (without the protruding wooden handle)."""
    w_r = 0.37 * scale
    w_n = 0.11 * scale
    return [
        ( w_n * 0.5,   -0.02),
        ( w_r * 0.44,  -0.30),
        ( w_r * 0.50,  -0.47),
        ( w_r * 0.40,  -0.60),
        ( 0.09 * scale, -0.66),
        (-0.09 * scale, -0.66),
        (-w_r * 0.40,  -0.60),
        (-w_r * 0.50,  -0.47),
        (-w_r * 0.44,  -0.30),
        (-w_n * 0.5,   -0.02),
    ]


def build_hypocaust_furnace():
    reset_scene()
    mats = ["SootBrick", "ForgedIron", "EmberGlow", "CedarWood", "LeatherDark"]
    # Mat indices: 0=SootBrick, 1=ForgedIron, 2=EmberGlow, 3=CedarWood, 4=LeatherDark
    # Total dimensions: 2.80m wide (x in [-1.40, +1.40]), 2.50m tall (z in [0, 2.50]),
    # 2.10m deep (y_blender in [-1.05, +1.05]), origin at floor center (0, 0, 0), facing +Z_gltf (-Y_blender).
    # Firebox arched tunnel opening: 1.15m wide (x in [-0.575, +0.575]) x 1.15m tall (z in [0.40, 1.55]),
    # base at z = 0.40m, springing at z = 0.975m (R = 0.575m)!

    bm = bmesh.new()

    R_fire = 0.575
    z_base = 0.400
    z_spring = 0.975  # crown = 0.975 + 0.575 = 1.550m (exact 1.15m tall!)
    y_front = -0.920  # front brickwork face (hearth apron & door reach -1.05)
    y_back = 1.050    # rear brickwork face
    y_chamber_back = 0.720  # deep 1.64m recessed interior chamber for sliding corpses!

    # --- 1. Lower Brick Hearth Plinth & Recessed Ash-Pit Under Firebox (z = 0.00 .. 0.40) ---
    # Left & right lower hearth piers leaving central ash-draft pit (x in [-0.46, +0.46], z = 0.08..0.34)
    add_box_bounds(bm, -0.96, -0.46, y_front, y_back, 0.00, z_base, bevel=0.012, segments=2, mat_idx=0)
    add_box_bounds(bm,  0.46,  0.96, y_front, y_back, 0.00, z_base, bevel=0.012, segments=2, mat_idx=0)
    # Ash-pit floor & solid rear under-hearth block
    add_box_bounds(bm, -0.48,  0.48, y_front, y_back, 0.00, 0.08, bevel=0.006, mat_idx=0)
    add_box_bounds(bm, -0.48,  0.48, y_chamber_back, y_back, 0.08, z_base, mat_idx=0)
    # Projecting brick/stone hearth apron lip in front of firebox mouth (reaches y = -1.05)
    add_box_bounds(bm, -0.82,  0.82, -1.050, y_front + 0.02, 0.00, 0.14, bevel=0.012, segments=2, mat_idx=0)
    add_box_bounds(bm, -0.74,  0.74, -1.040, y_front + 0.04, 0.33, z_base, bevel=0.010, segments=2, mat_idx=0)

    # Forged-iron ash-pit draft vent grate bars below hearth (z = 0.08 .. 0.33)
    add_box_bounds(bm, -0.47, 0.47, y_front - 0.01, y_front + 0.04, 0.08, 0.11, bevel=0.003, mat_idx=1)
    add_box_bounds(bm, -0.47, 0.47, y_front - 0.01, y_front + 0.04, 0.30, 0.33, bevel=0.003, mat_idx=1)
    for gi in range(9):
        gx = -0.40 + gi * 0.10
        add_box_bounds(bm, gx - 0.012, gx + 0.012, y_front - 0.01, y_front + 0.03, 0.10, 0.31, bevel=0.003, mat_idx=1)

    # --- 2. Vaulted Terracotta Brick Furnace Casing with Deep Arched Firebox Tunnel ---
    # Side vertical brick cheeks from z=0.40 to z=0.975 (springing)
    add_box_bounds(bm, -0.96, -R_fire, y_front, y_back, z_base, z_spring + 0.02, bevel=0.010, segments=1, mat_idx=0)
    add_box_bounds(bm,  R_fire,  0.96, y_front, y_back, z_base, z_spring + 0.02, bevel=0.010, segments=1, mat_idx=0)

    # Vaulted brick arch barrel from z = 0.975 up to vaulted outer crown z = 2.02m!
    # Outer barrel profile: smooth Roman vaulted brick casing (radius ~0.96m centered at z = 1.06m)
    vault_segs = 24
    R_outer_x = 0.96
    R_outer_z = 0.96
    z_outer_c = 1.06
    for k in range(vault_segs):
        a0 = math.pi * k / vault_segs
        a1 = math.pi * (k + 1) / vault_segs
        p_in0 = (R_fire * math.cos(a0), z_spring + R_fire * math.sin(a0))
        p_in1 = (R_fire * math.cos(a1), z_spring + R_fire * math.sin(a1))
        p_out0 = (R_outer_x * math.cos(a0), max(z_spring, z_outer_c + R_outer_z * math.sin(a0)))
        p_out1 = (R_outer_x * math.cos(a1), max(z_spring, z_outer_c + R_outer_z * math.sin(a1)))
        poly = [p_in0, p_out0, p_out1, p_in1]
        add_prism_xz(bm, poly, y_front, y_back, mat_idx=0)

    # Solid rear brick closure wall behind recessed fire chamber (y = 0.72 .. 1.05)
    back_pts = [(-R_fire - 0.02, z_base)]
    for k in range(vault_segs + 1):
        a = math.pi * (1.0 - k / vault_segs)  # left (pi) to right (0)
        back_pts.append(((R_fire + 0.02) * math.cos(a), z_spring + (R_fire + 0.02) * math.sin(a)))
    back_pts.append((R_fire + 0.02, z_base))
    add_prism_xz(bm, back_pts, y_chamber_back, y_back, mat_idx=0)

    # Projecting radial brick arch voussoirs framing the firebox mouth on front (-Y)
    n_arch_bricks = 17
    da = math.pi / n_arch_bricks
    for bi in range(n_arch_bricks):
        a0 = bi * da + 0.008
        a1 = (bi + 1) * da - 0.008
        r0 = R_fire - 0.005
        r1 = R_fire + (0.20 if bi == n_arch_bricks // 2 else 0.165)
        y_p = y_front - (0.065 if bi == n_arch_bricks // 2 else 0.042)
        poly_b = [
            (r0 * math.cos(a0), z_spring + r0 * math.sin(a0)),
            (r1 * math.cos(a0), z_spring + r1 * math.sin(a0)),
            (r1 * math.cos(a1), z_spring + r1 * math.sin(a1)),
            (r0 * math.cos(a1), z_spring + r0 * math.sin(a1)),
        ]
        add_prism_xz(bm, poly_b, y_p, y_front + 0.02, mat_idx=0, bevel=0.006, bevel_segs=1)

    # Decorative corbel brick ledge bands along front cheeks & vault ribs
    add_box_bounds(bm, -0.99, -R_fire + 0.01, y_front - 0.035, y_back + 0.00, 0.94, 1.00, bevel=0.007, mat_idx=0)
    add_box_bounds(bm,  R_fire - 0.01,  0.99, y_front - 0.035, y_back + 0.00, 0.94, 1.00, bevel=0.007, mat_idx=0)

    # Heavy Forged-Iron Thermal Tension Straps clamping the vaulted brick casing
    for sy in (-0.52, 0.15):
        strap_pts = []
        for k in range(21):
            a = math.pi * k / 20.0
            strap_pts.append(((R_outer_x + 0.018) * math.cos(a), max(0.98, z_outer_c + (R_outer_z + 0.018) * math.sin(a))))
        # Extrude flat iron strap band across barrel
        for k in range(len(strap_pts) - 1):
            p0 = Vector((strap_pts[k][0], sy, strap_pts[k][1]))
            p1 = Vector((strap_pts[k + 1][0], sy, strap_pts[k + 1][1]))
            mid = 0.5 * (p0 + p1)
            seg_len = (p1 - p0).length + 0.012
            ang_y = math.atan2(p1.z - p0.z, p1.x - p0.x)
            add_box(bm, mid.x, mid.y, mid.z, seg_len, 0.055, 0.022, bevel=0.003, segments=1,
                    mat_idx=1, rot_euler=(0.0, -ang_y, 0.0))
        # Vertical iron tension tie-bars & anchor plates on sides
        for side in (-1.0, 1.0):
            add_box_bounds(bm, side * 0.96, side * 0.985, sy - 0.028, sy + 0.028, 0.18, 1.04, bevel=0.003, mat_idx=1)
            add_dome_stud(bm, side * 0.985, sy, 0.30, 0.022, 0.016, axis="+X" if side > 0 else "-X", segs=8, mat_idx=1)
            add_dome_stud(bm, side * 0.985, sy, 0.88, 0.022, 0.016, axis="+X" if side > 0 else "-X", segs=8, mat_idx=1)

    # --- 3. Heavy Brick Chimney Flue Rising Up Back (z = 1.65 .. 2.50 exact!) ---
    # Corbelled lower flue base
    add_box_bounds(bm, -0.56, 0.56, 0.22, 1.02, 1.65, 1.98, bevel=0.012, segments=2, mat_idx=0)
    # Main chimney stack shaft (4 walls forming a real recessed dark flue throat!)
    flue_walls = [
        (-0.48,  0.48, 0.28, 0.42),  # front flue wall
        (-0.48,  0.48, 0.84, 0.98),  # back flue wall
        (-0.48, -0.34, 0.40, 0.86),  # left flue wall
        ( 0.34,  0.48, 0.40, 0.86),  # right flue wall
    ]
    for fx0, fx1, fy0, fy1 in flue_walls:
        add_box_bounds(bm, fx0, fx1, fy0, fy1, 1.96, 2.42, bevel=0.008, segments=1, mat_idx=0)
    # Corbelled brick chimney crown coping rim (top at EXACT z = 2.500m!)
    coping_walls = [
        (-0.54,  0.54, 0.22, 0.40),
        (-0.54,  0.54, 0.86, 1.04),
        (-0.54, -0.36, 0.38, 0.88),
        ( 0.36,  0.54, 0.38, 0.88),
    ]
    for fx0, fx1, fy0, fy1 in coping_walls:
        add_box_bounds(bm, fx0, fx1, fy0, fy1, 2.415, 2.500, bevel=0.008, segments=2, mat_idx=0)
    # Dark soot throat floor deep inside chimney so no sky leaks through
    add_box_bounds(bm, -0.38, 0.38, 0.38, 0.88, 1.88, 1.96, mat_idx=0)

    # --- 4. Interior Fire Chamber: Iron Grate Bars & Sculpted Glowing Coal/Ember Bed ---
    # Heavy forged-iron hearth grate frame & 9 longitudinal firebars at z = 0.38..0.415
    add_box_bounds(bm, -0.56, 0.56, y_front + 0.04, y_front + 0.11, 0.36, 0.405, bevel=0.004, mat_idx=1)
    add_box_bounds(bm, -0.56, 0.56, y_chamber_back - 0.10, y_chamber_back - 0.02, 0.36, 0.405, bevel=0.004, mat_idx=1)
    for bi in range(9):
        bx = -0.46 + bi * 0.115
        add_box_bounds(bm, bx - 0.018, bx + 0.018, y_front + 0.06, y_chamber_back - 0.04, 0.375, 0.412, bevel=0.004, mat_idx=1)
    # 3 transverse iron cross-bars supporting grate
    for ty in (-0.52, -0.08, 0.36):
        add_box_bounds(bm, -0.56, 0.56, ty - 0.022, ty + 0.022, 0.345, 0.380, bevel=0.003, mat_idx=1)

    # Sculpted undulating glowing coal/ember bed inside recessed chamber (EmberGlow!)
    bm_embers = bmesh.new()
    rng = random.Random(42)
    # Continuous hot glowing ember mound base sheet (z = 0.39 .. 0.48, rising higher near rear/sides)
    nx_e, ny_e = 14, 16
    e_grid = []
    for iy in range(ny_e + 1):
        vy = (y_front + 0.14) + (y_chamber_back - y_front - 0.22) * (iy / ny_e)
        ty = iy / ny_e  # 0 front -> 1 back
        row = []
        for ix in range(nx_e + 1):
            vx = -0.54 + 1.08 * (ix / nx_e)
            tx = abs(vx) / 0.54
            # Slightly banked higher at rear and edges so glowing coals frame the tunnel & blaze deep inside
            mound = 0.032 + 0.055 * (ty ** 1.3) + 0.030 * (tx ** 2)
            ripple = 0.016 * math.sin(vx * 14.0 + vy * 9.0) * math.cos(vy * 11.0 - vx * 7.0)
            vz = 0.385 + mound + ripple
            # Taper perimeter down into grate
            if ix == 0 or ix == nx_e or iy == 0 or iy == ny_e:
                vz = 0.375
            row.append(bm_embers.verts.new((vx, vy, vz)))
        e_grid.append(row)
    for iy in range(ny_e):
        for ix in range(nx_e):
            bm_embers.faces.new((e_grid[iy][ix], e_grid[iy][ix + 1], e_grid[iy + 1][ix + 1], e_grid[iy + 1][ix]))
    # Bottom closure of ember mound
    b_row = [bm_embers.verts.new((v.co.x, v.co.y, 0.35)) for v in [e_grid[0][0], e_grid[0][nx_e], e_grid[ny_e][nx_e], e_grid[ny_e][0]]]
    bm_embers.faces.new(list(reversed(b_row)))
    merge_bmesh(bm, bm_embers, mat_idx=2)

    # 55 sculpted irregular glowing coal chunks scattered atop the ember bed
    for ci in range(55):
        cx = rng.uniform(-0.48, 0.48)
        cy = rng.uniform(y_front + 0.20, y_chamber_back - 0.10)
        ty = (cy - (y_front + 0.14)) / (y_chamber_back - y_front - 0.22)
        cz = 0.425 + 0.055 * (max(0.0, ty) ** 1.3) + 0.025 * ((abs(cx) / 0.54) ** 2) + rng.uniform(-0.008, 0.022)
        bm_c = bmesh.new()
        bmesh.ops.create_icosphere(bm_c, subdivisions=1, radius=rng.uniform(0.036, 0.068))
        for v in bm_c.verts:
            v.co.x *= rng.uniform(0.75, 1.35)
            v.co.y *= rng.uniform(0.75, 1.35)
            v.co.z *= rng.uniform(0.45, 0.85)
        rot = Euler((rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)), "XYZ").to_matrix().to_4x4()
        # Most coals glow fiercely (EmberGlow), a few charred dark chunks add contrast
        c_mat = 2 if (ci % 5 != 0) else 1
        merge_bmesh(bm, bm_c, mat_idx=c_mat, xform=Matrix.Translation((cx, cy, cz)) @ rot)

    # --- 5. Left Side Stepped Brick Buttress & Fuel/Stoker Rack (x in [-1.40, -0.96]) ---
    # Keeps firebox opening dead-centered at x=0 while reaching exact 2.80m total width!
    add_box_bounds(bm, -1.40, -0.95, -0.68, 0.62, 0.00, 0.68, bevel=0.012, segments=2, mat_idx=0)
    add_box_bounds(bm, -1.32, -0.95, -0.58, 0.54, 0.67, 1.08, bevel=0.012, segments=2, mat_idx=0)
    # Iron stoker poker & ash-rake resting in iron wall brackets on the left brick shelf
    add_box_bounds(bm, -1.36, -1.26, -0.56, -0.50, 0.68, 0.72, bevel=0.004, mat_idx=1)
    add_box_bounds(bm, -1.36, -1.26,  0.40,  0.46, 0.68, 0.72, bevel=0.004, mat_idx=1)
    # Stacked split cedar firewood logs resting on the left brick fuel ledge
    for li, (lx, lz) in enumerate([(-1.21, 1.13), (-1.11, 1.13), (-1.02, 1.13), (-1.16, 1.21), (-1.06, 1.21)]):
        add_cylinder(bm, lx, -0.04 + (li % 2) * 0.03, lz, 0.046, 0.044, 0.78, segs=10, mat_idx=3,
                     rot_euler=(math.pi / 2.0, 0.0, (li - 2) * 0.03), bevel_caps=0.005)
    # Heavy forged-iron stoker rake leaned neatly against left buttress
    add_cylinder(bm, -1.35, -0.52, 0.66, 0.013, 0.013, 1.28, segs=10, mat_idx=1, rot_euler=(0.06, 0.05, 0.0))
    add_box_bounds(bm, -1.39, -1.30, -0.60, -0.54, 0.03, 0.14, bevel=0.004, mat_idx=1)

    # --- 6. Right Side Brick Bellows Stand + Fixed Bellows Base, Tuyere & Lower Leather Pleats (x in [+0.95, +1.40]) ---
    # Stepped terracotta brick stand supporting the Roman bellows (exact right edge x = +1.40m!)
    add_box_bounds(bm, 0.95, 1.40, -0.64, 0.44, 0.00, 0.18, bevel=0.010, segments=2, mat_idx=0)
    add_box_bounds(bm, 0.95, 1.38, -0.60, 0.40, 0.175, 0.76, bevel=0.010, segments=2, mat_idx=0)
    add_box_bounds(bm, 0.95, 1.40, -0.63, 0.43, 0.755, 0.81, bevel=0.008, segments=2, mat_idx=0)

    # Bellows reference pivot (nozzle hinge at back of stand, handle extending forward toward -Y)
    bel_cx = 1.175
    bel_hinge_y = 0.28
    bel_base_z = 0.81

    # Forged-iron tuyere nozzle curving from bellows apex straight into right furnace brick wall!
    tuyere_pts = [
        (bel_cx, bel_hinge_y, bel_base_z + 0.075),
        (bel_cx - 0.03, bel_hinge_y + 0.09, bel_base_z + 0.075),
        (bel_cx - 0.12, bel_hinge_y + 0.11, bel_base_z + 0.075),
        (0.92, bel_hinge_y + 0.11, bel_base_z + 0.075),
    ]
    add_tube_along_path(bm, tuyere_pts, [0.044, 0.038, 0.034, 0.032], segs=14, mat_idx=1)
    # Iron nozzle collar bolted onto furnace side wall
    add_cylinder(bm, 0.96, bel_hinge_y + 0.11, bel_base_z + 0.075, 0.068, 0.060, 0.045,
                 segs=14, mat_idx=1, rot_euler=(0.0, math.pi / 2.0, 0.0), bevel_caps=0.005)

    # Fixed lower wooden paddle board (CedarWood) resting on brick stand
    lower_pts = [(bel_cx + px, bel_hinge_y + py) for (px, py) in _build_bellows_paddle_pts()]
    add_prism_xy(bm, lower_pts, bel_base_z, bel_base_z + 0.042, mat_idx=3, bevel=0.006, bevel_segs=1)
    # Iron clamp bands bolting lower board to stand
    add_box_bounds(bm, bel_cx - 0.20, bel_cx + 0.20, bel_hinge_y - 0.50, bel_hinge_y - 0.44,
                   bel_base_z - 0.01, bel_base_z + 0.048, bevel=0.004, mat_idx=1)

    # Lower pleated accordion leather bellows chamber (LeatherDark) rising cleanly from lower board
    # Strictly bounded BELOW BellowsTop (which pivots at z = bel_base_z + 0.092, tilted +18 deg -> z_front = +0.296!)
    bm_lea = bmesh.new()
    # 5 accordion fold stations spanning strictly from lower paddle top (+0.040) up to mid-chamber (+0.182 at front)
    pleat_specs = [
        (0.98, 0.000, 0.040),  # seated cleanly on lower wooden paddle
        (0.80, 0.036, 0.052),  # deep inward accordion pleat fold
        (0.97, 0.074, 0.062),  # crisp outward leather ridge
        (0.81, 0.110, 0.072),  # second inward pleat fold
        (0.94, 0.142, 0.080),  # mid-chamber ridge nested neatly under BellowsTop skirt
    ]
    l_rings = []
    for sc, lift_front, z_hinge in pleat_specs:
        ring = []
        for px, py in _build_bellows_chamber_pts(sc):
            frac = min(1.0, abs(py) / 0.66)
            z = bel_base_z + z_hinge + lift_front * frac
            ring.append(bm_lea.verts.new((bel_cx + px, bel_hinge_y + py, z)))
        l_rings.append(ring)
    n_lp = len(l_rings[0])
    for k in range(len(l_rings) - 1):
        r0, r1 = l_rings[k], l_rings[k + 1]
        for i in range(n_lp):
            ni = (i + 1) % n_lp
            bm_lea.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    bm_lea.faces.new(list(reversed(l_rings[0])))
    bm_lea.faces.new(l_rings[-1])
    merge_bmesh(bm, bm_lea, mat_idx=4)

    # Row of forged-iron tacks fastening lower leather edge to lower wooden paddle
    for px, py in _build_bellows_chamber_pts(0.98):
        add_dome_stud(bm, bel_cx + px, bel_hinge_y + py, bel_base_z + 0.042, 0.008, 0.006, axis="+Z", segs=6, mat_idx=1)

    # --- Iron Hinge Pintles mounted on left front of firebox mouth (supports FireboxDoor) ---
    hinge_x = -0.585
    hinge_y = y_front - 0.030
    for hz in (z_base + 0.18, z_base + 0.50):
        add_cylinder(bm, hinge_x, hinge_y, hz, 0.022, 0.022, 0.09, segs=12, mat_idx=1, bevel_caps=0.004)
        add_box_bounds(bm, hinge_x - 0.10, hinge_x + 0.01, hinge_y - 0.012, y_front + 0.02, hz - 0.022, hz + 0.022, bevel=0.003, mat_idx=1)
    # Right side latch catch bracket on front brickwork
    add_box_bounds(bm, 0.565, 0.665, y_front - 0.075, y_front + 0.02, z_base + 0.44, z_base + 0.52, bevel=0.004, mat_idx=1)

    furnace_obj = finalize_mesh_object(
        "HypocaustFurnace",
        bm,
        mats,
        location=(0.0, 0.0, 0.0),
        uv_mode="box",
        uv_scale=0.65,
        auto_smooth_deg=35.0,
    )

    # ==========================================================================
    # SEPARATE MOVABLE NODE 1: FireboxDoor (pivot at left hinge!)
    # ==========================================================================
    bm_door = bmesh.new()
    # Local origin sits at world (hinge_x=-0.585, hinge_y=-0.950, z=0.404 -> 4mm sill clearance)
    dw = 1.170
    r_d = dw * 0.5  # 0.585
    z_spr_l = 0.571  # local springing height (0.404 + 0.571 = 0.975)

    # Outer arched cast-iron door perimeter frame
    door_outer = [(0.0, 0.0)]
    for k in range(19):
        a = math.pi * (1.0 - k / 18.0)
        door_outer.append((r_d + r_d * math.cos(a), z_spr_l + r_d * math.sin(a)))
    door_outer.append((dw, 0.0))

    # Solid recessed iron door backplate (y in [-0.016, +0.016])
    add_prism_xz(bm_door, door_outer, -0.016, 0.016, mat_idx=1, bevel=0.004, bevel_segs=1)

    # Raised arched perimeter flange border on front (-Y) (non-overlapping joints!)
    flange_w = 0.072
    add_box_bounds(bm_door, 0.00, flange_w, -0.036, -0.014, flange_w + 0.001, z_spr_l, bevel=0.004, mat_idx=1)
    add_box_bounds(bm_door, dw - flange_w, dw, -0.036, -0.014, flange_w + 0.001, z_spr_l, bevel=0.004, mat_idx=1)
    add_box_bounds(bm_door, 0.00, dw, -0.036, -0.014, 0.00, flange_w, bevel=0.004, mat_idx=1)
    for k in range(18):
        a0 = math.pi * k / 18.0
        a1 = math.pi * (k + 1) / 18.0
        r_in = r_d - flange_w
        poly_f = [
            (r_d + r_in * math.cos(a0), z_spr_l + r_in * math.sin(a0)),
            (r_d + r_d * math.cos(a0),  z_spr_l + r_d * math.sin(a0)),
            (r_d + r_d * math.cos(a1),  z_spr_l + r_d * math.sin(a1)),
            (r_d + r_in * math.cos(a1), z_spr_l + r_in * math.sin(a1)),
        ]
        add_prism_xz(bm_door, poly_f, -0.036, -0.014, mat_idx=1)

    # Vertical & cross reinforcement ribs + heavy hinge straps (stepped cleanly proud to -0.043)
    add_box_bounds(bm_door, 0.00, dw, -0.043, -0.014, 0.15, 0.21, bevel=0.004, mat_idx=1)
    add_box_bounds(bm_door, 0.00, dw, -0.043, -0.014, 0.47, 0.53, bevel=0.004, mat_idx=1)
    add_box_bounds(bm_door, r_d - 0.032, r_d + 0.032, -0.035, -0.014, flange_w + 0.002, z_spr_l + r_d - flange_w - 0.002, bevel=0.004, mat_idx=1)

    # Glowing slit air-draft vents near upper center of firebox door
    for vx in (r_d - 0.24, r_d - 0.14, r_d + 0.14, r_d + 0.24):
        add_box_bounds(bm_door, vx - 0.022, vx + 0.022, -0.022, -0.014, 0.62, 0.78, mat_idx=2)
    # Cast-iron rivets across hinge straps & arched rim
    for rx in (0.14, 0.34, 0.585, 0.83, 1.03):
        add_dome_stud(bm_door, rx, -0.043, 0.18, 0.014, 0.010, axis="-Y", segs=8, mat_idx=1)
        add_dome_stud(bm_door, rx, -0.043, 0.50, 0.014, 0.010, axis="-Y", segs=8, mat_idx=1)
    for k in range(1, 10):
        a = math.pi * k / 10.0
        rr = r_d - flange_w * 0.5
        add_dome_stud(bm_door, r_d + rr * math.cos(a), -0.036, z_spr_l + rr * math.sin(a), 0.013, 0.010, axis="-Y", segs=8, mat_idx=1)

    # Heavy forged-iron right-side latch handle & locking bar (x near 1.06, z near 0.50)
    latch_pts = [
        (1.04, -0.036, 0.36),
        (1.04, -0.095, 0.38),
        (1.04, -0.100, 0.50),
        (1.04, -0.095, 0.62),
        (1.04, -0.036, 0.64),
    ]
    add_tube_along_path(bm_door, latch_pts, 0.014, segs=10, mat_idx=1)
    add_box_bounds(bm_door, 1.02, 1.24, -0.056, -0.036, 0.48, 0.52, bevel=0.004, mat_idx=1)

    door_obj = finalize_mesh_object(
        "FireboxDoor",
        bm_door,
        mats,
        location=(hinge_x, hinge_y, z_base + 0.004),
        uv_mode="box",
        uv_scale=0.80,
        auto_smooth_deg=35.0,
    )

    # ==========================================================================
    # SEPARATE MOVABLE NODE 2: BellowsTop (pivot at bellows nozzle hinge!)
    # ==========================================================================
    bm_btop = bmesh.new()
    # Pivot origin at world (bel_cx=1.175, bel_hinge_y=0.28, bel_base_z + 0.092 = 0.902)
    # Local space: nozzle hinge at (0, 0, 0), top paddle tilts upward +18 deg toward -Y front!
    tilt_rad = math.radians(18.0)
    rot_tilt = Euler((-tilt_rad, 0.0, 0.0), "XYZ").to_matrix().to_4x4()

    # Sculpted upper wooden paddle board (CedarWood) + carved turned grip bar at handle end
    bm_pad = bmesh.new()
    add_prism_xy(bm_pad, _build_bellows_paddle_pts(handle_len=0.26), 0.00, 0.044, mat_idx=3, bevel=0.006, bevel_segs=1)
    # Turned wooden cross-grip knob at tip of pump handle for ergonomic silhouette
    add_cylinder(bm_pad, 0.0, -0.92, 0.022, 0.022, 0.022, 0.15, segs=10, mat_idx=3,
                 rot_euler=(0.0, math.pi / 2.0, 0.0), bevel_caps=0.005)
    # Decorative forged-iron top reinforcement strap, center medallion & hinge collar
    add_box_bounds(bm_pad, -0.14, 0.14, -0.52, -0.45, 0.042, 0.055, bevel=0.003, mat_idx=1)
    add_cylinder(bm_pad, 0.0, -0.34, 0.050, 0.068, 0.060, 0.014, segs=14, mat_idx=1, bevel_caps=0.003)
    add_box_bounds(bm_pad, -0.058, 0.058, -0.08, 0.01, -0.008, 0.054, bevel=0.004, mat_idx=1)
    # Iron tacks around top paddle rim
    for px, py in _build_bellows_chamber_pts(0.97):
        add_dome_stud(bm_pad, px, py, 0.044, 0.008, 0.006, axis="+Z", segs=6, mat_idx=1)
    merge_bmesh(bm_btop, bm_pad, xform=rot_tilt)

    # Upper flexible leather skirt strictly BELOW the wooden paddle (z_local <= -0.002),
    # overlapping the lower leather ridge neatly by ~1.5cm so pumping shows zero gap & zero breakthrough!
    bm_uskirt = bmesh.new()
    u_rings = []
    for sc, z_off in ((0.97, -0.002), (0.81, -0.055), (0.95, -0.105)):
        ring = []
        for px, py in _build_bellows_chamber_pts(sc):
            frac = min(1.0, abs(py) / 0.66)
            p_local = Vector((px, py, z_off * (0.20 + 0.80 * frac)))
            p_rot = rot_tilt @ p_local
            ring.append(bm_uskirt.verts.new(p_rot))
        u_rings.append(ring)
    n_u = len(u_rings[0])
    for k in range(len(u_rings) - 1):
        r0, r1 = u_rings[k], u_rings[k + 1]
        for i in range(n_u):
            ni = (i + 1) % n_u
            bm_uskirt.faces.new((r0[i], r1[i], r1[ni], r0[ni]))
    bm_uskirt.faces.new(u_rings[0])
    bm_uskirt.faces.new(list(reversed(u_rings[-1])))
    merge_bmesh(bm_btop, bm_uskirt, mat_idx=4)

    bellows_top_obj = finalize_mesh_object(
        "BellowsTop",
        bm_btop,
        mats,
        location=(bel_cx, bel_hinge_y, bel_base_z + 0.092),
        uv_mode="box",
        uv_scale=0.90,
        auto_smooth_deg=35.0,
    )

    export_glb([furnace_obj, door_obj, bellows_top_obj], "hypocaust_furnace.glb")


# ==============================================================================
# 8. hypocaust_pilae.glb
# ==============================================================================

def build_hypocaust_pilae():
    reset_scene()
    bm = bmesh.new()
    # Underfloor Roman hypocaust brick column stack (pila):
    # Stacked square terracotta bessales tiles with mortar seams supporting a broad
    # square suspensura stone cap. 0.72m wide x 1.35m tall, origin at floor center (0, 0, 0).
    # Materials: 0=SootBrick, 1=TravertineMarble

    rng = random.Random(108)

    # 1. Broad Roman Pedalis Base Footing Tile (z = 0.00 .. 0.10, 0.48m x 0.48m, SootBrick)
    add_box_bounds(bm, -0.24, 0.24, -0.24, 0.24, 0.000, 0.088, bevel=0.010, segments=2, mat_idx=0)
    # Recessed mortar seam (TravertineMarble lime mortar)
    add_box_bounds(bm, -0.21, 0.21, -0.21, 0.21, 0.086, 0.104, bevel=0.004, mat_idx=1)

    # Transition brick tile (z = 0.104 .. 0.172, 0.40m x 0.40m, SootBrick)
    add_box_bounds(bm, -0.20, 0.20, -0.20, 0.20, 0.102, 0.166, bevel=0.009, segments=2, mat_idx=0)
    add_box_bounds(bm, -0.17, 0.17, -0.17, 0.17, 0.164, 0.180, bevel=0.003, mat_idx=1)

    # 2. Stack of 11 Square Terracotta Bessales Tiles with Recessed Mortar Seams (z = 0.18 .. 1.038)
    n_tiles = 11
    tile_h = 0.062
    mortar_h = 0.016
    z_cur = 0.180
    for ti in range(n_tiles):
        # Subtle ancient hand-laid irregularity
        ox = rng.uniform(-0.0045, 0.0045)
        oy = rng.uniform(-0.0045, 0.0045)
        rot_z = math.radians(rng.uniform(-1.1, 1.1))
        tw = 0.315 + rng.uniform(-0.006, 0.006)
        # Terracotta bessalis brick
        add_box(bm, ox, oy, z_cur + tile_h * 0.5, tw, tw, tile_h, bevel=0.008, segments=2,
                mat_idx=0, rot_euler=(0.0, 0.0, rot_z))
        z_cur += tile_h
        # Lime-mortar bed seam between tiles
        add_box(bm, ox * 0.5, oy * 0.5, z_cur + mortar_h * 0.5, tw - 0.026, tw - 0.026, mortar_h + 0.004,
                bevel=0.003, segments=1, mat_idx=1)
        z_cur += mortar_h

    # z_cur is now ~1.038m
    # 3. Corbelled Capital Tiles (Sesquipedalis brick + Bipedalis stone step-out) (z = 1.038 .. 1.195)
    add_box_bounds(bm, -0.225, 0.225, -0.225, 0.225, z_cur - 0.002, z_cur + 0.068, bevel=0.010, segments=2, mat_idx=0)
    z_cur += 0.068
    add_box_bounds(bm, -0.210, 0.210, -0.210, 0.210, z_cur - 0.002, z_cur + 0.015, bevel=0.003, mat_idx=1)
    z_cur += 0.015
    # Stepped chamfered stone corbel tile under suspensura
    add_box_bounds(bm, -0.285, 0.285, -0.285, 0.285, z_cur - 0.002, 1.195, bevel=0.014, segments=2, mat_idx=1)

    # 4. Broad Square Suspensura Stone Cap (EXACT 0.72m wide x top at EXACT z = 1.350m, TravertineMarble)
    # Tapered underside corbel bevel + heavy square bearing slab
    bm_cap = bmesh.new()
    # 3 vertical rings for graceful chamfered underside soffit
    cap_levels = [
        (0.310, 1.190),
        (0.360, 1.245),
        (0.360, 1.338),
        (0.350, 1.350),
    ]
    c_rings = []
    for hw, cz in cap_levels:
        c_rings.append([
            bm_cap.verts.new((-hw, -hw, cz)),
            bm_cap.verts.new(( hw, -hw, cz)),
            bm_cap.verts.new(( hw,  hw, cz)),
            bm_cap.verts.new((-hw,  hw, cz)),
        ])
    for k in range(len(c_rings) - 1):
        r0, r1 = c_rings[k], c_rings[k + 1]
        for i in range(4):
            ni = (i + 1) % 4
            bm_cap.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    bm_cap.faces.new(list(reversed(c_rings[0])))
    bm_cap.faces.new(c_rings[-1])
    merge_bmesh(bm, bm_cap, mat_idx=1)

    obj = finalize_mesh_object(
        "HypocaustPilae",
        bm,
        ["SootBrick", "TravertineMarble"],
        uv_mode="box",
        uv_scale=1.10,
        auto_smooth_deg=35.0,
    )
    export_glb([obj], "hypocaust_pilae.glb")


# ==============================================================================
# Main Entrypoint
# ==============================================================================

def main():
    builders = [
        ("column_corinthian.glb", build_column_corinthian),
        ("arch_colonnade.glb", build_arch_colonnade),
        ("alcove_niche.glb", build_alcove_niche),
        ("roman_door_frame.glb", build_roman_door_frame),
        ("roman_door_leaf.glb", build_roman_door_leaf),
        ("door_bar.glb", build_door_bar),
        ("hypocaust_furnace.glb", build_hypocaust_furnace),
        ("hypocaust_pilae.glb", build_hypocaust_pilae),
    ]
    print("=== Generating Roman Architectural Kit (8 GLB Models) ===")
    for name, fn in builders:
        print(f"Building {name} ...")
        fn()
    print("=== ALL 8 ARCHITECTURAL GLB MODELS EXPORTED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()
