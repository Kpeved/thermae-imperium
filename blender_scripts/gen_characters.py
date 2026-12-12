#!/usr/bin/env python3
"""
Photorealistic Rigged & Animated Roman Character Generator for
"Bathkeeper of Rome (Thermae Imperium)" — Blender 4.0+

Generates 6 anatomically sculpted, photorealistic PBR-textured, 20-bone armature-rigged
and 10-clip NLA-animated Roman character .glb files into:
  /home/antigravity/thermae-imperium/public/assets/models/

Characters:
  1. char_plebeian.glb (~1.76m) - Everyday Roman citizen bather in draped woven cream bath wrap
  2. char_merchant.glb (~1.78m) - Saffron-ochre wool tunic, wine clavi, leather belt & coin pouch
  3. char_senator.glb  (~1.80m) - Senator Crassus in ivory wool toga praetexta + Tyrian purple + gold ring
  4. char_gaius.glb    (~1.78m) - Gaius the Imperial Architect in slate-blue tunic, cream pallium, scroll & bronze fibula
  5. char_servus.glb   (~1.72m) - Servus Helper in one-shoulder coarse oatmeal exomis & dark umber apron
  6. char_guard.glb    (~1.82m) - Roman City Watch in crimson tunic, lorica segmentata steel armor,
                                  pteruges, hammered bronze galea helmet, greaves & watch spear

Coordinate convention:
  - Origin at floor between feet (0, 0, 0)
  - Character faces -Y in Blender -> +Z in glTF (export_yup=True)
  - Character's LEFT is +X, RIGHT is -X
"""

import os
import sys
import math
import json
import struct
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

# =============================================================================
# GLOBAL CONSTANTS
# =============================================================================

OUTPUT_DIR = "/home/antigravity/thermae-imperium/public/assets/models"
TEX_DIR = "/home/antigravity/thermae-imperium/public/assets/textures"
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

# Exact calibrated UV landmarks (Blender UV: u=0 left/char-R, v=0 bottom/neck)
# measured directly from the 512x512 frontal orthographic photorealistic face sets
FACE_LANDMARKS = {
    "face_citizen": {
        "du_eye": 0.133,
        "du_edge": 0.295,  # Strictly inside the 2D painted ears
        "v_chin": 0.145,
        "v_mouth": 0.335,
        "v_nose": 0.468,
        "v_eye": 0.620,
        "v_brow": 0.680,
        "v_hair": 0.885,
        "skin_match_gain": (1.00, 0.96, 1.03),
        "has_beard": False,
        "ear_uv": (0.835, 0.975, 0.415, 0.635),  # Exact left ear crop in portrait
    },
    "face_merchant": {
        "du_eye": 0.118,
        "du_edge": 0.244,  # Strictly inside the 2D painted ears
        "v_chin": 0.165,
        "v_mouth": 0.352,
        "v_nose": 0.468,
        "v_eye": 0.620,
        "v_brow": 0.678,
        "v_hair": 0.860,
        "skin_match_gain": (1.00, 0.96, 0.99),
        "has_beard": True,
        "ear_uv": (0.755, 0.822, 0.435, 0.630),
    },
    "face_elder": {
        "du_eye": 0.110,
        "du_edge": 0.240,  # Strictly inside the 2D painted ears
        "v_chin": 0.162,
        "v_mouth": 0.332,
        "v_nose": 0.438,
        "v_eye": 0.562,
        "v_brow": 0.618,
        "v_hair": 0.800,
        "skin_match_gain": (1.05, 1.01, 1.07),
        "has_beard": True,
        "ear_uv": (0.755, 0.820, 0.390, 0.575),
    },
}

# Shared canonical 3D head landmarks (meters relative to head center hc, divided by s)
# Aspect ratios match real adult male anatomy AND all 3 photorealistic portraits (~1.00x)
HEAD_LM = {
    "x_eye":       0.0315,
    "lz_crown":    +0.114,
    "lz_hairline": +0.071,
    "lz_brow":     +0.024,
    "lz_eye":      +0.008,
    "lz_nose_tip": -0.028,
    "lz_mouth":    -0.058,
    "lz_chin":     -0.106,
    "lz_neck_bot": -0.132,
    "az_face":     1.25,
    "u_face_half": 0.36,
}

