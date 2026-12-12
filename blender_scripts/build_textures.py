#!/usr/bin/env python3
"""
Builds optimized web-ready PBR texture sets (albedo, normal, roughness)
from generated classical Roman art assets plus procedural utility textures
(steam puff, Voronoi water caustics, blood pool decal, bronze patina, linen).
"""
import glob
import math
import os
import numpy as np
from PIL import Image, ImageFilter

ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/6a0a4095-ab5d-4e63-ab43-2e359176dac2"
OUT_DIR = "/home/antigravity/thermae-imperium/public/assets/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def find_artifact(prefix: str) -> str:
    matches = sorted(glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.jpg")) +
                     glob.glob(os.path.join(ARTIFACT_DIR, f"{prefix}_*.png")))
    if not matches:
        raise FileNotFoundError(f"Could not find generated artifact for prefix: {prefix}")
    return matches[-1]


def compute_normal_map(gray: np.ndarray, strength: float = 2.5, wrap: bool = True) -> Image.Image:
    """Compute tangent-space normal map from height array [0..1]."""
    h, w = gray.shape
    if wrap:
        gx = (np.roll(gray, -1, axis=1) - np.roll(gray, 1, axis=1)) * 0.5
        gy = (np.roll(gray, -1, axis=0) - np.roll(gray, 1, axis=0)) * 0.5
        # Multi-scale Sobel blend for both fine grain and masonry bevels
        gx2 = (np.roll(gray, -2, axis=1) - np.roll(gray, 2, axis=1)) * 0.25
        gy2 = (np.roll(gray, -2, axis=0) - np.roll(gray, 2, axis=0)) * 0.25
    else:
        gx = np.gradient(gray, axis=1)
        gy = np.gradient(gray, axis=0)
        gx2, gy2 = gx, gy

    dx = -(gx * 0.65 + gx2 * 0.35) * strength
    dy = -(gy * 0.65 + gy2 * 0.35) * strength
    dz = np.ones_like(dx)
    norm = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-6
    nx = (dx / norm) * 0.5 + 0.5
    ny = (dy / norm) * 0.5 + 0.5
    nz = (dz / norm) * 0.5 + 0.5
    rgb = np.stack([nx, ny, nz], axis=-1)
    return Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def process_pbr_asset(prefix: str, out_name: str, size: tuple[int, int],
                      normal_strength: float, rough_base: float, rough_var: float,
                      invert_height_for_rough: bool = True, wrap: bool = True):
    src_path = find_artifact(prefix)
    img = Image.open(src_path).convert("RGB").resize(size, Image.Resampling.LANCZOS)
    albedo_path = os.path.join(OUT_DIR, f"{out_name}_albedo.jpg")
    img.save(albedo_path, quality=88, optimize=True)

    arr = np.asarray(img, dtype=np.float32) / 255.0
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    # Subtle slight blur on height before normal to kill JPEG noise while preserving crisp mortar/carving
    gray_img = Image.fromarray(np.clip(gray * 255, 0, 255).astype(np.uint8), mode="L")
    smooth_gray = np.asarray(gray_img.filter(ImageFilter.GaussianBlur(radius=0.8)), dtype=np.float32) / 255.0
    detail_gray = gray * 0.45 + smooth_gray * 0.55

    normal_img = compute_normal_map(detail_gray, strength=normal_strength, wrap=wrap)
    normal_img.save(os.path.join(OUT_DIR, f"{out_name}_normal.jpg"), quality=86, optimize=True)

    # Roughness map: darker crevices/mortar => rougher when invert_height_for_rough=True
    r_signal = (1.0 - detail_gray) if invert_height_for_rough else detail_gray
    rough = np.clip(rough_base + (r_signal - 0.5) * rough_var, 0.08, 0.96)
    rough_img = Image.fromarray(np.clip(rough * 255.0, 0, 255).astype(np.uint8), mode="L")
    rough_img.save(os.path.join(OUT_DIR, f"{out_name}_roughness.jpg"), quality=82, optimize=True)
    print(f"Processed PBR set: {out_name} ({size[0]}x{size[1]})")


def make_caustics(size: int = 512):
    """Seamless Voronoi-edge water caustics texture."""
    rng = np.random.default_rng(42)
    num_pts = 44
    pts = rng.uniform(0, 1, size=(num_pts, 2))
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size

    d1 = np.full((size, size), 10.0, dtype=np.float32)
    d2 = np.full((size, size), 10.0, dtype=np.float32)
    for px, py in pts:
        dx = np.abs(x - px)
        dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(y - py)
        dy = np.minimum(dy, 1.0 - dy)
        dist = np.sqrt(dx * dx + dy * dy)
        mask1 = dist < d1
        d2 = np.where(mask1, d1, np.minimum(d2, dist))
        d1 = np.where(mask1, dist, d1)

    edge = np.clip(1.0 - (d2 - d1) * 14.0, 0.0, 1.0)
    caustic = np.power(edge, 2.2)
    # Soft glow pass
    img = Image.fromarray(np.clip(caustic * 255.0, 0, 255).astype(np.uint8), mode="L")
    glow = img.filter(ImageFilter.GaussianBlur(radius=3.5))
    combined = np.clip(np.asarray(img, dtype=np.float32) * 0.7 + np.asarray(glow, dtype=np.float32) * 0.65, 0, 255)
    Image.fromarray(combined.astype(np.uint8), mode="L").save(os.path.join(OUT_DIR, "caustics_tile.png"), optimize=True)
    print("Generated caustics_tile.png")


