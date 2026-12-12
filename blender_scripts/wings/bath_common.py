#!/usr/bin/env python3
"""
wings/bath_common.py — Shared Museum-Grade Roman Architectural Toolkit for Aquae Sulis.

Coordinate Convention:
  - Every builder accepts Three.js world coordinates directly:
      X: West (-X) to East (+X)
      Y: Up (+Y), main Roman pavement = 0.0, subterranean Hypocaust = -4.0 (SUB_Y)
      Z: North (-Z) to South (+Z)
  - Internally mapped to Blender Z-up via tj(x, y, z) = Vector((x, -z, y)) so that
    bpy.ops.export_scene.gltf(..., export_yup=True) produces exact Three.js coordinates.
  - All geometry helpers produce watertight, outward-normal-verified solids (or
    explicitly radially oriented shells) using the exact 15 PBR material slots bound
    in src/core/assets.ts.
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = "/home/antigravity/Kpeved/thermae-imperium/public/assets/models"
os.makedirs(OUT_DIR, exist_ok=True)

SUB_Y = -4.0

# ==============================================================================
# Aquae Sulis 15-Material Library (exact names bound to PBR textures in assets.ts)
# ==============================================================================

MATERIAL_SPECS = [
    ("BathLimestone",       (0.76, 0.65, 0.48, 1.0), 0.00, 0.64),  # 0: Honey-gold Bath oolitic limestone
    ("BathWeatheredStone",  (0.56, 0.50, 0.41, 1.0), 0.00, 0.72),  # 1: Weathered lower Roman stone / pier plinths / steps
    ("BathFlagstone",       (0.64, 0.56, 0.44, 1.0), 0.00, 0.50),  # 2: Worn Bath limestone paving flagstones
    ("BathMendipLead",      (0.24, 0.26, 0.27, 1.0), 0.55, 0.44),  # 3: Hand-cast Mendip lead floor sheets
    ("BathOpusSigninum",    (0.56, 0.26, 0.19, 1.0), 0.00, 0.74),  # 4: Crushed-terracotta red Roman waterproof plaster
    ("BathSinterStone",     (0.62, 0.31, 0.14, 1.0), 0.00, 0.45),  # 5: Burnt-orange iron-oxide stained Sacred Spring stone
    ("BathCofferedVault",   (0.68, 0.53, 0.40, 1.0), 0.00, 0.68),  # 6: Hollow-box-tile coffered terracotta/stone vault
    ("BathTerracottaRoof",  (0.62, 0.28, 0.17, 1.0), 0.00, 0.78),  # 7: Roman tegulae & imbrices clay roof tiles
    ("BathGorgonPediment",  (0.76, 0.66, 0.49, 1.0), 0.00, 0.60),  # 8: High-relief carved Bath Gorgon Pediment
    ("BathHippocampMosaic", (0.74, 0.68, 0.57, 1.0), 0.00, 0.42),  # 9: Aquae Sulis Hippocamp sea-horse floor mosaic
    ("BathCarvedFrieze",    (0.78, 0.68, 0.51, 1.0), 0.00, 0.56),  # 10: Carved entablature frieze & cornice
    ("BathSootBrick",       (0.32, 0.14, 0.09, 1.0), 0.00, 0.86),  # 11: Subterranean hypocaust terracotta brick & tunnels
    ("AntiqueBronze",       (0.45, 0.31, 0.14, 1.0), 0.88, 0.34),  # 12: Bronze mullions, temple doors, rings, sluices
    ("GildedGold",          (0.92, 0.74, 0.26, 1.0), 0.94, 0.22),  # 13: Burnished gold leaf for Sulis Minerva shrine statue
    ("BathCedarWood",       (0.24, 0.13, 0.07, 1.0), 0.00, 0.68),  # 14: Roman timber benches, rafters & fittings
]

MAT_LIMESTONE  = 0
MAT_WEATHERED  = 1
MAT_FLAGSTONE  = 2
MAT_LEAD       = 3
MAT_OPUS_RED   = 4
MAT_SINTER     = 5
MAT_VAULT      = 6
MAT_ROOF_TILE  = 7
MAT_GORGON     = 8
MAT_HIPPOCAMP  = 9
MAT_FRIEZE     = 10
MAT_SOOT_BRICK = 11
MAT_BRONZE     = 12
MAT_GOLD       = 13
MAT_WOOD       = 14


# ==============================================================================
# Scene, Materials & BMesh Core Utilities
# ==============================================================================

def reset_scene():
    """Resets Blender to a clean empty scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_materials():
    """Returns the ordered list of 15 Aquae Sulis Blender materials."""
    mats = []
    for name, col, metal, rough in MATERIAL_SPECS:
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


def tj(x: float, y: float, z: float) -> Vector:
    """Maps Three.js Y-up world coords (x, y, z) to Blender Z-up (x, -z, y)."""
    return Vector((x, -z, y))


def merge_bm(
    dst: bmesh.types.BMesh,
    src: bmesh.types.BMesh,
    mat_idx: int,
    orient_from=None,
    inward: bool = False,
):
    """
    Merges `src` BMesh into `dst` with guaranteed outward (or inward) normals and frees `src`.
    If `orient_from` is a Blender-space Vector, faces are oriented radially relative to it;
    otherwise `recalc_face_normals` makes a closed solid cleanly outward-facing.
    """
    if len(src.verts) == 0 or len(src.faces) == 0:
        src.free()
        return
    bmesh.ops.remove_doubles(src, verts=list(src.verts), dist=1e-5)
    if orient_from is not None:
        src.normal_update()
        for f in src.faces:
            radial = f.calc_center_median() - orient_from
            dot = radial.dot(f.normal)
            if (inward and dot > 0.0) or ((not inward) and dot < 0.0):
                f.normal_flip()
    else:
        bmesh.ops.recalc_face_normals(src, faces=list(src.faces))
    src.verts.ensure_lookup_table()
    src.verts.index_update()
    vmap = [dst.verts.new(v.co) for v in src.verts]
    for f in src.faces:
        try:
            nf = dst.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mat_idx
        except ValueError:
            pass
    src.free()


def merge_bm_multimat(dst: bmesh.types.BMesh, src: bmesh.types.BMesh):
    """
    Merges a watertight closed multi-material `src` BMesh into `dst`, preserving each face's
    pre-assigned `material_index` after recalculating outward normals, then frees `src`.
    """
    if len(src.verts) == 0 or len(src.faces) == 0:
        src.free()
        return
    bmesh.ops.remove_doubles(src, verts=list(src.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(src, faces=list(src.faces))
    src.verts.ensure_lookup_table()
    src.verts.index_update()
    vmap = [dst.verts.new(v.co) for v in src.verts]
    for f in src.faces:
        try:
            nf = dst.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = f.material_index
        except ValueError:
            pass
    src.free()


# ==============================================================================
# Core Primitives (Exact Three.js World Bounds)
# ==============================================================================

def add_tj_box(dst, x0, x1, y0, y1, z0, z1, mat_idx=MAT_LIMESTONE, bevel=0.0):
    """Adds a watertight box spanning exact Three.js bounds [x0..x1] x [y0..y1] x [z0..z1]."""
    ax0, ax1 = min(x0, x1), max(x0, x1)
    ay0, ay1 = min(y0, y1), max(y0, y1)
    az0, az1 = min(z0, z1), max(z0, z1)
    sx, sy, sz = ax1 - ax0, ay1 - ay0, az1 - az0
    if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
        return
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sz, sy), verts=list(bm.verts))
    if bevel > 0.0:
        b = min(bevel, min(sx, sy, sz) * 0.35)
        if b > 1e-4:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=1, affect="EDGES", clamp_overlap=True)
    center_b = Vector((0.5 * (ax0 + ax1), -0.5 * (az0 + az1), 0.5 * (ay0 + ay1)))
    bmesh.ops.translate(bm, vec=center_b, verts=list(bm.verts))
    merge_bm(dst, bm, mat_idx)


def add_tj_quad_prism(dst, pts_xz, y0, y1, mat_idx=MAT_LIMESTONE):
    """Extrudes a 2D polygon in Three.js XZ plane vertically from y0 to y1."""
    if len(pts_xz) < 3 or abs(y1 - y0) < 1e-4:
        return
    ay0, ay1 = min(y0, y1), max(y0, y1)
    pts_b = [(x, -z) for (x, z) in pts_xz]
    area = sum(
        pts_b[i][0] * pts_b[(i + 1) % len(pts_b)][1] - pts_b[(i + 1) % len(pts_b)][0] * pts_b[i][1]
        for i in range(len(pts_b))
    )
    if area < 0:
        pts_b = list(reversed(pts_b))
    bm = bmesh.new()
    vb = [bm.verts.new((px, py, ay0)) for (px, py) in pts_b]
    vt = [bm.verts.new((px, py, ay1)) for (px, py) in pts_b]
    n = len(pts_b)
    try:
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
    except ValueError:
        pass
    for i in range(n):
        ni = (i + 1) % n
        try:
            bm.faces.new((vb[i], vb[ni], vt[ni], vt[i]))
        except ValueError:
            pass
    merge_bm(dst, bm, mat_idx)


def add_tj_cyl(dst, cx, y0, y1, cz, r_bot, r_top, segs=20, mat_idx=MAT_LIMESTONE):
    """Adds a vertical cylinder/frustum in Three.js space from y0 to y1."""
    ay0, ay1 = min(y0, y1), max(y0, y1)
    h = ay1 - ay0
    if h < 1e-4:
        return
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=h
    )
    bmesh.ops.translate(bm, vec=tj(cx, 0.5 * (ay0 + ay1), cz), verts=list(bm.verts))
    merge_bm(dst, bm, mat_idx)


def add_tj_lathe(dst, cx, cz, profile_ry, segs=16, mat_idx=MAT_LIMESTONE):
    """
    Revolves a watertight classical profile `profile_ry = [(r0, y0), (r1, y1), ...]`
    around vertical axis (cx, *, cz) in Three.js space.
    Automatically caps open top/bottom rings and guarantees outward normals.
    """
    if len(profile_ry) < 2:
        return
    bm = bmesh.new()
    rings = []
    for (r, y) in profile_ry:
        if r <= 1e-4:
            rings.append([bm.verts.new(tj(cx, y, cz))])
        else:
            ring = []
            for i in range(segs):
                ang = 2.0 * math.pi * i / segs
                ring.append(bm.verts.new(tj(cx + r * math.cos(ang), y, cz + r * math.sin(ang))))
            rings.append(ring)

    # Bottom cap
    if len(rings[0]) > 1:
        try:
            bm.faces.new(list(reversed(rings[0])))
        except ValueError:
            pass
    # Side bands
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        if len(r0) == 1 and len(r1) == 1:
            continue
        elif len(r0) == 1:
            for i in range(segs):
                ni = (i + 1) % segs
                try:
                    bm.faces.new((r0[0], r1[ni], r1[i]))
                except ValueError:
                    pass
        elif len(r1) == 1:
            for i in range(segs):
                ni = (i + 1) % segs
                try:
                    bm.faces.new((r0[i], r0[ni], r1[0]))
                except ValueError:
                    pass
        else:
            for i in range(segs):
                ni = (i + 1) % segs
                try:
                    bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
                except ValueError:
                    pass
    # Top cap
    if len(rings[-1]) > 1:
        try:
            bm.faces.new(rings[-1])
        except ValueError:
            pass

    merge_bm(dst, bm, mat_idx)


