#!/usr/bin/env python3
"""
Procedural Rigged & Animated Roman Character Generator for
"Bathkeeper of Rome (Thermae Imperium)" — Blender 4.0+

Generates 6 realistically proportioned, smoothly sculpted, 20-bone armature-rigged
and 10-clip NLA-animated Roman character .glb files into:
  /home/antigravity/thermae-imperium/public/assets/models/

Characters:
  1. char_plebeian.glb (~1.76m) - Everyday Roman citizen bather in cream bath wrap
  2. char_merchant.glb (~1.78m) - Saffron-ochre tunic, wine clavi, belt & coin pouch
  3. char_senator.glb  (~1.80m) - Senator Crassus in ivory toga praetexta + Tyrian purple + gold ring
  4. char_gaius.glb    (~1.78m) - Gaius the Imperial Architect in slate-blue/cream tunic, scroll & bronze fibula
  5. char_servus.glb   (~1.72m) - Servus Helper in one-shoulder oatmeal exomis & dark apron
  6. char_guard.glb    (~1.82m) - Roman City Watch in lorica cuirass, pteruges, galea helmet, greaves & watch spear

Coordinate convention:
  - Origin at floor between feet (0, 0, 0)
  - Character faces -Y in Blender -> +Z in glTF (export_yup=True)
  - Character's LEFT is +X, RIGHT is -X
"""

import os
import math
import json
import struct
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

# =============================================================================
# GLOBAL CONSTANTS
# =============================================================================

OUTPUT_DIR = "/home/antigravity/thermae-imperium/public/assets/models"
FPS = 20  # Every clip duration is an exact integer frame count at 20 FPS

BONE_NAMES = [
    "Root", "Hips", "Spine", "Chest", "Neck", "Head",
    "ShoulderL", "UpperArmL", "ForearmL", "HandL",
    "ShoulderR", "UpperArmR", "ForearmR", "HandR",
    "ThighL", "ShinL", "FootL",
    "ThighR", "ShinR", "FootR",
]

# (clip_name, duration_seconds, is_loop)
ANIMATION_SPECS = [
    ("idle",        2.40, True),
    ("walk",        1.00, True),
    ("soak",        2.40, True),
    ("lounge",      2.60, True),
    ("sweat_cough", 1.60, True),
    ("stagger",     1.80, True),
    ("panic_run",   0.65, True),
    ("collapse",    1.00, False),
    ("dead_prone",  0.50, True),
    ("work_chore",  1.40, True),
]

CHARACTER_SPECS = [
    {
        "filename": "char_plebeian.glb",
        "id": "Plebeian",
        "body_height": 1.76,
        "broadness": 1.00,
        "waist_scale": 0.99,
        "chest_scale": 1.04,
        "skin_color": (0.76, 0.56, 0.43),
        "hair_color": (0.20, 0.13, 0.085),
        "hair_style": "caesar_curls",
        "beard_style": None,
        "jaw_width": 1.00,
        "costume": "plebeian_wrap",
    },
    {
        "filename": "char_merchant.glb",
        "id": "Merchant",
        "body_height": 1.78,
        "broadness": 1.04,
        "waist_scale": 1.12,
        "chest_scale": 1.05,
        "skin_color": (0.73, 0.52, 0.39),
        "hair_color": (0.14, 0.09, 0.06),
        "hair_style": "curly_full",
        "beard_style": "short_trimmed",
        "jaw_width": 1.04,
        "costume": "merchant_tunic",
    },
    {
        "filename": "char_senator.glb",
        "id": "SenatorCrassus",
        "body_height": 1.80,
        "broadness": 1.05,
        "waist_scale": 1.04,
        "chest_scale": 1.03,
        "skin_color": (0.81, 0.63, 0.51),
        "hair_color": (0.68, 0.69, 0.72),
        "hair_style": "senator_caesar",
        "beard_style": None,
        "jaw_width": 1.07,
        "costume": "senator_toga",
    },
    {
        "filename": "char_gaius.glb",
        "id": "GaiusArchitect",
        "body_height": 1.78,
        "broadness": 1.02,
        "waist_scale": 1.02,
        "chest_scale": 1.02,
        "skin_color": (0.74, 0.55, 0.42),
        "hair_color": (0.43, 0.40, 0.38),
        "hair_style": "gaius_waves",
        "beard_style": "full_architect",
        "jaw_width": 1.03,
        "costume": "gaius_architect",
    },
    {
        "filename": "char_servus.glb",
        "id": "ServusHelper",
        "body_height": 1.72,
        "broadness": 0.94,
        "waist_scale": 0.93,
        "chest_scale": 0.97,
        "skin_color": (0.69, 0.49, 0.36),
        "hair_color": (0.24, 0.16, 0.11),
        "hair_style": "servus_cropped",
        "beard_style": None,
        "jaw_width": 0.96,
        "costume": "servus_exomis",
    },
    {
        "filename": "char_guard.glb",
        "id": "RomanGuard",
        "body_height": 1.76,  # Helmet dome + crimson crest reaches ~1.82m
        "broadness": 1.08,
        "waist_scale": 0.98,
        "chest_scale": 1.08,
        "skin_color": (0.72, 0.51, 0.38),
        "hair_color": (0.15, 0.10, 0.07),
        "hair_style": "guard_short",
        "beard_style": None,
        "jaw_width": 1.08,
        "costume": "guard_lorica",
    },
]


# =============================================================================
# MATH HELPERS
# =============================================================================