CHARACTER_SPECS = [
    {
        "filename": "char_plebeian.glb",
        "id": "Plebeian",
        "body_height": 1.76,
        "broadness": 1.00,
        "waist_scale": 0.98,
        "chest_scale": 1.04,
        "face_set": "face_citizen",
        "complexion_tint": (1.00, 1.00, 1.00),
        "hair_color": (0.14, 0.095, 0.068),
        "hair_highlight": (0.25, 0.175, 0.125),
        "hair_grey_mix": 0.0,
        "hair_style": "caesar_curls",
        "jaw_width": 1.00,
        "nose_hook": 0.95,
        "brow_strength": 1.00,
        "chin_fullness": 0.0,
        "costume": "plebeian_wrap",
    },
    {
        "filename": "char_merchant.glb",
        "id": "Merchant",
        "body_height": 1.78,
        "broadness": 1.05,
        "waist_scale": 1.13,
        "chest_scale": 1.05,
        "face_set": "face_merchant",
        "complexion_tint": (1.01, 0.99, 0.97),
        "hair_color": (0.09, 0.065, 0.048),
        "hair_highlight": (0.19, 0.14, 0.10),
        "hair_grey_mix": 0.04,
        "hair_style": "curly_full",
        "jaw_width": 1.04,
        "nose_hook": 1.08,
        "brow_strength": 1.06,
        "chin_fullness": 0.35,
        "costume": "merchant_tunic",
    },
    {
        "filename": "char_senator.glb",
        "id": "SenatorCrassus",
        "body_height": 1.80,
        "broadness": 1.05,
        "waist_scale": 1.04,
        "chest_scale": 1.03,
        "face_set": "face_elder",
        "complexion_tint": (1.03, 1.02, 1.02),
        "hair_color": (0.42, 0.41, 0.40),
        "hair_highlight": (0.68, 0.67, 0.66),
        "hair_grey_mix": 0.58,
        "hair_style": "senator_caesar",
        "jaw_width": 1.05,
        "nose_hook": 1.12,
        "brow_strength": 1.06,
        "chin_fullness": 0.20,
        "costume": "senator_toga",
    },
    {
        "filename": "char_gaius.glb",
        "id": "GaiusArchitect",
        "body_height": 1.78,
        "broadness": 1.02,
        "waist_scale": 1.02,
        "chest_scale": 1.02,
        "face_set": "face_elder",
        "complexion_tint": (0.93, 0.90, 0.88),
        "hair_color": (0.16, 0.145, 0.135),
        "hair_highlight": (0.42, 0.40, 0.39),
        "hair_grey_mix": 0.28,
        "hair_style": "gaius_waves",
        "jaw_width": 1.03,
        "nose_hook": 1.00,
        "brow_strength": 1.00,
        "chin_fullness": 0.50,
        "costume": "gaius_architect",
    },
    {
        "filename": "char_servus.glb",
        "id": "ServusHelper",
        "body_height": 1.72,
        "broadness": 0.94,
        "waist_scale": 0.93,
        "chest_scale": 0.98,
        "face_set": "face_citizen",
        "complexion_tint": (0.91, 0.89, 0.86),
        "hair_color": (0.18, 0.125, 0.085),
        "hair_highlight": (0.30, 0.215, 0.145),
        "hair_grey_mix": 0.0,
        "hair_style": "servus_cropped",
        "jaw_width": 0.96,
        "nose_hook": 0.92,
        "brow_strength": 0.95,
        "chin_fullness": 0.0,
        "costume": "servus_exomis",
    },
    {
        "filename": "char_guard.glb",
        "id": "RomanGuard",
        "body_height": 1.76,  # Helmet dome + crimson crest reaches ~1.825m
        "broadness": 1.08,
        "waist_scale": 0.98,
        "chest_scale": 1.08,
        "face_set": "face_merchant",
        "complexion_tint": (0.96, 0.95, 0.94),
        "hair_color": (0.11, 0.08, 0.055),
        "hair_highlight": (0.22, 0.16, 0.11),
        "hair_grey_mix": 0.0,
        "hair_style": "guard_short",
        "jaw_width": 1.07,
        "nose_hook": 1.10,
        "brow_strength": 1.15,
        "chin_fullness": 0.30,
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
        c = max(0.0, min(1.0, float(c)))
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


def np_smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / np.maximum(1e-8, edge1 - edge0), 0.0, 1.0)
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
      - yaw_deg   (+Z): positive turns FORWARD (-Y) toward character's LEFT (+X).
    """
    rx = math.radians(pitch_deg)
    ry = math.radians(-roll_deg)
    rz = math.radians(yaw_deg)
    return Euler((rx, ry, rz), "ZXY").to_matrix()


# =============================================================================
# SHARED HEAD PROFILE & FRONT-WEIGHTED UV BIJECTION
# =============================================================================

def head_rx_profile(lz, jw=1.0):
    """
    Exact anatomical adult male half-width rx(lz) in meters (at s=1.0).
    Shared by BOTH 3D head sculpting and seamless head texture synthesis so
    2D photorealistic face features land DEAD-ON sculpted 3D geometry!
    """
    pts = [
        (-0.132, 0.053),
        (-0.112, 0.049),
        (-0.104, 0.040 * (0.92 + 0.08 * jw)),
        (-0.088, 0.051 * (0.92 + 0.08 * jw)),
        (-0.068, 0.061 * (0.92 + 0.08 * jw)),
        (-0.044, 0.069 * (0.94 + 0.06 * jw)),
        (-0.016, 0.0745),
        (+0.010, 0.0755),
        (+0.036, 0.0750),
        (+0.066, 0.0725),
        (+0.088, 0.0645),
        (+0.104, 0.0450),
        (+0.112, 0.0200),
        (+0.114, 0.0005),
    ]
    if isinstance(lz, np.ndarray):
        zs = np.array([p[0] for p in pts], dtype=np.float32)
        rs = np.array([p[1] for p in pts], dtype=np.float32)
        return np.interp(lz, zs, rs)
    if lz <= pts[0][0]:
        return pts[0][1]
    if lz >= pts[-1][0]:
        return pts[-1][1]
    for i in range(len(pts) - 1):
        z0, r0 = pts[i]
        z1, r1 = pts[i + 1]
        if z0 <= lz <= z1:
            t = (lz - z0) / max(1e-6, z1 - z0)
            t = t * t * (3.0 - 2.0 * t)
            return lerp(r0, r1, t)
    return pts[-1][1]


def az_from_head_u(u):
    """Map continuous head UV u in [0, 1] -> azimuth az in [-pi, +pi] (0 = front -Y)."""
    az_f = HEAD_LM["az_face"]
    uh = HEAD_LM["u_face_half"]
    u_lo = 0.5 - uh
    u_hi = 0.5 + uh
    if isinstance(u, np.ndarray):
        az = np.empty_like(u, dtype=np.float32)
        m_mid = (u >= u_lo) & (u <= u_hi)
        m_hi = u > u_hi
        m_lo = u < u_lo
        az[m_mid] = ((u[m_mid] - 0.5) / uh) * az_f
        az[m_hi] = az_f + ((u[m_hi] - u_hi) / (1.0 - u_hi)) * (math.pi - az_f)
        az[m_lo] = -az_f - ((u_lo - u[m_lo]) / u_lo) * (math.pi - az_f)
        return az
    if u_lo <= u <= u_hi:
        return ((u - 0.5) / uh) * az_f
    if u > u_hi:
        return az_f + ((u - u_hi) / (1.0 - u_hi)) * (math.pi - az_f)
    return -az_f - ((u_lo - u) / u_lo) * (math.pi - az_f)


# =============================================================================
# PHOTOREALISTIC DISK PBR TEXTURES & SEAMLESS HEAD SYNTHESIS
# =============================================================================

_DISK_IMAGE_CACHE = {}


def _load_disk_rgba(filename, colorspace="sRGB"):
    """Load a texture file from TEX_DIR into a cached float32 (H, W, 4) numpy array."""
    key = (filename, colorspace)
    if key in _DISK_IMAGE_CACHE:
        return _DISK_IMAGE_CACHE[key]
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=False)
    img.colorspace_settings.name = colorspace
    w, h = img.size[0], img.size[1]
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    arr = buf.reshape((h, w, 4)).copy()
    bpy.data.images.remove(img)
    _DISK_IMAGE_CACHE[key] = arr
    return arr


TEX_CACHE_DIR = "/tmp/thermae_char_tex"


def _make_packed_image(name, rgba_array, colorspace="sRGB"):
    """
    Create a disk-backed, cleanly packed Blender Image from an (H, W, 4) float32
    numpy array [0..1]. Saving to disk before loading ensures Blender 4.0's glTF
    JPEG exporter always encodes exact pixel values (never zeroing dirty buffers)
    and automatically deduplicates images shared across multiple materials!
    """
    os.makedirs(TEX_CACHE_DIR, exist_ok=True)
    h, w, _ = rgba_array.shape
    fpath = os.path.join(TEX_CACHE_DIR, f"{name}.png")

    img_tmp = bpy.data.images.new(name=f"__tmp_{name}", width=w, height=h, alpha=False, float_buffer=False)
    img_tmp.colorspace_settings.name = colorspace
    img_tmp.pixels.foreach_set(np.clip(rgba_array, 0.0, 1.0).astype(np.float32).ravel())
    img_tmp.filepath_raw = fpath
    img_tmp.file_format = "PNG"
    img_tmp.save()
    bpy.data.images.remove(img_tmp)

    img = bpy.data.images.load(fpath, check_existing=False)
    img.name = name
    img.colorspace_settings.name = colorspace
    img.pack()
    return img


def _bilinear_sample(arr, u, v, wrap=False):
    """Vectorized bilinear sample of (H, W, C) array at normalized UV (u, v in [0, 1])."""
    h, w, c = arr.shape
    if wrap:
        fx = np.mod(u, 1.0) * w
        fy = np.mod(v, 1.0) * h
        x0 = np.floor(fx).astype(np.int32) % w
        y0 = np.floor(fy).astype(np.int32) % h
        x1 = (x0 + 1) % w
        y1 = (y0 + 1) % h
    else:
        fx = np.clip(u, 0.0, 1.0) * (w - 1)
        fy = np.clip(v, 0.0, 1.0) * (h - 1)
        x0 = np.floor(fx).astype(np.int32)
        y0 = np.floor(fy).astype(np.int32)
        x1 = np.minimum(x0 + 1, w - 1)
        y1 = np.minimum(y0 + 1, h - 1)
    dx = (fx - np.floor(fx))[..., None]
    dy = (fy - np.floor(fy))[..., None]
    c00 = arr[y0, x0]
    c10 = arr[y0, x1]
    c01 = arr[y1, x0]
    c11 = arr[y1, x1]
    return (c00 * (1.0 - dx) + c10 * dx) * (1.0 - dy) + (c01 * (1.0 - dx) + c11 * dx) * dy


def _height_to_normal(height_map, strength=1.5):
    """Convert 2D tileable height field (H, W) into tangent-space RGB normal map."""
    dx = (np.roll(height_map, -1, axis=1) - np.roll(height_map, 1, axis=1)) * strength
    dy = (np.roll(height_map, -1, axis=0) - np.roll(height_map, 1, axis=0)) * strength
    nz = np.ones_like(height_map)
    norm = np.sqrt(dx * dx + dy * dy + nz * nz) + 1e-8
    out = np.ones((height_map.shape[0], height_map.shape[1], 4), dtype=np.float32)
    out[..., 0] = (-dx / norm) * 0.5 + 0.5
    out[..., 1] = (-dy / norm) * 0.5 + 0.5
    out[..., 2] = (nz / norm) * 0.5 + 0.5
    return out


def _build_head_pbr_set(spec, skin_body_tinted, skin_norm_arr, skin_rough_arr):
    """
    Synthesize a 100% SEAMLESS 360-degree head Albedo (768x512), Normal (512x384),
    and Roughness (512x384) texture set by landmark-warping the photorealistic frontal
    portrait (`face_*`) onto the front face and feathering invisibly into color-matched
    `skin_body` + matching scalp hair base on sides/ears/neck/crown.
    Zero double-ear artifacts, zero hard seams, physically glossy wet eyes!
    """
    face_key = spec["face_set"]
    lm = FACE_LANDMARKS[face_key]
    jw = spec["jaw_width"]
    ct = np.array(spec["complexion_tint"], dtype=np.float32)

    face_alb = _load_disk_rgba(f"{face_key}_albedo.jpg", "sRGB")
    face_nrm = _load_disk_rgba(f"{face_key}_normal.jpg", "Non-Color")

    # Landmark vertical piecewise mapping: 3D head lz -> source portrait v_src
    lz_nodes = np.array([
        HEAD_LM["lz_neck_bot"],
        HEAD_LM["lz_chin"],
        HEAD_LM["lz_mouth"],
        HEAD_LM["lz_nose_tip"],
        HEAD_LM["lz_eye"],
        HEAD_LM["lz_brow"],
        HEAD_LM["lz_hairline"],
        HEAD_LM["lz_crown"],
    ], dtype=np.float32)
    v_nodes = np.array([
        max(0.02, lm["v_chin"] - 0.08),
        lm["v_chin"],
        lm["v_mouth"],
        lm["v_nose"],
        lm["v_eye"],
        lm["v_brow"],
        lm["v_hair"],
        min(0.99, lm["v_hair"] + 0.11),
    ], dtype=np.float32)

    def _build_grid(W, H):
        u_1d = (np.arange(W, dtype=np.float32) + 0.5) / W
        v_1d = (np.arange(H, dtype=np.float32) + 0.5) / H
        uu, vv = np.meshgrid(u_1d, v_1d)
        az = az_from_head_u(uu)
        lz = lerp(HEAD_LM["lz_neck_bot"], HEAD_LM["lz_crown"], vv)

        # Exact 3D horizontal position on front face hemisphere
        rx_z = head_rx_profile(lz, jw)
        # Keep sin(az) monotonically clamping smoothly past +/-90 deg
        sin_az = np.sin(np.clip(az, -0.5 * math.pi, 0.5 * math.pi))
        lx = rx_z * sin_az

        u_src = 0.5 + lx * (lm["du_eye"] / HEAD_LM["x_eye"])
        v_src = np.interp(lz, lz_nodes, v_nodes)

        # Anatomical face feather mask:
        # 1) Stops strictly BEFORE the 2D painted ears on the photo (|u_src - 0.5| < du_edge)
        # 2) Extends softly toward the ear plane (|az| < 76 deg) for natural 3/4 cheeks & jaw beard
        # 3) Tightly feathers right under the chin so zero oval patch spills onto the throat
        # 4) Feathers smoothly above the forehead hairline into scalp hair base
        du_abs = np.abs(u_src - 0.5)
        m_side_uv = 1.0 - np_smoothstep(lm["du_edge"] * 0.84, lm["du_edge"] * 0.995, du_abs)
        m_side_az = 1.0 - np_smoothstep(math.radians(60.0), math.radians(78.0), np.abs(az))
        m_front = np_smoothstep(-0.08, 0.22, np.cos(az))
        m_bot = np_smoothstep(HEAD_LM["lz_chin"] - 0.002, HEAD_LM["lz_chin"] + 0.015, lz)
        m_top = 1.0 - np_smoothstep(HEAD_LM["lz_hairline"] - 0.002, HEAD_LM["lz_hairline"] + 0.018, lz)
        alpha_face = np.clip(m_side_uv * m_side_az * m_front * m_bot * m_top, 0.0, 1.0)

        # Natural temple + soft faded sideburn + ear-arch + nape scalp hairline
        abs_az = np.abs(az)
        sb_low = -0.022 if lm["has_beard"] else -0.004
        az_deg_nodes = np.array([0.0, 26.0, 44.0, 58.0, 72.0, 82.0, 94.0, 114.0, 145.0, 180.0], dtype=np.float32)
        lz_hair_nodes = np.array([
            HEAD_LM["lz_hairline"] - 0.002,  # 0 deg forehead center
            HEAD_LM["lz_hairline"] - 0.004,  # 26 deg mid forehead
            HEAD_LM["lz_hairline"] - 0.012,  # 44 deg soft rounded temple corner
            +0.028,                          # 58 deg upper temple
            sb_low,                          # 72 deg softly faded sideburn in front of ear
            +0.016,                          # 82 deg arch rising in front of ear
            +0.020,                          # 94 deg arch cleanly over top of ear
            -0.018,                          # 114 deg descending behind ear
            -0.046,                          # 145 deg rear hairline
            -0.056,                          # 180 deg nape center
        ], dtype=np.float32)
        hair_lz_min = np.interp(np.degrees(abs_az), az_deg_nodes, lz_hair_nodes)
        scalp_mask = np_smoothstep(hair_lz_min - 0.012, hair_lz_min + 0.016, lz)
        forehead_keep = np_smoothstep(math.radians(54.0), math.radians(36.0), abs_az)
        scalp_mask = scalp_mask * (1.0 - 0.90 * alpha_face * forehead_keep) * (1.0 - 0.35 * alpha_face * (1.0 - forehead_keep))
        return uu, vv, az, lz, lx, u_src, v_src, alpha_face, scalp_mask

    # --- 1. High-resolution Head Albedo (768x512) ---
    Wa, Ha = 768, 512
    uu, vv, az, lz, lx, u_src, v_src, alpha_face, scalp_mask = _build_grid(Wa, Ha)

    # Background canvas = exact tinted skin_body tiled seamlessly
    bg_u = (az / (2.0 * math.pi) + 0.5) * 2.5
    bg_v = vv * 1.5
    canvas_alb = _bilinear_sample(skin_body_tinted, bg_u, bg_v, wrap=True)

    # Organic hair-colored scalp root & soft closely-cropped sideburn fade
    hc_dark = np.array(spec["hair_color"], dtype=np.float32)
    hc_hi = np.array(spec["hair_highlight"], dtype=np.float32)
    grey_mix = spec.get("hair_grey_mix", 0.0)
    rng_sc = np.random.default_rng(101 + len(spec["id"]))
    sc_n = rng_sc.uniform(0.0, 1.0, (Ha // 4, Wa // 2)).astype(np.float32)
    for _ in range(3):
        sc_n = 0.5 * sc_n + 0.25 * np.roll(sc_n, 1, axis=0) + 0.25 * np.roll(sc_n, -1, axis=0)
    sc_n_full = _bilinear_sample(sc_n[..., None], uu, vv, wrap=True)[..., 0]
    scalp_col = hc_dark * 0.85 + (hc_hi - hc_dark) * (0.20 + 0.60 * sc_n_full[..., None])
    if grey_mix > 0.0:
        scalp_col = scalp_col * (1.0 - 0.35 * grey_mix) + np.array([0.74, 0.74, 0.75], dtype=np.float32) * (0.35 * grey_mix)
    # Tapered lower sideburn fade (soft skin-showing stubble look below lz=+0.025!)
    sb_fade = np_smoothstep(-0.026, +0.030, lz)
    eff_scalp = scalp_mask * (0.58 + 0.42 * sb_fade) * (0.78 + 0.22 * sc_n_full)
    canvas_alb[..., :3] = canvas_alb[..., :3] * (1.0 - eff_scalp[..., None]) + scalp_col * eff_scalp[..., None]

    # For bearded characters, softly extend natural stubble/beard tone along the outer jawline
    # up toward the sideburn so 3/4 views never have an abrupt vertical beard cutoff!
    if lm["has_beard"]:
        jaw_az = np_smoothstep(math.radians(46.0), math.radians(60.0), np.abs(az)) * (
            1.0 - np_smoothstep(math.radians(72.0), math.radians(84.0), np.abs(az))
        )
        jaw_z = np_smoothstep(-0.098, -0.072, lz) * (1.0 - np_smoothstep(-0.026, -0.004, lz))
        jaw_beard_m = np.clip(jaw_az * jaw_z * (1.0 - alpha_face * 0.75), 0.0, 1.0) * (0.52 + 0.36 * sc_n_full)
        beard_tint = hc_dark * 0.75 + np.array([0.48, 0.46, 0.45], dtype=np.float32) * (0.55 * grey_mix)
        canvas_alb[..., :3] = canvas_alb[..., :3] * (1.0 - 0.60 * jaw_beard_m[..., None]) + beard_tint * (0.60 * jaw_beard_m[..., None])

    # Sample photorealistic frontal portrait & apply per-character complexion tint
    f_rgb = _bilinear_sample(face_alb, u_src, v_src, wrap=False)[..., :3]
    f_rgb = np.clip(f_rgb * ct[None, None, :], 0.0, 1.0)

    # Gently lift dark neck shadow right at the lower chin rim so 3D lighting rules cleanly
    under_chin_lift = (1.0 - np_smoothstep(HEAD_LM["lz_chin"] - 0.002, HEAD_LM["lz_chin"] + 0.022, lz))
    if not lm["has_beard"]:
        f_rgb = f_rgb * (1.0 - 0.38 * under_chin_lift[..., None]) + canvas_alb[..., :3] * (0.38 * under_chin_lift[..., None])

    head_alb = np.ones((Ha, Wa, 4), dtype=np.float32)
    head_alb[..., :3] = canvas_alb[..., :3] * (1.0 - alpha_face[..., None]) + f_rgb * alpha_face[..., None]

    # Subtle ambient occlusion darkening inside nostrils for extra realism in WebGL2
    nostril_l = np.exp(-(((lx - 0.0085) / 0.0042) ** 2 + ((lz - (HEAD_LM["lz_nose_tip"] - 0.0055)) / 0.0032) ** 2))
    nostril_r = np.exp(-(((lx + 0.0085) / 0.0042) ** 2 + ((lz - (HEAD_LM["lz_nose_tip"] - 0.0055)) / 0.0032) ** 2))
    nostril_ao = np.clip(nostril_l + nostril_r, 0.0, 1.0) * np_smoothstep(0.6, 0.9, np.cos(az))
    head_alb[..., :3] *= (1.0 - 0.20 * nostril_ao[..., None])

    # --- 2. Head Normal & Physically Accurate Facial Roughness (512x384) ---
    Wn, Hn = 512, 384
    uu_n, vv_n, az_n, lz_n, lx_n, u_sn, v_sn, af_n, sc_n = _build_grid(Wn, Hn)
    bg_un = (az_n / (2.0 * math.pi) + 0.5) * 2.5
    bg_vn = vv_n * 1.5

    canvas_nrm = _bilinear_sample(skin_norm_arr, bg_un, bg_vn, wrap=True)
    f_nrm = _bilinear_sample(face_nrm, u_sn, v_sn, wrap=False)
    head_nrm = np.ones((Hn, Wn, 4), dtype=np.float32)
    head_nrm[..., :3] = canvas_nrm[..., :3] * (1.0 - af_n[..., None]) + f_nrm[..., :3] * af_n[..., None]

    # Natural matte-satin human skin roughness [0.52..0.72] (zero plastic shine or glare!)
    canvas_rgh = _bilinear_sample(skin_rough_arr, bg_un, bg_vn, wrap=True)[..., 0]
    t_zone = np.exp(-((lx_n / 0.022) ** 2)) * np_smoothstep(-0.045, 0.055, lz_n) * af_n
    rgh = np.clip(canvas_rgh * 1.04 - 0.04 * t_zone, 0.52, 0.74)

    # Matte eyebrows, stubble, beard & scalp hair (0.80..0.88)
    f_rgb_n = _bilinear_sample(face_alb, u_sn, v_sn, wrap=False)[..., :3]
    lum_n = 0.299 * f_rgb_n[..., 0] + 0.587 * f_rgb_n[..., 1] + 0.114 * f_rgb_n[..., 2]
    brow_zone = (
        np.exp(-(((np.abs(lx_n) - 0.031) / 0.019) ** 2 + ((lz_n - HEAD_LM["lz_brow"]) / 0.0075) ** 2))
        * af_n
    )
    beard_zone = (1.0 - np_smoothstep(HEAD_LM["lz_mouth"] + 0.010, HEAD_LM["lz_nose_tip"] - 0.006, lz_n)) * af_n
    hair_darkness = np_smoothstep(0.55, 0.24, lum_n)
    matte_hair = np.clip(sc_n + brow_zone * 0.85 + beard_zone * (0.78 if lm["has_beard"] else 0.38 * hair_darkness), 0.0, 1.0)
    rgh = lerp(rgh, 0.86, matte_hair)

    # Natural satin lips (roughness ~0.48)
    lip_mask = np.exp(-((lx_n / 0.023) ** 2 + ((lz_n - HEAD_LM["lz_mouth"]) / 0.0085) ** 2)) * af_n
    rgh = lerp(rgh, 0.48, np.clip(lip_mask * 1.1, 0.0, 1.0))

    # Crisp glare-free eyes (roughness 0.68 — prevents broad area lights from casting milky white
    # reflections over the dark brown irises while keeping the photorealistic catchlights razor-sharp!)
    eye_l = np.exp(-(((lx_n - HEAD_LM["x_eye"]) / 0.0125) ** 2 + ((lz_n - HEAD_LM["lz_eye"]) / 0.0062) ** 2))
    eye_r = np.exp(-(((lx_n + HEAD_LM["x_eye"]) / 0.0125) ** 2 + ((lz_n - HEAD_LM["lz_eye"]) / 0.0062) ** 2))
    eye_zone = np.clip((eye_l + eye_r) * 1.30, 0.0, 1.0) * af_n
    rgh = lerp(rgh, 0.68, eye_zone)

    head_rgh = np.ones((Hn, Wn, 4), dtype=np.float32)
    head_rgh[..., 0] = rgh
    head_rgh[..., 1] = rgh
    head_rgh[..., 2] = rgh

    return (
        _make_packed_image(f"Tex_{spec['id']}_HeadAlbedo", head_alb, "sRGB"),
        _make_packed_image(f"Tex_{spec['id']}_HeadNormal", head_nrm, "Non-Color"),
        _make_packed_image(f"Tex_{spec['id']}_HeadRough", head_rgh, "Non-Color"),
    )


def _build_ear_albedo(spec, skin_body_tinted):
    """
    Synthesize a crisp 128x128 photorealistic ear albedo cropped from the portrait's ear
    region, color-matched with complexion_tint and shaded with rich anatomical concha/cymba
    depth & outer helix warmth so 3D ears read realistically in 3/4 and profile views.
    """
    lm = FACE_LANDMARKS[spec["face_set"]]
    face_alb = _load_disk_rgba(f"{spec['face_set']}_albedo.jpg", "sRGB")
    ct = np.array(spec["complexion_tint"], dtype=np.float32)

    NE = 128
    u = (np.arange(NE, dtype=np.float32) + 0.5) / NE
    v = (np.arange(NE, dtype=np.float32) + 0.5) / NE
    uu, vv = np.meshgrid(u, v)

    u0, u1, v0, v1 = lm["ear_uv"]
    u_src = lerp(u0, u1, uu)
    v_src = lerp(v0, v1, vv)
    ear_crop = _bilinear_sample(face_alb, u_src, v_src, wrap=False)[..., :3]
    ear_crop = np.clip(ear_crop * ct[None, None, :], 0.0, 1.0)

    # Blend borders seamlessly into tinted skin_body so zero dark background edge bleeds
    skin_bg = _bilinear_sample(skin_body_tinted, uu * 0.7, vv * 0.7, wrap=True)[..., :3]
    dx = (uu - 0.46) / 0.44
    dy = (vv - 0.50) / 0.46
    r2 = dx * dx + dy * dy
    m_ear = 1.0 - np_smoothstep(0.45, 1.05, r2)
    ear_rgb = skin_bg * (1.0 - m_ear[..., None]) + ear_crop * m_ear[..., None]

    # Rich anatomical concha cavity AO + upper scapha furrow + sunlit outer helix rim
    concha = np.exp(-(((uu - 0.36) / 0.17) ** 2 + ((vv - 0.46) / 0.19) ** 2))
    scapha = np.exp(-(((uu - 0.62) / 0.12) ** 2 + ((vv - 0.68) / 0.16) ** 2))
    helix_hi = np.exp(-(((uu - 0.78) / 0.13) ** 2 + ((vv - 0.56) / 0.30) ** 2))
    ear_rgb = np.clip(
        ear_rgb * (1.0 - 0.38 * concha[..., None] - 0.22 * scapha[..., None] + 0.07 * helix_hi[..., None]),
        0.0, 1.0,
    )

    ear_rgba = np.ones((NE, NE, 4), dtype=np.float32)
    ear_rgba[..., :3] = ear_rgb
    return _make_packed_image(f"Tex_{spec['id']}_EarAlbedo", ear_rgba, "sRGB")


def build_character_textures(spec):
    """
    Load real photorealistic PBR textures from disk (`face_*`, `skin_body`, `wool_cloth`,
    `lorica_armor`), calibrate skin matching per character, and build organic fibrous
    hair, ear, leather, metal, and parchment maps.
    """
    rng = np.random.default_rng(42 + len(spec["id"]))
    textures = {}

    # 1. Real Human Body Skin (color-matched to this character's face texture!)
    lm = FACE_LANDMARKS[spec["face_set"]]
    gain = np.array(lm["skin_match_gain"], dtype=np.float32) * np.array(spec["complexion_tint"], dtype=np.float32)
    skin_alb_raw = _load_disk_rgba("skin_body_albedo.jpg", "sRGB")
    skin_nrm_raw = _load_disk_rgba("skin_body_normal.jpg", "Non-Color")
    skin_rgh_raw = _load_disk_rgba("skin_body_roughness.jpg", "Non-Color")

    skin_alb_tinted = skin_alb_raw.copy()
    skin_alb_tinted[..., :3] = np.clip(skin_alb_tinted[..., :3] * gain[None, None, :], 0.0, 1.0)

    # Natural matte-satin Mediterranean skin roughness [0.52..0.70] (zero plastic shine!)
    skin_rgh_adj = skin_rgh_raw.copy()
    r_val = np.clip(0.60 + (skin_rgh_raw[..., 0] - skin_rgh_raw[..., 0].mean()) * 0.75, 0.52, 0.70)
    skin_rgh_adj[..., 0] = r_val
    skin_rgh_adj[..., 1] = r_val
    skin_rgh_adj[..., 2] = r_val

    textures["skin_albedo"] = _make_packed_image(f"Tex_{spec['id']}_SkinAlbedo", skin_alb_tinted, "sRGB")
    textures["skin_normal"] = _make_packed_image("Tex_SkinBodyNormal", skin_nrm_raw, "Non-Color")
    textures["skin_rough"] = _make_packed_image("Tex_SkinBodyRough", skin_rgh_adj, "Non-Color")

    # 2. Seamless 360-deg Photorealistic Head PBR Set + Dedicated Ear Albedo
    h_alb, h_nrm, h_rgh = _build_head_pbr_set(spec, skin_alb_tinted, skin_nrm_raw, skin_rgh_adj)
    textures["head_albedo"] = h_alb
    textures["head_normal"] = h_nrm
    textures["head_rough"] = h_rgh
    textures["ear_albedo"] = _build_ear_albedo(spec, skin_alb_tinted)

    # 3. Real Woven Roman Wool & Linen Cloth (neutralized bright base for accurate Mix Multiply dyes!)
    wool_alb_raw = _load_disk_rgba("wool_cloth_albedo.jpg", "sRGB")
    wool_nrm_raw = _load_disk_rgba("wool_cloth_normal.jpg", "Non-Color")
    wool_rgh_raw = _load_disk_rgba("wool_cloth_roughness.jpg", "Non-Color")

    # White-balance warm wool gently toward bright neutral slubbed linen (~0.91 mean)
    mean_rgb = wool_alb_raw[..., :3].mean(axis=(0, 1))
    wb_scale = np.array([0.92, 0.91, 0.90], dtype=np.float32) / np.maximum(mean_rgb, 0.1)
    wool_neutral = wool_alb_raw.copy()
    wool_neutral[..., :3] = np.clip(wool_alb_raw[..., :3] * wb_scale[None, None, :], 0.0, 1.0)
    w_mean = wool_neutral[..., :3].mean(axis=(0, 1), keepdims=True)
    wool_neutral[..., :3] = np.clip(w_mean + (wool_neutral[..., :3] - w_mean) * 1.32, 0.0, 1.0)

    textures["wool_albedo"] = _make_packed_image("Tex_WoolCloth_Albedo", wool_neutral, "sRGB")
    textures["wool_normal"] = _make_packed_image("Tex_WoolCloth_Normal", wool_nrm_raw, "Non-Color")
    textures["wool_rough"] = _make_packed_image("Tex_WoolCloth_Rough", wool_rgh_raw, "Non-Color")

    # 4. Real Lorica Segmentata Steel Armor (Guard only — packed MR with steel/brass vs leather mask!)
    if spec["costume"] == "guard_lorica":
        lor_alb = _load_disk_rgba("lorica_armor_albedo.jpg", "sRGB")
        lor_nrm = _load_disk_rgba("lorica_armor_normal.jpg", "Non-Color")
        lor_rgh = _load_disk_rgba("lorica_armor_roughness.jpg", "Non-Color")

        r_c, g_c, b_c = lor_alb[..., 0], lor_alb[..., 1], lor_alb[..., 2]
        lum = 0.299 * r_c + 0.587 * g_c + 0.114 * b_c
        warm_brown = (r_c - b_c) > 0.075
        is_leather = warm_brown & (lum < 0.42)
        is_brass = warm_brown & (lum >= 0.42)
        metallic = np.where(is_leather, 0.06, np.where(is_brass, 0.92, 0.86)).astype(np.float32)
        rough_mr = np.where(
            is_leather,
            np.clip(0.68 + (lor_rgh[..., 0] - 0.34) * 0.5, 0.55, 0.84),
            np.clip(0.24 + (lor_rgh[..., 0] - 0.34) * 0.9, 0.14, 0.48),
        ).astype(np.float32)
        lor_mr = np.ones_like(lor_rgh)
        lor_mr[..., 0] = 1.0       # R = AO
        lor_mr[..., 1] = rough_mr  # G = Roughness
        lor_mr[..., 2] = metallic  # B = Metallic

        textures["lorica_albedo"] = _make_packed_image("Tex_Lorica_Albedo", lor_alb, "sRGB")
        textures["lorica_normal"] = _make_packed_image("Tex_Lorica_Normal", lor_nrm, "Non-Color")
        textures["lorica_mr"] = _make_packed_image("Tex_Lorica_MR", lor_mr, "Non-Color")

    # 5. Organic Multi-Octave Fibrous Hair PBR (256x256 — ZERO mechanical vertical corduroy stripes!)
    NH = 256
    def _aniso_strands(seed_off, v_blur, u_blur, wave_amp):
        r_loc = np.random.default_rng(seed_off)
        f = r_loc.normal(0.0, 1.0, (NH, NH)).astype(np.float32)
        for _ in range(v_blur):
            f = 0.40 * f + 0.30 * np.roll(f, 1, axis=0) + 0.30 * np.roll(f, -1, axis=0)
        for _ in range(u_blur):
            f = 0.50 * f + 0.25 * np.roll(f, 1, axis=1) + 0.25 * np.roll(f, -1, axis=1)
        if wave_amp > 0.0:
            u_g = (np.arange(NH, dtype=np.float32) + 0.5) / NH
            v_g = (np.arange(NH, dtype=np.float32) + 0.5) / NH
            uu_g, vv_g = np.meshgrid(u_g, v_g)
            u_w = uu_g + wave_amp * np.sin(vv_g * 2.0 * math.pi * 2.0 + uu_g * 2.0 * math.pi * 3.0)
            f = _bilinear_sample(f[..., None], u_w, vv_g, wrap=True)[..., 0]
        f = (f - f.mean()) / (f.std() + 1e-6)
        return f

    coarse_locks = _aniso_strands(301 + len(spec["id"]), v_blur=18, u_blur=6, wave_amp=0.035)
    med_strands = _aniso_strands(401 + len(spec["id"]), v_blur=14, u_blur=2, wave_amp=0.022)
    fine_fibers = _aniso_strands(501 + len(spec["id"]), v_blur=10, u_blur=0, wave_amp=0.012)
    hair_raw = 0.42 * coarse_locks + 0.38 * med_strands + 0.20 * fine_fibers
    hair_h = np.clip(0.50 + 0.22 * hair_raw, 0.0, 1.0).astype(np.float32)

    hc0 = np.array(spec["hair_color"], dtype=np.float32)
    hc1 = np.array(spec["hair_highlight"], dtype=np.float32)
    grey_mix = spec.get("hair_grey_mix", 0.0)
    hair_alb = np.ones((NH, NH, 4), dtype=np.float32)
    tone_t = np.clip(0.15 + 0.85 * hair_h, 0.0, 1.0)
    col = hc0[None, None, :] * (1.0 - tone_t[..., None]) + hc1[None, None, :] * tone_t[..., None]
    if grey_mix > 0.0:
        silver_strand = np_smoothstep(0.56 - 0.18 * grey_mix, 0.82 - 0.14 * grey_mix, 0.55 * hair_h + 0.45 * np.clip(0.5 + 0.35 * fine_fibers, 0, 1))
        silver_col = np.array([0.80, 0.80, 0.81], dtype=np.float32)
        col = col * (1.0 - silver_strand[..., None] * grey_mix) + silver_col * (silver_strand[..., None] * grey_mix)
    hair_alb[..., :3] = np.clip(col, 0.0, 1.0)
    textures["hair_albedo"] = _make_packed_image(f"Tex_{spec['id']}_HairAlbedo", hair_alb, "sRGB")
    textures["hair_normal"] = _make_packed_image("Tex_HairNormal", _height_to_normal(hair_h, strength=1.55), "Non-Color")
    hair_rgh = np.ones((NH, NH, 4), dtype=np.float32)
    hr_v = np.clip(0.76 - 0.18 * hair_h, 0.56, 0.82)
    hair_rgh[..., 0] = hr_v
    hair_rgh[..., 1] = hr_v
    hair_rgh[..., 2] = hr_v
    textures["hair_rough"] = _make_packed_image("Tex_HairRough", hair_rgh, "Non-Color")

    # 6. Pebbled Roman Leather Normal (128x128) & Hammered Metal Normal (128x128)
    N = 128
    u2 = np.linspace(0, 2 * math.pi, N, endpoint=False)
    uu2, vv2 = np.meshgrid(u2, u2)
    noise_l = rng.normal(0.5, 0.24, (N, N)).astype(np.float32)
    for _ in range(2):
        noise_l = (
            noise_l * 0.4
            + (np.roll(noise_l, 1, 0) + np.roll(noise_l, -1, 0)
               + np.roll(noise_l, 1, 1) + np.roll(noise_l, -1, 1)) * 0.15
        )
    textures["leather_normal"] = _make_packed_image("Tex_LeatherNormal", _height_to_normal(noise_l, strength=2.8), "Non-Color")

    brush = np.sin(uu2 * 4.0) * 0.14 + np.sin(vv2 * 28.0 + np.sin(uu2 * 3.0)) * 0.10
    hammer = np.sin(uu2 * 6.0 + 0.7) * np.cos(vv2 * 6.0 - 0.4) * 0.24 + rng.normal(0, 0.05, (N, N))
    metal_h = (0.5 + brush + hammer).astype(np.float32)
    textures["metal_normal"] = _make_packed_image("Tex_MetalNormal", _height_to_normal(metal_h, strength=1.5), "Non-Color")

    # 7. Gaius Parchment Architectural Floorplan Scroll (256x256, only when needed)
    if spec["costume"] == "gaius_architect":
        NP = 256
        up = np.linspace(0, 2 * math.pi, NP, endpoint=False)
        uup, vvp = np.meshgrid(up, up)
        parch = np.ones((NP, NP, 4), dtype=np.float32)
        grain = 0.91 + 0.07 * np.sin(uup * 3.0) * np.cos(vvp * 5.0) + rng.normal(0, 0.025, (NP, NP))
        parch[..., 0] = np.clip(0.88 * grain, 0, 1)
        parch[..., 1] = np.clip(0.80 * grain, 0, 1)
        parch[..., 2] = np.clip(0.63 * grain, 0, 1)
        ink = np.zeros((NP, NP), dtype=bool)
        for sl in [(40, 216, 44, 49), (40, 216, 204, 209), (40, 45, 44, 209),
                   (211, 216, 44, 209), (116, 121, 44, 209), (40, 216, 124, 129)]:
            ink[sl[0]:sl[1], sl[2]:sl[3]] = True
        yy_i, xx_i = np.mgrid[0:NP, 0:NP]
        rad_a = np.sqrt((xx_i - 128) ** 2 + (yy_i - 128) ** 2)
        ink |= (np.abs(rad_a - 48.0) < 2.5)
        parch[ink, 0] *= 0.38
        parch[ink, 1] *= 0.30
        parch[ink, 2] *= 0.22
        textures["parchment"] = _make_packed_image("Tex_Parchment", parch, "sRGB")

    return textures


def make_pbr_material(name, base_color=(1.0, 1.0, 1.0), roughness=0.75, metallic=0.0,
                      albedo_img=None, normal_img=None, normal_strength=0.60,
                      rough_img=None, mr_img=None,
                      coat_weight=0.0, coat_roughness=0.22, specular_ior=0.50):
    """
    Create a Blender 4.0 Principled BSDF material cleanly exportable to glTF 2.0.
    - When `albedo_img` AND `base_color != (1,1,1)` are provided, uses ShaderNodeMix
      (MULTIPLY, Factor=1.0) so glTF exports a SINGLE shared `baseColorTexture` plus
      `baseColorFactor` (zero duplicate textures!).
    - When `mr_img` is provided, splits G->Roughness & B->Metallic for native glTF MR packing.
    """
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (560, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (220, 0)
    lin_col = srgb_to_linear(base_color)
    bsdf.inputs["Base Color"].default_value = (*lin_col, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs and specular_ior != 0.50:
        bsdf.inputs["Specular IOR Level"].default_value = specular_ior
    if coat_weight > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat_weight
        bsdf.inputs["Coat Roughness"].default_value = coat_roughness
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if albedo_img is not None:
        tex_a = nt.nodes.new("ShaderNodeTexImage")
        tex_a.location = (-340, 240)
        tex_a.image = albedo_img
        if base_color != (1.0, 1.0, 1.0):
            mix = nt.nodes.new("ShaderNodeMix")
            mix.location = (-40, 240)
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            mix.inputs["B"].default_value = (*lin_col, 1.0)
            nt.links.new(tex_a.outputs["Color"], mix.inputs["A"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(tex_a.outputs["Color"], bsdf.inputs["Base Color"])

    if mr_img is not None:
        tex_mr = nt.nodes.new("ShaderNodeTexImage")
        tex_mr.location = (-340, 0)
        tex_mr.image = mr_img
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        sep.location = (-60, 0)
        nt.links.new(tex_mr.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
        nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    elif rough_img is not None:
        tex_r = nt.nodes.new("ShaderNodeTexImage")
        tex_r.location = (-340, 0)
        tex_r.image = rough_img
        nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])

    if normal_img is not None:
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.location = (-340, -240)
        tex_n.image = normal_img
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.location = (-40, -240)
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def build_character_materials(spec, textures):
    """Build complete photorealistic PBR material palette for a character."""
    mats = {}

    # 1. Seamless Photorealistic Head, Ear & Body Skin (natural low dielectric specular — zero glare!)
    mats["head"] = make_pbr_material(
        "Mat_FaceSkin", (1.0, 1.0, 1.0),
        albedo_img=textures["head_albedo"],
        normal_img=textures["head_normal"], normal_strength=0.48,
        rough_img=textures["head_rough"],
        coat_weight=0.0, specular_ior=0.22,
    )
    mats["ear"] = make_pbr_material(
        "Mat_EarSkin", (1.0, 1.0, 1.0),
        albedo_img=textures["ear_albedo"],
        normal_img=textures["skin_normal"], normal_strength=0.45,
        rough_img=textures["skin_rough"],
        specular_ior=0.22,
    )
    mats["skin"] = make_pbr_material(
        "Mat_BodySkin", (1.0, 1.0, 1.0),
        albedo_img=textures["skin_albedo"],
        normal_img=textures["skin_normal"], normal_strength=0.52,
        rough_img=textures["skin_rough"],
        specular_ior=0.24,
    )
    mats["hair"] = make_pbr_material(
        "Mat_Hair", (1.0, 1.0, 1.0),
        albedo_img=textures["hair_albedo"],
        normal_img=textures["hair_normal"], normal_strength=0.35,
        rough_img=textures["hair_rough"],
        specular_ior=0.28,
    )

    # 2. Leather, Metals & Props
    mats["leather_dark"] = make_pbr_material(
        "Mat_LeatherDark", (0.24, 0.135, 0.08), roughness=0.58,
        normal_img=textures["leather_normal"], normal_strength=0.55,
    )
    mats["leather_tan"] = make_pbr_material(
        "Mat_LeatherTan", (0.42, 0.25, 0.14), roughness=0.64,
        normal_img=textures["leather_normal"], normal_strength=0.50,
    )
    mats["bronze"] = make_pbr_material(
        "Mat_RomanBronze", (0.76, 0.56, 0.28), roughness=0.27, metallic=0.90,
        normal_img=textures["metal_normal"], normal_strength=0.18,
    )
    mats["brass"] = make_pbr_material(
        "Mat_Brass", (0.85, 0.67, 0.29), roughness=0.23, metallic=0.92,
        normal_img=textures["metal_normal"], normal_strength=0.20,
    )
    mats["gold"] = make_pbr_material(
        "Mat_Gold", (0.96, 0.78, 0.30), roughness=0.15, metallic=0.98,
    )
    mats["gem_carnelian"] = make_pbr_material(
        "Mat_Carnelian", (0.64, 0.11, 0.08), roughness=0.14, metallic=0.05,
    )
    mats["wood_ash"] = make_pbr_material(
        "Mat_AshWood", (0.36, 0.23, 0.14), roughness=0.68,
        normal_img=textures["hair_normal"], normal_strength=0.35,
    )
    if "parchment" in textures:
        mats["parchment"] = make_pbr_material(
            "Mat_Parchment", (1.0, 1.0, 1.0), roughness=0.82,
            albedo_img=textures["parchment"],
        )

    # 3. Woven Wool & Linen Roman Garments (all sharing the SINGLE real wool_cloth PBR set!)
    def wool_mat(mname, srgb_col, n_str=0.80):
        return make_pbr_material(
            mname, srgb_col,
            albedo_img=textures["wool_albedo"],
            normal_img=textures["wool_normal"], normal_strength=n_str,
            rough_img=textures["wool_rough"],
        )

    costume = spec["costume"]
    if costume == "plebeian_wrap":
        mats["cloth_main"] = wool_mat("Mat_CreamLinen", (0.91, 0.86, 0.75), 0.82)
        mats["cloth_accent"] = wool_mat("Mat_CreamSash", (0.80, 0.73, 0.60), 0.85)
    elif costume == "merchant_tunic":
        mats["cloth_main"] = wool_mat("Mat_SaffronOchre", (0.84, 0.54, 0.15), 0.78)
        mats["cloth_accent"] = wool_mat("Mat_WineBurgundy", (0.36, 0.065, 0.11), 0.70)
    elif costume == "senator_toga":
        mats["cloth_main"] = wool_mat("Mat_IvoryWool", (0.95, 0.91, 0.83), 0.80)
        mats["cloth_under"] = wool_mat("Mat_UnderTunicIvory", (0.87, 0.82, 0.73), 0.72)
        mats["cloth_accent"] = wool_mat("Mat_TyrianPurple", (0.36, 0.065, 0.28), 0.68)
    elif costume == "gaius_architect":
        mats["cloth_main"] = wool_mat("Mat_SlateBlueTunic", (0.16, 0.26, 0.39), 0.78)
        mats["cloth_accent"] = wool_mat("Mat_CreamMantle", (0.90, 0.84, 0.73), 0.80)
        mats["scroll_cord"] = make_pbr_material("Mat_CrimsonCord", (0.50, 0.10, 0.08), roughness=0.75)
    elif costume == "servus_exomis":
        mats["cloth_main"] = wool_mat("Mat_OatmealLinen", (0.72, 0.64, 0.50), 0.90)
        mats["cloth_accent"] = wool_mat("Mat_DarkUmberApron", (0.36, 0.27, 0.19), 0.88)
    elif costume == "guard_lorica":
        mats["cloth_main"] = wool_mat("Mat_CrimsonTunic", (0.56, 0.09, 0.09), 0.78)
        mats["cloth_accent"] = make_pbr_material(
            "Mat_HorsehairCrest", (0.56, 0.055, 0.06), roughness=0.68,
            normal_img=textures["hair_normal"], normal_strength=0.65,
        )
        mats["lorica_steel"] = make_pbr_material(
            "Mat_LoricaSegmentata", (1.0, 1.0, 1.0),
            albedo_img=textures["lorica_albedo"],
            normal_img=textures["lorica_normal"], normal_strength=0.92,
            mr_img=textures["lorica_mr"],
        )

    return mats


# =============================================================================
# RIG PROPORTIONS & 20-BONE HUMANOID ARMATURE (PRESERVED EXACTLY)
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
    z_head_top = 1.745 * s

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

    add_bone("Root",  pts["root"],  pts["root_tail"], None,    False, Vector((0, -1, 0)))
    add_bone("Hips",  pts["hips"],  pts["spine"],     "Root",  False, Vector((0, -1, 0)))
    add_bone("Spine", pts["spine"], pts["chest"],     "Hips",  True,  Vector((0, -1, 0)))
    add_bone("Chest", pts["chest"], pts["neck"],      "Spine", True,  Vector((0, -1, 0)))
    add_bone("Neck",  pts["neck"],  pts["head"],      "Chest", True,  Vector((0, -1, 0)))
    add_bone("Head",  pts["head"],  pts["head_top"],  "Neck",  True,  Vector((0, -1, 0)))

    add_bone("ShoulderL", pts["clavL"],     pts["shoulderL"], "Chest",     False, Vector((0, -1, 0)))
    add_bone("UpperArmL", pts["shoulderL"], pts["elbowL"],    "ShoulderL", True,  Vector((0, 1, 0)))
    add_bone("ForearmL",  pts["elbowL"],    pts["wristL"],    "UpperArmL", True,  Vector((0, 1, 0)))
    add_bone("HandL",     pts["wristL"],    pts["handL"],     "ForearmL",  True,  Vector((0, 1, 0)))

    add_bone("ShoulderR", pts["clavR"],     pts["shoulderR"], "Chest",     False, Vector((0, -1, 0)))
    add_bone("UpperArmR", pts["shoulderR"], pts["elbowR"],    "ShoulderR", True,  Vector((0, 1, 0)))
    add_bone("ForearmR",  pts["elbowR"],    pts["wristR"],    "UpperArmR", True,  Vector((0, 1, 0)))
    add_bone("HandR",     pts["wristR"],    pts["handR"],     "ForearmR",  True,  Vector((0, 1, 0)))

    add_bone("ThighL", pts["hipL"],   pts["kneeL"],  "Hips",   False, Vector((0, 1, 0)))
    add_bone("ShinL",  pts["kneeL"],  pts["ankleL"], "ThighL", True,  Vector((0, 1, 0)))
    add_bone("FootL",  pts["ankleL"], pts["footL"],  "ShinL",  True,  Vector((0, 0, 1)))

    add_bone("ThighR", pts["hipR"],   pts["kneeR"],  "Hips",   False, Vector((0, 1, 0)))
    add_bone("ShinR",  pts["kneeR"],  pts["ankleR"], "ThighR", True,  Vector((0, 1, 0)))
    add_bone("FootR",  pts["ankleR"], pts["footR"],  "ShinR",  True,  Vector((0, 0, 1)))

    bpy.ops.object.mode_set(mode="OBJECT")

    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"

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
# BMESH SCULPTING PRIMITIVES, METRIC UVS & HEMMED CLOTH SHELLS
# =============================================================================

def finalize_mesh_obj(name, bm, material, auto_uv=False, uv_scale=4.0):
    """Convert bmesh into a smooth-shaded Mesh Object with valid UVs and outward normals."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        f.smooth = True
        if auto_uv:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for loop in f.loops:
                co = loop.vert.co
                if az >= ax and az >= ay:
                    loop[uv_layer].uv = (co.x * uv_scale + 0.5, co.y * uv_scale + 0.5)
                elif ay >= ax:
                    loop[uv_layer].uv = (co.x * uv_scale + 0.5, co.z * uv_scale)
                else:
                    loop[uv_layer].uv = (co.y * uv_scale + 0.5, co.z * uv_scale)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)

    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True,
                   uv_u_scale=3.2, uv_v_scale=3.2, close_u=True, uv_grid=None):
    """
    Loft a list of rings into bm with clean metric cylindrical UVs (or explicit `uv_grid`)
    and smooth shading.
    """
    uv_layer = bm.loops.layers.uv.verify()
    n_rings = len(rings)
    n_seg = len(rings[0])
    v_rows = [[bm.verts.new(p) for p in r] for r in rings]

    # Compute world-metric V coords from ring centroid arc length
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
                if uv_grid is not None:
                    uvs = [uv_grid[i][j], uv_grid[i][j + 1], uv_grid[i + 1][j + 1], uv_grid[i + 1][j]]
                else:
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
        c_uv = (0.5, uv_grid[0][0][1]) if uv_grid is not None else (0.5, 0.0)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            try:
                f = bm.faces.new((v_rows[0][jn], v_rows[0][j], vc))
                f.material_index = mat_index
                f.smooth = True
                if uv_grid is not None:
                    uvs = [uv_grid[0][j + 1], uv_grid[0][j], c_uv]
                else:
                    uvs = [(0.5, 0.0), (0.5, 0.0), (0.5, 0.0)]
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv
            except ValueError:
                pass

    if cap_end and close_u:
        center = sum(rings[-1], Vector((0, 0, 0))) / n_seg
        vc = bm.verts.new(center)
        c_uv = (0.5, uv_grid[-1][0][1]) if uv_grid is not None else (0.5, 1.0)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            try:
                f = bm.faces.new((v_rows[-1][j], v_rows[-1][jn], vc))
                f.material_index = mat_index
                f.smooth = True
                if uv_grid is not None:
                    uvs = [uv_grid[-1][j], uv_grid[-1][j + 1], c_uv]
                else:
                    uvs = [(0.5, 1.0), (0.5, 1.0), (0.5, 1.0)]
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv
            except ValueError:
                pass

    return v_rows