def add_tj_beam_3d(dst, p0_tj, p1_tj, half_w: float, half_h: float, mat_idx=MAT_BRONZE):
    """Adds a watertight rectangular 3D beam/bar connecting Three.js points p0_tj -> p1_tj."""
    v0 = tj(*p0_tj)
    v1 = tj(*p1_tj)
    d = v1 - v0
    length = d.length
    if length < 1e-4:
        return
    fwd = d / length
    ref = Vector((0.0, 0.0, 1.0)) if abs(fwd.z) < 0.96 else Vector((1.0, 0.0, 0.0))
    right = fwd.cross(ref).normalized() * half_w
    up = right.normalized().cross(fwd).normalized() * half_h

    bm = bmesh.new()
    a0 = bm.verts.new(v0 - right - up)
    a1 = bm.verts.new(v0 + right - up)
    a2 = bm.verts.new(v0 + right + up)
    a3 = bm.verts.new(v0 - right + up)
    b0 = bm.verts.new(v1 - right - up)
    b1 = bm.verts.new(v1 + right - up)
    b2 = bm.verts.new(v1 + right + up)
    b3 = bm.verts.new(v1 - right + up)
    for quad in [
        (a3, a2, a1, a0),
        (b0, b1, b2, b3),
        (a0, a1, b1, b0),
        (a1, a2, b2, b1),
        (a2, a3, b3, b2),
        (a3, a0, b0, b3),
    ]:
        try:
            bm.faces.new(quad)
        except ValueError:
            pass
    merge_bm(dst, bm, mat_idx)


def add_tj_annular_ring(
    dst, cx, cz, y0, y1, r_in, r_out, segs=36, a0=0.0, a1=2.0 * math.pi, mat_idx=MAT_LIMESTONE
):
    """Builds a solid curved wall or curved step arc in Three.js XZ plane from angle a0 to a1 (0=+X, pi/2=+Z)."""
    ay0, ay1 = min(y0, y1), max(y0, y1)
    if ay1 - ay0 < 1e-4 or r_out - r_in < 1e-4:
        return
    closed = abs((a1 - a0) - 2.0 * math.pi) < 1e-4
    steps = segs
    bm = bmesh.new()
    rings_in_b, rings_in_t, rings_out_b, rings_out_t = [], [], [], []
    count = steps if closed else steps + 1
    for i in range(count):
        t = i / steps
        ang = a0 + (a1 - a0) * t
        ca, sa = math.cos(ang), math.sin(ang)
        rings_in_b.append(bm.verts.new(tj(cx + r_in * ca, ay0, cz + r_in * sa)))
        rings_in_t.append(bm.verts.new(tj(cx + r_in * ca, ay1, cz + r_in * sa)))
        rings_out_b.append(bm.verts.new(tj(cx + r_out * ca, ay0, cz + r_out * sa)))
        rings_out_t.append(bm.verts.new(tj(cx + r_out * ca, ay1, cz + r_out * sa)))
    for i in range(steps):
        ni = (i + 1) % count
        bm.faces.new((rings_in_t[i], rings_out_t[i], rings_out_t[ni], rings_in_t[ni]))
        bm.faces.new((rings_out_b[i], rings_in_b[i], rings_in_b[ni], rings_out_b[ni]))
        bm.faces.new((rings_out_b[i], rings_out_b[ni], rings_out_t[ni], rings_out_t[i]))
        bm.faces.new((rings_in_b[ni], rings_in_b[i], rings_in_t[i], rings_in_t[ni]))
    if not closed:
        bm.faces.new((rings_in_b[0], rings_out_b[0], rings_out_t[0], rings_in_t[0]))
        bm.faces.new((rings_out_b[-1], rings_in_b[-1], rings_in_t[-1], rings_out_t[-1]))
    merge_bm(dst, bm, mat_idx)


def add_tj_sloped_roof_slab(dst, x0, x1, z0, z1, y_z0, y_z1, thickness=0.26, mat_idx=MAT_ROOF_TILE):
    """Sloped roof slab spanning [x0..x1] x [z0..z1] with height sloping along Z from y_z0 to y_z1."""
    bm = bmesh.new()
    v00 = bm.verts.new(tj(x0, y_z0, z0))
    v10 = bm.verts.new(tj(x1, y_z0, z0))
    v11 = bm.verts.new(tj(x1, y_z1, z1))
    v01 = bm.verts.new(tj(x0, y_z1, z1))
    b00 = bm.verts.new(tj(x0, y_z0 - thickness, z0))
    b10 = bm.verts.new(tj(x1, y_z0 - thickness, z0))
    b11 = bm.verts.new(tj(x1, y_z1 - thickness, z1))
    b01 = bm.verts.new(tj(x0, y_z1 - thickness, z1))
    for q in [
        (v00, v01, v11, v10),
        (b00, b10, b11, b01),
        (v00, v10, b10, b00),
        (v11, v01, b01, b11),
        (v01, v00, b00, b01),
        (v10, v11, b11, b10),
    ]:
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def add_tj_sloped_roof_x(dst, x0, x1, z0, z1, y_x0, y_x1, thickness=0.26, mat_idx=MAT_ROOF_TILE):
    """Sloped roof slab spanning [x0..x1] x [z0..z1] with height sloping along X from y_x0 to y_x1."""
    bm = bmesh.new()
    v00 = bm.verts.new(tj(x0, y_x0, z0))
    v10 = bm.verts.new(tj(x1, y_x1, z0))
    v11 = bm.verts.new(tj(x1, y_x1, z1))
    v01 = bm.verts.new(tj(x0, y_x0, z1))
    b00 = bm.verts.new(tj(x0, y_x0 - thickness, z0))
    b10 = bm.verts.new(tj(x1, y_x1 - thickness, z0))
    b11 = bm.verts.new(tj(x1, y_x1 - thickness, z1))
    b01 = bm.verts.new(tj(x0, y_x0 - thickness, z1))
    for q in [
        (v00, v01, v11, v10),
        (b00, b10, b11, b01),
        (v00, v10, b10, b00),
        (v11, v01, b01, b11),
        (v01, v00, b00, b01),
        (v10, v11, b11, b10),
    ]:
        bm.faces.new(q)
    merge_bm(dst, bm, mat_idx)


def add_tj_ramp_corridor(dst, x_start, x_end, z_center, y_start, y_end, width=1.9, height=2.55, steps=16):
    """Builds a smooth brick-vaulted subterranean service stair corridor running along X."""
    half_w = width * 0.5
    z0, z1 = z_center - half_w, z_center + half_w
    dx = x_end - x_start
    dy = y_end - y_start
    add_tj_sloped_roof_x(dst, x_start, x_end, z0 - 0.15, z1 + 0.15, y_start, y_end, 0.26, MAT_SOOT_BRICK)
    add_tj_sloped_roof_x(
        dst, x_start, x_end, z0 - 0.25, z1 + 0.25, y_start + height + 0.26, y_end + height + 0.26, 0.28, MAT_SOOT_BRICK
    )
    for i in range(steps):
        t0 = i / steps
        t1 = (i + 1) / steps
        sx0 = x_start + dx * t0
        sx1 = x_start + dx * t1
        sy = y_start + dy * (0.5 * (t0 + t1))
        add_tj_box(dst, sx0, sx1, sy - 0.16, sy + 0.02, z0 + 0.02, z1 - 0.02, MAT_WEATHERED)
    y_lo = min(y_start, y_end) - 0.35
    y_hi = max(y_start, y_end) + height + 0.35
    add_tj_box(dst, x_start, x_end, y_lo, y_hi, z0 - 0.30, z0, MAT_SOOT_BRICK)
    add_tj_box(dst, x_start, x_end, y_lo, y_hi, z1, z1 + 0.30, MAT_SOOT_BRICK)


# ==============================================================================
# Museum-Grade Classical Roman Architectural Builders
# ==============================================================================

def add_tj_molded_cornice(
    dst,
    axis: str,
    c_across: float,
    a0: float,
    a1: float,
    y_bot: float,
    total_h: float,
    proj_dir: int,
    depth: float = 0.45,
    with_dentils: bool = True,
    core_half: float = 0.0,
    dentil_spacing: float = 0.34,
    mat_main=MAT_LIMESTONE,
    mat_trim=MAT_FRIEZE,
):
    """
    Multi-stepped classical Roman cornice with bed-molding, projecting 3D dentil block course,
    corona overhang, and cyma recta top lip.

    Parameters:
      axis:      'x' (runs along X from a0..a1, anchored at Z=c_across) or
                 'z' (runs along Z from a0..a1, anchored at X=c_across)
      proj_dir:  +1 projects in +Z (if axis=='x') or +X (if axis=='z')
                 -1 projects in -Z / -X
                  0 projects symmetrically on BOTH sides from `c_across ± core_half`
      depth:     horizontal projection distance beyond anchor / core_half
    """
    lo, hi = min(a0, a1), max(a0, a1)
    span = hi - lo
    if span < 0.05 or total_h < 0.05:
        return

    embed = 0.06

    def add_band(y_lo, y_hi, proj_amt, mat_i, bevel=0.0):
        if proj_dir == 0:
            c0 = c_across - core_half - proj_amt
            c1 = c_across + core_half + proj_amt
        elif proj_dir > 0:
            c0 = c_across - embed
            c1 = c_across + proj_amt
        else:
            c0 = c_across - proj_amt
            c1 = c_across + embed
        if axis == "x":
            add_tj_box(dst, lo, hi, y_lo, y_hi, c0, c1, mat_i, bevel=bevel)
        else:
            add_tj_box(dst, c0, c1, y_lo, y_hi, lo, hi, mat_i, bevel=bevel)

    # 1. Bed-molding fillet
    y1 = y_bot + total_h * 0.18
    add_band(y_bot, y1, depth * 0.26, mat_trim)

    # 2. Dentil backing course + projecting 3D dentil blocks
    y2 = y_bot + total_h * 0.44
    add_band(y1, y2, depth * 0.34, mat_main)
    if with_dentils and span >= 0.40:
        n_dent = max(2, int(span / max(0.18, dentil_spacing)))
        step = span / n_dent
        dw = min(step * 0.48, 0.15)
        d_proj0 = depth * 0.30
        d_proj1 = depth * 0.62
        dy0 = y1 + total_h * 0.02
        dy1 = y2 - total_h * 0.01
        sides = (-1, 1) if proj_dir == 0 else (1 if proj_dir > 0 else -1,)
        for sgn in sides:
            base_c = c_across + sgn * core_half
            c_a = base_c + sgn * d_proj0
            c_b = base_c + sgn * d_proj1
            c_lo, c_hi = min(c_a, c_b), max(c_a, c_b)
            for i in range(n_dent):
                u_mid = lo + (i + 0.5) * step
                u0, u1 = u_mid - dw * 0.5, u_mid + dw * 0.5
                if axis == "x":
                    add_tj_box(dst, u0, u1, dy0, dy1, c_lo, c_hi, mat_trim)
                else:
                    add_tj_box(dst, c_lo, c_hi, dy0, dy1, u0, u1, mat_trim)

    # 3. Ovolo / echinus transition
    y3 = y_bot + total_h * 0.56
    add_band(y2, y3, depth * 0.68, mat_trim)

    # 4. Projecting corona overhang (casts crisp deep shadow beneath!)
    y4 = y_bot + total_h * 0.82
    add_band(y3, y4, depth * 0.92, mat_main)

    # 5. Cyma recta top lip
    add_band(y4, y_bot + total_h, depth * 1.00, mat_trim)