def srgb_to_linear(rgb):
    """Convert intuitive sRGB [0..1] color tuple to linear RGB for Principled BSDF."""
    out = []
    for c in rgb:
        if c <= 0.04045:
            out.append(c / 12.92)
        else:
            out.append(((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def clamp(x, lo, hi):
    return lo if x < lo else (hi if x > hi else x)


def smoothstep(edge0, edge1, x):
    if abs(edge1 - edge0) < 1e-8:
        return 1.0 if x >= edge1 else 0.0
    t = clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def gauss(x, mu, sigma):
    d = (x - mu) / sigma
    return math.exp(-0.5 * d * d)


def anat_mat(pitch_deg=0.0, roll_deg=0.0, yaw_deg=0.0):
    """
    Anatomical rotation in Blender world axes:
      - pitch_deg (+X): positive pitches UP (+Z) toward FORWARD (-Y);
                        for hanging limbs (-Z), NEGATIVE swings forward (-Y).
      - roll_deg  (-Y): positive tilts UP (+Z) toward RIGHT (-X) / rolls clockwise facing forward.
                        Note: around Blender +Y, +Y rot tilts +Z toward +X (LEFT).
                        So we rotate around -Y by +roll_deg => Euler Y = -roll_deg.
      - yaw_deg   (+Z): positive turns FORWARD (-Y) toward character's LEFT (+X).
    """
    rx = math.radians(pitch_deg)
    ry = math.radians(-roll_deg)
    rz = math.radians(yaw_deg)
    return Euler((rx, ry, rz), 'ZXY').to_matrix()


def vec_to_rot_between(v_from, v_to):
    vf = v_from.normalized()
    vt = v_to.normalized()
    return vf.rotation_difference(vt).to_matrix()


# =============================================================================
# PROCEDURAL PACKED MICRO-TEXTURES & BLENDER 4.0 PBR MATERIALS
# =============================================================================

def _make_packed_image(name, rgba_array):
    """Create a packed Blender Image from an (H, W, 4) float32 numpy array [0..1]."""
    h, w, _ = rgba_array.shape
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True, float_buffer=False)
    img.pixels.foreach_set(np.clip(rgba_array, 0.0, 1.0).astype(np.float32).ravel())
    img.pack()
    return img


def _height_to_normal(height_map, strength=1.5):
    """Convert 2D tileable height field (H, W) into tangent-space RGB normal map."""
    dx = (np.roll(height_map, -1, axis=1) - np.roll(height_map, 1, axis=1)) * strength
    dy = (np.roll(height_map, -1, axis=0) - np.roll(height_map, 1, axis=0)) * strength
    nz = np.ones_like(height_map)
    norm = np.sqrt(dx * dx + dy * dy + nz * nz) + 1e-8
    nx = (-dx / norm) * 0.5 + 0.5
    ny = (-dy / norm) * 0.5 + 0.5
    nz = (nz / norm) * 0.5 + 0.5
    out = np.ones((height_map.shape[0], height_map.shape[1], 4), dtype=np.float32)
    out[..., 0] = nx
    out[..., 1] = ny
    out[..., 2] = nz
    return out


def build_shared_textures():
    """Generate compact 128x128 tileable micro-detail textures once per character scene."""
    rng = np.random.default_rng(42)
    N = 128
    u = np.linspace(0, 2 * math.pi, N, endpoint=False)
    uu, vv = np.meshgrid(u, u)

    textures = {}

    # 1. Woven linen/wool cloth weave (albedo tint + normal)
    warp = np.sin(uu * 24.0) * 0.5 + 0.5
    weft = np.sin(vv * 24.0) * 0.5 + 0.5
    checker = ((np.sin(uu * 12.0) * np.sin(vv * 12.0)) > 0).astype(np.float32)
    weave_h = warp * checker + weft * (1.0 - checker)
    slub = (np.sin(uu * 3.0 + np.sin(vv * 2.0)) * 0.15 + rng.normal(0, 0.06, (N, N)))
    cloth_h = np.clip(0.5 + 0.35 * (weave_h - 0.5) + slub, 0.0, 1.0)
    cloth_n = _height_to_normal(cloth_h, strength=1.8)
    textures["cloth_normal"] = _make_packed_image("Tex_ClothNormal", cloth_n)
    textures["cloth_normal"].colorspace_settings.name = "Non-Color"

    # Subtle fabric albedo brightness variation (centered around 0.94..1.0)
    cloth_v = 0.88 + 0.12 * cloth_h
    cloth_a = np.ones((N, N, 4), dtype=np.float32)
    cloth_a[..., 0] = cloth_v
    cloth_a[..., 1] = cloth_v
    cloth_a[..., 2] = cloth_v
    textures["cloth_mask"] = _make_packed_image("Tex_ClothMask", cloth_a)

    # 2. Leather pebble grain normal
    noise_l = rng.normal(0.5, 0.22, (N, N))
    # Smooth slightly via neighbor average for organic pebble grain
    for _ in range(2):
        noise_l = (
            noise_l * 0.4
            + (np.roll(noise_l, 1, 0) + np.roll(noise_l, -1, 0)
               + np.roll(noise_l, 1, 1) + np.roll(noise_l, -1, 1)) * 0.15
        )
    leather_n = _height_to_normal(noise_l, strength=2.6)
    textures["leather_normal"] = _make_packed_image("Tex_LeatherNormal", leather_n)
    textures["leather_normal"].colorspace_settings.name = "Non-Color"

    # 3. Brushed / hammered Roman metal normal
    brush = np.sin(uu * 4.0) * 0.15 + np.sin(vv * 32.0 + np.sin(uu * 3.0)) * 0.12
    hammer = np.sin(uu * 5.0 + 0.7) * np.cos(vv * 5.0 - 0.4) * 0.20 + rng.normal(0, 0.05, (N, N))
    metal_h = 0.5 + brush + hammer
    metal_n = _height_to_normal(metal_h, strength=1.1)
    textures["metal_normal"] = _make_packed_image("Tex_MetalNormal", metal_n)
    textures["metal_normal"].colorspace_settings.name = "Non-Color"

    # 4. Subtle skin micro-texture normal
    skin_n_h = rng.normal(0.5, 0.10, (N, N))
    skin_n_h = 0.5 * skin_n_h + 0.125 * (
        np.roll(skin_n_h, 1, 0) + np.roll(skin_n_h, -1, 0)
        + np.roll(skin_n_h, 1, 1) + np.roll(skin_n_h, -1, 1)
    )
    skin_n = _height_to_normal(skin_n_h, strength=0.7)
    textures["skin_normal"] = _make_packed_image("Tex_SkinNormal", skin_n)
    textures["skin_normal"].colorspace_settings.name = "Non-Color"

    # 5. Hair / horsehair fibrous strand normal
    hair_h = 0.5 + 0.35 * np.sin(uu * 28.0 + 0.8 * np.sin(vv * 3.0)) + 0.12 * np.sin(uu * 56.0)
    hair_n = _height_to_normal(hair_h, strength=2.0)
    textures["hair_normal"] = _make_packed_image("Tex_HairNormal", hair_n)
    textures["hair_normal"].colorspace_settings.name = "Non-Color"

    # 6. Parchment scroll with subtle drafted Roman floorplan lines
    parch = np.ones((N, N, 4), dtype=np.float32)
    grain = 0.92 + 0.08 * np.sin(uu * 3.0) * np.cos(vv * 5.0) + rng.normal(0, 0.02, (N, N))
    parch[..., 0] = np.clip(0.89 * grain, 0, 1)
    parch[..., 1] = np.clip(0.81 * grain, 0, 1)
    parch[..., 2] = np.clip(0.64 * grain, 0, 1)
    # Architectural sepia ink lines (thermae pool layout)
    ink = np.zeros((N, N), dtype=bool)
    ink[20:108, 22:25] = True
    ink[20:108, 102:105] = True
    ink[20:23, 22:105] = True
    ink[105:108, 22:105] = True
    ink[58:61, 22:105] = True
    ink[20:108, 62:65] = True
    # Circular apse motif
    yy_i, xx_i = np.mgrid[0:N, 0:N]
    rad_a = np.sqrt((xx_i - 64) ** 2 + (yy_i - 64) ** 2)
    ink |= (np.abs(rad_a - 24.0) < 1.5)
    parch[ink, 0] *= 0.42
    parch[ink, 1] *= 0.34
    parch[ink, 2] *= 0.25
    textures["parchment"] = _make_packed_image("Tex_Parchment", parch)

    return textures


def make_pbr_material(name, base_color, roughness=0.75, metallic=0.0,
                      normal_img=None, normal_strength=0.45,
                      albedo_img=None, uv_scale=4.0,
                      emission_color=(0.0, 0.0, 0.0), emission_strength=0.0):
    """Create a Blender 4.0 Principled BSDF material cleanly exportable to glTF 2.0.
    Accepts intuitive sRGB [0..1] colors and converts to linear RGB for constant BSDF sockets.
    """
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (500, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    lin_col = srgb_to_linear(base_color)
    bsdf.inputs["Base Color"].default_value = (*lin_col, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Emission Color"].default_value = (*srgb_to_linear(emission_color), 1.0)
    bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # UV mapping node if any texture is used
    mapping = None
    if albedo_img is not None or normal_img is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-680, 0)
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.location = (-480, 0)
        mapping.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
        nt.links.new(tc.outputs["UV"], mapping.inputs["Vector"])

    if albedo_img is not None:
        tex_a = nt.nodes.new("ShaderNodeTexImage")
        tex_a.location = (-240, 180)
        tex_a.image = albedo_img
        nt.links.new(mapping.outputs["Vector"], tex_a.inputs["Vector"])
        if base_color != (1.0, 1.0, 1.0):
            # Tint packed sRGB image directly in sRGB space
            h, w = albedo_img.size[1], albedo_img.size[0]
            px = np.array(albedo_img.pixels[:], dtype=np.float32).reshape((h, w, 4))
            tinted = px.copy()
            tinted[..., 0] *= base_color[0]
            tinted[..., 1] *= base_color[1]
            tinted[..., 2] *= base_color[2]
            t_img = _make_packed_image(f"Tex_{name}_Albedo", tinted)
            tex_a.image = t_img
        nt.links.new(tex_a.outputs["Color"], bsdf.inputs["Base Color"])

    if normal_img is not None:
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.location = (-240, -180)
        tex_n.image = normal_img
        nt.links.new(mapping.outputs["Vector"], tex_n.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.location = (0, -180)
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def build_character_materials(spec, textures):
    """Build complete PBR material palette (intuitive sRGB inputs) for a character."""
    mats = {}
    sc = spec["skin_color"]
    hc = spec["hair_color"]

    mats["skin"] = make_pbr_material(
        "Mat_Skin", sc, roughness=0.58, metallic=0.0,
        normal_img=textures["skin_normal"], normal_strength=0.18, uv_scale=6.0,
    )
    # Natural warm terracotta-rose Roman lip tone
    mats["lips"] = make_pbr_material(
        "Mat_Lips", (sc[0] * 0.84, sc[1] * 0.62, sc[2] * 0.57), roughness=0.48,
    )
    mats["hair"] = make_pbr_material(
        "Mat_Hair", hc, roughness=0.68, metallic=0.0,
        normal_img=textures["hair_normal"], normal_strength=0.55, uv_scale=5.0,
    )
    mats["eye_white"] = make_pbr_material("Mat_EyeSclera", (0.86, 0.84, 0.81), roughness=0.22)
    mats["eye_iris"] = make_pbr_material("Mat_EyeIris", (0.28, 0.17, 0.10), roughness=0.14)
    mats["eye_pupil"] = make_pbr_material("Mat_EyePupil", (0.04, 0.03, 0.03), roughness=0.10)
    mats["leather_dark"] = make_pbr_material(
        "Mat_LeatherDark", (0.26, 0.15, 0.09), roughness=0.60,
        normal_img=textures["leather_normal"], normal_strength=0.50, uv_scale=5.0,
    )
    mats["leather_tan"] = make_pbr_material(
        "Mat_LeatherTan", (0.44, 0.27, 0.16), roughness=0.66,
        normal_img=textures["leather_normal"], normal_strength=0.45, uv_scale=5.0,
    )
    mats["bronze"] = make_pbr_material(
        "Mat_Bronze", (0.78, 0.58, 0.28), roughness=0.28, metallic=0.90,
        normal_img=textures["metal_normal"], normal_strength=0.25, uv_scale=4.0,
    )
    mats["iron"] = make_pbr_material(
        "Mat_Iron", (0.70, 0.73, 0.77), roughness=0.26, metallic=0.92,
        normal_img=textures["metal_normal"], normal_strength=0.22, uv_scale=4.0,
    )
    mats["brass"] = make_pbr_material(
        "Mat_Brass", (0.86, 0.68, 0.30), roughness=0.22, metallic=0.93,
        normal_img=textures["metal_normal"], normal_strength=0.20, uv_scale=4.0,
    )
    mats["gold"] = make_pbr_material(
        "Mat_Gold", (0.96, 0.78, 0.30), roughness=0.15, metallic=0.98,
    )
    mats["gem_carnelian"] = make_pbr_material(
        "Mat_Carnelian", (0.64, 0.11, 0.08), roughness=0.14, metallic=0.05,
    )
    mats["wood_ash"] = make_pbr_material(
        "Mat_AshWood", (0.38, 0.25, 0.15), roughness=0.68,
        normal_img=textures["hair_normal"], normal_strength=0.35, uv_scale=3.0,
    )
    mats["parchment"] = make_pbr_material(
        "Mat_Parchment", (1.0, 1.0, 1.0), roughness=0.82,
        albedo_img=textures["parchment"], uv_scale=1.0,
    )

    # Costume-specific cloth materials
    costume = spec["costume"]
    if costume == "plebeian_wrap":
        mats["cloth_main"] = make_pbr_material(
            "Mat_CreamLinen", (0.86, 0.80, 0.68), roughness=0.86,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.45, uv_scale=5.0,
        )
        mats["cloth_accent"] = make_pbr_material(
            "Mat_CreamSash", (0.76, 0.69, 0.56), roughness=0.88,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.50, uv_scale=5.0,
        )
    elif costume == "merchant_tunic":
        mats["cloth_main"] = make_pbr_material(
            "Mat_SaffronOchre", (0.76, 0.48, 0.12), roughness=0.82,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.42, uv_scale=6.0,
        )
        mats["cloth_accent"] = make_pbr_material(
            "Mat_WineBurgundy", (0.32, 0.055, 0.095), roughness=0.78,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.38, uv_scale=6.0,
        )
    elif costume == "senator_toga":
        mats["cloth_main"] = make_pbr_material(
            "Mat_IvoryWool", (0.90, 0.86, 0.77), roughness=0.87,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.48, uv_scale=6.0,
        )
        mats["cloth_under"] = make_pbr_material(
            "Mat_UnderTunicIvory", (0.82, 0.77, 0.68), roughness=0.86,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.40, uv_scale=6.0,
        )
        mats["cloth_accent"] = make_pbr_material(
            "Mat_TyrianPurple", (0.31, 0.055, 0.24), roughness=0.76,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.35, uv_scale=6.0,
        )
    elif costume == "gaius_architect":
        mats["cloth_main"] = make_pbr_material(
            "Mat_SlateBlueTunic", (0.14, 0.22, 0.31), roughness=0.83,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.42, uv_scale=6.0,
        )
        mats["cloth_accent"] = make_pbr_material(
            "Mat_CreamMantle", (0.85, 0.79, 0.68), roughness=0.85,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.45, uv_scale=5.0,
        )
        mats["scroll_cord"] = make_pbr_material(
            "Mat_CrimsonCord", (0.50, 0.10, 0.08), roughness=0.75,
        )
    elif costume == "servus_exomis":
        mats["cloth_main"] = make_pbr_material(
            "Mat_OatmealLinen", (0.66, 0.58, 0.45), roughness=0.91,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.58, uv_scale=5.0,
        )
        mats["cloth_accent"] = make_pbr_material(
            "Mat_DarkUmberApron", (0.34, 0.26, 0.18), roughness=0.90,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.55, uv_scale=5.0,
        )
    elif costume == "guard_lorica":
        mats["cloth_main"] = make_pbr_material(
            "Mat_CrimsonTunic", (0.48, 0.075, 0.075), roughness=0.83,
            albedo_img=textures["cloth_mask"], normal_img=textures["cloth_normal"],
            normal_strength=0.42, uv_scale=6.0,
        )
        mats["cloth_accent"] = make_pbr_material(
            "Mat_HorsehairCrest", (0.58, 0.06, 0.065), roughness=0.70,
            normal_img=textures["hair_normal"], normal_strength=0.70, uv_scale=6.0,
        )

    return mats


# =============================================================================
# RIG PROPORTIONS & 20-BONE HUMANOID ARMATURE
# =============================================================================

def compute_rig_points(spec):
    """
    Compute exact 3D joint landmarks for a realistic classical Roman figure.
    Origin (0, 0, 0) at floor between feet; character faces -Y (glTF +Z);
    LEFT = +X, RIGHT = -X.
    """
    H = spec["body_height"]
    s = H / 1.76
    w = spec["broadness"] * s

    # Vertical heights
    z_sole     = 0.000
    z_ankle    = 0.085 * s
    z_knee     = 0.495 * s
    z_hip_sock = 0.915 * s
    z_hips     = 0.935 * s
    z_spine    = 1.045 * s
    z_chest    = 1.225 * s
    z_shoulder = 1.408 * s
    z_neck     = 1.445 * s
    z_head     = 1.545 * s
    z_head_top = 1.745 * s  # Hair reaches ~H

    # Arm chain in clean A-pose (~30 deg from vertical)
    sh_x = 0.198 * w
    sh_y = 0.010 * s
    el_x = sh_x + 0.142 * s
    el_y = 0.024 * s
    el_z = z_shoulder - 0.252 * s
    wr_x = el_x + 0.095 * s
    wr_y = -0.014 * s
    wr_z = el_z - 0.238 * s
    ha_x = wr_x + 0.048 * s
    ha_y = -0.026 * s
    ha_z = wr_z - 0.160 * s

    # Leg chain (slight athletic stance, knee slightly forward)
    hip_x = 0.096 * w
    knee_x = 0.095 * w
    ank_x = 0.095 * w

    pts = {
        "H": H, "s": s, "w": w,
        "waist_scale": spec["waist_scale"],
        "chest_scale": spec["chest_scale"],
        "root":      Vector((0.0, 0.0, z_sole)),
        "root_tail": Vector((0.0, 0.0, 0.16 * s)),
        "hips":      Vector((0.0, 0.0, z_hips)),
        "spine":     Vector((0.0, 0.0, z_spine)),
        "chest":     Vector((0.0, 0.0, z_chest)),
        "neck":      Vector((0.0, 0.004 * s, z_neck)),
        "head":      Vector((0.0, 0.000, z_head)),
        "head_top":  Vector((0.0, 0.000, z_head_top)),

        "clavL":     Vector((+0.055 * w, -0.012 * s, z_shoulder + 0.008 * s)),
        "shoulderL": Vector((+sh_x, sh_y, z_shoulder)),
        "elbowL":    Vector((+el_x, el_y, el_z)),
        "wristL":    Vector((+wr_x, wr_y, wr_z)),
        "handL":     Vector((+ha_x, ha_y, ha_z)),

        "clavR":     Vector((-0.055 * w, -0.012 * s, z_shoulder + 0.008 * s)),
        "shoulderR": Vector((-sh_x, sh_y, z_shoulder)),
        "elbowR":    Vector((-el_x, el_y, el_z)),
        "wristR":    Vector((-wr_x, wr_y, wr_z)),
        "handR":     Vector((-ha_x, ha_y, ha_z)),

        "hipL":      Vector((+hip_x, 0.005 * s, z_hip_sock)),
        "kneeL":     Vector((+knee_x, -0.012 * s, z_knee)),
        "ankleL":    Vector((+ank_x, 0.010 * s, z_ankle)),
        "footL":     Vector((+ank_x, -0.150 * s, 0.028 * s)),

        "hipR":      Vector((-hip_x, 0.005 * s, z_hip_sock)),
        "kneeR":     Vector((-knee_x, -0.012 * s, z_knee)),
        "ankleR":    Vector((-ank_x, 0.010 * s, z_ankle)),
        "footR":     Vector((-ank_x, -0.150 * s, 0.028 * s)),
    }
    return pts


def build_armature(pts):
    """Build the clean 20-bone humanoid armature with consistent rolls."""
    arm_data = bpy.data.armatures.new("ArmatureData")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent_name=None, connect=False, roll_vec=Vector((0, -1, 0))):
        b = eb.new(name)
        b.head = head.copy()
        b.tail = tail.copy()
        if parent_name:
            b.parent = eb[parent_name]
            b.use_connect = connect
        b.align_roll(roll_vec)
        return b

    # Spine chain (local +Z toward forward -Y => local +X = world +X)
    add_bone("Root",  pts["root"],  pts["root_tail"], None,    False, Vector((0, -1, 0)))
    add_bone("Hips",  pts["hips"],  pts["spine"],     "Root",  False, Vector((0, -1, 0)))
    add_bone("Spine", pts["spine"], pts["chest"],     "Hips",  True,  Vector((0, -1, 0)))
    add_bone("Chest", pts["chest"], pts["neck"],      "Spine", True,  Vector((0, -1, 0)))
    add_bone("Neck",  pts["neck"],  pts["head"],      "Chest", True,  Vector((0, -1, 0)))
    add_bone("Head",  pts["head"],  pts["head_top"],  "Neck",  True,  Vector((0, -1, 0)))

    # Arms
    add_bone("ShoulderL", pts["clavL"],     pts["shoulderL"], "Chest",     False, Vector((0, -1, 0)))
    add_bone("UpperArmL", pts["shoulderL"], pts["elbowL"],    "ShoulderL", True,  Vector((0, 1, 0)))
    add_bone("ForearmL",  pts["elbowL"],    pts["wristL"],    "UpperArmL", True,  Vector((0, 1, 0)))
    add_bone("HandL",     pts["wristL"],    pts["handL"],     "ForearmL",  True,  Vector((0, 1, 0)))

    add_bone("ShoulderR", pts["clavR"],     pts["shoulderR"], "Chest",     False, Vector((0, -1, 0)))
    add_bone("UpperArmR", pts["shoulderR"], pts["elbowR"],    "ShoulderR", True,  Vector((0, 1, 0)))
    add_bone("ForearmR",  pts["elbowR"],    pts["wristR"],    "UpperArmR", True,  Vector((0, 1, 0)))
    add_bone("HandR",     pts["wristR"],    pts["handR"],     "ForearmR",  True,  Vector((0, 1, 0)))

    # Legs (local +Z toward back +Y => local +X = world +X)
    add_bone("ThighL", pts["hipL"],   pts["kneeL"],  "Hips",   False, Vector((0, 1, 0)))
    add_bone("ShinL",  pts["kneeL"],  pts["ankleL"], "ThighL", True,  Vector((0, 1, 0)))
    add_bone("FootL",  pts["ankleL"], pts["footL"],  "ShinL",  True,  Vector((0, 0, 1)))

    add_bone("ThighR", pts["hipR"],   pts["kneeR"],  "Hips",   False, Vector((0, 1, 0)))
    add_bone("ShinR",  pts["kneeR"],  pts["ankleR"], "ThighR", True,  Vector((0, 1, 0)))
    add_bone("FootR",  pts["ankleR"], pts["footR"],  "ShinR",  True,  Vector((0, 0, 1)))

    bpy.ops.object.mode_set(mode="OBJECT")

    # Set quaternion mode on all pose bones
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"

    # Extract rest matrices for animation & skinning helpers
    rest_info = {}
    for b in arm_data.bones:
        rest_info[b.name] = {
            "head": b.head_local.copy(),
            "tail": b.tail_local.copy(),
            "mat3": b.matrix_local.to_3x3().copy(),
            "mat4": b.matrix_local.copy(),
            "parent": b.parent.name if b.parent else None,
        }
    return arm_obj, rest_info


# =============================================================================
# BMESH SCULPTING PRIMITIVES & LOFT UTILITIES
# =============================================================================

def finalize_mesh_obj(name, bm, material, subdiv=0, auto_uv=False):
    """Convert bmesh into a smooth-shaded Mesh Object with valid UVs and normals."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.verify()
    # Ensure UV exists on every face
    for f in bm.faces:
        f.smooth = True
        if auto_uv:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for loop in f.loops:
                co = loop.vert.co
                if az >= ax and az >= ay:
                    loop[uv_layer].uv = (co.x * 2.0 + 0.5, co.y * 2.0 + 0.5)
                elif ay >= ax:
                    loop[uv_layer].uv = (co.x * 2.0 + 0.5, co.z * 2.0)
                else:
                    loop[uv_layer].uv = (co.y * 2.0 + 0.5, co.z * 2.0)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)

    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)

    if subdiv > 0 and name in ("Body_Head", "Body_Ears"):
        mod = obj.modifiers.new("Subsurf", "SUBSURF")
        mod.levels = subdiv
        mod.render_levels = subdiv
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.select_set(False)
        for p in obj.data.polygons:
            p.use_smooth = True

    return obj


def add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True,
                   uv_u_scale=1.0, uv_v_scale=1.0, close_u=True):
    """
    Loft a list of rings (each ring = list of Vector of equal length N) into bm
    with continuous cylindrical UVs and smooth shading.
    """
    uv_layer = bm.loops.layers.uv.verify()
    n_rings = len(rings)
    n_seg = len(rings[0])
    v_rows = []
    for r in rings:
        v_rows.append([bm.verts.new(p) for p in r])

    # Compute cumulative arc length for clean v UVs
    v_coords = [0.0]
    for i in range(1, n_rings):
        c0 = sum(rings[i - 1], Vector((0, 0, 0))) / n_seg
        c1 = sum(rings[i], Vector((0, 0, 0))) / n_seg
        v_coords.append(v_coords[-1] + (c1 - c0).length * uv_v_scale)

    max_j = n_seg if close_u else n_seg - 1
    for i in range(n_rings - 1):
        v0, v1 = v_coords[i], v_coords[i + 1]
        for j in range(max_j):
            jn = (j + 1) % n_seg
            a = v_rows[i][j]
            b = v_rows[i][jn]
            c = v_rows[i + 1][jn]
            d = v_rows[i + 1][j]
            try:
                f = bm.faces.new((a, b, c, d))
                f.material_index = mat_index
                f.smooth = True
                u0 = (j / n_seg) * uv_u_scale
                u1 = ((j + 1) / n_seg) * uv_u_scale
                uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv
            except ValueError:
                pass

    if cap_start and close_u:
        center = sum(rings[0], Vector((0, 0, 0))) / n_seg
        vc = bm.verts.new(center)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            try:
                f = bm.faces.new((v_rows[0][jn], v_rows[0][j], vc))
                f.material_index = mat_index
                f.smooth = True
                for loop in f.loops:
                    loop[uv_layer].uv = (0.5, 0.0)
            except ValueError:
                pass

    if cap_end and close_u:
        center = sum(rings[-1], Vector((0, 0, 0))) / n_seg
        vc = bm.verts.new(center)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            try:
                f = bm.faces.new((v_rows[-1][j], v_rows[-1][jn], vc))
                f.material_index = mat_index
                f.smooth = True
                for loop in f.loops:
                    loop[uv_layer].uv = (0.5, 1.0)
            except ValueError:
                pass

    return v_rows


def add_thick_cloth_shell(bm, outer_rings, thickness=0.009, mat_index=0,
                          uv_u_scale=1.0, uv_v_scale=2.0, close_u=True):
    """
    Build a double-sided thickened garment shell from outer_rings so edges and hems
    look like solid woven cloth rather than paper-thin planes.
    """
    inner_rings = []
    for ring in outer_rings:
        c = sum(ring, Vector((0, 0, 0))) / len(ring)
        inner = []
        for p in ring:
            d = Vector((p.x - c.x, p.y - c.y, 0.0))
            if d.length > 1e-5:
                d.normalize()
            inner.append(p - d * thickness)
        inner_rings.append(inner)

    v_out = add_loft_rings(bm, outer_rings, mat_index=mat_index,
                           cap_start=False, cap_end=False,
                           uv_u_scale=uv_u_scale, uv_v_scale=uv_v_scale, close_u=close_u)
    # Reverse ring order for inward-facing inner shell
    v_in_rev = add_loft_rings(bm, list(reversed(inner_rings)), mat_index=mat_index,
                              cap_start=False, cap_end=False,
                              uv_u_scale=uv_u_scale, uv_v_scale=uv_v_scale, close_u=close_u)
    v_in = list(reversed(v_in_rev))

    uv_layer = bm.loops.layers.uv.verify()
    n_seg = len(outer_rings[0])
    max_j = n_seg if close_u else n_seg - 1

    # Stitch bottom and top rims
    for end_idx, flip in [(0, True), (-1, False)]:
        for j in range(max_j):
            jn = (j + 1) % n_seg
            quad = (
                (v_out[end_idx][j], v_in[end_idx][j], v_in[end_idx][jn], v_out[end_idx][jn])
                if flip else
                (v_out[end_idx][j], v_out[end_idx][jn], v_in[end_idx][jn], v_in[end_idx][j])
            )
            try:
                f = bm.faces.new(quad)
                f.material_index = mat_index
                f.smooth = True
                for loop in f.loops:
                    loop[uv_layer].uv = (j / n_seg, 0.0 if end_idx == 0 else 1.0)
            except ValueError:
                pass

    # If open cloth (e.g. apron), stitch side seams
    if not close_u:
        for i in range(len(outer_rings) - 1):
            for side_j, flip in [(0, False), (n_seg - 1, True)]:
                quad = (
                    (v_out[i][side_j], v_in[i][side_j], v_in[i + 1][side_j], v_out[i + 1][side_j])
                    if flip else
                    (v_out[i][side_j], v_out[i + 1][side_j], v_in[i + 1][side_j], v_in[i][side_j])
                )
                try:
                    f = bm.faces.new(quad)
                    f.material_index = mat_index
                    f.smooth = True
                    for loop in f.loops:
                        loop[uv_layer].uv = (0.0, i / max(1, len(outer_rings) - 1))
                except ValueError:
                    pass


def tube_along_points(bm, center_pts, radii_x, radii_y, n_seg=16, mat_index=0,
                      cap_start=True, cap_end=True, uv_v_scale=2.0,
                      ref_up=Vector((0, -1, 0))):
    """Loft an elliptical tube smoothly along a 3D polyline."""
    rings = []
    n_pts = len(center_pts)
    for i, p in enumerate(center_pts):
        if i == 0:
            t = (center_pts[1] - center_pts[0]).normalized()
        elif i == n_pts - 1:
            t = (center_pts[-1] - center_pts[-2]).normalized()
        else:
            t = (center_pts[i + 1] - center_pts[i - 1]).normalized()
        up = ref_up
        if abs(t.dot(up)) > 0.95:
            up = Vector((1, 0, 0))
        bx = t.cross(up).normalized()
        by = bx.cross(t).normalized()
        rx = radii_x[i]
        ry = radii_y[i]
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            ring.append(p + bx * (rx * math.cos(a)) + by * (ry * math.sin(a)))
        rings.append(ring)
    return add_loft_rings(bm, rings, mat_index=mat_index,
                          cap_start=cap_start, cap_end=cap_end, uv_v_scale=uv_v_scale)


# =============================================================================
# ANATOMICAL BODY SCULPTING
# =============================================================================

def torso_surface_pt(z, a, pts):
    """
    Exact anatomical torso/neck cross-section point at world height `z` and angle `a`
    (a = 0 is +X LEFT, -pi/2 is -Y FRONT, +pi/2 is +Y BACK).
    Shared by both build_torso_and_neck AND all Roman garment builders so garments
    always clear the underlying body with zero clipping!
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    cs = pts["chest_scale"]
    z_bot = 0.805 * s
    z_top = 1.565 * s
    t = clamp((z - z_bot) / (z_top - z_bot), 0.0, 1.0)

    profile = [
        (0.00, 0.105, 0.080, 0.095,  0.008),  # Pelvic floor / groin
        (0.08, 0.156, 0.104, 0.125,  0.012),  # Lower glutes
        (0.16, 0.165, 0.110, 0.128,  0.010),  # Full hip / glute peak
        (0.24, 0.154, 0.108, 0.114,  0.004),  # Iliac crest
        (0.34, 0.138 * ws, 0.103 * ws, 0.100,  0.002),  # Waist / navel
        (0.46, 0.146 * ws, 0.110 * ws, 0.106,  0.003),  # Lower ribs
        (0.58, 0.164 * cs, 0.120 * cs, 0.116,  0.002),  # Mid ribcage / lower pec
        (0.70, 0.182 * cs, 0.124 * cs, 0.118,  0.002),  # Full chest / pectorals
        (0.78, 0.194, 0.108 * cs, 0.110,  0.005),  # Upper chest / clavicle
        (0.83, 0.162, 0.088, 0.094,  0.006),  # Smooth muscular trapezius slope
        (0.89, 0.068, 0.060, 0.066,  0.005),  # Neck base
        (0.95, 0.056, 0.055, 0.060,  0.003),  # Mid neck
        (1.00, 0.054, 0.053, 0.058,  0.000),  # Upper neck inside skull
    ]

    rx_b, ry_f, ry_b, yc = profile[-1][1:]
    for i in range(len(profile) - 1):
        t0, t1 = profile[i][0], profile[i + 1][0]
        if t0 <= t <= t1:
            u = (t - t0) / max(1e-6, (t1 - t0))
            u = u * u * (3.0 - 2.0 * u)
            rx_b = lerp(profile[i][1], profile[i + 1][1], u)
            ry_f = lerp(profile[i][2], profile[i + 1][2], u)
            ry_b = lerp(profile[i][3], profile[i + 1][3], u)
            yc   = lerp(profile[i][4], profile[i + 1][4], u)
            break

    rx = rx_b * w
    ry_f *= s
    ry_b *= s
    yc *= s

    ca = math.cos(a)
    sa = math.sin(a)
    ry = ry_f if sa < 0 else ry_b
    x = rx * ca
    y = yc + ry * sa

    if sa < 0:
        pec_z = gauss(t, 0.69, 0.075)
        pec_lobe = gauss(abs(ca), 0.48, 0.28)
        sternum_dip = gauss(ca, 0.0, 0.14)
        y -= pec_z * (0.014 * pec_lobe - 0.007 * sternum_dip) * s * cs

        ab_z = gauss(t, 0.40, 0.10)
        ab_bulge = gauss(abs(ca), 0.25, 0.24)
        y -= ab_z * 0.005 * ab_bulge * s

        clav_z = gauss(t, 0.800, 0.025)
        y -= clav_z * 0.005 * gauss(abs(ca), 0.42, 0.30) * s
    else:
        spine_cleft = gauss(ca, 0.0, 0.13) * smoothstep(0.08, 0.20, t) * (1.0 - smoothstep(0.80, 0.89, t))
        y -= 0.011 * spine_cleft * s
        glute_z = gauss(t, 0.15, 0.075)
        glute_lobe = gauss(abs(ca), 0.45, 0.28)
        y += glute_z * 0.013 * glute_lobe * s
        scap_z = gauss(t, 0.72, 0.08)
        scap_lobe = gauss(abs(ca), 0.48, 0.25)
        y += scap_z * 0.007 * scap_lobe * s

    return Vector((x, y, z))


def torso_clearance_pt(z, a, pts, min_clear=0.016, target_rx=0.0, target_ry=0.0, yc_override=None):
    """
    Compute a garment vertex at `(z, a)` guaranteed to sit at least `min_clear` meters
    radially outside `torso_surface_pt(z, a, pts)` (and smoothly follows `target_rx/ry`
    when flaring below the hips!).
    """
    s = pts["s"]
    ca, sa = math.cos(a), math.sin(a)
    yc = (0.005 * s) if yc_override is None else yc_override
    # Proposed garment ellipse point
    gx = target_rx * ca
    gy = yc + target_ry * sa

    if z >= 0.79 * s:
        bp = torso_surface_pt(z, a, pts)
        # Radial vector from torso axis (0, yc)
        bd = Vector((bp.x, bp.y - yc))
        gd = Vector((gx, gy - yc))
        br = bd.length
        gr = gd.length
        req_r = br + min_clear * s
        if gr < req_r:
            if br > 1e-5:
                scale = req_r / br
                gx = bd.x * scale
                gy = yc + bd.y * scale
            else:
                gx = req_r * ca
                gy = yc + req_r * sa
    return Vector((gx, gy, z))


def build_torso_and_neck(spec, pts, mats):
    """
    Sculpted continuous pelvis -> waist -> ribcage/pectorals -> shoulders/trapezius -> neck.
    """
    s = pts["s"]
    z_bot = 0.805 * s
    z_top = 1.565 * s
    n_z = 32
    n_seg = 30

    bm = bmesh.new()
    rings = []
    for iz in range(n_z):
        t = iz / (n_z - 1)
        z = lerp(z_bot, z_top, t)
        ring = [torso_surface_pt(z, 2.0 * math.pi * j / n_seg, pts) for j in range(n_seg)]
        rings.append(ring)

    add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True, uv_v_scale=1.5)
    return finalize_mesh_obj("Body_Torso", bm, mats["skin"], subdiv=0)


def build_head_and_face(spec, pts, mats):
    """
    Sculpted classical Roman head with realistic cranial vault, brow ridge, eye sockets,
    aquiline Roman nose, cheekbones, sculpted jawline & chin, expressive eyes with sclera,
    rich dark iris, pupil & sculpted upper/lower eyelids, natural sculpted lips, ears, and brows.
    """
    s = pts["s"]
    jw = spec["jaw_width"]
    hc = Vector((0.0, -0.008 * s, 1.635 * s))

    bm = bmesh.new()
    n_lat = 26
    n_lon = 32
    rings = []

    rx_base = 0.078 * s
    ry_base = 0.096 * s
    rz_base = 0.112 * s

    for il in range(1, n_lat):
        phi = -0.5 * math.pi + math.pi * (il / n_lat)
        cp = math.cos(phi)
        sp = math.sin(phi)

        ring = []
        for j in range(n_lon):
            theta = 2.0 * math.pi * j / n_lon
            ct = math.cos(theta)
            st = math.sin(theta)

            x = rx_base * cp * ct
            y = ry_base * cp * st
            z = rz_base * sp

            if sp > 0.0:
                x *= 1.0 + 0.08 * sp
                if st > 0.0:
                    y *= 1.0 + 0.10 * sp

            if sp < 0.05:
                jaw_t = clamp((-sp + 0.05) / 0.95, 0.0, 1.0)
                x *= lerp(1.0, 0.62 * jw, jaw_t ** 1.15)
                jaw_corner = gauss(abs(ct), 0.72, 0.22) * gauss(sp, -0.45, 0.18)
                x += math.copysign(0.008 * jw * s * jaw_corner, ct)
                if st > 0.15:
                    z += 0.016 * s * jaw_t * smoothstep(0.15, 0.6, st)

            # FRONTAL FACIAL FEATURES (st < 0 => facing -Y)
            if st < -0.15:
                fx = ct
                fwd = clamp(-st, 0.0, 1.0)

                y += 0.007 * s * (fwd ** 2) * gauss(sp, -0.05, 0.45)

                # 1. Prominent classical brow ridge
                brow = gauss(sp, 0.22, 0.072) * gauss(fx, 0.0, 0.48)
                y -= 0.013 * s * brow

                # 2. Deep-set orbital eye sockets
                eye_l = gauss(fx, +0.32, 0.13) * gauss(sp, 0.07, 0.085)
                eye_r = gauss(fx, -0.32, 0.13) * gauss(sp, 0.07, 0.085)
                y += 0.016 * s * (eye_l + eye_r)

                # 3. Sculpted aquiline Roman nose (crisp bridge, proud tip, subtle nostrils)
                nose_w = lerp(0.072, 0.112, smoothstep(0.16, -0.17, sp))
                nose_bridge = gauss(fx, 0.0, nose_w) * smoothstep(0.24, 0.08, sp) * smoothstep(-0.24, -0.14, sp)
                aquiline = 1.0 + 0.42 * gauss(sp, 0.00, 0.08) + 0.68 * gauss(sp, -0.14, 0.06)
                y -= 0.025 * s * nose_bridge * aquiline
                alae = (gauss(fx, 0.125, 0.052) + gauss(fx, -0.125, 0.052)) * gauss(sp, -0.165, 0.042)
                y -= 0.0085 * s * alae

                # 4. Sculpted cheekbones
                cheek = (gauss(fx, 0.50, 0.16) + gauss(fx, -0.50, 0.16)) * gauss(sp, -0.06, 0.11)
                y -= 0.009 * s * cheek
                x += math.copysign(0.004 * s * cheek, fx)

                # 5. Mouth foundation contour
                mouth_x = gauss(fx, 0.0, 0.21)
                up_lip = gauss(sp, -0.30, 0.036) * mouth_x
                seam = gauss(sp, -0.355, 0.022) * mouth_x
                lo_lip = gauss(sp, -0.405, 0.038) * mouth_x
                y -= (0.0085 * up_lip - 0.0065 * seam + 0.0075 * lo_lip) * s

                # 6. Strong Roman chin
                chin = gauss(sp, -0.58, 0.11) * gauss(fx, 0.0, 0.25)
                y -= 0.014 * s * chin
                z -= 0.006 * s * chin

            ring.append(hc + Vector((x, y, z)))
        rings.append(ring)

    add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True, uv_v_scale=1.0)
    head_obj = finalize_mesh_obj("Body_Head", bm, mats["skin"], subdiv=1)
    parts = [(head_obj, "head")]

    # Sculpted Natural Lips (subtle warm terracotta lip mesh seated cleanly on mouth contour)
    bm_lip = bmesh.new()
    for lip_z, lip_y, lip_r in [(-0.0345, -0.0895, 0.0036), (-0.0410, -0.0882, 0.0038)]:
        l_pts = [
            hc + Vector((-0.021 * s, (lip_y + 0.007) * s, (lip_z - 0.001) * s)),
            hc + Vector((-0.010 * s, lip_y * s, (lip_z + 0.0015) * s)),
            hc + Vector((0.0,        (lip_y - 0.002) * s, lip_z * s)),
            hc + Vector((+0.010 * s, lip_y * s, (lip_z + 0.0015) * s)),
            hc + Vector((+0.021 * s, (lip_y + 0.007) * s, (lip_z - 0.001) * s)),
        ]
        lr = [lip_r * 0.45 * s, lip_r * 0.95 * s, lip_r * 1.05 * s, lip_r * 0.95 * s, lip_r * 0.45 * s]
        tube_along_points(bm_lip, l_pts, lr, [r * 0.8 for r in lr], n_seg=8, ref_up=Vector((0, 0, 1)))
    parts.append((finalize_mesh_obj("Body_Lips", bm_lip, mats["lips"], auto_uv=True), "head"))

    # Sculpted Ears (Left +X and Right -X)
    bm_ears = bmesh.new()
    for side in (+1, -1):
        ear_rings = []
        n_er, n_es = 8, 10
        for ie in range(n_er):
            u = ie / (n_er - 1)
            ear_ring = []
            for j in range(n_es):
                a = 2.0 * math.pi * j / n_es
                ez = 0.028 * s * math.sin(a) * lerp(0.75, 1.0, u)
                ey = 0.016 * s * math.cos(a) * lerp(0.75, 1.0, u) + 0.006 * s * u
                ex = side * (0.074 * s + 0.013 * s * math.sin(u * math.pi * 0.85))
                if u > 0.45 and math.cos(a) < 0.2:
                    ex -= side * 0.004 * s * (u - 0.45)
                ear_ring.append(hc + Vector((ex, ey + 0.006 * s, ez - 0.003 * s)))
            ear_rings.append(ear_ring)
        add_loft_rings(bm_ears, ear_rings, mat_index=0, cap_start=False, cap_end=True)
    parts.append((finalize_mesh_obj("Body_Ears", bm_ears, mats["skin"], subdiv=1), "head"))

    # Soulful Deep-Set Eyes (Recessed Sclera + Large Dark Iris + Pupil + Upper/Lower Eyelids!)
    bm_scl = bmesh.new()
    bm_iri = bmesh.new()
    bm_pup = bmesh.new()
    bm_lid = bmesh.new()
    for side in (+1, -1):
        eye_pos = hc + Vector((side * 0.0265 * s, -0.0755 * s, 0.0085 * s))
        bmesh.ops.create_uvsphere(
            bm_scl, u_segments=12, v_segments=8, radius=0.0110 * s,
            matrix=Matrix.Translation(eye_pos),
        )
        iris_pos = eye_pos + Vector((0.0, -0.0082 * s, 0.0))
        bmesh.ops.create_uvsphere(
            bm_iri, u_segments=12, v_segments=8, radius=0.0068 * s,
            matrix=Matrix.Translation(iris_pos) @ Matrix.Scale(0.42, 4, (0, 1, 0)),
        )
        pup_pos = eye_pos + Vector((0.0, -0.0102 * s, 0.0))
        bmesh.ops.create_uvsphere(
            bm_pup, u_segments=10, v_segments=6, radius=0.0035 * s,
            matrix=Matrix.Translation(pup_pos) @ Matrix.Scale(0.32, 4, (0, 1, 0)),
        )
        # Upper eyelid hood & lower lid rim framing the eye naturally (eliminates "wide-eyed" stare!)
        up_pts = [
            eye_pos + Vector((side * -0.0125 * s, -0.005 * s, +0.0010 * s)),
            eye_pos + Vector((side * -0.0055 * s, -0.0115 * s, +0.0068 * s)),
            eye_pos + Vector((side * +0.0015 * s, -0.0122 * s, +0.0074 * s)),
            eye_pos + Vector((side * +0.0085 * s, -0.0105 * s, +0.0055 * s)),
            eye_pos + Vector((side * +0.0135 * s, -0.004 * s, +0.0005 * s)),
        ]
        tube_along_points(bm_lid, up_pts,
                          [0.0022 * s, 0.0038 * s, 0.0042 * s, 0.0036 * s, 0.0020 * s],
                          [0.0020 * s, 0.0032 * s, 0.0035 * s, 0.0030 * s, 0.0018 * s],
                          n_seg=8, ref_up=Vector((0, 0, 1)))
        lo_pts = [
            eye_pos + Vector((side * -0.0115 * s, -0.005 * s, -0.0010 * s)),
            eye_pos + Vector((side * 0.0,         -0.0105 * s, -0.0062 * s)),
            eye_pos + Vector((side * +0.0125 * s, -0.004 * s, -0.0010 * s)),
        ]
        tube_along_points(bm_lid, lo_pts,
                          [0.0018 * s, 0.0028 * s, 0.0018 * s],
                          [0.0016 * s, 0.0024 * s, 0.0016 * s],
                          n_seg=6, ref_up=Vector((0, 0, 1)))

    parts.append((finalize_mesh_obj("Body_EyesSclera", bm_scl, mats["eye_white"], auto_uv=True), "head"))
    parts.append((finalize_mesh_obj("Body_EyesIris", bm_iri, mats["eye_iris"], auto_uv=True), "head"))
    parts.append((finalize_mesh_obj("Body_EyesPupil", bm_pup, mats["eye_pupil"], auto_uv=True), "head"))
    parts.append((finalize_mesh_obj("Body_Eyelids", bm_lid, mats["skin"], auto_uv=True), "head"))

    # Sculpted Eyebrows
    bm_brow = bmesh.new()
    for side in (+1, -1):
        brow_pts = [
            hc + Vector((side * 0.011 * s, -0.090 * s, 0.023 * s)),
            hc + Vector((side * 0.027 * s, -0.091 * s, 0.027 * s)),
            hc + Vector((side * 0.043 * s, -0.083 * s, 0.024 * s)),
            hc + Vector((side * 0.051 * s, -0.074 * s, 0.019 * s)),
        ]
        rx = [0.0030 * s, 0.0043 * s, 0.0036 * s, 0.0020 * s]
        ry = [0.0024 * s, 0.0034 * s, 0.0030 * s, 0.0018 * s]
        tube_along_points(bm_brow, brow_pts, rx, ry, n_seg=8, ref_up=Vector((0, 0, 1)))
    parts.append((finalize_mesh_obj("Body_Eyebrows", bm_brow, mats["hair"], auto_uv=True), "head"))

    return parts


def build_hair_and_beard(spec, pts, mats):
    """Build character-specific tailored classical Roman hair & sculpted beards."""
    s = pts["s"]
    hc = Vector((0.0, -0.008 * s, 1.635 * s))
    style = spec["hair_style"]
    beard = spec["beard_style"]
    parts = []

    bm = bmesh.new()
    n_lat = 18
    n_lon = 30

    thickness = {
        "caesar_curls":   0.0115 * s,
        "curly_full":     0.0155 * s,
        "senator_caesar": 0.0095 * s,
        "gaius_waves":    0.0135 * s,
        "servus_cropped": 0.0070 * s,
        "guard_short":    0.0065 * s,
    }.get(style, 0.011 * s)

    curl_amp = {
        "caesar_curls":   0.0038 * s,
        "curly_full":     0.0052 * s,
        "senator_caesar": 0.0025 * s,
        "gaius_waves":    0.0042 * s,
        "servus_cropped": 0.0018 * s,
        "guard_short":    0.0014 * s,
    }.get(style, 0.0030 * s)

    rings = []
    for il in range(n_lat):
        u = il / (n_lat - 1)
        ring = []
        for j in range(n_lon):
            theta = 2.0 * math.pi * j / n_lon
            ct = math.cos(theta)
            st = math.sin(theta)

            # Tailored hairline: frames forehead cleanly, arches ABOVE ears, tapers down at nape!
            if st < -0.10:
                # Forehead hairline
                fringe_dip = -0.03 if style in ("caesar_curls", "senator_caesar") else 0.0
                phi_min = lerp(0.36 + fringe_dip, 0.24, abs(ct))
                if style == "senator_caesar":
                    phi_min += 0.10 * gauss(abs(ct), 0.58, 0.24)
            elif st < 0.28:
                # Arch neatly above the ears so sculpted ears are clearly visible!
                phi_min = lerp(0.24, 0.16, (st + 0.10) / 0.38)
            else:
                # Sweep cleanly down behind ears to nape of neck
                nape_t = clamp((st - 0.28) / 0.72, 0.0, 1.0)
                phi_min = lerp(0.16, -0.34, nape_t ** 0.85)

            phi = lerp(phi_min, 0.48 * math.pi, u)
            cp = math.cos(phi)
            sp = math.sin(phi)

            lock_wave = (
                math.sin(theta * 11.0 + u * 4.2) * 0.55
                + math.cos(theta * 17.0 - u * 5.8) * 0.45
            )
            # Taper hair thickness smoothly flush into scalp at hairline edge (eliminates "bowl helmet" rim!)
            edge_taper = smoothstep(0.0, 0.28, u)
            rad_add = thickness * (0.18 + 0.82 * edge_taper) + curl_amp * lock_wave * edge_taper

            x = (0.0785 * s * (1.0 + 0.08 * max(0.0, sp)) + rad_add) * cp * ct
            y = (0.0965 * s * (1.0 + 0.10 * max(0.0, sp) * max(0.0, st)) + rad_add) * cp * st
            z = (0.1125 * s + rad_add * 0.85) * sp

            ring.append(hc + Vector((x, y, z)))
        rings.append(ring)

    add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True, uv_v_scale=1.5)

    # Soft swept Roman Caesar forehead wave locks (hugging brow smoothly, not boxy pegs!)
    if style in ("caesar_curls", "curly_full", "senator_caesar", "gaius_waves"):
        n_locks = 7
        for k in range(n_locks):
            frac = (k / (n_locks - 1)) * 2.0 - 1.0
            ang = -0.5 * math.pi + frac * 0.62
            ca, sa = math.cos(ang), math.sin(ang)
            sweep = 0.010 * s  # Diagonal Roman Caesar comb sweep!
            pts_lock = [
                hc + Vector((0.077 * s * ca, 0.093 * s * sa, 0.068 * s)),
                hc + Vector((0.079 * s * ca + sweep * 0.5, 0.096 * s * sa, 0.056 * s)),
                hc + Vector((0.078 * s * ca + sweep, 0.095 * s * sa, 0.044 * s)),
            ]
            rb = (0.0082 if style == "curly_full" else 0.0065) * s
            tube_along_points(bm, pts_lock, [rb * 0.8, rb, rb * 0.35],
                              [rb * 0.45, rb * 0.55, rb * 0.22],
                              n_seg=7, ref_up=Vector((0, 0, 1)))

    parts.append((finalize_mesh_obj("Body_Hair", bm, mats["hair"], subdiv=0), "head"))

    # Sculpted Beard & Moustache (Merchant: short trimmed; Gaius: full wise architect beard)
    if beard in ("short_trimmed", "full_architect"):
        bm_b = bmesh.new()
        full = (beard == "full_architect")
        n_br, n_bs = 10, 18
        b_rings = []
        for ib in range(n_br):
            v = ib / (n_br - 1)
            ring = []
            for j in range(n_bs):
                u_ang = j / (n_bs - 1)
                theta = lerp(-0.08 * math.pi, -0.92 * math.pi, u_ang)
                ct, st = math.cos(theta), math.sin(theta)
                center_w = clamp(-st, 0.0, 1.0)

                if full:
                    z_top = lerp(-0.006, -0.036, center_w) * s
                    z_bot = lerp(-0.055, -0.144, center_w ** 0.85) * s
                    thick = (0.013 + 0.013 * center_w) * s * math.sin(v * math.pi * 0.85 + 0.15)
                else:
                    z_top = lerp(-0.012, -0.042, center_w) * s
                    z_bot = lerp(-0.050, -0.116, center_w ** 0.9) * s
                    thick = (0.008 + 0.006 * center_w) * s * math.sin(v * math.pi * 0.85 + 0.15)

                z = lerp(z_top, z_bot, v)
                jaw_r_x = lerp(0.072, 0.042 if not full else 0.048, v) * s
                jaw_r_y = lerp(0.086, 0.074 if not full else 0.088, v) * s
                groove = (0.0030 if full else 0.0016) * s * math.sin(u_ang * 14.0 * math.pi + v * 2.0)

                x = (jaw_r_x + thick + groove) * ct
                y = (jaw_r_y + thick + groove) * st - (0.008 * v * center_w * s if full else 0.0)
                ring.append(hc + Vector((x, y, z)))
            b_rings.append(ring)

        add_thick_cloth_shell(bm_b, b_rings, thickness=0.011 * s, close_u=False)

        for side in (+1, -1):
            m_pts = [
                hc + Vector((side * 0.004 * s, -0.094 * s, -0.029 * s)),
                hc + Vector((side * 0.019 * s, -0.093 * s, -0.033 * s)),
                hc + Vector((side * 0.035 * s, -0.083 * s, -0.042 * s)),
                hc + Vector((side * 0.044 * s, -0.073 * s, -0.051 * s)),
            ]
            mr = 0.0082 * s if full else 0.0056 * s
            tube_along_points(bm_b, m_pts, [mr * 0.8, mr, mr * 0.9, mr * 0.5],
                              [mr * 0.7, mr * 0.85, mr * 0.75, mr * 0.45],
                              n_seg=8, ref_up=Vector((0, 0, 1)))

        parts.append((finalize_mesh_obj("Body_Beard", bm_b, mats["hair"], subdiv=0), "head"))

    return parts