def make_steam_puff(size: int = 256):
    """Soft volumetric cloud puff sprite with organic multi-lobe silhouette."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size - 0.5
    rng = np.random.default_rng(7)
    alpha = np.zeros((size, size), dtype=np.float32)
    lobes = [
        (0.0, 0.0, 0.34, 0.55),
        (-0.14, 0.06, 0.24, 0.42),
        (0.15, 0.04, 0.25, 0.40),
        (0.02, -0.14, 0.24, 0.38),
        (-0.08, -0.10, 0.20, 0.30),
        (0.11, -0.11, 0.19, 0.30),
        (0.0, 0.14, 0.22, 0.32),
    ]
    for lx, ly, rad, weight in lobes:
        r = np.sqrt((x - lx) ** 2 + (y - ly) ** 2) / rad
        falloff = np.clip(1.0 - r * r, 0.0, 1.0)
        alpha += np.power(falloff, 1.8) * weight

    # Organic wisp modulation
    ang = np.arctan2(y, x)
    rad_c = np.sqrt(x * x + y * y)
    wisp = 0.88 + 0.12 * np.sin(ang * 5.0 + rad_c * 8.0) * np.cos(ang * 3.0 - rad_c * 6.0)
    alpha = np.clip(alpha * wisp, 0.0, 1.0)
    # Soft circular mask so zero edge clipping
    outer = np.clip(1.0 - np.power(rad_c / 0.48, 3.0), 0.0, 1.0)
    alpha = alpha * outer

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = 246
    rgba[:, :, 1] = 242
    rgba[:, :, 2] = 235
    rgba[:, :, 3] = np.clip(alpha * 235.0, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(os.path.join(OUT_DIR, "steam_puff.png"), optimize=True)
    print("Generated steam_puff.png")


def make_blood_decal(size: int = 256):
    """Organic dark arterial crimson pool + fine droplets decal for crime scenes."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size - 0.5
    rng = np.random.default_rng(13)
    field = np.zeros((size, size), dtype=np.float32)
    blobs = [
        (0.0, 0.0, 0.22, 1.2),
        (-0.11, 0.07, 0.14, 0.9),
        (0.12, -0.05, 0.15, 0.95),
        (0.05, 0.13, 0.12, 0.85),
        (-0.08, -0.11, 0.11, 0.8),
    ]
    # Add fine splatter droplets
    for _ in range(18):
        angle = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(0.18, 0.40)
        blobs.append((math.cos(angle) * dist, math.sin(angle) * dist, rng.uniform(0.015, 0.045), 1.0))

    for bx, by, rad, w in blobs:
        r = np.sqrt((x - bx) ** 2 + (y - by) ** 2) / rad
        field = np.maximum(field, np.clip((1.0 - r) * w, 0.0, 1.0))

    alpha = np.clip((field - 0.15) * 3.8, 0.0, 1.0)
    # Deeper dark core, slightly brighter crimson rim
    core = np.clip(field * 1.4, 0.0, 1.0)
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(115 - core * 52, 42, 125).astype(np.uint8)
    rgba[:, :, 1] = np.clip(14 - core * 8, 4, 18).astype(np.uint8)
    rgba[:, :, 2] = np.clip(16 - core * 8, 5, 20).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 238, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(os.path.join(OUT_DIR, "blood_decal.png"), optimize=True)
    print("Generated blood_decal.png")


def make_bronze_patina(size: int = 512):
    """Hammered Roman antique bronze with subtle verdigris patina."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size
    n1 = np.sin(x * 2 * math.pi * 6) * np.cos(y * 2 * math.pi * 6) * 0.5 + 0.5
    n2 = np.sin((x + y) * 2 * math.pi * 13 + n1 * 2.0) * 0.5 + 0.5
    rng = np.random.default_rng(99)
    grain = rng.normal(0.0, 0.06, size=(size, size)).astype(np.float32)
    h = np.clip(n1 * 0.4 + n2 * 0.4 + 0.2 + grain, 0.0, 1.0)

    # Smooth metallic hammered bronze with subtle verdigris flecks in troughs
    patina = np.clip((0.36 - h) * 3.2, 0.0, 0.65)
    r = (0.56 * (1 - patina) + 0.25 * patina) * (0.85 + 0.25 * h)
    g = (0.40 * (1 - patina) + 0.46 * patina) * (0.85 + 0.25 * h)
    b = (0.21 * (1 - patina) + 0.36 * patina) * (0.85 + 0.25 * h)
    rgb = np.stack([r, g, b], axis=-1)
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).save(
        os.path.join(OUT_DIR, "roman_bronze_albedo.jpg"), quality=88
    )
    compute_normal_map(h, strength=1.8).save(os.path.join(OUT_DIR, "roman_bronze_normal.jpg"), quality=86)
    rough = np.clip(0.28 + patina * 0.55 + (1 - h) * 0.12, 0.15, 0.88)
    Image.fromarray(np.clip(rough * 255, 0, 255).astype(np.uint8), mode="L").save(
        os.path.join(OUT_DIR, "roman_bronze_roughness.jpg"), quality=82
    )
    print("Generated roman_bronze PBR set")


def make_contact_shadow(size: int = 128):
    """Soft radial grounded ambient occlusion shadow decal for under NPCs, columns, benches, and props."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size - 0.5
    r = np.sqrt(x * x + y * y) * 2.0
    alpha = np.clip(1.0 - r, 0.0, 1.0)
    alpha = np.power(alpha, 1.75) * 0.62
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = 16
    rgba[:, :, 1] = 12
    rgba[:, :, 2] = 9
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(os.path.join(OUT_DIR, "contact_shadow.png"), optimize=True)
    print("Generated contact_shadow.png")