def _inward_offset_ring(ring, thickness):
    c = sum(ring, Vector((0, 0, 0))) / len(ring)
    inner = []
    for p in ring:
        d = Vector((p.x - c.x, p.y - c.y, 0.0))
        if d.length > 1e-5:
            d.normalize()
        inner.append(p - d * thickness)
    return inner


def add_hemmed_cloth_shell(bm, outer_rings, thickness=0.008, mat_index=0,
                           uv_u_scale=3.8, uv_v_scale=3.8, close_u=True,
                           turn_bottom=2, turn_top=2, full_inner=False):
    """
    Build a sculpted garment shell with solid rolled/turned hems & collars so edges
    read as real heavy woven Roman wool/linen without wasting triangles on hidden inner walls.
    For open panels (aprons, pauldrons, pteruges, cheekguards), pass `full_inner=True`.
    """
    if full_inner or not close_u or len(outer_rings) <= 5:
        inner_rings = [_inward_offset_ring(r, thickness) for r in outer_rings]
        v_out = add_loft_rings(bm, outer_rings, mat_index=mat_index,
                               cap_start=False, cap_end=False,
                               uv_u_scale=uv_u_scale, uv_v_scale=uv_v_scale, close_u=close_u)
        v_in_rev = add_loft_rings(bm, list(reversed(inner_rings)), mat_index=mat_index,
                                  cap_start=False, cap_end=False,
                                  uv_u_scale=uv_u_scale, uv_v_scale=uv_v_scale, close_u=close_u)
        v_in = list(reversed(v_in_rev))
        uv_layer = bm.loops.layers.uv.verify()
        n_seg = len(outer_rings[0])
        max_j = n_seg if close_u else n_seg - 1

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
                        loop[uv_layer].uv = ((j / n_seg) * uv_u_scale, 0.0 if end_idx == 0 else 1.0)
                except ValueError:
                    pass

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
        return

    # Closed tubular garment: full outer surface + turned inner cuffs at bottom & top rims!
    v_out = add_loft_rings(bm, outer_rings, mat_index=mat_index,
                           cap_start=False, cap_end=False,
                           uv_u_scale=uv_u_scale, uv_v_scale=uv_v_scale, close_u=True)
    uv_layer = bm.loops.layers.uv.verify()
    n_seg = len(outer_rings[0])

    def _stitch_rim(r_idx, inner_slice, flip_rim):
        in_rings = [_inward_offset_ring(r, thickness) for r in inner_slice]
        v_in_rev = add_loft_rings(bm, list(reversed(in_rings)), mat_index=mat_index,
                                  cap_start=False, cap_end=False,
                                  uv_u_scale=uv_u_scale, uv_v_scale=uv_v_scale, close_u=True)
        v_in = list(reversed(v_in_rev))
        v_in_rim = v_in[0] if flip_rim else v_in[-1]
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            quad = (
                (v_out[r_idx][j], v_in_rim[j], v_in_rim[jn], v_out[r_idx][jn])
                if flip_rim else
                (v_out[r_idx][j], v_out[r_idx][jn], v_in_rim[jn], v_in_rim[j])
            )
            try:
                f = bm.faces.new(quad)
                f.material_index = mat_index
                f.smooth = True
                for loop in f.loops:
                    loop[uv_layer].uv = ((j / n_seg) * uv_u_scale, 0.05)
            except ValueError:
                pass

    if turn_bottom > 0:
        _stitch_rim(0, outer_rings[:min(turn_bottom + 1, len(outer_rings))], True)
    if turn_top > 0:
        _stitch_rim(-1, outer_rings[max(0, len(outer_rings) - turn_top - 1):], False)


def tube_along_points(bm, center_pts, radii_x, radii_y, n_seg=14, mat_index=0,
                      cap_start=True, cap_end=True, uv_u_scale=1.5, uv_v_scale=3.2,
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
                          cap_start=cap_start, cap_end=cap_end,
                          uv_u_scale=uv_u_scale, uv_v_scale=uv_v_scale)


def organic_drape_fold(a, v, seed=0.0, diag=0.0):
    """
    Asymmetric, sculptural gravity-draped Roman cloth fold evaluator (NOT a mechanical sine wave!).
    Carves broad sunlit pleat crests and crisp deep V-valleys that catch dramatic light and shadow
    in both Cycles and real-time WebGL2.
    """
    p1 = a * 5.0 + diag * v * 4.2 + seed
    p2 = a * 8.0 - diag * v * 2.4 + 1.37 + seed * 1.7
    p3 = a * 13.0 + 0.9 * v + 2.61 - seed * 0.9
    # Irregular clustering envelope so heavy folds bunch organically around hips/belt
    cluster = 0.72 + 0.58 * math.sin(a * 2.0 + 0.85 + seed) * math.cos(a * 3.0 - 0.45)
    raw = 0.54 * math.sin(p1) + 0.30 * math.cos(p2) + 0.16 * math.sin(p3)
    # Crisp pinched cloth troughs (-abs) paired with soft rounded sunlit fold ridges
    ridge = raw - 0.28 * (abs(raw) - 0.45) + 0.18 * (raw * raw - 0.25)
    return ridge * cluster


# =============================================================================
# ANATOMICAL BODY SCULPTING
# =============================================================================