def add_tj_arch_bay(
    dst,
    cx,
    cz,
    axis: str,
    span_clear: float,
    thickness: float,
    spring_y: float,
    top_y: float,
    segs: int = 9,
    mat_spandrel=MAT_LIMESTONE,
    mat_voussoir=MAT_FRIEZE,
    with_keystone: bool = True,
    with_archivolt: bool = True,
    arch_depth: float = 0.36,
):
    """
    Museum-grade semicircular Roman masonry arch + watertight continuous spandrel wall with:
      - Individual alternating raised/recessed stone voussoir blocks,
      - Proud sculpted trapezoidal keystone at the crown (with cap molding),
      - Continuous 3D projecting stone archivolt hood moldings along the extrados.
    axis == 'x': opening spans along X (wall thickness along Z)
    axis == 'z': opening spans along Z (wall thickness along X)
    """
    r = span_clear * 0.5
    half_t = thickness * 0.5
    arch_r_out = r + arch_depth
    # Odd segment count guarantees a dead-center crown voussoir for the keystone!
    n_seg = segs if (segs % 2 == 1) else (segs + 1)
    mid_idx = n_seg // 2

    bm_sp = bmesh.new()
    bm_vo = bmesh.new()
    bm_av = bmesh.new()

    def pt_local(u_along, y_val, w_across):
        if axis == "x":
            return tj(cx + u_along, y_val, cz + w_across)
        return tj(cx + w_across, y_val, cz + u_along)

    def add_wedge(bm_target, u0_in, y0_in, u1_in, y1_in, u0_out, y0_out, u1_out, y1_out, w0, w1):
        f0 = bm_target.verts.new(pt_local(u0_in, y0_in, w0))
        f1 = bm_target.verts.new(pt_local(u1_in, y1_in, w0))
        f2 = bm_target.verts.new(pt_local(u1_out, y1_out, w0))
        f3 = bm_target.verts.new(pt_local(u0_out, y0_out, w0))
        b0 = bm_target.verts.new(pt_local(u0_in, y0_in, w1))
        b1 = bm_target.verts.new(pt_local(u1_in, y1_in, w1))
        b2 = bm_target.verts.new(pt_local(u1_out, y1_out, w1))
        b3 = bm_target.verts.new(pt_local(u0_out, y0_out, w1))
        for quad in [
            (f0, f1, f2, f3),
            (b3, b2, b1, b0),
            (f0, b0, b1, f1),
            (f2, b2, b3, f3),
            (f0, f3, b3, b0),
            (f1, b1, b2, f2),
        ]:
            try:
                bm_target.faces.new(quad)
            except ValueError:
                pass

    # 1. Watertight continuous spandrel masonry wall (inset radially +0.015m behind voussoirs -> zero coplanar z-fighting!)
    r_sp = r + 0.015
    sp_if, sp_ib, sp_tf, sp_tb = [], [], [], []
    for i in range(n_seg + 1):
        a = math.pi * i / n_seg
        u_in = -r_sp * math.cos(a)
        y_in = spring_y + r_sp * math.sin(a)
        y_tp = max(top_y, y_in + 0.02)
        sp_if.append(bm_sp.verts.new(pt_local(u_in, y_in, -half_t)))
        sp_ib.append(bm_sp.verts.new(pt_local(u_in, y_in, +half_t)))
        sp_tf.append(bm_sp.verts.new(pt_local(u_in, y_tp, -half_t)))
        sp_tb.append(bm_sp.verts.new(pt_local(u_in, y_tp, +half_t)))
    for i in range(n_seg):
        for quad in [
            (sp_if[i], sp_if[i + 1], sp_tf[i + 1], sp_tf[i]),
            (sp_tb[i], sp_tb[i + 1], sp_ib[i + 1], sp_ib[i]),
            (sp_if[i], sp_ib[i], sp_ib[i + 1], sp_if[i + 1]),
            (sp_tf[i], sp_tf[i + 1], sp_tb[i + 1], sp_tb[i]),
        ]:
            try:
                bm_sp.faces.new(quad)
            except ValueError:
                pass
    try:
        bm_sp.faces.new((sp_if[0], sp_tf[0], sp_tb[0], sp_ib[0]))
        bm_sp.faces.new((sp_ib[n_seg], sp_tb[n_seg], sp_tf[n_seg], sp_if[n_seg]))
    except ValueError:
        pass

    # 2. Individual alternating raised/recessed voussoir blocks + separate watertight proud trapezoidal keystone
    bm_key = bmesh.new()
    for i in range(n_seg):
        a0 = math.pi * i / n_seg
        a1 = math.pi * (i + 1) / n_seg
        is_key = with_keystone and (i == mid_idx)
        if is_key:
            r_in_k = r - 0.015
            r_vo = arch_r_out + 0.10
            vo_t = half_t + 0.095
            a0_k = a0 - 0.022
            a1_k = a1 + 0.022
            u_in0, y_in0 = -r_in_k * math.cos(a0), spring_y + r_in_k * math.sin(a0)
            u_in1, y_in1 = -r_in_k * math.cos(a1), spring_y + r_in_k * math.sin(a1)
            u_vo0 = max(-r - arch_depth, min(r + arch_depth, -r_vo * math.cos(a0_k)))
            u_vo1 = max(-r - arch_depth, min(r + arch_depth, -r_vo * math.cos(a1_k)))
            y_vo0 = min(spring_y + r_vo * math.sin(a0_k), top_y + 0.04)
            y_vo1 = min(spring_y + r_vo * math.sin(a1_k), top_y + 0.04)
            add_wedge(bm_key, u_in0, y_in0, u_in1, y_in1, u_vo0, y_vo0, u_vo1, y_vo1, -vo_t, +vo_t)
        else:
            # Tiny 0.002 rad joint separation keeps each stone voussoir a clean independent watertight block!
            a0_s = a0 + (0.002 if i > 0 else 0.0)
            a1_s = a1 - (0.002 if i < n_seg - 1 else 0.0)
            u_in0, y_in0 = -r * math.cos(a0_s), spring_y + r * math.sin(a0_s)
            u_in1, y_in1 = -r * math.cos(a1_s), spring_y + r * math.sin(a1_s)
            alt = 1.0 if (i % 2 == 0) else 0.0
            r_vo = arch_r_out + alt * 0.018
            vo_t = half_t + 0.032 + alt * 0.018
            u_vo0 = max(-r - arch_depth, min(r + arch_depth, -r_vo * math.cos(a0_s)))
            u_vo1 = max(-r - arch_depth, min(r + arch_depth, -r_vo * math.cos(a1_s)))
            y_vo0 = min(spring_y + r_vo * math.sin(a0_s), top_y)
            y_vo1 = min(spring_y + r_vo * math.sin(a1_s), top_y)
            bm_v = bmesh.new()
            add_wedge(bm_v, u_in0, y_in0, u_in1, y_in1, u_vo0, y_vo0, u_vo1, y_vo1, -vo_t, +vo_t)
            merge_bm(dst, bm_v, mat_voussoir)

    # 3. Continuous 3D projecting stone archivolt hood-molding ribbons (interrupted cleanly by proud keystone)
    if with_archivolt:
        av_t = half_t + 0.068
        r_av_in = arch_r_out - 0.02
        r_av_out = arch_r_out + 0.075
        u_lim = r + arch_depth + 0.08
        runs = [(0, mid_idx), (mid_idx + 1, n_seg)] if with_keystone else [(0, n_seg)]
        for (i_start, i_end) in runs:
            if i_end <= i_start:
                continue
            bm_av_part = bmesh.new()
            af_in, ab_in, af_out, ab_out = [], [], [], []
            for i in range(i_start, i_end + 1):
                a = math.pi * i / n_seg
                u_i = max(-u_lim, min(u_lim, -r_av_in * math.cos(a)))
                y_i = min(spring_y + r_av_in * math.sin(a), top_y)
                u_o = max(-u_lim, min(u_lim, -r_av_out * math.cos(a)))
                y_o = min(spring_y + r_av_out * math.sin(a), top_y + 0.01)
                if abs(y_o - y_i) < 0.01 and abs(u_o - u_i) < 0.01:
                    y_o = y_i + 0.015
                af_in.append(bm_av_part.verts.new(pt_local(u_i, y_i, -av_t)))
                ab_in.append(bm_av_part.verts.new(pt_local(u_i, y_i, +av_t)))
                af_out.append(bm_av_part.verts.new(pt_local(u_o, y_o, -av_t)))
                ab_out.append(bm_av_part.verts.new(pt_local(u_o, y_o, +av_t)))
            m = len(af_in) - 1
            for k in range(m):
                for quad in [
                    (af_in[k], af_in[k + 1], af_out[k + 1], af_out[k]),
                    (ab_out[k], ab_out[k + 1], ab_in[k + 1], ab_in[k]),
                    (af_in[k], ab_in[k], ab_in[k + 1], af_in[k + 1]),
                    (af_out[k], af_out[k + 1], ab_out[k + 1], ab_out[k]),
                ]:
                    try:
                        bm_av_part.faces.new(quad)
                    except ValueError:
                        pass
            try:
                bm_av_part.faces.new((af_in[0], af_out[0], ab_out[0], ab_in[0]))
                bm_av_part.faces.new((ab_in[m], ab_out[m], af_out[m], af_in[m]))
            except ValueError:
                pass
            merge_bm(dst, bm_av_part, mat_spandrel)

    merge_bm(dst, bm_sp, mat_spandrel)
    merge_bm(dst, bm_vo, mat_voussoir)
    merge_bm(dst, bm_key, mat_voussoir)
    bm_av.free()

    # Keystone molded top crown cap
    if with_keystone:
        ky_top = min(spring_y + arch_r_out + 0.12, top_y + 0.05)
        kw = max(0.18, r * math.pi / n_seg * 0.65)
        kt = half_t + 0.12
        if axis == "x":
            add_tj_box(dst, cx - kw, cx + kw, ky_top - 0.06, ky_top + 0.02, cz - kt, cz + kt, mat_voussoir)
        else:
            add_tj_box(dst, cx - kt, cx + kt, ky_top - 0.06, ky_top + 0.02, cz - kw, cz + kw, mat_voussoir)