def make_edge_ao(size: int = 128):
    """Smooth wall-floor and wall-ceiling architectural crevice ambient occlusion strip."""
    y, _ = np.mgrid[0:size, 0:size].astype(np.float32) / size
    # Darkest at y=0 (wall crease), smoothly fading to transparent at y=1
    alpha = np.power(np.clip(1.0 - y, 0.0, 1.0), 2.1) * 0.55
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = 18
    rgba[:, :, 1] = 13
    rgba[:, :, 2] = 9
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(os.path.join(OUT_DIR, "edge_ao.png"), optimize=True)
    print("Generated edge_ao.png")


def main():
    process_pbr_asset("pompeii_fresco_panel", "pompeii_fresco", (1024, 768),
                      normal_strength=1.4, rough_base=0.72, rough_var=0.22, wrap=False)
    process_pbr_asset("roman_mosaic_neptune", "mosaic_neptune", (1024, 1024),
                      normal_strength=3.2, rough_base=0.42, rough_var=0.36, wrap=False)
    process_pbr_asset("roman_mosaic_geometric", "mosaic_geometric", (1024, 1024),
                      normal_strength=3.0, rough_base=0.45, rough_var=0.34, wrap=True)
    process_pbr_asset("roman_marble_frieze", "marble_frieze", (1024, 512),
                      normal_strength=4.2, rough_base=0.52, rough_var=0.30, wrap=True)
    process_pbr_asset("roman_travertine_marble", "travertine", (1024, 1024),
                      normal_strength=2.6, rough_base=0.52, rough_var=0.30, wrap=True)
    process_pbr_asset("roman_soot_brick", "soot_brick", (1024, 1024),
                      normal_strength=4.5, rough_base=0.84, rough_var=0.22, wrap=True)
    process_pbr_asset("roman_pool_marble", "pool_marble", (1024, 1024),
                      normal_strength=2.2, rough_base=0.22, rough_var=0.24, wrap=True)
    process_pbr_asset("roman_coffered_ceiling", "coffered_ceiling", (1024, 1024),
                      normal_strength=4.0, rough_base=0.64, rough_var=0.26, wrap=True)
    process_pbr_asset("roman_opus_sectile", "opus_sectile", (1024, 1024),
                      normal_strength=2.2, rough_base=0.28, rough_var=0.26, wrap=True)
    process_pbr_asset("roman_cedar_wood", "cedar_wood", (1024, 1024),
                      normal_strength=2.8, rough_base=0.66, rough_var=0.24, wrap=True)

    # Modern Photorealistic Character PBR Textures (Faces, Body Skin, Woven Wool/Linen, Lorica Armor)
    process_pbr_asset("roman_face_citizen", "face_citizen", (512, 512),
                      normal_strength=1.1, rough_base=0.46, rough_var=0.18, wrap=False)
    process_pbr_asset("roman_face_elder", "face_elder", (512, 512),
                      normal_strength=1.25, rough_base=0.50, rough_var=0.18, wrap=False)
    process_pbr_asset("roman_face_merchant", "face_merchant", (512, 512),
                      normal_strength=1.2, rough_base=0.48, rough_var=0.18, wrap=False)
    process_pbr_asset("roman_skin_body", "skin_body", (512, 512),
                      normal_strength=0.9, rough_base=0.44, rough_var=0.16, wrap=True)
    process_pbr_asset("roman_wool_cloth", "wool_cloth", (512, 512),
                      normal_strength=2.2, rough_base=0.86, rough_var=0.14, wrap=True)
    process_pbr_asset("roman_lorica_armor", "lorica_armor", (512, 512),
                      normal_strength=2.8, rough_base=0.34, rough_var=0.26, wrap=True)

    make_caustics(512)
    make_steam_puff(256)
    make_blood_decal(256)
    make_bronze_patina(512)
    make_contact_shadow(128)
    make_edge_ao(128)
    print("ALL PBR TEXTURES BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