def build_arms_and_hands(spec, pts, mats):
    """
    Sculpted muscular left & right arms with smooth Bezier deltoid shoulder curve
    (eliminating angular shoulder corners!), biceps/triceps, brachioradialis forearm,
    seamless wrist overlap, and sculpted palm + thumb + 4 fingers.
    """
    s = pts["s"]
    cs = pts["chest_scale"]
    is_guard = (spec["costume"] == "guard_lorica")
    parts = []

    for side_name, side in [("L", +1), ("R", -1)]:
        sh = pts[f"shoulder{side_name}"]
        el = pts[f"elbow{side_name}"]
        wr = pts[f"wrist{side_name}"]
        ha = pts[f"hand{side_name}"]

        bm = bmesh.new()
        # Smooth quadratic Bezier curve from inside upper chest -> anatomical deltoid -> upper arm
        p_in = sh + Vector((-side * 0.062 * s, 0.0, -0.012 * s))
        p_ctrl = sh + Vector((-side * 0.004 * s, 0.0, -0.006 * s))
        p_mid_ua = sh.lerp(el, 0.28)

        centers = []
        r_lat = []
        r_thk = []

        # Smooth curved deltoid shoulder arc (8 dense samples)
        n_sh = 8
        for i in range(n_sh):
            u = i / (n_sh - 1)
            om = 1.0 - u
            p = (om * om) * p_in + (2.0 * om * u) * p_ctrl + (u * u) * p_mid_ua
            dome = math.sin(clamp(u, 0.0, 1.0) * math.pi * 0.80 + 0.16)
            r1 = (0.042 + 0.013 * dome) * s * (0.95 + 0.05 * cs)
            r2 = (0.043 + 0.014 * dome) * s * (0.95 + 0.05 * cs)
            centers.append(p)
            r_lat.append(r1)
            r_thk.append(r2)

        # Upper arm mid -> elbow
        n_ua = 9
        for i in range(1, n_ua):
            v = lerp(0.28, 1.0, i / (n_ua - 1))
            p = sh.lerp(el, v)
            bicep = gauss(v, 0.48, 0.24)
            r1 = (0.041 + 0.011 * bicep - 0.005 * v) * s * (0.94 + 0.06 * cs)
            r2 = (0.042 + 0.013 * bicep - 0.006 * v) * s * (0.94 + 0.06 * cs)
            centers.append(p)
            r_lat.append(r1)
            r_thk.append(r2)

        # Forearm (elbow -> wrist + seamless overlap into palm)
        hand_dir = (ha - wr).normalized()
        n_fa = 10
        for i in range(1, n_fa):
            v = i / (n_fa - 1)
            p = el.lerp(wr + hand_dir * (0.012 * s), v)
            brach = gauss(v, 0.24, 0.22)
            r1 = lerp(0.039, 0.024, v) * s + 0.009 * brach * s
            r2 = lerp(0.037, 0.030, v) * s + 0.008 * brach * s
            centers.append(p)
            r_lat.append(r1)
            r_thk.append(r2)

        tube_along_points(bm, centers, r_lat, r_thk, n_seg=18, cap_start=True, cap_end=True,
                          uv_v_scale=2.0, ref_up=Vector((0, -1, 0)))

        # Subtle smooth spherical deltoid blend right at shoulder joint
        bmesh.ops.create_uvsphere(
            bm, u_segments=14, v_segments=10, radius=0.051 * s * (0.96 + 0.04 * cs),
            matrix=Matrix.Translation(sh + Vector((-side * 0.014 * s, 0.0, -0.014 * s)))
            @ Matrix.Diagonal((1.05, 0.96, 0.95, 1.0)),
        )
        parts.append((finalize_mesh_obj(f"Body_Arm{side_name}", bm, mats["skin"], subdiv=0), f"arm_{side_name}"))

        # Sculpted Hand (Palm + 4 Fingers + Thumb)
        bm_h = bmesh.new()
        palm_in = Vector((-side, 0.0, 0.0))
        palm_fwd = hand_dir.cross(palm_in).normalized()
        if palm_fwd.y > 0:
            palm_fwd = -palm_fwd
        palm_in = palm_fwd.cross(hand_dir).normalized()
        if palm_in.x * (-side) < 0:
            palm_in = -palm_in

        palm_len = 0.082 * s
        p_pts = [
            wr - hand_dir * (0.010 * s),
            wr + hand_dir * (palm_len * 0.35),
            wr + hand_dir * (palm_len * 0.72),
            wr + hand_dir * palm_len,
        ]
        p_rx = [0.029 * s, 0.036 * s, 0.040 * s, 0.037 * s]
        p_ry = [0.022 * s, 0.018 * s, 0.015 * s, 0.013 * s]
        tube_along_points(bm_h, p_pts, p_rx, p_ry, n_seg=12, cap_start=True, cap_end=True,
                          ref_up=palm_in)

        grip = (is_guard and side_name == "R")
        finger_specs = [
            (+0.027, 0.072, 0.0086),
            (+0.009, 0.078, 0.0088),
            (-0.009, 0.073, 0.0084),
            (-0.026, 0.058, 0.0074),
        ]
        knuckle_base = wr + hand_dir * (palm_len * 0.94)
        for f_off, f_len, f_rad in finger_specs:
            f0 = knuckle_base + palm_fwd * (f_off * s)
            if grip:
                f1 = f0 + hand_dir * (f_len * 0.36 * s) + palm_in * (0.014 * s)
                f2 = f1 + hand_dir * (f_len * 0.16 * s) + palm_in * (0.028 * s)
                f3 = f2 - hand_dir * (f_len * 0.22 * s) + palm_in * (0.016 * s)
            else:
                f1 = f0 + hand_dir * (f_len * 0.42 * s) + palm_in * (0.005 * s)
                f2 = f1 + hand_dir * (f_len * 0.34 * s) + palm_in * (0.010 * s)
                f3 = f2 + hand_dir * (f_len * 0.24 * s) + palm_in * (0.011 * s)
            tube_along_points(
                bm_h, [f0, f1, f2, f3],
                [f_rad * s, f_rad * 0.92 * s, f_rad * 0.80 * s, f_rad * 0.62 * s],
                [f_rad * 0.95 * s, f_rad * 0.88 * s, f_rad * 0.76 * s, f_rad * 0.58 * s],
                n_seg=8, ref_up=palm_in,
            )

        t0 = wr + hand_dir * (0.024 * s) + palm_fwd * (0.026 * s) + palm_in * (0.006 * s)
        if grip:
            t1 = t0 + hand_dir * (0.028 * s) + palm_fwd * (0.022 * s) + palm_in * (0.016 * s)
            t2 = t1 + hand_dir * (0.016 * s) + palm_fwd * (0.006 * s) + palm_in * (0.024 * s)
        else:
            t1 = t0 + hand_dir * (0.032 * s) + palm_fwd * (0.024 * s) + palm_in * (0.008 * s)
            t2 = t1 + hand_dir * (0.026 * s) + palm_fwd * (0.014 * s) + palm_in * (0.010 * s)
        tube_along_points(bm_h, [t0, t1, t2],
                          [0.0115 * s, 0.0102 * s, 0.0082 * s],
                          [0.0105 * s, 0.0094 * s, 0.0074 * s],
                          n_seg=8, ref_up=palm_in)

        parts.append((finalize_mesh_obj(f"Body_Hand{side_name}", bm_h, mats["skin"], subdiv=0), f"hand_{side_name}"))

    return parts