def torso_surface_pt(z, a, pts):
    """
    Exact anatomical torso/neck cross-section point at world height `z` and angle `a`
    (a = 0 is +X LEFT, -pi/2 is -Y FRONT, +pi/2 is +Y BACK).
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
        (0.78, 0.192, 0.108 * cs, 0.110,  0.005),  # Upper chest / clavicle
        (0.835, 0.155, 0.084, 0.092,  0.005),  # Smooth muscular trapezius slope
        (0.895, 0.064, 0.058, 0.064,  0.004),  # Neck base
        (0.950, 0.055, 0.054, 0.058,  0.002),  # Mid neck
        (1.000, 0.053, 0.052, 0.056,  0.000),  # Upper neck inside skull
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
        # Pectoral shelf & sternum furrow
        pec_z = gauss(t, 0.69, 0.072)
        pec_lobe = gauss(abs(ca), 0.47, 0.27)
        sternum_dip = gauss(ca, 0.0, 0.13)
        y -= pec_z * (0.0185 * pec_lobe - 0.0095 * sternum_dip) * s * cs

        # Subtle rectus abdominis & oblique contour
        ab_z = gauss(t, 0.41, 0.11)
        ab_bulge = gauss(abs(ca), 0.24, 0.20)
        linea_alba = gauss(ca, 0.0, 0.08)
        y -= ab_z * (0.0080 * ab_bulge - 0.0032 * linea_alba) * s

        # Clavicle ridge & suprasternal notch
        clav_z = gauss(t, 0.805, 0.022)
        clav_bar = gauss(abs(ca), 0.44, 0.28)
        notch = gauss(ca, 0.0, 0.15) * gauss(t, 0.825, 0.024)
        y -= (clav_z * 0.0085 * clav_bar - 0.0065 * notch) * s

        # Sternocleidomastoid (V-neck tendons) & subtle larynx/Adam's apple
        neck_t = smoothstep(0.84, 0.90, t) * (1.0 - smoothstep(0.97, 1.0, t))
        if neck_t > 0.0:
            scm_ca = lerp(0.24, 0.62, clamp((t - 0.85) / 0.13, 0.0, 1.0))
            scm = gauss(abs(ca), scm_ca, 0.16)
            larynx = gauss(ca, 0.0, 0.14) * gauss(t, 0.935, 0.025)
            y -= neck_t * (0.0046 * scm + 0.0036 * larynx) * s
    else:
        spine_cleft = gauss(ca, 0.0, 0.13) * smoothstep(0.08, 0.20, t) * (1.0 - smoothstep(0.80, 0.89, t))
        y -= 0.011 * spine_cleft * s
        glute_z = gauss(t, 0.15, 0.075)
        glute_lobe = gauss(abs(ca), 0.45, 0.28)
        y += glute_z * 0.013 * glute_lobe * s
        scap_z = gauss(t, 0.72, 0.08)
        scap_lobe = gauss(abs(ca), 0.48, 0.24)
        y += scap_z * 0.008 * scap_lobe * s

    return Vector((x, y, z))


def torso_clearance_pt(z, a, pts, min_clear=0.016, target_rx=0.0, target_ry=0.0, yc_override=None):
    """Guarantee garment vertex sits at least `min_clear` meters outside `torso_surface_pt`."""
    s = pts["s"]
    ca, sa = math.cos(a), math.sin(a)
    yc = (0.005 * s) if yc_override is None else yc_override
    gx = target_rx * ca
    gy = yc + target_ry * sa

    if z >= 0.79 * s:
        bp = torso_surface_pt(z, a, pts)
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
    """Sculpted anatomical torso & neck with real skin_body PBR."""
    s = pts["s"]
    z_bot = 0.805 * s
    z_top = 1.565 * s
    exposed = spec["costume"] in ("plebeian_wrap", "servus_exomis")
    n_z = 22 if exposed else 16
    n_seg = 20 if exposed else 16

    bm = bmesh.new()
    rings = []
    for iz in range(n_z):
        t = iz / (n_z - 1)
        z = lerp(z_bot, z_top, t)
        rings.append([torso_surface_pt(z, 2.0 * math.pi * j / n_seg, pts) for j in range(n_seg)])

    add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True, uv_u_scale=3.2, uv_v_scale=3.2)
    return finalize_mesh_obj("Body_Torso", bm, mats["skin"])


def build_head_and_face(spec, pts, mats):
    """
    Photorealistic anatomical human head with front-concentrated sculpting topology
    (zero cartoon marble eyeballs or tube lips!), seamless submental jaw-to-neck curve,
    calibrated 1-to-1 with our 360-degree head PBR textures, plus solid UV-mapped 3D ears.
    """
    s = pts["s"]
    jw = spec["jaw_width"]
    nh = spec.get("nose_hook", 1.0)
    bs = spec.get("brow_strength", 1.0)
    cf = spec.get("chin_fullness", 0.0)
    hc = Vector((0.0, -0.008 * s, 1.638 * s))

    bm = bmesh.new()

    # Non-uniform vertical rings: crisp submental curve under chin + dense eyes/nose/lips!
    lz_samples = [
        -0.122, -0.114, -0.107, -0.100, -0.092, -0.082, -0.071,
        -0.064, -0.058, -0.052, -0.044, -0.034, -0.028, -0.020,
        -0.011, -0.002, +0.004, +0.008, +0.013, +0.019, +0.025,
        +0.034, +0.046, +0.058, +0.070, +0.084, +0.096, +0.106, +0.1115,
    ]
    n_lon = 36  # 72% of columns concentrated across front face [-71.6 deg, +71.6 deg]!

    rings = []
    uv_grid = []

    for lz in lz_samples:
        rx = head_rx_profile(lz, jw)

        t_top = clamp(lz / HEAD_LM["lz_crown"], 0.0, 1.0)
        crown_c = math.sqrt(max(0.001, 1.0 - t_top * t_top))

        if lz >= 0.0:
            ry_f = 0.094 * crown_c
            ry_b = 0.102 * (crown_c ** 0.92)
            yc = 0.003 * (1.0 - t_top)
        elif lz >= -0.098:
            u_f = clamp(-lz / 0.098, 0.0, 1.0)
            ry_f = lerp(0.094, 0.075, u_f ** 1.35)
            occ = smoothstep(0.10, 0.95, u_f)
            ry_b = lerp(0.102, 0.054, occ)
            yc = lerp(0.003, 0.008, u_f)
        else:
            # Crisp anatomical submental floor curving cleanly inward inside Body_Torso's neck
            u_n = clamp((-lz - 0.098) / (0.122 - 0.098), 0.0, 1.0)
            u_s = u_n * u_n * (3.0 - 2.0 * u_n)
            ry_f = lerp(0.075, 0.038, u_s)
            ry_b = lerp(0.054, 0.042, u_s)
            yc = lerp(0.008, 0.010, u_s)
            rx = lerp(rx, 0.041, u_s)

        v_uv = clamp((lz - HEAD_LM["lz_neck_bot"]) / (HEAD_LM["lz_crown"] - HEAD_LM["lz_neck_bot"]), 0.0, 1.0)
        ring = []
        uv_row = []

        for j in range(n_lon + 1):
            u_uv = j / float(n_lon)
            uv_row.append((u_uv, v_uv))
            if j == n_lon:
                continue

            az = az_from_head_u(u_uv)
            sa = math.sin(az)
            ca = math.cos(az)

            # Smoothly taper rear jaw-to-neck width behind the ear so there is ZERO corner shelf
            rear_neck_taper = smoothstep(-0.055, -0.105, lz) * smoothstep(0.15, -0.35, ca)
            rx_eff = lerp(rx, min(rx, 0.050), rear_neck_taper * 0.72)
            lx = rx_eff * sa
            ry = ry_f if ca >= 0.0 else ry_b
            ly = yc - ry * ca
            lz_out = lz

            jaw_corner = gauss(abs(az), math.radians(58.0), math.radians(16.0)) * gauss(lz, -0.068, 0.020)
            lx += math.copysign(0.0045 * jw * jaw_corner, sa)

            temple = gauss(abs(az), math.radians(58.0), math.radians(14.0)) * gauss(lz, +0.032, 0.022)
            lx -= math.copysign(0.0028 * temple, sa)

            if ca > 0.15 and lz > -0.108 and lz < +0.092:
                fwd = smoothstep(0.15, 0.45, ca)
                ly += 0.0045 * fwd * (ca ** 2) * gauss(lz, -0.010, 0.055)

                # 1. Classical Roman Brow Ridge & Glabella (lz = +0.024)
                brow_arch = gauss(lz, HEAD_LM["lz_brow"] + 0.002 * gauss(abs(lx), 0.028, 0.016), 0.011)
                brow_w = gauss(lx, 0.0, 0.044)
                ly -= 0.0068 * bs * fwd * brow_arch * brow_w

                # 2. Recessed Orbital Eye Sockets + Subtle Eyelid Hood + Gentle Convex Eyeball Mound
                for sx in (+1.0, -1.0):
                    ex = lx - sx * HEAD_LM["x_eye"]
                    ez = lz - HEAD_LM["lz_eye"]
                    orb = math.exp(-((ex / 0.019) ** 2 + ((ez - 0.001) / 0.014) ** 2))
                    ly += 0.0080 * fwd * orb
                    ball = math.exp(-((ex / 0.0110) ** 2 + (ez / 0.0076) ** 2))
                    ly -= 0.0024 * fwd * ball
                    up_lid = math.exp(-((ex / 0.0135) ** 2 + ((ez - 0.0068) / 0.0036) ** 2))
                    lo_lid = math.exp(-((ex / 0.0125) ** 2 + ((ez + 0.0062) / 0.0032) ** 2))
                    ly -= 0.0022 * fwd * (up_lid + 0.65 * lo_lid)

                # 3. Classical Roman Nose (smooth nasion curve & noble profile in 3/4 view!)
                nose_w = lerp(0.0100, 0.0138, smoothstep(+0.014, -0.028, lz))
                nose_mask_z = smoothstep(+0.022, -0.002, lz) * smoothstep(-0.041, -0.027, lz)
                nose_bridge = gauss(lx, 0.0, nose_w) * nose_mask_z
                aquiline_bump = 1.0 + 0.16 * nh * gauss(lz, -0.008, 0.013) + 0.36 * gauss(lz, HEAD_LM["lz_nose_tip"], 0.0095)
                ly -= 0.0155 * fwd * nose_bridge * aquiline_bump
                alae = (gauss(lx, +0.0142, 0.0065) + gauss(lx, -0.0142, 0.0065)) * gauss(lz, -0.030, 0.0065)
                ly -= 0.0052 * fwd * alae
                nostril = (gauss(lx, +0.0085, 0.0040) + gauss(lx, -0.0085, 0.0040)) * gauss(lz, -0.0345, 0.0035)
                ly += 0.0024 * fwd * nostril

                # 4. Zygomatic Cheekbones
                cheek = (gauss(lx, +0.043, 0.016) + gauss(lx, -0.043, 0.016)) * gauss(lz, -0.016, 0.018)
                ly -= 0.0065 * fwd * cheek
                lx += math.copysign(0.0026 * cheek, lx)
                sub_cheek = (gauss(lx, +0.046, 0.014) + gauss(lx, -0.046, 0.014)) * gauss(lz, -0.048, 0.016)
                ly += 0.0030 * fwd * sub_cheek

                # 5. Sculpted Anatomical Mouth
                mouth_barrel = gauss(lx, 0.0, 0.028) * gauss(lz, HEAD_LM["lz_mouth"], 0.022)
                ly -= 0.0045 * fwd * mouth_barrel
                philtrum = gauss(lx, 0.0, 0.0055) * gauss(lz, -0.043, 0.0065)
                ly += 0.0018 * fwd * philtrum

                lip_w = gauss(lx, 0.0, 0.021)
                cupid = 0.0014 * gauss(abs(lx), 0.0065, 0.0055)
                up_lip = gauss(lz, HEAD_LM["lz_mouth"] + 0.0055 + cupid, 0.0042) * lip_w
                seam = gauss(lz, HEAD_LM["lz_mouth"], 0.0026) * gauss(lx, 0.0, 0.024)
                lo_lip = gauss(lz, HEAD_LM["lz_mouth"] - 0.0060, 0.0046) * gauss(lx, 0.0, 0.019)
                mento = gauss(lz, HEAD_LM["lz_mouth"] - 0.015, 0.0055) * gauss(lx, 0.0, 0.018)
                ly -= (0.0052 * up_lip - 0.0046 * seam + 0.0056 * lo_lip - 0.0036 * mento) * fwd

                # 6. Sculpted Classical Roman Chin & Beard Jaw Fullness
                chin = gauss(lz, -0.090, 0.013) * gauss(lx, 0.0, 0.022 * jw)
                ly -= (0.0092 + 0.0042 * cf) * fwd * chin
                lz_out -= (0.0028 + 0.0028 * cf) * fwd * chin

            ring.append(hc + Vector((lx * s, ly * s, lz_out * s)))

        rings.append(ring)
        uv_grid.append(uv_row)

    add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True, close_u=True, uv_grid=uv_grid)
    head_obj = finalize_mesh_obj("Body_Head", bm, mats["head"])
    parts = [(head_obj, "head")]

    # Solid Deeply-Anchored Sculpted 3D Ears (curved C-helix rim, concave concha bowl, zero attachment gap!)
    bm_ears = bmesh.new()
    for side in (+1, -1):
        ear_rings = []
        ear_uvs = []
        n_er, n_es = 6, 12
        for ie in range(n_er):
            u = ie / (n_er - 1)
            ear_ring = []
            ear_uv_row = []
            scale_u = math.sin(u * math.pi * 0.72 + 0.28)
            for j in range(n_es + 1):
                a = 2.0 * math.pi * (j % n_es) / n_es
                ca_e, sa_e = math.cos(a), math.sin(a)
                lobe_t = 0.70 if sa_e < -0.25 else 1.0
                ez = 0.027 * s * sa_e * lerp(0.72, 1.0, scale_u)
                ey = 0.0145 * s * ca_e * lobe_t * lerp(0.72, 1.0, scale_u) + 0.0055 * s * sa_e + 0.006 * s * u
                eu = clamp(0.46 + (ey - 0.004 * s) / (0.030 * s), 0.04, 0.96)
                ev = clamp(0.50 + ez / (0.056 * s), 0.04, 0.96)
                ear_uv_row.append((eu, ev))
                if j == n_es:
                    continue
                rear_flare = smoothstep(-0.55, 0.85, ca_e)
                # Anchor ie=0 deeply inside skull (0.058*s) so zero gap or shadow hole ever appears!
                ex = side * (lerp(0.058, 0.071, smoothstep(0.0, 0.30, u)) * s + (0.002 + 0.0105 * rear_flare) * s * math.sin(u * math.pi * 0.88))
                # Distinct concave concha bowl in anterior-center of ear
                if u > 0.35 and ca_e < 0.35 and abs(sa_e) < 0.65:
                    ex -= side * 0.0055 * s * smoothstep(0.35, 0.90, u)
                ear_ring.append(hc + Vector((ex, ey + 0.014 * s, ez - 0.007 * s)))
            ear_rings.append(ear_ring)
            ear_uvs.append(ear_uv_row)
        add_loft_rings(bm_ears, ear_rings, mat_index=0, cap_start=False, cap_end=True, close_u=True, uv_grid=ear_uvs)
    parts.append((finalize_mesh_obj("Body_Ears", bm_ears, mats["ear"]), "head"))

    return parts


def build_hair_and_beard(spec, pts, mats):
    """
    Build smooth, close-fitting classical Roman hair volume (smooth rounded crown silhouette,
    ZERO top polygon faceting, ZERO pointy sideburn fangs, ZERO guard helmet poke-through!).
    Lower tapered sideburns blend seamlessly on the skin via HeadAlbedo's feathered scalp fade.
    """
    s = pts["s"]
    hc = Vector((0.0, -0.008 * s, 1.638 * s))
    style = spec["hair_style"]
    parts = []

    bm = bmesh.new()
    is_guard = (style == "guard_short")
    # Smooth high-resolution crown silhouette on uncovered heads; ultra-compact on Guard inside helmet
    n_lat = 6 if is_guard else 16
    n_lon = 14 if is_guard else 40

    thickness = {
        "caesar_curls":   0.0086 * s,
        "curly_full":     0.0110 * s,
        "senator_caesar": 0.0074 * s,
        "gaius_waves":    0.0100 * s,
        "servus_cropped": 0.0058 * s,
        "guard_short":    0.0018 * s,
    }.get(style, 0.0085 * s)

    curl_amp = {
        "caesar_curls":   0.0019 * s,
        "curly_full":     0.0026 * s,
        "senator_caesar": 0.0014 * s,
        "gaius_waves":    0.0023 * s,
        "servus_cropped": 0.0011 * s,
        "guard_short":    0.0004 * s,
    }.get(style, 0.0018 * s)

    # Graceful, smooth classical Roman hairline curving cleanly around rounded forehead, temples & ear arch
    # (closely-cropped tapered sideburns below lz=+0.016 blend smoothly on HeadAlbedo!)
    fringe_dip = -0.0035 if style in ("caesar_curls", "curly_full") else (0.0025 if style == "senator_caesar" else -0.001)
    temple_rec = +0.0075 if style == "senator_caesar" else (+0.0030 if style == "gaius_waves" else 0.0)
    az_deg_nodes = [0.0, 22.0, 42.0, 58.0, 74.0, 92.0, 114.0, 146.0, 180.0]
    lz_hair_nodes = [
        HEAD_LM["lz_hairline"] + fringe_dip,                       # 0 deg forehead center
        HEAD_LM["lz_hairline"] + fringe_dip - 0.001 + temple_rec * 0.4,  # 22 deg soft forehead curve
        HEAD_LM["lz_hairline"] - 0.009 + temple_rec,               # 42 deg rounded forehead corner
        +0.036,                                                    # 58 deg graceful temple sweep
        +0.015,                                                    # 74 deg upper sideburn root (no fang!)
        +0.022,                                                    # 92 deg cleanly arching over ear
        -0.016,                                                    # 114 deg descending behind ear
        -0.044,                                                    # 146 deg rear nape curve
        -0.054,                                                    # 180 deg center nape
    ]

    def _hairline_lz(abs_az_deg):
        for k in range(len(az_deg_nodes) - 1):
            a0, a1 = az_deg_nodes[k], az_deg_nodes[k + 1]
            if a0 <= abs_az_deg <= a1:
                t = (abs_az_deg - a0) / max(1e-5, a1 - a0)
                t = t * t * (3.0 - 2.0 * t)
                return lerp(lz_hair_nodes[k], lz_hair_nodes[k + 1], t)
        return lz_hair_nodes[-1]

    rings = []
    for il in range(n_lat):
        # Concentrate extra rings near the top crown so top-of-head silhouette is 100% smooth & round!
        u_lin = il / (n_lat - 1)
        u = math.sin(u_lin * 0.5 * math.pi) ** 1.15
        ring = []
        for j in range(n_lon):
            az = lerp(-math.pi, +math.pi, j / float(n_lon))
            sa = math.sin(az)
            ca = math.cos(az)
            abs_az_deg = math.degrees(abs(az))

            lz_min = _hairline_lz(abs_az_deg)
            if abs_az_deg < 44.0:
                w_front = 1.0 - smoothstep(24.0, 44.0, abs_az_deg)
                lz_min += w_front * (0.0018 * math.sin(az * 5.0 + 0.7) + 0.0010 * math.cos(az * 10.0 - 0.4))

            lz = lerp(lz_min, HEAD_LM["lz_crown"] + 0.0015, u ** 0.88)
            t_top = clamp(lz / HEAD_LM["lz_crown"], 0.0, 1.0)
            crown_c = math.sqrt(max(0.002, 1.0 - t_top * t_top))

            # Organic asymmetrical swept hair clumps (zero vertical ribs)
            swirl = az + (0.55 if style in ("caesar_curls", "senator_caesar") else 0.35) * u
            lock_wave = (
                0.48 * math.sin(swirl * 5.0 + u * 5.5 + 0.7)
                + 0.34 * math.cos(swirl * 8.0 - u * 4.2 + 1.8)
                + 0.18 * math.sin(az * 13.0 + u * 7.0 - 0.5)
            )
            edge_taper = smoothstep(0.0, 0.34, u_lin)
            sideburn_taper = smoothstep(-0.025, 0.055, lz)
            side_slim = 0.28 + 0.72 * smoothstep(0.025, 0.100, lz)
            crown_lift = 1.0 + 0.20 * gauss(u_lin, 0.65, 0.30)

            if is_guard:
                under_helmet = smoothstep(+0.018, +0.042, lz)
                rad_add = lerp(-0.0010 * s, thickness * sideburn_taper, edge_taper) - 0.0045 * s * under_helmet
                z_add = 0.0
            else:
                rad_add = (
                    lerp(-0.0014 * s, thickness * crown_lift * (0.22 + 0.78 * sideburn_taper), edge_taper)
                    + curl_amp * lock_wave * edge_taper * sideburn_taper
                )
                z_add = max(0.0, rad_add) * 0.94 * (max(0.0, t_top) ** 0.85)

            rx_s = head_rx_profile(lz, spec["jaw_width"]) * s + rad_add * side_slim
            if lz >= 0.0:
                ry_f = 0.094 * crown_c * s
                ry_b = 0.102 * (crown_c ** 0.92) * s
                yc = 0.003 * (1.0 - t_top) * s
            else:
                u_f = clamp(-lz / 0.098, 0.0, 1.0)
                ry_f = lerp(0.094, 0.075, u_f ** 1.35) * s
                ry_b = lerp(0.102, 0.054, smoothstep(0.10, 0.95, u_f)) * s
                yc = lerp(0.003, 0.008, u_f) * s

            ry_scale = (0.34 + 0.66 * smoothstep(0.020, 0.098, lz)) if ca >= 0 else (0.55 + 0.45 * smoothstep(-0.015, 0.085, lz))
            ry_s = (ry_f if ca >= 0 else ry_b) + rad_add * ry_scale

            ring.append(hc + Vector((rx_s * sa, yc - ry_s * ca, lz * s + z_add)))
        rings.append(ring)

    add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True, uv_u_scale=2.2, uv_v_scale=2.6)
    parts.append((finalize_mesh_obj("Body_Hair", bm, mats["hair"]), "head"))
    return parts


def build_arms_and_hands(spec, pts, mats):
    """
    Anatomically sculpted continuous deltoid -> bicep/tricep -> forearm loft
    + natural tapered palm, thumb, and relaxed curled fingers.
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
        p_in = sh + Vector((-side * 0.068 * s, 0.0, -0.010 * s))
        p_ctrl = sh + Vector((-side * 0.004 * s, 0.0, -0.004 * s))
        p_mid_ua = sh.lerp(el, 0.30)

        centers, r_lat, r_thk = [], [], []
        for i in range(7):
            u = i / 6.0
            om = 1.0 - u
            p = (om * om) * p_in + (2.0 * om * u) * p_ctrl + (u * u) * p_mid_ua
            dome = math.sin(clamp(u, 0.0, 1.0) * math.pi * 0.82 + 0.16)
            centers.append(p)
            r_lat.append((0.043 + 0.0145 * dome) * s * (0.94 + 0.06 * cs))
            r_thk.append((0.044 + 0.0155 * dome) * s * (0.94 + 0.06 * cs))

        for i in range(1, 7):
            v = lerp(0.30, 1.0, i / 6.0)
            p = sh.lerp(el, v)
            bicep = gauss(v, 0.48, 0.24)
            centers.append(p)
            r_lat.append((0.040 + 0.0115 * bicep - 0.0055 * v) * s * (0.94 + 0.06 * cs))
            r_thk.append((0.042 + 0.0135 * bicep - 0.0065 * v) * s * (0.94 + 0.06 * cs))

        hand_dir = (ha - wr).normalized()
        for i in range(1, 8):
            v = i / 7.0
            p = el.lerp(wr + hand_dir * (0.012 * s), v)
            brach = gauss(v, 0.24, 0.22)
            centers.append(p)
            r_lat.append(lerp(0.038, 0.023, v) * s + 0.0095 * brach * s)
            r_thk.append(lerp(0.036, 0.029, v) * s + 0.0085 * brach * s)

        tube_along_points(bm, centers, r_lat, r_thk, n_seg=14, cap_start=True, cap_end=True,
                          uv_u_scale=2.2, uv_v_scale=3.5, ref_up=Vector((0, -1, 0)))
        parts.append((finalize_mesh_obj(f"Body_Arm{side_name}", bm, mats["skin"]), f"arm_{side_name}"))

        bm_h = bmesh.new()
        palm_in = Vector((-side, 0.0, 0.0))
        palm_fwd = hand_dir.cross(palm_in).normalized()
        if palm_fwd.y > 0:
            palm_fwd = -palm_fwd
        palm_in = palm_fwd.cross(hand_dir).normalized()
        if palm_in.x * (-side) < 0:
            palm_in = -palm_in

        palm_len = 0.082 * s
        p_pts = [wr - hand_dir * (0.008 * s), wr + hand_dir * (palm_len * 0.35),
                 wr + hand_dir * (palm_len * 0.72), wr + hand_dir * palm_len]
        tube_along_points(bm_h, p_pts, [0.028 * s, 0.035 * s, 0.039 * s, 0.036 * s],
                          [0.021 * s, 0.017 * s, 0.014 * s, 0.012 * s], n_seg=8,
                          cap_start=True, cap_end=True, uv_u_scale=1.2, uv_v_scale=2.5, ref_up=palm_in)

        grip = (is_guard and side_name == "R")
        knuckle_base = wr + hand_dir * (palm_len * 0.94)
        for idx_f, (f_off, f_len, f_rad) in enumerate([
            (+0.026, 0.072, 0.0082), (+0.009, 0.078, 0.0085),
            (-0.009, 0.073, 0.0081), (-0.025, 0.058, 0.0071),
        ]):
            f0 = knuckle_base + palm_fwd * (f_off * s)
            if grip:
                f1 = f0 + hand_dir * (f_len * 0.36 * s) + palm_in * (0.014 * s)
                f2 = f1 + hand_dir * (f_len * 0.16 * s) + palm_in * (0.028 * s)
                f3 = f2 - hand_dir * (f_len * 0.22 * s) + palm_in * (0.016 * s)
            else:
                curl = 1.0 + 0.14 * idx_f
                f1 = f0 + hand_dir * (f_len * 0.42 * s) + palm_in * (0.008 * curl * s)
                f2 = f1 + hand_dir * (f_len * 0.33 * s) + palm_in * (0.015 * curl * s)
                f3 = f2 + hand_dir * (f_len * 0.22 * s) + palm_in * (0.017 * curl * s)
            tube_along_points(
                bm_h, [f0, f1, f2, f3],
                [f_rad * s, f_rad * 0.90 * s, f_rad * 0.78 * s, f_rad * 0.58 * s],
                [f_rad * 0.92 * s, f_rad * 0.86 * s, f_rad * 0.74 * s, f_rad * 0.54 * s],
                n_seg=5, uv_u_scale=0.6, uv_v_scale=1.5, ref_up=palm_in,
            )

        t0 = wr + hand_dir * (0.024 * s) + palm_fwd * (0.025 * s) + palm_in * (0.006 * s)
        if grip:
            t1 = t0 + hand_dir * (0.028 * s) + palm_fwd * (0.022 * s) + palm_in * (0.016 * s)
            t2 = t1 + hand_dir * (0.016 * s) + palm_fwd * (0.006 * s) + palm_in * (0.024 * s)
        else:
            t1 = t0 + hand_dir * (0.031 * s) + palm_fwd * (0.023 * s) + palm_in * (0.010 * s)
            t2 = t1 + hand_dir * (0.025 * s) + palm_fwd * (0.012 * s) + palm_in * (0.014 * s)
        tube_along_points(bm_h, [t0, t1, t2],
                          [0.0110 * s, 0.0098 * s, 0.0078 * s],
                          [0.0100 * s, 0.0090 * s, 0.0070 * s],
                          n_seg=5, uv_u_scale=0.6, uv_v_scale=1.5, ref_up=palm_in)

        parts.append((finalize_mesh_obj(f"Body_Hand{side_name}", bm_h, mats["skin"]), f"hand_{side_name}"))

    return parts


