#!/usr/bin/env python3
"""
Museum-grade PBR texture & botanical foliage atlas builder for Aquae Sulis
(the Bath Roman Baths 3D reconstruction).

Generates:
  1. Upgraded Aquae Sulis Architectural PBR sets (1024x1024, pediment 1024x576):
     bath_limestone, bath_weathered_stone, bath_flagstone, bath_lead,
     bath_opus_signinum, bath_sinter_stone, bath_terracotta_roof,
     bath_gorgon_pediment, bath_hippocamp_mosaic
  2. Somerset Valley Terrain PBR sets (1024x1024, seamlessly tileable):
     terrain_grass, terrain_riverbank, terrain_cobble
  3. Tree Bark PBR sets (512x512, seamlessly tileable):
     foliage_bark_oak, foliage_bark_cypress
  4. High-Resolution Alpha-Cutout Foliage Branch Cards (512x512 RGBA PNG):
     foliage_oak_leaves.png, foliage_cypress_leaves.png,
     foliage_willow_leaves.png, foliage_river_reeds.png

All normal maps use OpenGL tangent-space convention (+X right, +Y up, +Z out)
matching Three.js MeshStandardMaterial.
"""
import glob
import math
import os
import numpy as np
from PIL import Image, ImageFilter

ARTIFACT_DIRS = [
    "/home/antigravity/.gemini/jetski/brain/17e5591fe617c3228aaa49bff216f635",
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/16dd2faa-7734-4520-b888-8315d599f70f",
]
OUT_DIR = "/home/antigravity/Kpeved/thermae-imperium/public/assets/textures"
os.makedirs(OUT_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Core Signal-Processing & Seamless Tiling Utilities
# ---------------------------------------------------------------------------

def find_artifact(prefix: str) -> str:
    """Locate the newest generated source artifact matching prefix across brain dirs."""
    for d in ARTIFACT_DIRS:
        if not os.path.isdir(d):
            continue
        matches = sorted(
            glob.glob(os.path.join(d, f"{prefix}_*.jpg"))
            + glob.glob(os.path.join(d, f"{prefix}_*.png"))
        )
        if matches:
            return matches[-1]
    raise FileNotFoundError(f"Could not find generated artifact for prefix: {prefix}")


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / max(edge1 - edge0, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def rgb_to_luma(arr: np.ndarray) -> np.ndarray:
    return 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]


def _gaussian_blur_1d(arr: np.ndarray, sigma: float, axis: int, wrap: bool) -> np.ndarray:
    if sigma <= 1e-4:
        return arr.copy()
    n = arr.shape[axis]
    if wrap:
        freqs = np.fft.rfftfreq(n)
        kernel = np.exp(-2.0 * (math.pi * sigma * freqs) ** 2).astype(np.float32)
        shape = [1] * arr.ndim
        shape[axis] = kernel.shape[0]
        ft = np.fft.rfft(arr, axis=axis)
        return np.fft.irfft(ft * kernel.reshape(shape), n=n, axis=axis).astype(np.float32)
    pad = min(n - 1, max(4, int(math.ceil(sigma * 3.0))))
    pad_width = [(0, 0)] * arr.ndim
    pad_width[axis] = (pad, pad)
    padded = np.pad(arr, pad_width, mode="reflect")
    m = padded.shape[axis]
    freqs = np.fft.rfftfreq(m)
    kernel = np.exp(-2.0 * (math.pi * sigma * freqs) ** 2).astype(np.float32)
    shape = [1] * arr.ndim
    shape[axis] = kernel.shape[0]
    ft = np.fft.rfft(padded, axis=axis)
    blurred = np.fft.irfft(ft * kernel.reshape(shape), n=m, axis=axis).astype(np.float32)
    sl = [slice(None)] * arr.ndim
    sl[axis] = slice(pad, pad + n)
    return blurred[tuple(sl)]


def sep_gaussian_blur(
    arr: np.ndarray, sigma: float, wrap_x: bool = True, wrap_y: bool = True
) -> np.ndarray:
    """Exact separable 2D Gaussian blur with independent periodic/reflect wrapping."""
    out = _gaussian_blur_1d(arr.astype(np.float32, copy=False), sigma, axis=1, wrap=wrap_x)
    out = _gaussian_blur_1d(out, sigma, axis=0, wrap=wrap_y)
    return out


def periodic_fbm(
    h: int,
    w: int,
    base_freqs: tuple[int, ...] = (4, 8, 16, 32),
    weights: tuple[float, ...] = (0.45, 0.28, 0.17, 0.10),
    seed: int = 42,
) -> np.ndarray:
    """100% seamlessly tileable multi-octave value noise in [0..1]."""
    rng = np.random.default_rng(seed)
    y = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)
    x = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)
    out = np.zeros((h, w), dtype=np.float32)
    total_w = 0.0
    for freq, wt in zip(base_freqs, weights):
        grid = rng.uniform(0.0, 1.0, size=(freq, freq)).astype(np.float32)
        gy = y * freq
        gx = x * freq
        y0 = np.floor(gy).astype(np.int32) % freq
        x0 = np.floor(gx).astype(np.int32) % freq
        y1 = (y0 + 1) % freq
        x1 = (x0 + 1) % freq
        fy = gy - np.floor(gy)
        fx = gx - np.floor(gx)
        # Quintic smoothstep for C2 continuity
        sy = fy * fy * fy * (fy * (fy * 6.0 - 15.0) + 10.0)
        sx = fx * fx * fx * (fx * (fx * 6.0 - 15.0) + 10.0)

        v00 = grid[y0[:, None], x0[None, :]]
        v10 = grid[y0[:, None], x1[None, :]]
        v01 = grid[y1[:, None], x0[None, :]]
        v11 = grid[y1[:, None], x1[None, :]]
        top = v00 * (1.0 - sx[None, :]) + v10 * sx[None, :]
        bot = v01 * (1.0 - sx[None, :]) + v11 * sx[None, :]
        layer = top * (1.0 - sy[:, None]) + bot * sy[:, None]
        out += layer * wt
        total_w += wt
    out /= max(total_w, 1e-6)
    return np.clip(out, 0.0, 1.0)


def equalize_tile_illumination(
    arr: np.ndarray,
    sigma: float = 110.0,
    wrap_x: bool = True,
    wrap_y: bool = True,
    strength: float = 0.90,
) -> np.ndarray:
    """
    Removes low-frequency directional vignette / lighting drift across wrapped edges
    by aligning non-periodic edge mean tone to periodic wrapped mean tone.
    Preserves 100% of sharp masonry, stone, and tile detail without any ghosting.
    """
    out = arr.astype(np.float32, copy=True)
    if wrap_x:
        lp_wrap = _gaussian_blur_1d(out, sigma, axis=1, wrap=True)
        lp_refl = _gaussian_blur_1d(out, sigma, axis=1, wrap=False)
        out = out - strength * (lp_refl - lp_wrap)
    if wrap_y:
        lp_wrap = _gaussian_blur_1d(out, sigma, axis=0, wrap=True)
        lp_refl = _gaussian_blur_1d(out, sigma, axis=0, wrap=False)
        out = out - strength * (lp_refl - lp_wrap)
    return np.clip(out, 0.0, 1.0)