def build_legs_feet_and_sandals(spec, pts, mats):
    """
    Sculpted muscular thighs, kneecaps, calves, ankles, anatomical feet,
    and Roman leather sandals (sole flat at z = 0.000m!).
    """
    s = pts["s"]
    parts = []
    sandal_mat = mats["leather_dark"] if spec["costume"] in ("senator_toga", "guard_lorica", "gaius_architect", "merchant_tunic") else mats["leather_tan"]

    for side_name, side in [("L", +1), ("R", -1)]:
        hp = pts[f"hip{side_name}"]
        kn = pts[f"knee{side_name}"]
        ak = pts[f"ankle{side_name}"]
        ft = pts[f"foot{side_name}"]

        # Continuous anatomical leg (upper thigh inside pelvis -> knee -> calf -> ankle)
        bm = bmesh.new()
        n_th = 13
        n_sh = 13
        rings = []
        n_seg = 18

        # Thigh rings
        top_p = hp + Vector((0.0, 0.0, 0.045 * s))
        for i in range(n_th):
            v = i / (n_th - 1)
            p = top_p.lerp(kn, v)
            quad = gauss(v, 0.35, 0.30)
            rx = lerp(0.088, 0.056, v) * s + 0.008 * quad * s
            ry_f = lerp(0.086, 0.058, v) * s + 0.012 * quad * s
            ry_b = lerp(0.092, 0.056, v) * s + 0.008 * gauss(v, 0.25, 0.25) * s
            ring = []
            for j in range(n_seg):
                a = 2.0 * math.pi * j / n_seg
                ca, sa = math.cos(a), math.sin(a)
                ry = ry_f if sa < 0 else ry_b
                x = p.x + rx * ca
                y = p.y + ry * sa
                # Patella kneecap contour near knee front
                if sa < 0:
                    y -= 0.007 * s * gauss(v, 0.96, 0.08) * gauss(ca, 0.0, 0.45)
                ring.append(Vector((x, y, p.z)))
            rings.append(ring)

        # Shin rings (knee -> ankle)
        for i in range(1, n_sh):
            v = i / (n_sh - 1)
            p = kn.lerp(ak, v)
            calf = gauss(v, 0.33, 0.22)
            rx = lerp(0.055, 0.036, v) * s + 0.012 * calf * s
            ry_f = lerp(0.056, 0.040, v) * s + 0.004 * calf * s
            ry_b = lerp(0.054, 0.044, v) * s + 0.022 * calf * s  # gastrocnemius bulge!
            ring = []
            for j in range(n_seg):
                a = 2.0 * math.pi * j / n_seg
                ca, sa = math.cos(a), math.sin(a)
                ry = ry_f if sa < 0 else ry_b
                # Slight shinbone crest in front
                crest = 0.004 * s * gauss(ca, 0.0, 0.30) * (1.0 - v) if sa < 0 else 0.0
                ring.append(Vector((p.x + rx * ca, p.y + ry * sa - crest, p.z)))
            rings.append(ring)

        add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True, uv_v_scale=2.0)
        parts.append((finalize_mesh_obj(f"Body_Leg{side_name}", bm, mats["skin"], subdiv=1), f"leg_{side_name}"))

        # Sculpted Foot (rests cleanly on top of sandal sole at z = 0.016*s)
        bm_f = bmesh.new()
        z_sole_top = 0.016 * s
        foot_rings = []
        # Profile along Y from heel (+0.056*s) to toe tip (-0.168*s)
        foot_prof = [
            (+0.056, 0.032, z_sole_top + 0.008, 0.072),  # Heel back
            (+0.032, 0.037, z_sole_top,         0.088),  # Heel / ankle merge
            (+0.000, 0.038, z_sole_top,         0.084),  # Instep top
            (-0.045, 0.040, z_sole_top + 0.002, 0.064),  # Arch / mid-foot
            (-0.095, 0.046, z_sole_top,         0.046),  # Ball of foot
            (-0.138, 0.045, z_sole_top,         0.034),  # Base of toes
            (-0.166, 0.032, z_sole_top + 0.004, 0.025),  # Toe tips
        ]
        n_fseg = 14
        for y_off, hw, z_lo, z_hi in foot_prof:
            z_lo_w = z_lo
            z_hi_w = z_hi * s
            zc = 0.5 * (z_lo_w + z_hi_w)
            rz = 0.5 * (z_hi_w - z_lo_w)
            # Slight anatomical medial bias (big toe on inner side)
            x_bias = -side * 0.004 * s * smoothstep(-0.05, -0.16, y_off)
            ring = []
            for j in range(n_fseg):
                a = 2.0 * math.pi * j / n_fseg
                ca, sa = math.cos(a), math.sin(a)
                # Flatten sole contact bottom
                z_pt = zc + rz * sa
                if sa < 0:
                    z_pt = max(z_lo_w, zc + rz * sa * 1.15)
                ring.append(Vector((ak.x + x_bias + hw * s * ca, ak.y + y_off * s, z_pt)))
            foot_rings.append(ring)
        add_loft_rings(bm_f, foot_rings, mat_index=0, cap_start=True, cap_end=True)
        parts.append((finalize_mesh_obj(f"Body_Foot{side_name}", bm_f, mats["skin"], subdiv=1), f"foot_{side_name}"))

        # Roman Leather Sandal (sole strictly grounded at z = 0.000m + leather straps)
        bm_s = bmesh.new()
        sole_prof = [
            (+0.064, 0.035), (+0.034, 0.042), (-0.015, 0.041),
            (-0.060, 0.044), (-0.108, 0.051), (-0.150, 0.049), (-0.176, 0.034),
        ]
        sole_rings = []
        for y_off, hw in sole_prof:
            ring = []
            for j in range(12):
                a = 2.0 * math.pi * j / 12
                ca, sa = math.cos(a), math.sin(a)
                # Flat bottom at z = 0.000, flat top at z = 0.017*s
                zp = 0.0 if sa < 0 else 0.017 * s
                # Rounded outer bevel
                if abs(sa) < 0.35:
                    zp = 0.0085 * s + 0.0085 * s * (sa / 0.35)
                ring.append(Vector((ak.x + hw * s * ca, ak.y + y_off * s, zp)))
            sole_rings.append(ring)
        add_loft_rings(bm_s, sole_rings, mat_index=0, cap_start=True, cap_end=True)

        # Cross-instep leather straps + ankle collar strap
        strap_configs = [
            (-0.115 * s, 0.048 * s, 0.044 * s),  # Forefoot toe strap
            (-0.055 * s, 0.043 * s, 0.064 * s),  # Mid-foot arch strap
            (-0.005 * s, 0.042 * s, 0.078 * s),  # Upper instep strap
        ]
        for y_st, w_st, h_st in strap_configs:
            arc = []
            for k in range(9):
                ang = math.pi * (k / 8.0)  # 0 (+X) over top to pi (-X)
                arc.append(Vector((
                    ak.x + w_st * math.cos(ang),
                    ak.y + y_st,
                    0.014 * s + (h_st - 0.014 * s) * math.sin(ang),
                )))
            tube_along_points(bm_s, arc, [0.006 * s] * 9, [0.0035 * s] * 9, n_seg=6, ref_up=Vector((0, -1, 0)))

        # Ankle wrap leather strap (higher lace-up for Roman Guard caligae!)
        n_ank_wraps = 3 if spec["costume"] == "guard_lorica" else 1
        for iw in range(n_ank_wraps):
            zw = (0.095 + iw * 0.030) * s
            rw = (0.044 + iw * 0.002) * s
            ank_ring = []
            for k in range(13):
                ang = 2.0 * math.pi * k / 12.0
                ank_ring.append(Vector((ak.x + rw * math.cos(ang), ak.y + rw * 1.12 * math.sin(ang), zw)))
            tube_along_points(bm_s, ank_ring, [0.0055 * s] * 13, [0.004 * s] * 13, n_seg=6,
                              cap_start=False, cap_end=False, ref_up=Vector((0, 0, 1)))

        parts.append((finalize_mesh_obj(f"Sandal_{side_name}", bm_s, sandal_mat, auto_uv=True), f"foot_{side_name}"))

    return parts


# =============================================================================
# ROMAN GARMENT & ACCESSORY SCULPTORS (ALL 6 CHARACTERS)
# =============================================================================

def _make_tunic_sleeves(pts, mat, length_frac=0.45, flare=1.14, name_prefix="TunicSleeve"):
    """Build natural draped short Roman tunic sleeves flowing smoothly off the shoulders."""
    s = pts["s"]
    parts = []
    for side_name, side in [("L", +1), ("R", -1)]:
        sh = pts[f"shoulder{side_name}"]
        el = pts[f"elbow{side_name}"]
        # Smooth anatomical shoulder slope (stays level with collarbone, never puffs upward!)
        p_in = sh + Vector((-side * 0.068 * s, 0.0, -0.010 * s))
        p_ctrl = sh + Vector((-side * 0.004 * s, 0.0, -0.008 * s))
        p_end = sh.lerp(el, length_frac)
        bm = bmesh.new()
        n_r = 10
        n_seg = 18
        rings = []
        pts_c = []
        for ir in range(n_r):
            u = ir / (n_r - 1)
            om = 1.0 - u
            pts_c.append((om * om) * p_in + (2.0 * om * u) * p_ctrl + (u * u) * p_end)

        for ir in range(n_r):
            u = ir / (n_r - 1)
            c = pts_c[ir]
            if ir == 0:
                d = (pts_c[1] - pts_c[0]).normalized()
            elif ir == n_r - 1:
                d = (pts_c[-1] - pts_c[-2]).normalized()
            else:
                d = (pts_c[ir + 1] - pts_c[ir - 1]).normalized()
            bx = d.cross(Vector((0, -1, 0))).normalized()
            by = bx.cross(d).normalized()
            # Natural tailored linen sleeve clearance over deltoid -> softly flared cuff
            r = lerp(0.066, 0.060 * flare, u) * s + 0.004 * s * math.sin(u * math.pi)
            ring = []
            for j in range(n_seg):
                a = 2.0 * math.pi * j / n_seg
                fold = 0.0040 * s * math.sin(a * 5.0 + u * 2.0) * u
                pt = c + bx * ((r + fold) * math.cos(a)) + by * ((r + fold) * math.sin(a))
                # Softly taper top of sleeve into collarbone plane & let underside drape gently
                if pt.z > sh.z + 0.036 * s:
                    pt.z = lerp(pt.z, sh.z + 0.036 * s, 0.65 * (1.0 - u))
                pt.z -= 0.010 * s * u * max(0.0, -math.cos(a))
                ring.append(pt)
            rings.append(ring)
        add_thick_cloth_shell(bm, rings, thickness=0.0065 * s, close_u=True)
        parts.append((finalize_mesh_obj(f"{name_prefix}_{side_name}", bm, mat, subdiv=0), f"sleeve_{side_name}"))
    return parts


def _tunic_point(v, a, pts, z_bot, z_top, skirt_rx, skirt_ry, belt_v=0.55,
                 blouse_amt=0.0, min_clear=0.019, fold_amp=0.011, neck_dip_front=0.042):
    """
    Shared collision-free Roman tunic surface evaluator.
    Guarantees radial clearance outside torso & outer hip/thighs all the way up
    over the chest, clavicles, and shoulders into a crisp Roman boat neckline!
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    ca, sa = math.cos(a), math.sin(a)

    z = lerp(z_bot, z_top, v)
    if v > 0.88:
        nt = smoothstep(0.88, 1.0, v)
        z -= (neck_dip_front if sa < 0 else neck_dip_front * 0.45) * s * nt * gauss(ca, 0.0, 0.42)

    # Target flared skirt / waist silhouette with generous anatomical hip/trochanter fullness below belt!
    if v < belt_v:
        u = v / max(1e-5, belt_v)
        hip_full = gauss(z / s, 0.86, 0.12)  # Covers upper thigh / hip trochanter cleanly
        rx_t = (lerp(skirt_rx, 0.165 * ws, u ** 1.25) + 0.030 * hip_full) * w
        ry_t = (lerp(skirt_ry, 0.130 * ws, u ** 1.25) + 0.022 * hip_full) * s
    else:
        rx_t = 0.165 * ws * w
        ry_t = 0.130 * ws * s

    # Optional bloused kolpos overhang strictly ABOVE the belt
    extra_clear = min_clear
    if blouse_amt > 0.0:
        bl = gauss(v, belt_v + 0.085, 0.045)
        extra_clear += blouse_amt * bl
        rx_t += blouse_amt * bl * w
        ry_t += blouse_amt * bl * s

    # Belt cinch right at belt_v so leather belt & buckle sit crisply outside tunic!
    cinch = gauss(v, belt_v, 0.028)
    extra_clear = max(0.013, extra_clear - 0.007 * cinch)

    pt = torso_clearance_pt(z, a, pts, min_clear=extra_clear, target_rx=rx_t, target_ry=ry_t)

    # Multi-frequency vertical drapery pleats (damped right at belt cinch!)
    skirt_w = smoothstep(belt_v + 0.04, 0.0, v) * (1.0 - 0.75 * cinch)
    fold = (fold_amp * skirt_w + 0.0020 * (1.0 - cinch)) * s * (
        0.65 * math.sin(a * 8.0 + v * 1.1) + 0.35 * math.cos(a * 13.0 - v * 1.8)
    )
    radial = Vector((pt.x, pt.y - 0.005 * s, 0.0))
    if radial.length > 1e-5:
        radial.normalize()
    pt.x += radial.x * fold
    pt.y += radial.y * fold
    return pt


def build_plebeian_costume(spec, pts, mats):
    """
    Everyday Roman citizen bather:
    - Draped waisted cream linen bath wrap (subligaculum / towel wrap) with pleated folds
      and overlapping front diagonal flap
    - Folded waist sash with knotted tuck on left hip
    """
    s = pts["s"]
    w = pts["w"]
    parts = []

    # 1. Draped Linen Bath Wrap (waist z=1.005 -> above knee z=0.555)
    bm = bmesh.new()
    n_z = 16
    n_seg = 36
    z_bot = 0.555 * s
    z_top = 1.005 * s
    rings = []
    for iz in range(n_z):
        v = iz / (n_z - 1)
        z = lerp(z_bot, z_top, v)
        rx_t = lerp(0.215, 0.162, v ** 1.15) * w + 0.018 * s * gauss(v, 0.62, 0.24)
        ry_t = lerp(0.158, 0.128, v ** 1.15) * s + 0.018 * s * gauss(v, 0.62, 0.24)
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            ca, sa = math.cos(a), math.sin(a)
            pt = torso_clearance_pt(z, a, pts, min_clear=0.018, target_rx=rx_t, target_ry=ry_t, yc_override=0.008 * s)
            fold = (1.0 - 0.6 * v) * s * (
                0.0085 * math.sin(a * 7.0 + 0.4 * v)
                + 0.0045 * math.cos(a * 11.0 - 1.2 * v)
            )
            flap_step = 0.011 * s * smoothstep(-0.15, 0.20, ca - 0.35 * (1.0 - v)) * (1.0 if sa < 0 else 0.0)
            rad = Vector((pt.x, pt.y - 0.008 * s, 0.0))
            if rad.length > 1e-5:
                rad.normalize()
            pt.x += rad.x * (fold + flap_step)
            pt.y += rad.y * (fold + flap_step)
            if v < 0.25 and sa < -0.5:
                pt.z += 0.024 * s * (1.0 - v / 0.25) * gauss(ca, 0.15, 0.35)
            ring.append(pt)
        rings.append(ring)

    add_thick_cloth_shell(bm, rings, thickness=0.009 * s, close_u=True)
    parts.append((finalize_mesh_obj("Plebeian_BathWrap", bm, mats["cloth_main"], subdiv=0), "skirt"))

    # 2. Folded Waist Sash + Hanging Tucked Sash End on Left Hip
    bm_sash = bmesh.new()
    sash_rings = []
    n_sz = 7
    for iz in range(n_sz):
        v = iz / (n_sz - 1)
        z = lerp(0.955, 1.030, v) * s
        bulge = math.sin(v * math.pi)
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            ripple = 0.0045 * math.sin(a * 5.0 + v * 4.0) * bulge
            pt = torso_clearance_pt(z, a, pts, min_clear=0.024 + 0.016 * bulge + ripple, yc_override=0.006 * s)
            ring.append(pt)
        sash_rings.append(ring)
    add_loft_rings(bm_sash, sash_rings, cap_start=True, cap_end=True)

    # Tucked hanging linen sash tail draping cleanly outside front-left wrap
    tail_rings = []
    for it in range(7):
        u = it / 6.0
        zt = lerp(0.99, 0.72, u) * s
        wt = lerp(0.036, 0.050, u) * s
        xt = lerp(0.125, 0.160, u) * w
        yt = lerp(-0.132, -0.148, u) * s
        ring = []
        for j in range(10):
            a = 2.0 * math.pi * j / 10
            ring.append(Vector((xt + wt * math.cos(a), yt + 0.011 * s * math.sin(a), zt)))
        tail_rings.append(ring)
    add_loft_rings(bm_sash, tail_rings, cap_start=True, cap_end=True)

    parts.append((finalize_mesh_obj("Plebeian_WaistSash", bm_sash, mats["cloth_accent"], subdiv=0), "belt"))
    return parts


def build_merchant_costume(spec, pts, mats):
    """
    Wealthier Roman Merchant:
    - Warm saffron-ochre draped tunic (to mid-calf) with bloused waist overhang (kolpos)
    - Continuous deep wine-burgundy vertical clavi stripes front & back
    - Dark leather belt with brass buckle & plump hanging brass-clasped coin pouch
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    parts = []

    n_z = 28
    n_seg = 40
    z_bot = 0.415 * s
    z_top = 1.448 * s

    # 1. Saffron-Ochre Tunic (collision-free over chest, clavicles & shoulders!)
    bm = bmesh.new()
    rings = []
    for iz in range(n_z):
        v = iz / (n_z - 1)
        ring = [
            _tunic_point(v, 2.0 * math.pi * j / n_seg, pts, z_bot, z_top,
                         skirt_rx=0.248, skirt_ry=0.188, belt_v=0.56,
                         blouse_amt=0.024, min_clear=0.020, fold_amp=0.012, neck_dip_front=0.044)
            for j in range(n_seg)
        ]
        rings.append(ring)
    add_thick_cloth_shell(bm, rings, thickness=0.0085 * s, close_u=True)
    parts.append((finalize_mesh_obj("Merchant_Tunic", bm, mats["cloth_main"], subdiv=0), "tunic_long"))
    parts.extend(_make_tunic_sleeves(pts, mats["cloth_main"], length_frac=0.48, flare=1.22, name_prefix="Merchant_Sleeve"))

    # 2. Uninterrupted Deep Wine-Burgundy Clavi Stripes (front & back, collar to hem!)
    bm_clavi = bmesh.new()
    clav_angles = [
        -0.5 * math.pi + 0.40,
        -0.5 * math.pi - 0.40,
        +0.5 * math.pi - 0.40,
        +0.5 * math.pi + 0.40,
    ]
    for a_mid in clav_angles:
        stripe_rings = []
        for iz in range(n_z):
            v = lerp(0.005, 0.965, iz / (n_z - 1))
            ring = []
            for k in range(5):
                a = a_mid + lerp(-0.105, +0.105, k / 4.0)
                pt = _tunic_point(v, a, pts, z_bot, z_top,
                                  skirt_rx=0.248, skirt_ry=0.188, belt_v=0.56,
                                  blouse_amt=0.024, min_clear=0.020, fold_amp=0.012, neck_dip_front=0.044)
                rad = Vector((pt.x, pt.y - 0.005 * s, 0.0)).normalized()
                ring.append(pt + rad * (0.0055 * s))
            stripe_rings.append(ring)
        add_thick_cloth_shell(bm_clavi, stripe_rings, thickness=0.004 * s, close_u=False)
    parts.append((finalize_mesh_obj("Merchant_Clavi", bm_clavi, mats["cloth_accent"], subdiv=0), "tunic_long"))

    # 3. Leather Belt + Brass Buckle (seated cleanly around belted waist!)
    bm_belt = bmesh.new()
    belt_z = lerp(z_bot, z_top, 0.56)
    b_rings = []
    for iz in range(4):
        z = belt_z + lerp(-0.025, +0.025, iz / 3.0) * s
        ring = [torso_clearance_pt(z, 2.0 * math.pi * j / 32, pts, min_clear=0.036,
                                   target_rx=0.184 * ws * w, target_ry=0.148 * ws * s) for j in range(32)]
        b_rings.append(ring)
    add_thick_cloth_shell(bm_belt, b_rings, thickness=0.011 * s, close_u=True)
    parts.append((finalize_mesh_obj("Merchant_Belt", bm_belt, mats["leather_dark"], auto_uv=True), "belt"))

    # Brass Belt Buckle (front center, flush on belt outer surface)
    front_belt = torso_clearance_pt(belt_z, -0.5 * math.pi, pts, min_clear=0.043,
                                    target_rx=0.184 * ws * w, target_ry=0.155 * ws * s)
    bm_buck = bmesh.new()
    bmesh.ops.create_cube(bm_buck, size=1.0,
                          matrix=Matrix.Translation(front_belt) @ Matrix.Diagonal((0.056 * s, 0.018 * s, 0.054 * s, 1.0)))
    parts.append((finalize_mesh_obj("Merchant_Buckle", bm_buck, mats["brass"], auto_uv=True), "belt"))

    # 4. Hanging Brass-Clasped Coin Pouch (on merchant's right hip, -X)
    hip_r_pt = torso_clearance_pt(belt_z, -0.82 * math.pi, pts, min_clear=0.044,
                                  target_rx=0.188 * ws * w, target_ry=0.152 * ws * s)
    pouch_attach = hip_r_pt + Vector((-0.016 * s, -0.012 * s, -0.012 * s))
    bm_pouch = bmesh.new()
    p_rings = []
    p_prof = [
        (0.00, 0.015, 0.013),
        (-0.030, 0.019, 0.016),
        (-0.065, 0.048, 0.036),
        (-0.115, 0.056, 0.042),
        (-0.148, 0.042, 0.030),
        (-0.162, 0.018, 0.014),
    ]
    for dz, rpx, rpy in p_prof:
        ring = []
        for j in range(16):
            a = 2.0 * math.pi * j / 16
            pleat = 0.003 * s * math.sin(a * 6.0) * (1.0 if dz > -0.07 else 0.4)
            ring.append(pouch_attach + Vector(((rpy + pleat) * s * math.cos(a) - 0.014 * s,
                                               (rpx + pleat) * s * math.sin(a), dz * s)))
        p_rings.append(ring)
    add_loft_rings(bm_pouch, p_rings, cap_start=True, cap_end=True)
    parts.append((finalize_mesh_obj("Merchant_CoinPouch", bm_pouch, mats["leather_dark"], subdiv=0), "rigid_HipPropR"))

    bm_clasp = bmesh.new()
    clasp_c = pouch_attach + Vector((-0.014 * s, 0.0, -0.025 * s))
    bmesh.ops.create_cone(
        bm_clasp, cap_ends=True, cap_tris=False, segments=16,
        radius1=0.024 * s, radius2=0.024 * s, depth=0.016 * s,
        matrix=Matrix.Translation(clasp_c),
    )
    bmesh.ops.create_uvsphere(
        bm_clasp, u_segments=12, v_segments=8, radius=0.015 * s,
        matrix=Matrix.Translation(pouch_attach + Vector((-0.043 * s, -0.018 * s, -0.070 * s)))
        @ Matrix.Scale(0.5, 4, (1, 0, 0)),
    )
    parts.append((finalize_mesh_obj("Merchant_PouchClasp", bm_clasp, mats["brass"], auto_uv=True), "rigid_HipPropR"))

    return parts