def add_tj_fluted_column(
    dst,
    cx: float,
    y_base: float,
    cz: float,
    height: float,
    r_bot: float = 0.38,
    r_top: float = 0.32,
    mat_idx=MAT_LIMESTONE,
    base_mat=MAT_WEATHERED,
    mat_cap=MAT_FRIEZE,
    flutes: int = 18,
    detail: str = "high",
):
    """
    Museum-grade classical Corinthian column:
      - Molded stepped square plinth,
      - Double Attic torus / scotia lathe base,
      - 18-flute classical entasis shaft,
      - Carved astragal collar,
      - Layered 3D acanthus-leaf fronds around the kalathos bell capital,
      - 4 diagonal Corinthian volute corner scrolls,
      - Concave-profiled molded abacus with fleuron bosses.
    """
    scale = max(0.45, r_bot / 0.38)
    plinth_h = min(0.24 * scale, height * 0.08)
    attic_h = min(0.38 * scale, height * 0.10)
    cap_h = min(0.88 * scale, height * 0.22)
    shaft_y0 = y_base + plinth_h + attic_h
    shaft_y1 = y_base + height - cap_h
    if shaft_y1 <= shaft_y0 + 0.15:
        shaft_y0 = y_base + height * 0.16
        shaft_y1 = y_base + height * 0.80

    # 1. Stepped molded square plinth
    pw = r_bot * 1.40
    add_tj_box(dst, cx - pw, cx + pw, y_base, y_base + plinth_h * 0.78, cz - pw, cz + pw, base_mat, bevel=0.01)
    add_tj_box(
        dst,
        cx - pw * 0.94, cx + pw * 0.94,
        y_base + plinth_h * 0.78, y_base + plinth_h,
        cz - pw * 0.94, cz + pw * 0.94,
        base_mat,
    )

    # 2. Double Attic torus / scotia classical base (watertight lathe)
    ay0 = y_base + plinth_h
    attic_profile = [
        (r_bot * 1.30, ay0),
        (r_bot * 1.34, ay0 + attic_h * 0.16),
        (r_bot * 1.24, ay0 + attic_h * 0.32),
        (r_bot * 1.12, ay0 + attic_h * 0.42),
        (r_bot * 1.05, ay0 + attic_h * 0.56),
        (r_bot * 1.14, ay0 + attic_h * 0.68),
        (r_bot * 1.22, ay0 + attic_h * 0.80),
        (r_bot * 1.12, ay0 + attic_h * 0.92),
        (r_bot * 1.03, shaft_y0),
    ]
    add_tj_lathe(dst, cx, cz, attic_profile, segs=18 if detail == "high" else 14, mat_idx=base_mat)

    # 3. 18-flute classical entasis shaft (capped watertight solid!)
    n_flutes = flutes if detail == "high" else min(flutes, 14)
    n_rad = n_flutes * 2
    bm = bmesh.new()
    v_rings = []
    for k in range(5):
        t = k / 4.0
        y = shaft_y0 + (shaft_y1 - shaft_y0) * t
        entasis = 1.0 + 0.032 * math.sin((t ** 0.85) * math.pi)
        r_mid = (r_bot + (r_top - r_bot) * t) * entasis
        ring = []
        for i in range(n_rad):
            ang = 2.0 * math.pi * i / n_rad
            r = r_mid if (i % 2 == 0) else r_mid * 0.915
            ring.append(bm.verts.new(tj(cx + r * math.cos(ang), y, cz + r * math.sin(ang))))
        v_rings.append(ring)
    for k in range(len(v_rings) - 1):
        for i in range(n_rad):
            ni = (i + 1) % n_rad
            bm.faces.new((v_rings[k][i], v_rings[k][ni], v_rings[k + 1][ni], v_rings[k + 1][i]))
    bm.faces.new(list(reversed(v_rings[0])))
    bm.faces.new(v_rings[-1])
    merge_bm(dst, bm, mat_idx)

    # 4. Carved astragal collar & flared Corinthian kalathos bell
    cy = shaft_y1
    bell_h = cap_h * 0.78
    kalathos_profile = [
        (r_top * 0.98, cy),
        (r_top * 1.14, cy + cap_h * 0.05),
        (r_top * 1.04, cy + cap_h * 0.11),
        (r_top * 1.10, cy + bell_h * 0.45),
        (r_top * 1.28, cy + bell_h * 0.82),
        (r_top * 1.44, cy + bell_h),
    ]
    add_tj_lathe(dst, cx, cz, kalathos_profile, segs=16 if detail == "high" else 12, mat_idx=mat_cap)

    # 5. Layered 3D acanthus-leaf fronds around the bell capital
    n_leaves = 8 if detail == "high" else 6
    tiers = [
        (0.10, 0.50, 1.12, 1.34, 0.0),
        (0.32, 0.78, 1.18, 1.48, math.pi / n_leaves),
    ]
    bm_ac = bmesh.new()
    for (t_y0, t_y1, r_base_m, r_tip_m, ang_off) in tiers:
        ly0 = cy + cap_h * t_y0
        ly_mid = cy + cap_h * (t_y0 + (t_y1 - t_y0) * 0.68)
        ly1 = cy + cap_h * t_y1
        ly_curl = cy + cap_h * (t_y1 - 0.04)
        rb = r_top * r_base_m
        rm = r_top * (0.5 * (r_base_m + r_tip_m))
        rt = r_top * r_tip_m
        half_ang = (math.pi / n_leaves) * 0.68
        for i in range(n_leaves):
            a = ang_off + 2.0 * math.pi * i / n_leaves
            ca, sa = math.cos(a), math.sin(a)
            cl, sl = math.cos(a - half_ang), math.sin(a - half_ang)
            cr, sr = math.cos(a + half_ang), math.sin(a + half_ang)
            in_r = r_top * 0.96
            v_b0 = bm_ac.verts.new(tj(cx + rb * cl, ly0, cz + rb * sl))
            v_b1 = bm_ac.verts.new(tj(cx + rb * cr, ly0, cz + rb * sr))
            v_m0 = bm_ac.verts.new(tj(cx + rm * cl, ly_mid, cz + rm * sl))
            v_m1 = bm_ac.verts.new(tj(cx + rm * cr, ly_mid, cz + rm * sr))
            v_tip = bm_ac.verts.new(tj(cx + rt * ca, ly_curl, cz + rt * sa))
            v_in0 = bm_ac.verts.new(tj(cx + in_r * cl, ly0, cz + in_r * sl))
            v_in1 = bm_ac.verts.new(tj(cx + in_r * cr, ly0, cz + in_r * sr))
            v_top = bm_ac.verts.new(tj(cx + rm * ca, ly1, cz + rm * sa))
            for poly in [
                (v_b0, v_b1, v_m1, v_m0),
                (v_m0, v_m1, v_tip),
                (v_m0, v_tip, v_top),
                (v_tip, v_m1, v_top),
                (v_in1, v_in0, v_b0, v_b1),
                (v_in0, v_top, v_m0, v_b0),
                (v_b1, v_m1, v_top, v_in1),
                (v_in0, v_in1, v_top),
            ]:
                try:
                    bm_ac.faces.new(poly)
                except ValueError:
                    pass
    merge_bm(dst, bm_ac, mat_cap)

    # 6. Four diagonal Corinthian volute corner scrolls
    ab = r_top * 1.48
    vol_y0 = cy + cap_h * 0.62
    vol_y1 = cy + cap_h * 0.84
    vol_r = r_top * 0.28
    for dx in (-1, 1):
        for dz in (-1, 1):
            vx = cx + dx * ab * 0.78
            vz = cz + dz * ab * 0.78
            add_tj_box(
                dst,
                vx - vol_r, vx + vol_r,
                vol_y0, vol_y1,
                vz - vol_r, vz + vol_r,
                mat_cap, bevel=vol_r * 0.25,
            )
            ex = cx + dx * ab * 0.94
            ez = cz + dz * ab * 0.94
            add_tj_cyl(dst, ex, vol_y0 + 0.02, vol_y1 - 0.01, ez, vol_r * 0.55, vol_r * 0.62, 8, mat_cap)

    # 7. Concave-profiled molded Corinthian abacus + central fleuron bosses
    ab_y0 = cy + cap_h * 0.78
    ab_y1 = y_base + height
    ab_in = ab * 0.84
    ab_pts = [
        (cx - ab, cz - ab),
        (cx,      cz - ab_in),
        (cx + ab, cz - ab),
        (cx + ab_in, cz),
        (cx + ab, cz + ab),
        (cx,      cz + ab_in),
        (cx - ab, cz + ab),
        (cx - ab_in, cz),
    ]
    add_tj_quad_prism(dst, ab_pts, ab_y0, ab_y0 + (ab_y1 - ab_y0) * 0.55, mat_cap)
    ab2 = ab * 1.04
    ab2_in = ab_in * 1.04
    ab_pts2 = [
        (cx - ab2, cz - ab2),
        (cx,       cz - ab2_in),
        (cx + ab2, cz - ab2),
        (cx + ab2_in, cz),
        (cx + ab2, cz + ab2),
        (cx,       cz + ab2_in),
        (cx - ab2, cz + ab2),
        (cx - ab2_in, cz),
    ]
    add_tj_quad_prism(dst, ab_pts2, ab_y0 + (ab_y1 - ab_y0) * 0.55, ab_y1, mat_cap)
    fl_s = r_top * 0.22
    fl_y0 = ab_y0 + (ab_y1 - ab_y0) * 0.18
    fl_y1 = ab_y1 - (ab_y1 - ab_y0) * 0.12
    for (fx, fz) in [
        (cx, cz - ab_in - fl_s * 0.4),
        (cx, cz + ab_in + fl_s * 0.4),
        (cx - ab_in - fl_s * 0.4, cz),
        (cx + ab_in + fl_s * 0.4, cz),
    ]:
        add_tj_box(dst, fx - fl_s, fx + fl_s, fl_y0, fl_y1, fz - fl_s, fz + fl_s, mat_cap)