def build_legs_feet_and_sandals(spec, pts, mats):
    """
    Sculpted muscular thighs, patella, calves, Achilles taper, anatomical feet,
    and grounded Roman leather sandals (sole flat at z = 0.000m!).
    """
    s = pts["s"]
    parts = []
    sandal_mat = (
        mats["leather_dark"]
        if spec["costume"] in ("senator_toga", "guard_lorica", "gaius_architect", "merchant_tunic")
        else mats["leather_tan"]
    )

    for side_name, side in [("L", +1), ("R", -1)]:
        hp, kn, ak = pts[f"hip{side_name}"], pts[f"knee{side_name}"], pts[f"ankle{side_name}"]

        bm = bmesh.new()
        n_th, n_sh, n_seg = 10, 10, 14
        rings = []

        top_p = hp + Vector((0.0, 0.0, 0.045 * s))
        for i in range(n_th):
            v = i / (n_th - 1)
            p = top_p.lerp(kn, v)
            quad = gauss(v, 0.36, 0.28)
            rx = lerp(0.087, 0.055, v) * s + 0.0085 * quad * s
            ry_f = lerp(0.085, 0.057, v) * s + 0.0125 * quad * s
            ry_b = lerp(0.091, 0.055, v) * s + 0.008 * gauss(v, 0.25, 0.25) * s
            ring = []
            for j in range(n_seg):
                a = 2.0 * math.pi * j / n_seg
                ca, sa = math.cos(a), math.sin(a)
                ry = ry_f if sa < 0 else ry_b
                y = p.y + ry * sa - (0.0075 * s * gauss(v, 0.96, 0.075) * gauss(ca, 0.0, 0.42) if sa < 0 else 0.0)
                ring.append(Vector((p.x + rx * ca, y, p.z)))
            rings.append(ring)

        for i in range(1, n_sh):
            v = i / (n_sh - 1)
            p = kn.lerp(ak, v)
            calf = gauss(v, 0.32, 0.21)
            rx = lerp(0.054, 0.035, v) * s + 0.0125 * calf * s
            ry_f = lerp(0.055, 0.039, v) * s + 0.004 * calf * s
            ry_b = lerp(0.053, 0.042, v) * s + 0.023 * calf * s
            ring = []
            for j in range(n_seg):
                a = 2.0 * math.pi * j / n_seg
                ca, sa = math.cos(a), math.sin(a)
                ry = ry_f if sa < 0 else ry_b
                crest = 0.004 * s * gauss(ca, 0.0, 0.28) * (1.0 - v) if sa < 0 else 0.0
                malleolus = 0.0035 * s * gauss(v, 0.95, 0.08) * gauss(abs(ca), 1.0, 0.25)
                ring.append(Vector((p.x + (rx + malleolus) * ca, p.y + ry * sa - crest, p.z)))
            rings.append(ring)

        add_loft_rings(bm, rings, mat_index=0, cap_start=True, cap_end=True, uv_u_scale=2.6, uv_v_scale=3.4)
        parts.append((finalize_mesh_obj(f"Body_Leg{side_name}", bm, mats["skin"]), f"leg_{side_name}"))

        bm_f = bmesh.new()
        z_sole_top = 0.016 * s
        foot_rings = []
        n_fseg = 10
        for y_off, hw, z_lo, z_hi in [
            (+0.056, 0.032, z_sole_top + 0.008, 0.072),
            (+0.032, 0.037, z_sole_top,         0.088),
            (+0.000, 0.038, z_sole_top,         0.084),
            (-0.045, 0.040, z_sole_top + 0.002, 0.064),
            (-0.095, 0.046, z_sole_top,         0.046),
            (-0.138, 0.045, z_sole_top,         0.033),
            (-0.166, 0.031, z_sole_top + 0.003, 0.024),
        ]:
            z_hi_w = z_hi * s
            zc, rz = 0.5 * (z_lo + z_hi_w), 0.5 * (z_hi_w - z_lo)
            x_bias = -side * 0.004 * s * smoothstep(-0.05, -0.16, y_off)
            ring = []
            for j in range(n_fseg):
                a = 2.0 * math.pi * j / n_fseg
                ca, sa = math.cos(a), math.sin(a)
                z_pt = max(z_lo, zc + rz * sa * 1.15) if sa < 0 else zc + rz * sa
                y_toe = y_off * s - (0.006 * s * smoothstep(0.2, 0.85, ca * (-side)) if y_off < -0.13 and ca * (-side) > 0.2 else 0.0)
                ring.append(Vector((ak.x + x_bias + hw * s * ca, ak.y + y_toe, z_pt)))
            foot_rings.append(ring)
        add_loft_rings(bm_f, foot_rings, mat_index=0, cap_start=True, cap_end=True, uv_u_scale=1.5, uv_v_scale=2.5)
        parts.append((finalize_mesh_obj(f"Body_Foot{side_name}", bm_f, mats["skin"]), f"foot_{side_name}"))

        # Grounded Roman Leather Sandal (sole flat at z = 0.000m + flat 4-sided leather straps!)
        bm_s = bmesh.new()
        sole_rings = []
        for y_off, hw in [(+0.064, 0.035), (+0.034, 0.042), (-0.015, 0.041),
                          (-0.060, 0.044), (-0.108, 0.051), (-0.150, 0.049), (-0.176, 0.034)]:
            ring = []
            for j in range(10):
                a = 2.0 * math.pi * j / 10
                ca, sa = math.cos(a), math.sin(a)
                zp = 0.0 if sa < 0 else 0.017 * s
                if abs(sa) < 0.35:
                    zp = 0.0085 * s + 0.0085 * s * (sa / 0.35)
                ring.append(Vector((ak.x + hw * s * ca, ak.y + y_off * s, zp)))
            sole_rings.append(ring)
        add_loft_rings(bm_s, sole_rings, mat_index=0, cap_start=True, cap_end=True, uv_u_scale=2.0, uv_v_scale=2.0)

        for y_st, w_st, h_st in [(-0.115 * s, 0.048 * s, 0.044 * s), (-0.055 * s, 0.043 * s, 0.064 * s), (-0.005 * s, 0.042 * s, 0.078 * s)]:
            arc = [
                Vector((ak.x + w_st * math.cos(math.pi * k / 6.0), ak.y + y_st,
                        0.014 * s + (h_st - 0.014 * s) * math.sin(math.pi * k / 6.0)))
                for k in range(7)
            ]
            tube_along_points(bm_s, arc, [0.0065 * s] * 7, [0.0030 * s] * 7, n_seg=4, ref_up=Vector((0, -1, 0)))

        n_ank_wraps = 2 if spec["costume"] == "guard_lorica" else 1
        for iw in range(n_ank_wraps):
            zw = (0.095 + iw * 0.032) * s
            rw = (0.044 + iw * 0.002) * s
            ank_ring = [
                Vector((ak.x + rw * math.cos(2.0 * math.pi * k / 10.0),
                        ak.y + rw * 1.12 * math.sin(2.0 * math.pi * k / 10.0), zw))
                for k in range(11)
            ]
            tube_along_points(bm_s, ank_ring, [0.0055 * s] * 11, [0.0035 * s] * 11, n_seg=4,
                              cap_start=False, cap_end=False, ref_up=Vector((0, 0, 1)))

        parts.append((finalize_mesh_obj(f"Sandal_{side_name}", bm_s, sandal_mat, auto_uv=True), f"foot_{side_name}"))

    return parts


# =============================================================================
# GRAVITY-DRAPED ROMAN GARMENT & ARMOR SCULPTORS (ALL 6 CHARACTERS)
# =============================================================================

def _make_tunic_sleeves(pts, mat, length_frac=0.45, flare=1.16, name_prefix="TunicSleeve"):
    """Natural draped short Roman tunic sleeves with organic gravity folds & turned cuff hems."""
    s = pts["s"]
    parts = []
    for side_name, side in [("L", +1), ("R", -1)]:
        sh = pts[f"shoulder{side_name}"]
        el = pts[f"elbow{side_name}"]
        p_in = sh + Vector((-side * 0.068 * s, 0.0, -0.010 * s))
        p_ctrl = sh + Vector((-side * 0.004 * s, 0.0, -0.008 * s))
        p_end = sh.lerp(el, length_frac)
        bm = bmesh.new()
        n_r, n_seg = 9, 18
        pts_c = [
            ((1 - u) ** 2) * p_in + (2 * (1 - u) * u) * p_ctrl + (u * u) * p_end
            for u in [ir / (n_r - 1) for ir in range(n_r)]
        ]
        rings = []
        for ir in range(n_r):
            u = ir / (n_r - 1)
            c = pts_c[ir]
            d = (pts_c[min(ir + 1, n_r - 1)] - pts_c[max(ir - 1, 0)]).normalized()
            bx = d.cross(Vector((0, -1, 0))).normalized()
            by = bx.cross(d).normalized()
            r = lerp(0.066, 0.061 * flare, u) * s + 0.004 * s * math.sin(u * math.pi)
            ring = []
            for j in range(n_seg):
                a = 2.0 * math.pi * j / n_seg
                fold = 0.0052 * s * organic_drape_fold(a, u, seed=side * 0.7) * u
                pt = c + bx * ((r + fold) * math.cos(a)) + by * ((r + fold) * math.sin(a))
                if pt.z > sh.z + 0.035 * s:
                    pt.z = lerp(pt.z, sh.z + 0.035 * s, 0.65 * (1.0 - u))
                # Gravity sag on hanging underside of sleeve cuff
                pt.z -= 0.013 * s * (u ** 1.1) * max(0.0, -math.cos(a))
                ring.append(pt)
            rings.append(ring)
        add_hemmed_cloth_shell(bm, rings, thickness=0.0065 * s, close_u=True,
                               uv_u_scale=1.6, uv_v_scale=3.8, turn_bottom=0, turn_top=2)
        parts.append((finalize_mesh_obj(f"{name_prefix}_{side_name}", bm, mat), f"sleeve_{side_name}"))
    return parts


def _tunic_point(v, a, pts, z_bot, z_top, skirt_rx, skirt_ry, belt_v=0.55,
                 blouse_amt=0.0, min_clear=0.019, fold_amp=0.018, neck_dip_front=0.042, seed=0.0):
    """
    Collision-free gravity-draped Roman tunic surface evaluator with authentic waist cinching,
    natural bloused kolpos overhang, deep sculptural pleats, and organic gravity hem undulation.
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    ca, sa = math.cos(a), math.sin(a)

    z = lerp(z_bot, z_top, v)
    if v > 0.88:
        nt = smoothstep(0.88, 1.0, v)
        z -= (neck_dip_front if sa < 0 else neck_dip_front * 0.45) * s * nt * gauss(ca, 0.0, 0.42)

    if v < belt_v:
        u = v / max(1e-5, belt_v)
        hip_full = gauss(z / s, 0.86, 0.12)
        rx_t = (lerp(skirt_rx, 0.162 * ws, u ** 1.25) + 0.028 * hip_full) * w
        ry_t = (lerp(skirt_ry, 0.128 * ws, u ** 1.25) + 0.020 * hip_full) * s
    else:
        rx_t = 0.162 * ws * w
        ry_t = 0.128 * ws * s

    extra_clear = min_clear
    if blouse_amt > 0.0:
        # Organic asymmetric kolpos overhang spilling slightly over the belt
        bl_asym = 0.78 + 0.38 * math.sin(a * 3.0 + 0.8 + seed)
        bl = gauss(v, belt_v + 0.082, 0.048) * bl_asym
        extra_clear += blouse_amt * bl
        rx_t += blouse_amt * bl * w
        ry_t += blouse_amt * bl * s
        # Slight downward gravity droop of bloused kolpos fabric
        z -= 0.018 * s * bl * (blouse_amt / 0.024)

    # Genuine belted waist cinch pulling cloth cleanly beneath leather belt
    cinch = gauss(v, belt_v, 0.036)
    rx_t -= 0.015 * cinch * w
    ry_t -= 0.012 * cinch * s
    extra_clear = max(0.011, extra_clear - 0.009 * cinch)

    pt = torso_clearance_pt(z, a, pts, min_clear=extra_clear, target_rx=rx_t, target_ry=ry_t)

    # Deep asymmetric gravity pleats radiating down from belt cinch + sculptural upper chest gathers
    skirt_w = smoothstep(belt_v + 0.02, 0.0, v) * (1.0 - 0.80 * cinch)
    upper_w = smoothstep(belt_v + 0.02, belt_v + 0.18, v) * smoothstep(0.98, 0.74, v)
    f_val = organic_drape_fold(a, v, seed=seed, diag=0.20)
    fold = (fold_amp * skirt_w + 0.0072 * upper_w) * s * f_val
    radial = Vector((pt.x, pt.y - 0.005 * s, 0.0))
    if radial.length > 1e-5:
        radial.normalize()
    pt.x += radial.x * fold
    pt.y += radial.y * fold

    # Subtle natural hem undulation from heavy pleated cloth gravity
    if v < 0.20:
        pt.z -= 0.011 * s * (1.0 - v / 0.20) * max(0.0, f_val)
    return pt


def build_plebeian_costume(spec, pts, mats):
    """
    Everyday Roman citizen bather:
    - Thick woven cream-linen bath wrap with deep asymmetric hip gathers, crisp overlapping
      diagonal front towel fold, folded waist sash & natural hanging tucked towel tail.
    """
    s = pts["s"]
    w = pts["w"]
    parts = []

    bm = bmesh.new()
    n_z, n_seg = 18, 42
    z_bot, z_top = 0.550 * s, 1.008 * s
    rings = []
    for iz in range(n_z):
        v = iz / (n_z - 1)
        z = lerp(z_bot, z_top, v)
        rx_t = lerp(0.220, 0.162, v ** 1.15) * w + 0.018 * s * gauss(v, 0.62, 0.24)
        ry_t = lerp(0.162, 0.128, v ** 1.15) * s + 0.018 * s * gauss(v, 0.62, 0.24)
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            ca, sa = math.cos(a), math.sin(a)
            pt = torso_clearance_pt(z, a, pts, min_clear=0.018, target_rx=rx_t, target_ry=ry_t, yc_override=0.008 * s)
            f_val = organic_drape_fold(a, v, seed=1.1, diag=0.38)
            fold = (0.0195 * (1.0 - 0.48 * v) + 0.0045) * s * f_val
            # Overlapping front wrap diagonal step edge
            flap_step = 0.016 * s * smoothstep(-0.14, 0.18, ca - 0.35 * (1.0 - v)) * (1.0 if sa < 0 else 0.0)
            rad = Vector((pt.x, pt.y - 0.008 * s, 0.0))
            if rad.length > 1e-5:
                rad.normalize()
            pt.x += rad.x * (fold + flap_step)
            pt.y += rad.y * (fold + flap_step)
            # Natural front wrap V-slit lift at bottom hem
            if v < 0.26 and sa < -0.45:
                pt.z += 0.030 * s * (1.0 - v / 0.26) * gauss(ca, 0.15, 0.32)
            ring.append(pt)
        rings.append(ring)

    add_hemmed_cloth_shell(bm, rings, thickness=0.010 * s, close_u=True,
                           uv_u_scale=3.8, uv_v_scale=3.8, turn_bottom=2, turn_top=2)
    parts.append((finalize_mesh_obj("Plebeian_BathWrap", bm, mats["cloth_main"]), "skirt"))

    # Folded rolled towel waist sash + tucked hanging sash tail
    bm_sash = bmesh.new()
    sash_rings = []
    for iz in range(7):
        v = iz / 6.0
        z = lerp(0.952, 1.032, v) * s
        bulge = math.sin(v * math.pi)
        ring = []
        for j in range(36):
            a = 2.0 * math.pi * j / 36
            ripple = 0.0075 * organic_drape_fold(a, v, seed=2.4) * bulge
            ring.append(torso_clearance_pt(z, a, pts, min_clear=0.025 + 0.018 * bulge + ripple, yc_override=0.006 * s))
        sash_rings.append(ring)
    add_loft_rings(bm_sash, sash_rings, cap_start=True, cap_end=True, uv_u_scale=4.0, uv_v_scale=4.0)

    tail_rings = []
    for it in range(8):
        u = it / 7.0
        zt = lerp(0.99, 0.70, u) * s
        wt = lerp(0.036, 0.056, u) * s
        xt = lerp(0.125, 0.168, u) * w
        yt = lerp(-0.132, -0.154, u) * s
        ring = []
        for j in range(12):
            a = 2.0 * math.pi * j / 12
            pleat = 0.005 * s * math.sin(a * 3.0 + u * 2.5) * u
            ring.append(Vector((xt + wt * math.cos(a), yt + (0.011 * s + pleat) * math.sin(a), zt)))
        tail_rings.append(ring)
    add_loft_rings(bm_sash, tail_rings, cap_start=True, cap_end=True, uv_u_scale=1.5, uv_v_scale=3.8)
    parts.append((finalize_mesh_obj("Plebeian_WaistSash", bm_sash, mats["cloth_accent"]), "belt"))

    return parts


def build_merchant_costume(spec, pts, mats):
    """
    Wealthy Roman Merchant:
    - Warm saffron-ochre woven wool tunic with deep bloused kolpos overhang & sculpted gravity pleats
    - Continuous deep wine-burgundy clavi stripes front & back
    - Dark leather belt, gleaming brass buckle & plump pleated leather coin pouch
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    parts = []

    n_z, n_seg = 22, 38
    z_bot, z_top = 0.415 * s, 1.448 * s

    bm = bmesh.new()
    rings = [
        [_tunic_point(iz / (n_z - 1), 2.0 * math.pi * j / n_seg, pts, z_bot, z_top,
                      skirt_rx=0.254, skirt_ry=0.192, belt_v=0.56,
                      blouse_amt=0.030, min_clear=0.020, fold_amp=0.023, neck_dip_front=0.044, seed=0.5)
         for j in range(n_seg)]
        for iz in range(n_z)
    ]
    add_hemmed_cloth_shell(bm, rings, thickness=0.0085 * s, close_u=True,
                           uv_u_scale=4.2, uv_v_scale=4.0, turn_bottom=1, turn_top=1)
    parts.append((finalize_mesh_obj("Merchant_Tunic", bm, mats["cloth_main"]), "tunic_long"))
    parts.extend(_make_tunic_sleeves(pts, mats["cloth_main"], length_frac=0.48, flare=1.22, name_prefix="Merchant_Sleeve"))

    # Deep Wine-Burgundy Clavi Stripes faithfully hugging the draped folds
    bm_clavi = bmesh.new()
    for a_mid in [-0.5 * math.pi + 0.40, -0.5 * math.pi - 0.40, +0.5 * math.pi - 0.40, +0.5 * math.pi + 0.40]:
        stripe_rings = []
        for iz in range(18):
            v = lerp(0.008, 0.965, iz / 17.0)
            ring = []
            for k in range(3):
                a = a_mid + lerp(-0.105, +0.105, k / 2.0)
                pt = _tunic_point(v, a, pts, z_bot, z_top,
                                  skirt_rx=0.254, skirt_ry=0.192, belt_v=0.56,
                                  blouse_amt=0.030, min_clear=0.020, fold_amp=0.023, neck_dip_front=0.044, seed=0.5)
                rad = Vector((pt.x, pt.y - 0.005 * s, 0.0)).normalized()
                ring.append(pt + rad * (0.0055 * s))
            stripe_rings.append(ring)
        add_loft_rings(bm_clavi, stripe_rings, cap_start=False, cap_end=False, close_u=False,
                       uv_u_scale=0.6, uv_v_scale=4.0)
    parts.append((finalize_mesh_obj("Merchant_Clavi", bm_clavi, mats["cloth_accent"]), "tunic_long"))

    # Leather Belt + Brass Buckle
    bm_belt = bmesh.new()
    belt_z = lerp(z_bot, z_top, 0.56)
    b_rings = [
        [torso_clearance_pt(belt_z + lerp(-0.025, +0.025, iz / 2.0) * s,
                            2.0 * math.pi * j / 24, pts, min_clear=0.034,
                            target_rx=0.180 * ws * w, target_ry=0.145 * ws * s)
         for j in range(24)]
        for iz in range(3)
    ]
    add_hemmed_cloth_shell(bm_belt, b_rings, thickness=0.011 * s, close_u=True, full_inner=True)
    parts.append((finalize_mesh_obj("Merchant_Belt", bm_belt, mats["leather_dark"], auto_uv=True), "belt"))

    front_belt = torso_clearance_pt(belt_z, -0.5 * math.pi, pts, min_clear=0.041,
                                    target_rx=0.182 * ws * w, target_ry=0.152 * ws * s)
    bm_buck = bmesh.new()
    bmesh.ops.create_cube(bm_buck, size=1.0,
                          matrix=Matrix.Translation(front_belt) @ Matrix.Diagonal((0.056 * s, 0.018 * s, 0.054 * s, 1.0)))
    parts.append((finalize_mesh_obj("Merchant_Buckle", bm_buck, mats["brass"], auto_uv=True), "belt"))

    # Plump Hanging Brass-Clasped Coin Pouch (on merchant's right hip, -X)
    hip_r_pt = torso_clearance_pt(belt_z, -0.82 * math.pi, pts, min_clear=0.042,
                                  target_rx=0.184 * ws * w, target_ry=0.150 * ws * s)
    pouch_attach = hip_r_pt + Vector((-0.016 * s, -0.012 * s, -0.012 * s))
    bm_pouch = bmesh.new()
    p_rings = []
    for dz, rpx, rpy in [(0.00, 0.015, 0.013), (-0.030, 0.019, 0.016), (-0.065, 0.048, 0.036),
                         (-0.115, 0.056, 0.042), (-0.148, 0.042, 0.030), (-0.162, 0.018, 0.014)]:
        ring = []
        for j in range(12):
            a = 2.0 * math.pi * j / 12
            pleat = 0.0035 * s * math.sin(a * 6.0) * (1.0 if dz > -0.07 else 0.4)
            ring.append(pouch_attach + Vector(((rpy + pleat) * s * math.cos(a) - 0.014 * s,
                                               (rpx + pleat) * s * math.sin(a), dz * s)))
        p_rings.append(ring)
    add_loft_rings(bm_pouch, p_rings, cap_start=True, cap_end=True, uv_u_scale=2.0, uv_v_scale=2.0)
    parts.append((finalize_mesh_obj("Merchant_CoinPouch", bm_pouch, mats["leather_dark"]), "rigid_HipPropR"))

    bm_clasp = bmesh.new()
    clasp_c = pouch_attach + Vector((-0.014 * s, 0.0, -0.025 * s))
    bmesh.ops.create_cone(bm_clasp, cap_ends=True, cap_tris=False, segments=12,
                          radius1=0.024 * s, radius2=0.024 * s, depth=0.016 * s,
                          matrix=Matrix.Translation(clasp_c))
    bmesh.ops.create_uvsphere(bm_clasp, u_segments=8, v_segments=6, radius=0.015 * s,
                              matrix=Matrix.Translation(pouch_attach + Vector((-0.043 * s, -0.018 * s, -0.070 * s)))
                              @ Matrix.Scale(0.5, 4, (1, 0, 0)))
    parts.append((finalize_mesh_obj("Merchant_PouchClasp", bm_clasp, mats["brass"], auto_uv=True), "rigid_HipPropR"))

    return parts