def micro_stitch_seam(
    arr: np.ndarray, band: int = 10, wrap_x: bool = True, wrap_y: bool = True
) -> np.ndarray:
    """
    Poisson-like additive boundary reconciliation across a narrow collar at x=0/W-1
    and y=0/H-1 for course-aligned masonry/tile/cobble textures.
    Eliminates residual 1-pixel edge seams with zero double-vision ghosting.
    """
    out = arr.astype(np.float32, copy=True)
    ramp = 0.5 * (1.0 + np.cos(math.pi * (np.arange(band, dtype=np.float32) + 0.5) / band))

    if wrap_x:
        jump = out[:, 0, :] - out[:, -1, :]
        # Slightly smooth jump vertically along the seam so fine grain doesn't streak
        jump = _gaussian_blur_1d(jump, 1.2, axis=0, wrap=wrap_y)
        out[:, :band, :] -= 0.5 * jump[:, None, :] * ramp[None, :, None]
        out[:, -band:, :] += 0.5 * jump[:, None, :] * ramp[None, ::-1, None]

    if wrap_y:
        jump = out[0, :, :] - out[-1, :, :]
        jump = _gaussian_blur_1d(jump, 1.2, axis=0, wrap=wrap_x)
        out[:band, :, :] -= 0.5 * jump[None, :, :] * ramp[:, None, None]
        out[-band:, :, :] += 0.5 * jump[None, :, :] * ramp[::-1, None, None]

    return np.clip(out, 0.0, 1.0)


def _min_error_vertical_cut(err: np.ndarray) -> np.ndarray:
    """Efros & Freeman DP minimum-error vertical path through overlap error map (H, B)."""
    h, b = err.shape
    cost = err.astype(np.float64, copy=True)
    # Softly anchor top & bottom rows near the center so cut itself wraps cleanly
    center = (b - 1) * 0.5
    xs = np.arange(b, dtype=np.float64)
    guide = ((xs - center) / max(b * 0.25, 1.0)) ** 2 * (np.mean(err) * 3.0 + 1e-4)
    cost[0] += guide
    cost[-1] += guide

    back = np.zeros((h, b), dtype=np.int16)
    for y in range(1, h):
        prev = cost[y - 1]
        c_mid = prev
        c_left = np.empty_like(prev)
        c_left[0] = 1e18
        c_left[1:] = prev[:-1]
        c_right = np.empty_like(prev)
        c_right[-1] = 1e18
        c_right[:-1] = prev[1:]

        stacked = np.stack([c_left, c_mid, c_right], axis=0)
        choice = np.argmin(stacked, axis=0)
        best = stacked[choice, np.arange(b)]
        cost[y] += best
        back[y] = choice - 1  # -1, 0, +1 offset

    cut = np.zeros(h, dtype=np.int32)
    cut[-1] = int(np.argmin(cost[-1]))
    for y in range(h - 2, -1, -1):
        cut[y] = int(np.clip(cut[y + 1] + back[y + 1, cut[y + 1]], 0, b - 1))
    return cut


def _quilt_axis_x(arr: np.ndarray, overlap: int) -> np.ndarray:
    """Reduce width from W+B to W seamlessly via min-error seam + 2-band Laplacian blend."""
    h, w_ext, _ = arr.shape
    b = overlap
    w = w_ext - b
    left = arr[:, :b, :]
    right = arr[:, -b:, :]

    err = np.sum((left - right) ** 2, axis=-1)
    cut = _min_error_vertical_cut(err)
    # Smooth cut slightly vertically so feather never staircases
    cut_f = _gaussian_blur_1d(cut.astype(np.float32), 2.0, axis=0, wrap=True)

    xs = np.arange(b, dtype=np.float32)[None, :]
    # Transition from right (x < cut, joins col W-1 across wrap) to left (x > cut, joins col B)
    mask_hi = smoothstep(-2.5, 2.5, xs - cut_f[:, None])
    mask_lo = smoothstep(-16.0, 16.0, xs - cut_f[:, None])
    # Guarantee exact boundary match at x=0 (mask=0 -> right) and x=b-1 (mask=1 -> left)
    mask_lo[:, 0] = 0.0
    mask_lo[:, -1] = 1.0
    mask_hi[:, 0] = 0.0
    mask_hi[:, -1] = 1.0

    l_lo = sep_gaussian_blur(left, 6.0, wrap_x=False, wrap_y=True)
    r_lo = sep_gaussian_blur(right, 6.0, wrap_x=False, wrap_y=True)
    l_hi = left - l_lo
    r_hi = right - r_lo

    seam = (
        l_lo * mask_lo[:, :, None]
        + r_lo * (1.0 - mask_lo[:, :, None])
        + l_hi * mask_hi[:, :, None]
        + r_hi * (1.0 - mask_hi[:, :, None])
    )
    out = np.concatenate([seam, arr[:, b:w, :]], axis=1)
    return np.clip(out, 0.0, 1.0)