def add_tj_barrel_vault_solid(
    dst,
    axis: str,
    c_across: float,
    a_start: float,
    a_end: float,
    spring_y: float,
    r_inner: float,
    thickness: float = 0.52,
    theta0: float = 0.0,
    theta1: float = math.pi,
    segs: int = 18,
    mat_inner=MAT_VAULT,
    mat_outer=MAT_ROOF_TILE,
):
    """
    Watertight single-manifold thick 3D Roman barrel vault shell spanning [a_start..a_end] along `axis` ('x' or 'z').
    Built as one closed solid with per-face material assignment so inner ceiling faces ALWAYS point inward
    and outer faces ALWAYS point outward!
    """
    a0, a1 = min(a_start, a_end), max(a_start, a_end)
    if a1 - a0 < 0.02 or abs(theta1 - theta0) < 0.02:
        return
    r_out = r_inner + thickness
    bm = bmesh.new()

    def pt(a_val, rad, theta):
        across = c_across + rad * math.cos(theta)
        y_val = spring_y + rad * math.sin(theta)
        return tj(a_val, y_val, across) if axis == "x" else tj(across, y_val, a_val)

    in_0 = [bm.verts.new(pt(a0, r_inner, theta0 + (theta1 - theta0) * (i / segs))) for i in range(segs + 1)]
    in_1 = [bm.verts.new(pt(a1, r_inner, theta0 + (theta1 - theta0) * (i / segs))) for i in range(segs + 1)]
    out_0 = [bm.verts.new(pt(a0, r_out, theta0 + (theta1 - theta0) * (i / segs))) for i in range(segs + 1)]
    out_1 = [bm.verts.new(pt(a1, r_out, theta0 + (theta1 - theta0) * (i / segs))) for i in range(segs + 1)]

    for i in range(segs):
        f_in = bm.faces.new((in_0[i], in_1[i], in_1[i + 1], in_0[i + 1]))
        f_in.material_index = mat_inner

        f_out = bm.faces.new((out_0[i], out_0[i + 1], out_1[i + 1], out_1[i]))
        f_out.material_index = mat_outer

        f_end0 = bm.faces.new((in_0[i], in_0[i + 1], out_0[i + 1], out_0[i]))
        f_end0.material_index = mat_inner

        f_end1 = bm.faces.new((in_1[i + 1], in_1[i], out_1[i], out_1[i + 1]))
        f_end1.material_index = mat_inner

    f_h0 = bm.faces.new((in_0[0], out_0[0], out_1[0], in_1[0]))
    f_h0.material_index = mat_inner
    f_h1 = bm.faces.new((in_1[segs], out_1[segs], out_0[segs], in_0[segs]))
    f_h1.material_index = mat_inner

    merge_bm_multimat(dst, bm)


def add_tj_vault_rib(
    dst,
    axis: str,
    c_across: float,
    pos_along: float,
    spring_y: float,
    r_inner: float,
    rib_w: float = 0.56,
    rib_d: float = 0.30,
    theta0: float = 0.0,
    theta1: float = math.pi,
    segs: int = 14,
    mat_idx=MAT_LIMESTONE,
    stepped: bool = True,
):
    """Adds a projecting stepped Bath-stone transverse arch rib hugging the underside of a barrel vault."""
    if stepped:
        add_tj_barrel_vault_solid(
            dst, axis, c_across,
            pos_along - rib_w * 0.50, pos_along + rib_w * 0.50,
            spring_y, r_inner - rib_d * 0.55, thickness=rib_d * 0.55 + 0.12,
            theta0=theta0, theta1=theta1, segs=segs,
            mat_inner=mat_idx, mat_outer=mat_idx,
        )
        add_tj_barrel_vault_solid(
            dst, axis, c_across,
            pos_along - rib_w * 0.32, pos_along + rib_w * 0.32,
            spring_y, r_inner - rib_d, thickness=rib_d * 0.52,
            theta0=theta0, theta1=theta1, segs=segs,
            mat_inner=MAT_FRIEZE if mat_idx == MAT_LIMESTONE else mat_idx,
            mat_outer=mat_idx,
        )
    else:
        add_tj_barrel_vault_solid(
            dst, axis, c_across,
            pos_along - rib_w * 0.5, pos_along + rib_w * 0.5,
            spring_y, r_inner - rib_d, thickness=rib_d + 0.08,
            theta0=theta0, theta1=theta1, segs=segs,
            mat_inner=mat_idx, mat_outer=mat_idx,
        )


def add_tj_coffered_barrel_vault(
    dst,
    axis: str,
    c_across: float,
    a_start: float,
    a_end: float,
    spring_y: float,
    r_inner: float,
    thickness: float = 0.58,
    theta0: float = 0.0,
    theta1: float = math.pi,
    segs_arc: int = 16,
    n_bays: int = 7,
    coffers_per_bay: int = 2,
    coffer_arc_rows: int = 5,
    coffer_depth: float = 0.16,
    rib_positions=None,
    mat_vault=MAT_VAULT,
    mat_rib=MAT_LIMESTONE,
    mat_outer=MAT_ROOF_TILE,
):
    """
    Solid thick barrel vault with REAL 3D RECESSED GEOMETRIC COFFERS:
      - Watertight backing vault shell spanning [r_inner + coffer_depth .. r_inner + thickness],
      - Raised 3D longitudinal purlin beams + transverse coffer cross-ribs projecting inward
        to `r_inner`, carving true 3D recessed coffer pockets across the entire vault,
      - Optional heavy stepped Bath-stone transverse structural ribs at `rib_positions`.
    """
    a0, a1 = min(a_start, a_end), max(a_start, a_end)
    span = a1 - a0
    if span < 0.2 or abs(theta1 - theta0) < 0.1:
        return

    r_back = r_inner + coffer_depth
    shell_t = max(0.24, thickness - coffer_depth)
    add_tj_barrel_vault_solid(
        dst, axis, c_across, a0, a1, spring_y,
        r_inner=r_back, thickness=shell_t,
        theta0=theta0, theta1=theta1, segs=segs_arc,
        mat_inner=mat_vault, mat_outer=mat_outer,
    )

    dtheta_total = theta1 - theta0
    row_dtheta = dtheta_total / max(1, coffer_arc_rows)
    purlin_half_dtheta = min(row_dtheta * 0.16, 0.055)
    for r_idx in range(coffer_arc_rows + 1):
        th_c = theta0 + r_idx * row_dtheta
        th_a = max(theta0, th_c - purlin_half_dtheta)
        th_b = min(theta1, th_c + purlin_half_dtheta)
        if th_b - th_a > 0.004:
            add_tj_barrel_vault_solid(
                dst, axis, c_across, a0, a1, spring_y,
                r_inner=r_inner, thickness=coffer_depth + 0.03,
                theta0=th_a, theta1=th_b, segs=1,
                mat_inner=mat_vault, mat_outer=mat_vault,
            )

    n_cols = max(1, n_bays * coffers_per_bay)
    col_step = span / n_cols
    rib_w_coffer = min(col_step * 0.22, 0.34)
    for c_idx in range(n_cols + 1):
        pos = a0 + c_idx * col_step
        c_lo = max(a0, pos - rib_w_coffer * 0.5)
        c_hi = min(a1, pos + rib_w_coffer * 0.5)
        if c_hi - c_lo > 0.02:
            add_tj_barrel_vault_solid(
                dst, axis, c_across, c_lo, c_hi, spring_y,
                r_inner=r_inner, thickness=coffer_depth + 0.03,
                theta0=theta0, theta1=theta1, segs=max(10, segs_arc - 4),
                mat_inner=mat_vault, mat_outer=mat_vault,
            )

    if rib_positions:
        for rx in rib_positions:
            add_tj_vault_rib(
                dst, axis, c_across, rx, spring_y, r_inner,
                rib_w=0.56, rib_d=0.28, theta0=theta0, theta1=theta1,
                segs=max(12, segs_arc - 2), mat_idx=mat_rib, stepped=True,
            )


