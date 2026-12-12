#!/usr/bin/env python3
"""
Procedural Hero Props & First-Person Tools Generator for
"Bathkeeper of Rome (Thermae Imperium)" — Blender 4.0.2

Generates 19 finely sculpted, UV-unwrapped, smooth-shaded PBR .glb assets into:
    /home/antigravity/thermae-imperium/public/assets/models/

Coordinate convention (Blender Z-up -> glTF Y-up with export_yup=True):
    glTF +X = Blender +X
    glTF +Y (Up) = Blender +Z
    glTF +Z (Front) = Blender -Y
    glTF -Z (Forward/Away for held tools) = Blender +Y

Run with:
    blender --background --python /home/antigravity/thermae-imperium/blender_scripts/gen_props.py
"""

import json
import math
import os
import random
import struct
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
import numpy as np
from PIL import Image, ImageFilter

OUT_DIR = "/home/antigravity/thermae-imperium/public/assets/models"
SRC_TEX_DIR = "/home/antigravity/thermae-imperium/public/assets/textures"
TMP_TEX_DIR = "/tmp/thermae_prop_textures"

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TMP_TEX_DIR, exist_ok=True)


# =============================================================================
# 1. PROCEDURAL & SHARED TEXTURE CACHE (Compact 256x256 JPEGs for rich PBR)
# =============================================================================