def build_senator_costume(spec, pts, mats):
    """
    Senator Crassus:
    - Ankle-length ivory linen under-tunic + short sleeves
    - Monumental sculpted ivory wool Toga Praetexta with bold catenary front `sinus` swag fold,
      rolled diagonal `balteus` chest band, clean cascading left-shoulder drapery pleats passing
      proudly OVER the Tyrian purple stripe, and gleaming gold carnelian signet ring on HandL!
    """
    s = pts["s"]
    w = pts["w"]
    parts = []

    # 1. Ivory Under-Tunic (mostly beneath toga; compact rings keep tris lean!)
    bm_u = bmesh.new()
    n_z, n_seg = 16, 26
    rings_u = [
        [_tunic_point(iz / (n_z - 1), 2.0 * math.pi * j / n_seg, pts, 0.165 * s, 1.448 * s,
                      skirt_rx=0.238, skirt_ry=0.184, belt_v=0.64,
                      blouse_amt=0.0, min_clear=0.018, fold_amp=0.014, neck_dip_front=0.036, seed=1.9)
         for j in range(n_seg)]
        for iz in range(n_z)
    ]
    add_hemmed_cloth_shell(bm_u, rings_u, thickness=0.008 * s, close_u=True,
                           uv_u_scale=4.0, uv_v_scale=4.0, turn_bottom=1, turn_top=1)
    parts.append((finalize_mesh_obj("Senator_UnderTunic", bm_u, mats["cloth_under"]), "tunic_long"))
    parts.extend(_make_tunic_sleeves(pts, mats["cloth_under"], length_frac=0.42, flare=1.18, name_prefix="Senator_Sleeve"))

    # 2. Voluminous Ivory Wool Toga Praetexta with dramatic diagonal balteus & catenary sinus swag!
    n_tz, n_tseg = 22, 38

    def toga_pt(v, a, extra_pad=0.0):
        ca, sa = math.cos(a), math.sin(a)
        z_upper = lerp(1.125, 1.468, (ca + 1.0) * 0.5) * s
        if sa < 0:
            z_upper -= 0.052 * s * (1.0 - ca * ca) * (-sa)
        z_lower = lerp(0.455, 0.260, (ca + 1.0) * 0.5) * s
        z = lerp(z_lower, z_upper, v)

        rx_base = lerp(0.270, 0.214, v ** 0.85) * w
        ry_base = lerp(0.214, 0.156, v ** 0.85) * s
        # Keep left side tailored so left arm hangs cleanly outside the draped toga!
        left_bulk = 0.024 * w * smoothstep(-0.1, 0.85, ca) * smoothstep(0.2, 0.9, v)

        balteus = 0.026 * s * gauss(v, 0.90, 0.072) * (1.18 if sa < 0.15 else 0.55)
        sinus_curve = 0.34 + 0.18 * (ca * ca)
        sinus_billow = 0.032 * s * gauss(v, sinus_curve, 0.10) * smoothstep(0.05, -0.85, sa)

        min_cl = (
            0.033
            + 0.018 * smoothstep(-0.1, 0.85, ca) * smoothstep(0.2, 0.9, v)
            + (balteus + sinus_billow) / s
            + extra_pad
        )
        pt = torso_clearance_pt(z, a, pts, min_clear=min_cl,
                                target_rx=rx_base + left_bulk + balteus + sinus_billow * 0.7 + extra_pad * s,
                                target_ry=ry_base + left_bulk * 0.6 + balteus + sinus_billow + extra_pad * s,
                                yc_override=0.004 * s)

        # Bold classical diagonal chest folds + deep cascading vertical pleats!
        diag_raw = math.sin((v - 0.18 * ca) * 20.0 + 0.5 * sa)
        diag_fold = (diag_raw - 0.25 * abs(diag_raw)) * smoothstep(0.20, 0.90, v) * smoothstep(0.2, -0.9, sa)
        vert_fold = organic_drape_fold(a, v, seed=3.1, diag=-0.58)
        fold = ((0.0205 + 0.0085 * (1.0 - v)) * vert_fold + 0.0145 * diag_fold) * s
        rad = Vector((pt.x, pt.y - 0.004 * s, 0.0))
        if rad.length > 1e-5:
            rad.normalize()
        return pt + rad * fold

    bm_toga = bmesh.new()
    toga_rings = [
        [toga_pt(iz / (n_tz - 1), 2.0 * math.pi * j / n_tseg) for j in range(n_tseg)]
        for iz in range(n_tz)
    ]
    add_hemmed_cloth_shell(bm_toga, toga_rings, thickness=0.011 * s, close_u=True,
                           uv_u_scale=4.5, uv_v_scale=4.2, turn_bottom=1, turn_top=1)
    parts.append((finalize_mesh_obj("Senator_Toga", bm_toga, mats["cloth_main"]), "toga"))

    # Cascading Left-Shoulder Toga Mantle Fold hugging Left ShoulderL cleanly
    bm_sh = bmesh.new()
    sh_rings = []
    for k in range(10):
        u = k / 9.0
        ang_arc = lerp(-0.50 * math.pi, 0.52 * math.pi, u)
        cy = 0.160 * s * math.sin(ang_arc)
        cz = 1.464 * s - 0.29 * s * (1.0 - math.cos(ang_arc))
        cx = lerp(0.132, 0.214, math.sin(u * math.pi) * 0.78 + 0.22) * w
        ring = []
        for j in range(12):
            a = 2.0 * math.pi * j / 12
            wx = 0.052 * s * math.cos(a)
            wy = 0.025 * s * math.sin(a)
            fold = 0.008 * s * organic_drape_fold(a, u, seed=4.2)
            ring.append(Vector((cx + wx + fold, cy + wy, cz + 0.012 * s * math.sin(a))))
        sh_rings.append(ring)
    add_loft_rings(bm_sh, sh_rings, cap_start=True, cap_end=True, uv_u_scale=1.6, uv_v_scale=3.8)
    parts.append((finalize_mesh_obj("Senator_TogaShoulder", bm_sh, mats["cloth_main"]), "toga_shoulderL"))

    # 3. Imperial Tyrian Purple Praetexta Borders (tucks smoothly underneath Left-Shoulder roll!)
    bm_purp = bmesh.new()
    for is_top, (band_v0, band_v1) in [(True, (0.87, 0.992)), (False, (0.006, 0.092))]:
        p_rings = []
        for iz in range(3):
            v_b = lerp(band_v0, band_v1, iz / 2.0)
            row = []
            for j in range(n_tseg):
                a = 2.0 * math.pi * j / n_tseg
                ca = math.cos(a)
                # Tuck upper stripe neatly beneath the draped left-shoulder roll so zero clipping occurs!
                tuck_sh = smoothstep(0.46, 0.76, ca) if is_top else 0.0
                pad = lerp(0.0065, -0.012, tuck_sh)
                row.append(toga_pt(v_b, a, extra_pad=pad))
            p_rings.append(row)
        add_loft_rings(bm_purp, p_rings, cap_start=False, cap_end=False, close_u=True,
                       uv_u_scale=4.5, uv_v_scale=4.0)
    parts.append((finalize_mesh_obj("Senator_TyrianBorder", bm_purp, mats["cloth_accent"]), "toga"))

    # 4. Gleaming Gold Signet Ring + Carnelian Bezel on LEFT hand (HandL)
    wrL, haL = pts["wristL"], pts["handL"]
    hand_dir = (haL - wrL).normalized()
    palm_in = Vector((-1.0, 0.0, 0.0))
    palm_fwd = hand_dir.cross(palm_in).normalized()
    if palm_fwd.y > 0:
        palm_fwd = -palm_fwd
    palm_in = palm_fwd.cross(hand_dir).normalized()
    if palm_in.x > 0:
        palm_in = -palm_in

    ring_center = wrL + hand_dir * (0.098 * s) + palm_fwd * (-0.009 * s) + palm_in * (0.004 * s)
    bm_ring = bmesh.new()
    r_maj, r_min = 0.0108 * s, 0.0033 * s
    n_u, n_v = 12, 6
    t_rings = []
    for iu in range(n_u):
        au = 2.0 * math.pi * iu / n_u
        c_pt = ring_center + palm_fwd * (r_maj * math.cos(au)) + palm_in * (r_maj * math.sin(au))
        rad_dir = (c_pt - ring_center).normalized()
        t_rings.append([
            c_pt + rad_dir * (r_min * math.cos(2.0 * math.pi * iv / n_v))
            + hand_dir * (r_min * 1.45 * math.sin(2.0 * math.pi * iv / n_v))
            for iv in range(n_v)
        ])
    add_loft_rings(bm_ring, t_rings, cap_start=False, cap_end=False)
    add_loft_rings(bm_ring, [t_rings[-1], t_rings[0]], cap_start=False, cap_end=False)
    bezel_pos = ring_center - palm_in * (r_maj + 0.002 * s)
    bmesh.ops.create_uvsphere(bm_ring, u_segments=8, v_segments=6, radius=0.0078 * s,
                              matrix=Matrix.Translation(bezel_pos) @ Matrix.Scale(0.45, 4, (1, 0, 0)))
    parts.append((finalize_mesh_obj("Senator_GoldRing", bm_ring, mats["gold"], auto_uv=True), "rigid_HandL"))

    bm_gem = bmesh.new()
    bmesh.ops.create_uvsphere(bm_gem, u_segments=8, v_segments=5, radius=0.0054 * s,
                              matrix=Matrix.Translation(bezel_pos - palm_in * (0.0022 * s)) @ Matrix.Scale(0.35, 4, (1, 0, 0)))
    parts.append((finalize_mesh_obj("Senator_RingGem", bm_gem, mats["gem_carnelian"], auto_uv=True), "rigid_HandL"))

    return parts


def build_gaius_costume(spec, pts, mats):
    """
    Gaius the Imperial Architect:
    - Deep slate-blue woven tunic with cream hem border & sculpted gravity pleats
    - Asymmetric gravity-draped cream wool shoulder mantle (pallium) pinned at the right shoulder
      by a gleaming circular bronze fibula brooch with catenary tension folds radiating across chest
    - Clean exterior dark leather architect's belt & rolled sepia-inked architectural scroll at left hip
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    parts = []

    n_z, n_seg = 20, 36
    z_bot, z_top = 0.445 * s, 1.448 * s

    bm = bmesh.new()
    rings = [
        [_tunic_point(iz / (n_z - 1), 2.0 * math.pi * j / n_seg, pts, z_bot, z_top,
                      skirt_rx=0.240, skirt_ry=0.182, belt_v=0.55,
                      blouse_amt=0.020, min_clear=0.019, fold_amp=0.021, neck_dip_front=0.040, seed=2.2)
         for j in range(n_seg)]
        for iz in range(n_z)
    ]
    add_hemmed_cloth_shell(bm, rings, thickness=0.0085 * s, close_u=True,
                           uv_u_scale=4.2, uv_v_scale=4.0, turn_bottom=1, turn_top=1)
    parts.append((finalize_mesh_obj("Gaius_Tunic", bm, mats["cloth_main"]), "tunic_long"))
    parts.extend(_make_tunic_sleeves(pts, mats["cloth_main"], length_frac=0.48, flare=1.18, name_prefix="Gaius_Sleeve"))

    bm_trim = bmesh.new()
    trim_rings = []
    for iz in range(3):
        v = lerp(0.0, 0.055, iz / 2.0)
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            pt = _tunic_point(v, a, pts, z_bot, z_top,
                              skirt_rx=0.240, skirt_ry=0.182, belt_v=0.55,
                              blouse_amt=0.020, min_clear=0.019, fold_amp=0.021, neck_dip_front=0.040, seed=2.2)
            rad = Vector((pt.x, pt.y - 0.005 * s, 0.0)).normalized()
            ring.append(pt + rad * (0.0052 * s))
        trim_rings.append(ring)
    add_loft_rings(bm_trim, trim_rings, cap_start=False, cap_end=False, close_u=True, uv_u_scale=4.2, uv_v_scale=4.0)
    parts.append((finalize_mesh_obj("Gaius_HemTrim", bm_trim, mats["cloth_accent"]), "tunic_long"))

    bm_man = bmesh.new()
    m_rings = []
    n_mz = 13
    for iz in range(n_mz):
        v = iz / (n_mz - 1)
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            ca, sa = math.cos(a), math.sin(a)
            z_top_m = 1.454 * s - (0.046 if sa < 0 else 0.022) * s * gauss(ca, 0.0, 0.42)
            z_bot_m = (1.155 * s if sa < 0 else 0.875 * s) + 0.068 * s * ca * (-1.0 if sa < 0 else 0.30)
            z = lerp(z_bot_m, z_top_m, v)
            pt = torso_clearance_pt(z, a, pts, min_clear=0.036 + 0.014 * (1.0 - v),
                                    target_rx=lerp(0.242, 0.165, v ** 1.5) * w,
                                    target_ry=lerp(0.178, 0.120, v ** 1.5) * s,
                                    yc_override=0.008 * s)
            cat_raw = math.sin((v + 0.25 * ca) * 16.0)
            catenary = (cat_raw - 0.22 * abs(cat_raw)) * smoothstep(0.1, -0.85, sa)
            fold = (0.0165 * (1.0 - 0.42 * v) * organic_drape_fold(a, v, seed=5.1, diag=0.45) + 0.0095 * catenary) * s
            rad = Vector((pt.x, pt.y - 0.008 * s, 0.0))
            if rad.length > 1e-5:
                rad.normalize()
            ring.append(pt + rad * fold)
        m_rings.append(ring)
    add_hemmed_cloth_shell(bm_man, m_rings, thickness=0.009 * s, close_u=True,
                           uv_u_scale=4.0, uv_v_scale=4.0, turn_bottom=1, turn_top=1)
    parts.append((finalize_mesh_obj("Gaius_CreamMantle", bm_man, mats["cloth_accent"]), "mantle"))

    fib_anchor = torso_clearance_pt(1.375 * s, -0.5 * math.pi - 0.62, pts, min_clear=0.050)
    bm_fib = bmesh.new()
    fib_mat = Matrix.Translation(fib_anchor) @ Euler((math.radians(66), math.radians(-18), math.radians(-20))).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm_fib, cap_ends=True, cap_tris=False, segments=14,
                          radius1=0.029 * s, radius2=0.026 * s, depth=0.011 * s, matrix=fib_mat)
    bmesh.ops.create_uvsphere(bm_fib, u_segments=10, v_segments=6, radius=0.015 * s,
                              matrix=fib_mat @ Matrix.Translation((0, 0, 0.005 * s)) @ Matrix.Scale(0.45, 4, (0, 0, 1)))
    parts.append((finalize_mesh_obj("Gaius_BronzeBrooch", bm_fib, mats["bronze"], auto_uv=True), "rigid_Chest"))

    # Properly fitted exterior dark leather belt wrapping cleanly OUTSIDE Gaius's cinched blue tunic!
    belt_z = lerp(z_bot, z_top, 0.55)
    bm_belt = bmesh.new()
    b_rings = [
        [torso_clearance_pt(belt_z + lerp(-0.026, +0.026, iz / 2.0) * s,
                            2.0 * math.pi * j / 24, pts, min_clear=0.035,
                            target_rx=0.178 * ws * w, target_ry=0.144 * ws * s)
         for j in range(24)]
        for iz in range(3)
    ]
    add_hemmed_cloth_shell(bm_belt, b_rings, thickness=0.011 * s, close_u=True, full_inner=True)
    parts.append((finalize_mesh_obj("Gaius_Belt", bm_belt, mats["leather_dark"], auto_uv=True), "belt"))

    front_belt = torso_clearance_pt(belt_z, -0.5 * math.pi, pts, min_clear=0.042,
                                    target_rx=0.180 * ws * w, target_ry=0.151 * ws * s)
    bm_buck = bmesh.new()
    bmesh.ops.create_cube(bm_buck, size=1.0,
                          matrix=Matrix.Translation(front_belt) @ Matrix.Diagonal((0.052 * s, 0.018 * s, 0.056 * s, 1.0)))
    parts.append((finalize_mesh_obj("Gaius_BeltBuckle", bm_buck, mats["bronze"], auto_uv=True), "belt"))

    hip_l_pt = torso_clearance_pt(belt_z, -0.14 * math.pi, pts, min_clear=0.045,
                                  target_rx=0.184 * ws * w, target_ry=0.148 * ws * s)
    scroll_center = hip_l_pt + Vector((+0.014 * s, -0.012 * s, -0.016 * s))
    scroll_xf = Matrix.Translation(scroll_center) @ Euler((math.radians(64), math.radians(14), math.radians(12))).to_matrix().to_4x4()

    bm_scr = bmesh.new()
    scr_len, scr_r = 0.34 * s, 0.025 * s
    s_rings = []
    for zp, rp in [(-scr_len * 0.50, scr_r * 0.55), (-scr_len * 0.50, scr_r), (-scr_len * 0.30, scr_r * 1.02),
                   (0.0, scr_r * 0.96), (+scr_len * 0.30, scr_r * 1.02), (+scr_len * 0.50, scr_r),
                   (+scr_len * 0.50, scr_r * 0.55)]:
        s_rings.append([
            scroll_xf @ Vector(((rp + 0.002 * s * (j / 14.0)) * math.cos(2.0 * math.pi * j / 14),
                                (rp + 0.002 * s * (j / 14.0)) * math.sin(2.0 * math.pi * j / 14), zp))
            for j in range(14)
        ])
    add_loft_rings(bm_scr, s_rings, cap_start=True, cap_end=True, uv_u_scale=1.0, uv_v_scale=2.5)
    parts.append((finalize_mesh_obj("Gaius_Scroll", bm_scr, mats["parchment"]), "rigid_HipPropL"))

    bm_cord = bmesh.new()
    for z_off in (-0.065 * s, 0.0, +0.065 * s):
        bmesh.ops.create_cone(bm_cord, cap_ends=True, cap_tris=False, segments=12,
                              radius1=scr_r * 1.12, radius2=scr_r * 1.12, depth=0.012 * s,
                              matrix=scroll_xf @ Matrix.Translation((0, 0, z_off)))
    parts.append((finalize_mesh_obj("Gaius_ScrollTie", bm_cord, mats["scroll_cord"], auto_uv=True), "rigid_HipPropL"))

    return parts


def build_servus_costume(spec, pts, mats):
    """
    Servus Helper:
    - Coarse oatmeal woven linen one-shoulder EXOMIS with asymmetric tension pleats radiating
      from the knotted left-shoulder tie across chest under right armpit
    - Darker coarse umber utility apron with deep sculpted vertical gravity pleats & leather belt
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    parts = []

    bm = bmesh.new()
    n_z, n_seg = 20, 36
    z_bot = 0.560 * s
    rings = []
    for iz in range(n_z):
        v = iz / (n_z - 1)
        ring = []
        for j in range(n_seg):
            a = 2.0 * math.pi * j / n_seg
            ca, sa = math.cos(a), math.sin(a)
            left_bias = (ca + 1.0) * 0.5
            z_top_local = lerp(1.185, 1.442, smoothstep(0.05, 0.92, left_bias)) * s - 0.025 * s * (1.0 - ca * ca)
            z = lerp(z_bot, z_top_local, v)

            skirt_w = smoothstep(0.985, 0.560, z / s)
            belt_c = gauss(z / s, 0.985, 0.042)
            rx_t = lerp(0.160 * ws, 0.218, skirt_w) * w - 0.010 * belt_c * w
            ry_t = lerp(0.126 * ws, 0.162, skirt_w) * s - 0.008 * belt_c * s
            min_cl = max(0.013, 0.020 - 0.007 * belt_c)

            pt = torso_clearance_pt(z, a, pts, min_clear=min_cl, target_rx=rx_t, target_ry=ry_t, yc_override=0.006 * s)
            f_val = organic_drape_fold(a, v, seed=6.3, diag=-0.50)
            # Diagonal chest tension ripples radiating from left shoulder knot!
            chest_diag = math.sin((v - 0.30 * ca) * 18.0) * smoothstep(0.45, 0.92, v) * (1.0 - belt_c)
            fold = ((0.0195 * skirt_w + 0.0082 * (1.0 - belt_c)) * f_val + 0.0065 * chest_diag) * s
            rad = Vector((pt.x, pt.y - 0.006 * s, 0.0))
            if rad.length > 1e-5:
                rad.normalize()
            ring.append(pt + rad * fold)
        rings.append(ring)

    add_hemmed_cloth_shell(bm, rings, thickness=0.0085 * s, close_u=True,
                           uv_u_scale=4.0, uv_v_scale=4.0, turn_bottom=1, turn_top=1)

    knot_pts = [
        torso_clearance_pt(1.370 * s, -0.28 * math.pi, pts, min_clear=0.024),
        Vector((+0.135 * w, -0.025 * s, 1.448 * s)),
        Vector((+0.132 * w, +0.040 * s, 1.438 * s)),
        torso_clearance_pt(1.365 * s, +0.28 * math.pi, pts, min_clear=0.024),
    ]
    tube_along_points(bm, knot_pts, [0.028 * s, 0.032 * s, 0.030 * s, 0.025 * s],
                      [0.014 * s, 0.016 * s, 0.015 * s, 0.013 * s], n_seg=8,
                      uv_u_scale=1.2, uv_v_scale=3.5, ref_up=Vector((1, 0, 0)))
    parts.append((finalize_mesh_obj("Servus_Exomis", bm, mats["cloth_main"]), "exomis"))

    # Deeply pleated heavy utility apron (eliminates stiff flat cone look!)
    bm_ap = bmesh.new()
    ap_rings = []
    n_az, n_as = 12, 20
    for iz in range(n_az):
        v = iz / (n_az - 1)
        z = lerp(0.505, 0.985, v) * s
        rx_t = lerp(0.244, 0.190 * ws, v ** 1.05) * w
        ry_t = lerp(0.190, 0.154 * ws, v ** 1.05) * s
        ring = []
        for j in range(n_as):
            a = lerp(-0.92 * math.pi, -0.08 * math.pi, j / (n_as - 1))
            pt = torso_clearance_pt(z, a, pts, min_clear=0.036, target_rx=rx_t, target_ry=ry_t, yc_override=0.006 * s)
            f_ap = organic_drape_fold(a, v, seed=7.1, diag=0.12)
            fold = 0.0175 * s * (1.0 - 0.58 * v) * f_ap
            rad = Vector((pt.x, pt.y - 0.006 * s, 0.0))
            if rad.length > 1e-5:
                rad.normalize()
            p_out = pt + rad * fold
            if v < 0.18:
                p_out.z -= 0.009 * s * (1.0 - v / 0.18) * max(0.0, f_ap)
            ring.append(p_out)
        ap_rings.append(ring)
    add_hemmed_cloth_shell(bm_ap, ap_rings, thickness=0.007 * s, close_u=False,
                           uv_u_scale=2.2, uv_v_scale=4.0, full_inner=True)
    parts.append((finalize_mesh_obj("Servus_Apron", bm_ap, mats["cloth_accent"]), "skirt"))

    belt_z = 0.985 * s
    bm_belt = bmesh.new()
    b_rings = [
        [torso_clearance_pt(belt_z + lerp(-0.025, +0.025, iz / 2.0) * s,
                            2.0 * math.pi * j / 24, pts, min_clear=0.042,
                            target_rx=0.192 * ws * w, target_ry=0.158 * ws * s)
         for j in range(24)]
        for iz in range(3)
    ]
    add_hemmed_cloth_shell(bm_belt, b_rings, thickness=0.011 * s, close_u=True, full_inner=True)
    parts.append((finalize_mesh_obj("Servus_Belt", bm_belt, mats["leather_dark"], auto_uv=True), "belt"))

    return parts