def add_tj_half_dome_apse(
    dst,
    cx: float,
    cz: float,
    open_dir: str,
    radius: float,
    wall_h: float,
    wall_t: float = 0.45,
    floor_y: float = 0.0,
    with_bench: bool = True,
    with_ribs: bool = True,
    with_roof_cap: bool = True,
    mat_wall=MAT_OPUS_RED,
    mat_trim=MAT_LIMESTONE,
):
    """
    Watertight museum-grade semicircular Roman apsidal exedra:
      - Flagstone floor, molded plinth dado + chair rail, red opus signinum interior wall,
      - Exterior Bath-stone drum parapet with 3 carved vertical stone buttress pilasters,
      - Carved interior cornice ring with 3D dentils,
      - Real 3D ribbed/coffered inner half-dome (strictly inward normals!) + watertight outer dome,
      - Curved Bath-stone stibadium bench with beveled lip & carved scroll supports,
      - Ridged conical terracotta roof cap with radiating 3D imbrex ribs & turned apex finial!
    open_dir: direction the apse OPENS toward ('+z' projects North, '-z' projects South,
              '+x' projects West, '-x' projects East).
    """
    if open_dir == "+z":      # projects North (-Z)
        a0, a1 = math.pi, 2.0 * math.pi
    elif open_dir == "-z":    # projects South (+Z)
        a0, a1 = 0.0, math.pi
    elif open_dir == "-x":    # projects East (+X)
        a0, a1 = -0.5 * math.pi, 0.5 * math.pi
    else:                     # projects West (-X)
        a0, a1 = 0.5 * math.pi, 1.5 * math.pi

    segs = 12

    # 1. Semicircular flagstone floor slab
    pts = [(cx, cz)]
    for i in range(segs + 1):
        ang = a0 + (a1 - a0) * (i / segs)
        pts.append((cx + (radius + wall_t) * math.cos(ang), cz + (radius + wall_t) * math.sin(ang)))
    add_tj_quad_prism(dst, pts, floor_y - 0.28, floor_y, MAT_FLAGSTONE)

    # 2. Molded plinth dado, red opus signinum upper wall, exterior stone drum shell & buttress pilasters
    add_tj_annular_ring(dst, cx, cz, floor_y, floor_y + 0.94, radius, radius + 0.14, segs, a0, a1, MAT_WEATHERED)
    add_tj_annular_ring(dst, cx, cz, floor_y + 0.92, floor_y + 1.03, radius - 0.06, radius + 0.14, segs, a0, a1, MAT_FRIEZE)
    add_tj_annular_ring(dst, cx, cz, floor_y + 0.95, wall_h, radius, radius + 0.14, segs, a0, a1, mat_wall)
    drum_top_y = wall_h + radius * 0.46 if with_roof_cap else wall_h + 0.35
    add_tj_annular_ring(dst, cx, cz, floor_y, floor_y + 0.42, radius + 0.12, radius + wall_t + 0.07, segs, a0, a1, MAT_WEATHERED)
    add_tj_annular_ring(dst, cx, cz, floor_y + 0.42, drum_top_y, radius + 0.12, radius + wall_t, segs, a0, a1, mat_trim)
    add_tj_annular_ring(dst, cx, cz, drum_top_y - 0.24, drum_top_y + 0.04, radius + wall_t - 0.04, radius + wall_t + 0.14, segs, a0, a1, MAT_FRIEZE)
    for frac in (0.22, 0.50, 0.78):
        pa = a0 + (a1 - a0) * frac
        add_tj_annular_ring(
            dst, cx, cz, floor_y + 0.42, drum_top_y - 0.20,
            radius + wall_t - 0.02, radius + wall_t + 0.11, 1, pa - 0.08, pa + 0.08, mat_trim,
        )

    # 3. Carved interior cornice ring with 3D dentils at half-dome springing
    add_tj_annular_ring(dst, cx, cz, wall_h - 0.22, wall_h - 0.11, radius - 0.07, radius + 0.12, segs, a0, a1, MAT_FRIEZE)
    add_tj_annular_ring(dst, cx, cz, wall_h - 0.04, wall_h + 0.08, radius - 0.14, radius + 0.14, segs, a0, a1, MAT_FRIEZE)
    n_dent = 9
    for i in range(n_dent):
        da = a0 + (a1 - a0) * ((i + 0.5) / n_dent)
        add_tj_annular_ring(
            dst, cx, cz, wall_h - 0.12, wall_h - 0.04,
            radius - 0.12, radius - 0.01, 1, da - 0.050, da + 0.050, MAT_FRIEZE,
        )

    # 4. Curved Bath-stone stibadium bench with beveled lip & carved scroll leg supports
    if with_bench:
        b_a0, b_a1 = a0 + 0.12, a1 - 0.12
        add_tj_annular_ring(dst, cx, cz, floor_y + 0.43, floor_y + 0.53, radius - 0.58, radius - 0.01, segs, b_a0, b_a1, mat_trim)
        add_tj_annular_ring(dst, cx, cz, floor_y, floor_y + 0.11, radius - 0.48, radius - 0.01, segs, b_a0 + 0.02, b_a1 - 0.02, MAT_WEATHERED)
        n_legs = 4
        for i in range(n_legs):
            la = b_a0 + (b_a1 - b_a0) * (i / (n_legs - 1))
            add_tj_annular_ring(dst, cx, cz, floor_y + 0.10, floor_y + 0.24, radius - 0.54, radius - 0.04, 1, la - 0.052, la + 0.052, MAT_WEATHERED)
            add_tj_annular_ring(dst, cx, cz, floor_y + 0.24, floor_y + 0.43, radius - 0.48, radius - 0.04, 1, la - 0.044, la + 0.044, MAT_FRIEZE)

    # 5. Watertight closed thick 3D hemispherical half-dome shell (strictly inward inner & outward outer normals!)
    v_steps = 5
    r_in = radius
    r_out = radius + (0.16 if with_roof_cap else wall_t)
    outer_dome_mat = mat_trim if with_roof_cap else MAT_ROOF_TILE
    bm_dome = bmesh.new()
    # Grid [v=0..v_steps-1][u=0..segs], plus single apex poles at v=v_steps for clean manifold closure!
    in_grid = []
    out_grid = []
    for v in range(v_steps):
        p = (0.5 * math.pi) * (v / v_steps)
        cp, sp = math.cos(p), math.sin(p)
        row_i, row_o = [], []
        for u in range(segs + 1):
            ua = a0 + (a1 - a0) * (u / segs)
            cu, su = math.cos(ua), math.sin(ua)
            row_i.append(bm_dome.verts.new(tj(cx + r_in * cp * cu, wall_h + r_in * sp, cz + r_in * cp * su)))
            row_o.append(bm_dome.verts.new(tj(cx + r_out * cp * cu, wall_h + r_out * sp, cz + r_out * cp * su)))
        in_grid.append(row_i)
        out_grid.append(row_o)
    pole_i = bm_dome.verts.new(tj(cx, wall_h + r_in, cz))
    pole_o = bm_dome.verts.new(tj(cx, wall_h + r_out, cz))

    # Inner & outer spherical bands
    for v in range(v_steps - 1):
        for u in range(segs):
            fi = bm_dome.faces.new((in_grid[v][u], in_grid[v + 1][u], in_grid[v + 1][u + 1], in_grid[v][u + 1]))
            fi.material_index = mat_wall
            fo = bm_dome.faces.new((out_grid[v][u], out_grid[v][u + 1], out_grid[v + 1][u + 1], out_grid[v + 1][u]))
            fo.material_index = outer_dome_mat
    # Top polar triangles meeting cleanly at single apex poles
    for u in range(segs):
        fi = bm_dome.faces.new((in_grid[v_steps - 1][u], pole_i, in_grid[v_steps - 1][u + 1]))
        fi.material_index = mat_wall
        fo = bm_dome.faces.new((out_grid[v_steps - 1][u], out_grid[v_steps - 1][u + 1], pole_o))
        fo.material_index = outer_dome_mat
    # Bottom rim closure connecting inner and outer springing rings
    for u in range(segs):
        fb = bm_dome.faces.new((in_grid[0][u], in_grid[0][u + 1], out_grid[0][u + 1], out_grid[0][u]))
        fb.material_index = mat_trim
    # Front arch face rim closure at u=0 and u=segs up to the apex poles
    for v in range(v_steps - 1):
        fl = bm_dome.faces.new((in_grid[v][0], out_grid[v][0], out_grid[v + 1][0], in_grid[v + 1][0]))
        fl.material_index = mat_trim
        fr = bm_dome.faces.new((out_grid[v][segs], in_grid[v][segs], in_grid[v + 1][segs], out_grid[v + 1][segs]))
        fr.material_index = mat_trim
    fl_top = bm_dome.faces.new((in_grid[v_steps - 1][0], out_grid[v_steps - 1][0], pole_o, pole_i))
    fl_top.material_index = mat_trim
    fr_top = bm_dome.faces.new((out_grid[v_steps - 1][segs], in_grid[v_steps - 1][segs], pole_i, pole_o))
    fr_top.material_index = mat_trim

    merge_bm_multimat(dst, bm_dome)

    # 6. Real 3D ribbed / coffered inner half-dome (5 radiating shell ribs + 2 concentric ring bands)
    if with_ribs:
        rib_r_in = r_in - 0.10
        rib_r_out = r_in + 0.04
        for frac in (0.14, 0.32, 0.50, 0.68, 0.86):
            ua = a0 + (a1 - a0) * frac
            du = 0.042
            c_l, s_l = math.cos(ua - du), math.sin(ua - du)
            c_r, s_r = math.cos(ua + du), math.sin(ua + du)
            bm_r = bmesh.new()
            v_il, v_ir, v_ol, v_or = [], [], [], []
            for v in range(v_steps):
                p = (0.5 * math.pi) * (v / v_steps)
                cp, sp = math.cos(p), math.sin(p)
                v_il.append(bm_r.verts.new(tj(cx + rib_r_in * cp * c_l,  wall_h + rib_r_in * sp,  cz + rib_r_in * cp * s_l)))
                v_ir.append(bm_r.verts.new(tj(cx + rib_r_in * cp * c_r,  wall_h + rib_r_in * sp,  cz + rib_r_in * cp * s_r)))
                v_ol.append(bm_r.verts.new(tj(cx + rib_r_out * cp * c_l, wall_h + rib_r_out * sp, cz + rib_r_out * cp * s_l)))
                v_or.append(bm_r.verts.new(tj(cx + rib_r_out * cp * c_r, wall_h + rib_r_out * sp, cz + rib_r_out * cp * s_r)))
            for v in range(v_steps - 1):
                for q in [
                    (v_il[v], v_il[v + 1], v_ir[v + 1], v_ir[v]),
                    (v_ol[v], v_or[v], v_or[v + 1], v_ol[v + 1]),
                    (v_il[v], v_ol[v], v_ol[v + 1], v_il[v + 1]),
                    (v_ir[v], v_ir[v + 1], v_or[v + 1], v_or[v]),
                ]:
                    try:
                        bm_r.faces.new(q)
                    except ValueError:
                        pass
            try:
                bm_r.faces.new((v_il[0], v_ir[0], v_or[0], v_ol[0]))
                bm_r.faces.new((v_ir[-1], v_il[-1], v_ol[-1], v_or[-1]))
            except ValueError:
                pass
            merge_bm(dst, bm_r, MAT_FRIEZE)
        for phi_frac in (0.36, 0.68):
            phi = 0.5 * math.pi * phi_frac
            ry = wall_h + r_in * math.sin(phi)
            rr = r_in * math.cos(phi)
            add_tj_annular_ring(dst, cx, cz, ry - 0.055, ry + 0.055, max(0.25, rr - 0.10), rr + 0.03, 10, a0, a1, MAT_FRIEZE)

    # 7. Ridged conical terracotta roof cap cleanly enclosing the half-dome + radiating 3D imbrex ribs & finial
    if with_roof_cap:
        roof_eave_y = drum_top_y + 0.06
        roof_apex_y = wall_h + radius * 1.18 + 0.36
        roof_r = radius + wall_t + 0.28
        roof_t = 0.18
        bm_rf = bmesh.new()
        apex_top = bm_rf.verts.new(tj(cx, roof_apex_y, cz))
        apex_bot = bm_rf.verts.new(tj(cx, roof_apex_y - roof_t, cz))
        ring_t, ring_b = [], []
        for i in range(segs + 1):
            ang = a0 + (a1 - a0) * (i / segs)
            ca, sa = math.cos(ang), math.sin(ang)
            ring_t.append(bm_rf.verts.new(tj(cx + roof_r * ca, roof_eave_y, cz + roof_r * sa)))
            ring_b.append(bm_rf.verts.new(tj(cx + roof_r * ca, roof_eave_y - roof_t, cz + roof_r * sa)))
        for i in range(segs):
            bm_rf.faces.new((apex_top, ring_t[i + 1], ring_t[i]))
            bm_rf.faces.new((apex_bot, ring_b[i], ring_b[i + 1]))
            bm_rf.faces.new((ring_t[i], ring_t[i + 1], ring_b[i + 1], ring_b[i]))
        bm_rf.faces.new((apex_top, ring_t[0], ring_b[0], apex_bot))
        bm_rf.faces.new((apex_bot, ring_b[segs], ring_t[segs], apex_top))
        merge_bm(dst, bm_rf, MAT_ROOF_TILE)

        n_imb = 5
        for i in range(n_imb):
            ang = a0 + (a1 - a0) * ((i + 0.5) / n_imb)
            ca, sa = math.cos(ang), math.sin(ang)
            p_top = (cx + 0.14 * ca, roof_apex_y + 0.02, cz + 0.14 * sa)
            p_eave = (cx + (roof_r + 0.04) * ca, roof_eave_y + 0.04, cz + (roof_r + 0.04) * sa)
            add_tj_beam_3d(dst, p_top, p_eave, 0.065, 0.055, MAT_ROOF_TILE)

        mid_a = 0.5 * (a0 + a1)
        fx = cx + 0.22 * math.cos(mid_a)
        fz = cz + 0.22 * math.sin(mid_a)
        fin_y = roof_apex_y - 0.10
        add_tj_lathe(
            dst, fx, fz,
            [
                (0.18, fin_y),
                (0.11, fin_y + 0.18),
                (0.14, fin_y + 0.32),
                (0.01, fin_y + 0.48),
            ],
            segs=8, mat_idx=MAT_FRIEZE,
        )