def quilt_seamless(
    img: Image.Image,
    target_size: tuple[int, int],
    overlap: int = 96,
    wrap_x: bool = True,
    wrap_y: bool = True,
) -> np.ndarray:
    """
    Converts an organic / non-periodic source image into a 100% seamlessly tileable
    texture of exact target_size using Efros-Freeman minimum-error seam quilting
    with 2-band Laplacian frequency blending (zero ghosting, zero blur, zero seams).
    """
    tw, th = target_size
    ext_w = tw + (overlap if wrap_x else 0)
    ext_h = th + (overlap if wrap_y else 0)
    arr = np.asarray(img.convert("RGB").resize((ext_w, ext_h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0

    if wrap_x:
        arr = _quilt_axis_x(arr, overlap)
    if wrap_y:
        arr = np.transpose(arr, (1, 0, 2))
        arr = _quilt_axis_x(arr, overlap)
        arr = np.transpose(arr, (1, 0, 2))

    # Gentle illumination balance across the quilted wrap
    arr = equalize_tile_illumination(arr, sigma=120.0, wrap_x=wrap_x, wrap_y=wrap_y, strength=0.75)
    return np.clip(arr, 0.0, 1.0)


# ---------------------------------------------------------------------------
# Detail Enhancement, Crevice AO & Multi-Scale OpenGL Normal Maps
# ---------------------------------------------------------------------------

def enhance_clarity_and_crevice_ao(
    arr: np.ndarray,
    clarity: float = 0.36,
    ao_strength: float = 0.24,
    ao_radius: float = 5.5,
    ao_tint: tuple[float, float, float] = (0.86, 0.84, 0.80),
    saturation: float = 1.0,
    contrast: float = 1.0,
    wrap_x: bool = True,
    wrap_y: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Enhances crisp micro-detail (multi-scale local clarity), deepens recessed mortar/carving
    crevice AO, and gently calibrates contrast & saturation without clipping highlights.
    Returns (enhanced_rgb, crevice_mask).
    """
    out = arr.astype(np.float32, copy=True)
    luma = rgb_to_luma(out)

    blur_fine = sep_gaussian_blur(luma, 1.3, wrap_x=wrap_x, wrap_y=wrap_y)
    blur_med = sep_gaussian_blur(luma, 5.5, wrap_x=wrap_x, wrap_y=wrap_y)
    d_fine = luma - blur_fine
    d_med = blur_fine - blur_med

    # Multi-scale local clarity preserving RGB ratios
    detail_boost = clarity * (0.78 * d_fine + 0.42 * d_med)
    gain = np.clip(1.0 + detail_boost / (luma + 0.16), 0.70, 1.35)
    out = np.clip(out * gain[:, :, None], 0.0, 1.0)

    # Contrast around perceptual midpoint
    if abs(contrast - 1.0) > 1e-3:
        mid = float(np.mean(luma))
        out = np.clip((out - mid) * contrast + mid, 0.0, 1.0)

    # Saturation boost/trim
    if abs(saturation - 1.0) > 1e-3:
        l2 = rgb_to_luma(out)[:, :, None]
        out = np.clip(l2 + (out - l2) * saturation, 0.0, 1.0)

    # Authentic crevice AO (local depression below neighborhood mean)
    l_cur = rgb_to_luma(out)
    local_mean = sep_gaussian_blur(l_cur, ao_radius, wrap_x=wrap_x, wrap_y=wrap_y)
    crevice = np.clip((local_mean - l_cur) * 4.2, 0.0, 1.0)
    crevice = smoothstep(0.06, 0.78, crevice)

    tint = np.array(ao_tint, dtype=np.float32)[None, None, :]
    ao_factor = 1.0 - ao_strength * crevice[:, :, None]
    out = out * (ao_factor * (1.0 - 0.35 * crevice[:, :, None]) + ao_factor * tint * (0.35 * crevice[:, :, None]))
    return np.clip(out, 0.0, 1.0), crevice


def _scharr_gradients(h: np.ndarray, wrap_x: bool, wrap_y: bool) -> tuple[np.ndarray, np.ndarray]:
    """Isotropic 3x3 Scharr derivative operator with exact wrap/reflect boundaries."""
    if wrap_x:
        px = np.concatenate([h[:, -1:], h, h[:, :1]], axis=1)
    else:
        px = np.pad(h, ((0, 0), (1, 1)), mode="edge")
    if wrap_y:
        p = np.concatenate([px[-1:, :], px, px[:1, :]], axis=0)
    else:
        p = np.pad(px, ((1, 1), (0, 0)), mode="edge")

    # Scharr weights: 3, 10, 3 (normalized by 32)
    gx = (
        3.0 * (p[:-2, 2:] - p[:-2, :-2])
        + 10.0 * (p[1:-1, 2:] - p[1:-1, :-2])
        + 3.0 * (p[2:, 2:] - p[2:, :-2])
    ) / 32.0
    gy = (
        3.0 * (p[2:, :-2] - p[:-2, :-2])
        + 10.0 * (p[2:, 1:-1] - p[:-2, 1:-1])
        + 3.0 * (p[2:, 2:] - p[:-2, 2:])
    ) / 32.0
    return gx.astype(np.float32), gy.astype(np.float32)


def compute_opengl_normal_map(
    height: np.ndarray,
    strength: float = 3.6,
    wrap_x: bool = True,
    wrap_y: bool = True,
    scale_weights: tuple[float, float, float] = (0.48, 0.34, 0.18),
    sigmas: tuple[float, float, float] = (0.45, 1.6, 4.0),
) -> Image.Image:
    """
    Multi-scale Scharr tangent-space normal map in OpenGL convention (+X right, +Y UP, +Z out)
    so overhead Roman sunlight illuminates top bevels and casts relief shadows below.
    """
    h = height.astype(np.float32)
    gx_tot = np.zeros_like(h)
    gy_tot = np.zeros_like(h)
    for wt, sig in zip(scale_weights, sigmas):
        if wt <= 0.0:
            continue
        hs = sep_gaussian_blur(h, sig, wrap_x=wrap_x, wrap_y=wrap_y) if sig > 0.1 else h
        gx, gy = _scharr_gradients(hs, wrap_x=wrap_x, wrap_y=wrap_y)
        # Compensate derivative attenuation on wider scales so macro bevels stay bold
        scale_gain = 1.0 + sig * 0.48
        gx_tot += gx * wt * scale_gain
        gy_tot += gy * wt * scale_gain

    # OpenGL convention: +U right (dx = -dh/du = -gx), +V up (dy = -dh/dv = +gy)
    dx = -gx_tot * strength
    dy = +gy_tot * strength
    dz = np.ones_like(dx)
    inv_norm = 1.0 / (np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-6)
    nx = (dx * inv_norm) * 0.5 + 0.5
    ny = (dy * inv_norm) * 0.5 + 0.5
    nz = (dz * inv_norm) * 0.5 + 0.5
    rgb = np.stack([nx, ny, nz], axis=-1)
    return Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def save_pbr_trio(
    out_name: str,
    albedo: np.ndarray,
    height: np.ndarray,
    roughness: np.ndarray,
    normal_strength: float,
    wrap_x: bool = True,
    wrap_y: bool = True,
    scale_weights: tuple[float, float, float] = (0.48, 0.34, 0.18),
    sigmas: tuple[float, float, float] = (0.45, 1.6, 4.0),
):
    albedo_img = Image.fromarray(np.clip(albedo * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    albedo_img.save(os.path.join(OUT_DIR, f"{out_name}_albedo.jpg"), quality=92, optimize=True)

    normal_img = compute_opengl_normal_map(
        height,
        strength=normal_strength,
        wrap_x=wrap_x,
        wrap_y=wrap_y,
        scale_weights=scale_weights,
        sigmas=sigmas,
    )
    normal_img.save(os.path.join(OUT_DIR, f"{out_name}_normal.jpg"), quality=90, optimize=True)

    rough_img = Image.fromarray(np.clip(roughness * 255.0, 0, 255).astype(np.uint8), mode="L")
    rough_img.save(os.path.join(OUT_DIR, f"{out_name}_roughness.jpg"), quality=86, optimize=True)
    h, w = albedo.shape[:2]
    print(f"[OK] Built PBR set: {out_name:24s} ({w}x{h}) wrap=({wrap_x},{wrap_y})")


def load_resized_rgb(prefix: str, size: tuple[int, int]) -> np.ndarray:
    src_path = find_artifact(prefix)
    img = Image.open(src_path).convert("RGB").resize(size, Image.Resampling.LANCZOS)
    return np.asarray(img, dtype=np.float32) / 255.0


# ---------------------------------------------------------------------------
# 1. Upgraded Aquae Sulis Architectural PBR Sets
# ---------------------------------------------------------------------------

def build_bath_limestone(size: int = 1024):
    """
    Warm honey-ochre Bath oolitic ashlar blocks with sharper, deeper beveled mortar joints,
    subtle block-to-block tone variation, fine porous limestone grain, and crisp micro-relief.
    """
    arr = load_resized_rgb("tex_bath_limestone", (size, size))
    arr = equalize_tile_illumination(arr, sigma=96.0, wrap_x=True, wrap_y=True, strength=0.92)
    arr = micro_stitch_seam(arr, band=12, wrap_x=True, wrap_y=True)

    # Subtle ashlar block-to-block warm/cool honey-ochre variation aligned to 12 courses x 6 cols
    y_idx = np.arange(size, dtype=np.float32)
    x_idx = np.arange(size, dtype=np.float32)
    course_h = size / 12.0
    block_w = size / 6.0
    row_id = np.floor(y_idx / course_h).astype(np.int32) % 12
    stagger = ((row_id % 2) * (block_w * 0.5))[:, None]
    col_id = np.floor((x_idx[None, :] + stagger) / block_w).astype(np.int32) % 6

    rng = np.random.default_rng(101)
    cell_luma = rng.uniform(-0.055, 0.055, size=(12, 6)).astype(np.float32)
    cell_warm = rng.uniform(-0.025, 0.030, size=(12, 6)).astype(np.float32)
    # Softly blur cell tone across joints so mortar isn't hard-stepped
    b_luma = sep_gaussian_blur(cell_luma[row_id[:, None], col_id], 3.0, wrap_x=True, wrap_y=True)
    b_warm = sep_gaussian_blur(cell_warm[row_id[:, None], col_id], 3.0, wrap_x=True, wrap_y=True)

    arr[:, :, 0] *= 1.0 + b_luma + b_warm * 0.8
    arr[:, :, 1] *= 1.0 + b_luma + b_warm * 0.25
    arr[:, :, 2] *= 1.0 + b_luma - b_warm * 0.7
    arr = np.clip(arr, 0.0, 1.0)

    # Detect crisp ashlar mortar joints (both narrow black-hat depression and dark joint hue)
    luma = rgb_to_luma(arr)
    local_bg = sep_gaussian_blur(luma, 7.0, wrap_x=True, wrap_y=True)
    mortar_raw = np.clip((local_bg - luma) * 5.2, 0.0, 1.0)
    mortar = smoothstep(0.14, 0.65, mortar_raw)
    mortar_bevel = sep_gaussian_blur(mortar, 2.2, wrap_x=True, wrap_y=True)

    # Subtle warm limestone porosity micro-grain + faint weathering mottling
    pores = periodic_fbm(size, size, (32, 64, 128), (0.45, 0.35, 0.20), seed=19)
    weather = periodic_fbm(size, size, (4, 8, 16), (0.5, 0.3, 0.2), seed=23)
    arr *= (0.95 + 0.09 * weather[:, :, None]) * (0.96 + 0.08 * pores[:, :, None])

    # Enhance clarity and carve deep authentic mortar AO
    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.45,
        ao_strength=0.34,
        ao_radius=5.0,
        ao_tint=(0.76, 0.69, 0.56),
        saturation=1.08,
        contrast=1.06,
        wrap_x=True,
        wrap_y=True,
    )
    # Extra mortar darkening for unmistakable ashlar masonry depth
    arr *= 1.0 - 0.22 * mortar[:, :, None]
    arr = np.clip(arr, 0.0, 1.0)

    # Height map: crisp oolitic grain + deep beveled mortar channels
    l_final = rgb_to_luma(arr)
    height = np.clip(
        l_final * 0.58 + pores * 0.14 - mortar_bevel * 0.38 - mortar * 0.22 - crevice * 0.12 + 0.28,
        0.0,
        1.0,
    )
    rough = np.clip(
        0.60 + mortar * 0.28 + crevice * 0.12 + (0.5 - pores) * 0.10 + (weather - 0.5) * 0.10,
        0.42,
        0.95,
    )
    save_pbr_trio(
        "bath_limestone",
        arr,
        height,
        rough,
        normal_strength=4.8,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.45, 0.38, 0.17),
        sigmas=(0.4, 1.5, 3.8),
    )


def build_bath_weathered_stone(size: int = 1024):
    """
    Damp grey-buff lower Roman pier & step masonry with mineral tide marks,
    subtle olive-moss damp crevices, and worn flagstone edges.
    """
    arr = load_resized_rgb("tex_bath_weathered_stone", (size, size))
    arr = equalize_tile_illumination(arr, sigma=105.0, wrap_x=True, wrap_y=True, strength=0.95)
    arr = micro_stitch_seam(arr, band=12, wrap_x=True, wrap_y=True)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.42,
        ao_strength=0.28,
        ao_radius=6.0,
        ao_tint=(0.70, 0.74, 0.62),  # damp olive-moss crevice undertone
        saturation=1.08,
        contrast=1.05,
        wrap_x=True,
        wrap_y=True,
    )

    # Subtle damp mineral tide bands & moss accents in deep crevices
    damp_noise = periodic_fbm(size, size, (4, 8, 16, 32), (0.45, 0.30, 0.15, 0.10), seed=31)
    moss_signal = np.clip((arr[:, :, 1] - arr[:, :, 2]) * 3.5, 0.0, 1.0)
    crevice_moss = crevice * smoothstep(0.38, 0.72, damp_noise)
    moss_col = np.array([0.24, 0.30, 0.16], dtype=np.float32)[None, None, :]
    arr = arr * (1.0 - 0.24 * crevice_moss[:, :, None]) + moss_col * (0.24 * crevice_moss[:, :, None])
    arr = np.clip(arr, 0.0, 1.0)

    luma = rgb_to_luma(arr)
    height = np.clip(luma * 0.74 - crevice * 0.32 + 0.16, 0.0, 1.0)

    # Damp patches & darker worn tide marks have glossy lower roughness; mossy crevices matte
    damp_gloss = smoothstep(0.32, 0.68, 1.0 - damp_noise) * (1.0 - crevice)
    rough = np.clip(
        0.74 - damp_gloss * 0.32 + crevice * 0.20 + moss_signal * 0.14,
        0.28,
        0.95,
    )
    save_pbr_trio(
        "bath_weathered_stone",
        arr,
        height,
        rough,
        normal_strength=4.6,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.44, 0.36, 0.20),
        sigmas=(0.45, 1.8, 4.5),
    )


def build_bath_flagstone(size: int = 1024):
    """
    Large Roman Bath Pennant/limestone paving slabs with crisp dark joints,
    wet specular variation in roughness map, and subtle stone chisel texture.
    """
    arr = load_resized_rgb("tex_bath_flagstone", (size, size))
    arr = equalize_tile_illumination(arr, sigma=110.0, wrap_x=True, wrap_y=True, strength=0.88)
    arr = micro_stitch_seam(arr, band=10, wrap_x=True, wrap_y=True)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.40,
        ao_strength=0.30,
        ao_radius=6.5,
        ao_tint=(0.74, 0.72, 0.64),
        saturation=1.06,
        contrast=1.06,
        wrap_x=True,
        wrap_y=True,
    )

    luma = rgb_to_luma(arr)
    joint_mask = smoothstep(0.18, 0.62, crevice + np.clip((0.36 - luma) * 2.2, 0.0, 1.0))
    joint_bevel = sep_gaussian_blur(joint_mask, 2.5, wrap_x=True, wrap_y=True)

    # Wet steam-condensed paving variation across flagstones
    wet_puddles = periodic_fbm(size, size, (3, 6, 12, 24), (0.48, 0.27, 0.15, 0.10), seed=47)
    wet_mask = smoothstep(0.36, 0.66, wet_puddles) * (1.0 - joint_mask * 0.85)
    # Slightly darken wet stone crowns physically (total internal reflection darkening)
    arr = np.clip(arr * (1.0 - 0.10 * wet_mask[:, :, None]), 0.0, 1.0)

    height = np.clip(rgb_to_luma(arr) * 0.66 - joint_bevel * 0.34 - joint_mask * 0.18 + 0.26, 0.0, 1.0)
    rough = np.clip(
        0.58 - wet_mask * 0.34 + joint_mask * 0.34 + (0.5 - luma) * 0.14,
        0.18,
        0.95,
    )
    save_pbr_trio(
        "bath_flagstone",
        arr,
        height,
        rough,
        normal_strength=4.5,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.46, 0.35, 0.19),
        sigmas=(0.45, 1.8, 4.5),
    )


def build_bath_lead(size: int = 1024):
    """
    Cast Mendip lead plates with pronounced hammered texture, raised burnt-lead
    welded seam strips, and subtle pale lime-scale patination.
    """
    arr = load_resized_rgb("tex_bath_lead_sheets", (size, size))
    arr = equalize_tile_illumination(arr, sigma=105.0, wrap_x=True, wrap_y=True, strength=0.92)
    arr = micro_stitch_seam(arr, band=12, wrap_x=True, wrap_y=True)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.48,
        ao_strength=0.22,
        ao_radius=5.0,
        ao_tint=(0.78, 0.82, 0.82),
        saturation=1.08,
        contrast=1.08,
        wrap_x=True,
        wrap_y=True,
    )

    luma = rgb_to_luma(arr)
    # Detect pale greenish-white mineral lime-scale patination on lead
    patina = smoothstep(0.015, 0.075, (arr[:, :, 1] - arr[:, :, 0]) + (luma - 0.44) * 0.45)
    # Detect raised welded lead ridges (brighter than local mean)
    local_mean = sep_gaussian_blur(luma, 7.0, wrap_x=True, wrap_y=True)
    weld_ridge = np.clip((luma - local_mean) * 3.2, 0.0, 1.0)

    # Subtle extra hammered dimple micro-relief
    hammer = periodic_fbm(size, size, (16, 32, 64), (0.50, 0.32, 0.18), seed=61)
    height = np.clip(luma * 0.68 + weld_ridge * 0.24 - crevice * 0.22 + hammer * 0.12, 0.0, 1.0)

    # Metallic rubbed lead crowns are semi-glossy; lime-scale & seams are chalky matte
    rough = np.clip(
        0.38 + patina * 0.42 + crevice * 0.22 - weld_ridge * 0.10 + (hammer - 0.5) * 0.16,
        0.22,
        0.92,
    )
    save_pbr_trio(
        "bath_lead",
        arr,
        height,
        rough,
        normal_strength=4.6,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.48, 0.34, 0.18),
        sigmas=(0.45, 1.6, 4.2),
    )


def build_bath_opus_signinum(size: int = 1024):
    """
    Rich crushed-terracotta Roman waterproof salmon-red plaster with visible fine
    brick-dust aggregate specks, subtle plaster trowel strokes, and faint damp mottling.
    """
    src_img = Image.open(find_artifact("tex_bath_opus_signinum"))
    arr = quilt_seamless(src_img, (size, size), overlap=96, wrap_x=True, wrap_y=True)

    # Faint organic damp plaster mottling (zero synthetic sine bands)
    mottle = periodic_fbm(size, size, (3, 6, 12), (0.52, 0.30, 0.18), seed=73)
    arr = np.clip(arr * (0.91 + 0.16 * mottle[:, :, None]), 0.0, 1.0)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.44,
        ao_strength=0.20,
        ao_radius=4.0,
        ao_tint=(0.82, 0.64, 0.56),
        saturation=1.10,
        contrast=1.06,
        wrap_x=True,
        wrap_y=True,
    )

    luma = rgb_to_luma(arr)
    # Brick-dust aggregate chips stand out in fine high-pass luminance & red chroma
    red_specks = np.clip((arr[:, :, 0] - arr[:, :, 2] - 0.18) * 2.5, 0.0, 1.0)
    trowel = periodic_fbm(size, size, (4, 12, 24), (0.55, 0.30, 0.15), seed=79)
    height = np.clip(luma * 0.65 + trowel * 0.20 - crevice * 0.18 + red_specks * 0.10, 0.0, 1.0)

    # Matte lime-terracotta plaster with burnished trowel variation & rougher grit specks
    rough = np.clip(
        0.72 + red_specks * 0.16 + crevice * 0.14 - (mottle - 0.5) * 0.18,
        0.48,
        0.95,
    )
    save_pbr_trio(
        "bath_opus_signinum",
        arr,
        height,
        rough,
        normal_strength=3.2,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.60, 0.28, 0.12),
        sigmas=(0.35, 1.3, 3.6),
    )


def build_bath_sinter_stone(size: int = 1024):
    """
    Rich iron-oxide burnt-orange & ochre mineral crust over damp Roman Bath stone masonry
    with wet glossy roughness variation. Horizontally seamless; vertical gradient aligned to
    Sacred Spring waterline (v=0 / bottom = wet encrusted orange sinter, v=1 / top = damp ashlar).
    """
    arr = load_resized_rgb("tex_bath_sinter_stone", (size, size))
    # Horizontal-only equalization & micro-stitch to preserve vertical waterline transition!
    arr = equalize_tile_illumination(arr, sigma=105.0, wrap_x=True, wrap_y=False, strength=0.92)
    arr = micro_stitch_seam(arr, band=12, wrap_x=True, wrap_y=False)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.45,
        ao_strength=0.28,
        ao_radius=5.5,
        ao_tint=(0.68, 0.42, 0.24),
        saturation=1.12,
        contrast=1.06,
        wrap_x=True,
        wrap_y=False,
    )

    # Detect rich iron-oxide orange/ochre sinter crust (high R-B chroma) & waterline height
    y_grad = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None]  # 0=top, 1=waterline bottom
    rust_chroma = np.clip((arr[:, :, 0] - arr[:, :, 2] - 0.12) * 2.6, 0.0, 1.0)
    sinter_mask = np.clip(rust_chroma * 0.72 + smoothstep(0.32, 0.88, y_grad) * 0.52, 0.0, 1.0)

    luma = rgb_to_luma(arr)
    # Sinter nodules add crisp crusty surface height on top of Roman masonry blocks
    nodule_hi = np.clip(luma - sep_gaussian_blur(luma, 3.0, wrap_x=True, wrap_y=False), -0.3, 0.3)
    height = np.clip(
        luma * 0.68 + sinter_mask * 0.12 + nodule_hi * 0.45 - crevice * 0.28 + 0.14,
        0.0,
        1.0,
    )

    # Wet glossy mineral crust near waterline vs drier matte ashlar above
    wet_drip = periodic_fbm(size, size, (6, 12, 24), (0.50, 0.30, 0.20), seed=89)
    rough = np.clip(
        0.74 - sinter_mask * 0.46 - smoothstep(0.55, 0.95, y_grad) * 0.16 + crevice * 0.16 + (wet_drip - 0.5) * 0.14,
        0.14,
        0.92,
    )
    save_pbr_trio(
        "bath_sinter_stone",
        arr,
        height,
        rough,
        normal_strength=5.0,
        wrap_x=True,
        wrap_y=False,
        scale_weights=(0.48, 0.34, 0.18),
        sigmas=(0.40, 1.5, 4.0),
    )


def build_bath_terracotta_roof(size: int = 1024):
    """
    Crisp overlapping Roman tegulae & imbrices curved terracotta tiles with dark
    shadow grooves, mossy weathering variation, and deep normal relief.
    """
    arr = load_resized_rgb("tex_bath_terracotta_roof", (size, size))
    arr = equalize_tile_illumination(arr, sigma=115.0, wrap_x=True, wrap_y=True, strength=0.88)
    arr = micro_stitch_seam(arr, band=10, wrap_x=True, wrap_y=True)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.42,
        ao_strength=0.32,
        ao_radius=6.0,
        ao_tint=(0.64, 0.52, 0.42),
        saturation=1.08,
        contrast=1.06,
        wrap_x=True,
        wrap_y=True,
    )

    luma = rgb_to_luma(arr)
    # Moss/lichen spots have elevated G relative to R compared to red terracotta
    moss = smoothstep(0.0, 0.16, (arr[:, :, 1] - arr[:, :, 0] * 0.72))
    # Deepen shadow grooves under overlapping tegulae lips and along imbrices edges
    overlap_groove = smoothstep(0.22, 0.68, crevice + np.clip((0.35 - luma) * 2.5, 0.0, 1.0))
    height = np.clip(luma * 0.74 - overlap_groove * 0.34 + 0.18, 0.0, 1.0)

    rough = np.clip(
        0.74 + moss * 0.18 + overlap_groove * 0.16 - (luma - 0.45) * 0.22,
        0.52,
        0.96,
    )
    save_pbr_trio(
        "bath_terracotta_roof",
        arr,
        height,
        rough,
        normal_strength=5.4,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.36, 0.38, 0.26),
        sigmas=(0.45, 2.0, 5.2),
    )


def build_bath_gorgon_pediment(size: tuple[int, int] = (1024, 576)):
    """
    Temple of Sulis Minerva carved Gorgon pediment: enhanced sculptural contrast,
    crisp carved relief normal map & deep crevice darkening so it pops dramatically in 3D.
    """
    arr = load_resized_rgb("tex_bath_gorgon_pediment", size)
    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.56,
        ao_strength=0.36,
        ao_radius=5.5,
        ao_tint=(0.72, 0.64, 0.50),
        saturation=1.08,
        contrast=1.10,
        wrap_x=False,
        wrap_y=False,
    )

    luma = rgb_to_luma(arr)
    # Combine crisp fine chisel relief with broader sculptural volume
    vol = sep_gaussian_blur(luma, 3.0, wrap_x=False, wrap_y=False)
    height = np.clip(luma * 0.56 + vol * 0.30 - crevice * 0.26 + 0.16, 0.0, 1.0)
    rough = np.clip(0.68 + crevice * 0.24 - (luma - 0.5) * 0.24, 0.44, 0.95)

    save_pbr_trio(
        "bath_gorgon_pediment",
        arr,
        height,
        rough,
        normal_strength=5.8,
        wrap_x=False,
        wrap_y=False,
        scale_weights=(0.42, 0.36, 0.22),
        sigmas=(0.40, 1.6, 4.4),
    )


def build_bath_hippocamp_mosaic(size: int = 1024):
    """
    Roman Bath hippocamp & dolphin tessellated mosaic: crisp individual tesserae clarity,
    deepened grout crevices, sharp tesserae relief normal map & wet polished stone contrast.
    """
    arr = load_resized_rgb("tex_bath_hippocamp_mosaic", (size, size))
    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.52,
        ao_strength=0.32,
        ao_radius=3.5,
        ao_tint=(0.74, 0.70, 0.64),
        saturation=1.12,
        contrast=1.08,
        wrap_x=False,
        wrap_y=False,
    )

    luma = rgb_to_luma(arr)
    # Grout lines are narrow local dark crevices around each tessera
    grout = smoothstep(0.18, 0.65, crevice)
    height = np.clip(0.72 - grout * 0.54 + (luma - sep_gaussian_blur(luma, 4.0, False, False)) * 0.35, 0.0, 1.0)

    # Wet polished limestone/terracotta tesserae vs rough matte mortar grout
    wet_var = periodic_fbm(size, size, (4, 8), (0.6, 0.4), seed=97)
    rough = np.clip(
        0.34 + grout * 0.52 + (wet_var - 0.5) * 0.14,
        0.20,
        0.94,
    )
    save_pbr_trio(
        "bath_hippocamp_mosaic",
        arr,
        height,
        rough,
        normal_strength=4.2,
        wrap_x=False,
        wrap_y=False,
        scale_weights=(0.64, 0.28, 0.08),
        sigmas=(0.35, 1.1, 2.8),
    )


# ---------------------------------------------------------------------------
# 2. NEW Somerset Valley Terrain PBR Sets (1024x1024, seamlessly tileable)
# ---------------------------------------------------------------------------

def build_terrain_grass(size: int = 1024):
    """
    Lush Romano-British Somerset meadow grass with multi-tone emerald/olive blades,
    clover & wildflower micro-specks, soil depth, and organic normal bump.
    """
    src_img = Image.open(find_artifact("tex_terrain_grass_v2"))
    arr = quilt_seamless(src_img, (size, size), overlap=104, wrap_x=True, wrap_y=True)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.44,
        ao_strength=0.22,
        ao_radius=4.5,
        ao_tint=(0.62, 0.68, 0.50),
        saturation=1.08,
        contrast=1.05,
        wrap_x=True,
        wrap_y=True,
    )

    luma = rgb_to_luma(arr)
    # Greenness distinguishes raised blades/clover from deeper dark soil thatch
    green_sig = np.clip((arr[:, :, 1] - np.maximum(arr[:, :, 0] * 0.85, arr[:, :, 2])) * 3.8, 0.0, 1.0)
    macro_tuft = periodic_fbm(size, size, (4, 8, 16), (0.50, 0.30, 0.20), seed=131)
    height = np.clip(luma * 0.55 + green_sig * 0.25 + macro_tuft * 0.18 - crevice * 0.22 + 0.12, 0.0, 1.0)

    # Sunlit waxy grass blades slightly smoother than deep shadowed loam/thatch
    rough = np.clip(
        0.84 - green_sig * 0.22 - (luma - 0.32) * 0.18 + crevice * 0.14,
        0.54,
        0.96,
    )
    save_pbr_trio(
        "terrain_grass",
        arr,
        height,
        rough,
        normal_strength=4.2,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.62, 0.26, 0.12),
        sigmas=(0.35, 1.3, 4.0),
    )


def build_terrain_riverbank(size: int = 1024):
    """
    Damp Somerset River Avon embankment earth, mossy cobbles, dark alluvial silt,
    and grassy edge pebbles with realistic wet specular variation.
    """
    src_img = Image.open(find_artifact("tex_terrain_riverbank"))
    arr = quilt_seamless(src_img, (size, size), overlap=96, wrap_x=True, wrap_y=True)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.44,
        ao_strength=0.28,
        ao_radius=5.5,
        ao_tint=(0.64, 0.60, 0.52),
        saturation=1.06,
        contrast=1.06,
        wrap_x=True,
        wrap_y=True,
    )

    luma = rgb_to_luma(arr)
    # Detect pebbles/cobbles (brighter grey-neutral stones) vs moss/grass (green) vs wet silt
    chroma = arr.max(axis=2) - arr.min(axis=2)
    pebble = smoothstep(0.28, 0.54, luma) * smoothstep(0.20, 0.06, chroma)
    moss_grass = smoothstep(0.015, 0.09, arr[:, :, 1] - arr[:, :, 0] * 0.92)
    wet_mud_noise = periodic_fbm(size, size, (3, 6, 12), (0.50, 0.30, 0.20), seed=149)
    wet_silt = smoothstep(0.32, 0.66, wet_mud_noise) * (1.0 - moss_grass)

    height = np.clip(
        luma * 0.62 + pebble * 0.28 - crevice * 0.26 + 0.14,
        0.0,
        1.0,
    )
    # Wet river silt & wet cobbles have glossy sheen; moss & grass tufts stay rough
    rough = np.clip(
        0.64 - wet_silt * 0.36 - pebble * 0.14 + moss_grass * 0.30 + crevice * 0.16,
        0.18,
        0.95,
    )
    save_pbr_trio(
        "terrain_riverbank",
        arr,
        height,
        rough,
        normal_strength=4.8,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.44, 0.34, 0.22),
        sigmas=(0.45, 1.8, 4.8),
    )


def build_terrain_cobble(size: int = 1024):
    """
    Authentic Roman Fosse Way fitted limestone paving stones / polygonal cobbles
    with sandy mortar joints and wheel-rut wear.
    """
    arr = load_resized_rgb("tex_terrain_cobble", (size, size))
    arr = equalize_tile_illumination(arr, sigma=110.0, wrap_x=True, wrap_y=True, strength=0.90)
    arr = micro_stitch_seam(arr, band=12, wrap_x=True, wrap_y=True)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.42,
        ao_strength=0.34,
        ao_radius=6.5,
        ao_tint=(0.70, 0.66, 0.58),
        saturation=1.06,
        contrast=1.07,
        wrap_x=True,
        wrap_y=True,
    )

    luma = rgb_to_luma(arr)
    joint = smoothstep(0.20, 0.62, crevice + np.clip((0.40 - luma) * 2.4, 0.0, 1.0))
    joint_bevel = sep_gaussian_blur(joint, 3.0, wrap_x=True, wrap_y=True)

    # Subtle traffic wear polish across cobble crowns
    wear = periodic_fbm(size, size, (3, 6, 12), (0.55, 0.30, 0.15), seed=163)
    height = np.clip(luma * 0.62 - joint_bevel * 0.38 - joint * 0.20 + 0.28, 0.0, 1.0)
    rough = np.clip(
        0.54 + joint * 0.38 - (1.0 - joint) * smoothstep(0.45, 0.78, luma) * 0.14 + (wear - 0.5) * 0.14,
        0.34,
        0.95,
    )
    save_pbr_trio(
        "terrain_cobble",
        arr,
        height,
        rough,
        normal_strength=5.2,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.40, 0.36, 0.24),
        sigmas=(0.45, 2.0, 5.0),
    )


# ---------------------------------------------------------------------------
# 3. NEW Realistic Tree Bark PBR Sets (512x512, seamlessly tileable)
# ---------------------------------------------------------------------------

def build_bark_set(
    prefix: str,
    out_name: str,
    size: int = 512,
    normal_strength: float = 5.0,
    rough_base: float = 0.84,
    saturation: float = 1.08,
):
    # Process at full 1024x1024 first for crisp detail & exact seamlessness, then supersample down
    arr = load_resized_rgb(prefix, (1024, 1024))
    arr = equalize_tile_illumination(arr, sigma=110.0, wrap_x=True, wrap_y=True, strength=0.92)
    arr = micro_stitch_seam(arr, band=12, wrap_x=True, wrap_y=True)

    arr, crevice = enhance_clarity_and_crevice_ao(
        arr,
        clarity=0.46,
        ao_strength=0.34,
        ao_radius=6.0,
        ao_tint=(0.68, 0.66, 0.60),
        saturation=saturation,
        contrast=1.08,
        wrap_x=True,
        wrap_y=True,
    )

    # Downsample cleanly to 512x512
    albedo_img = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGB").resize(
        (size, size), Image.Resampling.LANCZOS
    )
    arr512 = np.asarray(albedo_img, dtype=np.float32) / 255.0
    crev512 = np.asarray(
        Image.fromarray(np.clip(crevice * 255.0, 0, 255).astype(np.uint8), mode="L").resize(
            (size, size), Image.Resampling.LANCZOS
        ),
        dtype=np.float32,
    ) / 255.0

    luma = rgb_to_luma(arr512)
    height = np.clip(luma * 0.72 - crev512 * 0.34 + 0.18, 0.0, 1.0)
    # Pale sage lichen flecks on oak bark slightly rougher & dusty matte
    lichen = smoothstep(0.015, 0.08, arr512[:, :, 1] - arr512[:, :, 0] * 0.96)
    rough = np.clip(
        rough_base + crev512 * 0.14 + lichen * 0.08 - (luma - 0.38) * 0.18,
        0.64,
        0.96,
    )
    save_pbr_trio(
        out_name,
        arr512,
        height,
        rough,
        normal_strength=normal_strength,
        wrap_x=True,
        wrap_y=True,
        scale_weights=(0.45, 0.35, 0.20),
        sigmas=(0.40, 1.5, 3.8),
    )


# ---------------------------------------------------------------------------
# 4. NEW High-Resolution Alpha-Cutout Foliage Branch Cards (512x512 RGBA PNG)
# ---------------------------------------------------------------------------

def _dilate_rgb_bleed(rgb: np.ndarray, valid_mask: np.ndarray, iterations: int = 28) -> np.ndarray:
    """
    Propagates interior opaque leaf/twig RGB outward into semi-transparent edge pixels
    and transparent background (AAA mipmap color-bleed / white-halo elimination).
    """
    cur = rgb.astype(np.float32, copy=True)
    valid = valid_mask.astype(np.float32, copy=True)
    # Zero invalid RGB so they contribute nothing until filled
    cur *= valid[:, :, None]

    # 8-neighbor offsets (cardinals weight 1.0, diagonals weight 0.707)
    offsets = [
        (-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
        (-1, -1, 0.707), (-1, 1, 0.707), (1, -1, 0.707), (1, 1, 0.707),
    ]
    for _ in range(iterations):
        need = valid < 0.5
        if not np.any(need):
            break
        acc_rgb = np.zeros_like(cur)
        acc_w = np.zeros_like(valid)
        p_rgb = np.pad(cur, ((1, 1), (1, 1), (0, 0)), mode="edge")
        p_val = np.pad(valid, ((1, 1), (1, 1)), mode="edge")
        h, w = valid.shape
        for dy, dx, wt in offsets:
            y0, y1 = 1 + dy, 1 + dy + h
            x0, x1 = 1 + dx, 1 + dx + w
            wv = p_val[y0:y1, x0:x1] * wt
            acc_rgb += p_rgb[y0:y1, x0:x1] * wv[:, :, None]
            acc_w += wv
        fillable = need & (acc_w > 1e-5)
        if not np.any(fillable):
            break
        cur[fillable] = acc_rgb[fillable] / acc_w[fillable, None]
        valid[fillable] = 1.0

    # Fallback for any remaining far-away transparent pixels: fill with mean valid color
    if np.any(valid < 0.5):
        mean_col = cur[valid > 0.5].mean(axis=0)
        cur[valid < 0.5] = mean_col
    return np.clip(cur, 0.0, 1.0)


def build_foliage_card(
    prefix: str,
    out_filename: str,
    size: int = 512,
    chroma_lo: float = 0.032,
    chroma_hi: float = 0.130,
    dark_lo: float = 0.22,
    dark_hi: float = 0.44,
    anchor_bottom: bool = False,
    anchor_top: bool = False,
    saturation: float = 1.12,
    clarity: float = 0.36,
):
    """
    Extracts a razor-sharp 512x512 RGBA botanical foliage card from a 1024x1024
    studio specimen on pure solid white (#FFFFFF):
      - Chroma + neutral-darkness dual cue cleanly removes white & subtle studio shadows
      - Unmixes anti-aliased white fringes + 28px RGB mip-bleed eliminates halos at all mip levels
      - 2x supersampled Lanczos downscale preserves crisp lobed leaves, needles & reed tips
    """
    src_path = find_artifact(prefix)
    arr = np.asarray(Image.open(src_path).convert("RGB").resize((1024, 1024), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    mn = np.minimum(np.minimum(r, g), b)
    # Botanical chroma: green leaves, olive-silver fronds, golden-tan reeds, and brown twigs
    # all have R and/or G noticeably above B, whereas white & neutral studio shadows have R≈G≈B!
    bot_chroma = np.maximum(np.maximum(g - b, r - b), 0.5 * (r + g) - b)

    a_chroma = smoothstep(chroma_lo, chroma_hi, bot_chroma)
    a_dark = smoothstep(dark_lo, dark_hi, 1.0 - mn)
    alpha = np.maximum(a_chroma, a_dark)

    # Suppress isolated 1px JPEG compression dust in background via subtle min-neighborhood check
    a_u8 = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    a_opened = np.asarray(
        Image.fromarray(a_u8, mode="L").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3)),
        dtype=np.float32,
    ) / 255.0
    # Only discard tiny dust where opened mask is completely zero and raw alpha is weak
    alpha = np.where((a_opened < 0.03) & (alpha < 0.35), 0.0, alpha)

    # Clean RGB decontamination & mipmap color-bleed from solid interior leaf/twig pixels
    core_mask = alpha > 0.88
    bleed_rgb = _dilate_rgb_bleed(arr, core_mask, iterations=32)

    # Unmix residual white from semi-transparent edge pixels and blend toward clean interior leaf RGB
    a_eff = np.clip(alpha, 0.25, 1.0)
    unmixed = np.clip((arr - (1.0 - alpha[:, :, None])) / a_eff[:, :, None], 0.0, 1.0)
    # Smoothly transition: pure original RGB inside leaves (alpha > 0.96),
    # unmixed + dilated bleed at boundary, pure bleed RGB in transparent exterior!
    edge_t = smoothstep(0.15, 0.96, alpha)[:, :, None]
    core_t = smoothstep(0.86, 0.98, alpha)[:, :, None]
    edge_clean = bleed_rgb * (1.0 - edge_t * 0.55) + unmixed * (edge_t * 0.55)
    clean_rgb = edge_clean * (1.0 - core_t) + arr * core_t

    # Crisp leaf-vein micro-clarity & rich natural daylight botanical saturation
    luma = rgb_to_luma(clean_rgb)
    l_blur = sep_gaussian_blur(luma, 1.4, wrap_x=False, wrap_y=False)
    gain = np.clip(1.0 + clarity * (luma - l_blur) / (luma + 0.14), 0.78, 1.28)
    clean_rgb = np.clip(clean_rgb * gain[:, :, None], 0.0, 1.0)
    l2 = rgb_to_luma(clean_rgb)[:, :, None]
    clean_rgb = np.clip(l2 + (clean_rgb - l2) * saturation, 0.0, 1.0)

    # 2x supersampled Lanczos downscale to target 512x512
    rgb_512 = np.asarray(
        Image.fromarray(np.clip(clean_rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB").resize(
            (size, size), Image.Resampling.LANCZOS
        ),
        dtype=np.float32,
    ) / 255.0
    alpha_512 = np.asarray(
        Image.fromarray(np.clip(alpha * 255.0, 0, 255).astype(np.uint8), mode="L").resize(
            (size, size), Image.Resampling.LANCZOS
        ),
        dtype=np.float32,
    ) / 255.0

    # Tighten alpha ramp slightly for razor-sharp alphaTest / alpha-blend leaf silhouettes
    alpha_512 = smoothstep(0.06, 0.92, alpha_512)

    # Edge safety collars prevent WebGL ClampToEdge streaks while respecting bottom/top anchors
    border = 4
    ramp = np.linspace(0.0, 1.0, border, dtype=np.float32)
    alpha_512[:, :border] *= ramp[None, :]
    alpha_512[:, -border:] *= ramp[None, ::-1]
    if not anchor_top:
        alpha_512[:border, :] *= ramp[:, None]
    if not anchor_bottom:
        alpha_512[-border:, :] *= ramp[::-1, None]
    else:
        # For river reeds anchored cleanly at v=0 (bottom edge y=H-1), ensure reed stalks
        # extend solidly right through the bottom 3 rows with zero gap!
        alpha_512[-2:, :] = np.maximum(alpha_512[-2:, :], alpha_512[-3:-2, :])

    # Final safety clamp: zero out sub-threshold stray alpha while keeping bled RGB intact
    alpha_512 = np.where(alpha_512 < 0.02, 0.0, alpha_512)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(rgb_512 * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha_512 * 255.0, 0, 255).astype(np.uint8)

    out_path = os.path.join(OUT_DIR, out_filename)
    Image.fromarray(rgba, mode="RGBA").save(out_path, optimize=True)
    cov = float((alpha_512 > 0.5).mean() * 100.0)
    print(f"[OK] Built RGBA card: {out_filename:26s} ({size}x{size}) coverage={cov:4.1f}%")


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def main():
    print("=== 1. Building Upgraded Aquae Sulis Architectural PBR Sets ===")
    build_bath_limestone(1024)
    build_bath_weathered_stone(1024)
    build_bath_flagstone(1024)
    build_bath_lead(1024)
    build_bath_opus_signinum(1024)
    build_bath_sinter_stone(1024)
    build_bath_terracotta_roof(1024)
    build_bath_gorgon_pediment((1024, 576))
    build_bath_hippocamp_mosaic(1024)

    print("\n=== 2. Building Somerset Valley Terrain PBR Sets ===")
    build_terrain_grass(1024)
    build_terrain_riverbank(1024)
    build_terrain_cobble(1024)

    print("\n=== 3. Building Realistic Tree Bark PBR Sets ===")
    build_bark_set("tex_foliage_bark_oak", "foliage_bark_oak", size=512, normal_strength=5.2, rough_base=0.84, saturation=1.10)
    build_bark_set("tex_foliage_bark_cypress", "foliage_bark_cypress", size=512, normal_strength=4.6, rough_base=0.82, saturation=1.10)

    print("\n=== 4. Building High-Resolution RGBA Foliage Branch Cards ===")
    build_foliage_card(
        "tex_foliage_oak_leaves",
        "foliage_oak_leaves.png",
        size=512,
        chroma_lo=0.032,
        chroma_hi=0.125,
        dark_lo=0.22,
        dark_hi=0.44,
        anchor_bottom=False,
        anchor_top=False,
        saturation=1.12,
        clarity=0.38,
    )
    build_foliage_card(
        "tex_foliage_cypress_leaves",
        "foliage_cypress_leaves.png",
        size=512,
        chroma_lo=0.042,
        chroma_hi=0.140,
        dark_lo=0.30,  # cleanly rejects soft studio drop shadow while preserving dark twigs
        dark_hi=0.52,
        anchor_bottom=False,
        anchor_top=False,
        saturation=1.14,
        clarity=0.40,
    )
    build_foliage_card(
        "tex_foliage_willow_leaves",
        "foliage_willow_leaves.png",
        size=512,
        chroma_lo=0.028,
        chroma_hi=0.115,
        dark_lo=0.22,
        dark_hi=0.44,
        anchor_bottom=False,
        anchor_top=True,
        saturation=1.10,
        clarity=0.36,
    )
    build_foliage_card(
        "tex_foliage_river_reeds",
        "foliage_river_reeds.png",
        size=512,
        chroma_lo=0.030,
        chroma_hi=0.120,
        dark_lo=0.22,
        dark_hi=0.44,
        anchor_bottom=True,  # anchored cleanly at v=0 (bottom edge)
        anchor_top=False,
        saturation=1.10,
        clarity=0.38,
    )

    print("\nALL 18 AQUAE SULIS PBR & FOLIAGE ATLAS SETS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