def build_senator_costume(spec, pts, mats):
    """
    Senator Crassus:
    - Ivory under-tunic (tunica) reaching ankles with short draped sleeves
    - Voluminous sculpted ivory wool toga praetexta draped diagonally from right hip
      up across chest over LEFT shoulder (+X) with sweeping front sinus fold
    - Distinct Tyrian purple stripe border along the diagonal chest/shoulder sweep & sinus hem
    - Gleaming gold signet ring with carnelian gemstone on LEFT hand (HandL)
    """
    s = pts["s"]
    w = pts["w"]
    parts = []

    # 1. Under-Tunic (ivory linen, ankle length z=0.165 -> clean collar z=1.448)
    bm_u = bmesh.new()
    n_z = 26
    n_seg = 38
    rings_u = []
    for iz in range(n_z):
        v = iz / (n_z - 1)
        ring = [
            _tunic_point(v, 2.0 * math.pi * j / n_seg, pts, 0.165 * s, 1.448 * s,
                         skirt_rx=0.242, skirt_ry=0.188, belt_v=0.64,
                         blouse_amt=0.0, min_clear=0.018, fold_amp=0.008, neck_dip_front=0.036)
            for j in range(n_seg)
        ]
        rings_u.append(ring)
    add_thick_cloth_shell(bm_u, rings_u, thickness=0.008 * s, close_u=True)
    parts.append((finalize_mesh_obj("Senator_UnderTunic", bm_u, mats["cloth_under"], subdiv=0), "tunic_long"))
    parts.extend(_make_tunic_sleeves(pts, mats["cloth_under"], length_frac=0.42, flare=1.18, name_prefix="Senator_Sleeve"))

    # 2. Voluminous Ivory Wool Toga Praetexta (guaranteed outside under-tunic!)
    n_tz = 26
    n_tseg = 42

    def toga_pt(v, a, extra_pad=0.0):
        ca, sa = math.cos(a), math.sin(a)
        # Authentic diagonal toga sweep: high over LEFT shoulder (+X) -> under RIGHT armpit (-X)
        z_upper = lerp(1.130, 1.472, (ca + 1.0) * 0.5) * s
        if sa < 0:
            z_upper -= 0.042 * s * (1.0 - ca * ca) * (-sa)
        z_lower = lerp(0.455, 0.270, (ca + 1.0) * 0.5) * s
        z = lerp(z_lower, z_upper, v)

        rx_base = lerp(0.272, 0.218, v ** 0.85) * w
        ry_base = lerp(0.214, 0.156, v ** 0.85) * s
        left_bulk = 0.036 * w * smoothstep(-0.1, 0.9, ca) * smoothstep(0.2, 0.9, v)
        balteus = 0.018 * s * gauss(v, 0.90, 0.08) * (1.0 if sa < 0.2 else 0.6)
        min_cl = 0.034 + (0.024 * smoothstep(-0.1, 0.9, ca) * smoothstep(0.2, 0.9, v)) + balteus / s + extra_pad

        pt = torso_clearance_pt(z, a, pts, min_clear=min_cl,
                                target_rx=rx_base + left_bulk + balteus + extra_pad * s,
                                target_ry=ry_base + left_bulk * 0.6 + balteus + extra_pad * s,
                                yc_override=0.004 * s)
        diag_phase = a * 7.0 - v * 5.2
        fold = (0.013 + 0.007 * (1.0 - v)) * s * (
            0.65 * math.sin(diag_phase) + 0.35 * math.cos(a * 11.0 + v * 3.5)
        )
        rad = Vector((pt.x, pt.y - 0.004 * s, 0.0))
        if rad.length > 1e-5:
            rad.normalize()
        return pt + rad * fold

    bm_toga = bmesh.new()
    toga_rings = [
        [toga_pt(iz / (n_tz - 1), 2.0 * math.pi * j / n_tseg) for j in range(n_tseg)]
        for iz in range(n_tz)
    ]
    add_thick_cloth_shell(bm_toga, toga_rings, thickness=0.011 * s, close_u=True)
    parts.append((finalize_mesh_obj("Senator_Toga", bm_toga, mats["cloth_main"], subdiv=0), "toga"))

    # Extra Left-Shoulder Cascading Toga Mantle Fold over Left ShoulderL
    bm_sh = bmesh.new()
    sh_rings = []
    for k in range(12):
        u = k / 11.0
        ang_arc = lerp(-0.52 * math.pi, 0.58 * math.pi, u)
        cy = 0.165 * s * math.sin(ang_arc)
        cz = 1.468 * s - 0.31 * s * (1.0 - math.cos(ang_arc))
        cx = lerp(0.130, 0.238, math.sin(u * math.pi) * 0.78 + 0.22) * w
        ring = []
        for j in range(14):
            a = 2.0 * math.pi * j / 14
            wx = 0.056 * s * math.cos(a)
            wy = 0.025 * s * math.sin(a)
            fold = 0.005 * s * math.sin(a * 3.0 + u * 4.0)
            ring.append(Vector((cx + wx + fold, cy + wy, cz + 0.012 * s * math.sin(a))))
        sh_rings.append(ring)
    add_loft_rings(bm_sh, sh_rings, cap_start=True, cap_end=True)
    parts.append((finalize_mesh_obj("Senator_TogaShoulder", bm_sh, mats["cloth_main"], subdiv=0), "toga_shoulderL"))

    # 3. Distinct TYRIAN PURPLE Stripe Border (diagonal chest/shoulder edge + lower sinus hem)
    bm_purp = bmesh.new()
    for band_v0, band_v1 in [(0.87, 0.995), (0.005, 0.095)]:
        p_rings = [
            [toga_pt(lerp(band_v0, band_v1, iz / 4.0), 2.0 * math.pi * j / n_tseg, extra_pad=0.0065)
             for j in range(n_tseg)]
            for iz in range(5)
        ]
        add_thick_cloth_shell(bm_purp, p_rings, thickness=0.0045 * s, close_u=True)
    parts.append((finalize_mesh_obj("Senator_TyrianBorder", bm_purp, mats["cloth_accent"], subdiv=0), "toga"))

    # 4. Gleaming Gold Signet Ring + Carnelian Bezel on LEFT hand (HandL, ring finger!)
    wrL = pts["wristL"]
    haL = pts["handL"]
    hand_dir = (haL - wrL).normalized()
    palm_in = Vector((-1.0, 0.0, 0.0))
    palm_fwd = hand_dir.cross(palm_in).normalized()
    if palm_fwd.y > 0:
        palm_fwd = -palm_fwd
    palm_in = palm_fwd.cross(hand_dir).normalized()
    if palm_in.x > 0:
        palm_in = -palm_in

    ring_center = wrL + hand_dir * (0.098 * s) + palm_fwd * (-0.009 * s) + palm_in * (0.003 * s)
    bm_ring = bmesh.new()
    r_maj = 0.0108 * s
    r_min = 0.0034 * s
    n_u, n_v = 18, 10
    t_rings = []
    for iu in range(n_u):
        au = 2.0 * math.pi * iu / n_u
        c_pt = ring_center + palm_fwd * (r_maj * math.cos(au)) + palm_in * (r_maj * math.sin(au))
        rad_dir = (c_pt - ring_center).normalized()
        sub_ring = [
            c_pt + rad_dir * (r_min * math.cos(2.0 * math.pi * iv / n_v))
            + hand_dir * (r_min * 1.45 * math.sin(2.0 * math.pi * iv / n_v))
            for iv in range(n_v)
        ]
        t_rings.append(sub_ring)
    add_loft_rings(bm_ring, t_rings, cap_start=False, cap_end=False)
    add_loft_rings(bm_ring, [t_rings[-1], t_rings[0]], cap_start=False, cap_end=False)
    bezel_pos = ring_center - palm_in * (r_maj + 0.002 * s)
    bmesh.ops.create_uvsphere(
        bm_ring, u_segments=12, v_segments=8, radius=0.0078 * s,
        matrix=Matrix.Translation(bezel_pos) @ Matrix.Scale(0.45, 4, (1, 0, 0)),
    )
    parts.append((finalize_mesh_obj("Senator_GoldRing", bm_ring, mats["gold"], auto_uv=True), "rigid_HandL"))

    bm_gem = bmesh.new()
    bmesh.ops.create_uvsphere(
        bm_gem, u_segments=10, v_segments=6, radius=0.0054 * s,
        matrix=Matrix.Translation(bezel_pos - palm_in * (0.0022 * s)) @ Matrix.Scale(0.35, 4, (1, 0, 0)),
    )
    parts.append((finalize_mesh_obj("Senator_RingGem", bm_gem, mats["gem_carnelian"], auto_uv=True), "rigid_HandL"))

    return parts


def build_gaius_costume(spec, pts, mats):
    """
    Gaius the Imperial Architect:
    - Deep slate-blue draped tunic with crisp cream hem trim
    - Cream draped architect's shoulder mantle (pallium) cleanly layered outside tunic
    - Warm bronze clasp brooch (fibula) gleaming on right upper shoulder
    - Leather architect's belt holding a rolled parchment architectural plan scroll at left hip
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    parts = []

    n_z = 26
    n_seg = 38
    z_bot = 0.445 * s
    z_top = 1.448 * s

    # 1. Deep Slate-Blue Tunic (zero body clipping!)
    bm = bmesh.new()
    rings = [
        [_tunic_point(iz / (n_z - 1), 2.0 * math.pi * j / n_seg, pts, z_bot, z_top,
                      skirt_rx=0.236, skirt_ry=0.178, belt_v=0.55,
                      blouse_amt=0.012, min_clear=0.019, fold_amp=0.010, neck_dip_front=0.040)
         for j in range(n_seg)]
        for iz in range(n_z)
    ]
    add_thick_cloth_shell(bm, rings, thickness=0.0085 * s, close_u=True)
    parts.append((finalize_mesh_obj("Gaius_Tunic", bm, mats["cloth_main"], subdiv=0), "tunic_long"))
    parts.extend(_make_tunic_sleeves(pts, mats["cloth_main"], length_frac=0.48, flare=1.18, name_prefix="Gaius_Sleeve"))

    # Cream woven lower hem trim band
    bm_trim = bmesh.new()
    trim_rings = []
    for iz in range(4):
        v = lerp(0.0, 0.055, iz / 3.0)
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            pt = _tunic_point(v, a, pts, z_bot, z_top,
                              skirt_rx=0.236, skirt_ry=0.178, belt_v=0.55,
                              blouse_amt=0.012, min_clear=0.019, fold_amp=0.010, neck_dip_front=0.040)
            rad = Vector((pt.x, pt.y - 0.005 * s, 0.0)).normalized()
            ring.append(pt + rad * (0.005 * s))
        trim_rings.append(ring)
    add_thick_cloth_shell(bm_trim, trim_rings, thickness=0.0045 * s, close_u=True)
    parts.append((finalize_mesh_obj("Gaius_HemTrim", bm_trim, mats["cloth_accent"], subdiv=0), "tunic_long"))

    # 2. Cream Draped Shoulder Mantle / Pallium (cleanly layered +1.6cm outside slate-blue tunic!)
    bm_man = bmesh.new()
    m_rings = []
    n_mz = 16
    for iz in range(n_mz):
        v = iz / (n_mz - 1)  # 0 at lower draped hem -> 1 at upper shoulder neckline
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            ca, sa = math.cos(a), math.sin(a)
            # Sweeps high across shoulders, graceful diagonal fold across chest (-Y) and cloak cape in back (+Y)
            z_top_m = 1.452 * s - (0.044 if sa < 0 else 0.022) * s * gauss(ca, 0.0, 0.42)
            z_bot_m = (1.165 * s if sa < 0 else 0.900 * s) + 0.055 * s * ca * (-1.0 if sa < 0 else 0.25)
            z = lerp(z_bot_m, z_top_m, v)
            # Guaranteed clear (+0.036m) of underlying torso & slate tunic!
            pt = torso_clearance_pt(z, a, pts, min_clear=0.036 + 0.010 * (1.0 - v),
                                    target_rx=lerp(0.235, 0.165, v ** 1.5) * w,
                                    target_ry=lerp(0.172, 0.120, v ** 1.5) * s,
                                    yc_override=0.008 * s)
            fold = 0.008 * s * (1.0 - 0.5 * v) * math.sin(a * 7.0 - v * 3.0)
            rad = Vector((pt.x, pt.y - 0.008 * s, 0.0))
            if rad.length > 1e-5:
                rad.normalize()
            ring.append(pt + rad * fold)
        m_rings.append(ring)
    add_thick_cloth_shell(bm_man, m_rings, thickness=0.009 * s, close_u=True)
    parts.append((finalize_mesh_obj("Gaius_CreamMantle", bm_man, mats["cloth_accent"], subdiv=0), "mantle"))

    # 3. Warm Bronze Clasp Brooch (Fibula) flush on Right Upper Shoulder of Cream Mantle (-X, front)
    fib_anchor = torso_clearance_pt(1.375 * s, -0.5 * math.pi - 0.62, pts, min_clear=0.046)
    bm_fib = bmesh.new()
    fib_mat = Matrix.Translation(fib_anchor) @ Euler((math.radians(66), math.radians(-18), math.radians(-20))).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm_fib, cap_ends=True, cap_tris=False, segments=20,
                          radius1=0.029 * s, radius2=0.026 * s, depth=0.011 * s, matrix=fib_mat)
    bmesh.ops.create_uvsphere(bm_fib, u_segments=14, v_segments=8, radius=0.015 * s,
                              matrix=fib_mat @ Matrix.Translation((0, 0, 0.005 * s)) @ Matrix.Scale(0.45, 4, (0, 0, 1)))
    parts.append((finalize_mesh_obj("Gaius_BronzeBrooch", bm_fib, mats["bronze"], auto_uv=True), "rigid_Chest"))

    # 4. Leather Architect's Belt + Bronze Buckle + Rolled Architectural Plan Scroll at Left Hip (+X)
    belt_z = lerp(z_bot, z_top, 0.55)
    bm_belt = bmesh.new()
    b_rings = [
        [torso_clearance_pt(belt_z + lerp(-0.026, +0.026, iz / 3.0) * s,
                            2.0 * math.pi * j / 32, pts, min_clear=0.026)
         for j in range(32)]
        for iz in range(4)
    ]
    add_thick_cloth_shell(bm_belt, b_rings, thickness=0.010 * s, close_u=True)
    parts.append((finalize_mesh_obj("Gaius_Belt", bm_belt, mats["leather_dark"], auto_uv=True), "belt"))

    front_belt = torso_clearance_pt(belt_z, -0.5 * math.pi, pts, min_clear=0.032)
    bm_buck = bmesh.new()
    bmesh.ops.create_cube(bm_buck, size=1.0,
                          matrix=Matrix.Translation(front_belt)
                          @ Matrix.Diagonal((0.052 * s, 0.018 * s, 0.056 * s, 1.0)))
    parts.append((finalize_mesh_obj("Gaius_BeltBuckle", bm_buck, mats["bronze"], auto_uv=True), "belt"))

    # Rolled Architectural Plan Scroll at Left Hip (+X)
    hip_l_pt = torso_clearance_pt(belt_z, -0.14 * math.pi, pts, min_clear=0.042)
    scroll_center = hip_l_pt + Vector((+0.012 * s, -0.012 * s, -0.016 * s))
    scroll_rot = Euler((math.radians(64), math.radians(14), math.radians(12))).to_matrix().to_4x4()
    scroll_xf = Matrix.Translation(scroll_center) @ scroll_rot

    bm_scr = bmesh.new()
    scr_len = 0.34 * s
    scr_r = 0.025 * s
    s_rings = []
    for zp, rp in [
        (-scr_len * 0.50, scr_r * 0.55),
        (-scr_len * 0.50, scr_r),
        (-scr_len * 0.30, scr_r * 1.02),
        (0.0,             scr_r * 0.96),
        (+scr_len * 0.30, scr_r * 1.02),
        (+scr_len * 0.50, scr_r),
        (+scr_len * 0.50, scr_r * 0.55),
    ]:
        ring = []
        for j in range(18):
            a = 2.0 * math.pi * j / 18
            step = 0.002 * s * (j / 18.0)
            ring.append(scroll_xf @ Vector(((rp + step) * math.cos(a), (rp + step) * math.sin(a), zp)))
        s_rings.append(ring)
    add_loft_rings(bm_scr, s_rings, cap_start=True, cap_end=True, uv_v_scale=2.5)
    parts.append((finalize_mesh_obj("Gaius_Scroll", bm_scr, mats["parchment"], auto_uv=False), "rigid_HipPropL"))

    bm_cord = bmesh.new()
    for z_off in (-0.065 * s, 0.0, +0.065 * s):
        bmesh.ops.create_cone(
            bm_cord, cap_ends=True, cap_tris=False, segments=16,
            radius1=scr_r * 1.12, radius2=scr_r * 1.12, depth=0.012 * s,
            matrix=scroll_xf @ Matrix.Translation((0, 0, z_off)),
        )
    parts.append((finalize_mesh_obj("Gaius_ScrollTie", bm_cord, mats["scroll_cord"], auto_uv=True), "rigid_HipPropL"))

    return parts


def build_servus_costume(spec, pts, mats):
    """
    Servus Helper:
    - Belted coarse oatmeal-linen EXOMIS work tunic (authentic one-shoulder utility style:
      fastened over LEFT shoulder +X with knotted strap, sweeping diagonally across chest/back
      under RIGHT armpit leaving RIGHT shoulder & right chest bare — zero clipping!)
    - Darker coarse linen utility apron cleanly layered over front + sturdy leather belt
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    parts = []

    # 1. One-Shoulder Coarse Oatmeal Exomis Tunic (collision-free over torso & hips!)
    bm = bmesh.new()
    n_z = 24
    n_seg = 38
    z_bot = 0.560 * s
    rings = []
    for iz in range(n_z):
        v = iz / (n_z - 1)
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            ca, sa = math.cos(a), math.sin(a)
            # Authentic one-shoulder exomis neckline:
            # High over LEFT shoulder (+X, z=1.445*s) -> diagonal across chest/back -> under RIGHT armpit (-X, z=1.185*s)
            left_bias = (ca + 1.0) * 0.5
            z_top_local = lerp(1.185, 1.442, smoothstep(0.05, 0.92, left_bias)) * s
            z_top_local -= 0.025 * s * (1.0 - ca * ca)
            z = lerp(z_bot, z_top_local, v)

            skirt_w = smoothstep(0.985, 0.560, z / s)
            belt_c = gauss(z / s, 0.985, 0.042)
            rx_t = lerp(0.165 * ws, 0.214, skirt_w) * w
            ry_t = lerp(0.130 * ws, 0.160, skirt_w) * s
            min_cl = max(0.015, 0.020 - 0.005 * belt_c)

            pt = torso_clearance_pt(z, a, pts, min_clear=min_cl, target_rx=rx_t, target_ry=ry_t, yc_override=0.006 * s)
            fold = (0.009 * skirt_w + 0.003) * s * (
                0.65 * math.sin(a * 7.0 + v * 1.8) + 0.35 * math.cos(a * 11.0 - v * 2.2)
            )
            rad = Vector((pt.x, pt.y - 0.006 * s, 0.0))
            if rad.length > 1e-5:
                rad.normalize()
            ring.append(pt + rad * fold)
        rings.append(ring)

    add_thick_cloth_shell(bm, rings, thickness=0.0085 * s, close_u=True)

    # Knotted oatmeal fabric strap over Left Shoulder (+X, cleanly proud of shoulder skin!)
    knot_pts = [
        torso_clearance_pt(1.370 * s, -0.28 * math.pi, pts, min_clear=0.024),
        Vector((+0.135 * w, -0.025 * s, 1.448 * s)),
        Vector((+0.132 * w, +0.040 * s, 1.438 * s)),
        torso_clearance_pt(1.365 * s, +0.28 * math.pi, pts, min_clear=0.024),
    ]
    tube_along_points(bm, knot_pts, [0.028 * s, 0.032 * s, 0.030 * s, 0.025 * s],
                      [0.014 * s, 0.016 * s, 0.015 * s, 0.013 * s], n_seg=10, ref_up=Vector((1, 0, 0)))

    parts.append((finalize_mesh_obj("Servus_Exomis", bm, mats["cloth_main"], subdiv=0), "exomis"))

    # 2. Darker Linen Work Apron (cleanly layered +1.6cm OUTSIDE the exomis pleats!)
    bm_ap = bmesh.new()
    ap_rings = []
    n_az, n_as = 14, 18
    for iz in range(n_az):
        v = iz / (n_az - 1)
        z = lerp(0.505, 0.985, v) * s
        rx_t = lerp(0.246, 0.192 * ws, v ** 1.05) * w
        ry_t = lerp(0.190, 0.156 * ws, v ** 1.05) * s
        ring = []
        for j in range(n_as):
            a = lerp(-0.92 * math.pi, -0.08 * math.pi, j / (n_as - 1))
            pt = torso_clearance_pt(z, a, pts, min_clear=0.036, target_rx=rx_t, target_ry=ry_t, yc_override=0.006 * s)
            fold = 0.005 * s * (1.0 - 0.6 * v) * math.sin(a * 9.0 + v)
            rad = Vector((pt.x, pt.y - 0.006 * s, 0.0))
            if rad.length > 1e-5:
                rad.normalize()
            ring.append(pt + rad * fold)
        ap_rings.append(ring)
    add_thick_cloth_shell(bm_ap, ap_rings, thickness=0.007 * s, close_u=False)
    parts.append((finalize_mesh_obj("Servus_Apron", bm_ap, mats["cloth_accent"], subdiv=0), "skirt"))

    # 3. Sturdy Utility Leather Belt (cleanly encircling waist outside exomis & apron top!)
    belt_z = 0.985 * s
    bm_belt = bmesh.new()
    b_rings = [
        [torso_clearance_pt(belt_z + lerp(-0.025, +0.025, iz / 3.0) * s,
                            2.0 * math.pi * j / 30, pts, min_clear=0.042,
                            target_rx=0.195 * ws * w, target_ry=0.160 * ws * s)
         for j in range(30)]
        for iz in range(4)
    ]
    add_thick_cloth_shell(bm_belt, b_rings, thickness=0.011 * s, close_u=True)
    parts.append((finalize_mesh_obj("Servus_Belt", bm_belt, mats["leather_dark"], auto_uv=True), "belt"))

    return parts