def build_guard_costume(spec, pts, mats):
    """
    Roman City Watch (Cohortes Urbanae / Vigiles):
    - Woven crimson military tunic + short sleeves
    - REAL `lorica_armor` PBR segmented iron/steel cuirass + curved pauldrons
    - Military cingulum belt with bronze plates + 14 embossed leather pteruges strips
    - Hammered bronze Galea helmet (smooth high-ring dome, sleek forged brow peak + contoured cheekguards) + crimson crest
    - Contoured bronze shin greaves (ocreae)
    """
    s = pts["s"]
    w = pts["w"]
    ws = pts["waist_scale"]
    parts = []

    # 1. Crimson Military Tunic (mostly under lorica & pteruges)
    bm_t = bmesh.new()
    n_z, n_seg = 14, 26
    rings_t = [
        [_tunic_point(iz / (n_z - 1), 2.0 * math.pi * j / n_seg, pts, 0.575 * s, 1.448 * s,
                      skirt_rx=0.218, skirt_ry=0.164, belt_v=0.46,
                      blouse_amt=0.0, min_clear=0.017, fold_amp=0.015, neck_dip_front=0.036, seed=8.1)
         for j in range(n_seg)]
        for iz in range(n_z)
    ]
    add_hemmed_cloth_shell(bm_t, rings_t, thickness=0.008 * s, close_u=True,
                           uv_u_scale=4.0, uv_v_scale=4.0, turn_bottom=1, turn_top=1)
    parts.append((finalize_mesh_obj("Guard_CrimsonTunic", bm_t, mats["cloth_main"]), "tunic_short"))
    parts.extend(_make_tunic_sleeves(pts, mats["cloth_main"], length_frac=0.45, flare=1.18, name_prefix="Guard_Sleeve"))

    # 2. Lorica Segmentata Cuirass using REAL `lorica_armor` PBR with aligned horizontal plate UVs!
    bm_iron = bmesh.new()
    bm_trim = bmesh.new()
    plate_bands = [
        (0.995, 1.062, 0.176, 0.141, 0.00, 0.25),
        (1.054, 1.124, 0.183, 0.146, 0.25, 0.50),
        (1.116, 1.190, 0.193, 0.152, 0.50, 0.75),
        (1.182, 1.264, 0.203, 0.157, 0.75, 1.00),
        (1.256, 1.398, 0.213, 0.155, 0.00, 0.42),
    ]
    n_pseg = 24
    for z0, z1, prx, pry, uv_v0, uv_v1 in plate_bands:
        p_rings, p_uvs = [], []
        for iz in range(3):
            u = iz / 2.0
            z = lerp(z0, z1, u) * s
            flare = 1.036 if iz == 0 else (1.012 if iz == 1 else 1.0)
            top_taper = lerp(1.0, 0.85, smoothstep(0.50, 1.0, u)) if z1 > 1.35 else 1.0
            ring, uv_row = [], []
            v_tex = lerp(uv_v0, uv_v1, u)
            for j in range(n_pseg + 1):
                a = -0.5 * math.pi + 2.0 * math.pi * (j / float(n_pseg))
                uv_row.append((j / float(n_pseg) * 2.0, v_tex))
                if j == n_pseg:
                    continue
                ca, sa = math.cos(a), math.sin(a)
                pec = 0.011 * s * gauss(abs(ca), 0.48, 0.25) * (1.0 if sa < 0 and z1 > 1.30 else 0.0)
                z_pt = z
                if z1 > 1.35 and u > 0.65:
                    z_pt -= (0.040 if sa < 0 else 0.018) * s * gauss(ca, 0.0, 0.42) * smoothstep(0.65, 1.0, u)
                pt = torso_clearance_pt(z_pt, a, pts, min_clear=0.028 * flare,
                                        target_rx=prx * w * flare * top_taper,
                                        target_ry=pry * s * flare * top_taper + pec,
                                        yc_override=0.004 * s)
                ring.append(pt)
            p_rings.append(ring)
            p_uvs.append(uv_row)

        add_loft_rings(bm_iron, p_rings, cap_start=False, cap_end=False, close_u=True, uv_grid=p_uvs)
        in_bot = _inward_offset_ring(p_rings[0], 0.010 * s)
        add_loft_rings(bm_iron, [in_bot, p_rings[0]], cap_start=False, cap_end=False, close_u=True,
                       uv_u_scale=2.0, uv_v_scale=0.5)
        if z1 > 1.35:
            in_top = _inward_offset_ring(p_rings[-1], 0.010 * s)
            add_loft_rings(bm_iron, [p_rings[-1], in_top], cap_start=False, cap_end=False, close_u=True,
                           uv_u_scale=2.0, uv_v_scale=0.5)

        front_p = torso_clearance_pt(0.5 * (z0 + z1) * s, -0.5 * math.pi, pts, min_clear=0.036,
                                     target_rx=prx * w, target_ry=pry * s + 0.008 * s, yc_override=0.004 * s)
        bmesh.ops.create_cube(bm_trim, size=1.0,
                              matrix=Matrix.Translation(front_p) @ Matrix.Diagonal((0.034 * s, 0.013 * s, 0.016 * s, 1.0)))

    yoke_ring = [
        Vector((0.125 * w * math.cos(2.0 * math.pi * j / 18),
                0.004 * s + 0.105 * s * math.sin(2.0 * math.pi * j / 18), 1.405 * s))
        for j in range(18)
    ]
    tube_along_points(bm_trim, yoke_ring + [yoke_ring[0]], [0.010 * s] * 19, [0.008 * s] * 19, n_seg=5,
                      cap_start=False, cap_end=False, ref_up=Vector((0, 0, 1)))

    parts.append((finalize_mesh_obj("Guard_LoricaSteel", bm_iron, mats["lorica_steel"]), "lorica_torso"))
    parts.append((finalize_mesh_obj("Guard_LoricaBronzeTrim", bm_trim, mats["bronze"], auto_uv=True), "lorica_torso"))

    # 3. Layered Segmented Lorica Pauldrons (compact outer plates + crisp bronze trim!)
    for side_name, side in [("L", +1), ("R", -1)]:
        sh, el = pts[f"shoulder{side_name}"], pts[f"elbow{side_name}"]
        arm_d = (el - sh).normalized()
        bm_p, bm_pb = bmesh.new(), bmesh.new()
        for layer in range(3):
            c_base = sh + Vector((-side * 0.035 * s, 0.0, 0.048 * s)) + arm_d * (layer * 0.044 * s)
            l_rings = []
            for ir in range(3):
                v = ir / 2.0
                ring = []
                for j in range(8):
                    ang = lerp(-0.62 * math.pi, 0.62 * math.pi, j / 7.0)
                    rad_arc = (0.095 - 0.006 * layer) * s
                    ring.append(c_base + Vector((
                        side * (0.020 * s + v * 0.052 * s + 0.012 * s * math.cos(ang)),
                        rad_arc * math.sin(ang),
                        0.038 * s * math.cos(ang) - v * 0.048 * s,
                    )))
                l_rings.append(ring)
            add_loft_rings(bm_p, l_rings, cap_start=False, cap_end=False, close_u=False, uv_u_scale=0.65, uv_v_scale=1.8)
            tube_along_points(bm_pb, l_rings[-1], [0.0048 * s] * 8, [0.0048 * s] * 8, n_seg=4, ref_up=Vector((0, 0, 1)))

        parts.append((finalize_mesh_obj(f"Guard_Pauldron_{side_name}", bm_p, mats["lorica_steel"]), f"pauldron_{side_name}"))
        parts.append((finalize_mesh_obj(f"Guard_PauldronTrim_{side_name}", bm_pb, mats["bronze"], auto_uv=True), f"pauldron_{side_name}"))

    # 4. Military Belt (Cingulum) + Bronze Plates + 14 Embossed Leather Pteruges Strips
    belt_z = 0.980 * s
    bm_belt = bmesh.new()
    b_rings = [
        [Vector((0.180 * ws * w * math.cos(2 * math.pi * j / 24),
                 0.004 * s + 0.145 * ws * s * math.sin(2 * math.pi * j / 24),
                 belt_z + lerp(-0.030, +0.030, iz / 2.0) * s))
         for j in range(24)]
        for iz in range(3)
    ]
    add_hemmed_cloth_shell(bm_belt, b_rings, thickness=0.012 * s, close_u=True, full_inner=True)
    parts.append((finalize_mesh_obj("Guard_CingulumBelt", bm_belt, mats["leather_dark"], auto_uv=True), "belt"))

    bm_bp = bmesh.new()
    for k in range(10):
        a = 2.0 * math.pi * k / 10.0
        bmesh.ops.create_cube(bm_bp, size=1.0,
                              matrix=Matrix.Translation((0.184 * ws * w * math.cos(a), 0.004 * s + 0.149 * ws * s * math.sin(a), belt_z))
                              @ Matrix.Rotation(a + 0.5 * math.pi, 4, "Z")
                              @ Matrix.Diagonal((0.044 * s, 0.010 * s, 0.046 * s, 1.0)))
    parts.append((finalize_mesh_obj("Guard_BeltPlates", bm_bp, mats["bronze"], auto_uv=True), "belt"))

    bm_pt, bm_studs = bmesh.new(), bmesh.new()
    for k in range(14):
        a = 2.0 * math.pi * k / 14.0
        ca, sa = math.cos(a), math.sin(a)
        tang = Vector((-sa, ca, 0.0))
        st_rings = []
        strip_w = 0.040 * s
        tip_ctr = None
        for iz in range(4):
            v = iz / 3.0
            z = lerp(0.955, 0.650, v) * s
            tv = clamp((z - 0.575 * s) / (1.448 * s - 0.575 * s), 0.0, 1.0)
            base_pt = _tunic_point(tv, a, pts, 0.575 * s, 1.448 * s,
                                   skirt_rx=0.218, skirt_ry=0.164, belt_v=0.46,
                                   blouse_amt=0.0, min_clear=0.017, fold_amp=0.015, neck_dip_front=0.036, seed=8.1)
            rad = Vector((base_pt.x, base_pt.y - 0.005 * s, 0.0)).normalized()
            ctr = base_pt + rad * (0.018 * s)
            w_loc = strip_w * (0.85 if v > 0.75 else 1.0)
            st_rings.append([ctr - tang * w_loc, ctr + tang * w_loc])
            if iz == 2:
                tip_ctr = ctr + rad * (0.006 * s)
        add_hemmed_cloth_shell(bm_pt, st_rings, thickness=0.0065 * s, close_u=False, full_inner=True)
        bmesh.ops.create_uvsphere(bm_studs, u_segments=6, v_segments=4, radius=0.0085 * s,
                                  matrix=Matrix.Translation(tip_ctr))

    parts.append((finalize_mesh_obj("Guard_Pteruges", bm_pt, mats["leather_dark"], auto_uv=True), "skirt"))
    parts.append((finalize_mesh_obj("Guard_PterugesStuds", bm_studs, mats["bronze"], auto_uv=True), "skirt"))

    # 5. Hammered Bronze Galea Helmet (smooth high-ring dome + zero hair poke-through + contoured cheekguards!)
    hc = Vector((0.0, -0.008 * s, 1.638 * s))
    bm_hel = bmesh.new()
    h_rings = []
    n_hl, n_hs = 12, 22
    for il in range(n_hl):
        u = il / (n_hl - 1)
        phi = lerp(0.24, 0.495 * math.pi, u)
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for j in range(n_hs):
            theta = 2.0 * math.pi * j / n_hs
            ct, st = math.cos(theta), math.sin(theta)
            neck_flare = smoothstep(0.32, 0.0, u) * smoothstep(0.15, 0.90, st)
            rx = (0.098 + 0.012 * neck_flare) * s
            ry = (0.120 + 0.044 * neck_flare) * s
            rz = 0.132 * s
            z_off = -0.050 * s * neck_flare
            ring.append(hc + Vector((rx * cp * ct, ry * cp * st, rz * sp + z_off)))
        h_rings.append(ring)
    add_hemmed_cloth_shell(bm_hel, h_rings, thickness=0.006 * s, close_u=True, turn_bottom=1, turn_top=0)

    # Sleek Forged Bronze Imperial Galea Brow Visor Peak (crisp thin angled shield, NOT a bumper!)
    v_rings = []
    for iv, (rad_ext, z_ext) in enumerate([(0.000, 0.000), (0.017, -0.004)]):
        v_ring = []
        for k in range(11):
            ang = lerp(-0.14 * math.pi, -0.86 * math.pi, k / 10.0)
            ca, sa = math.cos(ang), math.sin(ang)
            peak = (-sa) ** 1.3
            v_ring.append(hc + Vector((
                (0.098 + rad_ext * 0.45 * peak) * s * ca,
                (0.119 + rad_ext * 1.15 * peak) * s * sa,
                (0.045 + 0.006 * peak + z_ext * peak) * s,
            )))
        v_rings.append(v_ring)
    add_hemmed_cloth_shell(bm_hel, v_rings, thickness=0.0045 * s, close_u=False, full_inner=True)

    # Hinged Bronze Cheekguards (Bucculae) framing bearded jaw cleanly
    for side in (+1, -1):
        ck_rings = []
        for ic in range(5):
            v = ic / 4.0
            z = lerp(0.032, -0.072, v) * s
            y_back = lerp(0.022, -0.002, v) * s
            y_fwd = lerp(-0.034, -0.058, v) * s
            x_base = side * lerp(0.097, 0.064, v ** 1.15) * s
            ck_rings.append([
                hc + Vector((x_base, y_back, z)),
                hc + Vector((x_base + side * 0.005 * s, 0.5 * (y_back + y_fwd), z)),
                hc + Vector((x_base - side * 0.005 * s, y_fwd, z)),
            ])
        add_hemmed_cloth_shell(bm_hel, ck_rings, thickness=0.0045 * s, close_u=False, full_inner=True)

    bmesh.ops.create_cone(bm_hel, cap_ends=True, cap_tris=False, segments=8,
                          radius1=0.014 * s, radius2=0.010 * s, depth=0.026 * s,
                          matrix=Matrix.Translation(hc + Vector((0, 0, 0.138 * s))))
    parts.append((finalize_mesh_obj("Guard_GaleaHelmet", bm_hel, mats["bronze"], auto_uv=True), "rigid_Head"))

    # Sweeping Crimson Horsehair Crest (Crista)
    bm_cr = bmesh.new()
    cr_rings = []
    for ik in range(13):
        u = ik / 12.0
        ang = lerp(-0.36 * math.pi, +0.44 * math.pi, u)
        y_in, z_in = 0.116 * s * math.sin(ang), 0.132 * s * math.cos(ang)
        plume_h = (0.056 * math.sin(u * math.pi) ** 0.72 + 0.012) * s
        y_out, z_out = y_in + plume_h * math.sin(ang), z_in + plume_h * math.cos(ang)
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
    add_loft_rings(bm_cr, cr_rings, cap_start=True, cap_end=True, uv_u_scale=2.0, uv_v_scale=3.0)
    parts.append((finalize_mesh_obj("Guard_HelmetCrest", bm_cr, mats["cloth_accent"]), "rigid_Head"))

    # 6. Contoured Hammered Bronze Greaves (Ocreae)
    for side_name, side in [("L", +1), ("R", -1)]:
        kn, ak = pts[f"knee{side_name}"], pts[f"ankle{side_name}"]
        bm_g = bmesh.new()
        g_rings = []
        for ig in range(6):
            v = ig / 5.0
            p = ak.lerp(kn, lerp(0.10, 1.04, v))
            calf = gauss(1.0 - v, 0.35, 0.25)
            rx = (lerp(0.044, 0.062, v) + 0.010 * calf) * s
            ry = (lerp(0.048, 0.066, v) + 0.005 * calf) * s
            ring = []
            for j in range(8):
                a = lerp(-1.05 * math.pi, +0.05 * math.pi, j / 7.0)
                ca, sa = math.cos(a), math.sin(a)
                ridge = 0.008 * s * gauss(ca, 0.0, 0.25) if sa < 0 else 0.0
                ring.append(Vector((p.x + rx * ca, p.y + ry * sa - ridge, p.z)))
            g_rings.append(ring)
        add_hemmed_cloth_shell(bm_g, g_rings, thickness=0.005 * s, close_u=False, full_inner=True)
        parts.append((finalize_mesh_obj(f"Guard_Greave_{side_name}", bm_g, mats["bronze"], auto_uv=True), f"rigid_Shin{side_name}"))

    return parts