def add_tj_tiled_roof_slope(
    dst,
    x0: float,
    x1: float,
    z0: float,
    z1: float,
    y0: float,
    y1: float,
    slope_axis: str = "z",
    thickness: float = 0.26,
    imbrex_spacing: float = 0.55,
    with_rafters: bool = True,
    rafter_spacing: float = 1.20,
    with_eaves: bool = True,
    with_ridge: bool = False,
    mat_tile=MAT_ROOF_TILE,
    mat_eaves=MAT_LIMESTONE,
    mat_wood=MAT_WOOD,
):
    """
    Authentic 3D Roman tegulae & imbrices pitched roof slope:
      - Base watertight sloped tegulae roof deck,
      - Real 3D raised arched imbrex ridge rows spaced every `imbrex_spacing` (~0.55m),
      - Overhanging carved stone eaves fascia molding at the low edge,
      - Projecting exposed cedar timber rafter tails underneath the eaves,
      - Optional heavy half-round terracotta ridge tiles crowning the high apex edge.

    slope_axis == 'z': height slopes along Z from y0 (at z0) to y1 (at z1).
    slope_axis == 'x': height slopes along X from y0 (at x0) to y1 (at x1).
    """
    ax0, ax1 = min(x0, x1), max(x0, x1)
    az0, az1 = min(z0, z1), max(z0, z1)

    if slope_axis == "z":
        y_lo_z = y0 if z0 <= z1 else y1
        y_hi_z = y1 if z0 <= z1 else y0
        add_tj_sloped_roof_slab(dst, ax0, ax1, az0, az1, y_lo_z, y_hi_z, thickness, mat_tile)
        run_lo, run_hi = ax0, ax1
        slope_a, slope_b = az0, az1
        ya, yb = y_lo_z, y_hi_z
    else:
        y_lo_x = y0 if x0 <= x1 else y1
        y_hi_x = y1 if x0 <= x1 else y0
        add_tj_sloped_roof_x(dst, ax0, ax1, az0, az1, y_lo_x, y_hi_x, thickness, mat_tile)
        run_lo, run_hi = az0, az1
        slope_a, slope_b = ax0, ax1
        ya, yb = y_lo_x, y_hi_x

    run_len = run_hi - run_lo
    slope_span = slope_b - slope_a
    if run_len < 0.1 or slope_span < 0.1:
        return

    if ya <= yb:
        s_eave, y_eave = slope_a, ya
        s_ridge, y_ridge = slope_b, yb
        eave_dir = -1.0
    else:
        s_eave, y_eave = slope_b, yb
        s_ridge, y_ridge = slope_a, ya
        eave_dir = +1.0

    # Real 3D raised half-round/arched imbrex tile rows running down the slope
    n_imbrices = max(2, int(round(run_len / max(0.32, imbrex_spacing))))
    imb_w = 0.085
    imb_h = 0.095
    bm_imb = bmesh.new()

    def roof_pt(run_u, slope_s, y_off):
        t = (slope_s - slope_a) / slope_span
        y_surf = ya + (yb - ya) * t + y_off
        return tj(run_u, y_surf, slope_s) if slope_axis == "z" else tj(slope_s, y_surf, run_u)

    for i in range(n_imbrices + 1):
        u = run_lo + (i / n_imbrices) * run_len
        if i == 0:
            u += imb_w
        elif i == n_imbrices:
            u -= imb_w
        s0, s1 = slope_a, slope_b
        p0 = bm_imb.verts.new(roof_pt(u - imb_w,        s0, -0.02))
        p1 = bm_imb.verts.new(roof_pt(u - imb_w * 0.45, s0,  imb_h))
        p2 = bm_imb.verts.new(roof_pt(u + imb_w * 0.45, s0,  imb_h))
        p3 = bm_imb.verts.new(roof_pt(u + imb_w,        s0, -0.02))
        q0 = bm_imb.verts.new(roof_pt(u - imb_w,        s1, -0.02))
        q1 = bm_imb.verts.new(roof_pt(u - imb_w * 0.45, s1,  imb_h))
        q2 = bm_imb.verts.new(roof_pt(u + imb_w * 0.45, s1,  imb_h))
        q3 = bm_imb.verts.new(roof_pt(u + imb_w,        s1, -0.02))
        for quad in [
            (p0, p1, q1, q0),
            (p1, p2, q2, q1),
            (p2, p3, q3, q2),
            (p3, p0, q0, q3),
            (p3, p2, p1, p0),
            (q0, q1, q2, q3),
        ]:
            try:
                bm_imb.faces.new(quad)
            except ValueError:
                pass
    merge_bm(dst, bm_imb, mat_tile)

    if with_eaves:
        ec0 = s_eave - eave_dir * 0.34
        ec1 = s_eave + eave_dir * 0.04
        c_lo, c_hi = min(ec0, ec1), max(ec0, ec1)
        if slope_axis == "z":
            add_tj_box(dst, run_lo, run_hi, y_eave - thickness - 0.14, y_eave - thickness + 0.04, c_lo, c_hi, mat_eaves)
        else:
            add_tj_box(dst, c_lo, c_hi, y_eave - thickness - 0.14, y_eave - thickness + 0.04, run_lo, run_hi, mat_eaves)

    if with_rafters and run_len >= 0.8:
        n_raf = max(2, int(round(run_len / max(0.65, rafter_spacing))))
        raf_in = s_eave - eave_dir * min(1.05, slope_span * 0.35)
        raf_out = s_eave + eave_dir * 0.14
        t_in = (raf_in - slope_a) / slope_span
        t_out = (raf_out - slope_a) / slope_span
        y_rin = ya + (yb - ya) * t_in - thickness - 0.06
        y_rout = ya + (yb - ya) * t_out - thickness - 0.06
        for i in range(n_raf):
            u = run_lo + ((i + 0.5) / n_raf) * run_len
            if slope_axis == "z":
                add_tj_beam_3d(dst, (u, y_rin, raf_in), (u, y_rout, raf_out), 0.065, 0.08, mat_wood)
            else:
                add_tj_beam_3d(dst, (raf_in, y_rin, u), (raf_out, y_rout, u), 0.065, 0.08, mat_wood)

    if with_ridge:
        rw = 0.22
        rh = 0.20
        bm_rg = bmesh.new()
        profile_s = [(-rw, -0.04), (-rw * 0.72, rh * 0.65), (0.0, rh), (rw * 0.72, rh * 0.65), (rw, -0.04)]
        ring0, ring1 = [], []
        for (ds, dy) in profile_s:
            if slope_axis == "z":
                ring0.append(bm_rg.verts.new(tj(run_lo - 0.04, y_ridge + dy, s_ridge + ds)))
                ring1.append(bm_rg.verts.new(tj(run_hi + 0.04, y_ridge + dy, s_ridge + ds)))
            else:
                ring0.append(bm_rg.verts.new(tj(s_ridge + ds, y_ridge + dy, run_lo - 0.04)))
                ring1.append(bm_rg.verts.new(tj(s_ridge + ds, y_ridge + dy, run_hi + 0.04)))
        n_p = len(profile_s)
        for i in range(n_p):
            ni = (i + 1) % n_p
            bm_rg.faces.new((ring0[i], ring0[ni], ring1[ni], ring1[i]))
        bm_rg.faces.new(list(reversed(ring0)))
        bm_rg.faces.new(ring1)
        merge_bm(dst, bm_rg, mat_tile)


def add_tj_carved_baluster(dst, x: float, y0: float, y1: float, z: float, scale: float = 1.0, segs: int = 8, mat_idx=MAT_LIMESTONE):
    """
    Turned classical Roman vase-profile Bath-stone baluster:
      square molded plinth -> bulbous urn belly -> slim neck -> collar bead -> square abacus cap.
    """
    h = y1 - y0
    if h < 0.2:
        return
    pw = 0.115 * scale
    pl_h = h * 0.14
    cap_h = h * 0.12
    add_tj_box(dst, x - pw, x + pw, y0, y0 + pl_h, z - pw, z + pw, MAT_WEATHERED)
    add_tj_box(dst, x - pw, x + pw, y1 - cap_h, y1, z - pw, z + pw, MAT_FRIEZE)
    vy0 = y0 + pl_h
    vh = h - pl_h - cap_h
    profile = [
        (0.088 * scale, vy0),
        (0.056 * scale, vy0 + vh * 0.15),
        (0.106 * scale, vy0 + vh * 0.40),
        (0.048 * scale, vy0 + vh * 0.72),
        (0.072 * scale, vy0 + vh * 0.86),
        (0.094 * scale, vy0 + vh),
    ]
    add_tj_lathe(dst, x, z, profile, segs=segs, mat_idx=mat_idx)