def build_guard_costume(spec, pts, mats):
    """
    Roman City Watch (Cohortes Urbanae / Vigiles):
    - Crimson military tunic (short sleeves + hem)
    - Segmented polished iron/bronze lorica cuirass (overlapping torso plates + curved pauldrons)
    - Military belt (cingulum) with bronze plates & ring of embossed leather pteruges battle-skirt strips
    - Sculpted bronze galea helmet (dome, brow ridge, flared neck guard, cheekguards, crimson horsehair crest)
    - Contoured bronze greaves on both shins
    (Watch spear is created separately and bone-parented directly to HandR!)
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    cs = pts["chest_scale"]
    parts = []

    # 1. Crimson Military Tunic (collision-free over shoulders, collar, sleeves, and beneath pteruges)
    bm_t = bmesh.new()
    n_z = 22
    n_seg = 36
    rings_t = [
        [_tunic_point(iz / (n_z - 1), 2.0 * math.pi * j / n_seg, pts, 0.575 * s, 1.448 * s,
                      skirt_rx=0.218, skirt_ry=0.164, belt_v=0.46,
                      blouse_amt=0.0, min_clear=0.017, fold_amp=0.008, neck_dip_front=0.036)
         for j in range(n_seg)]
        for iz in range(n_z)
    ]
    add_thick_cloth_shell(bm_t, rings_t, thickness=0.008 * s, close_u=True)
    parts.append((finalize_mesh_obj("Guard_CrimsonTunic", bm_t, mats["cloth_main"], subdiv=0), "tunic_short"))
    parts.extend(_make_tunic_sleeves(pts, mats["cloth_main"], length_frac=0.45, flare=1.18, name_prefix="Guard_Sleeve"))

    # 2. Segmented Polished Iron Lorica Cuirass (5 articulated overlapping horizontal bands + breastplate)
    bm_iron = bmesh.new()
    bm_trim = bmesh.new()
    plate_bands = [
        (0.995, 1.060, 0.175, 0.140),
        (1.052, 1.120, 0.182, 0.145),
        (1.112, 1.185, 0.192, 0.151),
        (1.178, 1.260, 0.202, 0.156),
        (1.252, 1.395, 0.212, 0.154),  # Upper breast & back cuirass plate
    ]
    for z0, z1, prx, pry in plate_bands:
        p_rings = []
        for iz in range(4):
            u = iz / 3.0
            z = lerp(z0, z1, u) * s
            flare = 1.035 if iz == 0 else (1.015 if iz == 1 else 1.0)
            top_taper = lerp(1.0, 0.85, smoothstep(0.60, 1.0, u)) if z1 > 1.35 else 1.0
            ring = []
            for j in range(32):
                a = 2.0 * math.pi * j / 32
                ca, sa = math.cos(a), math.sin(a)
                pec = 0.010 * s * gauss(abs(ca), 0.48, 0.25) * (1.0 if sa < 0 and z1 > 1.30 else 0.0)
                z_pt = z
                if z1 > 1.35 and u > 0.7:
                    z_pt -= (0.040 if sa < 0 else 0.018) * s * gauss(ca, 0.0, 0.42) * smoothstep(0.7, 1.0, u)
                pt = torso_clearance_pt(z_pt, a, pts, min_clear=0.028 * flare,
                                        target_rx=prx * w * flare * top_taper,
                                        target_ry=pry * s * flare * top_taper + pec,
                                        yc_override=0.004 * s)
                ring.append(pt)
            p_rings.append(ring)
        add_thick_cloth_shell(bm_iron, p_rings, thickness=0.011 * s, close_u=True)

        front_p = torso_clearance_pt(0.5 * (z0 + z1) * s, -0.5 * math.pi, pts, min_clear=0.036,
                                     target_rx=prx * w, target_ry=pry * s + 0.008 * s, yc_override=0.004 * s)
        bmesh.ops.create_cube(
            bm_trim, size=1.0,
            matrix=Matrix.Translation(front_p)
            @ Matrix.Diagonal((0.036 * s, 0.014 * s, 0.016 * s, 1.0)),
        )

    # Bronze shoulder-yoke trim & neck collar guard
    yoke_ring = []
    for j in range(28):
        a = 2.0 * math.pi * j / 28
        yoke_ring.append(Vector((0.125 * w * math.cos(a), 0.004 * s + 0.105 * s * math.sin(a), 1.405 * s)))
    tube_along_points(bm_trim, yoke_ring + [yoke_ring[0]], [0.010 * s] * 29, [0.008 * s] * 29, n_seg=6,
                      cap_start=False, cap_end=False, ref_up=Vector((0, 0, 1)))

    parts.append((finalize_mesh_obj("Guard_LoricaIron", bm_iron, mats["iron"], auto_uv=True), "lorica_torso"))
    parts.append((finalize_mesh_obj("Guard_LoricaBronzeTrim", bm_trim, mats["bronze"], auto_uv=True), "lorica_torso"))

    # 3. Layered Segmented Shoulder Guards (Pauldrons / Epaulettes) over Left & Right shoulders
    for side_name, side in [("L", +1), ("R", -1)]:
        sh = pts[f"shoulder{side_name}"]
        el = pts[f"elbow{side_name}"]
        arm_d = (el - sh).normalized()
        bm_p = bmesh.new()
        bm_pb = bmesh.new()
        for layer in range(3):
            u_l = layer / 2.0
            c_base = sh + Vector((-side * 0.035 * s, 0.0, 0.048 * s)) + arm_d * (layer * 0.044 * s)
            l_rings = []
            for ir in range(5):
                v = ir / 4.0
                # Curved C-plate arching over top/outside of deltoid
                ring = []
                for j in range(11):
                    ang = lerp(-0.62 * math.pi, 0.62 * math.pi, j / 10.0)
                    rad_arc = (0.095 - 0.006 * layer) * s
                    py = rad_arc * math.sin(ang)
                    pz = 0.038 * s * math.cos(ang) - v * 0.048 * s
                    px = side * (0.020 * s + v * 0.052 * s + 0.012 * s * math.cos(ang))
                    ring.append(c_base + Vector((px, py, pz)))
                l_rings.append(ring)
            add_thick_cloth_shell(bm_p, l_rings, thickness=0.008 * s, close_u=False)
            # Bronze trim lip on bottom rim of each pauldron plate
            tube_along_points(bm_pb, l_rings[-1], [0.0055 * s] * 11, [0.0055 * s] * 11, n_seg=6, ref_up=Vector((0, 0, 1)))

        parts.append((finalize_mesh_obj(f"Guard_Pauldron_{side_name}", bm_p, mats["iron"], auto_uv=True), f"pauldron_{side_name}"))
        parts.append((finalize_mesh_obj(f"Guard_PauldronTrim_{side_name}", bm_pb, mats["bronze"], auto_uv=True), f"pauldron_{side_name}"))

    # 4. Military Belt (Cingulum) + Embossed Leather Pteruges Battle-Skirt Strips with Bronze Studs
    belt_z = 0.980 * s
    bm_belt = bmesh.new()
    b_rings = []
    for iz in range(4):
        z = belt_z + lerp(-0.030, +0.030, iz / 3.0) * s
        rx = 0.180 * ws * w
        ry = 0.145 * ws * s
        ring = [Vector((rx * math.cos(2 * math.pi * j / 32), 0.004 * s + ry * math.sin(2 * math.pi * j / 32), z))
                for j in range(32)]
        b_rings.append(ring)
    add_thick_cloth_shell(bm_belt, b_rings, thickness=0.012 * s, close_u=True)
    parts.append((finalize_mesh_obj("Guard_CingulumBelt", bm_belt, mats["leather_dark"], auto_uv=True), "belt"))

    # Bronze decorative cingulum belt plates
    bm_bp = bmesh.new()
    for k in range(10):
        a = 2.0 * math.pi * k / 10.0
        px = 0.184 * ws * w * math.cos(a)
        py = 0.004 * s + 0.149 * ws * s * math.sin(a)
        rot_z = a + 0.5 * math.pi
        bmesh.ops.create_cube(
            bm_bp, size=1.0,
            matrix=Matrix.Translation((px, py, belt_z))
            @ Matrix.Rotation(rot_z, 4, 'Z')
            @ Matrix.Diagonal((0.044 * s, 0.010 * s, 0.046 * s, 1.0)),
        )
    parts.append((finalize_mesh_obj("Guard_BeltPlates", bm_bp, mats["bronze"], auto_uv=True), "belt"))

    # Ring of 16 overlapping leather pteruges strips + bronze studs cleanly OUTSIDE crimson tunic!
    bm_pt = bmesh.new()
    bm_studs = bmesh.new()
    n_strips = 16
    for k in range(n_strips):
        a = 2.0 * math.pi * k / n_strips
        ca, sa = math.cos(a), math.sin(a)
        tang = Vector((-sa, ca, 0.0))
        st_rings = []
        strip_w = 0.036 * s
        tip_ctr = None
        for iz in range(6):
            v = iz / 5.0  # 0 at belt -> 1 at hanging tip
            z = lerp(0.955, 0.650, v) * s
            tv = clamp((z - 0.575 * s) / (1.448 * s - 0.575 * s), 0.0, 1.0)
            base_pt = _tunic_point(tv, a, pts, 0.575 * s, 1.448 * s,
                                   skirt_rx=0.218, skirt_ry=0.164, belt_v=0.46,
                                   blouse_amt=0.0, min_clear=0.017, fold_amp=0.008, neck_dip_front=0.036)
            rad = Vector((base_pt.x, base_pt.y - 0.005 * s, 0.0)).normalized()
            ctr = base_pt + rad * (0.018 * s)
            w_loc = strip_w * (0.85 if v > 0.85 else 1.0)
            st_rings.append([ctr - tang * w_loc, ctr, ctr + tang * w_loc])
            if iz == 4:
                tip_ctr = ctr + rad * (0.006 * s)
        add_thick_cloth_shell(bm_pt, st_rings, thickness=0.0075 * s, close_u=False)

        bmesh.ops.create_uvsphere(bm_studs, u_segments=8, v_segments=6, radius=0.0088 * s,
                                  matrix=Matrix.Translation(tip_ctr))

    parts.append((finalize_mesh_obj("Guard_Pteruges", bm_pt, mats["leather_dark"], auto_uv=True), "skirt"))
    parts.append((finalize_mesh_obj("Guard_PterugesStuds", bm_studs, mats["bronze"], auto_uv=True), "skirt"))

    # 5. Sculpted Bronze Galea Helmet (Dome + Brow Ridge + Flared Neck Guard + Cheekguards + Crimson Crest!)
    hc = Vector((0.0, -0.008 * s, 1.635 * s))
    bm_hel = bmesh.new()
    # Helmet dome bowl (reaches ~1.768m crown)
    h_rings = []
    n_hl, n_hs = 14, 28
    for il in range(n_hl):
        u = il / (n_hl - 1)
        phi = lerp(0.14, 0.495 * math.pi, u)
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for j in range(n_hs):
            theta = 2.0 * math.pi * j / n_hs
            ct, st = math.cos(theta), math.sin(theta)
            # Flared protective neck guard at back (st > 0.2, low u)
            neck_flare = smoothstep(0.30, 0.0, u) * smoothstep(0.15, 0.90, st)
            rx = (0.095 + 0.012 * neck_flare) * s
            ry = (0.114 + 0.042 * neck_flare) * s
            rz = 0.130 * s
            z_off = -0.042 * s * neck_flare
            ring.append(hc + Vector((rx * cp * ct, ry * cp * st, rz * sp + z_off)))
        h_rings.append(ring)
    add_thick_cloth_shell(bm_hel, h_rings, thickness=0.007 * s, close_u=True)

    # Reinforced Roman Horizontal Brow Visor Ridge across forehead (-Y)
    brow_arc = []
    for k in range(13):
        ang = lerp(-0.12 * math.pi, -0.88 * math.pi, k / 12.0)
        ca, sa = math.cos(ang), math.sin(ang)
        brow_arc.append(hc + Vector((0.100 * s * ca, 0.122 * s * sa - 0.012 * s * (-sa), 0.036 * s + 0.008 * s * (-sa))))
    tube_along_points(bm_hel, brow_arc, [0.009 * s] * 13, [0.014 * s] * 13, n_seg=8, ref_up=Vector((0, 0, 1)))

    # Hinged Bronze Cheekguards (Bucculae) framing left & right jaws
    for side in (+1, -1):
        ck_rings = []
        for ic in range(7):
            v = ic / 6.0  # 0 at temple hinge -> 1 at lower jaw/chin curve
            z = lerp(0.025, -0.072, v) * s
            y_back = lerp(0.020, -0.008, v) * s
            y_fwd = lerp(-0.042, -0.074, v) * s
            x_base = side * lerp(0.095, 0.064, v ** 1.15) * s
            ck_rings.append([
                hc + Vector((x_base, y_back, z)),
                hc + Vector((x_base + side * 0.006 * s, 0.5 * (y_back + y_fwd), z)),
                hc + Vector((x_base - side * 0.008 * s, y_fwd, z)),
            ])
        add_thick_cloth_shell(bm_hel, ck_rings, thickness=0.005 * s, close_u=False)

    # Bronze Crest Holder Fork on top of crown
    bmesh.ops.create_cone(
        bm_hel, cap_ends=True, cap_tris=False, segments=12,
        radius1=0.014 * s, radius2=0.010 * s, depth=0.026 * s,
        matrix=Matrix.Translation(hc + Vector((0, 0, 0.136 * s))),
    )
    parts.append((finalize_mesh_obj("Guard_GaleaHelmet", bm_hel, mats["bronze"], auto_uv=True), "rigid_Head"))

    # Sweeping Crimson Horsehair Crest (Crista) curving front-to-back along crown (reaches z ≈ 1.82m!)
    bm_cr = bmesh.new()
    cr_rings = []
    n_cl = 16
    for ik in range(n_cl):
        u = ik / (n_cl - 1)  # 0 front above brow -> 1 flowing down back of helmet
        ang = lerp(-0.36 * math.pi, +0.44 * math.pi, u)
        # Base curve on helmet dome -> outer plume ridge reaching ~1.822m at peak!
        y_in = 0.116 * s * math.sin(ang)
        z_in = 0.132 * s * math.cos(ang)
        plume_h = (0.056 * math.sin(u * math.pi) ** 0.72 + 0.012) * s
        # Keep top crest peak cleanly around z ≈ 1.820m (hc.z=1.635 + 0.132 + 0.053 = 1.820m!)
        y_out = y_in + plume_h * math.sin(ang)
        z_out = z_in + plume_h * math.cos(ang)
        # Plume cross-section (narrow base -> thick flared horsehair top ridge)
        w_base = 0.009 * s
        w_mid = 0.022 * s * (0.4 + 0.6 * math.sin(u * math.pi))
        w_top = 0.014 * s * (0.4 + 0.6 * math.sin(u * math.pi))
        cr_rings.append([
            hc + Vector((-w_base, y_in, z_in)),
            hc + Vector((-w_mid, 0.5 * (y_in + y_out), 0.5 * (z_in + z_out))),
            hc + Vector((-w_top, y_out, z_out)),
            hc + Vector((+w_top, y_out, z_out)),
            hc + Vector((+w_mid, 0.5 * (y_in + y_out), 0.5 * (z_in + z_out))),
            hc + Vector((+w_base, y_in, z_in)),
        ])
    add_loft_rings(bm_cr, cr_rings, cap_start=True, cap_end=True, uv_v_scale=2.0)
    parts.append((finalize_mesh_obj("Guard_HelmetCrest", bm_cr, mats["cloth_accent"], subdiv=1), "rigid_Head"))

    # 6. Contoured Bronze Greaves (Ocreae) protecting front of ShinL & ShinR
    for side_name, side in [("L", +1), ("R", -1)]:
        kn = pts[f"knee{side_name}"]
        ak = pts[f"ankle{side_name}"]
        bm_g = bmesh.new()
        g_rings = []
        for ig in range(10):
            v = ig / 9.0  # 0 just above ankle -> 1 sculpted knee cop
            p = ak.lerp(kn, lerp(0.10, 1.04, v))
            calf = gauss(1.0 - v, 0.35, 0.25)
            rx = (lerp(0.044, 0.062, v) + 0.010 * calf) * s
            ry = (lerp(0.048, 0.066, v) + 0.005 * calf) * s
            ring = []
            for j in range(11):
                # Wraps front ~200 deg of shin
                a = lerp(-1.05 * math.pi, +0.05 * math.pi, j / 10.0)
                ca, sa = math.cos(a), math.sin(a)
                # Central vertical bronze ridge down shin
                ridge = 0.008 * s * gauss(ca, 0.0, 0.25) if sa < 0 else 0.0
                ring.append(Vector((p.x + rx * ca, p.y + ry * sa - ridge, p.z)))
            g_rings.append(ring)
        add_thick_cloth_shell(bm_g, g_rings, thickness=0.006 * s, close_u=False)
        parts.append((finalize_mesh_obj(f"Guard_Greave_{side_name}", bm_g, mats["bronze"], auto_uv=True), f"rigid_Shin{side_name}"))

    return parts


def build_guard_watch_spear(spec, pts, mats, arm_obj, rest_info):
    """
    Build the Guard's bronze-tipped Roman watch spear (hasta, ~1.80m total)
    and parent it directly to the HandR bone (parent_type='BONE', parent_bone='HandR')!
    """
    s = pts["s"]
    wrR = pts["wristR"]
    haR = pts["handR"]
    hand_dir = (haR - wrR).normalized()
    # Grip center lies cleanly inside the curled right fingers
    grip_center = wrR + hand_dir * (0.072 * s) + Vector((+0.022 * s, -0.004 * s, 0.0))

    bm = bmesh.new()

    # Material slot 0: Ash wood shaft; 1: Leather grip; 2: Polished Bronze head & butt-cap
    shaft_pts = [Vector((0, 0, lerp(-0.66, 0.72, i / 12.0) * s)) for i in range(13)]
    r_sh = [0.0145 * s] * 13
    tube_along_points(bm, shaft_pts, r_sh, r_sh, n_seg=14, mat_index=0, ref_up=Vector((0, -1, 0)))

    grip_pts = [Vector((0, 0, lerp(-0.11, 0.11, i / 8.0) * s)) for i in range(9)]
    r_gr = [(0.0175 + 0.0012 * (i % 2)) * s for i in range(9)]
    tube_along_points(bm, grip_pts, r_gr, r_gr, n_seg=14, mat_index=1, ref_up=Vector((0, -1, 0)))

    butt_pts = [
        Vector((0, 0, -0.82 * s)),
        Vector((0, 0, -0.78 * s)),
        Vector((0, 0, -0.68 * s)),
        Vector((0, 0, -0.64 * s)),
    ]
    r_bu = [0.0025 * s, 0.0075 * s, 0.0165 * s, 0.0172 * s]
    tube_along_points(bm, butt_pts, r_bu, r_bu, n_seg=12, mat_index=2, ref_up=Vector((0, -1, 0)))

    sock_pts = [
        Vector((0, 0, 0.68 * s)),
        Vector((0, 0, 0.72 * s)),
        Vector((0, 0, 0.76 * s)),
    ]
    tube_along_points(bm, sock_pts, [0.018 * s, 0.016 * s, 0.013 * s],
                      [0.018 * s, 0.016 * s, 0.013 * s], n_seg=12, mat_index=2, ref_up=Vector((0, -1, 0)))

    blade_prof = [
        (0.755, 0.012, 0.010),
        (0.790, 0.027, 0.011),
        (0.835, 0.032, 0.010),
        (0.895, 0.020, 0.007),
        (0.945, 0.007, 0.003),
        (0.965, 0.001, 0.001),
    ]
    b_rings = []
    for zb, bx_w, by_t in blade_prof:
        b_rings.append([
            Vector((0.0,       +bx_w * s, zb * s)),
            Vector((+by_t * s, 0.0,       zb * s)),
            Vector((0.0,       -bx_w * s, zb * s)),
            Vector((-by_t * s, 0.0,       zb * s)),
        ])
    add_loft_rings(bm, b_rings, mat_index=2, cap_start=True, cap_end=True)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True

    me = bpy.data.meshes.new("Guard_WatchSpear")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mats["wood_ash"])
    me.materials.append(mats["leather_dark"])
    me.materials.append(mats["bronze"])

    spear_obj = bpy.data.objects.new("WatchSpear", me)
    bpy.context.scene.collection.objects.link(spear_obj)

    # Compute EXACT world rotation A_idle_HandR applied to HandR in idle(0.0)
    # so that in idle the spear stands tall, stately & upright (+4 deg forward sentinel tilt)!
    idle_pose = eval_clip_pose("idle", 0.0, pts, is_guard=True)
    _apply_anatomical_pose(arm_obj, rest_info, pts, idle_pose)
    bpy.context.view_layer.update()
    pb_hr = arm_obj.pose.bones["HandR"]
    A_idle_hr = pb_hr.matrix.to_3x3() @ rest_info["HandR"]["mat3"].inverted()
    # Reset armature cleanly to rest pose before parenting
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    R_upright = Euler((math.radians(4.0), 0.0, 0.0), 'XYZ').to_matrix()
    R_spear_rest = A_idle_hr.inverted() @ R_upright
    spear_world = Matrix.Translation(grip_center) @ R_spear_rest.to_4x4()

    # Parent directly to HandR bone while preserving exact rest-pose world matrix!
    spear_obj.parent = arm_obj
    spear_obj.parent_type = "BONE"
    spear_obj.parent_bone = "HandR"
    bpy.context.view_layer.update()
    hand_bone = arm_obj.data.bones["HandR"]
    bone_tail_mat = arm_obj.matrix_world @ hand_bone.matrix_local @ Matrix.Translation((0, hand_bone.length, 0))
    spear_obj.matrix_parent_inverse = bone_tail_mat.inverted()
    spear_obj.matrix_world = spear_world

    return spear_obj


# =============================================================================
# PART-AWARE ANALYTICAL SMOOTH SKINNING (ZERO CROSS-BLEED, MAX 4 WEIGHTS)
# =============================================================================

def _assign_weights_to_obj(obj, skin_zone, pts, rest_info):
    """
    Assign smooth, anatomically accurate, normalized vertex weights (max 4 bones/vert)
    to `obj` based on its semantic `skin_zone`. Never fails and never cross-bleeds!
    """
    me = obj.data
    s = pts["s"]
    vgroups = {}

    def get_vg(bname):
        if bname not in vgroups:
            vg = obj.vertex_groups.get(bname)
            if vg is None:
                vg = obj.vertex_groups.new(name=bname)
            vgroups[bname] = vg
        return vgroups[bname]

    def set_w(vi, wdict):
        # Keep top 4 weights and normalize
        items = [(k, v) for k, v in wdict.items() if v > 1e-4]
        items.sort(key=lambda kv: -kv[1])
        items = items[:4]
        tot = sum(v for _, v in items)
        if tot <= 1e-8:
            items = [("Hips", 1.0)]
            tot = 1.0
        for bname, val in items:
            get_vg(bname).add([vi], val / tot, "REPLACE")

    z_hips  = pts["hips"].z
    z_spine = pts["spine"].z
    z_chest = pts["chest"].z
    z_neck  = pts["neck"].z
    z_head  = pts["head"].z
    z_hip_s = pts["hipL"].z
    z_knee  = pts["kneeL"].z
    z_ankle = pts["ankleL"].z

    def torso_weights(co):
        z = co.z
        w = {}
        # Vertical smooth chain Hips -> Spine -> Chest -> Neck -> Head
        if z <= z_spine:
            t = smoothstep(z_hips - 0.04 * s, z_spine + 0.05 * s, z)
            w["Hips"] = 1.0 - t
            w["Spine"] = t
        elif z <= z_chest:
            t = smoothstep(z_spine - 0.04 * s, z_chest + 0.06 * s, z)
            w["Spine"] = 1.0 - t
            w["Chest"] = t
        elif z <= z_neck:
            t = smoothstep(z_neck - 0.06 * s, z_neck + 0.04 * s, z)
            w["Chest"] = 1.0 - t
            w["Neck"] = t
        else:
            t = smoothstep(z_neck + 0.02 * s, z_head + 0.02 * s, z)
            w["Neck"] = 1.0 - t
            w["Head"] = t

        # Subtle clavicle / shoulder pull at far lateral upper torso
        if z > z_chest + 0.08 * s and z < z_neck + 0.04 * s and abs(co.x) > 0.11 * s:
            side_n = "L" if co.x > 0 else "R"
            sh_w = smoothstep(0.11 * s, 0.21 * s, abs(co.x)) * smoothstep(z_chest + 0.08 * s, pts["shoulderL"].z, z) * 0.55
            for k in list(w.keys()):
                w[k] *= (1.0 - sh_w)
            w[f"Shoulder{side_n}"] = sh_w
        return w

    def skirt_weights(co, long_robe=False):
        z = co.z
        if z >= z_hip_s + 0.04 * s:
            return torso_weights(co)
        # Smooth split between Hips, ThighL, ThighR (and ShinL/R if below knee)
        leg_frac = smoothstep(z_hip_s + 0.04 * s, z_hip_s - 0.16 * s, z)
        # Smooth lateral L/R blending across center seam so cloth stretches gracefully between knees
        lr_l = smoothstep(-0.085 * s, +0.085 * s, co.x)
        lr_r = 1.0 - lr_l

        # Keep small Hips anchor near upper waist, full thigh follow below mid-thigh
        w_hips = 1.0 - leg_frac * 0.88
        rem = 1.0 - w_hips

        if long_robe and z < z_knee + 0.08 * s:
            shin_t = smoothstep(z_knee + 0.08 * s, z_knee - 0.14 * s, z)
            w = {
                "Hips": w_hips,
                "ThighL": rem * lr_l * (1.0 - shin_t),
                "ThighR": rem * lr_r * (1.0 - shin_t),
                "ShinL":  rem * lr_l * shin_t,
                "ShinR":  rem * lr_r * shin_t,
            }
        else:
            w = {
                "Hips": w_hips,
                "ThighL": rem * lr_l,
                "ThighR": rem * lr_r,
            }
        return w

    def arm_chain_weights(co, side_name):
        sh = pts[f"shoulder{side_name}"]
        el = pts[f"elbow{side_name}"]
        wr = pts[f"wrist{side_name}"]
        ua_vec = el - sh
        ua_len = ua_vec.length
        ua_dir = ua_vec / ua_len
        fa_vec = wr - el
        fa_len = fa_vec.length
        fa_dir = fa_vec / fa_len

        u_ua = (co - sh).dot(ua_dir) / ua_len
        u_fa = (co - el).dot(fa_dir) / fa_len

        if u_ua < 0.18:
            # Smooth shoulder socket blend: Chest -> Shoulder -> UpperArm
            t1 = smoothstep(-0.18, 0.18, u_ua)
            return {
                "Chest": (1.0 - t1) * 0.35,
                f"Shoulder{side_name}": (1.0 - t1) * 0.65,
                f"UpperArm{side_name}": t1,
            }
        elif u_ua < 0.82:
            return {f"UpperArm{side_name}": 1.0}
        elif u_fa < 0.18:
            # Smooth elbow blend
            t = smoothstep(-0.18, 0.18, u_fa)
            return {f"UpperArm{side_name}": 1.0 - t, f"Forearm{side_name}": t}
        elif u_fa < 0.84:
            return {f"Forearm{side_name}": 1.0}
        else:
            t = smoothstep(0.84, 1.06, u_fa)
            return {f"Forearm{side_name}": 1.0 - t, f"Hand{side_name}": t}

    def leg_chain_weights(co, side_name):
        z = co.z
        if z > z_hip_s - 0.04 * s:
            t = smoothstep(z_hip_s + 0.05 * s, z_hip_s - 0.05 * s, z)
            return {"Hips": 1.0 - t, f"Thigh{side_name}": t}
        elif z > z_knee + 0.06 * s:
            return {f"Thigh{side_name}": 1.0}
        elif z > z_knee - 0.06 * s:
            t = smoothstep(z_knee + 0.06 * s, z_knee - 0.06 * s, z)
            return {f"Thigh{side_name}": 1.0 - t, f"Shin{side_name}": t}
        elif z > z_ankle + 0.04 * s:
            return {f"Shin{side_name}": 1.0}
        else:
            t = smoothstep(z_ankle + 0.04 * s, z_ankle - 0.03 * s, z)
            return {f"Shin{side_name}": 1.0 - t, f"Foot{side_name}": t}

    # Rigid single-evaluation zones
    if skin_zone.startswith("rigid_"):
        tag = skin_zone[6:]
        if tag in ("Head", "HandL", "HandR", "ShinL", "ShinR", "Chest"):
            fixed = {tag: 1.0}
        elif tag in ("HipPropL", "HipPropR"):
            # Rigid waist/hip attachment (keeps scroll straight & coin pouch plump!)
            fixed = {"Hips": 0.65, "Spine": 0.35}
        else:
            fixed = {"Hips": 1.0}
        for vi in range(len(me.vertices)):
            set_w(vi, fixed)
        return

    for vi, vert in enumerate(me.vertices):
        co = vert.co
        if skin_zone == "torso":
            set_w(vi, torso_weights(co))
        elif skin_zone == "head":
            if co.z < z_head + 0.015 * s:
                t = smoothstep(z_neck + 0.03 * s, z_head + 0.015 * s, co.z)
                set_w(vi, {"Neck": 1.0 - t, "Head": t})
            else:
                set_w(vi, {"Head": 1.0})
        elif skin_zone in ("arm_L", "arm_R"):
            set_w(vi, arm_chain_weights(co, skin_zone[-1]))
        elif skin_zone in ("sleeve_L", "sleeve_R"):
            sn = skin_zone[-1]
            sh = pts[f"shoulder{sn}"]
            el = pts[f"elbow{sn}"]
            u = (co - sh).dot((el - sh).normalized()) / (el - sh).length
            t = smoothstep(-0.15, 0.28, u)
            set_w(vi, {"Chest": (1.0 - t) * 0.45, f"Shoulder{sn}": (1.0 - t) * 0.55, f"UpperArm{sn}": t})
        elif skin_zone in ("hand_L", "hand_R"):
            set_w(vi, {f"Hand{skin_zone[-1]}": 1.0})
        elif skin_zone in ("leg_L", "leg_R"):
            set_w(vi, leg_chain_weights(co, skin_zone[-1]))
        elif skin_zone in ("foot_L", "foot_R"):
            sn = skin_zone[-1]
            if co.z > z_ankle + 0.015 * s:
                t = smoothstep(z_ankle + 0.045 * s, z_ankle + 0.010 * s, co.z)
                set_w(vi, {f"Shin{sn}": 1.0 - t, f"Foot{sn}": t})
            else:
                set_w(vi, {f"Foot{sn}": 1.0})
        elif skin_zone == "skirt":
            set_w(vi, skirt_weights(co, long_robe=False))
        elif skin_zone in ("tunic_long", "toga"):
            w = skirt_weights(co, long_robe=True)
            # For toga upper left shoulder bulk, blend gently with ShoulderL
            if skin_zone == "toga" and co.z > z_chest + 0.10 * s and co.x > 0.13 * s:
                sw = smoothstep(0.13 * s, 0.25 * s, co.x) * 0.45
                for k in list(w.keys()):
                    w[k] *= (1.0 - sw)
                w["ShoulderL"] = w.get("ShoulderL", 0.0) + sw
            set_w(vi, w)
        elif skin_zone == "toga_shoulderL":
            sw = smoothstep(0.10 * s, 0.22 * s, co.x)
            set_w(vi, {"Chest": 1.0 - 0.65 * sw, "ShoulderL": 0.45 * sw, "UpperArmL": 0.20 * sw})
        elif skin_zone in ("tunic_short", "exomis"):
            set_w(vi, skirt_weights(co, long_robe=False))
        elif skin_zone == "mantle":
            w = torso_weights(co)
            if abs(co.x) > 0.14 * s and co.z > z_chest + 0.05 * s:
                sn = "L" if co.x > 0 else "R"
                sw = smoothstep(0.14 * s, 0.24 * s, abs(co.x)) * 0.45
                for k in list(w.keys()):
                    w[k] *= (1.0 - sw)
                w[f"Shoulder{sn}"] = w.get(f"Shoulder{sn}", 0.0) + sw
            set_w(vi, w)
        elif skin_zone == "belt":
            t = smoothstep(z_hips, z_spine + 0.05 * s, co.z)
            set_w(vi, {"Hips": 1.0 - t * 0.45, "Spine": t * 0.45})
        elif skin_zone == "lorica_torso":
            # Mostly rigid Chest cuirass, smoother Spine transition only on lower belly plates
            t = smoothstep(z_spine - 0.02 * s, z_chest - 0.02 * s, co.z)
            set_w(vi, {"Spine": (1.0 - t) * 0.65, "Hips": (1.0 - t) * 0.15, "Chest": 0.20 + 0.80 * t})
        elif skin_zone in ("pauldron_L", "pauldron_R"):
            sn = skin_zone[-1]
            sh = pts[f"shoulder{sn}"]
            el = pts[f"elbow{sn}"]
            u = (co - sh).dot((el - sh).normalized()) / (el - sh).length
            t = smoothstep(-0.05, 0.35, u)
            set_w(vi, {"Chest": (1.0 - t) * 0.35, f"Shoulder{sn}": 0.45, f"UpperArm{sn}": 0.20 + t * 0.35})
        else:
            set_w(vi, torso_weights(co))


def join_and_bind_character(char_id, part_list, arm_obj, pts, rest_info):
    """Assign clean weights per part, join all skinned parts into one mesh, and bind to Armature."""
    objs = []
    for obj, zone in part_list:
        _assign_weights_to_obj(obj, zone, pts, rest_info)
        objs.append(obj)

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()

    char_mesh = bpy.context.active_object
    char_mesh.name = f"Mesh_{char_id}"
    char_mesh.data.name = f"MeshData_{char_id}"

    # Verify smooth shading across joined mesh
    for p in char_mesh.data.polygons:
        p.use_smooth = True

    # Parent mesh to Armature with Armature deform modifier
    char_mesh.parent = arm_obj
    mod = char_mesh.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    return char_mesh


# =============================================================================
# 10 PROCEDURAL NLA ANIMATION CLIPS (EXACT WORLD-FRAME FK SOLVER)
# =============================================================================

def _apply_anatomical_pose(arm_obj, rest_info, pts, pose_dict, prev_quats=None):
    """
    Apply a high-level anatomical pose dictionary cleanly to all 20 pose bones!

    pose_dict keys (all angles in degrees; omitted entries default to 0 / neutral):
      - hips_pos: Vector(x, y, z) desired world position of Hips joint
      - Hips, Spine, Chest, Neck, Head: (pitch_fwd, roll_right, yaw_left)
      - ShoulderL/R: (pitch_fwd, elevate_up, protract_fwd)
      - UpperArmL/R: (swing_fwd, abduct_from_vertical, twist_inward)
          NOTE: abduct_from_vertical=0 means arm hangs straight down alongside torso!
                (Rest A-pose is ~29 deg abduction, automatically compensated here!)
      - ForearmL/R: (elbow_bend_fwd, twist_pronation)
          NOTE: elbow_bend_fwd >= 0 bends forearm naturally forward/upward!
      - HandL/R: (wrist_flex, wrist_ulnar, wrist_twist)
      - ThighL/R: (swing_fwd, abduct_out, twist_out)
          NOTE: swing_fwd > 0 lifts thigh FORWARD (hip flexion)!
      - ShinL/R: (knee_bend,)
          NOTE: knee_bend > 0 bends shin BACKWARD (natural knee flexion)!
      - FootL/R: (plantar_down, roll_out)
    """
    s = pts["s"]
    A = {}  # bone_name -> 3x3 world rotation applied relative to bone's rest orientation

    # Compute exact rest abduction angles of A-pose arms so abduct_from_vertical=0 hangs straight down!
    ua_l_vec = (rest_info["UpperArmL"]["tail"] - rest_info["UpperArmL"]["head"]).normalized()
    rest_abduct_ua = math.degrees(math.atan2(ua_l_vec.x, -ua_l_vec.z))  # ~29.4 deg
    fa_l_vec = (rest_info["ForearmL"]["tail"] - rest_info["ForearmL"]["head"]).normalized()
    rest_abduct_fa = math.degrees(math.atan2(fa_l_vec.x, -fa_l_vec.z))  # ~21.8 deg
    # Slight forward elbow bend in rest pose
    rest_fwd_fa = math.degrees(math.atan2(-fa_l_vec.y, -fa_l_vec.z))

    # Root stays fixed at origin (0, 0, 0)
    A["Root"] = Matrix.Identity(3)

    # Hips translation & orientation
    hips_world_pos = pose_dict.get("hips_pos", rest_info["Hips"]["head"].copy())
    hips_delta_w = hips_world_pos - rest_info["Hips"]["head"]
    pb_hips = arm_obj.pose.bones["Hips"]
    pb_hips.location = rest_info["Hips"]["mat3"].inverted() @ hips_delta_w

    hp, hr, hy = pose_dict.get("Hips", (0.0, 0.0, 0.0))
    A["Hips"] = anat_mat(hp, hr, hy)

    # Spine -> Chest -> Neck -> Head
    for bname, parent in [("Spine", "Hips"), ("Chest", "Spine"), ("Neck", "Chest"), ("Head", "Neck")]:
        p, r, y = pose_dict.get(bname, (0.0, 0.0, 0.0))
        A[bname] = A[parent] @ anat_mat(p, r, y)

    # Arms (Left side = +1, Right side = -1)
    for sn, side in [("L", +1), ("R", -1)]:
        # Shoulder (clavicle elevation & protraction)
        sp_f, sh_elev, sh_prot = pose_dict.get(f"Shoulder{sn}", (0.0, 0.0, 0.0))
        # Elevate left (+X) shoulder = rotate around -Y? Check: around +Y, +X -> -Z, so around +Y by -side*elev raises ±X!
        # Using anat_mat: roll_right rotates +Z -> -X, so +X -> +Z! Therefore roll_deg = +side * sh_elev raises shoulder!
        A[f"Shoulder{sn}"] = A["Chest"] @ anat_mat(sp_f, side * sh_elev, -side * sh_prot)

        # UpperArm: swing_fwd > 0 swings arm FORWARD (-Y), abduct > 0 raises arm OUTWARD away from body
        u_fwd, u_abd, u_tw = pose_dict.get(f"UpperArm{sn}", (0.0, 8.0, 0.0))
        # For a hanging limb (-Z):
        #   - Negative pitch (-u_fwd) moves -Z toward -Y (FORWARD)!
        #   - Roll: anat_mat(roll=+deg) rotates -Z toward +X (LEFT)!
        #     So delta_abd = u_abd - rest_abduct_ua -> roll = +side * delta_abd moves limb OUTWARD!
        delta_abd = u_abd - rest_abduct_ua
        # Apply pitch in parent frame, then abduction, then twist
        D_ua = anat_mat(-u_fwd, side * delta_abd, side * u_tw)
        A[f"UpperArm{sn}"] = A[f"Shoulder{sn}"] @ D_ua

        # Forearm: pure natural elbow flexion (always bends forward/upward toward face!)
        # Note: subtract tiny rest abduction difference between UpperArm and Forearm
        f_bend, f_tw = pose_dict.get(f"Forearm{sn}", (10.0, 0.0))
        # Undo rest kink between UA and FA in rest pose (~ -7.6 deg inward)
        kink_abd = rest_abduct_ua - rest_abduct_fa
        D_fa = anat_mat(-(f_bend - rest_fwd_fa), side * kink_abd, side * f_tw)
        A[f"Forearm{sn}"] = A[f"UpperArm{sn}"] @ D_fa

        # Hand
        hw_f, hw_u, hw_t = pose_dict.get(f"Hand{sn}", (0.0, 0.0, 0.0))
        D_ha = anat_mat(-hw_f, side * hw_u, side * hw_t)
        A[f"Hand{sn}"] = A[f"Forearm{sn}"] @ D_ha

    # Legs
    for sn, side in [("L", +1), ("R", -1)]:
        # Thigh: swing_fwd > 0 lifts leg FORWARD (-Y), abduct_out > 0 spreads leg OUTWARD
        t_fwd, t_abd, t_tw = pose_dict.get(f"Thigh{sn}", (0.0, 0.0, 0.0))
        D_th = anat_mat(-t_fwd, side * t_abd, -side * t_tw)
        A[f"Thigh{sn}"] = A["Hips"] @ D_th

        # Shin: knee_bend > 0 bends shin BACKWARD (+Y) — positive X pitch moves -Z -> +Y!
        k_bend = pose_dict.get(f"Shin{sn}", (0.0,))[0]
        D_sh = anat_mat(+k_bend, 0.0, 0.0)
        A[f"Shin{sn}"] = A[f"Thigh{sn}"] @ D_sh

        # Foot: plantar_down > 0 points toes downward; dorsiflex < 0 pulls toes upward
        f_down, f_roll = pose_dict.get(f"Foot{sn}", (0.0, 0.0))
        D_ft = anat_mat(+f_down, side * f_roll, 0.0)
        A[f"Foot{sn}"] = A[f"Shin{sn}"] @ D_ft

    # Convert A[b] -> exact Blender pose_bone.rotation_quaternion via M_basis = M0^T @ A[p]^T @ A[b] @ M0
    new_quats = {}
    for bname in BONE_NAMES:
        pb = arm_obj.pose.bones[bname]
        M0 = rest_info[bname]["mat3"]
        pname = rest_info[bname]["parent"]
        Ap = A[pname] if pname else Matrix.Identity(3)
        M_basis = M0.inverted() @ Ap.inverted() @ A[bname] @ M0
        q = M_basis.to_quaternion().normalized()
        if prev_quats is not None and bname in prev_quats:
            if q.dot(prev_quats[bname]) < 0.0:
                q = -q
        pb.rotation_quaternion = q
        new_quats[bname] = q.copy()

    return new_quats


def _dead_prone_pose(pts, is_guard=False):
    """
    Canonical motionless limp prone pose lying flat along glTF +Z (Blender -Y)
    with hips at y = 0.14m (Blender z = 0.14m). Shared by dead_prone AND collapse end!
    """
    s = pts["s"]
    return {
        "hips_pos": Vector((0.0, 0.0, 0.140)),  # Exact 0.14m height!
        # Pitch Hips +88 deg forward so body lies flat face-down along -Y (glTF +Z)
        "Hips":      (88.0, 0.0, 0.0),
        "Spine":     (2.0,  2.0, 0.0),
        "Chest":     (1.0, -2.0, 0.0),
        "Neck":      (-4.0, 6.0, 26.0),
        "Head":      (-4.0, 8.0, 32.0),  # Cheek resting naturally on marble floor
        "ShoulderL": (8.0,  4.0, 10.0),
        "UpperArmL": (125.0, 38.0, -20.0),  # Sprawled forward/outward flat on floor
        "ForearmL":  (32.0, 0.0),
        "HandL":     (12.0, 0.0, 0.0),
        "ShoulderR": (6.0,  3.0, 8.0),
        # Right arm sprawled cleanly along floor (keeps Guard's spear flat on floor!)
        "UpperArmR": (110.0 if not is_guard else 18.0, 42.0 if not is_guard else 26.0, 15.0),
        "ForearmR":  (28.0 if not is_guard else 18.0, 0.0),
        "HandR":     (10.0, 0.0, 0.0),
        "ThighL":    (-3.0, 8.0, 10.0),
        "ShinL":     (6.0,),
        "FootL":     (38.0, 6.0),   # Toes relaxed flat
        "ThighR":    (-2.0, 11.0, 14.0),
        "ShinR":     (8.0,),
        "FootR":     (42.0, 8.0),
    }


def eval_clip_pose(clip_name, u, pts, is_guard=False):
    """
    Evaluate pose dictionary at normalized phase u in [0, 1].
    For all 9 looping clips, pose(0.0) == pose(1.0) identically!
    """
    s = pts["s"]
    z_hips0 = pts["hips"].z
    w = 2.0 * math.pi * u  # Full loop phase

    # 1. IDLE (2.4s loop): natural breathing, subtle weight shift, gentle head look
    if clip_name == "idle":
        br = math.sin(w)
        sw = math.sin(w)
        lk = math.sin(w + 0.6)
        return {
            "hips_pos": Vector((0.012 * s * sw, 0.0, z_hips0 - 0.006 * s + 0.004 * s * math.cos(2 * w))),
            "Hips":      (1.0, -1.6 * sw, 1.5 * sw),
            "Spine":     (1.5 - 1.2 * br, 1.2 * sw, -1.0 * sw),
            "Chest":     (-1.0 - 2.2 * br, 0.8 * sw, -0.8 * sw),
            "Neck":      (1.0 + 1.0 * br, -0.8 * lk, 3.5 * lk),
            "Head":      (1.5 + 1.4 * math.sin(w - 0.5), 1.5 * lk, 5.5 * lk),
            "ShoulderL": (0.0, 1.8 * br, 0.0),
            "UpperArmL": (3.0 + 1.5 * sw, 7.0 + 1.0 * br, 4.0),
            "ForearmL":  (14.0 + 2.0 * br, 0.0),
            "HandL":     (4.0, 0.0, 0.0),
            "ShoulderR": (0.0, 1.8 * br, 0.0),
            "UpperArmR": (5.0 if is_guard else 3.0 - 1.5 * sw, 9.0 if is_guard else 7.0 + 1.0 * br, 4.0),
            "ForearmR":  (24.0 + 1.5 * br if is_guard else 14.0 + 2.0 * br, 0.0),
            "HandR":     (0.0 if is_guard else 4.0, 0.0, 0.0),
            "ThighL":    (2.5 + 2.0 * sw, 2.0, 3.0),
            "ShinL":     (4.5 + 3.0 * max(0.0, sw),),
            "FootL":     (-2.0, 0.0),
            "ThighR":    (2.5 - 2.0 * sw, 2.0, 3.0),
            "ShinR":     (4.5 + 3.0 * max(0.0, -sw),),
            "FootR":     (-2.0, 0.0),
        }

    # 2. WALK (1.0s loop): grounded bipedal walk with opposite arm swing, hip bounce, knee bend
    if clip_name == "walk":
        c1 = math.cos(w)
        s1 = math.sin(w)
        # Double-frequency vertical bounce: lowest at contact (u=0, 0.5), highest at passing (u=0.25, 0.75)
        bounce = -0.026 * s * math.cos(2.0 * w) - 0.018 * s
        # Leg swing: Left forward at u=0 (c1=+1), Right forward at u=0.5 (c1=-1)
        th_l = 27.0 * c1 + 4.0
        th_r = -27.0 * c1 + 4.0
        # Knee bends strongly during swing-through (L swings at u=0.75 -> s1=-1; R swings at u=0.25 -> s1=+1)
        kn_l = 8.0 + 44.0 * max(0.0, -s1) ** 1.15 + 8.0 * max(0.0, c1)
        kn_r = 8.0 + 44.0 * max(0.0, +s1) ** 1.15 + 8.0 * max(0.0, -c1)
        ft_l = -14.0 * max(0.0, c1) + 18.0 * max(0.0, -c1)
        ft_r = -14.0 * max(0.0, -c1) + 18.0 * max(0.0, c1)

        # Opposite arm swing (Right forward when Left leg forward)
        arm_l = -22.0 * c1 + 2.0
        arm_r = (10.0 + 12.0 * c1) if is_guard else (+22.0 * c1 + 2.0)
        el_l = 16.0 + 18.0 * max(0.0, -c1)
        el_r = (26.0 + 8.0 * max(0.0, c1)) if is_guard else (16.0 + 18.0 * max(0.0, c1))

        return {
            "hips_pos": Vector((0.020 * s * s1, 0.0, z_hips0 + bounce)),
            "Hips":      (5.0, -3.5 * s1, -6.5 * c1),
            "Spine":     (3.0, 2.5 * s1, 4.5 * c1),
            "Chest":     (2.0, 2.0 * s1, 5.5 * c1),
            "Neck":      (-3.0, -1.0 * s1, -2.0 * c1),
            "Head":      (-4.0, -0.8 * s1, -1.5 * c1),
            "ShoulderL": (0.0, 0.0, -3.5 * c1),
            "UpperArmL": (arm_l, 8.0, 4.0),
            "ForearmL":  (el_l, 0.0),
            "HandL":     (4.0, 0.0, 0.0),
            "ShoulderR": (0.0, 0.0, +3.5 * c1),
            "UpperArmR": (arm_r, 10.0 if is_guard else 8.0, 4.0),
            "ForearmR":  (el_r, 0.0),
            "HandR":     (0.0 if is_guard else 4.0, 0.0, 0.0),
            "ThighL":    (th_l, 2.0, 0.0),
            "ShinL":     (kn_l,),
            "FootL":     (ft_l, 0.0),
            "ThighR":    (th_r, 2.0, 0.0),
            "ShinR":     (kn_r,),
            "FootR":     (ft_r, 0.0),
        }

    # 3. SOAK (2.4s loop): seated in pool water (hips ~0.48m), knees bent forward, arms resting loosely on ledge/water
    if clip_name == "soak":
        br = math.sin(w)
        sw = math.sin(w + 0.4)
        return {
            "hips_pos": Vector((0.008 * s * sw, 0.02 * s, 0.480 + 0.006 * br)),  # Exact ~0.48m!
            "Hips":      (-6.0, 1.2 * sw, 0.0),
            "Spine":     (-4.0 - 1.5 * br, 1.5 * sw, 1.0 * sw),
            "Chest":     (-4.0 - 2.5 * br, 1.2 * sw, 1.5 * sw),
            "Neck":      (-3.0 + 1.5 * br, -3.5 * sw, 6.0 * sw),
            "Head":      (-4.0 + 2.0 * math.sin(w - 0.5), -4.5 * sw, 9.0 * sw),
            # Arms resting wide and relaxed forward on pool ledge / floating near water surface
            "ShoulderL": (2.0, 4.0 + 2.0 * br, 2.0),
            "UpperArmL": (28.0 + 2.0 * br, 38.0 + 3.0 * br, -8.0),
            "ForearmL":  (52.0 - 3.0 * br, 0.0),
            "HandL":     (-12.0, 0.0, 0.0),
            "ShoulderR": (2.0, 4.0 + 2.0 * br, 2.0),
            "UpperArmR": (28.0 + 2.0 * br, 38.0 + 3.0 * br, -8.0),
            "ForearmR":  (52.0 - 3.0 * br, 0.0),
            "HandR":     (-12.0, 0.0, 0.0),
            # Thighs forward & relaxed outward, knees bent so feet rest on pool floor
            "ThighL":    (76.0, 14.0, 8.0),
            "ShinL":     (76.0,),
            "FootL":     (8.0, 0.0),
            "ThighR":    (76.0, 14.0, 8.0),
            "ShinR":     (76.0,),
            "FootR":     (8.0, 0.0),
        }

    # 4. LOUNGE (2.6s loop): reclined seated on marble bench (hips ~0.52m), leaning back, arms on thighs/bench
    if clip_name == "lounge":
        br = math.sin(w)
        lk = math.sin(w - 0.3)
        return {
            "hips_pos": Vector((0.0, 0.03 * s, 0.520 + 0.004 * br)),  # Exact ~0.52m!
            "Hips":      (-10.0, 0.8 * lk, 0.0),
            "Spine":     (-6.0 - 1.2 * br, 1.0 * lk, 0.0),
            "Chest":     (-5.0 - 2.0 * br, 1.0 * lk, 1.2 * lk),
            "Neck":      (7.0 + 1.0 * br, -1.5 * lk, 4.0 * lk),
            "Head":      (8.0 + 1.5 * math.sin(w + 0.4), -2.0 * lk, 6.5 * lk),
            # Arms resting comfortably forward on thighs / marble bench
            "ShoulderL": (4.0, 1.5 * br, 3.0),
            "UpperArmL": (26.0 + 1.5 * br, 14.0, -8.0),
            "ForearmL":  (44.0 - 2.0 * br, 0.0),
            "HandL":     (-14.0, 0.0, 0.0),
            "ShoulderR": (4.0, 1.5 * br, 3.0),
            "UpperArmR": (26.0 + 1.5 * br, 14.0, -8.0),
            "ForearmR":  (44.0 - 2.0 * br, 0.0),
            "HandR":     (-14.0, 0.0, 0.0),
            "ThighL":    (82.0, 8.0, 4.0),
            "ShinL":     (80.0,),
            "FootL":     (4.0, 0.0),
            "ThighR":    (82.0, 8.0, 4.0),
            "ShinR":     (80.0,),
            "FootR":     (4.0, 0.0),
        }

    # 5. SWEAT_COUGH (1.6s loop): hunched in extreme heat, right hand wiping brow / covering mouth, cough spasms
    if clip_name == "sweat_cough":
        # Two sharp cough spasms around u=0.22 and u=0.44, then wiping brow around u=0.75
        spasm = (
            math.exp(-((u - 0.22) / 0.065) ** 2)
            + 0.85 * math.exp(-((u - 0.44) / 0.070) ** 2)
        )
        wipe = math.exp(-((u - 0.76) / 0.14) ** 2)
        heave = math.sin(w)
        return {
            "hips_pos": Vector((0.0, 0.015 * s, z_hips0 - 0.048 * s - 0.018 * s * spasm)),
            "Hips":      (8.0 + 4.0 * spasm, 0.0, 0.0),
            "Spine":     (12.0 + 7.0 * spasm + 2.0 * heave, 2.0 * wipe, -3.0 * wipe),
            "Chest":     (10.0 + 9.0 * spasm + 3.0 * heave, 2.0 * wipe, -4.0 * wipe),
            "Neck":      (6.0 + 7.0 * spasm - 6.0 * wipe, 0.0, 3.0 * wipe),
            "Head":      (8.0 + 10.0 * spasm - 8.0 * wipe, 3.0 * wipe, 5.0 * math.sin(w)),
            # Left arm braced inward near chest/stomach
            "ShoulderL": (6.0, 4.0 * spasm, 8.0),
            "UpperArmL": (26.0 + 6.0 * spasm, 6.0, -20.0),
            "ForearmL":  (58.0 + 12.0 * spasm, 0.0),
            "HandL":     (10.0, 0.0, 0.0),
            # Right arm raised INWARD directly to mouth during cough spasms & sweeping across forehead during wipe!
            "ShoulderR": (10.0, 10.0 + 8.0 * wipe, 14.0),
            "UpperArmR": (78.0 + 18.0 * wipe + 6.0 * spasm, 4.0 + 8.0 * wipe, -32.0 - 8.0 * spasm),
            "ForearmR":  (112.0 + 10.0 * spasm - 8.0 * wipe, 0.0),
            "HandR":     (16.0 * math.sin(w * 2.0), 0.0, 0.0),
            "ThighL":    (18.0 + 4.0 * spasm, 4.0, 3.0),
            "ShinL":     (26.0 + 6.0 * spasm,),
            "FootL":     (-8.0, 0.0),
            "ThighR":    (18.0 + 4.0 * spasm, 4.0, 3.0),
            "ShinR":     (26.0 + 6.0 * spasm,),
            "FootR":     (-8.0, 0.0),
        }

    # 6. STAGGER (1.8s loop): disoriented heatstroke/poison wobble, buckling knees, arms reaching out for balance
    if clip_name == "stagger":
        s1 = math.sin(w)
        c1 = math.cos(w)
        s2 = math.sin(2.0 * w)
        drop = -0.052 * s - 0.020 * s * abs(s1)
        return {
            "hips_pos": Vector((0.062 * s * s1, -0.020 * s * c1, z_hips0 + drop)),
            "Hips":      (9.0 + 3.0 * c1, 9.0 * s1, 7.0 * c1),
            "Spine":     (10.0 + 4.0 * s2, 9.0 * s1, -6.0 * c1),
            "Chest":     (9.0 + 4.0 * c1, 10.0 * s1, -8.0 * c1),
            "Neck":      (8.0 + 6.0 * math.sin(w + 1.0), -11.0 * s1, 10.0 * c1),
            "Head":      (10.0 + 8.0 * math.sin(w + 1.4), -13.0 * s1, 14.0 * c1),
            # Arms reaching out clumsily for balance
            "ShoulderL": (4.0, 10.0 - 6.0 * s1, 8.0),
            "UpperArmL": (48.0 + 18.0 * c1, 36.0 - 12.0 * s1, -8.0),
            "ForearmL":  (36.0 + 16.0 * math.sin(w + 0.5), 0.0),
            "HandL":     (-12.0, 0.0, 0.0),
            "ShoulderR": (4.0, 10.0 + 6.0 * s1, 8.0),
            "UpperArmR": (48.0 - 18.0 * c1, 36.0 + 12.0 * s1, -8.0),
            "ForearmR":  (36.0 - 16.0 * math.sin(w + 0.5), 0.0),
            "HandR":     (-12.0, 0.0, 0.0),
            # Asymmetric buckling knees keeping both sandals cleanly grounded on floor
            "ThighL":    (22.0 + 14.0 * max(0.0, s1), 7.0, 4.0),
            "ShinL":     (32.0 + 24.0 * max(0.0, s1),),
            "FootL":     (-10.0, 0.0),
            "ThighR":    (22.0 + 14.0 * max(0.0, -s1), 7.0, 4.0),
            "ShinR":     (32.0 + 24.0 * max(0.0, -s1),),
            "FootR":     (-10.0, 0.0),
        }

    # 7. PANIC_RUN (0.65s loop): frantic fast sprint leaning forward, pumping/flailing arms in terror
    if clip_name == "panic_run":
        c1 = math.cos(w)
        s1 = math.sin(w)
        bounce = -0.042 * s * math.cos(2.0 * w) - 0.035 * s
        th_l = 52.0 * c1 + 14.0
        th_r = -52.0 * c1 + 14.0
        kn_l = 16.0 + 78.0 * max(0.0, -s1) ** 0.9 + 18.0 * max(0.0, c1)
        kn_r = 16.0 + 78.0 * max(0.0, +s1) ** 0.9 + 18.0 * max(0.0, -c1)
        ft_l = -18.0 * max(0.0, c1) + 28.0 * max(0.0, -c1)
        ft_r = -18.0 * max(0.0, -c1) + 28.0 * max(0.0, c1)

        return {
            "hips_pos": Vector((0.025 * s * s1, -0.02 * s, z_hips0 + bounce)),
            "Hips":      (14.0, -5.0 * s1, -12.0 * c1),
            "Spine":     (10.0, 3.5 * s1, 8.0 * c1),
            "Chest":     (9.0,  3.5 * s1, 10.0 * c1),
            "Neck":      (-8.0, 0.0, -4.0 * c1),
            "Head":      (-10.0, 4.0 * s1, 12.0 * math.sin(w * 1.0 + 0.3)),  # Glancing in terror
            # Frantic high pumping / flailing arms
            "ShoulderL": (6.0, 12.0, -6.0 * c1),
            "UpperArmL": (-48.0 * c1 + 26.0, 28.0 + 10.0 * abs(s1), 8.0),
            "ForearmL":  (88.0 + 20.0 * max(0.0, -c1), 0.0),
            "HandL":     (-14.0, 0.0, 0.0),
            "ShoulderR": (6.0, 12.0, +6.0 * c1),
            "UpperArmR": (+48.0 * c1 + 26.0, 28.0 + 10.0 * abs(s1), 8.0),
            "ForearmR":  (88.0 + 20.0 * max(0.0, +c1), 0.0),
            "HandR":     (-14.0, 0.0, 0.0),
            "ThighL":    (th_l, 4.0, 0.0),
            "ShinL":     (kn_l,),
            "FootL":     (ft_l, 0.0),
            "ThighR":    (th_r, 4.0, 0.0),
            "ShinR":     (kn_r,),
            "FootR":     (ft_r, 0.0),
        }

    # 8. COLLAPSE (1.0s non-loop): dramatic crumple from standing down onto the floor prone!
    if clip_name == "collapse":
        # Multi-keyframe smooth dramatic fall ending IDENTICALLY at _dead_prone_pose!
        p_stand = eval_clip_pose("idle", 0.0, pts, is_guard=is_guard)
        p_buck = {
            "hips_pos": Vector((0.02 * s, 0.02 * s, 0.66 * s)),
            "Hips":      (22.0, 6.0, 0.0),
            "Spine":     (18.0, 4.0, 0.0),
            "Chest":     (16.0, 4.0, 0.0),
            "Neck":      (12.0, 0.0, 8.0),
            "Head":      (14.0, 4.0, 10.0),
            "ShoulderL": (8.0, 12.0, 12.0),
            "UpperArmL": (58.0, 24.0, 20.0),
            "ForearmL":  (82.0, 0.0),
            "HandL":     (10.0, 0.0, 0.0),
            "ShoulderR": (8.0, 12.0, 12.0),
            "UpperArmR": (52.0, 28.0, 18.0),
            "ForearmR":  (74.0, 0.0),
            "HandR":     (10.0, 0.0, 0.0),
            "ThighL":    (46.0, 6.0, 4.0),
            "ShinL":     (76.0,),
            "FootL":     (18.0, 0.0),
            "ThighR":    (38.0, 8.0, 6.0),
            "ShinR":     (68.0,),
            "FootR":     (18.0, 0.0),
        }
        p_knees = {
            "hips_pos": Vector((0.01 * s, 0.01 * s, 0.34 * s)),
            "Hips":      (58.0, 4.0, 0.0),
            "Spine":     (14.0, 3.0, 0.0),
            "Chest":     (10.0, 2.0, 0.0),
            "Neck":      (4.0,  4.0, 16.0),
            "Head":      (2.0,  6.0, 20.0),
            "ShoulderL": (10.0, 8.0, 12.0),
            "UpperArmL": (92.0, 34.0, -8.0),
            "ForearmL":  (42.0, 0.0),
            "HandL":     (8.0,  0.0, 0.0),
            "ShoulderR": (10.0, 8.0, 10.0),
            "UpperArmR": (84.0 if not is_guard else 30.0, 36.0, 10.0),
            "ForearmR":  (38.0 if not is_guard else 28.0, 0.0),
            "HandR":     (8.0,  0.0, 0.0),
            "ThighL":    (22.0, 8.0, 6.0),
            "ShinL":     (54.0,),
            "FootL":     (34.0, 4.0),
            "ThighR":    (18.0, 10.0, 8.0),
            "ShinR":     (48.0,),
            "FootR":     (34.0, 6.0),
        }
        p_dead = _dead_prone_pose(pts, is_guard=is_guard)

        def blend_poses(pa, pb, t):
            t_s = t * t * (3.0 - 2.0 * t)
            out = {"hips_pos": pa["hips_pos"].lerp(pb["hips_pos"], t_s)}
            for k in pb:
                if k == "hips_pos":
                    continue
                va = pa[k]
                vb = pb[k]
                out[k] = tuple(lerp(va[i], vb[i], t_s) for i in range(len(vb)))
            return out

        if u <= 0.25:
            return blend_poses(p_stand, p_buck, u / 0.25)
        elif u <= 0.58:
            return blend_poses(p_buck, p_knees, (u - 0.25) / 0.33)
        elif u <= 0.88:
            return blend_poses(p_knees, p_dead, (u - 0.58) / 0.30)
        else:
            # Brief dampened settle into final limp prone pose (0.88..1.00)
            st = (u - 0.88) / 0.12
            bounce_z = 0.014 * math.sin(st * math.pi) * (1.0 - st)
            out = dict(p_dead)
            out["hips_pos"] = p_dead["hips_pos"] + Vector((0.0, 0.0, bounce_z))
            return out

    # 9. DEAD_PRONE (0.5s loop): motionless limp prone body lying flat along glTF +Z (hips y ~ 0.14m)
    if clip_name == "dead_prone":
        return _dead_prone_pose(pts, is_guard=is_guard)

    # 10. WORK_CHORE (1.4s loop): leaning forward with rhythmic sweeping/scrubbing/gesturing strokes
    if clip_name == "work_chore":
        sw = math.sin(w)
        cw = math.cos(w)
        return {
            "hips_pos": Vector((0.018 * s * sw, -0.015 * s, z_hips0 - 0.042 * s + 0.010 * s * cw)),
            "Hips":      (10.0 + 3.0 * cw, -2.5 * sw, 6.0 * sw),
            "Spine":     (11.0 + 3.5 * cw, 2.0 * sw, 8.0 * sw),
            "Chest":     (10.0 + 4.0 * cw, 2.5 * sw, 11.0 * sw),
            "Neck":      (4.0 - 2.0 * cw, -1.5 * sw, -6.0 * sw),
            "Head":      (8.0 - 3.0 * cw, -2.0 * sw, -8.0 * sw),
            # Left arm supporting/counter-sweeping forward
            "ShoulderL": (8.0, 4.0, 8.0 - 5.0 * sw),
            "UpperArmL": (46.0 - 16.0 * sw + 8.0 * cw, 16.0 - 6.0 * sw, 16.0 + 8.0 * sw),
            "ForearmL":  (54.0 + 14.0 * cw, 0.0),
            "HandL":     (10.0 * sw, 0.0, 0.0),
            # Right arm leading vigorous sweeping / scrubbing / gesturing arcs
            "ShoulderR": (10.0, 5.0, 10.0 + 6.0 * sw),
            "UpperArmR": (54.0 + 22.0 * sw + 10.0 * cw, 18.0 + 8.0 * sw, 20.0 - 10.0 * sw),
            "ForearmR":  (58.0 - 18.0 * cw, 0.0),
            "HandR":     (-12.0 * sw, 0.0, 0.0),
            # Slight athletic grounded work stance
            "ThighL":    (16.0 + 3.0 * cw, 6.0, 4.0),
            "ShinL":     (22.0 + 4.0 * cw,),
            "FootL":     (-6.0, 0.0),
            "ThighR":    (16.0 - 3.0 * cw, 6.0, 4.0),
            "ShinR":     (22.0 - 4.0 * cw,),
            "FootR":     (-6.0, 0.0),
        }

    raise ValueError(f"Unknown clip: {clip_name}")


def bake_all_nla_animations(arm_obj, rest_info, pts, is_guard=False):
    """Create all 10 named animation Actions and push each to its own isolated NLA Track."""
    bpy.context.scene.render.fps = FPS
    arm_obj.animation_data_create()
    # Disable NLA evaluation while authoring individual actions so tracks never interfere!
    arm_obj.animation_data.use_nla = False

    tracks = []
    for clip_name, duration_s, is_loop in ANIMATION_SPECS:
        n_frames = int(round(duration_s * FPS))
        act = bpy.data.actions.new(name=clip_name)
        arm_obj.animation_data.action = act

        # Reset all pose bones before authoring
        for pb in arm_obj.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)

        prev_quats = None
        for f in range(n_frames + 1):
            u = f / float(n_frames)
            pose_dict = eval_clip_pose(clip_name, u, pts, is_guard=is_guard)
            prev_quats = _apply_anatomical_pose(arm_obj, rest_info, pts, pose_dict, prev_quats=prev_quats)

            # Keyframe Hips translation + all 20 bones' quaternion rotations
            pb_hips = arm_obj.pose.bones["Hips"]
            pb_hips.keyframe_insert(data_path="location", frame=f)
            for bname in BONE_NAMES:
                pb = arm_obj.pose.bones[bname]
                pb.keyframe_insert(data_path="rotation_quaternion", frame=f)

        # Use LINEAR interpolation between dense 20Hz samples to avoid overshoot ringing
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

        # Push down into its own NLA track named identically to clip_name
        trk = arm_obj.animation_data.nla_tracks.new()
        trk.name = clip_name
        strip = trk.strips.new(clip_name, 0, act)
        strip.name = clip_name
        strip.frame_start = 0.0
        strip.frame_end = float(n_frames)
        trk.mute = True
        tracks.append(trk)
        arm_obj.animation_data.action = None

    # Reset pose to rest and enable all NLA tracks cleanly for glTF export
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)

    for trk in tracks:
        trk.mute = False
    arm_obj.animation_data.use_nla = True


# =============================================================================
# GLB VERIFICATION INSPECTOR (DIRECT BINARY + JSON CHUNK PARSER)
# =============================================================================

def inspect_glb(filepath):
    """Parse exported .glb binary directly to verify clips, bones, triangles, bounds & facing."""
    size_kb = os.path.getsize(filepath) / 1024.0
    with open(filepath, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        assert magic == b"glTF", f"Invalid GLB magic in {filepath}"
        clen, ctype = struct.unpack("<II", f.read(8))
        assert ctype == 0x4E4F534A, "First chunk is not JSON"
        g = json.loads(f.read(clen))
        blen, btype = struct.unpack("<II", f.read(8))
        bin_data = f.read(blen)

    # Triangle count & bounds + direct anatomical facing check (+Z toes & nose in glTF Y-up)
    total_tris = 0
    gmin = [1e9, 1e9, 1e9]
    gmax = [-1e9, -1e9, -1e9]
    has_uv = True
    foot_min_z, foot_max_z = 1e9, -1e9
    head_min_z, head_max_z = 1e9, -1e9

    for m in g.get("meshes", []):
        for prim in m.get("primitives", []):
            if "TEXCOORD_0" not in prim.get("attributes", {}):
                has_uv = False
            if "indices" in prim:
                total_tris += g["accessors"][prim["indices"]]["count"] // 3
            else:
                pos_acc = g["accessors"][prim["attributes"]["POSITION"]]
                total_tris += pos_acc["count"] // 3

    for node in g.get("nodes", []):
        if "mesh" in node and "skin" in node:
            m = g["meshes"][node["mesh"]]
            for prim in m["primitives"]:
                acc = g["accessors"][prim["attributes"]["POSITION"]]
                if "min" in acc and "max" in acc:
                    for k in range(3):
                        gmin[k] = min(gmin[k], acc["min"][k])
                        gmax[k] = max(gmax[k], acc["max"][k])
                # Unpack vertex positions to verify foot toes (+Z) and face nose (+Z)
                bv = g["bufferViews"][acc["bufferView"]]
                off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
                stride = bv.get("byteStride", 12)
                for i in range(acc["count"]):
                    vx, vy, vz = struct.unpack_from("<3f", bin_data, off + i * stride)
                    if vy < 0.08:
                        if vz < foot_min_z:
                            foot_min_z = vz
                        if vz > foot_max_z:
                            foot_max_z = vz
                    elif 1.54 < vy < 1.70:
                        if vz < head_min_z:
                            head_min_z = vz
                        if vz > head_max_z:
                            head_max_z = vz

    anims = []
    for a in g.get("animations", []):
        max_t = 0.0
        for smp in a.get("samplers", []):
            acc = g["accessors"][smp["input"]]
            if "max" in acc:
                max_t = max(max_t, acc["max"][0])
        anims.append((a["name"], round(max_t, 3)))

    skins = g.get("skins", [])
    joint_names = []
    if skins:
        joint_names = [g["nodes"][ji]["name"] for ji in skins[0]["joints"]]

    # Verify HandR child node if WatchSpear exists
    handr_children = []
    for n in g.get("nodes", []):
        if n.get("name") == "HandR":
            handr_children = [g["nodes"][ci].get("name") for ci in n.get("children", [])]

    facing_ok = (foot_max_z > 0.14 and foot_max_z > abs(foot_min_z) and head_max_z > 0.095)

    return {
        "file": os.path.basename(filepath),
        "size_kb": round(size_kb, 1),
        "tris": total_tris,
        "has_uv": has_uv,
        "skins": len(skins),
        "joints": len(joint_names),
        "joint_names": joint_names,
        "handr_children": handr_children,
        "anims": anims,
        "bbox_min": [round(x, 3) for x in gmin],
        "bbox_max": [round(x, 3) for x in gmax],
        "height": round(gmax[1] - gmin[1], 3),
        "foot_z": (round(foot_min_z, 3), round(foot_max_z, 3)),
        "head_z": (round(head_min_z, 3), round(head_max_z, 3)),
        "facing_ok": facing_ok,
    }


# =============================================================================
# MAIN CHARACTER PIPELINE
# =============================================================================

def generate_character(spec):
    """Build, rig, animate, export, and verify one Roman character .glb."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS

    textures = build_shared_textures()
    mats = build_character_materials(spec, textures)
    pts = compute_rig_points(spec)
    arm_obj, rest_info = build_armature(pts)

    # 1. Build sculpted anatomical body parts
    parts = []
    parts.append((build_torso_and_neck(spec, pts, mats), "torso"))
    parts.extend(build_head_and_face(spec, pts, mats))
    parts.extend(build_hair_and_beard(spec, pts, mats))
    parts.extend(build_arms_and_hands(spec, pts, mats))
    parts.extend(build_legs_feet_and_sandals(spec, pts, mats))

    # 2. Build Roman costume & accessories
    costume = spec["costume"]
    if costume == "plebeian_wrap":
        parts.extend(build_plebeian_costume(spec, pts, mats))
    elif costume == "merchant_tunic":
        parts.extend(build_merchant_costume(spec, pts, mats))
    elif costume == "senator_toga":
        parts.extend(build_senator_costume(spec, pts, mats))
    elif costume == "gaius_architect":
        parts.extend(build_gaius_costume(spec, pts, mats))
    elif costume == "servus_exomis":
        parts.extend(build_servus_costume(spec, pts, mats))
    elif costume == "guard_lorica":
        parts.extend(build_guard_costume(spec, pts, mats))

    # 3. Assign part-aware smooth vertex weights, join, and bind to Armature
    char_mesh = join_and_bind_character(spec["id"], parts, arm_obj, pts, rest_info)

    # 4. For Guard, build bronze-tipped watch spear parented directly to HandR bone
    export_objs = [arm_obj, char_mesh]
    is_guard = (costume == "guard_lorica")
    if is_guard:
        spear_obj = build_guard_watch_spear(spec, pts, mats, arm_obj, rest_info)
        export_objs.append(spear_obj)

    # 5. Bake all 10 named NLA animation tracks
    bake_all_nla_animations(arm_obj, rest_info, pts, is_guard=is_guard)

    # 6. Export clean .glb with all 10 NLA tracks & skinning
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, spec["filename"])
    bpy.ops.object.select_all(action="DESELECT")
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj

    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_nla_strips=True,
        export_nla_strips_merged_animation_name="",
        export_force_sampling=True,
        export_skins=True,
        export_materials="EXPORT",
        export_rest_position_armature=True,
        export_optimize_animation_size=True,
    )

    return inspect_glb(out_path)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    results = []
    expected_anims = [a[0] for a in ANIMATION_SPECS]

    for spec in CHARACTER_SPECS:
        print(f"\n=== Building {spec['filename']} ({spec['id']}) ===")
        info = generate_character(spec)
        results.append(info)

        # Strict verification assertions
        anim_names = [a[0] for a in info["anims"]]
        missing = [n for n in expected_anims if n not in anim_names]
        assert not missing, f"{info['file']} missing animations: {missing}"
        assert info["skins"] >= 1, f"{info['file']} missing skin!"
        assert info["joints"] == len(BONE_NAMES), f"{info['file']} expected {len(BONE_NAMES)} joints, got {info['joints']}"
        assert info["has_uv"], f"{info['file']} missing UVs!"
        assert info["facing_ok"], f"{info['file']} facing check failed! foot_z={info['foot_z']}, head_z={info['head_z']}"

        print(
            f"  OK: {info['file']} | {info['size_kb']} KB | {info['tris']} tris | "
            f"H={info['height']}m | bbox={info['bbox_min']}..{info['bbox_max']} | "
            f"footZ={info['foot_z']} noseZ={info['head_z'][1]:+.3f} | "
            f"joints={info['joints']} | anims={len(info['anims'])} | "
            f"HandR_children={info['handr_children']}"
        )

    print("\n" + "=" * 95)
    print("SUMMARY — THERMAE IMPERIUM ROMAN CHARACTER SUITE")
    print("=" * 95)
    for r in results:
        an_str = ", ".join(f"{n}({t}s)" for n, t in r["anims"])
        print(
            f"{r['file']:<20} {r['size_kb']:>7.1f} KB | {r['tris']:>6} tris | "
            f"H={r['height']:.3f}m | Z=[{r['bbox_min'][2]:+.3f}, {r['bbox_max'][2]:+.3f}] (+Z fwd) | "
            f"clips={len(r['anims'])}"
        )
        print(f"   clips: {an_str}")


if __name__ == "__main__":
    main()