def build_guard_watch_spear(spec, pts, mats, arm_obj, rest_info):
    """
    Build the Guard's bronze-tipped Roman watch spear (hasta, ~1.80m total)
    and parent it directly to the HandR bone (parent_type='BONE', parent_bone='HandR')!
    """
    s = pts["s"]
    wrR, haR = pts["wristR"], pts["handR"]
    hand_dir = (haR - wrR).normalized()
    grip_center = wrR + hand_dir * (0.072 * s) + Vector((+0.022 * s, -0.004 * s, 0.0))

    bm = bmesh.new()
    shaft_pts = [Vector((0, 0, lerp(-0.66, 0.72, i / 10.0) * s)) for i in range(11)]
    tube_along_points(bm, shaft_pts, [0.0145 * s] * 11, [0.0145 * s] * 11, n_seg=12, mat_index=0, ref_up=Vector((0, -1, 0)))

    grip_pts = [Vector((0, 0, lerp(-0.11, 0.11, i / 6.0) * s)) for i in range(7)]
    r_gr = [(0.0175 + 0.0012 * (i % 2)) * s for i in range(7)]
    tube_along_points(bm, grip_pts, r_gr, r_gr, n_seg=12, mat_index=1, ref_up=Vector((0, -1, 0)))

    butt_pts = [Vector((0, 0, z * s)) for z in (-0.82, -0.78, -0.68, -0.64)]
    tube_along_points(bm, butt_pts, [0.0025 * s, 0.0075 * s, 0.0165 * s, 0.0172 * s],
                      [0.0025 * s, 0.0075 * s, 0.0165 * s, 0.0172 * s], n_seg=10, mat_index=2, ref_up=Vector((0, -1, 0)))

    sock_pts = [Vector((0, 0, z * s)) for z in (0.68, 0.72, 0.76)]
    tube_along_points(bm, sock_pts, [0.018 * s, 0.016 * s, 0.013 * s],
                      [0.018 * s, 0.016 * s, 0.013 * s], n_seg=10, mat_index=2, ref_up=Vector((0, -1, 0)))

    b_rings = []
    for zb, bx_w, by_t in [(0.755, 0.012, 0.010), (0.790, 0.027, 0.011), (0.835, 0.032, 0.010),
                           (0.895, 0.020, 0.007), (0.945, 0.007, 0.003), (0.965, 0.001, 0.001)]:
        b_rings.append([
            Vector((0.0, +bx_w * s, zb * s)), Vector((+by_t * s, 0.0, zb * s)),
            Vector((0.0, -bx_w * s, zb * s)), Vector((-by_t * s, 0.0, zb * s)),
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

    idle_pose = eval_clip_pose("idle", 0.0, pts, is_guard=True)
    _apply_anatomical_pose(arm_obj, rest_info, pts, idle_pose)
    bpy.context.view_layer.update()
    pb_hr = arm_obj.pose.bones["HandR"]
    A_idle_hr = pb_hr.matrix.to_3x3() @ rest_info["HandR"]["mat3"].inverted()
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    R_upright = Euler((math.radians(4.0), 0.0, 0.0), "XYZ").to_matrix()
    R_spear_rest = A_idle_hr.inverted() @ R_upright
    spear_world = Matrix.Translation(grip_center) @ R_spear_rest.to_4x4()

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
# PART-AWARE ANALYTICAL SMOOTH SKINNING (MAX 4 WEIGHTS, ZERO CROSS-BLEED)
# =============================================================================

def _assign_weights_to_obj(obj, skin_zone, pts, rest_info):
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
        leg_frac = smoothstep(z_hip_s + 0.04 * s, z_hip_s - 0.16 * s, z)
        lr_l = smoothstep(-0.085 * s, +0.085 * s, co.x)
        lr_r = 1.0 - lr_l
        w_hips = 1.0 - leg_frac * 0.88
        rem = 1.0 - w_hips
        if long_robe and z < z_knee + 0.08 * s:
            shin_t = smoothstep(z_knee + 0.08 * s, z_knee - 0.14 * s, z)
            return {
                "Hips": w_hips,
                "ThighL": rem * lr_l * (1.0 - shin_t),
                "ThighR": rem * lr_r * (1.0 - shin_t),
                "ShinL":  rem * lr_l * shin_t,
                "ShinR":  rem * lr_r * shin_t,
            }
        return {"Hips": w_hips, "ThighL": rem * lr_l, "ThighR": rem * lr_r}

    def arm_chain_weights(co, side_name):
        sh, el, wr = pts[f"shoulder{side_name}"], pts[f"elbow{side_name}"], pts[f"wrist{side_name}"]
        ua_vec = el - sh
        fa_vec = wr - el
        u_ua = (co - sh).dot(ua_vec.normalized()) / ua_vec.length
        u_fa = (co - el).dot(fa_vec.normalized()) / fa_vec.length
        if u_ua < 0.18:
            t1 = smoothstep(-0.18, 0.18, u_ua)
            return {"Chest": (1.0 - t1) * 0.35, f"Shoulder{side_name}": (1.0 - t1) * 0.65, f"UpperArm{side_name}": t1}
        if u_ua < 0.82:
            return {f"UpperArm{side_name}": 1.0}
        if u_fa < 0.18:
            t = smoothstep(-0.18, 0.18, u_fa)
            return {f"UpperArm{side_name}": 1.0 - t, f"Forearm{side_name}": t}
        if u_fa < 0.84:
            return {f"Forearm{side_name}": 1.0}
        t = smoothstep(0.84, 1.06, u_fa)
        return {f"Forearm{side_name}": 1.0 - t, f"Hand{side_name}": t}

    def leg_chain_weights(co, side_name):
        z = co.z
        if z > z_hip_s - 0.04 * s:
            t = smoothstep(z_hip_s + 0.05 * s, z_hip_s - 0.05 * s, z)
            return {"Hips": 1.0 - t, f"Thigh{side_name}": t}
        if z > z_knee + 0.06 * s:
            return {f"Thigh{side_name}": 1.0}
        if z > z_knee - 0.06 * s:
            t = smoothstep(z_knee + 0.06 * s, z_knee - 0.06 * s, z)
            return {f"Thigh{side_name}": 1.0 - t, f"Shin{side_name}": t}
        if z > z_ankle + 0.04 * s:
            return {f"Shin{side_name}": 1.0}
        t = smoothstep(z_ankle + 0.04 * s, z_ankle - 0.03 * s, z)
        return {f"Shin{side_name}": 1.0 - t, f"Foot{side_name}": t}

    if skin_zone.startswith("rigid_"):
        tag = skin_zone[6:]
        if tag in ("Head", "HandL", "HandR", "ShinL", "ShinR", "Chest"):
            fixed = {tag: 1.0}
        elif tag in ("HipPropL", "HipPropR"):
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
            if co.z < z_head + 0.005 * s:
                t = smoothstep(z_neck + 0.03 * s, z_head + 0.005 * s, co.z)
                set_w(vi, {"Neck": 1.0 - t, "Head": t})
            else:
                set_w(vi, {"Head": 1.0})
        elif skin_zone in ("arm_L", "arm_R"):
            set_w(vi, arm_chain_weights(co, skin_zone[-1]))
        elif skin_zone in ("sleeve_L", "sleeve_R"):
            sn = skin_zone[-1]
            sh, el = pts[f"shoulder{sn}"], pts[f"elbow{sn}"]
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
            t = smoothstep(z_spine - 0.02 * s, z_chest - 0.02 * s, co.z)
            set_w(vi, {"Spine": (1.0 - t) * 0.65, "Hips": (1.0 - t) * 0.15, "Chest": 0.20 + 0.80 * t})
        elif skin_zone in ("pauldron_L", "pauldron_R"):
            sn = skin_zone[-1]
            sh, el = pts[f"shoulder{sn}"], pts[f"elbow{sn}"]
            u = (co - sh).dot((el - sh).normalized()) / (el - sh).length
            t = smoothstep(-0.05, 0.35, u)
            set_w(vi, {"Chest": (1.0 - t) * 0.35, f"Shoulder{sn}": 0.45, f"UpperArm{sn}": 0.20 + t * 0.35})
        else:
            set_w(vi, torso_weights(co))


def join_and_bind_character(char_id, part_list, arm_obj, pts, rest_info):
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

    for p in char_mesh.data.polygons:
        p.use_smooth = True

    char_mesh.parent = arm_obj
    mod = char_mesh.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    return char_mesh


# =============================================================================
# 10 PROCEDURAL NLA ANIMATION CLIPS (PRESERVED EXACTLY)
# =============================================================================

def _apply_anatomical_pose(arm_obj, rest_info, pts, pose_dict, prev_quats=None):
    A = {}
    ua_l_vec = (rest_info["UpperArmL"]["tail"] - rest_info["UpperArmL"]["head"]).normalized()
    rest_abduct_ua = math.degrees(math.atan2(ua_l_vec.x, -ua_l_vec.z))
    fa_l_vec = (rest_info["ForearmL"]["tail"] - rest_info["ForearmL"]["head"]).normalized()
    rest_abduct_fa = math.degrees(math.atan2(fa_l_vec.x, -fa_l_vec.z))
    rest_fwd_fa = math.degrees(math.atan2(-fa_l_vec.y, -fa_l_vec.z))

    A["Root"] = Matrix.Identity(3)

    hips_world_pos = pose_dict.get("hips_pos", rest_info["Hips"]["head"].copy())
    hips_delta_w = hips_world_pos - rest_info["Hips"]["head"]
    pb_hips = arm_obj.pose.bones["Hips"]
    pb_hips.location = rest_info["Hips"]["mat3"].inverted() @ hips_delta_w

    hp, hr, hy = pose_dict.get("Hips", (0.0, 0.0, 0.0))
    A["Hips"] = anat_mat(hp, hr, hy)

    for bname, parent in [("Spine", "Hips"), ("Chest", "Spine"), ("Neck", "Chest"), ("Head", "Neck")]:
        p, r, y = pose_dict.get(bname, (0.0, 0.0, 0.0))
        A[bname] = A[parent] @ anat_mat(p, r, y)

    for sn, side in [("L", +1), ("R", -1)]:
        sp_f, sh_elev, sh_prot = pose_dict.get(f"Shoulder{sn}", (0.0, 0.0, 0.0))
        A[f"Shoulder{sn}"] = A["Chest"] @ anat_mat(sp_f, side * sh_elev, -side * sh_prot)

        u_fwd, u_abd, u_tw = pose_dict.get(f"UpperArm{sn}", (0.0, 8.0, 0.0))
        delta_abd = u_abd - rest_abduct_ua
        A[f"UpperArm{sn}"] = A[f"Shoulder{sn}"] @ anat_mat(-u_fwd, side * delta_abd, side * u_tw)

        f_bend, f_tw = pose_dict.get(f"Forearm{sn}", (10.0, 0.0))
        kink_abd = rest_abduct_ua - rest_abduct_fa
        A[f"Forearm{sn}"] = A[f"UpperArm{sn}"] @ anat_mat(-(f_bend - rest_fwd_fa), side * kink_abd, side * f_tw)

        hw_f, hw_u, hw_t = pose_dict.get(f"Hand{sn}", (0.0, 0.0, 0.0))
        A[f"Hand{sn}"] = A[f"Forearm{sn}"] @ anat_mat(-hw_f, side * hw_u, side * hw_t)

    for sn, side in [("L", +1), ("R", -1)]:
        t_fwd, t_abd, t_tw = pose_dict.get(f"Thigh{sn}", (0.0, 0.0, 0.0))
        A[f"Thigh{sn}"] = A["Hips"] @ anat_mat(-t_fwd, side * t_abd, -side * t_tw)

        k_bend = pose_dict.get(f"Shin{sn}", (0.0,))[0]
        A[f"Shin{sn}"] = A[f"Thigh{sn}"] @ anat_mat(+k_bend, 0.0, 0.0)

        f_down, f_roll = pose_dict.get(f"Foot{sn}", (0.0, 0.0))
        A[f"Foot{sn}"] = A[f"Shin{sn}"] @ anat_mat(+f_down, side * f_roll, 0.0)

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
    return {
        "hips_pos": Vector((0.0, 0.0, 0.140)),
        "Hips":      (88.0, 0.0, 0.0),
        "Spine":     (2.0,  2.0, 0.0),
        "Chest":     (1.0, -2.0, 0.0),
        "Neck":      (-4.0, 6.0, 26.0),
        "Head":      (-4.0, 8.0, 32.0),
        "ShoulderL": (8.0,  4.0, 10.0),
        "UpperArmL": (125.0, 38.0, -20.0),
        "ForearmL":  (32.0, 0.0),
        "HandL":     (12.0, 0.0, 0.0),
        "ShoulderR": (6.0,  3.0, 8.0),
        "UpperArmR": (110.0 if not is_guard else 18.0, 42.0 if not is_guard else 26.0, 15.0),
        "ForearmR":  (28.0 if not is_guard else 18.0, 0.0),
        "HandR":     (10.0, 0.0, 0.0),
        "ThighL":    (-3.0, 8.0, 10.0),
        "ShinL":     (6.0,),
        "FootL":     (38.0, 6.0),
        "ThighR":    (-2.0, 11.0, 14.0),
        "ShinR":     (8.0,),
        "FootR":     (42.0, 8.0),
    }


def eval_clip_pose(clip_name, u, pts, is_guard=False):
    s = pts["s"]
    z_hips0 = pts["hips"].z
    w = 2.0 * math.pi * u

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

    if clip_name == "walk":
        c1 = math.cos(w)
        s1 = math.sin(w)
        bounce = -0.026 * s * math.cos(2.0 * w) - 0.018 * s
        th_l = 27.0 * c1 + 4.0
        th_r = -27.0 * c1 + 4.0
        kn_l = 8.0 + 44.0 * max(0.0, -s1) ** 1.15 + 8.0 * max(0.0, c1)
        kn_r = 8.0 + 44.0 * max(0.0, +s1) ** 1.15 + 8.0 * max(0.0, -c1)
        ft_l = -14.0 * max(0.0, c1) + 18.0 * max(0.0, -c1)
        ft_r = -14.0 * max(0.0, -c1) + 18.0 * max(0.0, c1)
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

    if clip_name == "soak":
        br = math.sin(w)
        sw = math.sin(w + 0.4)
        return {
            "hips_pos": Vector((0.008 * s * sw, 0.02 * s, 0.480 + 0.006 * br)),
            "Hips":      (-6.0, 1.2 * sw, 0.0),
            "Spine":     (-4.0 - 1.5 * br, 1.5 * sw, 1.0 * sw),
            "Chest":     (-4.0 - 2.5 * br, 1.2 * sw, 1.5 * sw),
            "Neck":      (-3.0 + 1.5 * br, -3.5 * sw, 6.0 * sw),
            "Head":      (-4.0 + 2.0 * math.sin(w - 0.5), -4.5 * sw, 9.0 * sw),
            "ShoulderL": (2.0, 4.0 + 2.0 * br, 2.0),
            "UpperArmL": (28.0 + 2.0 * br, 38.0 + 3.0 * br, -8.0),
            "ForearmL":  (52.0 - 3.0 * br, 0.0),
            "HandL":     (-12.0, 0.0, 0.0),
            "ShoulderR": (2.0, 4.0 + 2.0 * br, 2.0),
            "UpperArmR": (28.0 + 2.0 * br, 38.0 + 3.0 * br, -8.0),
            "ForearmR":  (52.0 - 3.0 * br, 0.0),
            "HandR":     (-12.0, 0.0, 0.0),
            "ThighL":    (76.0, 14.0, 8.0),
            "ShinL":     (76.0,),
            "FootL":     (8.0, 0.0),
            "ThighR":    (76.0, 14.0, 8.0),
            "ShinR":     (76.0,),
            "FootR":     (8.0, 0.0),
        }

    if clip_name == "lounge":
        br = math.sin(w)
        lk = math.sin(w - 0.3)
        return {
            "hips_pos": Vector((0.0, 0.03 * s, 0.520 + 0.004 * br)),
            "Hips":      (-10.0, 0.8 * lk, 0.0),
            "Spine":     (-6.0 - 1.2 * br, 1.0 * lk, 0.0),
            "Chest":     (-5.0 - 2.0 * br, 1.0 * lk, 1.2 * lk),
            "Neck":      (7.0 + 1.0 * br, -1.5 * lk, 4.0 * lk),
            "Head":      (8.0 + 1.5 * math.sin(w + 0.4), -2.0 * lk, 6.5 * lk),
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

    if clip_name == "sweat_cough":
        spasm = math.exp(-((u - 0.22) / 0.065) ** 2) + 0.85 * math.exp(-((u - 0.44) / 0.070) ** 2)
        wipe = math.exp(-((u - 0.76) / 0.14) ** 2)
        heave = math.sin(w)
        return {
            "hips_pos": Vector((0.0, 0.015 * s, z_hips0 - 0.048 * s - 0.018 * s * spasm)),
            "Hips":      (8.0 + 4.0 * spasm, 0.0, 0.0),
            "Spine":     (12.0 + 7.0 * spasm + 2.0 * heave, 2.0 * wipe, -3.0 * wipe),
            "Chest":     (10.0 + 9.0 * spasm + 3.0 * heave, 2.0 * wipe, -4.0 * wipe),
            "Neck":      (6.0 + 7.0 * spasm - 6.0 * wipe, 0.0, 3.0 * wipe),
            "Head":      (8.0 + 10.0 * spasm - 8.0 * wipe, 3.0 * wipe, 5.0 * math.sin(w)),
            "ShoulderL": (6.0, 4.0 * spasm, 8.0),
            "UpperArmL": (26.0 + 6.0 * spasm, 6.0, -20.0),
            "ForearmL":  (58.0 + 12.0 * spasm, 0.0),
            "HandL":     (10.0, 0.0, 0.0),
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

    if clip_name == "stagger":
        s1, c1, s2 = math.sin(w), math.cos(w), math.sin(2.0 * w)
        drop = -0.052 * s - 0.020 * s * abs(s1)
        return {
            "hips_pos": Vector((0.062 * s * s1, -0.020 * s * c1, z_hips0 + drop)),
            "Hips":      (9.0 + 3.0 * c1, 9.0 * s1, 7.0 * c1),
            "Spine":     (10.0 + 4.0 * s2, 9.0 * s1, -6.0 * c1),
            "Chest":     (9.0 + 4.0 * c1, 10.0 * s1, -8.0 * c1),
            "Neck":      (8.0 + 6.0 * math.sin(w + 1.0), -11.0 * s1, 10.0 * c1),
            "Head":      (10.0 + 8.0 * math.sin(w + 1.4), -13.0 * s1, 14.0 * c1),
            "ShoulderL": (4.0, 10.0 - 6.0 * s1, 8.0),
            "UpperArmL": (48.0 + 18.0 * c1, 36.0 - 12.0 * s1, -8.0),
            "ForearmL":  (36.0 + 16.0 * math.sin(w + 0.5), 0.0),
            "HandL":     (-12.0, 0.0, 0.0),
            "ShoulderR": (4.0, 10.0 + 6.0 * s1, 8.0),
            "UpperArmR": (48.0 - 18.0 * c1, 36.0 + 12.0 * s1, -8.0),
            "ForearmR":  (36.0 - 16.0 * math.sin(w + 0.5), 0.0),
            "HandR":     (-12.0, 0.0, 0.0),
            "ThighL":    (22.0 + 14.0 * max(0.0, s1), 7.0, 4.0),
            "ShinL":     (32.0 + 24.0 * max(0.0, s1),),
            "FootL":     (-10.0, 0.0),
            "ThighR":    (22.0 + 14.0 * max(0.0, -s1), 7.0, 4.0),
            "ShinR":     (32.0 + 24.0 * max(0.0, -s1),),
            "FootR":     (-10.0, 0.0),
        }

    if clip_name == "panic_run":
        c1, s1 = math.cos(w), math.sin(w)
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
            "Head":      (-10.0, 4.0 * s1, 12.0 * math.sin(w + 0.3)),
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

    if clip_name == "collapse":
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
                va, vb = pa[k], pb[k]
                out[k] = tuple(lerp(va[i], vb[i], t_s) for i in range(len(vb)))
            return out

        if u <= 0.25:
            return blend_poses(p_stand, p_buck, u / 0.25)
        if u <= 0.58:
            return blend_poses(p_buck, p_knees, (u - 0.25) / 0.33)
        if u <= 0.88:
            return blend_poses(p_knees, p_dead, (u - 0.58) / 0.30)
        st = (u - 0.88) / 0.12
        out = dict(p_dead)
        out["hips_pos"] = p_dead["hips_pos"] + Vector((0.0, 0.0, 0.014 * math.sin(st * math.pi) * (1.0 - st)))
        return out

    if clip_name == "dead_prone":
        return _dead_prone_pose(pts, is_guard=is_guard)

    if clip_name == "work_chore":
        sw, cw = math.sin(w), math.cos(w)
        return {
            "hips_pos": Vector((0.018 * s * sw, -0.015 * s, z_hips0 - 0.042 * s + 0.010 * s * cw)),
            "Hips":      (10.0 + 3.0 * cw, -2.5 * sw, 6.0 * sw),
            "Spine":     (11.0 + 3.5 * cw, 2.0 * sw, 8.0 * sw),
            "Chest":     (10.0 + 4.0 * cw, 2.5 * sw, 11.0 * sw),
            "Neck":      (4.0 - 2.0 * cw, -1.5 * sw, -6.0 * sw),
            "Head":      (8.0 - 3.0 * cw, -2.0 * sw, -8.0 * sw),
            "ShoulderL": (8.0, 4.0, 8.0 - 5.0 * sw),
            "UpperArmL": (46.0 - 16.0 * sw + 8.0 * cw, 16.0 - 6.0 * sw, 16.0 + 8.0 * sw),
            "ForearmL":  (54.0 + 14.0 * cw, 0.0),
            "HandL":     (10.0 * sw, 0.0, 0.0),
            "ShoulderR": (10.0, 5.0, 10.0 + 6.0 * sw),
            "UpperArmR": (54.0 + 22.0 * sw + 10.0 * cw, 18.0 + 8.0 * sw, 20.0 - 10.0 * sw),
            "ForearmR":  (58.0 - 18.0 * cw, 0.0),
            "HandR":     (-12.0 * sw, 0.0, 0.0),
            "ThighL":    (16.0 + 3.0 * cw, 6.0, 4.0),
            "ShinL":     (22.0 + 4.0 * cw,),
            "FootL":     (-6.0, 0.0),
            "ThighR":    (16.0 - 3.0 * cw, 6.0, 4.0),
            "ShinR":     (22.0 - 4.0 * cw,),
            "FootR":     (-6.0, 0.0),
        }

    raise ValueError(f"Unknown clip: {clip_name}")


def bake_all_nla_animations(arm_obj, rest_info, pts, is_guard=False):
    bpy.context.scene.render.fps = FPS
    arm_obj.animation_data_create()
    arm_obj.animation_data.use_nla = False

    tracks = []
    for clip_name, duration_s, is_loop in ANIMATION_SPECS:
        n_frames = int(round(duration_s * FPS))
        act = bpy.data.actions.new(name=clip_name)
        arm_obj.animation_data.action = act

        for pb in arm_obj.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)

        prev_quats = None
        for f in range(n_frames + 1):
            u = f / float(n_frames)
            pose_dict = eval_clip_pose(clip_name, u, pts, is_guard=is_guard)
            prev_quats = _apply_anatomical_pose(arm_obj, rest_info, pts, pose_dict, prev_quats=prev_quats)

            arm_obj.pose.bones["Hips"].keyframe_insert(data_path="location", frame=f)
            for bname in BONE_NAMES:
                arm_obj.pose.bones[bname].keyframe_insert(data_path="rotation_quaternion", frame=f)

        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

        trk = arm_obj.animation_data.nla_tracks.new()
        trk.name = clip_name
        strip = trk.strips.new(clip_name, 0, act)
        strip.name = clip_name
        strip.frame_start = 0.0
        strip.frame_end = float(n_frames)
        trk.mute = True
        tracks.append(trk)
        arm_obj.animation_data.action = None

    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)

    for trk in tracks:
        trk.mute = False
    arm_obj.animation_data.use_nla = True


# =============================================================================
# GLB VERIFICATION INSPECTOR
# =============================================================================

def inspect_glb(filepath):
    size_kb = os.path.getsize(filepath) / 1024.0
    with open(filepath, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        assert magic == b"glTF", f"Invalid GLB magic in {filepath}"
        clen, ctype = struct.unpack("<II", f.read(8))
        assert ctype == 0x4E4F534A, "First chunk is not JSON"
        g = json.loads(f.read(clen))
        blen, btype = struct.unpack("<II", f.read(8))
        bin_data = f.read(blen)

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
                total_tris += g["accessors"][prim["attributes"]["POSITION"]]["count"] // 3

    for node in g.get("nodes", []):
        if "mesh" in node and "skin" in node:
            m = g["meshes"][node["mesh"]]
            for prim in m["primitives"]:
                acc = g["accessors"][prim["attributes"]["POSITION"]]
                if "min" in acc and "max" in acc:
                    for k in range(3):
                        gmin[k] = min(gmin[k], acc["min"][k])
                        gmax[k] = max(gmax[k], acc["max"][k])
                bv = g["bufferViews"][acc["bufferView"]]
                off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
                stride = bv.get("byteStride", 12)
                for i in range(acc["count"]):
                    vx, vy, vz = struct.unpack_from("<3f", bin_data, off + i * stride)
                    if vy < 0.08:
                        foot_min_z = min(foot_min_z, vz)
                        foot_max_z = max(foot_max_z, vz)
                    elif 1.54 < vy < 1.70:
                        head_min_z = min(head_min_z, vz)
                        head_max_z = max(head_max_z, vz)

    anims = []
    for a in g.get("animations", []):
        max_t = 0.0
        for smp in a.get("samplers", []):
            acc = g["accessors"][smp["input"]]
            if "max" in acc:
                max_t = max(max_t, acc["max"][0])
        anims.append((a["name"], round(max_t, 3)))

    skins = g.get("skins", [])
    joint_names = [g["nodes"][ji]["name"] for ji in skins[0]["joints"]] if skins else []

    handr_children = []
    for n in g.get("nodes", []):
        if n.get("name") == "HandR":
            handr_children = [g["nodes"][ci].get("name") for ci in n.get("children", [])]

    facing_ok = (foot_max_z > 0.14 and foot_max_z > abs(foot_min_z) and head_max_z > 0.095)

    return {
        "file": os.path.basename(filepath),
        "size_kb": round(size_kb, 1),
        "tris": total_tris,
        "images": len(g.get("images", [])),
        "materials": len(g.get("materials", [])),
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
    """Build, rig, animate, pack PBR textures, export, and verify one Roman character .glb."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS

    textures = build_character_textures(spec)
    mats = build_character_materials(spec, textures)
    pts = compute_rig_points(spec)
    arm_obj, rest_info = build_armature(pts)

    parts = []
    parts.append((build_torso_and_neck(spec, pts, mats), "torso"))
    parts.extend(build_head_and_face(spec, pts, mats))
    parts.extend(build_hair_and_beard(spec, pts, mats))
    parts.extend(build_arms_and_hands(spec, pts, mats))
    parts.extend(build_legs_feet_and_sandals(spec, pts, mats))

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

    char_mesh = join_and_bind_character(spec["id"], parts, arm_obj, pts, rest_info)

    export_objs = [arm_obj, char_mesh]
    is_guard = (costume == "guard_lorica")
    if is_guard:
        spear_obj = build_guard_watch_spear(spec, pts, mats, arm_obj, rest_info)
        export_objs.append(spear_obj)

    bake_all_nla_animations(arm_obj, rest_info, pts, is_guard=is_guard)

    # Images are disk-backed and already packed cleanly in _make_packed_image()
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
        export_image_format="JPEG",
        export_jpeg_quality=85,
        export_image_quality=85,
        export_rest_position_armature=True,
        export_optimize_animation_size=True,
    )

    return inspect_glb(out_path)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    only_filter = None
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if "--only" in args:
            idx = args.index("--only")
            if idx + 1 < len(args):
                only_filter = set(args[idx + 1].split(","))

    results = []
    expected_anims = [a[0] for a in ANIMATION_SPECS]

    for spec in CHARACTER_SPECS:
        if only_filter and spec["filename"] not in only_filter and spec["id"] not in only_filter:
            continue
        print(f"\n=== Building {spec['filename']} ({spec['id']}) ===")
        info = generate_character(spec)
        results.append(info)

        anim_names = [a[0] for a in info["anims"]]
        missing = [n for n in expected_anims if n not in anim_names]
        assert not missing, f"{info['file']} missing animations: {missing}"
        assert info["skins"] >= 1, f"{info['file']} missing skin!"
        assert info["joints"] == len(BONE_NAMES), f"{info['file']} expected {len(BONE_NAMES)} joints, got {info['joints']}"
        assert info["has_uv"], f"{info['file']} missing UVs!"
        assert info["facing_ok"], f"{info['file']} facing check failed! foot_z={info['foot_z']}, head_z={info['head_z']}"
        assert abs(info["bbox_min"][1]) < 0.005, f"{info['file']} floor Y_min={info['bbox_min'][1]} not ~0.000!"

        print(
            f"  OK: {info['file']} | {info['size_kb']} KB | {info['tris']} tris | "
            f"imgs={info['images']} mats={info['materials']} | H={info['height']}m | "
            f"Ymin={info['bbox_min'][1]:+.3f} | footZ={info['foot_z']} noseZ={info['head_z'][1]:+.3f} | "
            f"joints={info['joints']} | anims={len(info['anims'])} | "
            f"HandR_children={info['handr_children']}"
        )

    print("\n" + "=" * 102)
    print("SUMMARY — PHOTOREALISTIC ROMAN CHARACTER SUITE (THERMAE IMPERIUM)")
    print("=" * 102)
    for r in results:
        an_str = ", ".join(f"{n}({t}s)" for n, t in r["anims"])
        print(
            f"{r['file']:<20} {r['size_kb']:>7.1f} KB | {r['tris']:>6} tris | imgs={r['images']:>2} | "
            f"H={r['height']:.3f}m | Ymin={r['bbox_min'][1]:+.3f} | clips={len(r['anims'])}"
        )
        print(f"   clips: {an_str}")


if __name__ == "__main__":
    main()