def add_tj_wall_niche(
    dst,
    x: float,
    y0: float,
    z: float,
    facing: str,
    w: float = 1.2,
    h: float = 2.3,
    d: float = 0.36,
    mat_main=MAT_LIMESTONE,
    mat_trim=MAT_FRIEZE,
    mat_back=MAT_OPUS_RED,
):
    """
    Sculpted classical architectural wall aedicula niche mounted cleanly against a wall face:
      - Molded projecting sill shelf,
      - Red opus signinum recessed back panel (proud of wall face so zero z-fighting),
      - Flanking side cheeks + miniature classical colonnettes with bases & capitals,
      - Semicircular fluted shell hood arch,
      - Molded entablature & crisp triangular classical pediment!

    (x, y0, z) lies on the wall surface at the bottom center of the niche;
    `facing` ('+z', '-z', '+x', '-x') is the direction the niche OPENS toward.
    """
    if facing == "+z":
        fx, fz, tx, tz = 0.0, 1.0, 1.0, 0.0
    elif facing == "-z":
        fx, fz, tx, tz = 0.0, -1.0, -1.0, 0.0
    elif facing == "+x":
        fx, fz, tx, tz = 1.0, 0.0, 0.0, -1.0
    else:  # '-x'
        fx, fz, tx, tz = -1.0, 0.0, 0.0, 1.0

    def local_box(u0, u1, ay0, ay1, d0, d1, mat_i):
        c0x = x + tx * u0 + fx * d0
        c1x = x + tx * u1 + fx * d1
        c0z = z + tz * u0 + fz * d0
        c1z = z + tz * u1 + fz * d1
        add_tj_box(dst, min(c0x, c1x), max(c0x, c1x), ay0, ay1, min(c0z, c1z), max(c0z, c1z), mat_i)

    hw = w * 0.5
    sill_h = 0.22
    col_r = 0.075
    arch_r = hw - 0.14
    arch_spring = y0 + h - arch_r - 0.12

    local_box(-hw - 0.12, hw + 0.12, y0, y0 + sill_h * 0.55, 0.0, d + 0.02, MAT_WEATHERED)
    local_box(-hw - 0.16, hw + 0.16, y0 + sill_h * 0.55, y0 + sill_h, 0.0, d + 0.07, mat_trim)
    local_box(-hw + 0.08, hw - 0.08, y0 + sill_h, y0 + h, 0.015, 0.07, mat_back)

    for sgn in (-1.0, 1.0):
        u_in = sgn * (hw - 0.14)
        u_out = sgn * (hw + 0.04)
        local_box(min(u_in, u_out), max(u_in, u_out), y0 + sill_h, y0 + h, 0.0, d * 0.72, mat_main)
        col_u = sgn * (hw - 0.02)
        cx_c = x + tx * col_u + fx * (d * 0.78)
        cz_c = z + tz * col_u + fz * (d * 0.78)
        add_tj_box(dst, cx_c - 0.10, cx_c + 0.10, y0 + sill_h, y0 + sill_h + 0.11, cz_c - 0.10, cz_c + 0.10, MAT_WEATHERED)
        add_tj_cyl(dst, cx_c, y0 + sill_h + 0.11, y0 + h - 0.22, cz_c, col_r, col_r * 0.88, 8, mat_main)
        add_tj_cyl(dst, cx_c, y0 + h - 0.22, y0 + h - 0.07, cz_c, col_r * 0.90, col_r * 1.45, 8, mat_trim)
        add_tj_box(dst, cx_c - 0.11, cx_c + 0.11, y0 + h - 0.07, y0 + h, cz_c - 0.11, cz_c + 0.11, mat_trim)

    n_ribs = 5
    for i in range(n_ribs):
        ang = math.pi * (0.15 + 0.70 * (i / (n_ribs - 1)))
        u_end = -arch_r * math.cos(ang)
        y_end = arch_spring + arch_r * math.sin(ang)
        p0 = (x + fx * 0.08, arch_spring, z + fz * 0.08)
        p1 = (x + tx * u_end + fx * (d * 0.65), y_end, z + tz * u_end + fz * (d * 0.65))
        add_tj_beam_3d(dst, p0, p1, 0.032, 0.032, mat_trim)

    arch_axis = "x" if facing in ("+z", "-z") else "z"
    add_tj_arch_bay(
        dst,
        x + fx * (d * 0.36), z + fz * (d * 0.36),
        arch_axis,
        span_clear=arch_r * 2.0,
        thickness=d * 0.68,
        spring_y=arch_spring,
        top_y=y0 + h,
        segs=7,
        mat_spandrel=mat_main,
        mat_voussoir=mat_trim,
        with_keystone=True,
        with_archivolt=False,
        arch_depth=0.14,
    )

    ent_y0 = y0 + h
    ent_y1 = ent_y0 + 0.16
    local_box(-hw - 0.14, hw + 0.14, ent_y0, ent_y0 + 0.08, 0.0, d + 0.05, mat_main)
    local_box(-hw - 0.18, hw + 0.18, ent_y0 + 0.08, ent_y1, 0.0, d + 0.11, mat_trim)

    ped_h = w * 0.34
    ped_hw = hw + 0.18
    bm_p = bmesh.new()
    v_f0 = bm_p.verts.new(tj(x + tx * (-ped_hw) + fx * (d + 0.06), ent_y1,         z + tz * (-ped_hw) + fz * (d + 0.06)))
    v_f1 = bm_p.verts.new(tj(x + tx * ( ped_hw) + fx * (d + 0.06), ent_y1,         z + tz * ( ped_hw) + fz * (d + 0.06)))
    v_f2 = bm_p.verts.new(tj(x + fx * (d + 0.06),                  ent_y1 + ped_h, z + fz * (d + 0.06)))
    v_b0 = bm_p.verts.new(tj(x + tx * (-ped_hw),                   ent_y1,         z + tz * (-ped_hw)))
    v_b1 = bm_p.verts.new(tj(x + tx * ( ped_hw),                   ent_y1,         z + tz * ( ped_hw)))
    v_b2 = bm_p.verts.new(tj(x,                                    ent_y1 + ped_h, z))
    for poly in [
        (v_f0, v_f1, v_f2),
        (v_b1, v_b0, v_b2),
        (v_b0, v_f0, v_f1, v_b1),
        (v_b1, v_f1, v_f2, v_b2),
        (v_b2, v_f2, v_f0, v_b0),
    ]:
        try:
            bm_p.faces.new(poly)
        except ValueError:
            pass
    merge_bm(dst, bm_p, mat_main)

    d_rk = d + 0.11
    p_apex = (x + fx * d_rk, ent_y1 + ped_h + 0.04, z + fz * d_rk)
    p_l = (x + tx * (-ped_hw - 0.05) + fx * d_rk, ent_y1 + 0.02, z + tz * (-ped_hw - 0.05) + fz * d_rk)
    p_r = (x + tx * ( ped_hw + 0.05) + fx * d_rk, ent_y1 + 0.02, z + tz * ( ped_hw + 0.05) + fz * d_rk)
    add_tj_beam_3d(dst, p_l, p_apex, 0.075, 0.05, mat_trim)
    add_tj_beam_3d(dst, p_apex, p_r, 0.075, 0.05, mat_trim)


# ==============================================================================
# UV Projection & Clean Finalize / GLB Export
# ==============================================================================

def apply_world_uvs(mesh, special_uv_rules=None):
    """
    Applies crisp world-scale triplanar UVs plus exact planar [0..1] UVs for special
    hero materials (Bath Gorgon Pediment, Hippocamp Mosaic) and waterline V-bias
    for Sacred Spring sinter stone.
    """
    uv_layer = mesh.uv_layers.get("UVMap") or mesh.uv_layers.new(name="UVMap")
    mesh.uv_layers.active = uv_layer
    verts = mesh.vertices
    mats = mesh.materials

    mat_scales = {
        "BathLimestone": 0.34,
        "BathWeatheredStone": 0.36,
        "BathFlagstone": 0.34,
        "BathMendipLead": 0.32,
        "BathOpusSigninum": 0.38,
        "BathSinterStone": 0.40,
        "BathCofferedVault": 0.32,
        "BathTerracottaRoof": 0.42,
        "BathCarvedFrieze": 0.45,
        "BathSootBrick": 0.44,
        "AntiqueBronze": 0.65,
        "GildedGold": 0.65,
        "BathCedarWood": 0.55,
    }

    for poly in mesh.polygons:
        m_name = mats[poly.material_index].name if poly.material_index < len(mats) else ""

        # Exact orthographic UV mapping for Bath Gorgon Pediment (faces +X on Temple East front)
        if m_name == "BathGorgonPediment" and special_uv_rules and "gorgon" in special_uv_rules:
            z_min, z_max, y_base, y_apex = special_uv_rules["gorgon"]
            for li in poly.loop_indices:
                co = verts[mesh.loops[li].vertex_index].co
                tz = -co.y
                ty = co.z
                u = (tz - z_min) / max(0.001, z_max - z_min)
                v = 0.16 + ((ty - y_base) / max(0.001, y_apex - y_base)) * 0.74
                uv_layer.data[li].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))
            continue

        # Exact top-down orthographic UV mapping for Bath Hippocamp Mosaic
        if m_name == "BathHippocampMosaic" and special_uv_rules and "hippocamp" in special_uv_rules:
            x_min, x_max, z_min, z_max = special_uv_rules["hippocamp"]
            for li in poly.loop_indices:
                co = verts[mesh.loops[li].vertex_index].co
                tx = co.x
                tz = -co.y
                u = (tx - x_min) / max(0.001, x_max - x_min)
                v = (tz - z_min) / max(0.001, z_max - z_min)
                uv_layer.data[li].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))
            continue

        scale = mat_scales.get(m_name, 0.35)
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = verts[mesh.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay and ax >= az:
                u = (co.y if n.x >= 0 else -co.y) * scale
                v = co.z * scale
            else:
                u = (co.x if n.y < 0 else -co.x) * scale
                v = co.z * scale
            if m_name == "BathSinterStone" and az < 0.7:
                v = max(0.02, min(0.98, (co.z + 1.55) / 3.4))
            uv_layer.data[li].uv = (u, v)


def finalize_wing(name: str, bm: bmesh.types.BMesh, special_uv_rules=None, auto_smooth_deg: float = 38.0):
    """Cleans doubles/degenerate faces, binds all 15 materials, applies UVs & crisp auto-smooth, returns Object."""
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
    deg = [f for f in bm.faces if f.calc_area() < 1e-7]
    if deg:
        bmesh.ops.delete(bm, geom=deg, context="FACES")

    mesh = bpy.data.meshes.new(name + "_Mesh")
    for mat in get_or_create_materials():
        mesh.materials.append(mat)
    bm.to_mesh(mesh)
    bm.free()

    for poly in mesh.polygons:
        poly.use_smooth = True
    if hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = True
        mesh.auto_smooth_angle = math.radians(auto_smooth_deg)

    bm_chk = bmesh.new()
    bm_chk.from_mesh(mesh)
    thresh = math.radians(auto_smooth_deg)
    for e in bm_chk.edges:
        e.smooth = (len(e.link_faces) == 2 and e.calc_face_angle(0.0) <= thresh)
    bm_chk.to_mesh(mesh)
    bm_chk.free()

    apply_world_uvs(mesh, special_uv_rules=special_uv_rules)
    mesh.validate(verbose=False)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def export_objects_glb(objects, filename: str):
    """Exports the given Blender objects as a Y-up binary .glb into OUT_DIR and logs tri count + size."""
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
    tris = sum(
        len(o.data.loop_triangles) if (o.data.calc_loop_triangles() or True) else 0
        for o in objects
        if o.type == "MESH"
    )
    print(f"[EXPORTED] {filename:32s} | {tris:6d} tris | {os.path.getsize(filepath)/1024.0:6.1f} KB")
    return filepath, tris