def _fbm_noise(size: int, seed: int, octaves=(4, 8, 16, 32), weights=(0.45, 0.28, 0.17, 0.10)) -> np.ndarray:
    """Fast tileable multi-octave value noise in [0, 1]."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    for freq, w in zip(octaves, weights):
        grid = rng.uniform(0.0, 1.0, (freq, freq)).astype(np.float32)
        img = Image.fromarray((grid * 255).astype(np.uint8), mode="L").resize(
            (size, size), Image.Resampling.BICUBIC
        )
        acc += (np.asarray(img, dtype=np.float32) / 255.0) * w
    mn, mx = acc.min(), acc.max()
    return (acc - mn) / max(mx - mn, 1e-5)


def _save_jpg(arr_rgb: np.ndarray, filename: str, quality: int = 84) -> str:
    path = os.path.join(TMP_TEX_DIR, filename)
    img = Image.fromarray(np.clip(arr_rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    img.save(path, format="JPEG", quality=quality, optimize=True)
    return path


def _resize_shared_tex(src_name: str, dst_name: str, size: int = 256) -> str | None:
    src_path = os.path.join(SRC_TEX_DIR, src_name)
    if not os.path.exists(src_path):
        return None
    dst_path = os.path.join(TMP_TEX_DIR, dst_name)
    img = Image.open(src_path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    img.save(dst_path, format="JPEG", quality=84, optimize=True)
    return dst_path


def generate_prop_textures() -> dict[str, str]:
    """Generate compact, tactile 256x256 tileable textures matching the bathhouse palette."""
    S = 256
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    tex = {}

    # Reuse downscaled shared architecture textures where available so props match world PBR
    for key, src_name in [
        ("travertine", "travertine_albedo.jpg"),
        ("cedar", "cedar_wood_albedo.jpg"),
        ("bronze", "roman_bronze_albedo.jpg"),
    ]:
        p = _resize_shared_tex(src_name, f"{key}_256.jpg", S)
        if p:
            tex[key] = p

    # Polished Carrara statue marble (warm ivory with delicate translucent grey-gold veins)
    n1 = _fbm_noise(S, 101)
    n2 = _fbm_noise(S, 102, octaves=(6, 12, 24), weights=(0.5, 0.3, 0.2))
    vein = np.abs(np.sin((x * 2.0 + y * 1.4 + n1 * 1.65) * math.pi * 2.0))
    vein = np.power(1.0 - np.clip(vein, 0.0, 1.0), 6.5) * 0.22
    vein2 = np.abs(np.sin((x * 1.0 - y * 2.5 + n2 * 1.9) * math.pi * 2.0))
    vein2 = np.power(1.0 - np.clip(vein2, 0.0, 1.0), 8.0) * 0.12
    v = np.clip(vein + vein2, 0.0, 0.34)
    cloud = (n2 - 0.5) * 0.05
    r = 0.945 - v * 0.32 + cloud
    g = 0.928 - v * 0.33 + cloud
    b = 0.892 - v * 0.30 + cloud
    tex["marble"] = _save_jpg(np.stack([r, g, b], axis=-1), "marble_256.jpg")

    # Fallback travertine/cedar/bronze if shared textures weren't present
    if "travertine" not in tex:
        nt = _fbm_noise(S, 103)
        band = 0.5 + 0.5 * np.sin((y * 10.0 + nt * 1.5) * math.pi)
        tex["travertine"] = _save_jpg(
            np.stack([0.82 - 0.10 * band, 0.75 - 0.10 * band, 0.63 - 0.09 * band], axis=-1),
            "travertine_256.jpg",
        )
    if "cedar" not in tex:
        nc = _fbm_noise(S, 104, octaves=(4, 12, 32), weights=(0.5, 0.3, 0.2))
        grain = 0.5 + 0.5 * np.sin((x * 22.0 + nc * 2.8) * math.pi)
        tex["cedar"] = _save_jpg(
            np.stack([0.46 + 0.12 * grain, 0.26 + 0.08 * grain, 0.14 + 0.05 * grain], axis=-1),
            "cedar_256.jpg",
        )
    if "bronze" not in tex:
        nb = _fbm_noise(S, 105)
        pat = np.clip((0.36 - nb) * 2.5, 0.0, 0.45)
        tex["bronze"] = _save_jpg(
            np.stack([
                0.48 * (1 - pat) + 0.20 * pat,
                0.35 * (1 - pat) + 0.38 * pat,
                0.18 * (1 - pat) + 0.30 * pat,
            ], axis=-1),
            "bronze_256.jpg",
        )

    # Terracotta amphora clay (warm Mediterranean clay with subtle wheel-turn striations)
    ntc = _fbm_noise(S, 106)
    striation = 0.5 + 0.5 * np.sin(y * 2.0 * math.pi * 26.0 + ntc * 1.2)
    tone = 0.88 + 0.14 * ntc + 0.05 * striation
    tex["terracotta"] = _save_jpg(
        np.stack([0.72 * tone, 0.34 * tone, 0.20 * tone], axis=-1),
        "terracotta_256.jpg",
    )

    # Woven Roman bathhouse linen (unbleached cream)
    nl = _fbm_noise(S, 107)
    wx = np.sin(x * 2.0 * math.pi * 48.0)
    wy = np.sin(y * 2.0 * math.pi * 48.0)
    weave = 0.045 * (wx * wy) + 0.05 * (nl - 0.5)
    tex["linen"] = _save_jpg(
        np.stack([0.91 + weave, 0.87 + weave, 0.79 + weave], axis=-1),
        "linen_256.jpg",
    )

    # Dyed Roman terracotta/russet tunic wool-linen
    tex["terracotta_cloth"] = _save_jpg(
        np.stack([0.62 + weave * 1.2, 0.23 + weave * 0.7, 0.17 + weave * 0.6], axis=-1),
        "terracotta_cloth_256.jpg",
    )

    # Oiled brown Roman leather purse
    nle = _fbm_noise(S, 108, octaves=(8, 16, 48), weights=(0.35, 0.35, 0.30))
    tex["leather"] = _save_jpg(
        np.stack([0.28 + 0.14 * nle, 0.15 + 0.09 * nle, 0.08 + 0.05 * nle], axis=-1),
        "leather_256.jpg",
    )

    # Rough furrowed oak bark
    nob = _fbm_noise(S, 109, octaves=(4, 10, 24, 48), weights=(0.35, 0.30, 0.20, 0.15))
    furrow = np.power(0.5 + 0.5 * np.sin((y * 16.0 + nob * 3.2) * math.pi * 2.0), 1.6)
    val = 0.55 + 0.45 * furrow * (0.6 + 0.4 * nob)
    tex["oak_bark"] = _save_jpg(
        np.stack([0.26 * val, 0.19 * val, 0.13 * val], axis=-1),
        "oak_bark_256.jpg",
    )

    # Split pale oak heartwood
    nsw = _fbm_noise(S, 110)
    fiber = 0.5 + 0.5 * np.sin((y * 30.0 + nsw * 2.5) * math.pi * 2.0)
    sv = 0.86 + 0.16 * fiber + 0.08 * (nsw - 0.5)
    tex["split_wood"] = _save_jpg(
        np.stack([0.74 * sv, 0.57 * sv, 0.38 * sv], axis=-1),
        "split_wood_256.jpg",
    )

    # Twisted hemp rope
    nhr = _fbm_noise(S, 111)
    twist = 0.5 + 0.5 * np.sin(((x * 18.0 + y * 18.0) + nhr * 0.7) * math.pi * 2.0)
    rv = 0.78 + 0.24 * twist + 0.08 * (nhr - 0.5)
    tex["hemp_rope"] = _save_jpg(
        np.stack([0.70 * rv, 0.58 * rv, 0.39 * rv], axis=-1),
        "hemp_rope_256.jpg",
    )

    # Aged Roman calfskin parchment
    npch = _fbm_noise(S, 112)
    p2 = _fbm_noise(S, 113, octaves=(8, 24), weights=(0.6, 0.4))
    pv = 0.90 + 0.10 * npch + 0.04 * (p2 - 0.5)
    tex["parchment"] = _save_jpg(
        np.stack([0.92 * pv, 0.85 * pv, 0.71 * pv], axis=-1),
        "parchment_256.jpg",
    )

    # Porous cork stopper
    nck = _fbm_noise(S, 114, octaves=(12, 28, 64), weights=(0.35, 0.35, 0.30))
    pores = np.where(nck < 0.28, 0.45, 1.0)
    cv = (0.78 + 0.22 * nck) * pores
    tex["cork"] = _save_jpg(
        np.stack([0.62 * cv, 0.45 * cv, 0.29 * cv], axis=-1),
        "cork_256.jpg",
    )

    # Glowing charcoal & embers (base albedo + molten orange/yellow emissive cracks!)
    ne1 = _fbm_noise(S, 115, octaves=(6, 12, 24), weights=(0.45, 0.35, 0.20))
    ne2 = _fbm_noise(S, 116, octaves=(8, 20, 40), weights=(0.40, 0.35, 0.25))
    cracks = np.power(np.clip(1.0 - np.abs(ne1 - 0.5) * 3.8, 0.0, 1.0), 1.8)
    hot = np.clip(cracks * 0.85 + np.power(np.clip(ne2 - 0.48, 0.0, 1.0) * 2.2, 1.5), 0.0, 1.0)
    # Albedo: charred dark coal with warm glow pockets
    tex["ember_albedo"] = _save_jpg(
        np.stack([
            0.09 + 0.75 * hot,
            0.07 + 0.22 * np.power(hot, 1.4),
            0.06 + 0.04 * np.power(hot, 2.0),
        ], axis=-1),
        "ember_albedo_256.jpg",
    )
    # Emission: intense molten orange/amber/gold in fissures
    tex["ember_emit"] = _save_jpg(
        np.stack([
            np.clip(hot * 1.35, 0.0, 1.0),
            np.clip(np.power(hot, 1.5) * 0.65, 0.0, 1.0),
            np.clip(np.power(hot, 2.8) * 0.22, 0.0, 1.0),
        ], axis=-1),
        "ember_emit_256.jpg",
    )

    # Hand-hammered forged iron
    nfi = _fbm_noise(S, 117, octaves=(8, 18, 36), weights=(0.45, 0.35, 0.20))
    tex["forged_iron"] = _save_jpg(
        np.stack([0.16 + 0.08 * nfi, 0.17 + 0.08 * nfi, 0.19 + 0.09 * nfi], axis=-1),
        "forged_iron_256.jpg",
    )

    return tex


TEX_PATHS: dict[str, str] = {}


# =============================================================================
# 2. BLENDER 4.0 PBR MATERIAL FACTORY
# =============================================================================

def _load_image(path: str, colorspace: str = "sRGB") -> bpy.types.Image:
    name = os.path.basename(path)
    if name in bpy.data.images:
        img = bpy.data.images[name]
    else:
        img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def get_material(name: str) -> bpy.types.Material:
    """Create or fetch one of the canonical Blender 4.0 Principled BSDF materials."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    def attach_tex(tex_key: str, input_name: str, uv_scale: float = 1.0):
        path = TEX_PATHS.get(tex_key)
        if not path or not os.path.exists(path):
            return
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        tex_node.image = _load_image(path, "sRGB")
        if uv_scale != 1.0:
            coord = nt.nodes.new("ShaderNodeTexCoord")
            mapping = nt.nodes.new("ShaderNodeMapping")
            mapping.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
            nt.links.new(coord.outputs["UV"], mapping.inputs["Vector"])
            nt.links.new(mapping.outputs["Vector"], tex_node.inputs["Vector"])
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs[input_name])

    if name == "PolishedMarble":
        bsdf.inputs["Base Color"].default_value = (0.93, 0.91, 0.87, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.22
        bsdf.inputs["Specular IOR Level"].default_value = 0.56
        bsdf.inputs["Coat Weight"].default_value = 0.35
        bsdf.inputs["Coat Roughness"].default_value = 0.14
        attach_tex("marble", "Base Color", uv_scale=1.2)

    elif name == "TravertineBase":
        bsdf.inputs["Base Color"].default_value = (0.82, 0.75, 0.64, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.55
        bsdf.inputs["Specular IOR Level"].default_value = 0.42
        attach_tex("travertine", "Base Color", uv_scale=1.4)

    elif name == "AntiqueBronze":
        bsdf.inputs["Base Color"].default_value = (0.46, 0.34, 0.19, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.88
        bsdf.inputs["Roughness"].default_value = 0.34
        bsdf.inputs["Specular IOR Level"].default_value = 0.60
        attach_tex("bronze", "Base Color", uv_scale=2.0)

    elif name == "GildedBronze":
        bsdf.inputs["Base Color"].default_value = (0.88, 0.68, 0.22, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.96
        bsdf.inputs["Roughness"].default_value = 0.20
        bsdf.inputs["Coat Weight"].default_value = 0.25

    elif name == "ForgedIron":
        bsdf.inputs["Base Color"].default_value = (0.19, 0.20, 0.22, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.86
        bsdf.inputs["Roughness"].default_value = 0.48
        attach_tex("forged_iron", "Base Color", uv_scale=2.5)

    elif name == "LeadPipe":
        bsdf.inputs["Base Color"].default_value = (0.34, 0.36, 0.39, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.74
        bsdf.inputs["Roughness"].default_value = 0.56

    elif name == "EmberGlow":
        bsdf.inputs["Base Color"].default_value = (0.14, 0.08, 0.06, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.88
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.28, 0.04, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 4.2
        attach_tex("ember_albedo", "Base Color", uv_scale=3.0)
        attach_tex("ember_emit", "Emission Color", uv_scale=3.0)

    elif name == "FlameGlow":
        bsdf.inputs["Base Color"].default_value = (1.0, 0.78, 0.28, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.20
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.60, 0.14, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 5.5

    elif name == "TerracottaClay":
        bsdf.inputs["Base Color"].default_value = (0.72, 0.35, 0.21, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.66
        attach_tex("terracotta", "Base Color", uv_scale=1.6)

    elif name == "CedarWood":
        bsdf.inputs["Base Color"].default_value = (0.48, 0.28, 0.16, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.58
        attach_tex("cedar", "Base Color", uv_scale=1.2)

    elif name == "LinenCloth":
        bsdf.inputs["Base Color"].default_value = (0.91, 0.87, 0.79, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.86
        bsdf.inputs["Sheen Weight"].default_value = 0.35
        bsdf.inputs["Sheen Roughness"].default_value = 0.65
        attach_tex("linen", "Base Color", uv_scale=3.2)

    elif name == "TerracottaCloth":
        bsdf.inputs["Base Color"].default_value = (0.62, 0.23, 0.17, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.88
        bsdf.inputs["Sheen Weight"].default_value = 0.35
        attach_tex("terracotta_cloth", "Base Color", uv_scale=3.2)

    elif name == "LeatherPurse":
        bsdf.inputs["Base Color"].default_value = (0.31, 0.17, 0.09, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.52
        bsdf.inputs["Coat Weight"].default_value = 0.15
        attach_tex("leather", "Base Color", uv_scale=4.0)

    elif name == "GoldCoin":
        bsdf.inputs["Base Color"].default_value = (0.94, 0.74, 0.20, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.98
        bsdf.inputs["Roughness"].default_value = 0.18
        bsdf.inputs["Coat Weight"].default_value = 0.20

    elif name == "OakBark":
        bsdf.inputs["Base Color"].default_value = (0.24, 0.17, 0.12, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.92
        attach_tex("oak_bark", "Base Color", uv_scale=2.2)

    elif name == "SplitWood":
        bsdf.inputs["Base Color"].default_value = (0.76, 0.59, 0.39, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.78
        attach_tex("split_wood", "Base Color", uv_scale=2.5)

    elif name == "HempRope":
        bsdf.inputs["Base Color"].default_value = (0.71, 0.59, 0.40, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.90
        attach_tex("hemp_rope", "Base Color", uv_scale=4.0)

    elif name == "Parchment":
        bsdf.inputs["Base Color"].default_value = (0.92, 0.85, 0.72, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.78
        attach_tex("parchment", "Base Color", uv_scale=2.0)

    elif name == "WaxSealRed":
        bsdf.inputs["Base Color"].default_value = (0.40, 0.032, 0.042, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.28
        bsdf.inputs["Coat Weight"].default_value = 0.42
        bsdf.inputs["Coat Roughness"].default_value = 0.18

    elif name == "PolishedSteel":
        bsdf.inputs["Base Color"].default_value = (0.78, 0.81, 0.85, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.95
        bsdf.inputs["Roughness"].default_value = 0.18
        bsdf.inputs["Coat Weight"].default_value = 0.15

    elif name == "BoneGrip":
        bsdf.inputs["Base Color"].default_value = (0.89, 0.84, 0.73, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.36
        bsdf.inputs["Coat Weight"].default_value = 0.25

    elif name == "EmeraldGlass":
        bsdf.inputs["Base Color"].default_value = (0.03, 0.34, 0.14, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.06
        bsdf.inputs["Roughness"].default_value = 0.07
        bsdf.inputs["IOR"].default_value = 1.52
        bsdf.inputs["Alpha"].default_value = 0.42
        bsdf.inputs["Specular IOR Level"].default_value = 0.82
        bsdf.inputs["Coat Weight"].default_value = 0.90
        bsdf.inputs["Coat Roughness"].default_value = 0.05
        mat.blend_method = "BLEND"
        mat.use_backface_culling = False

    elif name == "CorkWood":
        bsdf.inputs["Base Color"].default_value = (0.62, 0.45, 0.29, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.88
        attach_tex("cork", "Base Color", uv_scale=4.0)

    elif name == "PoisonGlow":
        bsdf.inputs["Base Color"].default_value = (0.04, 0.52, 0.18, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.16
        bsdf.inputs["Emission Color"].default_value = (0.06, 0.88, 0.28, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 2.4

    else:
        raise ValueError(f"Unknown material name requested: {name}")

    return mat


# =============================================================================
# 3. GEOMETRY, CURVE, LOFT, LATHE & UV TOOLKIT
# =============================================================================

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def bezier3(p0, p1, p2, p3, n: int = 16) -> list[Vector]:
    v0, v1, v2, v3 = Vector(p0), Vector(p1), Vector(p2), Vector(p3)
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1.0 - t
        p = (u**3) * v0 + 3 * (u**2) * t * v1 + 3 * u * (t**2) * v2 + (t**3) * v3
        pts.append(p)
    return pts


def apply_box_uv(mesh: bpy.types.Mesh, scale: float = 1.0):
    """Fast, rock-solid triplanar/box UV projection guaranteeing valid UVs on every loop."""
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv_layer = mesh.uv_layers.active.data
    verts = mesh.vertices
    for poly in mesh.polygons:
        nx, ny, nz = abs(poly.normal.x), abs(poly.normal.y), abs(poly.normal.z)
        if nz >= nx and nz >= ny:
            ax, ay = 0, 1
        elif nx >= ny:
            ax, ay = 1, 2
        else:
            ax, ay = 0, 2
        for li in poly.loop_indices:
            co = verts[mesh.loops[li].vertex_index].co
            uv_layer[li].uv = (co[ax] * scale, co[ay] * scale)


def finalize_mesh_shading_and_uv(obj: bpy.types.Object, smooth: bool = True,
                                 auto_smooth_deg: float = 48.0, uv_scale: float = 1.0):
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    mesh.polygons.foreach_set("use_smooth", [smooth] * len(mesh.polygons))
    if hasattr(mesh, "use_auto_smooth"):
        mesh.use_auto_smooth = smooth and (auto_smooth_deg < 179.0)
        mesh.auto_smooth_angle = math.radians(auto_smooth_deg)
    apply_box_uv(mesh, scale=uv_scale)
    mesh.update()


def obj_from_bmesh(name: str, bm: bmesh.types.BMesh, mat_name: str,
                   location=(0, 0, 0), rotation=(0, 0, 0),
                   smooth: bool = True, auto_smooth_deg: float = 48.0,
                   uv_scale: float = 1.0) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = Vector(location)
    obj.rotation_euler = Euler(rotation, "XYZ")
    obj.data.materials.append(get_material(mat_name))
    finalize_mesh_shading_and_uv(obj, smooth=smooth, auto_smooth_deg=auto_smooth_deg, uv_scale=uv_scale)
    return obj


def apply_modifiers(obj: bpy.types.Object):
    if not obj.modifiers:
        return
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    new_mesh = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=True, depsgraph=depsgraph)
    old_mesh = obj.data
    obj.modifiers.clear()
    obj.data = new_mesh
    if old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)


def add_subsurf(obj: bpy.types.Object, levels: int = 2, auto_smooth_deg: float = 75.0, uv_scale: float = 1.0):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    apply_modifiers(obj)
    finalize_mesh_shading_and_uv(obj, smooth=True, auto_smooth_deg=auto_smooth_deg, uv_scale=uv_scale)
    return obj


def join_objects(objs: list[bpy.types.Object], name: str, origin=(0, 0, 0),
                 smooth: bool = True, auto_smooth_deg: float = 52.0, uv_scale: float = 1.0) -> bpy.types.Object:
    """Safely joins multiple objects into one clean mesh at `origin`, preserving all material slots."""
    assert len(objs) > 0
    origin_v = Vector(origin)

    # First apply all modifiers and bake world transforms into local verts relative to origin
    mat_list: list[bpy.types.Material] = []
    mat_idx_map: dict[str, int] = {}

    combined_bm = bmesh.new()
    for o in objs:
        apply_modifiers(o)
        m = o.data
        local_mats = list(m.materials)
        slot_remap = []
        for lm in local_mats:
            if lm.name not in mat_idx_map:
                mat_idx_map[lm.name] = len(mat_list)
                mat_list.append(lm)
            slot_remap.append(mat_idx_map[lm.name])

        sub_bm = bmesh.new()
        sub_bm.from_mesh(m)
        # Transform to world, then shift by -origin
        xform = Matrix.Translation(-origin_v) @ o.matrix_world
        bmesh.ops.transform(sub_bm, matrix=xform, verts=sub_bm.verts)
        for f in sub_bm.faces:
            if slot_remap and 0 <= f.material_index < len(slot_remap):
                f.material_index = slot_remap[f.material_index]
            else:
                f.material_index = 0

        # Merge into combined_bm
        v_map = {}
        for v in sub_bm.verts:
            v_map[v.index] = combined_bm.verts.new(v.co)
        combined_bm.verts.ensure_lookup_table()
        for f in sub_bm.faces:
            try:
                nf = combined_bm.faces.new([v_map[v.index] for v in f.verts])
                nf.material_index = f.material_index
                nf.smooth = f.smooth
            except ValueError:
                pass
        sub_bm.free()

        bpy.data.objects.remove(o, do_unlink=True)
        if m.users == 0:
            bpy.data.meshes.remove(m)

    bmesh.ops.recalc_face_normals(combined_bm, faces=combined_bm.faces)
    out_mesh = bpy.data.meshes.new(name)
    combined_bm.to_mesh(out_mesh)
    combined_bm.free()

    for mat in mat_list:
        out_mesh.materials.append(mat)

    out_obj = bpy.data.objects.new(name, out_mesh)
    bpy.context.collection.objects.link(out_obj)
    out_obj.location = origin_v
    finalize_mesh_shading_and_uv(out_obj, smooth=smooth, auto_smooth_deg=auto_smooth_deg, uv_scale=uv_scale)
    return out_obj


def bm_lathe(profile_rz: list[tuple[float, float]], segments: int = 32,
             cap_bottom: bool = True, cap_top: bool = True,
             angle_offset: float = 0.0,
             radius_mod_fn=None, center_xy=(0.0, 0.0)) -> bmesh.types.BMesh:
    """Revolves [(r, z), ...] profile around Z axis with optional angular modulation."""
    bm = bmesh.new()
    cx, cy = center_xy
    rings = []
    for r, z in profile_rz:
        ring = []
        for s in range(segments):
            ang = angle_offset + (2.0 * math.pi * s) / segments
            rr = radius_mod_fn(ang, z, r) if radius_mod_fn else r
            rr = max(rr, 1e-5)
            ring.append(bm.verts.new((cx + rr * math.cos(ang), cy + rr * math.sin(ang), z)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if cap_bottom and profile_rz[0][0] > 1e-4:
        c = bm.verts.new((cx, cy, profile_rz[0][1]))
        r0 = rings[0]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((c, r0[sn], r0[s]))
    if cap_top and profile_rz[-1][0] > 1e-4:
        c = bm.verts.new((cx, cy, profile_rz[-1][1]))
        rt = rings[-1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((c, rt[s], rt[sn]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_loft(rings_pts: list[list[Vector]], closed_u: bool = True,
            cap_start: bool = True, cap_end: bool = True) -> bmesh.types.BMesh:
    """Lofts a sequence of 3D vertex rings of equal length."""
    bm = bmesh.new()
    rings = [[bm.verts.new(Vector(p)) for p in rp] for rp in rings_pts]
    n_u = len(rings[0])
    u_lim = n_u if closed_u else (n_u - 1)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(u_lim):
            jn = (j + 1) % n_u
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))

    if cap_start and closed_u:
        center = sum((v.co for v in rings[0]), Vector()) / n_u
        cv = bm.verts.new(center)
        for j in range(n_u):
            jn = (j + 1) % n_u
            bm.faces.new((cv, rings[0][jn], rings[0][j]))
    if cap_end and closed_u:
        center = sum((v.co for v in rings[-1]), Vector()) / n_u
        cv = bm.verts.new(center)
        for j in range(n_u):
            jn = (j + 1) % n_u
            bm.faces.new((cv, rings[-1][j], rings[-1][jn]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_tube(points: list[Vector], radii, sides: int = 12,
            cap_start: bool = True, cap_end: bool = True,
            profile_2d: list[tuple[float, float]] | None = None,
            closed_loop: bool = False) -> bmesh.types.BMesh:
    """Sweeps a circle or custom 2D cross-section along a 3D curve using parallel transport."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    if isinstance(radii, (int, float)):
        r_list = [float(radii)] * n
    else:
        r_list = [float(r) for r in radii]

    if profile_2d is None:
        prof = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    else:
        prof = profile_2d

    # Compute tangents
    tangents = []
    for i in range(n):
        if closed_loop:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n])
        elif i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        if t.length < 1e-7:
            t = Vector((0, 0, 1))
        else:
            t.normalize()
        tangents.append(t)

    # Parallel transport frame
    up = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    normal = tangents[0].cross(up).normalized()
    binormal = tangents[0].cross(normal).normalized()

    rings_pts = []
    for i in range(n):
        if i > 0:
            rot_axis = tangents[i - 1].cross(tangents[i])
            if rot_axis.length > 1e-6:
                ang = tangents[i - 1].angle(tangents[i])
                q = Matrix.Rotation(ang, 3, rot_axis.normalized())
                normal = (q @ normal).normalized()
                binormal = tangents[i].cross(normal).normalized()
        r = r_list[i]
        ring = [pts[i] + (normal * px + binormal * py) * r for (px, py) in prof]
        rings_pts.append(ring)

    if closed_loop:
        rings_pts.append(rings_pts[0])
        return bm_loft(rings_pts, closed_u=True, cap_start=False, cap_end=False)
    return bm_loft(rings_pts, closed_u=True, cap_start=cap_start, cap_end=cap_end)


def bm_box(sx: float, sy: float, sz: float, center=(0, 0, 0), bevel: float = 0.0,
           bevel_segs: int = 2) -> bmesh.types.BMesh:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=bevel_segs,
                        affect="EDGES", clamp_overlap=True)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_torus(major_r: float, minor_r: float, major_segs: int = 32, minor_segs: int = 12,
             axis: str = "Z", center=(0, 0, 0)) -> bmesh.types.BMesh:
    pts = []
    for i in range(major_segs):
        a = 2.0 * math.pi * i / major_segs
        if axis == "Z":
            p = Vector((major_r * math.cos(a), major_r * math.sin(a), 0.0))
        elif axis == "Y":
            p = Vector((major_r * math.cos(a), 0.0, major_r * math.sin(a)))
        else:
            p = Vector((0.0, major_r * math.cos(a), major_r * math.sin(a)))
        pts.append(p + Vector(center))
    return bm_tube(pts, minor_r, sides=minor_segs, closed_loop=True)


def bm_ellipsoid(rx: float, ry: float, rz: float, u_segs: int = 20, v_segs: int = 14,
                 center=(0, 0, 0), deform_fn=None) -> bmesh.types.BMesh:
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=1.0)
    cx, cy, cz = center
    for v in bm.verts:
        x, y, z = v.co.x * rx, v.co.y * ry, v.co.z * rz
        if deform_fn:
            x, y, z = deform_fn(x, y, z, v.co)
        v.co = Vector((cx + x, cy + y, cz + z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_cylinder(r_bot: float, r_top: float, height: float, segs: int = 24,
                center=(0, 0, 0), axis: str = "Z") -> bmesh.types.BMesh:
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r_bot, radius2=r_top, depth=height)
    if axis == "X":
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.pi / 2, 3, "Y"), verts=bm.verts)
    elif axis == "Y":
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# =============================================================================
# 4. REUSABLE CLASSICAL SCULPTING HELPERS
# =============================================================================

def make_classical_head(name: str, mat_name: str, center: Vector, scale: float = 1.0,
                        male_imperial: bool = False, yaw_deg: float = 0.0, pitch_deg: float = 0.0) -> list[bpy.types.Object]:
    """
    Sculpts a smooth anatomical Greco-Roman head with brow ridge, eye sockets,
    aquiline nose, cheekbones, lips, jaw, ears, and curled classical hair (plus
    optional Roman emperor curly beard/mustache).
    Faces -Y in Blender (= +Z in glTF).
    """
    parts = []
    rot = Matrix.Rotation(math.radians(yaw_deg), 3, "Z") @ Matrix.Rotation(math.radians(pitch_deg), 3, "X")

    def xform(pt: Vector) -> Vector:
        return center + (rot @ (pt * scale))

    # Base anatomical cranium + face sculpted via high-res spherical harmonic deformation
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=26, radius=1.0)
    for v in bm.verts:
        nx, ny, nz = v.co.x, v.co.y, v.co.z
        # Head proportions: narrower X, deeper Y (front=-Y, back=+Y), taller Z
        x = nx * 0.088
        y = ny * 0.106
        z = nz * 0.122

        # Taper lower jaw / chin (nz < 0)
        if nz < 0.0:
            t = -nz
            jaw_w = 0.90 if male_imperial else 0.84
            x *= (1.0 - (t ** 1.35) * (1.0 - jaw_w * 0.65))
            # Chin projects slightly forward (-Y)
            if ny < -0.15:
                y -= math.exp(-((nz + 0.78) / 0.22) ** 2) * math.exp(-(nx / 0.30) ** 2) * 0.015

        # Occiput / back of cranium fullness
        if ny > 0.1 and nz > -0.1:
            y += 0.012 * math.exp(-((nz - 0.15) / 0.55) ** 2) * ny

        # Front facial landmarks (ny < 0)
        if ny < -0.15:
            # Supraorbital brow ridge
            brow = math.exp(-((nz - 0.22) / 0.10) ** 2) * math.exp(-(nx / 0.56) ** 2)
            y -= brow * (0.015 if male_imperial else 0.009)

            # Recessed eye sockets (left & right)
            for sx in (-0.30, 0.30):
                eye_r = math.exp(-((nx - sx) / 0.16) ** 2 - ((nz - 0.08) / 0.10) ** 2)
                y += eye_r * 0.015
                # Subtle eyeball / lid swell inside socket
                lid = math.exp(-((nx - sx) / 0.09) ** 2 - ((nz - 0.07) / 0.055) ** 2)
                y -= lid * 0.007

            # Straight Greek / aquiline Roman nose bridge & tip
            nose_z = max(0.0, 1.0 - abs(nz + 0.06) / 0.26)
            if -0.30 < nz < 0.20:
                nose_w = 0.10 + 0.05 * max(0.0, (-0.06 - nz) / 0.24)
                nose_profile = math.exp(-(nx / nose_w) ** 2)
                bridge_curve = math.sin(max(0.0, min(1.0, (0.20 - nz) / 0.48)) * math.pi * 0.85)
                aquiline = 0.005 * math.exp(-((nz - 0.02) / 0.08) ** 2) if male_imperial else 0.0
                y -= nose_profile * (0.024 * bridge_curve + aquiline)
                # Subtle nostril flares
                for sx in (-0.12, 0.12):
                    nostril = math.exp(-((nx - sx) / 0.055) ** 2 - ((nz + 0.22) / 0.05) ** 2)
                    y -= nostril * 0.006

            # Cheekbones (zygomatic arches)
            for sx in (-0.48, 0.48):
                cheek = math.exp(-((nx - sx) / 0.20) ** 2 - ((nz + 0.08) / 0.16) ** 2)
                y -= cheek * 0.009
                x += math.copysign(cheek * 0.005, sx)

            # Sculpted classical lips (upper & lower with parted crease)
            upper_lip = math.exp(-(nx / 0.22) ** 2 - ((nz + 0.40) / 0.042) ** 2)
            lower_lip = math.exp(-(nx / 0.19) ** 2 - ((nz + 0.49) / 0.044) ** 2)
            mouth_groove = math.exp(-(nx / 0.23) ** 2 - ((nz + 0.445) / 0.018) ** 2)
            y -= (upper_lip * 0.010 + lower_lip * 0.009 - mouth_groove * 0.007)

            # Male strong jawline angles
            if male_imperial and nz < -0.25:
                jaw_ang = math.exp(-((abs(nx) - 0.56) / 0.22) ** 2 - ((nz + 0.50) / 0.22) ** 2)
                x += math.copysign(jaw_ang * 0.010, nx)

        v.co = xform(Vector((x, y, z)))

    parts.append(obj_from_bmesh(f"{name}_Skull", bm, mat_name, smooth=True, auto_smooth_deg=180.0, uv_scale=2.0))

    # Sculpted ears
    for sgn in (-1.0, 1.0):
        ebm = bm_ellipsoid(0.012, 0.018, 0.028, u_segs=10, v_segs=8)
        for v in ebm.verts:
            p = Vector((sgn * 0.088 + v.co.x, 0.006 + v.co.y, -0.008 + v.co.z))
            v.co = xform(p)
        parts.append(obj_from_bmesh(f"{name}_Ear", ebm, mat_name, smooth=True, auto_smooth_deg=180.0))

    # Curled classical hair mass + sculpted wave locks
    rng = random.Random(42 if male_imperial else 77)
    if male_imperial:
        # Short sculpted Roman Emperor curls (Marcus Aurelius / Hadrian style)
        curl_positions = []
        # Crown & brow curls
        for ring_z, rad, count in [
            (0.095, 0.055, 8),
            (0.068, 0.082, 13),
            (0.032, 0.095, 14),
            (-0.005, 0.094, 10),
            (-0.042, 0.088, 7),
        ]:
            for i in range(count):
                ang = (2.0 * math.pi * i / count) + rng.uniform(-0.1, 0.1)
                # Leave forehead/face open below brow
                if ring_z < 0.055 and math.sin(ang) < -0.38:
                    continue
                if ring_z < 0.01 and math.sin(ang) < -0.15:
                    continue
                cx = rad * math.cos(ang) * 0.94
                cy = rad * math.sin(ang) * 1.08 + 0.012
                curl_positions.append((Vector((cx, cy, ring_z)), rng.uniform(0.020, 0.027)))
        # Top cap curls
        curl_positions.append((Vector((0.0, 0.01, 0.118)), 0.032))
        curl_positions.append((Vector((-0.028, -0.015, 0.108)), 0.026))
        curl_positions.append((Vector((0.028, -0.015, 0.108)), 0.026))
        # Forehead fringe locks (characteristic Roman Caesar curls)
        for fx in (-0.055, -0.030, -0.006, 0.018, 0.042, 0.062):
            curl_positions.append((Vector((fx, -0.086 + abs(fx) * 0.30, 0.064 - abs(fx) * 0.18)), 0.019))

        for idx, (cp, cr) in enumerate(curl_positions):
            cbm = bm_ellipsoid(cr * 1.08, cr * 0.95, cr * 0.88, u_segs=10, v_segs=8,
                               deform_fn=lambda x, y, z, n: (x + 0.003 * math.sin(z * 90), y, z + 0.003 * math.cos(x * 90)))
            for v in cbm.verts:
                v.co = xform(cp + v.co)
            parts.append(obj_from_bmesh(f"{name}_Curl{idx}", cbm, mat_name, smooth=True, auto_smooth_deg=180.0))

        # Sculpted Roman Imperial beard & mustache
        beard_pts = []
        # Jawline & chin dense curls
        for i in range(11):
            t = -1.0 + 2.0 * i / 10.0
            ang = t * 1.25
            bx = 0.072 * math.sin(ang)
            by = -0.086 * math.cos(ang) + 0.005
            bz = -0.075 - 0.034 * math.cos(ang)
            beard_pts.append((Vector((bx, by, bz)), 0.021))
            # Lower second row of lush beard curls
            if abs(t) < 0.72:
                beard_pts.append((Vector((bx * 0.84, by * 0.98 - 0.004, bz - 0.020)), 0.020))
        # Chin tip & under-chin fullness
        beard_pts.append((Vector((0.0, -0.092, -0.118)), 0.023))
        beard_pts.append((Vector((-0.022, -0.086, -0.112)), 0.020))
        beard_pts.append((Vector((0.022, -0.086, -0.112)), 0.020))
        # Mustache wings
        for sgn in (-1.0, 1.0):
            m_pts = bezier3(
                Vector((sgn * 0.006, -0.104, -0.042)),
                Vector((sgn * 0.024, -0.100, -0.044)),
                Vector((sgn * 0.042, -0.090, -0.056)),
                Vector((sgn * 0.050, -0.078, -0.072)),
                n=8,
            )
            mbm = bm_tube([xform(p) for p in m_pts], [0.007 * scale, 0.010 * scale, 0.011 * scale,
                                                       0.011 * scale, 0.010 * scale, 0.009 * scale,
                                                       0.008 * scale, 0.007 * scale, 0.006 * scale], sides=8)
            parts.append(obj_from_bmesh(f"{name}_Stache", mbm, mat_name, smooth=True, auto_smooth_deg=180.0))

        for idx, (bp, br) in enumerate(beard_pts):
            bbm = bm_ellipsoid(br * 0.95, br * 0.92, br * 1.10, u_segs=9, v_segs=7)
            for v in bbm.verts:
                v.co = xform(bp + v.co)
            parts.append(obj_from_bmesh(f"{name}_Beard{idx}", bbm, mat_name, smooth=True, auto_smooth_deg=180.0))
    else:
        # Classical Greek/Roman draped bath goddess wavy parted hair + rear chignon bun
        # Hair crown volume
        hbm = bm_ellipsoid(0.098, 0.112, 0.105, u_segs=24, v_segs=16,
                           deform_fn=lambda x, y, z, n: (
                               x * (1.0 + 0.06 * math.sin(n.y * 12.0 + abs(n.x) * 8.0)),
                               y + 0.014,
                               z + 0.026 + 0.004 * math.cos(n.x * 16.0),
                           ))
        # Pull hair back from face (only covers top, temples, back)
        for v in hbm.verts:
            if v.co.y < -0.04 and v.co.z < 0.065:
                v.co.y = max(v.co.y, -0.045)
            v.co = xform(v.co)
        parts.append(obj_from_bmesh(f"{name}_HairCap", hbm, mat_name, smooth=True, auto_smooth_deg=180.0))

        # Swept parted side waves sweeping back to the chignon bun
        for sgn in (-1.0, 1.0):
            for row, (dz, dr) in enumerate([(0.055, 0.022), (0.028, 0.025), (0.002, 0.020)]):
                pts = bezier3(
                    Vector((sgn * 0.012, -0.088, 0.068 + dz * 0.35)),
                    Vector((sgn * 0.084, -0.052, 0.045 + dz * 0.50)),
                    Vector((sgn * 0.098, 0.032, 0.005 + dz * 0.45)),
                    Vector((sgn * 0.032, 0.118, -0.018 + dz * 0.25)),
                    n=12,
                )
                rads = [dr * scale * (0.65 + 0.35 * math.sin(math.pi * i / 12.0)) for i in range(13)]
                wbm = bm_tube([xform(p) for p in pts], rads, sides=10)
                parts.append(obj_from_bmesh(f"{name}_Wave{row}", wbm, mat_name, smooth=True, auto_smooth_deg=180.0))

        # Classical chignon knot bun at back of head
        bun = bm_ellipsoid(0.048, 0.044, 0.045, u_segs=16, v_segs=12,
                           deform_fn=lambda x, y, z, n: (x, y, z + 0.004 * math.sin(math.atan2(z, x) * 5.0)))
        for v in bun.verts:
            v.co = xform(Vector((0.0, 0.122, -0.005)) + v.co)
        parts.append(obj_from_bmesh(f"{name}_Chignon", bun, mat_name, smooth=True, auto_smooth_deg=180.0))

        # Classical fillet headband
        band_pts = []
        for i in range(28):
            a = 2.0 * math.pi * i / 28
            p = Vector((0.096 * math.cos(a), 0.108 * math.sin(a) + 0.008, 0.072 - 0.025 * math.sin(a)))
            band_pts.append(xform(p))
        bbm = bm_tube(band_pts, 0.007 * scale, sides=8, closed_loop=True)
        parts.append(obj_from_bmesh(f"{name}_Fillet", bbm, mat_name, smooth=True, auto_smooth_deg=180.0))

    return parts


def make_folded_towel(name: str, mat_name: str, w: float, d: float, h: float,
                      center=(0, 0, 0), rot_z: float = 0.0, seed: int = 1) -> bpy.types.Object:
    """Creates a softly beveled, organic folded linen towel with double-layer seam & fringe ridge."""
    rng = random.Random(seed)
    bm = bmesh.new()
    # Grid of subdivisions so we can sculpt organic cloth pillowing & fold crease
    nx, ny, nz = 12, 10, 6
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=5, use_grid_fill=True)

    # Smooth pillowy towel deformation
    for v in bm.verts:
        ux, uy, uz = v.co.x * 2.0, v.co.y * 2.0, v.co.z * 2.0  # [-1, 1]
        # Softly rounded pillow edges (superellipsoid pinch)
        rx = abs(ux)
        ry = abs(uy)
        rz = abs(uz)
        edge_round = 1.0 - 0.22 * (rx**4 + ry**4)
        z_soft = uz * max(0.55, edge_round)

        # Subtle horizontal double-layer fold crease along front (-Y) and sides (+X/-X),
        # leaving back (+Y) as a plump continuous rounded fold bend!
        crease = 0.0
        if uy < 0.72:
            crease = math.exp(-(uz / 0.36) ** 2) * 0.0052 * (1.0 - max(0.0, uy))
        # Woven decorative fringe ridge along left/right short ends (abs(ux) > 0.85)
        fringe = 0.0
        if rx > 0.82:
            fringe = 0.0018 * math.sin(uy * 22.0) * ((rx - 0.82) / 0.18)

        # Gentle organic cloth drape wave
        wave = 0.0025 * math.sin(ux * 3.1 + seed) * math.cos(uy * 2.7 - seed)
        px = ux * (w * 0.5) * (1.0 - 0.05 * rz**2) - math.copysign(crease * 0.55, ux) * (1.0 if rx > 0.75 else 0.0)
        py = uy * (d * 0.5) * (1.0 - 0.05 * rz**2) + (crease if uy < -0.6 else 0.0)
        pz = z_soft * (h * 0.5) + wave + fringe
        v.co = Vector((px, py, pz))

    rot = Matrix.Rotation(rot_z, 3, "Z")
    bmesh.ops.rotate(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    obj = obj_from_bmesh(name, bm, mat_name, smooth=True, auto_smooth_deg=180.0, uv_scale=3.0)
    return obj


# =============================================================================
# 5. THE 19 HERO PROPS & FIRST-PERSON INTERACTIVE TOOLS
# =============================================================================

# --- 1. statue_classical.glb (2.15m tall) ---
def build_statue_classical() -> list[bpy.types.Object]:
    parts = []

    # Octagonal moulded Roman pedestal (0.0 .. 0.62m), flat faces aligned to cardinal axes (angle_offset = pi/8)
    ped_profile = [
        (0.365, 0.000),
        (0.365, 0.055),
        (0.345, 0.070),
        (0.352, 0.095),  # Lower torus
        (0.320, 0.120),
        (0.285, 0.145),  # Scotia cove
        (0.295, 0.165),
        (0.258, 0.185),  # Die shaft start
        (0.254, 0.455),  # Die shaft top
        (0.282, 0.478),  # Astragal / cyma
        (0.312, 0.510),
        (0.348, 0.548),  # Projecting cornice
        (0.352, 0.585),
        (0.338, 0.605),
        (0.330, 0.620),
    ]
    ped_bm = bm_lathe(ped_profile, segments=8, angle_offset=math.pi / 8.0)
    parts.append(obj_from_bmesh("Pedestal", ped_bm, "TravertineBase", smooth=True, auto_smooth_deg=32.0, uv_scale=1.5))

    # Carved recessed panel framing bands on all 8 octagonal faces
    for k in range(8):
        ang = k * (math.pi / 4.0)
        nx, ny = math.cos(ang), math.sin(ang)
        tx, ty = -ny, nx
        dist = 0.238
        # Raised stone moulding frame around each face panel
        for (ox, oz, sx, sz) in [
            (0.0, 0.415, 0.135, 0.016),
            (0.0, 0.225, 0.135, 0.016),
            (-0.062, 0.320, 0.015, 0.180),
            (0.062, 0.320, 0.015, 0.180),
        ]:
            fbm = bm_box(0.014, sx, sz, bevel=0.003, bevel_segs=1)
            bmesh.ops.rotate(fbm, matrix=Matrix.Rotation(ang, 3, "Z"), verts=fbm.verts)
            pos = Vector((nx * dist + tx * ox, ny * dist + ty * ox, oz))
            bmesh.ops.translate(fbm, vec=pos, verts=fbm.verts)
            parts.append(obj_from_bmesh(f"PedPanel_{k}", fbm, "TravertineBase", smooth=True, auto_smooth_deg=35.0))

    # Marble oval statue base plinth (0.62 .. 0.68m)
    plinth_prof = [(0.255, 0.620), (0.260, 0.642), (0.245, 0.668), (0.235, 0.680)]
    plinth_bm = bm_lathe(plinth_prof, segments=32,
                         radius_mod_fn=lambda a, z, r: r * (1.0 + 0.07 * math.cos(2 * a)))
    parts.append(obj_from_bmesh("MarblePlinth", plinth_bm, "PolishedMarble", smooth=True, auto_smooth_deg=42.0))

    # Sculpted bare classical feet peeking beneath the drapery hem (contrapposto stance)
    # Right weight-bearing foot (x = -0.075, flat forward) & Left relaxed foot (x = +0.082, slightly turned out)
    for fname, fpos, frot in [
        ("FootR", Vector((-0.072, -0.065, 0.702)), math.radians(8)),
        ("FootL", Vector((0.088, -0.042, 0.704)), math.radians(-22)),
    ]:
        fbm = bm_ellipsoid(0.042, 0.095, 0.028, u_segs=14, v_segs=10,
                           deform_fn=lambda x, y, z, n: (x * (1.0 - 0.18 * max(0.0, -n.y)), y, max(-0.022, z)))
        bmesh.ops.rotate(fbm, matrix=Matrix.Rotation(frot, 3, "Z"), verts=fbm.verts)
        bmesh.ops.translate(fbm, vec=fpos, verts=fbm.verts)
        parts.append(obj_from_bmesh(fname, fbm, "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Draped lower body & waist himation toga in contrapposto (z = 0.70 .. 1.44m)
    # High-resolution organic loft with asymmetric bent left knee & diagonal classical drapery folds!
    skirt_rings = []
    n_u = 40
    n_v = 26
    for iv in range(n_v + 1):
        t = iv / n_v  # 0 at ankle hem, 1 at rolled waist fold
        z = 0.705 + t * 0.735
        # Contrapposto hip sway (pelvis shifted toward weight-bearing right leg -X around t=0.8)
        cx = -0.028 * math.sin(t * math.pi * 0.92) + 0.012 * (1.0 - t)
        cy = -0.012 * math.sin(t * math.pi)
        # Base elliptical radius: wider flared hem, tapering around calves/knees, swelling at hips, narrowing to waist
        rx = (0.175 * (1.0 - t) + 0.145 * t) * (1.0 + 0.18 * math.exp(-((t - 0.72) / 0.24) ** 2)
                                                - 0.10 * math.exp(-((t - 0.35) / 0.18) ** 2))
        ry = (0.140 * (1.0 - t) + 0.118 * t) * (1.0 + 0.15 * math.exp(-((t - 0.74) / 0.25) ** 2))

        ring = []
        for iu in range(n_u):
            ang = 2.0 * math.pi * iu / n_u
            ca, sa = math.cos(ang), math.sin(ang)

            # Forward projection of bent relaxed left knee (x > 0, y < 0, around z = 1.05m / t = 0.46)
            knee_bump = (
                0.048
                * math.exp(-((t - 0.46) / 0.19) ** 2)
                * math.exp(-((ang - (-math.pi * 0.33)) / 0.55) ** 2)
            )
            # Weight-bearing right thigh subtle contour
            r_thigh = (
                0.022
                * math.exp(-((t - 0.62) / 0.22) ** 2)
                * math.exp(-((ang - (-math.pi * 0.72)) / 0.50) ** 2)
            )

            # Deep diagonal classical wet-drapery folds sweeping from right hip down to left calf
            diag_phase = ang * 7.0 + t * 9.5
            vert_phase = ang * 11.0 + 0.4 * math.sin(t * 4.0)
            fold_amp = 0.018 * (1.0 - 0.32 * t) + 0.008 * math.sin(t * math.pi)
            folds = fold_amp * (0.55 * math.sin(diag_phase) + 0.45 * math.cos(vert_phase))

            # Rolled thick toga waist band (kolpos) at t > 0.85, draped diagonally higher on right hip (-X)
            waist_slant = 0.034 * (-ca)
            z_local = z + waist_slant * math.pow(t, 2.5)
            roll = 0.028 * math.exp(-((t - 0.93) / 0.075) ** 2) * (0.85 + 0.25 * math.sin(ang * 5.0))

            r_x = rx + folds + roll + knee_bump * 0.5 + r_thigh
            r_y = ry + folds + roll + knee_bump + r_thigh * 0.7
            ring.append(Vector((cx + r_x * ca, cy + r_y * sa, z_local)))
        skirt_rings.append(ring)

    skirt_bm = bm_loft(skirt_rings, closed_u=True, cap_start=True, cap_end=True)
    parts.append(obj_from_bmesh("DrapedLowerBody", skirt_bm, "PolishedMarble", smooth=True, auto_smooth_deg=180.0, uv_scale=1.6))

    # Sculpted anatomical classical torso (z = 1.38 .. 1.84m) with broad natural clavicular shoulders
    torso_rings = []
    n_tu = 36
    n_tv = 22
    for iv in range(n_tv + 1):
        t = iv / n_tv  # 0 at lower waist, 1 at base of neck/trapezius
        z = 1.385 + t * 0.455
        # Subtle S-curve sway opposite to hips
        cx = -0.024 * (1.0 - t) + 0.014 * math.sin(t * math.pi * 0.85)
        cy = 0.005 * math.sin(t * math.pi * 1.3)
        # Authentic classical torso proportions: narrow waist -> ribcage -> smoothly rounded anatomical shoulders -> trapezius to neck
        if t < 0.76:
            u = t / 0.76
            rx = 0.118 + 0.072 * math.pow(u, 1.05) - 0.015 * math.sin(u * math.pi)
            ry = 0.095 + 0.025 * math.sin(u * math.pi * 0.85)
        else:
            u = (t - 0.76) / 0.24  # Smooth convex anatomical shoulder & trapezius arch into neck!
            ease = 0.5 - 0.5 * math.cos(u * math.pi)
            rx = 0.190 * (1.0 - ease) + 0.056 * ease
            ry = 0.106 * (1.0 - ease) + 0.056 * ease

        ring = []
        for iu in range(n_tu):
            ang = 2.0 * math.pi * iu / n_tu
            ca, sa = math.cos(ang), math.sin(ang)
            px = rx * ca
            py = ry * sa

            # Anatomical chest / bust contour on front (sa < 0)
            if sa < 0.0:
                chest = math.exp(-((t - 0.58) / 0.15) ** 2) * (
                    math.exp(-((ca - 0.36) / 0.32) ** 2) + math.exp(-((ca + 0.36) / 0.32) ** 2)
                )
                py -= chest * 0.032
                # Central sternum & linea alba subtle groove
                mid_groove = math.exp(-(ca / 0.14) ** 2) * math.exp(-((t - 0.44) / 0.30) ** 2)
                py += mid_groove * 0.010
                # Defined horizontal clavicle ridge
                clav = math.exp(-((t - 0.80) / 0.050) ** 2) * (1.0 - abs(ca) * 0.28)
                py -= clav * 0.008
            else:
                # Dorsal spine furrow on back (sa > 0)
                spine = math.exp(-(ca / 0.16) ** 2) * math.sin(t * math.pi)
                py -= spine * 0.016
                # Shoulder blades
                for sgn in (-0.42, 0.42):
                    scap = math.exp(-((ca - sgn) / 0.26) ** 2 - ((t - 0.68) / 0.15) ** 2)
                    py += scap * 0.012

            # Slight shoulder tilt for contrapposto (left shoulder slightly raised)
            z_tilt = z + 0.010 * ca * max(0.0, (t - 0.3) / 0.7)
            ring.append(Vector((cx + px, cy + py, z_tilt)))
        torso_rings.append(ring)

    torso_bm = bm_loft(torso_rings, closed_u=True, cap_start=True, cap_end=True)
    parts.append(obj_from_bmesh("ClassicalTorso", torso_bm, "PolishedMarble", smooth=True, auto_smooth_deg=180.0, uv_scale=1.8))

    # Graceful proportional classical neck (z = 1.805 .. 1.905m)
    neck_pts = [Vector((0.005, 0.002, 1.805)), Vector((0.004, -0.004, 1.855)), Vector((0.002, -0.008, 1.912))]
    neck_bm = bm_tube(neck_pts, [0.058, 0.049, 0.050], sides=20)
    parts.append(obj_from_bmesh("Neck", neck_bm, "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Classical Greco-Roman head (centered at z = 2.002m with scale 1.07 -> hair crown hits exact 2.15m!)
    parts.extend(make_classical_head(
        "StatueHead", "PolishedMarble",
        center=Vector((0.002, -0.014, 2.002)),
        scale=1.07, male_imperial=False, yaw_deg=11.0, pitch_deg=-6.0
    ))

    # Right arm (-X side): starts smoothly inside upper shoulder below clavicle line!
    r_arm_pts = bezier3(
        Vector((-0.115, 0.004, 1.728)),
        Vector((-0.238, 0.014, 1.695)),
        Vector((-0.266, -0.045, 1.475)),
        Vector((-0.205, -0.115, 1.385)),
        n=18,
    )
    r_arm_rads = [0.048, 0.050, 0.049, 0.046, 0.044, 0.042, 0.040, 0.039, 0.038,
                  0.037, 0.036, 0.035, 0.033, 0.031, 0.029, 0.027, 0.025, 0.023, 0.021]
    parts.append(obj_from_bmesh("ArmRight", bm_tube(r_arm_pts, r_arm_rads, sides=16),
                                "PolishedMarble", smooth=True, auto_smooth_deg=180.0))
    # Right hand cradling urn shoulder
    rh_bm = bm_ellipsoid(0.030, 0.038, 0.020, u_segs=12, v_segs=10, center=(-0.195, -0.118, 1.382))
    parts.append(obj_from_bmesh("HandRight", rh_bm, "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Left arm (+X side): starts smoothly inside left shoulder, bent gracefully holding flowing toga drapery!
    l_arm_pts = bezier3(
        Vector((0.118, 0.004, 1.738)),
        Vector((0.246, 0.010, 1.705)),
        Vector((0.256, -0.070, 1.505)),
        Vector((0.170, -0.145, 1.470)),
        n=18,
    )
    l_arm_rads = [0.048, 0.050, 0.049, 0.046, 0.044, 0.042, 0.040, 0.039, 0.038,
                  0.037, 0.036, 0.034, 0.032, 0.030, 0.028, 0.026, 0.024, 0.022, 0.020]
    parts.append(obj_from_bmesh("ArmLeft", bm_tube(l_arm_pts, l_arm_rads, sides=16),
                                "PolishedMarble", smooth=True, auto_smooth_deg=180.0))
    lh_bm = bm_ellipsoid(0.028, 0.036, 0.020, u_segs=12, v_segs=10, center=(0.155, -0.150, 1.468))
    parts.append(obj_from_bmesh("HandLeft", lh_bm, "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Cascading marble drapery fold gathered & draped naturally over the left forearm down to pedestal!
    drape_rings = []
    for iv in range(22):
        t = iv / 21.0
        # Soft rounded top cuff wrapping right over the left forearm (z = 1.505 -> 0.72m)
        z = 1.508 - t * 0.788
        cx = 0.210 - 0.015 * math.sin(t * math.pi)
        cy = -0.098 + 0.040 * t
        # Smooth pinch/gather over the forearm at t < 0.14 so there is NO flat cut cylinder top!
        top_taper = math.sin(min(1.0, t / 0.14) * math.pi * 0.5)
        ring = []
        for iu in range(22):
            a = 2.0 * math.pi * iu / 22
            fold = (0.014 * math.sin(a * 4.0 + t * 5.0) + 0.007 * math.cos(a * 7.0 - t * 3.0)) * top_taper
            rx = (0.014 + (0.032 + 0.030 * t) * top_taper) + fold
            ry = (0.018 + (0.036 + 0.022 * t) * top_taper) + fold * 0.8
            ring.append(Vector((cx + rx * math.cos(a), cy + ry * math.sin(a), z)))
        drape_rings.append(ring)
    parts.append(obj_from_bmesh("DraperyCascade", bm_loft(drape_rings),
                                "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Soft gathered drapery folds sweeping over left shoulder & diagonally across torso to right hip
    sash_prof = [(math.cos(2 * math.pi * k / 12) * 1.45, math.sin(2 * math.pi * k / 12) * 0.52) for k in range(12)]
    for idx, (dz, thick) in enumerate([(0.0, 0.024), (-0.026, 0.020)]):
        sash_pts = bezier3(
            Vector((0.150, -0.005, 1.758 + dz * 0.4)),
            Vector((0.068, -0.142, 1.655 + dz)),
            Vector((-0.055, -0.140, 1.525 + dz)),
            Vector((-0.145, -0.045, 1.430 + dz * 0.5)),
            n=14,
        )
        parts.append(obj_from_bmesh(f"ShoulderDraperyFront_{idx}", bm_tube(sash_pts, thick, profile_2d=sash_prof),
                                    "PolishedMarble", smooth=True, auto_smooth_deg=180.0))
    back_sash = bezier3(
        Vector((0.150, 0.010, 1.758)),
        Vector((0.065, 0.132, 1.655)),
        Vector((-0.075, 0.125, 1.520)),
        Vector((-0.145, -0.025, 1.425)),
        n=14,
    )
    parts.append(obj_from_bmesh("ShoulderDraperyBack", bm_tube(back_sash, 0.026, profile_2d=sash_prof),
                                "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Classical marble water urn (Hydria) & support pedestal beside right leg (-X side)
    urn_cx, urn_cy = -0.225, -0.055
    urn_prof = [
        (0.088, 0.678), (0.088, 0.720), (0.072, 0.760), (0.070, 0.960),  # Marble pillar strut
        (0.082, 0.985), (0.062, 1.005),  # Urn foot
        (0.048, 1.030), (0.095, 1.110), (0.126, 1.210), (0.122, 1.290),
        (0.085, 1.355), (0.050, 1.390), (0.048, 1.445), (0.070, 1.475), (0.064, 1.482),
        (0.044, 1.460), (0.042, 1.400),
    ]
    urn_bm = bm_lathe(urn_prof, segments=26, center_xy=(urn_cx, urn_cy))
    parts.append(obj_from_bmesh("WaterUrn", urn_bm, "PolishedMarble", smooth=True, auto_smooth_deg=55.0))

    # Urn sculpted handle
    uh_pts = bezier3(
        Vector((urn_cx - 0.052, urn_cy, 1.455)),
        Vector((urn_cx - 0.135, urn_cy, 1.435)),
        Vector((urn_cx - 0.145, urn_cy, 1.315)),
        Vector((urn_cx - 0.105, urn_cy, 1.265)),
        n=12,
    )
    parts.append(obj_from_bmesh("UrnHandle", bm_tube(uh_pts, 0.012, sides=10),
                                "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "StatueClassical", origin=(0, 0, 0), smooth=True, auto_smooth_deg=55.0, uv_scale=1.4)
    return [hero]


# --- 2. bust_imperial.glb (1.55m tall) ---
def build_bust_imperial() -> list[bpy.types.Object]:
    parts = []

    # Square chamfered plinth base (0.0 .. 0.085m)
    parts.append(obj_from_bmesh("PlinthBase", bm_box(0.42, 0.42, 0.085, center=(0, 0, 0.0425), bevel=0.008, bevel_segs=2),
                                "PolishedMarble", smooth=True, auto_smooth_deg=35.0))

    # Attic column base (0.085 .. 0.185m)
    attic_prof = [
        (0.195, 0.085), (0.205, 0.100), (0.195, 0.118),  # Lower torus
        (0.172, 0.134), (0.168, 0.146),  # Scotia
        (0.180, 0.160), (0.178, 0.174), (0.162, 0.185),  # Upper torus
    ]
    parts.append(obj_from_bmesh("AtticBase", bm_lathe(attic_prof, segments=36),
                                "PolishedMarble", smooth=True, auto_smooth_deg=45.0))

    # Fluted cylindrical marble column shaft (0.185 .. 0.875m, 16 authentic concave Roman flutes!)
    flute_z = [0.185, 0.200, 0.215, 0.240, 0.350, 0.520, 0.700, 0.820, 0.845, 0.860, 0.875]
    flute_prof = []
    for z in flute_z:
        t = (z - 0.185) / (0.875 - 0.185)
        # Subtle classical entasis taper
        r = 0.156 - 0.010 * t + 0.003 * math.sin(t * math.pi)
        flute_prof.append((r, z))

    def flute_mod(ang: float, z: float, r: float) -> float:
        # Smooth semi-circular flute termination near top and bottom of shaft
        if z <= 0.205 or z >= 0.855:
            return r
        fade = min(1.0, (z - 0.205) / 0.032, (0.855 - z) / 0.032)
        phase = (ang * 16.0 / (2.0 * math.pi)) % 1.0  # 16 flutes
        # Flat narrow fillet (0..0.18) + concave semicircular channel (0.18..1.0)
        if phase < 0.18:
            depth = 0.0
        else:
            u = (phase - 0.18) / 0.82
            depth = math.sin(u * math.pi) * 0.0115
        return r - depth * fade

    # 96 radial segments = 6 segments per flute for crisp concave flutes & fillets
    parts.append(obj_from_bmesh("FlutedShaft", bm_lathe(flute_prof, segments=96, radius_mod_fn=flute_mod),
                                "PolishedMarble", smooth=True, auto_smooth_deg=42.0))

    # Molded capital necking & abacus (0.875 .. 0.985m)
    cap_prof = [
        (0.148, 0.875), (0.158, 0.888), (0.148, 0.900),  # Astragal bead
        (0.165, 0.918), (0.190, 0.942), (0.198, 0.955),  # Echinus ovolo
    ]
    parts.append(obj_from_bmesh("CapitalMould", bm_lathe(cap_prof, segments=36),
                                "PolishedMarble", smooth=True, auto_smooth_deg=45.0))
    parts.append(obj_from_bmesh("CapitalAbacus", bm_box(0.36, 0.36, 0.036, center=(0, 0, 0.970), bevel=0.005, bevel_segs=2),
                                "PolishedMarble", smooth=True, auto_smooth_deg=35.0))

    # Turned Roman marble socle (0.988 .. 1.115m) + curved Roman name tablet (tabula)
    socle_prof = [
        (0.105, 0.988), (0.108, 1.005), (0.098, 1.022),
        (0.072, 1.045), (0.062, 1.072), (0.082, 1.095), (0.092, 1.115),
    ]
    parts.append(obj_from_bmesh("TurnedSocle", bm_lathe(socle_prof, segments=32),
                                "PolishedMarble", smooth=True, auto_smooth_deg=48.0))
    tab_bm = bm_box(0.14, 0.025, 0.048, center=(0, -0.078, 1.092), bevel=0.005, bevel_segs=2)
    parts.append(obj_from_bmesh("SocleTabula", tab_bm, "PolishedMarble", smooth=True, auto_smooth_deg=42.0))

    # Draped Imperial shoulders (Paludamentum cloak over armored torso, 1.10 .. 1.32m)
    bust_rings = []
    n_u = 36
    n_v = 16
    for iv in range(n_v + 1):
        t = iv / n_v
        z = 1.105 + t * 0.215
        # Classic Roman semi-circular/arched bust cut: narrow waist stem -> wide broad shoulders -> neck collar
        if t < 0.68:
            u = t / 0.68
            rx = 0.085 + 0.145 * math.sin(u * math.pi * 0.52)
            ry = 0.078 + 0.048 * math.sin(u * math.pi * 0.55)
        else:
            u = (t - 0.68) / 0.32
            rx = 0.230 * (1.0 - u) + 0.062 * u
            ry = 0.125 * (1.0 - u) + 0.062 * u

        ring = []
        for iu in range(n_u):
            ang = 2.0 * math.pi * iu / n_u
            ca, sa = math.cos(ang), math.sin(ang)
            # Hollow out lower back slightly like an authentic hollowed Roman marble bust
            back_scoop = 0.025 * max(0.0, sa) * (1.0 - t)
            # Bold diagonal Roman paludamentum cloak folds sweeping from right shoulder (+X/-X) to left chest
            diag = ca * 2.4 + t * 3.8
            cloak_fold = 0.011 * math.sin(diag * 3.2) * (0.4 + 0.6 * max(0.0, -sa)) * math.sin(t * math.pi)
            # Thick layered shoulder roll on left shoulder (+X)
            sh_roll = 0.022 * math.exp(-((ca - 0.72) / 0.35) ** 2 - ((t - 0.68) / 0.22) ** 2)
            px = (rx + cloak_fold + sh_roll) * ca
            py = (ry + cloak_fold * 0.9 - back_scoop) * sa
            ring.append(Vector((px, py, z)))
        bust_rings.append(ring)

    parts.append(obj_from_bmesh("ImperialShoulders", bm_loft(bust_rings),
                                "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Sculpted heavy folded cloak sash swept across front chest + circular fibula clasp on right shoulder
    for idx, (dz, thick) in enumerate([(0.0, 0.022), (-0.028, 0.019), (-0.056, 0.016)]):
        s_pts = bezier3(
            Vector((-0.145, -0.055, 1.275 + dz * 0.3)),
            Vector((-0.055, -0.132, 1.225 + dz)),
            Vector((0.085, -0.128, 1.195 + dz)),
            Vector((0.185, -0.035, 1.245 + dz * 0.5)),
            n=14,
        )
        parts.append(obj_from_bmesh(f"CloakFold_{idx}", bm_tube(s_pts, thick, sides=10),
                                    "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Circular Imperial fibula brooch pinning the cloak on the right shoulder (-X)
    fib_bm = bm_cylinder(0.028, 0.024, 0.016, segs=20, center=(-0.132, -0.068, 1.275))
    bmesh.ops.rotate(fib_bm, matrix=Matrix.Rotation(math.radians(38), 3, "X") @ Matrix.Rotation(math.radians(-28), 3, "Y"),
                     cent=(-0.132, -0.068, 1.275), verts=fib_bm.verts)
    parts.append(obj_from_bmesh("FibulaClasp", fib_bm, "GildedBronze", smooth=True, auto_smooth_deg=45.0))

    # Dignified strong Roman neck (1.29 .. 1.39m)
    neck_bm = bm_tube([Vector((0, 0.005, 1.290)), Vector((0, -0.002, 1.340)), Vector((0, -0.006, 1.392))],
                      [0.064, 0.056, 0.057], sides=20)
    parts.append(obj_from_bmesh("ImperialNeck", neck_bm, "PolishedMarble", smooth=True, auto_smooth_deg=180.0))

    # Dignified Imperial Portrait Head with beard, brow, aquiline nose, curled hair
    # Center at z = 1.412m with scale = 0.99 -> top of curls at exact 1.55m!
    head_c = Vector((0.0, -0.012, 1.412))
    head_scale = 0.99
    parts.extend(make_classical_head(
        "EmperorHead", "PolishedMarble",
        center=head_c, scale=head_scale, male_imperial=True, yaw_deg=-7.0, pitch_deg=3.0
    ))

    # Gilded Bronze Imperial Laurel Wreath hugging temples and meeting over the brow!
    head_rot = Matrix.Rotation(math.radians(-7.0), 3, "Z") @ Matrix.Rotation(math.radians(3.0), 3, "X")

    def hx(pt: Vector) -> Vector:
        return head_c + (head_rot @ (pt * head_scale))

    for side in (-1.0, 1.0):
        # Curved golden branch stem from nape around temple to center forehead
        stem_pts = []
        for i in range(15):
            t = i / 14.0  # 0 at nape, 1 at forehead apex
            ang = math.pi * 0.5 - t * (math.pi * 0.96)  # +pi/2 (back +Y) -> -pi/2 (front -Y)
            rx = 0.104 * (1.0 - 0.06 * t)
            ry = 0.114 * (1.0 - 0.04 * t)
            x = side * rx * math.cos(ang)
            y = ry * math.sin(ang) + 0.012
            z = 0.008 + 0.078 * math.pow(t, 0.85)
            stem_pts.append(hx(Vector((x, y, z))))
        parts.append(obj_from_bmesh(f"LaurelStem_{side}", bm_tube(stem_pts, 0.0042, sides=8),
                                    "GildedBronze", smooth=True, auto_smooth_deg=180.0))

        # 13 sculpted paired bay leaves along each golden branch (26 leaves total!)
        for i in range(1, 14):
            t = i / 14.0
            p_cur = stem_pts[i]
            tang = (stem_pts[min(14, i + 1)] - stem_pts[max(0, i - 1)]).normalized()
            radial = (p_cur - hx(Vector((0, 0.01, 0.03)))).normalized()
            up_n = tang.cross(radial).normalized()
            for pair_sgn in (-1.0, 1.0):
                # Pointed oval laurel leaf with central vein ridge
                lbm = bm_ellipsoid(0.017, 0.0075, 0.0028, u_segs=8, v_segs=6,
                                   deform_fn=lambda x, y, z, n: (x, y * (1.0 - 0.35 * abs(n.x)), z + 0.0012 * (1.0 - abs(n.y))))
                leaf_dir = (tang * 0.72 + up_n * (pair_sgn * 0.55) + radial * 0.25).normalized()
                leaf_side = leaf_dir.cross(radial).normalized()
                leaf_norm = leaf_side.cross(leaf_dir).normalized()
                rot_m = Matrix((leaf_dir, leaf_side, leaf_norm)).transposed()
                bmesh.ops.transform(lbm, matrix=rot_m.to_4x4(), verts=lbm.verts)
                bmesh.ops.translate(lbm, vec=p_cur + leaf_dir * 0.013 + radial * 0.003, verts=lbm.verts)
                parts.append(obj_from_bmesh(f"Leaf_{side}_{i}_{pair_sgn}", lbm, "GildedBronze",
                                            smooth=True, auto_smooth_deg=180.0))

        # Trailing golden ribbon (lemniscus) at the nape
        rib_pts = bezier3(
            hx(Vector((side * 0.010, 0.118, 0.006))),
            hx(Vector((side * 0.035, 0.128, -0.035))),
            hx(Vector((side * 0.045, 0.105, -0.085))),
            hx(Vector((side * 0.060, 0.080, -0.130))),
            n=10,
        )
        rib_prof = [(math.cos(2 * math.pi * k / 8) * 1.6, math.sin(2 * math.pi * k / 8) * 0.35) for k in range(8)]
        parts.append(obj_from_bmesh(f"LaurelRibbon_{side}", bm_tube(rib_pts, 0.0045, profile_2d=rib_prof),
                                    "GildedBronze", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "BustImperial", origin=(0, 0, 0), smooth=True, auto_smooth_deg=52.0, uv_scale=1.6)
    return [hero]


# --- 3. lion_spout.glb (0.56m diameter, facing +Z in glTF = -Y in Blender, origin at wall back (0,0,0)) ---
def build_lion_spout() -> list[bpy.types.Object]:
    parts = []
    # Note: wall plane is Y = 0 in Blender; protrusion is strictly along -Y (= glTF +Z)!

    # Ornate circular rosette backplate (radius 0.28m -> diameter 0.56m)
    # Build revolved along Z then rotate +90deg around X so local +Z becomes Blender -Y (glTF +Z)!
    rot_front = Matrix.Rotation(math.pi / 2.0, 3, "X")  # (x, y, z) -> (x, -z, y)

    def to_front(bm: bmesh.types.BMesh):
        bmesh.ops.rotate(bm, matrix=rot_front, verts=bm.verts)
        return bm

    plaque_prof = [
        (0.280, 0.000), (0.280, 0.018), (0.272, 0.026), (0.258, 0.028),
        (0.246, 0.020), (0.232, 0.022), (0.222, 0.034), (0.205, 0.036),
        (0.180, 0.028), (0.120, 0.030), (0.040, 0.030),
    ]
    pbm = to_front(bm_lathe(plaque_prof, segments=48))
    parts.append(obj_from_bmesh("RosettePlaque", pbm, "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))

    # 36 beaded bronze pearls around outer rosette rim + 16 scalloped acanthus relief petals
    for i in range(36):
        a = 2.0 * math.pi * i / 36
        bbm = bm_ellipsoid(0.010, 0.009, 0.010, u_segs=8, v_segs=6,
                           center=(0.264 * math.cos(a), -0.028, 0.264 * math.sin(a)))
        parts.append(obj_from_bmesh(f"Bead_{i}", bbm, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    for i in range(16):
        a = 2.0 * math.pi * i / 16
        # Raised teardrop rosette petal radiating at radius 0.21m
        pet = bm_ellipsoid(0.038, 0.014, 0.016, u_segs=10, v_segs=8)
        bmesh.ops.rotate(pet, matrix=Matrix.Rotation(a, 3, "Y"), verts=pet.verts)
        bmesh.ops.translate(pet, vec=Vector((0.205 * math.cos(a), -0.034, 0.205 * math.sin(a))), verts=pet.verts)
        parts.append(obj_from_bmesh(f"Petal_{i}", pet, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # 4 corner mounting boss bolts
    for a_deg in (45, 135, 225, 315):
        a = math.radians(a_deg)
        bolt = to_front(bm_cylinder(0.016, 0.013, 0.022, segs=6, center=(0, 0, 0.028)))
        bmesh.ops.translate(bolt, vec=Vector((0.238 * math.cos(a), 0.0, 0.238 * math.sin(a))), verts=bolt.verts)
        parts.append(obj_from_bmesh(f"Bolt_{a_deg}", bolt, "AntiqueBronze", smooth=True, auto_smooth_deg=35.0))

    # Two concentric rings of sculpted radial wavy lion mane tufts (18 outer + 14 inner S-wave flame tufts)
    for ring_idx, (count, r_in, r_out, y_base, thick, phase_off) in enumerate([
        (18, 0.115, 0.228, -0.042, 0.024, 0.0),
        (14, 0.088, 0.178, -0.072, 0.022, math.pi / 14.0),
    ]):
        for i in range(count):
            a = 2.0 * math.pi * i / count + phase_off
            ca, sa = math.cos(a), math.sin(a)
            ta, tb = -sa, ca  # tangent
            # Skip directly under open roaring chin on inner ring so lower jaw & spout are clear
            if ring_idx == 1 and sa < -0.78 and abs(ca) < 0.35:
                continue
            wave_sgn = 1.0 if (i % 2 == 0) else -1.0
            pts = bezier3(
                Vector((r_in * ca, y_base - 0.022, r_in * sa)),
                Vector(((r_in * 0.65 + r_out * 0.35) * ca + ta * 0.022 * wave_sgn, y_base - 0.030, (r_in * 0.65 + r_out * 0.35) * sa + tb * 0.022 * wave_sgn)),
                Vector(((r_in * 0.30 + r_out * 0.70) * ca - ta * 0.018 * wave_sgn, y_base - 0.015, (r_in * 0.30 + r_out * 0.70) * sa - tb * 0.018 * wave_sgn)),
                Vector((r_out * ca + ta * 0.008 * wave_sgn, y_base + 0.006, r_out * sa + tb * 0.008 * wave_sgn)),
                n=8,
            )
            rads = [thick * (1.0 - 0.78 * (k / 8.0)) * (0.85 + 0.25 * math.sin(k * math.pi / 8.0)) for k in range(9)]
            parts.append(obj_from_bmesh(f"Mane_{ring_idx}_{i}", bm_tube(pts, rads, sides=8),
                                        "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Sculpted Lion Head Relief (domed forehead, heavy brows, eyes, broad snout, cheeks, ears, open mouth)
    head_bm = bmesh.new()
    bmesh.ops.create_uvsphere(head_bm, u_segments=28, v_segments=20, radius=1.0)
    for v in head_bm.verts:
        nx, ny, nz = v.co.x, v.co.y, v.co.z
        x = nx * 0.118
        y = ny * 0.085 - 0.072  # Protrudes to -0.157
        z = nz * 0.122 + 0.015

        if ny < 0.0:
            # Heavy feline overhanging brow ridges
            for sx in (-0.36, 0.36):
                brow = math.exp(-((nx - sx) / 0.26) ** 2 - ((nz - 0.34) / 0.16) ** 2)
                y -= brow * 0.024
                z += brow * 0.006
            # Central roaring brow furrow
            furrow = math.exp(-(nx / 0.12) ** 2 - ((nz - 0.38) / 0.22) ** 2)
            y += furrow * 0.014
            # Deep feline eye sockets
            for sx in (-0.38, 0.38):
                sock = math.exp(-((nx - sx) / 0.15) ** 2 - ((nz - 0.16) / 0.10) ** 2)
                y += sock * 0.018
            # Broad powerful lion nose bridge
            bridge = math.exp(-(nx / 0.22) ** 2) * math.exp(-((nz + 0.02) / 0.26) ** 2)
            y -= bridge * 0.026
            # Open roaring mouth cavity below snout (nz < -0.25)
            mouth = math.exp(-(nx / 0.36) ** 2 - ((nz + 0.48) / 0.22) ** 2)
            y += mouth * 0.048
        v.co = Vector((x, min(-0.025, y), z))
    parts.append(obj_from_bmesh("LionCranium", head_bm, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Prominent rounded feline eyes & eyelids
    for sgn in (-1.0, 1.0):
        eye = bm_ellipsoid(0.017, 0.014, 0.012, u_segs=10, v_segs=8, center=(sgn * 0.044, -0.145, 0.036))
        parts.append(obj_from_bmesh(f"LionEye_{sgn}", eye, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
        # Rounded lion ears peeking through upper mane
        ear = bm_ellipsoid(0.026, 0.018, 0.028, u_segs=10, v_segs=8, center=(sgn * 0.095, -0.092, 0.108))
        parts.append(obj_from_bmesh(f"LionEar_{sgn}", ear, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Broad triangular feline nose pad
    nose_bm = bm_ellipsoid(0.032, 0.022, 0.022, u_segs=12, v_segs=10,
                           center=(0.0, -0.172, -0.005),
                           deform_fn=lambda x, y, z, n: (x * (1.0 + 0.25 * n.z), y, z))
    parts.append(obj_from_bmesh("LionNose", nose_bm, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Plump sculpted whisker muzzle pads (left & right cheeks)
    for sgn in (-1.0, 1.0):
        muzzle = bm_ellipsoid(0.046, 0.036, 0.032, u_segs=14, v_segs=10,
                              center=(sgn * 0.038, -0.155, -0.036))
        parts.append(obj_from_bmesh(f"MuzzlePad_{sgn}", muzzle, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
        # Upper canine fangs flanking the water spout!
        fang = bm_cylinder(0.002, 0.0085, 0.028, segs=8, center=(sgn * 0.034, -0.150, -0.068))
        parts.append(obj_from_bmesh(f"Fang_{sgn}", fang, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Lower jaw & roaring chin framing beneath the spout
    jaw = bm_ellipsoid(0.048, 0.034, 0.024, u_segs=14, v_segs=10, center=(0.0, -0.132, -0.105))
    parts.append(obj_from_bmesh("LowerJaw", jaw, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Projecting curved thick-walled bronze water spout pipe emerging from open lion mouth!
    # Sweeps from y = -0.09 (inside mouth) out to y = -0.265m, curving gently downward for water arc!
    spout_pts = bezier3(
        Vector((0.0, -0.085, -0.060)),
        Vector((0.0, -0.155, -0.064)),
        Vector((0.0, -0.220, -0.080)),
        Vector((0.0, -0.262, -0.112)),
        n=14,
    )
    # Build hollow thick-walled pipe (outer wall + rolled flared lip + inner bore)
    n_sp = 20
    outer_rings, inner_rings = [], []
    tangents = []
    for i in range(len(spout_pts)):
        t = spout_pts[min(len(spout_pts) - 1, i + 1)] - spout_pts[max(0, i - 1)]
        tangents.append(t.normalized())
    for i, p in enumerate(spout_pts):
        u = i / (len(spout_pts) - 1)
        # Flared classical lip at the very tip
        flare = 0.007 * math.pow(max(0.0, (u - 0.80) / 0.20), 2.0)
        r_out = 0.028 - 0.004 * u + flare
        r_in = 0.019 - 0.002 * u + flare * 0.35
        t_vec = tangents[i]
        right = Vector((1, 0, 0))
        up_v = right.cross(t_vec).normalized()
        outer_rings.append([p + right * (r_out * math.cos(2 * math.pi * k / n_sp)) + up_v * (r_out * math.sin(2 * math.pi * k / n_sp)) for k in range(n_sp)])
        inner_rings.append([p + right * (r_in * math.cos(2 * math.pi * k / n_sp)) + up_v * (r_in * math.sin(2 * math.pi * k / n_sp)) for k in range(n_sp)])

    # Combine outer wall -> lip -> reversed inner wall into one watertight loft!
    pipe_rings = outer_rings + list(reversed(inner_rings))
    spout_bm = bm_loft(pipe_rings, closed_u=True, cap_start=False, cap_end=False)
    parts.append(obj_from_bmesh("SpoutPipe", spout_bm, "AntiqueBronze", smooth=True, auto_smooth_deg=55.0))

    hero = join_objects(parts, "LionSpout", origin=(0, 0, 0), smooth=True, auto_smooth_deg=52.0, uv_scale=2.2)
    return [hero]


# --- 4. brazier_iron.glb (1.12m tall) ---
def build_brazier_iron() -> list[bpy.types.Object]:
    parts = []

    # Three curved cabriole tripod legs (120 deg apart) with sculpted bronze lion-paw feet & scroll brackets
    for i in range(3):
        ang = i * (2.0 * math.pi / 3.0)
        ca, sa = math.cos(ang), math.sin(ang)
        ta, tb = -sa, ca

        def cyl_pt(r: float, z: float, t_off: float = 0.0) -> Vector:
            return Vector((r * ca + t_off * ta, r * sa + t_off * tb, z))

        # Bronze floor pad + sculpted lion-paw foot (z = 0.0 .. 0.075m)
        pad = bm_cylinder(0.050, 0.044, 0.018, segs=16, center=cyl_pt(0.325, 0.009))
        parts.append(obj_from_bmesh(f"FootPad_{i}", pad, "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))
        paw = bm_ellipsoid(0.036, 0.046, 0.030, u_segs=12, v_segs=10)
        bmesh.ops.rotate(paw, matrix=Matrix.Rotation(ang - math.pi / 2, 3, "Z"), verts=paw.verts)
        bmesh.ops.translate(paw, vec=cyl_pt(0.320, 0.038), verts=paw.verts)
        parts.append(obj_from_bmesh(f"LionPaw_{i}", paw, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
        # 3 sculpted bronze lion toes on each paw
        for toe_off in (-0.018, 0.0, 0.018):
            toe = bm_ellipsoid(0.011, 0.022, 0.013, u_segs=8, v_segs=6)
            bmesh.ops.rotate(toe, matrix=Matrix.Rotation(ang - math.pi / 2, 3, "Z"), verts=toe.verts)
            bmesh.ops.translate(toe, vec=cyl_pt(0.348 - abs(toe_off) * 0.4, 0.024, toe_off), verts=toe.verts)
            parts.append(obj_from_bmesh(f"PawToe_{i}", toe, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

        # S-curved forged iron cabriole leg (z = 0.05 .. 0.92m)
        leg_pts = bezier3(
            cyl_pt(0.312, 0.055),
            cyl_pt(0.245, 0.320),
            cyl_pt(0.175, 0.620),
            cyl_pt(0.305, 0.920),
            n=18,
        )
        sq_prof = [(-0.75, -1.0), (0.75, -1.0), (1.0, -0.75), (1.0, 0.75),
                   (0.75, 1.0), (-0.75, 1.0), (-1.0, 0.75), (-1.0, -0.75)]
        leg_rads = [0.024 - 0.005 * math.sin(k * math.pi / 18.0) for k in range(19)]
        parts.append(obj_from_bmesh(f"TripodLeg_{i}", bm_tube(leg_pts, leg_rads, profile_2d=sq_prof),
                                    "ForgedIron", smooth=True, auto_smooth_deg=42.0))

        # Decorative bronze scroll volute capital cradling the basin at top of each leg
        scroll_pts = bezier3(
            cyl_pt(0.295, 0.875),
            cyl_pt(0.365, 0.905),
            cyl_pt(0.382, 0.985),
            cyl_pt(0.335, 0.995),
            n=12,
        )
        parts.append(obj_from_bmesh(f"LegScroll_{i}", bm_tube(scroll_pts, 0.015, sides=10),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

        # Bronze collar sleeve where mid tension ring joins leg
        collar = bm_cylinder(0.032, 0.032, 0.048, segs=12, center=cyl_pt(0.232, 0.440))
        parts.append(obj_from_bmesh(f"LegCollar_{i}", collar, "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))

        # Inner radial stretcher bar meeting central bronze finial
        str_pts = [cyl_pt(0.228, 0.440), Vector((0.0, 0.0, 0.415))]
        parts.append(obj_from_bmesh(f"Stretcher_{i}", bm_tube(str_pts, 0.011, sides=8),
                                    "ForgedIron", smooth=True, auto_smooth_deg=45.0))

        # Hanging decorative bronze ring handle between legs (offset 60 deg)
        hang_ang = ang + math.pi / 3.0
        hca, hsa = math.cos(hang_ang), math.sin(hang_ang)
        boss = bm_ellipsoid(0.024, 0.024, 0.024, u_segs=10, v_segs=8, center=(0.312 * hca, 0.312 * hsa, 0.910))
        parts.append(obj_from_bmesh(f"RingBoss_{i}", boss, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
        ring_bm = bm_torus(0.048, 0.008, major_segs=18, minor_segs=8, axis="X")
        bmesh.ops.rotate(ring_bm, matrix=Matrix.Rotation(hang_ang, 3, "Z"), verts=ring_bm.verts)
        bmesh.ops.translate(ring_bm, vec=Vector((0.332 * hca, 0.332 * hsa, 0.862)), verts=ring_bm.verts)
        parts.append(obj_from_bmesh(f"DropRing_{i}", ring_bm, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Decorative bronze tension ring at mid-height (z = 0.44m) + center finial
    parts.append(obj_from_bmesh("TensionRing", bm_torus(0.230, 0.014, major_segs=36, minor_segs=10, center=(0, 0, 0.440)),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
    finial_prof = [(0.025, 0.380), (0.042, 0.415), (0.032, 0.445), (0.016, 0.475), (0.003, 0.495)]
    parts.append(obj_from_bmesh("CenterFinial", bm_lathe(finial_prof, segments=18),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=55.0))

    # Upper iron support cradle ring (z = 0.885m)
    parts.append(obj_from_bmesh("UpperCradle", bm_torus(0.300, 0.015, major_segs=36, minor_segs=10, center=(0, 0, 0.885)),
                                "ForgedIron", smooth=True, auto_smooth_deg=180.0))

    # Wide hammered fluted fire basin (z = 0.77 .. 1.03m, outer diam 0.68m)
    basin_prof = [
        (0.020, 0.770), (0.110, 0.782), (0.205, 0.818), (0.278, 0.878),
        (0.315, 0.945), (0.328, 0.995), (0.348, 1.022), (0.340, 1.032),
        (0.305, 1.025), (0.292, 0.992), (0.258, 0.928), (0.175, 0.868), (0.040, 0.855),
    ]

    def basin_flute(ang: float, z: float, r: float) -> float:
        # 24 hammered exterior flutes on the belly (0.80 < z < 0.99)
        if 0.80 < z < 0.99 and r > 0.20:
            fade = math.sin((z - 0.80) / 0.19 * math.pi)
            return r + 0.0075 * math.cos(ang * 24.0) * fade
        return r

    parts.append(obj_from_bmesh("FireBasin", bm_lathe(basin_prof, segments=72, radius_mod_fn=basin_flute),
                                "ForgedIron", smooth=True, auto_smooth_deg=48.0, uv_scale=2.0))

    # Rolled bronze rim lip + decorative rivet studs around basin perimeter
    parts.append(obj_from_bmesh("BasinBronzeRim", bm_torus(0.336, 0.016, major_segs=48, minor_segs=10, center=(0, 0, 1.022)),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
    for i in range(18):
        a = 2.0 * math.pi * i / 18
        stud = bm_ellipsoid(0.009, 0.009, 0.007, u_segs=8, v_segs=6,
                            center=(0.336 * math.cos(a), 0.336 * math.sin(a), 1.036))
        parts.append(obj_from_bmesh(f"RimStud_{i}", stud, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Sculpted glowing ember bed dome inside basin (z = 0.94 .. 1.07m)
    ember_bed = bm_ellipsoid(0.285, 0.285, 0.088, u_segs=24, v_segs=12, center=(0, 0, 0.980),
                             deform_fn=lambda x, y, z, n: (x, y, max(-0.02, z + 0.014 * math.sin(x * 28) * math.cos(y * 28))))
    parts.append(obj_from_bmesh("EmberBed", ember_bed, "EmberGlow", smooth=True, auto_smooth_deg=180.0, uv_scale=2.5))

    # 30 sculpted irregular glowing charcoal chunks & ember lumps heaped up to 1.12m!
    rng = random.Random(314)
    for idx in range(30):
        # Concentric natural pile (higher at center, lower near rim)
        if idx < 6:
            rad = rng.uniform(0.0, 0.095)
            z_c = rng.uniform(1.065, 1.095)
        elif idx < 18:
            rad = rng.uniform(0.08, 0.195)
            z_c = rng.uniform(1.030, 1.072)
        else:
            rad = rng.uniform(0.17, 0.255)
            z_c = rng.uniform(1.005, 1.040)
        a = rng.uniform(0, 2.0 * math.pi)
        sx = rng.uniform(0.024, 0.048)
        sy = rng.uniform(0.020, 0.038)
        sz = rng.uniform(0.018, 0.032)
        cbm = bmesh.new()
        bmesh.ops.create_icosphere(cbm, subdivisions=2, radius=1.0)
        for v in cbm.verts:
            jitter = 0.78 + 0.36 * abs(math.sin(v.co.x * 7.3 + idx) * math.cos(v.co.y * 6.1 - idx))
            v.co = Vector((v.co.x * sx * jitter, v.co.y * sy * jitter, v.co.z * sz * jitter))
        rot = Euler((rng.uniform(0, 3.14), rng.uniform(0, 3.14), rng.uniform(0, 3.14))).to_matrix()
        bmesh.ops.rotate(cbm, matrix=rot, verts=cbm.verts)
        bmesh.ops.translate(cbm, vec=Vector((rad * math.cos(a), rad * math.sin(a), z_c)), verts=cbm.verts)
        # Keep top peak <= 1.12m
        for v in cbm.verts:
            if v.co.z > 1.120:
                v.co.z = 1.120 - (v.co.z - 1.120) * 0.2
        mat_c = "EmberGlow" if (idx % 4 != 0) else "ForgedIron"
        parts.append(obj_from_bmesh(f"Coal_{idx}", cbm, mat_c, smooth=False, auto_smooth_deg=30.0, uv_scale=4.0))

    hero = join_objects(parts, "BrazierIron", origin=(0, 0, 0), smooth=True, auto_smooth_deg=48.0, uv_scale=2.0)
    return [hero]


# --- 5. oil_lamp_hanging.glb (origin at ceiling ring (0,0,0), hanging down to y = -1.15m in glTF = z = -1.15m in Bl) ---
def build_oil_lamp_hanging() -> list[bpy.types.Object]:
    parts = []

    # Ceiling rosette mounting disc flush at z = 0.0 + suspension ring centered at (0, 0, 0)
    ceil_prof = [(0.078, 0.000), (0.078, -0.010), (0.068, -0.018), (0.052, -0.022), (0.024, -0.032), (0.014, -0.044)]
    parts.append(obj_from_bmesh("CeilingRosette", bm_lathe(ceil_prof, segments=24),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))
    # Main ceiling mounting ring at origin
    parts.append(obj_from_bmesh("CeilingRing", bm_torus(0.026, 0.0055, major_segs=20, minor_segs=8, axis="Y", center=(0, 0, -0.055)),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
    # Lower junction ring holding the 3 suspension chains
    parts.append(obj_from_bmesh("ChainHubRing", bm_torus(0.028, 0.005, major_segs=20, minor_segs=8, axis="Z", center=(0, 0, -0.095)),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Three delicate interlocked bronze chain strands (120 deg apart) descending from z = -0.095 to -0.845m
    n_links = 22
    for c in range(3):
        ang = c * (2.0 * math.pi / 3.0) + math.pi / 4.0  # Offset from the 4 spouts!
        ca, sa = math.cos(ang), math.sin(ang)
        p_top = Vector((0.028 * ca, 0.028 * sa, -0.095))
        p_bot = Vector((0.135 * ca, 0.135 * sa, -0.855))
        span = p_bot - p_top
        dir_v = span.normalized()
        link_step = span.length / n_links
        # Rotation aligning local Z along chain direction
        quat = Vector((0, 0, -1)).rotation_difference(dir_v)
        rot_chain = quat.to_matrix()

        for k in range(n_links):
            t = (k + 0.5) / n_links
            pos = p_top.lerp(p_bot, t)
            # Oval chain link: torus stretched slightly along chain axis, alternating 90 deg twist!
            lbm = bm_torus(0.0115, 0.0028, major_segs=10, minor_segs=6, axis="Y")
            bmesh.ops.scale(lbm, vec=(0.72, 1.0, 1.55), verts=lbm.verts)
            twist = Matrix.Rotation((math.pi / 2.0) * (k % 2) + ang, 3, "Z")
            bmesh.ops.rotate(lbm, matrix=rot_chain @ twist, verts=lbm.verts)
            bmesh.ops.translate(lbm, vec=pos, verts=lbm.verts)
            parts.append(obj_from_bmesh(f"Chain_{c}_{k}", lbm, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

        # Ornate bronze suspension lug ring on lamp rim
        lug = bm_torus(0.016, 0.0042, major_segs=12, minor_segs=6, axis="Y")
        bmesh.ops.rotate(lug, matrix=Matrix.Rotation(ang + math.pi / 2, 3, "Z"), verts=lug.verts)
        bmesh.ops.translate(lug, vec=p_bot + Vector((0, 0, -0.012)), verts=lug.verts)
        parts.append(obj_from_bmesh(f"LampLug_{c}", lug, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Central Roman bronze oil reservoir bowl + hinged lid + acorn bottom finial reaching exact z = -1.15m!
    lamp_prof = [
        (0.002, -1.150), (0.012, -1.132), (0.022, -1.110), (0.016, -1.090),
        (0.026, -1.078), (0.018, -1.066),  # Turned acorn finial
        (0.068, -1.052), (0.112, -1.028), (0.146, -0.988), (0.158, -0.942),
        (0.152, -0.905), (0.162, -0.885), (0.148, -0.872),  # Moulded rim
        (0.118, -0.866), (0.072, -0.858), (0.056, -0.840), (0.064, -0.828),
        (0.044, -0.818), (0.022, -0.798), (0.010, -0.778), (0.002, -0.768),  # Central pine-cone lid finial
    ]
    parts.append(obj_from_bmesh("LampBody", bm_lathe(lamp_prof, segments=36),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=48.0))

    # Four ornate Roman volute nozzles radiating at 0, 90, 180, 270 deg + warm glowing flames!
    for s in range(4):
        ang = s * (math.pi / 2.0)
        rot_z = Matrix.Rotation(ang, 3, "Z")

        # Curved sweeping bronze nozzle channel
        noz_pts = bezier3(
            Vector((0.125, 0.0, -0.945)),
            Vector((0.185, 0.0, -0.955)),
            Vector((0.232, 0.0, -0.935)),
            Vector((0.258, 0.0, -0.902)),
            n=12,
        )
        # Flared oval nozzle profile
        noz_prof = [(math.cos(2 * math.pi * k / 12) * 1.0, math.sin(2 * math.pi * k / 12) * 0.72) for k in range(12)]
        noz_rads = [0.044, 0.040, 0.036, 0.033, 0.030, 0.028, 0.027, 0.027, 0.028, 0.031, 0.035, 0.037, 0.034]
        nbm = bm_tube([rot_z @ p for p in noz_pts], noz_rads, profile_2d=noz_prof)
        parts.append(obj_from_bmesh(f"Nozzle_{s}", nbm, "AntiqueBronze", smooth=True, auto_smooth_deg=55.0))

        # Flared wick nozzle collar rim & dark recessed wick hole
        wick_pos = rot_z @ Vector((0.248, 0.0, -0.892))
        wrim = bm_torus(0.024, 0.006, major_segs=18, minor_segs=8, center=wick_pos)
        parts.append(obj_from_bmesh(f"WickRim_{s}", wrim, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

        # Twin decorative volute scrolls flanking each nozzle neck
        for side in (-1.0, 1.0):
            v1 = rot_z @ Vector((0.168, side * 0.032, -0.922))
            v2 = rot_z @ Vector((0.228, side * 0.034, -0.904))
            parts.append(obj_from_bmesh(f"VoluteA_{s}_{side}", bm_ellipsoid(0.012, 0.009, 0.012, u_segs=8, v_segs=6, center=v1),
                                        "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
            parts.append(obj_from_bmesh(f"VoluteB_{s}_{side}", bm_ellipsoid(0.011, 0.008, 0.011, u_segs=8, v_segs=6, center=v2),
                                        "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

        # Warm glowing sculpted teardrop wick flame (FlameGlow)
        fl_pts = [
            wick_pos + Vector((0, 0, 0.002)),
            wick_pos + Vector((0.002 * math.cos(ang), 0.002 * math.sin(ang), 0.018)),
            wick_pos + Vector((-0.003 * math.sin(ang), 0.003 * math.cos(ang), 0.038)),
            wick_pos + Vector((0.002 * math.sin(ang), -0.002 * math.cos(ang), 0.056)),
            wick_pos + Vector((0, 0, 0.072)),
        ]
        fl_rads = [0.007, 0.015, 0.012, 0.0055, 0.001]
        parts.append(obj_from_bmesh(f"WickFlame_{s}", bm_tube(fl_pts, fl_rads, sides=12),
                                    "FlameGlow", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "OilLampHanging", origin=(0, 0, 0), smooth=True, auto_smooth_deg=52.0, uv_scale=2.5)
    return [hero]


# --- 6. amphora_oil.glb (0.88m tall) ---
def build_amphora_oil() -> list[bpy.types.Object]:
    parts = []

    # Lathe-turned Roman terracotta bath oil amphora (z = 0.07 .. 0.88m)
    amp_prof = [
        (0.004, 0.070), (0.022, 0.082), (0.030, 0.110),  # Pointed amphora base toe
        (0.052, 0.155), (0.095, 0.230), (0.142, 0.320), (0.175, 0.410),
        (0.186, 0.475), (0.182, 0.525),  # Swollen belly
        # Subtle decorative horizontal ribbed shoulder rings
        (0.172, 0.555), (0.177, 0.565), (0.164, 0.578), (0.168, 0.588),
        (0.148, 0.608), (0.115, 0.635), (0.078, 0.662),
        (0.058, 0.688), (0.055, 0.750), (0.058, 0.815),  # Slender neck
        (0.064, 0.832), (0.086, 0.858), (0.088, 0.874), (0.078, 0.880),  # Flared rolled lip
        (0.056, 0.872), (0.044, 0.840), (0.042, 0.720),  # Hollow inner neck bore
    ]
    parts.append(obj_from_bmesh("AmphoraBody", bm_lathe(amp_prof, segments=36),
                                "TerracottaClay", smooth=True, auto_smooth_deg=58.0, uv_scale=1.8))

    # Graceful twin curved ribbed terracotta handles
    handle_prof = [
        (math.cos(2 * math.pi * k / 12) * 1.15, math.sin(2 * math.pi * k / 12) * 0.70 * (1.0 + 0.12 * math.cos(4 * math.pi * k / 12)))
        for k in range(12)
    ]
    for sgn in (-1.0, 1.0):
        h_pts = bezier3(
            Vector((sgn * 0.056, 0.0, 0.812)),
            Vector((sgn * 0.148, 0.0, 0.822)),
            Vector((sgn * 0.165, 0.0, 0.685)),
            Vector((sgn * 0.132, 0.0, 0.592)),
            n=16,
        )
        h_rads = [0.017 + 0.003 * (1.0 - math.sin(math.pi * k / 16.0)) for k in range(17)]
        parts.append(obj_from_bmesh(f"Handle_{sgn}", bm_tube(h_pts, h_rads, profile_2d=handle_prof),
                                    "TerracottaClay", smooth=True, auto_smooth_deg=180.0))

    # 3-legged bronze ring stand (z = 0.0 .. 0.44m)
    # Upper collar ring hugging belly at z = 0.395m (r = 0.180m) & lower ring at z = 0.165m (r = 0.115m)
    u_ring_prof = [(0.174, 0.376), (0.184, 0.382), (0.184, 0.412), (0.174, 0.418), (0.166, 0.412), (0.166, 0.382)]
    parts.append(obj_from_bmesh("StandUpperRing", bm_lathe(u_ring_prof, segments=36),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))
    parts.append(obj_from_bmesh("StandLowerRing", bm_torus(0.122, 0.0085, major_segs=32, minor_segs=8, center=(0, 0, 0.165)),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    for i in range(3):
        ang = i * (2.0 * math.pi / 3.0) + math.pi / 6.0
        ca, sa = math.cos(ang), math.sin(ang)
        # Gracefully arched bronze leg descending from upper scroll down to splayed hoof foot at z=0.0
        l_pts = bezier3(
            Vector((0.186 * ca, 0.186 * sa, 0.432)),
            Vector((0.195 * ca, 0.195 * sa, 0.310)),
            Vector((0.160 * ca, 0.160 * sa, 0.145)),
            Vector((0.205 * ca, 0.205 * sa, 0.015)),
            n=14,
        )
        parts.append(obj_from_bmesh(f"StandLeg_{i}", bm_tube(l_pts, 0.011, sides=10),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
        # Splayed bronze foot pad
        foot = bm_cylinder(0.024, 0.018, 0.018, segs=12, center=(0.206 * ca, 0.206 * sa, 0.009))
        parts.append(obj_from_bmesh(f"StandFoot_{i}", foot, "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))
        # Decorative bronze top finial rivet boss
        rivet = bm_ellipsoid(0.014, 0.014, 0.014, u_segs=8, v_segs=6, center=(0.188 * ca, 0.188 * sa, 0.397))
        parts.append(obj_from_bmesh(f"StandRivet_{i}", rivet, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
        # Brace connecting leg to lower stabilizing ring
        brace_pts = [Vector((0.172 * ca, 0.172 * sa, 0.175)), Vector((0.122 * ca, 0.122 * sa, 0.165))]
        parts.append(obj_from_bmesh(f"StandBrace_{i}", bm_tube(brace_pts, 0.007, sides=8),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "AmphoraOil", origin=(0, 0, 0), smooth=True, auto_smooth_deg=55.0, uv_scale=1.8)
    return [hero]


# --- 7. bench_marble.glb (2.20m wide X, 0.50m tall, 0.62m deep) ---
def build_bench_marble() -> list[bpy.types.Object]:
    parts = []

    # Bevelled Carrara marble slab seat top (2.20m x 0.62m, z = 0.415 .. 0.500m)
    # Multi-step moulded stone edge profile lofted around rectangle!
    slab_steps = [
        (2.12, 0.54, 0.415),
        (2.16, 0.58, 0.428),
        (2.20, 0.62, 0.450),
        (2.20, 0.62, 0.486),
        (2.175, 0.595, 0.500),
    ]
    slab_rings = []
    # 16 points around a chamfered rectangle per Z level
    cham = 0.022
    for w, d, z in slab_steps:
        hw, hd = w * 0.5, d * 0.5
        ring = [
            Vector((hw - cham, -hd, z)), Vector((hw, -hd + cham, z)),
            Vector((hw, hd - cham, z)), Vector((hw - cham, hd, z)),
            Vector((-hw + cham, hd, z)), Vector((-hw, hd - cham, z)),
            Vector((-hw, -hd + cham, z)), Vector((-hw + cham, -hd, z)),
        ]
        slab_rings.append(ring)
    parts.append(obj_from_bmesh("BenchSlab", bm_loft(slab_rings, closed_u=True, cap_start=True, cap_end=True),
                                "PolishedMarble", smooth=True, auto_smooth_deg=36.0, uv_scale=0.8))

    # Recessed under-seat marble stretcher apron (z = 0.375 .. 0.418m)
    apron = bm_box(1.72, 0.42, 0.044, center=(0, 0, 0.396), bevel=0.006, bevel_segs=2)
    parts.append(obj_from_bmesh("BenchApron", apron, "PolishedMarble", smooth=True, auto_smooth_deg=35.0, uv_scale=1.0))

    # Two sculpted classical Roman trapezophora lion-paw marble slab legs at x = ±0.82m
    for sgn in (-1.0, 1.0):
        lx = sgn * 0.82

        # Moulded floor plinth under each leg (z = 0.0 .. 0.045m)
        lbase = bm_box(0.185, 0.58, 0.045, center=(lx, 0, 0.0225), bevel=0.007, bevel_segs=2)
        parts.append(obj_from_bmesh(f"LegPlinth_{sgn}", lbase, "TravertineBase", smooth=True, auto_smooth_deg=35.0))

        # Sculpted hourglass-concave trapezophoron slab body (z = 0.04 .. 0.418m)
        leg_profile_yz = [
            (0.255, 0.042),
            (0.268, 0.078),  # Paw bulge
            (0.228, 0.130),
            (0.195, 0.205),  # Concave waist
            (0.215, 0.285),
            (0.268, 0.352),  # Upper volute scroll flare
            (0.278, 0.392),
            (0.260, 0.418),
        ]
        leg_rings = []
        hw = 0.068
        for hy, z in leg_profile_yz:
            ch = 0.015
            leg_rings.append([
                Vector((lx + hw - ch, -hy, z)), Vector((lx + hw, -hy + ch, z)),
                Vector((lx + hw, hy - ch, z)), Vector((lx + hw - ch, hy, z)),
                Vector((lx - hw + ch, hy, z)), Vector((lx - hw, hy - ch, z)),
                Vector((lx - hw, -hy + ch, z)), Vector((lx - hw + ch, -hy, z)),
            ])
        parts.append(obj_from_bmesh(f"Trapezophoron_{sgn}", bm_loft(leg_rings),
                                    "TravertineBase", smooth=True, auto_smooth_deg=38.0, uv_scale=1.2))

        # Front & rear sculpted lion-paw toes (y = ±0.27m, z = 0.04 .. 0.11m) + Ionic scroll volutes (z = 0.35m)
        for y_sgn in (-1.0, 1.0):
            # Lion paw knuckles & 4 carved claws
            paw = bm_ellipsoid(0.066, 0.048, 0.040, u_segs=12, v_segs=10, center=(lx, y_sgn * 0.258, 0.072))
            parts.append(obj_from_bmesh(f"BenchPaw_{sgn}_{y_sgn}", paw, "TravertineBase", smooth=True, auto_smooth_deg=180.0))
            for tx in (-0.042, -0.014, 0.014, 0.042):
                claw = bm_ellipsoid(0.014, 0.028, 0.022, u_segs=8, v_segs=6,
                                    center=(lx + tx, y_sgn * (0.292 - abs(tx) * 0.22), 0.056))
                parts.append(obj_from_bmesh(f"Claw_{sgn}_{y_sgn}", claw, "TravertineBase", smooth=True, auto_smooth_deg=180.0))

            # Projecting carved Roman Ionic scroll volute cylinder under bench seat
            vol_cyl = bm_cylinder(0.048, 0.048, 0.156, segs=22, center=(lx, y_sgn * 0.258, 0.362), axis="X")
            parts.append(obj_from_bmesh(f"VoluteRoll_{sgn}_{y_sgn}", vol_cyl, "TravertineBase", smooth=True, auto_smooth_deg=45.0))

            # Raised relief spiral scroll curls on both left & right faces of each volute!
            for face_sgn in (-1.0, 1.0):
                sp_pts = []
                for k in range(22):
                    th = k * 0.42
                    sr = 0.040 * (1.0 - k / 25.0)
                    sp_pts.append(Vector((
                        lx + face_sgn * 0.078,
                        y_sgn * (0.258 + sr * math.cos(th)),
                        0.362 + sr * math.sin(th),
                    )))
                parts.append(obj_from_bmesh(f"ReliefScroll_{sgn}_{y_sgn}_{face_sgn}", bm_tube(sp_pts, 0.0055, sides=6),
                                            "TravertineBase", smooth=True, auto_smooth_deg=180.0))

        # Sculpted relief medallion boss & vertical flutes on the outer face of each leg
        out_x = lx + sgn * 0.068
        boss_ring = bm_torus(0.056, 0.009, major_segs=20, minor_segs=8, axis="X", center=(out_x, 0.0, 0.215))
        parts.append(obj_from_bmesh(f"LegMedallionRing_{sgn}", boss_ring, "TravertineBase", smooth=True, auto_smooth_deg=180.0))
        boss_ctr = bm_ellipsoid(0.015, 0.032, 0.032, u_segs=12, v_segs=10, center=(out_x + sgn * 0.004, 0.0, 0.215))
        parts.append(obj_from_bmesh(f"LegMedallionBoss_{sgn}", boss_ctr, "TravertineBase", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "BenchMarble", origin=(0, 0, 0), smooth=True, auto_smooth_deg=42.0, uv_scale=1.0)
    return [hero]


# --- 8. cubby_rack.glb (2.0m wide X, 2.1m tall, 0.56m deep, facing +Z = -Y Bl, LootPurse_0..5) ---
def build_cubby_rack() -> list[bpy.types.Object]:
    frame_parts = []
    cloth_parts = []
    purse_objs = []

    # Facing +Z in glTF = -Y in Blender!
    # So solid back panel is at +Y (y = +0.255m), cubbies open toward -Y (y = -0.255m).
    # Overall bounds: X in [-1.00, +1.00] (2.00m), Z in [0.0, 2.10] (2.10m), Y in [-0.28, +0.28] (0.56m).

    # Base plinth & recessed kickplate (z = 0.0 .. 0.14m)
    frame_parts.append(obj_from_bmesh("PlinthBody", bm_box(1.94, 0.50, 0.12, center=(0, 0.02, 0.06), bevel=0.005),
                                      "CedarWood", smooth=True, auto_smooth_deg=35.0))
    frame_parts.append(obj_from_bmesh("PlinthTrim", bm_box(1.98, 0.54, 0.035, center=(0, 0.0, 0.135), bevel=0.006),
                                      "CedarWood", smooth=True, auto_smooth_deg=35.0))

    # 4 vertical cedar dividers (outer sides at ±0.94, inner dividers at ±0.313 -> 3 equal cubbies ~0.58m wide each!)
    div_xs = [-0.940, -0.313, 0.313, 0.940]
    for idx, dx in enumerate(div_xs):
        thick = 0.052 if idx in (0, 3) else 0.036
        frame_parts.append(obj_from_bmesh(f"Divider_{idx}", bm_box(thick, 0.50, 1.81, center=(dx, 0.015, 1.045), bevel=0.004),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))
        # Classical front pilaster molding strip on outer posts & center stiles
        pil_w = 0.068 if idx in (0, 3) else 0.048
        frame_parts.append(obj_from_bmesh(f"Pilaster_{idx}", bm_box(pil_w, 0.030, 1.78, center=(dx, -0.242, 1.045), bevel=0.005),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))

    # 3 horizontal cedar shelves (bottom at z=0.16, middle at z=1.045, top at z=1.93)
    shelf_zs = [0.160, 1.045, 1.930]
    for idx, sz in enumerate(shelf_zs):
        frame_parts.append(obj_from_bmesh(f"Shelf_{idx}", bm_box(1.92, 0.51, 0.038, center=(0, 0.010, sz), bevel=0.004),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))

    # Planked tongue-and-groove back panel (y = +0.258m)
    for p in range(9):
        px = -0.84 + p * 0.21
        frame_parts.append(obj_from_bmesh(f"BackPlank_{p}", bm_box(0.204, 0.026, 1.82, center=(px, 0.258, 1.045), bevel=0.003),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))

    # Stepped classical Roman cedar crown cornice (z = 1.945 .. 2.10m, full 2.00m wide x 0.56m deep!)
    frame_parts.append(obj_from_bmesh("CorniceFrieze", bm_box(1.95, 0.52, 0.065, center=(0, 0.0, 1.980), bevel=0.005),
                                      "CedarWood", smooth=True, auto_smooth_deg=35.0))
    frame_parts.append(obj_from_bmesh("CorniceMid", bm_box(1.98, 0.545, 0.035, center=(0, 0.0, 2.032), bevel=0.006),
                                      "CedarWood", smooth=True, auto_smooth_deg=35.0))
    frame_parts.append(obj_from_bmesh("CorniceCrown", bm_box(2.00, 0.560, 0.048, center=(0, 0.0, 2.076), bevel=0.007),
                                      "CedarWood", smooth=True, auto_smooth_deg=35.0))
    # Classical dentil blocks under front cornice overhang
    for d in range(17):
        dx = -0.88 + d * 0.11
        frame_parts.append(obj_from_bmesh(f"Dentil_{d}", bm_box(0.042, 0.025, 0.030, center=(dx, -0.262, 2.015), bevel=0.003),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))

    # Populate all 6 cubbies (3 columns x 2 rows):
    # Row 0 (bottom, shelf top z = 0.179m): LootPurse_0, LootPurse_1, LootPurse_2
    # Row 1 (top, shelf top z = 1.064m):    LootPurse_3, LootPurse_4, LootPurse_5
    col_xs = [-0.627, 0.0, 0.627]
    row_zs = [0.179, 1.064]

    rng = random.Random(2026)
    purse_idx = 0
    for r_i, shelf_top in enumerate(row_zs):
        for c_i, cx in enumerate(col_xs):
            # Folded Roman tunic stack (2 folded garments alternating LinenCloth & TerracottaCloth)
            tunic_x = cx - 0.095 if (purse_idx % 2 == 0) else cx + 0.095
            mat_a = "LinenCloth" if ((r_i + c_i) % 2 == 0) else "TerracottaCloth"
            mat_b = "TerracottaCloth" if mat_a == "LinenCloth" else "LinenCloth"
            cloth_parts.append(make_folded_towel(
                f"TunicA_{purse_idx}", mat_a, w=0.31, d=0.28, h=0.072,
                center=(tunic_x, 0.04, shelf_top + 0.036), rot_z=rng.uniform(-0.10, 0.10), seed=purse_idx * 7 + 1
            ))
            cloth_parts.append(make_folded_towel(
                f"TunicB_{purse_idx}", mat_b, w=0.27, d=0.24, h=0.058,
                center=(tunic_x + rng.uniform(-0.015, 0.015), 0.05, shelf_top + 0.100),
                rot_z=rng.uniform(-0.14, 0.14), seed=purse_idx * 7 + 2
            ))
            # Optional third cloak layer on half the cubbies for lived-in variety
            if purse_idx in (0, 2, 4):
                cloth_parts.append(make_folded_towel(
                    f"TunicC_{purse_idx}", "LinenCloth", w=0.23, d=0.21, h=0.046,
                    center=(tunic_x, 0.06, shelf_top + 0.150), rot_z=rng.uniform(-0.15, 0.15), seed=purse_idx * 7 + 3
                ))

            # Pair of sculpted Roman leather sandals (soleae) tucked on the opposite side of the cubby
            sandal_x = cx + 0.155 if (purse_idx % 2 == 0) else cx - 0.155
            for s_side, sx_off in enumerate((-0.045, 0.045)):
                sy_off = 0.09 + s_side * 0.025
                s_rot = rng.uniform(-0.18, 0.18)
                # Contoured sandal sole
                sole = bm_ellipsoid(0.038, 0.115, 0.010, u_segs=14, v_segs=8,
                                    deform_fn=lambda x, y, z, n: (x * (1.0 - 0.18 * math.sin(n.y * 2.5)), y, max(-0.008, z)))
                bmesh.ops.rotate(sole, matrix=Matrix.Rotation(s_rot, 3, "Z"), verts=sole.verts)
                bmesh.ops.translate(sole, vec=Vector((sandal_x + sx_off, sy_off, shelf_top + 0.009)), verts=sole.verts)
                cloth_parts.append(obj_from_bmesh(f"SandalSole_{purse_idx}_{s_side}", sole, "LeatherPurse",
                                                  smooth=True, auto_smooth_deg=60.0))
                # Curved leather sandal toe & instep straps
                strap_pts = bezier3(
                    Vector((-0.034, -0.025, 0.010)),
                    Vector((-0.022, -0.025, 0.048)),
                    Vector((0.022, -0.025, 0.048)),
                    Vector((0.034, -0.025, 0.010)),
                    n=8,
                )
                sbm = bm_tube(strap_pts, 0.0055, sides=6)
                bmesh.ops.rotate(sbm, matrix=Matrix.Rotation(s_rot, 3, "Z"), verts=sbm.verts)
                bmesh.ops.translate(sbm, vec=Vector((sandal_x + sx_off, sy_off, shelf_top + 0.006)), verts=sbm.verts)
                cloth_parts.append(obj_from_bmesh(f"SandalStrap_{purse_idx}_{s_side}", sbm, "LeatherPurse",
                                                  smooth=True, auto_smooth_deg=180.0))

            # Wooden coat peg inside cubby upper wall
            peg_bm = bm_cylinder(0.011, 0.008, 0.075, segs=10, center=(cx, 0.212, shelf_top + 0.68), axis="Y")
            frame_parts.append(obj_from_bmesh(f"Peg_{purse_idx}", peg_bm, "CedarWood", smooth=True, auto_smooth_deg=45.0))

            # --- DISCRETE NAMED LOOTABLE COIN PURSE: LootPurse_0 .. LootPurse_5 ---
            # Placed prominently near the front (-Y in Blender = +Z in glTF) so clearly visible & interactive!
            px = cx + (0.145 if (purse_idx % 2 == 0) else -0.145)
            py = -0.135  # Near front edge of shelf!
            pz = shelf_top
            p_parts = []

            # Plump gathered leather pouch with soft vertical pleats & ruffled open drawstring mouth
            p_prof = [
                (0.022, 0.000), (0.048, 0.008), (0.062, 0.030), (0.064, 0.058),
                (0.052, 0.085), (0.030, 0.105), (0.026, 0.114),  # Cinched drawstring neck
                (0.038, 0.134), (0.044, 0.146), (0.036, 0.148), (0.022, 0.118),  # Ruffled upper lip
            ]

            def purse_pleats(ang: float, z: float, r: float) -> float:
                pleat = 0.0055 * math.sin(ang * 9.0 + z * 12.0) * min(1.0, z / 0.05)
                bulge = 0.004 * math.cos(ang * 3.0 + purse_idx)
                return max(0.005, r + pleat + bulge)

            p_parts.append(obj_from_bmesh(f"PouchBody_{purse_idx}", bm_lathe(p_prof, segments=28, radius_mod_fn=purse_pleats),
                                          "LeatherPurse", smooth=True, auto_smooth_deg=180.0))

            # Gold drawstring cord cinching the neck + twin hanging gold tassels!
            p_parts.append(obj_from_bmesh(f"GoldCord_{purse_idx}", bm_torus(0.029, 0.0055, major_segs=20, minor_segs=8, center=(0, 0, 0.112)),
                                          "GoldCoin", smooth=True, auto_smooth_deg=180.0))
            for tsgn in (-1.0, 1.0):
                t_pts = bezier3(
                    Vector((tsgn * 0.006, -0.029, 0.112)),
                    Vector((tsgn * 0.026, -0.048, 0.095)),
                    Vector((tsgn * 0.036, -0.054, 0.068)),
                    Vector((tsgn * 0.030, -0.050, 0.050)),
                    n=8,
                )
                p_parts.append(obj_from_bmesh(f"TasselCord_{purse_idx}", bm_tube(t_pts, 0.0032, sides=6),
                                              "GoldCoin", smooth=True, auto_smooth_deg=180.0))
                p_parts.append(obj_from_bmesh(f"TasselEnd_{purse_idx}", bm_cylinder(0.008, 0.003, 0.018, segs=8, center=(tsgn * 0.030, -0.050, 0.044)),
                                              "GoldCoin", smooth=True, auto_smooth_deg=45.0))

            # Gleaming Roman gold aurei coins peeking from mouth & resting beside the purse!
            for ci, (cox, coy, coz, rot_c) in enumerate([
                (-0.046, -0.054, 0.004, (0.0, 0.0, 0.0)),
                (-0.030, -0.064, 0.007, (0.18, -0.12, 0.0)),
                (0.004, -0.006, 0.128, (0.25, 0.15, 0.0)),
            ]):
                coin = bm_cylinder(0.014, 0.014, 0.004, segs=16)
                bmesh.ops.rotate(coin, matrix=Euler(rot_c).to_matrix(), verts=coin.verts)
                bmesh.ops.translate(coin, vec=Vector((cox, coy, coz)), verts=coin.verts)
                p_parts.append(obj_from_bmesh(f"Coin_{purse_idx}_{ci}", coin, "GoldCoin", smooth=True, auto_smooth_deg=35.0))

            # Join purse parts locally at (0,0,0), then position the discrete named LootPurse node at (px, py, pz)!
            purse_obj = join_objects(p_parts, f"LootPurse_{purse_idx}", origin=(0, 0, 0),
                                     smooth=True, auto_smooth_deg=55.0, uv_scale=4.0)
            purse_obj.location = Vector((px, py, pz))
            purse_objs.append(purse_obj)
            purse_idx += 1

    frame_obj = join_objects(frame_parts, "CubbyFrame", origin=(0, 0, 0), smooth=True, auto_smooth_deg=38.0, uv_scale=0.9)
    clothes_obj = join_objects(cloth_parts, "CubbyClothes", origin=(0, 0, 0), smooth=True, auto_smooth_deg=65.0, uv_scale=2.5)
    return [frame_obj, clothes_obj] + purse_objs


# --- 9. linen_stand.glb (1.45m wide x 0.94m tall x 0.65m deep, TowelStack_0..2) ---
def build_linen_stand() -> list[bpy.types.Object]:
    frame_parts = []

    # Heavy beveled cedar tabletop (1.45m x 0.65m, top surface at exact z = 0.94m!)
    frame_parts.append(obj_from_bmesh("TableTop", bm_box(1.45, 0.65, 0.048, center=(0, 0, 0.916), bevel=0.009, bevel_segs=2),
                                      "CedarWood", smooth=True, auto_smooth_deg=38.0))

    # Recessed cedar apron rails beneath tabletop (z = 0.79 .. 0.895m)
    for y_sgn in (-1.0, 1.0):
        frame_parts.append(obj_from_bmesh(f"ApronLong_{y_sgn}", bm_box(1.24, 0.036, 0.100, center=(0, y_sgn * 0.245, 0.842), bevel=0.004),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))
    for x_sgn in (-1.0, 1.0):
        frame_parts.append(obj_from_bmesh(f"ApronShort_{x_sgn}", bm_box(0.036, 0.46, 0.100, center=(x_sgn * 0.625, 0, 0.842), bevel=0.004),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))
        # Bronze side towel-hanger bar rods mounted on left & right ends!
        rod_x = x_sgn * 0.695
        frame_parts.append(obj_from_bmesh(f"TowelBar_{x_sgn}", bm_cylinder(0.010, 0.010, 0.44, segs=14, center=(rod_x, 0, 0.835), axis="Y"),
                                          "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))
        for ys in (-0.21, 0.21):
            bkt = bm_cylinder(0.009, 0.012, 0.065, segs=10, center=(x_sgn * 0.660, ys, 0.835), axis="X")
            frame_parts.append(obj_from_bmesh(f"BarBracket_{x_sgn}_{ys}", bkt, "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))
            knob = bm_ellipsoid(0.015, 0.015, 0.015, u_segs=8, v_segs=6, center=(rod_x, ys * 1.10, 0.835))
            frame_parts.append(obj_from_bmesh(f"BarKnob_{x_sgn}_{ys}", knob, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # 4 lathe-turned cedar baluster legs + bronze ferrule feet + riveted bronze corner brackets
    leg_prof = [
        (0.022, 0.000), (0.025, 0.055),  # Foot
        (0.020, 0.090), (0.028, 0.145), (0.032, 0.200), (0.032, 0.265),  # Lower shelf collar
        (0.024, 0.305), (0.034, 0.420), (0.036, 0.540), (0.025, 0.655),
        (0.032, 0.700), (0.026, 0.735), (0.034, 0.765), (0.034, 0.895),  # Baluster turning
    ]
    for xs in (-1.0, 1.0):
        for ys in (-1.0, 1.0):
            lx, ly = xs * 0.625, ys * 0.245
            frame_parts.append(obj_from_bmesh(f"TurnedLeg_{xs}_{ys}", bm_lathe(leg_prof, segments=20, center_xy=(lx, ly)),
                                              "CedarWood", smooth=True, auto_smooth_deg=48.0))
            # Square upper & lower joinery blocks on legs
            frame_parts.append(obj_from_bmesh(f"LegTopBlock_{xs}_{ys}", bm_box(0.068, 0.068, 0.120, center=(lx, ly, 0.835), bevel=0.004),
                                              "CedarWood", smooth=True, auto_smooth_deg=35.0))
            frame_parts.append(obj_from_bmesh(f"LegBotBlock_{xs}_{ys}", bm_box(0.066, 0.066, 0.065, center=(lx, ly, 0.235), bevel=0.004),
                                              "CedarWood", smooth=True, auto_smooth_deg=35.0))
            # Bronze foot ferrule shoe
            frame_parts.append(obj_from_bmesh(f"FootFerrule_{xs}_{ys}", bm_cylinder(0.025, 0.028, 0.056, segs=16, center=(lx, ly, 0.028)),
                                              "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))

            # Riveted L-shaped bronze corner reinforcement fittings wrapping apron & tabletop corners
            frame_parts.append(obj_from_bmesh(f"BronzeCornerX_{xs}_{ys}", bm_box(0.115, 0.012, 0.095, center=(lx - xs * 0.022, ly + ys * 0.038, 0.842), bevel=0.002),
                                              "AntiqueBronze", smooth=True, auto_smooth_deg=35.0))
            frame_parts.append(obj_from_bmesh(f"BronzeCornerY_{xs}_{ys}", bm_box(0.012, 0.105, 0.095, center=(lx + xs * 0.038, ly - ys * 0.018, 0.842), bevel=0.002),
                                              "AntiqueBronze", smooth=True, auto_smooth_deg=35.0))
            # Bronze rivets on corner plates
            for rz in (0.815, 0.868):
                frame_parts.append(obj_from_bmesh(f"CornerRivA_{xs}_{ys}", bm_ellipsoid(0.006, 0.005, 0.006, u_segs=6, v_segs=5, center=(lx - xs * 0.055, ly + ys * 0.045, rz)),
                                                  "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
                frame_parts.append(obj_from_bmesh(f"CornerRivB_{xs}_{ys}", bm_ellipsoid(0.005, 0.006, 0.006, u_segs=6, v_segs=5, center=(lx + xs * 0.045, ly - ys * 0.048, rz)),
                                                  "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Lower slatted storage shelf (z = 0.235m)
    for y_sgn in (-1.0, 1.0):
        frame_parts.append(obj_from_bmesh(f"ShelfRailX_{y_sgn}", bm_box(1.24, 0.038, 0.042, center=(0, y_sgn * 0.245, 0.235), bevel=0.004),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))
    for x_sgn in (-1.0, 1.0):
        frame_parts.append(obj_from_bmesh(f"ShelfRailY_{x_sgn}", bm_box(0.038, 0.46, 0.042, center=(x_sgn * 0.625, 0, 0.235), bevel=0.004),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))
    # 7 beveled cedar slats running across X
    for s in range(7):
        sy = -0.195 + s * 0.065
        frame_parts.append(obj_from_bmesh(f"ShelfSlat_{s}", bm_box(1.23, 0.046, 0.018, center=(0, sy, 0.246), bevel=0.003),
                                          "CedarWood", smooth=True, auto_smooth_deg=35.0))

    frame_obj = join_objects(frame_parts, "LinenTableFrame", origin=(0, 0, 0), smooth=True, auto_smooth_deg=42.0, uv_scale=1.1)

    # 3 discrete named folded cream linen towel stacks sitting cleanly atop the table at z = 0.94m!
    stack_specs = [
        ("TowelStack_0", (-0.43, -0.02, 0.940), 4, -0.06),
        ("TowelStack_1", (0.00, 0.01, 0.940), 5, 0.04),
        ("TowelStack_2", (0.43, -0.01, 0.940), 3, -0.03),
    ]
    stack_objs = []
    for s_idx, (sname, spos, count, base_rot) in enumerate(stack_specs):
        t_parts = []
        rng = random.Random(500 + s_idx)
        t_h = 0.046
        for k in range(count):
            t_parts.append(make_folded_towel(
                f"{sname}_T{k}", "LinenCloth",
                w=0.36 + rng.uniform(-0.01, 0.01),
                d=0.28 + rng.uniform(-0.01, 0.01),
                h=t_h,
                center=(rng.uniform(-0.008, 0.008), rng.uniform(-0.008, 0.008), k * (t_h * 0.94) + t_h * 0.5),
                rot_z=base_rot + rng.uniform(-0.06, 0.06),
                seed=s_idx * 20 + k,
            ))
        st_obj = join_objects(t_parts, sname, origin=(0, 0, 0), smooth=True, auto_smooth_deg=180.0, uv_scale=3.0)
        st_obj.location = Vector(spos)
        stack_objs.append(st_obj)

    return [frame_obj] + stack_objs


# --- 10. aqueduct_valve.glb (0.65m tall, facing +Z = -Y Bl, discrete ValveWheel centered on spin axis) ---
def build_aqueduct_valve() -> list[bpy.types.Object]:
    body_parts = []
    wheel_center = Vector((0.0, -0.215, 0.360))  # glTF: (0.0, 0.360, +0.215), spins around glTF Z (= Blender Y)

    # Heavy bolted bronze floor/base mounting plate (z = 0.0 .. 0.036m)
    body_parts.append(obj_from_bmesh("BasePlate", bm_box(0.42, 0.28, 0.036, center=(0, 0, 0.018), bevel=0.006),
                                     "AntiqueBronze", smooth=True, auto_smooth_deg=35.0))
    for xs in (-0.165, 0.165):
        for ys in (-0.095, 0.095):
            body_parts.append(obj_from_bmesh(f"BaseBolt_{xs}_{ys}", bm_cylinder(0.018, 0.018, 0.020, segs=6, center=(xs, ys, 0.044)),
                                             "AntiqueBronze", smooth=True, auto_smooth_deg=30.0))

    # Vertical Roman lead supply pipe rising from base into central valve chamber (z = 0.03 .. 0.36m)
    body_parts.append(obj_from_bmesh("VerticalLeadPipe", bm_cylinder(0.062, 0.060, 0.33, segs=24, center=(0, 0, 0.195)),
                                     "LeadPipe", smooth=True, auto_smooth_deg=48.0))
    # Authentic soldered vertical Roman fistula lead seam ridge!
    body_parts.append(obj_from_bmesh("PipeSeam", bm_box(0.014, 0.016, 0.26, center=(0, 0.060, 0.180), bevel=0.003),
                                     "LeadPipe", smooth=True, auto_smooth_deg=45.0))

    # Horizontal Roman lead outlet manifold pipes along ±X (x = -0.32 .. +0.32m at z = 0.36m)
    body_parts.append(obj_from_bmesh("HorizontalLeadPipe", bm_cylinder(0.056, 0.056, 0.64, segs=24, center=(0, 0, 0.360), axis="X"),
                                     "LeadPipe", smooth=True, auto_smooth_deg=48.0))

    # Cast-bronze bolted pipe flanges (bottom, left, right) with 8 hex bolts each
    for fname, fpos, faxis in [
        ("FlangeBot", (0, 0, 0.220), "Z"),
        ("FlangeL", (-0.155, 0, 0.360), "X"),
        ("FlangeR", (0.155, 0, 0.360), "X"),
        ("FlangeEndL", (-0.305, 0, 0.360), "X"),
        ("FlangeEndR", (0.305, 0, 0.360), "X"),
    ]:
        body_parts.append(obj_from_bmesh(fname, bm_cylinder(0.095, 0.095, 0.028, segs=24, center=fpos, axis=faxis),
                                         "AntiqueBronze", smooth=True, auto_smooth_deg=38.0))
        for b in range(8):
            a = b * (math.pi / 4.0)
            if faxis == "Z":
                bp = (fpos[0] + 0.078 * math.cos(a), fpos[1] + 0.078 * math.sin(a), fpos[2])
                body_parts.append(obj_from_bmesh(f"{fname}_B{b}", bm_cylinder(0.0085, 0.0085, 0.042, segs=6, center=bp, axis="Z"),
                                                 "AntiqueBronze", smooth=True, auto_smooth_deg=30.0))
            else:
                bp = (fpos[0], fpos[1] + 0.078 * math.cos(a), fpos[2] + 0.078 * math.sin(a))
                body_parts.append(obj_from_bmesh(f"{fname}_B{b}", bm_cylinder(0.0085, 0.0085, 0.042, segs=6, center=bp, axis="X"),
                                                 "AntiqueBronze", smooth=True, auto_smooth_deg=30.0))

    # Central heavy cast-bronze spherical/octagonal valve chamber & pressure dome (up to exact z = 0.65m!)
    chamber_prof = [
        (0.092, 0.235), (0.115, 0.270), (0.126, 0.360), (0.118, 0.450),
        (0.105, 0.485), (0.116, 0.498), (0.116, 0.520),  # Top bolted bonnet flange
        (0.088, 0.535), (0.072, 0.585), (0.045, 0.622), (0.024, 0.635), (0.016, 0.650),
    ]
    body_parts.append(obj_from_bmesh("ValveChamber", bm_lathe(chamber_prof, segments=28),
                                     "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))

    # Front conical bronze packing gland & valve stem extending toward -Y (= glTF +Z) to wheel center!
    gland_prof = [
        (0.078, 0.095), (0.072, 0.132), (0.052, 0.145), (0.046, 0.175),
        (0.032, 0.180), (0.022, 0.185), (0.020, 0.225),
    ]
    gbm = bm_lathe(gland_prof, segments=24)
    # Rotate +90 deg around X so local +Z points along Blender -Y (glTF +Z)
    bmesh.ops.rotate(gbm, matrix=Matrix.Rotation(math.pi / 2.0, 3, "X"), verts=gbm.verts)
    bmesh.ops.translate(gbm, vec=Vector((0, 0, 0.360)), verts=gbm.verts)
    body_parts.append(obj_from_bmesh("PackingGland", gbm, "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))
    # Hex packing nut
    nut = bm_cylinder(0.044, 0.044, 0.028, segs=6, center=(0, -0.158, 0.360), axis="Y")
    body_parts.append(obj_from_bmesh("PackingNut", nut, "AntiqueBronze", smooth=True, auto_smooth_deg=30.0))

    manifold_obj = join_objects(body_parts, "ValveManifold", origin=(0, 0, 0), smooth=True, auto_smooth_deg=45.0, uv_scale=2.0)

    # --- DISCRETE NAMED PIVOT NODE: ValveWheel ---
    # Local coordinates centered EXACTLY at (0,0,0), wheel lying in X-Z plane (glTF X-Y plane),
    # spin axis along Blender Y (= glTF Z axis)!
    wheel_parts = []
    # Outer scalloped ergonomic cast-bronze wheel rim (radius 0.195m)
    rim_pts = []
    n_rim = 48
    for k in range(n_rim):
        a = 2.0 * math.pi * k / n_rim
        r_mod = 0.195 + 0.0055 * math.sin(a * 12.0)  # Tactile finger-grip waves
        rim_pts.append(Vector((r_mod * math.cos(a), 0.0, r_mod * math.sin(a))))
    wheel_parts.append(obj_from_bmesh("WheelRim", bm_tube(rim_pts, 0.0175, sides=12, closed_loop=True),
                                      "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Central octagonal bronze hub & domed stem locknut
    wheel_parts.append(obj_from_bmesh("WheelHub", bm_cylinder(0.046, 0.040, 0.042, segs=8, center=(0, 0, 0), axis="Y"),
                                      "AntiqueBronze", smooth=True, auto_smooth_deg=35.0))
    wheel_parts.append(obj_from_bmesh("WheelCapNut", bm_cylinder(0.022, 0.018, 0.024, segs=6, center=(0, -0.026, 0), axis="Y"),
                                      "AntiqueBronze", smooth=True, auto_smooth_deg=30.0))

    # 6 gracefully S-curved bronze spokes radiating from hub to rim
    for s in range(6):
        ang = s * (math.pi / 3.0)
        rot_y = Matrix.Rotation(ang, 3, "Y")
        sp_pts = bezier3(
            Vector((0.036, 0.006, 0.0)),
            Vector((0.088, 0.002, 0.026)),
            Vector((0.145, -0.004, -0.022)),
            Vector((0.192, 0.000, 0.0)),
            n=10,
        )
        sp_rads = [0.014 - 0.003 * (k / 10.0) for k in range(11)]
        wheel_parts.append(obj_from_bmesh(f"Spoke_{s}", bm_tube([rot_y @ p for p in sp_pts], sp_rads, sides=10),
                                          "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    wheel_obj = join_objects(wheel_parts, "ValveWheel", origin=(0, 0, 0), smooth=True, auto_smooth_deg=48.0, uv_scale=2.5)
    wheel_obj.location = wheel_center
    return [manifold_obj, wheel_obj]


# --- 11. steam_damper.glb (0.72m diam, facing +Z = -Y Bl, origin at wall center, DamperLever pivoted at hinge) ---
def build_steam_damper() -> list[bpy.types.Object]:
    body_parts = []
    rot_front = Matrix.Rotation(math.pi / 2.0, 3, "X")  # local +Z -> Blender -Y (glTF +Z)

    def to_front(bm: bmesh.types.BMesh):
        bmesh.ops.rotate(bm, matrix=rot_front, verts=bm.verts)
        return bm

    # Dark recessed circular flue backing (radius 0.305m, flush just in front of wall plane y = 0)
    flue = to_front(bm_cylinder(0.305, 0.305, 0.012, segs=40, center=(0, 0, 0.006)))
    body_parts.append(obj_from_bmesh("FlueBacking", flue, "ForgedIron", smooth=True, auto_smooth_deg=35.0))

    # Heavy ornate circular cast-bronze outer bezel ring (outer radius 0.36m -> diameter 0.72m!)
    bezel_prof = [
        (0.360, 0.000), (0.360, 0.024), (0.348, 0.036), (0.342, 0.052),
        (0.326, 0.064), (0.306, 0.064), (0.295, 0.050), (0.295, 0.008),
    ]
    body_parts.append(obj_from_bmesh("OuterBezel", to_front(bm_lathe(bezel_prof, segments=48, cap_bottom=False, cap_top=False)),
                                     "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))

    # 8 bolted cast-bronze perimeter mounting bosses + decorative beaded inner rim
    for i in range(8):
        a = i * (math.pi / 4.0) + math.pi / 8.0
        bx, bz = 0.332 * math.cos(a), 0.332 * math.sin(a)
        boss = to_front(bm_cylinder(0.018, 0.015, 0.020, segs=6, center=(0, 0, 0.066)))
        bmesh.ops.translate(boss, vec=Vector((bx, 0, bz)), verts=boss.verts)
        body_parts.append(obj_from_bmesh(f"BezelBolt_{i}", boss, "AntiqueBronze", smooth=True, auto_smooth_deg=32.0))

    # Central vertical forged-iron louver spine bar
    body_parts.append(obj_from_bmesh("CenterSpine", bm_box(0.024, 0.036, 0.59, center=(0, -0.034, 0), bevel=0.004),
                                     "ForgedIron", smooth=True, auto_smooth_deg=35.0))

    # 7 angled bronze louver blades clipped cleanly to circular inner bore (radius 0.296m)
    louver_zs = [-0.21, -0.14, -0.07, 0.0, 0.07, 0.14, 0.21]
    for idx, lz in enumerate(louver_zs):
        chord = 2.0 * math.sqrt(max(0.01, 0.298**2 - lz**2))
        lbm = bm_box(chord, 0.048, 0.009, bevel=0.002, bevel_segs=1)
        bmesh.ops.rotate(lbm, matrix=Matrix.Rotation(math.radians(34.0), 3, "X"), verts=lbm.verts)
        bmesh.ops.translate(lbm, vec=Vector((0, -0.038, lz)), verts=lbm.verts)
        body_parts.append(obj_from_bmesh(f"Louver_{idx}", lbm, "AntiqueBronze", smooth=True, auto_smooth_deg=35.0))

    # Side quadrant ratchet bracket & hinge mount on right rim (+X) at hinge pivot (0.355, -0.058, 0.0)
    hinge_pivot = Vector((0.355, -0.058, 0.0))
    # Mounting bracket plate bridging bezel to hinge
    body_parts.append(obj_from_bmesh("HingeBracket", bm_box(0.075, 0.056, 0.095, center=(0.352, -0.028, 0.0), bevel=0.005),
                                     "ForgedIron", smooth=True, auto_smooth_deg=35.0))
    # Arched quadrant ratchet guide track (radius 0.145m around hinge_pivot, spanning -50 to +50 deg)
    arc_pts = []
    for k in range(15):
        a = math.radians(-52.0 + k * (104.0 / 14.0))
        arc_pts.append(hinge_pivot + Vector((0.145 * math.cos(a), 0.022, 0.145 * math.sin(a))))
    body_parts.append(obj_from_bmesh("RatchetArc", bm_tube(arc_pts, 0.010, sides=8),
                                     "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))
    # Quadrant notch teeth (open/half/sealed stops)
    for deg in (-45, -15, 15, 45):
        a = math.radians(deg)
        np_pos = hinge_pivot + Vector((0.145 * math.cos(a), 0.012, 0.145 * math.sin(a)))
        body_parts.append(obj_from_bmesh(f"RatchetStop_{deg}", bm_cylinder(0.009, 0.008, 0.018, segs=8, center=np_pos, axis="Y"),
                                         "ForgedIron", smooth=True, auto_smooth_deg=35.0))
    # Hinge pivot pin protruding out to hold DamperLever
    body_parts.append(obj_from_bmesh("HingePin", bm_cylinder(0.015, 0.015, 0.055, segs=16, center=hinge_pivot + Vector((0, 0.012, 0)), axis="Y"),
                                     "ForgedIron", smooth=True, auto_smooth_deg=45.0))

    body_obj = join_objects(body_parts, "DamperBody", origin=(0, 0, 0), smooth=True, auto_smooth_deg=42.0, uv_scale=2.0)

    # --- DISCRETE NAMED PIVOT NODE: DamperLever ---
    # Local origin sits EXACTLY at hinge_pivot!
    # Rotating DamperLever.rotation.z in Three.js (= Blender Y axis) swings the handle cleanly along the quadrant arc!
    lever_parts = []
    # Circular forged-iron hinge knuckle collar centered at local (0, 0, 0)
    lever_parts.append(obj_from_bmesh("LeverHub", bm_cylinder(0.030, 0.030, 0.028, segs=18, center=(0, 0, 0), axis="Y"),
                                      "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))
    lever_parts.append(obj_from_bmesh("LeverCapPin", bm_cylinder(0.012, 0.010, 0.038, segs=12, center=(0, -0.004, 0), axis="Y"),
                                      "ForgedIron", smooth=True, auto_smooth_deg=42.0))
    # Tapered forged-iron lever arm extending outward along local +X (0.0 .. 0.21m)
    arm_pts = [Vector((0.020, 0.0, 0.0)), Vector((0.115, -0.006, 0.0)), Vector((0.195, -0.012, 0.0))]
    arm_prof = [(-0.55, -1.0), (0.55, -1.0), (0.55, 1.0), (-0.55, 1.0)]
    lever_parts.append(obj_from_bmesh("LeverArm", bm_tube(arm_pts, [0.016, 0.013, 0.010], profile_2d=arm_prof),
                                      "ForgedIron", smooth=True, auto_smooth_deg=35.0))
    # Turned ornate bronze teardrop handle grip at lever tip (0.195 .. 0.265m)
    grip_prof = [(0.012, 0.190), (0.016, 0.202), (0.013, 0.212), (0.023, 0.232), (0.025, 0.248), (0.016, 0.262), (0.003, 0.268)]
    gbm = bm_lathe(grip_prof, segments=20)
    bmesh.ops.rotate(gbm, matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"), verts=gbm.verts)
    bmesh.ops.translate(gbm, vec=Vector((0, -0.012, 0)), verts=gbm.verts)
    lever_parts.append(obj_from_bmesh("LeverHandle", gbm, "AntiqueBronze", smooth=True, auto_smooth_deg=55.0))

    lever_obj = join_objects(lever_parts, "DamperLever", origin=(0, 0, 0), smooth=True, auto_smooth_deg=48.0, uv_scale=2.5)
    lever_obj.location = hinge_pivot
    return [body_obj, lever_obj]


# --- 12. firewood_bundle.glb (7 split oak logs + twin hemp ropes, 0.62m long X, ~0.26m diam, centered at origin) ---
def build_firewood_bundle() -> list[bpy.types.Object]:
    parts = []
    rng = random.Random(707)

    # 7 split oak billets: 1 center + 6 hexagonal ring around X axis
    # Each log is a split half/wedge oak billet with curved rough OakBark outside and flat SplitWood inside & cut ends!
    log_configs = [(0.0, 0.0, 0.044, 0.62, 0.2)]
    for i in range(6):
        a = i * (math.pi / 3.0) + 0.18
        r_dist = 0.080 + rng.uniform(-0.004, 0.005)
        log_configs.append((
            r_dist * math.cos(a),
            r_dist * math.sin(a),
            0.047 + rng.uniform(-0.004, 0.005),
            0.60 + rng.uniform(-0.02, 0.025),
            a + rng.uniform(-0.28, 0.28),  # Orient rough dark OakBark outward from bundle center!
        ))

    for idx, (cy, cz, rad, length, bark_ang) in enumerate(log_configs):
        # Cross-section: wedge/split D-shape (~200 deg curved bark arc + 2 riven split wood faces!)
        n_arc = 10
        n_len = 8
        half_l = length * 0.5
        # Build rings along X from -half_l to +half_l
        # Points 0..n_arc are bark arc; point n_arc+1 is inner split apex (slightly off-center)
        pts_2d = []
        arc_span = math.radians(195.0)
        for k in range(n_arc + 1):
            th = bark_ang - arc_span * 0.5 + arc_span * (k / n_arc)
            pts_2d.append((rad * math.cos(th), rad * math.sin(th), True))
        # Inner split V-notch vertex
        apex_y = -rad * 0.38 * math.cos(bark_ang)
        apex_z = -rad * 0.38 * math.sin(bark_ang)
        pts_2d.append((apex_y, apex_z, False))

        bm = bmesh.new()
        rings = []
        for ix in range(n_len + 1):
            u = ix / n_len
            x = -half_l + u * length
            ring = []
            for k, (py, pz, is_bark) in enumerate(pts_2d):
                # Organic log bow & rough furrowed bark displacement
                bow_y = 0.005 * math.sin(u * math.pi + idx)
                bow_z = 0.004 * math.cos(u * math.pi * 1.3 - idx)
                jitter = (0.0045 * math.sin(k * 3.1 + u * 11.0 + idx * 2.0)) if is_bark else (0.002 * math.sin(u * 9.0 + idx))
                dir_v = Vector((py, pz))
                if dir_v.length > 1e-4:
                    dir_v.normalize()
                ring.append(bm.verts.new((x, cy + py + bow_y + dir_v.x * jitter, cz + pz + bow_z + dir_v.y * jitter)))
            rings.append(ring)

        n_ring = len(pts_2d)
        # Side faces: material 0 = OakBark for arc segments (0 .. n_arc-1), material 1 = SplitWood for riven faces!
        for ix in range(n_len):
            r0, r1 = rings[ix], rings[ix + 1]
            for k in range(n_ring):
                kn = (k + 1) % n_ring
                f = bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
                f.material_index = 0 if (k < n_arc) else 1

        # End caps -> SplitWood (material 1)
        for end_ring, flip in [(rings[0], True), (rings[-1], False)]:
            c_co = sum((v.co for v in end_ring), Vector()) / n_ring
            cv = bm.verts.new(c_co)
            for k in range(n_ring):
                kn = (k + 1) % n_ring
                f = bm.faces.new((cv, end_ring[kn], end_ring[k]) if flip else (cv, end_ring[k], end_ring[kn]))
                f.material_index = 1

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(f"OakLog_{idx}")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"OakLog_{idx}", mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(get_material("OakBark"))
        obj.data.materials.append(get_material("SplitWood"))
        finalize_mesh_shading_and_uv(obj, smooth=True, auto_smooth_deg=42.0, uv_scale=2.2)
        parts.append(obj)

    # Twin tightly wound hemp rope loops at x = -0.175m and +0.175m (3 helical wraps + cinch knot & tails!)
    for rx in (-0.175, 0.175):
        rope_pts = []
        n_pts = 84
        for k in range(n_pts + 1):
            t = k / n_pts
            ang = t * 2.0 * math.pi * 2.5  # 2.5 snug helical wraps
            # Slight hexagonal hugging contour around the 6 outer logs
            rr = 0.130 + 0.007 * math.cos(ang * 6.0 - 1.08)
            x_off = (t - 0.5) * 0.032
            rope_pts.append(Vector((rx + x_off, rr * math.cos(ang), rr * math.sin(ang))))
        parts.append(obj_from_bmesh(f"HempWrap_{rx}", bm_tube(rope_pts, 0.0085, sides=8),
                                    "HempRope", smooth=True, auto_smooth_deg=180.0))
        # Cinch knot on top (z = +0.136m) + twin short rope tails
        knot = bm_ellipsoid(0.018, 0.020, 0.015, u_segs=10, v_segs=8, center=(rx, 0.0, 0.138))
        parts.append(obj_from_bmesh(f"RopeKnot_{rx}", knot, "HempRope", smooth=True, auto_smooth_deg=180.0))
        for tsgn in (-1.0, 1.0):
            tail_pts = bezier3(
                Vector((rx, 0.0, 0.138)),
                Vector((rx + tsgn * 0.025, tsgn * 0.020, 0.152)),
                Vector((rx + tsgn * 0.048, tsgn * 0.032, 0.138)),
                Vector((rx + tsgn * 0.064, tsgn * 0.038, 0.118)),
                n=8,
            )
            parts.append(obj_from_bmesh(f"RopeTail_{rx}_{tsgn}", bm_tube(tail_pts, 0.0065, sides=6),
                                        "HempRope", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "FirewoodBundle", origin=(0, 0, 0), smooth=True, auto_smooth_deg=45.0, uv_scale=2.2)
    return [hero]


# --- 13. linen_towel.glb (0.38m x 0.14m x 0.28m, centered at origin) ---
def build_linen_towel() -> list[bpy.types.Object]:
    parts = []
    # 3 softly beveled folded bath towels centered cleanly around z = 0 (-0.07 .. +0.07 -> 0.14m tall!)
    specs = [
        (-0.046, 0.048, -0.028, 0.380, 0.280, 11),
        (0.000, 0.048, 0.022, 0.376, 0.276, 22),
        (0.046, 0.048, -0.015, 0.370, 0.272, 33),
    ]
    for idx, (zc, h, rot_z, w, d, seed) in enumerate(specs):
        parts.append(make_folded_towel(f"FoldedTowel_{idx}", "LinenCloth", w=w, d=d, h=h,
                                       center=(0.0, 0.0, zc), rot_z=rot_z, seed=seed))

    hero = join_objects(parts, "LinenTowel", origin=(0, 0, 0), smooth=True, auto_smooth_deg=180.0, uv_scale=3.2)
    return [hero]


# --- 14. contract_scroll.glb (0.28m long along X, centered at origin) ---
def build_contract_scroll() -> list[bpy.types.Object]:
    parts = []

    # True Archimedean spiral rolled parchment sheet (2.5 full wraps, length 0.28m along X!)
    n_spiral = 76
    n_x = 12
    half_l = 0.140
    thickness = 0.0020
    theta_start = 1.6 * math.pi
    theta_end = 6.18 * math.pi

    def spiral_pt(th: float, rad_off: float, x_u: float) -> Vector:
        # Radius grows smoothly from 0.0085m inside to 0.028m outside
        r = 0.0085 + 0.0195 * ((th - theta_start) / (theta_end - theta_start)) + rad_off
        # Subtle waist cinch where silk ribbon ties the center (x_u around 0.5)
        cinch = 1.0 - 0.065 * math.exp(-((x_u - 0.5) / 0.14) ** 2)
        # Subtle organic crinkle at scroll ends
        end_flare = 0.0018 * math.pow(abs(x_u - 0.5) * 2.0, 2.5) * math.sin(th * 3.0)
        rr = r * cinch + end_flare
        return Vector((-half_l + x_u * (2.0 * half_l), rr * math.cos(th), rr * math.sin(th)))

    bm = bmesh.new()
    outer_grid = []
    inner_grid = []
    for ix in range(n_x + 1):
        u = ix / n_x
        o_row, i_row = [], []
        for k in range(n_spiral + 1):
            th = theta_start + (theta_end - theta_start) * (k / n_spiral)
            o_row.append(bm.verts.new(spiral_pt(th, thickness * 0.5, u)))
            i_row.append(bm.verts.new(spiral_pt(th, -thickness * 0.5, u)))
        outer_grid.append(o_row)
        inner_grid.append(i_row)

    # Outer & inner parchment faces
    for ix in range(n_x):
        for k in range(n_spiral):
            bm.faces.new((outer_grid[ix][k], outer_grid[ix][k + 1], outer_grid[ix + 1][k + 1], outer_grid[ix + 1][k]))
            bm.faces.new((inner_grid[ix][k], inner_grid[ix + 1][k], inner_grid[ix + 1][k + 1], inner_grid[ix][k + 1]))
    # Spiral end edges (x = -0.14 and x = +0.14)
    for k in range(n_spiral):
        bm.faces.new((outer_grid[0][k], inner_grid[0][k], inner_grid[0][k + 1], outer_grid[0][k + 1]))
        bm.faces.new((outer_grid[-1][k], outer_grid[-1][k + 1], inner_grid[-1][k + 1], inner_grid[-1][k]))
    # Innermost & outermost sheet edge caps
    for ix in range(n_x):
        bm.faces.new((outer_grid[ix][0], outer_grid[ix + 1][0], inner_grid[ix + 1][0], inner_grid[ix][0]))
        bm.faces.new((outer_grid[ix][-1], inner_grid[ix][-1], inner_grid[ix + 1][-1], outer_grid[ix + 1][-1]))

    parts.append(obj_from_bmesh("ParchmentRoll", bm, "Parchment", smooth=True, auto_smooth_deg=55.0, uv_scale=3.0))

    # Crimson silk ribbon wrapping the center (x = 0)
    rib_prof = [(0.0272, -0.011), (0.0294, -0.010), (0.0294, 0.010), (0.0272, 0.011)]
    rbm = bm_lathe(rib_prof, segments=32, cap_bottom=False, cap_top=False)
    bmesh.ops.rotate(rbm, matrix=Matrix.Rotation(math.pi / 2.0, 3, "Y"), verts=rbm.verts)
    parts.append(obj_from_bmesh("SilkRibbonBand", rbm, "WaxSealRed", smooth=True, auto_smooth_deg=45.0))

    # Twin flowing crimson silk ribbon tails emerging beneath the wax seal on top (+Z in Bl / +Y in glTF)
    tail_prof = [(math.cos(2 * math.pi * k / 8) * 2.2, math.sin(2 * math.pi * k / 8) * 0.28) for k in range(8)]
    for sgn in (-1.0, 1.0):
        t_pts = bezier3(
            Vector((0.0, 0.0, 0.030)),
            Vector((sgn * 0.026, -0.010 * sgn, 0.033)),
            Vector((sgn * 0.056, -0.016 * sgn, 0.028)),
            Vector((sgn * 0.078, -0.014 * sgn, 0.020)),
            n=10,
        )
        parts.append(obj_from_bmesh(f"RibbonTail_{sgn}", bm_tube(t_pts, 0.0040, profile_2d=tail_prof),
                                    "WaxSealRed", smooth=True, auto_smooth_deg=180.0))

    # Embossed circular crimson wax seal on top (+Z) with organic molten outer rim & stamped imperial emblem!
    seal_prof = [
        (0.022, 0.027), (0.023, 0.0315), (0.020, 0.0355),
        (0.016, 0.0352), (0.015, 0.0322),  # Stamped recessed inner well
        (0.008, 0.0332), (0.005, 0.0352), (0.001, 0.0355),  # Central embossed crest boss
    ]

    def wax_blob(ang: float, z: float, r: float) -> float:
        if r > 0.018:
            return r * (1.0 + 0.09 * math.sin(ang * 3.0 + 0.7) + 0.05 * math.cos(ang * 5.0))
        return r

    parts.append(obj_from_bmesh("WaxSeal", bm_lathe(seal_prof, segments=28, radius_mod_fn=wax_blob),
                                "WaxSealRed", smooth=True, auto_smooth_deg=55.0))

    hero = join_objects(parts, "ContractScroll", origin=(0, 0, 0), smooth=True, auto_smooth_deg=52.0, uv_scale=3.0)
    return [hero]


# --- 15. tool_pugio.glb (0.34m long, grip at (0,0,0), blade pointing along -Z in glTF = +Y in Blender) ---
def build_tool_pugio() -> list[bpy.types.Object]:
    parts = []
    # Axis: Blender +Y = glTF -Z (forward away from hand).
    # Pommel tip at y = -0.070m, grip centered at y = 0.0, guard at y = +0.056..+0.074m, blade tip at y = +0.270m -> total 0.340m!

    # Broad waisted leaf-shaped Roman pugio steel blade (y = +0.072 .. +0.270m) with crisp raised central midrib & dual fullers
    blade_profile_y = [
        (0.072, 0.0285, 0.0052),  # Broad shoulder at guard
        (0.084, 0.0266, 0.0050),
        (0.098, 0.0242, 0.0048),
        (0.112, 0.0218, 0.0046),
        (0.126, 0.0205, 0.0044),  # Authentic Roman pugio waist!
        (0.142, 0.0214, 0.0043),
        (0.158, 0.0228, 0.0041),
        (0.174, 0.0242, 0.0039),
        (0.188, 0.0246, 0.0037),  # Leaf-shaped belly swell!
        (0.204, 0.0230, 0.0034),
        (0.218, 0.0202, 0.0030),
        (0.232, 0.0162, 0.0025),
        (0.245, 0.0115, 0.0019),
        (0.256, 0.0068, 0.0013),
        (0.264, 0.0030, 0.0007),
        (0.270, 0.0003, 0.0002),  # Razor point
    ]
    blade_rings = []
    for y, hw, hz in blade_profile_y:
        # 12-vertex sculpted diamond+midrib+fuller cross-section!
        ring = [
            Vector((hw, y, 0.0)),                    # Right edge
            Vector((hw * 0.58, y, hz * 0.42)),       # Right upper bevel
            Vector((hw * 0.28, y, hz * 0.36)),       # Right upper fuller dip
            Vector((hw * 0.12, y, hz * 0.85)),       # Right midrib shoulder
            Vector((0.0, y, hz * 1.18)),             # Raised central upper midrib ridge!
            Vector((-hw * 0.12, y, hz * 0.85)),
            Vector((-hw * 0.28, y, hz * 0.36)),
            Vector((-hw * 0.58, y, hz * 0.42)),
            Vector((-hw, y, 0.0)),                   # Left edge
            Vector((-hw * 0.58, y, -hz * 0.42)),
            Vector((-hw * 0.28, y, -hz * 0.36)),
            Vector((-hw * 0.12, y, -hz * 0.85)),
            Vector((0.0, y, -hz * 1.18)),            # Raised central lower midrib ridge!
            Vector((hw * 0.12, y, -hz * 0.85)),
            Vector((hw * 0.28, y, -hz * 0.36)),
            Vector((hw * 0.58, y, -hz * 0.42)),
        ]
        blade_rings.append(ring)
    parts.append(obj_from_bmesh("PugioBlade", bm_loft(blade_rings, closed_u=True, cap_start=True, cap_end=True),
                                "PolishedSteel", smooth=True, auto_smooth_deg=32.0, uv_scale=4.0))

    # Silver-inlaid arched bronze Roman pugio crossguard (y = +0.054 .. +0.078m, width 0.078m)
    guard_pts = [
        Vector((-0.039, 0.068, 0.0)),
        Vector((-0.022, 0.064, 0.0)),
        Vector((0.000, 0.062, 0.0)),
        Vector((0.022, 0.064, 0.0)),
        Vector((0.039, 0.068, 0.0)),
    ]
    g_prof = [(-0.85, -0.70), (0.85, -0.70), (1.0, -0.30), (1.0, 0.30), (0.85, 0.70), (-0.85, 0.70), (-1.0, 0.30), (-1.0, -0.30)]
    parts.append(obj_from_bmesh("Crossguard", bm_tube(guard_pts, [0.009, 0.012, 0.013, 0.012, 0.009], profile_2d=g_prof),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=38.0))
    # Bright inlaid steel/silver crossguard band
    inlay = bm_box(0.064, 0.004, 0.017, center=(0, 0.064, 0), bevel=0.001)
    parts.append(obj_from_bmesh("GuardInlay", inlay, "PolishedSteel", smooth=True, auto_smooth_deg=35.0))

    # Riveted hour-glass bone/wood hilt centered at origin (y = -0.055 .. +0.058m)
    # Authentic Roman pugio profile: waist -> central spherical swell at y=0 -> waist -> flare at guard/pommel
    hilt_y = [
        (-0.055, 0.016, 0.009),
        (-0.038, 0.0115, 0.0085),
        (-0.022, 0.0125, 0.0095),
        (0.000, 0.0175, 0.0125),  # Central Roman pugio grip globe!
        (0.022, 0.0125, 0.0095),
        (0.038, 0.0115, 0.0085),
        (0.056, 0.0165, 0.0095),
    ]
    hilt_rings = []
    for y, rx, rz in hilt_y:
        hilt_rings.append([Vector((rx * math.cos(2 * math.pi * k / 18), y, rz * math.sin(2 * math.pi * k / 18))) for k in range(18)])
    parts.append(obj_from_bmesh("BoneHilt", bm_loft(hilt_rings), "BoneGrip", smooth=True, auto_smooth_deg=55.0))

    # Bronze tang framing bands along left/right hilt edges + central bronze grip ring + 4 hemispherical rivets!
    for sgn in (-1.0, 1.0):
        tang_pts = [Vector((sgn * (rx + 0.001), y, 0.0)) for (y, rx, _) in hilt_y]
        parts.append(obj_from_bmesh(f"TangTrim_{sgn}", bm_tube(tang_pts, 0.0038, sides=8),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
    # Bronze decorative rivets top & bottom
    for ry, rz in [(-0.036, 0.0085), (0.000, 0.0125), (0.036, 0.0085), (0.064, 0.0095)]:
        for z_sgn in (-1.0, 1.0):
            riv = bm_ellipsoid(0.0042, 0.0042, 0.0032, u_segs=8, v_segs=6, center=(0.0, ry, z_sgn * rz))
            parts.append(obj_from_bmesh(f"HiltRivet_{ry}_{z_sgn}", riv, "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Semicircular riveted Roman pugio pommel (y = -0.052 .. -0.070m)
    pom_bm = bm_ellipsoid(0.024, 0.018, 0.0115, u_segs=18, v_segs=12, center=(0, -0.054, 0),
                          deform_fn=lambda x, y, z, n: (x, min(0.004, y), z))
    parts.append(obj_from_bmesh("Pommel", pom_bm, "AntiqueBronze", smooth=True, auto_smooth_deg=48.0))
    # Pommel end button rivet
    parts.append(obj_from_bmesh("PommelButton", bm_ellipsoid(0.006, 0.005, 0.006, u_segs=8, v_segs=6, center=(0, -0.070, 0)),
                                "PolishedSteel", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "ToolPugio", origin=(0, 0, 0), smooth=True, auto_smooth_deg=42.0, uv_scale=4.0)
    return [hero]


# --- 16. tool_strigil.glb (0.29m long, grip at (0,0,0), curved concave bronze blade pointing along -Z = +Y Bl) ---
def build_tool_strigil() -> list[bpy.types.Object]:
    parts = []
    # Axis: Blender +Y = glTF -Z. Grip centered at (0, 0, 0), handle butt at y = -0.065m, blade curve reaching y = +0.225m -> 0.290m!

    # Classic rectangular ringed bronze strigil handle (hollow loop bar from y = -0.065 to +0.068m)
    # Top & bottom grip rails forming a classic Roman open rectangular slot loop
    for z_off in (-0.011, 0.011):
        parts.append(obj_from_bmesh(f"HandleRail_{z_off}", bm_box(0.014, 0.120, 0.0065, center=(0, -0.002, z_off), bevel=0.0018),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))
    # Rear closed butt loop & front bolster shoulder
    parts.append(obj_from_bmesh("HandleButt", bm_box(0.014, 0.012, 0.028, center=(0, -0.060, 0), bevel=0.0025),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))
    # Small suspension ring at the handle butt (Romans hung strigils & oil flasks from a bronze ring!)
    parts.append(obj_from_bmesh("ButtRing", bm_torus(0.011, 0.0028, major_segs=16, minor_segs=6, axis="X", center=(0, -0.072, 0)),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
    # Moulded neck bolster with transverse decorative bronze grip rings
    for ry in (0.056, 0.064, 0.072):
        parts.append(obj_from_bmesh(f"NeckRing_{ry}", bm_box(0.017, 0.006, 0.026, center=(0, ry, 0), bevel=0.0018),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))

    # Smooth curved concave U-section Roman bronze scraping blade (y = +0.068 .. +0.222m, curving gracefully downward -Z!)
    curve_pts = bezier3(
        Vector((0.0, 0.068, 0.000)),
        Vector((0.0, 0.165, 0.014)),
        Vector((0.0, 0.238, -0.024)),
        Vector((0.0, 0.212, -0.105)),
        n=24,
    )
    # Authentic concave U-channel gutter cross-section (thickened spine on outside, deep scoop trough inside!)
    # Local 2D cross section: px along X (width), py along blade-normal (depth of U channel)
    u_profile = []
    n_u = 10
    # Outer convex back of U-channel (left to right)
    for k in range(n_u + 1):
        u = -1.0 + 2.0 * k / n_u  # -1 .. +1
        px = u * 1.0
        py = 0.55 * (u * u) - 0.15  # Curved outer spine
        u_profile.append((px, py))
    # Inner concave gutter trough (right back to left)
    for k in range(n_u, -1, -1):
        u = -1.0 + 2.0 * k / n_u
        px = u * 0.86
        py = 0.52 * (u * u) + 0.08  # Hollow interior scoop!
        u_profile.append((px, py))

    # Compute smooth blade frames & varying width (narrow at neck, widest across curve, softly spooned tapered tip!)
    tangents = []
    for i in range(len(curve_pts)):
        t = curve_pts[min(len(curve_pts) - 1, i + 1)] - curve_pts[max(0, i - 1)]
        tangents.append(t.normalized())

    blade_rings = []
    for i, p in enumerate(curve_pts):
        s = i / (len(curve_pts) - 1)
        # Width swells from 0.009m at neck to 0.0165m mid-blade, then smoothly rounds to a spoon tip
        hw = 0.0085 + 0.0085 * math.sin(s * math.pi * 0.88)
        if s > 0.88:
            hw *= max(0.18, math.cos(((s - 0.88) / 0.12) * math.pi * 0.48))
        depth_s = 0.007 + 0.009 * math.sin(s * math.pi * 0.85)
        if s > 0.88:
            depth_s *= max(0.25, 1.0 - (s - 0.88) / 0.15)
        right = Vector((1, 0, 0))
        norm = right.cross(tangents[i]).normalized()  # Points into the concave interior of the curve!
        ring = [p + right * (px * hw) + norm * (py * depth_s) for (px, py) in u_profile]
        blade_rings.append(ring)

    parts.append(obj_from_bmesh("StrigilBlade", bm_loft(blade_rings, closed_u=True, cap_start=True, cap_end=True),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=55.0, uv_scale=4.0))

    hero = join_objects(parts, "ToolStrigil", origin=(0, 0, 0), smooth=True, auto_smooth_deg=50.0, uv_scale=4.0)
    return [hero]


# --- 17. tool_mallet.glb (0.36m long, grip at (0,0,0), heavy barrel head pointing along -Z = +Y Bl) ---
def build_tool_mallet() -> list[bpy.types.Object]:
    parts = []
    # Axis: Blender +Y = glTF -Z.
    # Handle butt pommel at y = -0.105m, ergonomic palm swell centered at y = 0.0,
    # barrel mallet head centered at y = +0.205m extending to y = +0.255m -> total length 0.360m!

    # Turned ash/cedar mallet handle along Y (lathed along Z then rotated -90 deg around X -> +Y)
    handle_prof = [
        (0.005, -0.105), (0.017, -0.098), (0.022, -0.084), (0.018, -0.068),  # Flared butt knob
        (0.0165, -0.042), (0.0195, 0.000), (0.0175, 0.048),  # Ergonomic palm swell at origin!
        (0.0145, 0.095), (0.0160, 0.135), (0.0185, 0.165),   # Widened sturdy neck
        (0.0185, 0.254), (0.0155, 0.258),  # Through-tenon emerging subtly on far side
    ]
    hbm = bm_lathe(handle_prof, segments=24)
    bmesh.ops.rotate(hbm, matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"), verts=hbm.verts)
    parts.append(obj_from_bmesh("MalletHandle", hbm, "CedarWood", smooth=True, auto_smooth_deg=55.0))

    # Heavy chamfered barrel-shaped cedar mallet head centered at y = +0.205m, striking faces along ±Z (= glTF ±Y!)
    head_y = 0.205
    barrel_prof = [
        (0.036, -0.076), (0.044, -0.066),  # Bottom 45-deg chamfered striking face
        (0.047, -0.042), (0.052, 0.000), (0.047, 0.042),  # Swollen barrel belly
        (0.044, 0.066), (0.036, 0.076),  # Top 45-deg chamfered striking face
    ]
    bbm = bm_lathe(barrel_prof, segments=32, center_xy=(0.0, head_y))
    parts.append(obj_from_bmesh("MalletHead", bbm, "CedarWood", smooth=True, auto_smooth_deg=42.0))

    # Twin forged iron reinforcing hoops shrunk around both ends of the barrel head (z = ±0.048m) + brads!
    for z_sgn in (-1.0, 1.0):
        zc = z_sgn * 0.048
        hoop_prof = [
            (0.0465, zc - 0.013), (0.0510, zc - 0.012), (0.0522, zc),
            (0.0510, zc + 0.012), (0.0465, zc + 0.013),
        ]
        parts.append(obj_from_bmesh(f"IronHoop_{z_sgn}", bm_lathe(hoop_prof, segments=32, cap_bottom=False, cap_top=False, center_xy=(0.0, head_y)),
                                    "ForgedIron", smooth=True, auto_smooth_deg=42.0))
        # 6 tiny forged iron brads around each iron band
        for b in range(6):
            a = b * (math.pi / 3.0) + math.pi / 6.0
            brad = bm_ellipsoid(0.0038, 0.0038, 0.0038, u_segs=6, v_segs=5,
                                center=(0.0525 * math.cos(a), head_y + 0.0525 * math.sin(a), zc))
            parts.append(obj_from_bmesh(f"HoopBrad_{z_sgn}_{b}", brad, "ForgedIron", smooth=True, auto_smooth_deg=180.0))

    # Small iron security wedge driven into handle tenon end
    wedge = bm_box(0.022, 0.006, 0.004, center=(0, 0.258, 0))
    parts.append(obj_from_bmesh("TenonWedge", wedge, "ForgedIron", smooth=True, auto_smooth_deg=35.0))

    hero = join_objects(parts, "ToolMallet", origin=(0, 0, 0), smooth=True, auto_smooth_deg=45.0, uv_scale=3.0)
    return [hero]


# --- 18. tool_skimmer.glb (1.38m long, grip at (0,0,0), circular bronze mesh hoop along -Z = +Y Bl) ---
def build_tool_skimmer() -> list[bpy.types.Object]:
    parts = []
    # Axis: Blender +Y = glTF -Z.
    # Butt cap at y = -0.16m, grip handle centered at (0,0,0), shaft to y = +0.94m,
    # circular bronze hoop center at y = +1.08m with radius 0.14m -> tip at y = +1.22m -> total 1.38m!

    # Slender turned cedar shaft (y = -0.155 .. +0.920m)
    shaft_prof = [
        (0.0155, -0.155), (0.0160, -0.050), (0.0168, 0.000),  # Slight grip swell at (0,0,0)
        (0.0155, 0.080), (0.0142, 0.500), (0.0135, 0.920),
    ]
    sbm = bm_lathe(shaft_prof, segments=20)
    bmesh.ops.rotate(sbm, matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"), verts=sbm.verts)
    parts.append(obj_from_bmesh("SkimmerShaft", sbm, "CedarWood", smooth=True, auto_smooth_deg=48.0))

    # Turned bronze butt endcap & decorative grip collar rings
    cap_prof = [(0.004, -0.162), (0.016, -0.156), (0.0175, -0.130), (0.0165, -0.124)]
    cbm = bm_lathe(cap_prof, segments=20)
    bmesh.ops.rotate(cbm, matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"), verts=cbm.verts)
    parts.append(obj_from_bmesh("ButtCap", cbm, "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))
    for gy in (-0.068, 0.068):
        parts.append(obj_from_bmesh(f"GripRing_{gy}", bm_torus(0.0168, 0.0030, major_segs=18, minor_segs=6, axis="Y", center=(0, gy, 0)),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Socketed bronze ferrule & decorative Y-fork collar joining shaft to hoop (y = +0.85 .. +0.96m)
    fer_prof = [(0.0155, 0.855), (0.0172, 0.865), (0.0165, 0.925), (0.0195, 0.945), (0.012, 0.955)]
    fbm = bm_lathe(fer_prof, segments=20)
    bmesh.ops.rotate(fbm, matrix=Matrix.Rotation(-math.pi / 2.0, 3, "X"), verts=fbm.verts)
    parts.append(obj_from_bmesh("SocketFerrule", fbm, "AntiqueBronze", smooth=True, auto_smooth_deg=45.0))
    for sgn in (-1.0, 1.0):
        fork_pts = bezier3(
            Vector((0.0, 0.925, 0.0)),
            Vector((sgn * 0.032, 0.945, 0.0)),
            Vector((sgn * 0.068, 0.965, 0.0)),
            Vector((sgn * 0.095, 0.985, 0.0)),
            n=8,
        )
        parts.append(obj_from_bmesh(f"ForkBrace_{sgn}", bm_tube(fork_pts, 0.0055, sides=8),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Circular forged bronze skimmer ring hoop centered at y = +1.08m, radius = 0.136m (outer rim reaches +1.22m!)
    hoop_y = 1.080
    hoop_r = 0.136
    hoop_pts = [Vector((hoop_r * math.cos(2 * math.pi * k / 40), hoop_y + hoop_r * math.sin(2 * math.pi * k / 40), 0.0)) for k in range(40)]
    hoop_prof = [(-0.75, -1.0), (0.75, -1.0), (1.0, -0.5), (1.0, 0.5), (0.75, 1.0), (-0.75, 1.0), (-1.0, 0.5), (-1.0, -0.5)]
    parts.append(obj_from_bmesh("BronzeHoop", bm_tube(hoop_pts, 0.0068, profile_2d=hoop_prof, closed_loop=True),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=42.0))

    # Fine crossed bronze mesh ribs forming a shallow dished leaf-skimming basket (sagging -0.032m along -Z!)
    sag_max = 0.032
    wire_r = 0.0019
    rib_offsets = [-0.105, -0.070, -0.035, 0.0, 0.035, 0.070, 0.105]
    # Longitudinal ribs (along Y)
    for idx, rx in enumerate(rib_offsets):
        span = math.sqrt(max(0.0001, hoop_r**2 - rx**2))
        pts = []
        for k in range(13):
            u = -1.0 + 2.0 * k / 12.0
            dy = u * span
            r2 = (rx**2 + dy**2) / (hoop_r**2)
            z = -sag_max * max(0.0, 1.0 - r2)
            pts.append(Vector((rx, hoop_y + dy, z)))
        parts.append(obj_from_bmesh(f"MeshLon_{idx}", bm_tube(pts, wire_r, sides=6),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))
    # Transverse ribs (along X)
    for idx, dy in enumerate(rib_offsets):
        span = math.sqrt(max(0.0001, hoop_r**2 - dy**2))
        pts = []
        for k in range(13):
            u = -1.0 + 2.0 * k / 12.0
            dx = u * span
            r2 = (dx**2 + dy**2) / (hoop_r**2)
            z = -sag_max * max(0.0, 1.0 - r2)
            pts.append(Vector((dx, hoop_y + dy, z)))
        parts.append(obj_from_bmesh(f"MeshLat_{idx}", bm_tube(pts, wire_r, sides=6),
                                    "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    # Inner concentric wire stiffening ring in mesh basket
    inner_r = 0.072
    inner_pts = [Vector((inner_r * math.cos(2 * math.pi * k / 28), hoop_y + inner_r * math.sin(2 * math.pi * k / 28),
                         -sag_max * (1.0 - (inner_r / hoop_r) ** 2))) for k in range(28)]
    parts.append(obj_from_bmesh("MeshInnerRing", bm_tube(inner_pts, wire_r * 1.15, sides=6, closed_loop=True),
                                "AntiqueBronze", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "ToolSkimmer", origin=(0, 0, 0), smooth=True, auto_smooth_deg=48.0, uv_scale=2.5)
    return [hero]


# --- 19. tool_hemlock.glb (0.16m tall, centered at grip (0,0,0), bulbous fluted emerald glass phial + cork + glow) ---
def build_tool_hemlock() -> list[bpy.types.Object]:
    parts = []
    # Vertical bottle axis along Blender +Z (= glTF +Y upright in hand!), centered around grip (0,0,0):
    # Glass base at z = -0.075m, bulbous belly around z = -0.025m, neck z = +0.02..+0.068m, cork top at z = +0.085m -> 0.160m tall!

    # Bulbous 12-fluted spiraled dark emerald blown-glass unguentarium body (z = -0.075 .. +0.068m)
    glass_prof = [
        (0.003, -0.070), (0.018, -0.075), (0.026, -0.073),  # Authentic Roman blown-glass kick-up base
        (0.036, -0.058), (0.041, -0.038), (0.040, -0.015),  # Bulbous fluted belly
        (0.032, 0.005), (0.018, 0.018),
        (0.015, 0.022), (0.017, 0.025), (0.0125, 0.028),    # Blown-glass shoulder collar ring
        (0.0115, 0.044), (0.0125, 0.058),                   # Slender unguentarium neck
        (0.0195, 0.065), (0.0205, 0.069), (0.0165, 0.070),  # Flared rolled glass lip
        (0.0105, 0.064), (0.0098, 0.045),                   # Inner mouth lip
    ]

    def spiral_flutes(ang: float, z: float, r: float) -> float:
        # 12 graceful spiraled vertical flutes along the bulbous glass belly (-0.068 < z < 0.012)
        if -0.068 < z < 0.012 and r > 0.020:
            fade = math.sin(((z + 0.068) / 0.080) * math.pi)
            twist = (z + 0.040) * 14.0
            return r + 0.0028 * math.cos(ang * 12.0 + twist) * fade
        return r

    parts.append(obj_from_bmesh("EmeraldGlassBody", bm_lathe(glass_prof, segments=48, radius_mod_fn=spiral_flutes),
                                "EmeraldGlass", smooth=True, auto_smooth_deg=65.0, uv_scale=5.0))

    # Tapered porous cork stopper seated snugly in neck (z = +0.052 .. +0.085m)
    cork_prof = [
        (0.0094, 0.052), (0.0108, 0.066), (0.0132, 0.076), (0.0136, 0.082), (0.0115, 0.085),
    ]
    parts.append(obj_from_bmesh("CorkStopper", bm_lathe(cork_prof, segments=22),
                                "CorkWood", smooth=True, auto_smooth_deg=45.0, uv_scale=6.0))

    # Faint glowing emerald toxin liquid core + 5 suspended luminous toxin bubbles inside!
    liquid_prof = [
        (0.003, -0.066), (0.022, -0.066), (0.031, -0.054), (0.034, -0.036),
        (0.033, -0.016), (0.027, -0.002), (0.022, 0.002),  # Slightly concave surface meniscus
        (0.012, -0.0005), (0.001, -0.001),
    ]
    parts.append(obj_from_bmesh("PoisonLiquidCore", bm_lathe(liquid_prof, segments=32),
                                "PoisonGlow", smooth=True, auto_smooth_deg=180.0))

    # 5 tiny suspended glowing bubbles rising in the hemlock elixir
    for bi, (bx, by, bz, br) in enumerate([
        (0.008, -0.006, -0.020, 0.0042),
        (-0.010, 0.005, -0.035, 0.0036),
        (0.004, 0.009, -0.048, 0.0030),
        (-0.006, -0.010, -0.010, 0.0028),
        (0.000, 0.002, 0.008, 0.0024),
    ]):
        parts.append(obj_from_bmesh(f"ToxinBubble_{bi}", bm_ellipsoid(br, br, br, u_segs=8, v_segs=6, center=(bx, by, bz)),
                                    "PoisonGlow", smooth=True, auto_smooth_deg=180.0))

    hero = join_objects(parts, "ToolHemlock", origin=(0, 0, 0), smooth=True, auto_smooth_deg=55.0, uv_scale=5.0)
    return [hero]


# =============================================================================
# 6. EXPORT PIPELINE & AUTOMATED BLENDER VERIFICATION SUITE
# =============================================================================

PROP_REGISTRY = [
    ("statue_classical.glb", build_statue_classical, []),
    ("bust_imperial.glb", build_bust_imperial, []),
    ("lion_spout.glb", build_lion_spout, []),
    ("brazier_iron.glb", build_brazier_iron, []),
    ("oil_lamp_hanging.glb", build_oil_lamp_hanging, []),
    ("amphora_oil.glb", build_amphora_oil, []),
    ("bench_marble.glb", build_bench_marble, []),
    ("cubby_rack.glb", build_cubby_rack, [f"LootPurse_{i}" for i in range(6)]),
    ("linen_stand.glb", build_linen_stand, [f"TowelStack_{i}" for i in range(3)]),
    ("aqueduct_valve.glb", build_aqueduct_valve, ["ValveWheel"]),
    ("steam_damper.glb", build_steam_damper, ["DamperLever"]),
    ("firewood_bundle.glb", build_firewood_bundle, []),
    ("linen_towel.glb", build_linen_towel, []),
    ("contract_scroll.glb", build_contract_scroll, []),
    ("tool_pugio.glb", build_tool_pugio, []),
    ("tool_strigil.glb", build_tool_strigil, []),
    ("tool_mallet.glb", build_tool_mallet, []),
    ("tool_skimmer.glb", build_tool_skimmer, []),
    ("tool_hemlock.glb", build_tool_hemlock, []),
]


def export_selected_glb(objs: list[bpy.types.Object], filepath: str):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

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


def inspect_glb_json(filepath: str) -> dict:
    with open(filepath, "rb") as f:
        data = f.read()
    magic = data[:4]
    assert magic == b"glTF", f"Invalid GLB magic header in {filepath}"
    chunk_len = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + chunk_len].decode("utf-8"))


def verify_all_exports() -> list[dict]:
    """Re-imports every exported .glb cleanly into Blender and validates geometry, UVs, materials, and pivots."""
    results = []
    all_ok = True

    for filename, _, expected_nodes in PROP_REGISTRY:
        filepath = os.path.join(OUT_DIR, filename)
        if not os.path.exists(filepath):
            print(f"[FAIL] Missing exported file: {filepath}")
            all_ok = False
            continue

        size_kb = os.path.getsize(filepath) / 1024.0
        gltf_json = inspect_glb_json(filepath)
        json_node_names = {n.get("name", "") for n in gltf_json.get("nodes", [])}

        # Clean Blender re-import check
        clear_scene()
        bpy.ops.import_scene.gltf(filepath=filepath)

        imported_objs = list(bpy.context.scene.objects)
        mesh_objs = [o for o in imported_objs if o.type == "MESH"]
        imported_names = {o.name for o in imported_objs}

        total_tris = 0
        all_have_uvs = True
        mat_names = set()

        # Compute world-space glTF Y-up bounding box from Blender re-imported meshes
        # Remember: Blender (X, Y, Z) corresponds to glTF (X, Z, -Y)
        b_min = [1e9, 1e9, 1e9]
        b_max = [-1e9, -1e9, -1e9]

        depsgraph = bpy.context.evaluated_depsgraph_get()
        for o in mesh_objs:
            ev = o.evaluated_get(depsgraph)
            m = ev.to_mesh()
            m.calc_loop_triangles()
            total_tris += len(m.loop_triangles)
            if not m.uv_layers or len(m.uv_layers.active.data) == 0:
                all_have_uvs = False
            for mat in m.materials:
                if mat:
                    mat_names.add(mat.name)
            wm = o.matrix_world
            for v in m.vertices:
                w = wm @ v.co
                # Convert back to glTF Y-up: (w.x, w.z, -w.y)
                gx, gy, gz = w.x, w.z, -w.y
                b_min[0] = min(b_min[0], gx)
                b_min[1] = min(b_min[1], gy)
                b_min[2] = min(b_min[2], gz)
                b_max[0] = max(b_max[0], gx)
                b_max[1] = max(b_max[1], gy)
                b_max[2] = max(b_max[2], gz)
            ev.to_mesh_clear()

        missing_nodes = [n for n in expected_nodes if (n not in imported_names and n not in json_node_names)]
        ok = (len(mesh_objs) > 0) and (total_tris > 0) and all_have_uvs and (len(missing_nodes) == 0)
        if not ok:
            all_ok = False

        dims = (b_max[0] - b_min[0], b_max[1] - b_min[1], b_max[2] - b_min[2])
        results.append({
            "filename": filename,
            "size_kb": size_kb,
            "tris": total_tris,
            "uv_ok": all_have_uvs,
            "dims": dims,
            "min": tuple(b_min),
            "max": tuple(b_max),
            "materials": sorted(mat_names),
            "expected_nodes": expected_nodes,
            "missing_nodes": missing_nodes,
            "ok": ok,
        })

    print("\n" + "=" * 114)
    print(f"{'FILENAME':<24} {'KB':>7} {'TRIS':>7} {'BBOX glTF WxHxD (m)':<24} {'Y_MIN..Y_MAX':<16} {'UV':>3} {'STATUS'}")
    print("-" * 114)
    for r in results:
        dx, dy, dz = r["dims"]
        bbox_s = f"{dx:.2f} x {dy:.2f} x {dz:.2f}"
        yr_s = f"[{r['min'][1]:+.2f}, {r['max'][1]:+.2f}]"
        status = "OK" if r["ok"] else f"FAIL (missing={r['missing_nodes']})"
        if r["expected_nodes"] and r["ok"]:
            status = f"OK ({len(r['expected_nodes'])} pivot nodes)"
        print(f"{r['filename']:<24} {r['size_kb']:>7.1f} {r['tris']:>7d} {bbox_s:<24} {yr_s:<16} {'Y' if r['uv_ok'] else 'N':>3} {status}")
    print("=" * 114)

    if not all_ok:
        raise RuntimeError("One or more GLB assets failed verification!")
    return results


def main():
    global TEX_PATHS
    print("Generating compact PBR prop textures...")
    TEX_PATHS = generate_prop_textures()

    print(f"Building and exporting {len(PROP_REGISTRY)} hero Roman props & tools into {OUT_DIR}...")
    for idx, (filename, builder_fn, expected_nodes) in enumerate(PROP_REGISTRY, 1):
        clear_scene()
        objs = builder_fn()
        out_path = os.path.join(OUT_DIR, filename)
        export_selected_glb(objs, out_path)
        print(f"  [{idx:02d}/19] Exported {filename} ({os.path.getsize(out_path) / 1024.0:.1f} KB)")

    print("\nRunning automated Blender re-import & pivot verification...")
    verify_all_exports()
    print("ALL 19 ROMAN PROPS & FIRST-PERSON TOOLS EXPORTED AND VERIFIED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
