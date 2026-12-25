"""Craft polish_bodyguard_ug0.texture (2048x1024) from bohemian_bodyguard_ug0.texture
with sub-pixel precision using canonical clean shield silhouettes from austrian_bodyguard_ug0.texture
and our transparent Polish-Lithuanian RGBA heraldry library.

Heraldry layout (1345 Kingdom of Poland — Royal Bodyguard UG0):
- Tabard 1 (crimson):       Piast Royal Eagle (01_piast_eagle_royal.png)
- Tabard 2 (azure blue):    Lithuanian Golden Vytis Knight (12_vytis_gold_knight.png)
- Shield 1 (crimson):       Piast Royal Eagle (01_piast_eagle_royal.png)
- Shield 2 (crimson):       House Gryf Griffin (21_gryf_griffin.png, weathered)
- Shield 3 (azure blue):    House Jastrzebiec (13_jastrzebiec.png)
- Shield 4 (crimson):       House Lodzia (14_lodzia_boat.png, optically centered on tower/hull)
- Shield 5 (Lithuanian blue): Lithuanian Vytis (04_vytis_white.png, optically centered on rider/horse)
- Red 3-tail banner:        Crimson + Piast Royal Eagle (centered on axis x=1470)
- Triangular lance pennon:  100% Crimson (zero yellow bleed) + Piast Royal Eagle (axis x=1577)
- Blue 3-tail lance pennon: 100% clean blue (zero red/Moravian bleed) + Lithuanian Vytis Knight
- Small two-tone flag:      Crisp ivory-white & crimson
"""
from __future__ import annotations

import re
import struct
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TS = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0\data\unit_models")
LIB = Path(r"D:\Games\tsardoms-1345-campaign-expansion-north\assets\heraldry\poland")
SRC_TEX = TS / r"_Units\bohemia\textures\bohemian_bodyguard_ug0.texture"
REF_AUS = TS / r"_Units\austria\textures\austrian_bodyguard_ug0.texture"
REF_BAV = TS / r"_Units\bavaria\textures\bavarian_bodyguard_ug0.texture"
OUT_TEX = TS / r"_Units\poland\textures\polish_bodyguard_ug0.texture"
MDB = TS / "battle_models.modeldb"
SCRATCH = Path(r"C:\Users\nachi\.gemini\antigravity\brain\1f047494-9e68-4d53-a5bc-054033aba1ed\scratch")

BG_RGB = np.array([90.0, 84.0, 71.0], dtype=np.float32)

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import extract_poland_heraldry_library as hlib


def save_mtw2_texture_bgra8(img: Image.Image, out_path: Path) -> None:
    """Save RGBA image as MTW2 .texture (48-byte header + uncompressed BGRA8 DDS with mipmaps)."""
    im = img.convert("RGBA")
    w, h = im.size
    mips: list[bytes] = []
    cur = im
    cw, ch = w, h
    while True:
        arr = np.array(cur, dtype=np.uint8)
        bgra = arr[:, :, [2, 1, 0, 3]].tobytes()
        mips.append(bgra)
        if cw == 1 and ch == 1:
            break
        cw = max(1, cw // 2)
        ch = max(1, ch // 2)
        cur = cur.resize((cw, ch), Image.LANCZOS)

    mip_count = len(mips)
    dds_flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x8
    pitch = w * 4
    pf = struct.pack("<8I", 32, 0x41, 0, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    caps1 = 0x1000 | 0x400000 | 0x8
    dds_hdr = (
        b"DDS "
        + struct.pack("<7I", 124, dds_flags, h, w, pitch, 0, mip_count)
        + b"\x00" * 44
        + pf
        + struct.pack("<5I", caps1, 0, 0, 0, 0)
    )
    # Copy 48-byte MTW2 wrapper header verbatim (bytes 12..15 carry the 'dds\0' format tag!)
    src_hdr = SRC_TEX.read_bytes()[:48]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(src_hdr + dds_hdr + b"".join(mips))


def load_emblem(name: str, weather: bool = False) -> Image.Image:
    im = Image.open(LIB / name).convert("RGBA")
    if weather:
        # Transform crisp vector heraldry into authentically aged, hand-painted medieval heraldry
        # matching the patina, brushwork, grime, and paint-chipping of Piast & Vytis shields.
        arr = np.array(im, dtype=np.float32)
        h, w = arr.shape[:2]
        alpha = arr[:, :, 3]
        fg = alpha > 40
        rng = np.random.default_rng(1345)

        # 1. Base palette aging: pure white -> antique bone/silver; neon yellow -> aged ochre gold;
        #    bright red -> muted medieval crimson; pure black -> weathered charcoal ink
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        white_mask = fg & (r > 195) & (g > 195) & (b > 195)
        yel_mask = fg & (r > 180) & (g > 155) & (b < 95)
        red_mask = fg & (r > 130) & (g < 80) & (b < 80)
        blk_mask = fg & (r < 70) & (g < 70) & (b < 70)

        arr[white_mask, 0] = r[white_mask] * 0.74
        arr[white_mask, 1] = g[white_mask] * 0.72
        arr[white_mask, 2] = b[white_mask] * 0.68

        arr[yel_mask, 0] = r[yel_mask] * 0.76
        arr[yel_mask, 1] = g[yel_mask] * 0.62
        arr[yel_mask, 2] = b[yel_mask] * 0.45 + 16.0

        arr[red_mask, 0] = r[red_mask] * 0.68
        arr[red_mask, 1] = g[red_mask] * 0.55 + 8.0
        arr[red_mask, 2] = b[red_mask] * 0.55 + 6.0

        arr[blk_mask, 0] = r[blk_mask] * 0.45 + 34.0
        arr[blk_mask, 1] = g[blk_mask] * 0.45 + 30.0
        arr[blk_mask, 2] = b[blk_mask] * 0.45 + 27.0

        # 2. Painterly inner shading / ambient occlusion near black ink lines & silhouette edges
        #    (gives hand-painted volume to feathers, torso, and limbs instead of flat fills!)
        dark_lines = ((blk_mask | (~fg)).astype(np.uint8) * 255)
        ao_blur = np.array(
            Image.fromarray(dark_lines, "L").filter(ImageFilter.GaussianBlur(3.2)),
            dtype=np.float32,
        ) / 255.0
        # Darken white/yellow interior slightly right beside ink strokes
        ao_shade = 1.0 - 0.24 * np.clip(ao_blur * 1.4, 0.0, 1.0)
        interior = white_mask | yel_mask
        for c in range(3):
            arr[interior, c] *= ao_shade[interior]

        # 3. Multi-scale oil-paint grime & parchment mottling (warm sepia/umber stains)
        coarse = rng.normal(0.0, 1.0, (max(4, h // 14), max(4, w // 14)))
        coarse = np.array(
            Image.fromarray(np.clip(coarse * 42 + 128, 0, 255).astype(np.uint8), "L")
            .resize((w, h), Image.BICUBIC)
            .filter(ImageFilter.GaussianBlur(3.0)),
            dtype=np.float32,
        ) / 128.0  # ~0.72..1.25
        fine = rng.normal(0.0, 1.0, (max(8, h // 3), max(8, w // 3)))
        fine = np.array(
            Image.fromarray(np.clip(fine * 26 + 128, 0, 255).astype(np.uint8), "L")
            .resize((w, h), Image.BILINEAR),
            dtype=np.float32,
        ) / 128.0
        mottle = np.clip(0.65 * coarse + 0.35 * fine, 0.72, 1.14)
        # Warm umber shift where mottle is darker (aged varnish & dirt)
        dirt = np.clip(1.0 - mottle, 0.0, 0.32)
        arr[fg, 0] = arr[fg, 0] * mottle[fg] * (1.0 - 0.10 * dirt[fg]) + 58.0 * dirt[fg] * 0.45
        arr[fg, 1] = arr[fg, 1] * mottle[fg] * (1.0 - 0.22 * dirt[fg]) + 44.0 * dirt[fg] * 0.45
        arr[fg, 2] = arr[fg, 2] * mottle[fg] * (1.0 - 0.36 * dirt[fg]) + 30.0 * dirt[fg] * 0.45

        # 4. Flaking / chipped paint & fine battle-scratches letting the shield crimson show through
        chip_noise = rng.normal(0.0, 1.0, (max(8, h // 4), max(8, w // 4)))
        chip_map = np.array(
            Image.fromarray(np.clip(chip_noise * 55 + 128, 0, 255).astype(np.uint8), "L")
            .resize((w, h), Image.BILINEAR)
            .filter(ImageFilter.GaussianBlur(0.8)),
            dtype=np.float32,
        )
        # Subtle worn-through patches (reduce alpha partially on ~9% of painted spots)
        worn = fg & (chip_map < 66.0)
        arr[worn, 3] *= np.clip((chip_map[worn] - 32.0) / 36.0, 0.22, 0.92)

        # Diagonal micro-scratches across feathers/body (authentic sword/lance nicks)
        sc = Image.new("L", (w, h), 0)
        sd = ImageDraw.Draw(sc)
        for _ in range(18):
            sx = int(rng.integers(int(w * 0.12), int(w * 0.88)))
            sy = int(rng.integers(int(h * 0.10), int(h * 0.90)))
            length = int(rng.integers(14, 46))
            ang = float(rng.uniform(-0.8, 0.8))
            ex = int(sx + length * np.cos(ang))
            ey = int(sy + length * np.sin(ang))
            sd.line((sx, sy, ex, ey), fill=int(rng.integers(90, 175)), width=int(rng.integers(1, 3)))
        sc_arr = np.array(sc.filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32) / 255.0
        arr[fg, 3] *= (1.0 - 0.65 * sc_arr[fg])

        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    return im


def optical_center_offset(emblem: Image.Image, mode: str = "com") -> tuple[float, float]:
    """Return normalized offset (dx_frac, dy_frac) of optical center relative to bbox center."""
    arr = np.array(emblem, dtype=np.uint8)
    h, w = arr.shape[:2]
    m = arr[:, :, 3] > 128
    if mode == "lodzia":
        # Center strictly on the central tower + boat hull (average of tower & hull centerlines)
        t_xs = np.where(m[: int(h * 0.38), :])[1]
        h_xs = np.where(m[int(h * 0.50) :, :])[1]
        ox = 0.5 * (t_xs.mean() + h_xs.mean())
        oy = np.where(m)[0].mean()
    elif mode == "vytis":
        # Exclude top 22% (protruding sword tip) so horse+rider mass sits dead-center
        body_ys, body_xs = np.where(m[int(h * 0.22) :, :])
        ox = body_xs.mean()
        oy = body_ys.mean() + int(h * 0.22)
    else:
        ys, xs = np.where(m)
        ox = xs.mean()
        oy = ys.mean()
    return (ox - w / 2.0) / w, (oy - h / 2.0) / h


def stamp_with_cloth_shading(
    canvas: Image.Image,
    emblem: Image.Image,
    cx: float,
    cy: float,
    max_w: int,
    max_h: int,
    shade_strength: float = 0.42,
    opt_mode: str = "bbox",
) -> None:
    """Resize emblem to fit (max_w, max_h), align its optical center precisely to (cx, cy),
    and blend subtle underlying fabric/shield luminance."""
    s = min(max_w / emblem.width, max_h / emblem.height)
    nw, nh = max(1, int(round(emblem.width * s))), max(1, int(round(emblem.height * s)))
    er = emblem.resize((nw, nh), Image.LANCZOS)

    dx_px = 0.0
    if opt_mode != "bbox":
        dx_f, _ = optical_center_offset(er, mode=opt_mode)
        dx_px = dx_f * nw

    x0 = int(round(cx - nw / 2.0 - dx_px))
    y0 = int(round(cy - nh / 2.0))

    bg_crop = np.array(canvas.crop((x0, y0, x0 + nw, y0 + nh)), dtype=np.float32)
    fg = np.array(er, dtype=np.float32)

    lum = 0.299 * bg_crop[:, :, 0] + 0.587 * bg_crop[:, :, 1] + 0.114 * bg_crop[:, :, 2]
    med = float(np.median(lum)) if lum.size else 100.0
    rel = np.clip(lum / max(med, 25.0), 0.68, 1.22)
    factor = (1.0 - shade_strength) + shade_strength * rel

    alpha = fg[:, :, 3:4] / 255.0
    shaded_rgb = np.clip(fg[:, :, :3] * factor[:, :, None], 0, 255)
    out_rgb = bg_crop[:, :, :3] * (1.0 - alpha) + shaded_rgb * alpha
    out = np.concatenate([out_rgb, bg_crop[:, :, 3:4]], axis=2).astype(np.uint8)
    canvas.paste(Image.fromarray(out, "RGBA"), (x0, y0))


def clean_tabard_chest(
    base: Image.Image,
    chest_box: tuple[int, int, int, int],
    skirt_box: tuple[int, int, int, int],
    is_red: bool,
) -> None:
    """Clean heraldry from a tabard chest using matched pleated cloth from its own skirt."""
    arr = np.array(base, dtype=np.float32)
    cx0, cy0, cx1, cy1 = chest_box
    sx0, sy0, sx1, sy1 = skirt_box

    chest = arr[cy0:cy1, cx0:cx1].copy()
    skirt = arr[sy0:sy1, sx0:sx1]
    swatch = np.array(
        Image.fromarray(skirt.astype(np.uint8), "RGBA").resize((cx1 - cx0, cy1 - cy0), Image.LANCZOS),
        dtype=np.float32,
    )

    r, g, b = chest[:, :, 0], chest[:, :, 1], chest[:, :, 2]
    # Only treat BG_RGB pixels CONNECTED to the outer edges of chest_box as exterior background!
    # (Never mistake grey/brown emblem pixels in the middle of the chest for exterior background!)
    ch_h, ch_w = r.shape
    bg_cand = np.max(np.abs(chest[:, :, :3] - BG_RGB[None, None, :]), axis=2) < 16
    is_bg_grey = np.zeros((ch_h, ch_w), dtype=bool)
    q = deque()
    for x in range(ch_w):
        if bg_cand[0, x]: is_bg_grey[0, x] = True; q.append((0, x))
        if bg_cand[ch_h - 1, x]: is_bg_grey[ch_h - 1, x] = True; q.append((ch_h - 1, x))
    for y in range(ch_h):
        if bg_cand[y, 0]: is_bg_grey[y, 0] = True; q.append((y, 0))
        if bg_cand[y, ch_w - 1]: is_bg_grey[y, ch_w - 1] = True; q.append((y, ch_w - 1))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < ch_h and 0 <= nx < ch_w and not is_bg_grey[ny, nx] and bg_cand[ny, nx]:
                is_bg_grey[ny, nx] = True
                q.append((ny, nx))

    if is_red:
        is_fabric = (r > g + 22) & (r > b + 22) & (g < 65) & (r > 40)
    else:
        is_fabric = (b > r + 22) & (g > r + 8) & (b > 55)

    emblem_mask = (~is_fabric) & (~is_bg_grey)
    m_img = Image.fromarray((emblem_mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5))
    m_soft = m_img.filter(ImageFilter.GaussianBlur(1.5))
    m = np.array(m_soft, dtype=np.float32) / 255.0
    m[is_bg_grey] = 0.0

    if np.any(is_fabric):
        c_mean = chest[is_fabric, :3].mean(axis=0)
        s_mean = swatch[:, :, :3].mean(axis=(0, 1))
        swatch_matched = np.clip(swatch[:, :, :3] * (c_mean / np.maximum(s_mean, 1.0)), 0, 255)
    else:
        swatch_matched = swatch[:, :, :3]

    chest[:, :, :3] = chest[:, :, :3] * (1.0 - m[:, :, None]) + swatch_matched * m[:, :, None]
    arr[cy0:cy1, cx0:cx1] = chest
    base.paste(Image.fromarray(arr.astype(np.uint8), "RGBA"))


def build_clean_shield_mask(
    aus_arr: np.ndarray,
    bav_arr: np.ndarray,
    box: tuple[int, int, int, int],
    exclude_blue_pennon: bool = False,
) -> tuple[np.ndarray, float, int, int]:
    """Build a razor-smooth, zero-notch shield silhouette strictly from Austria+Bavaria union,
    closing all interior holes and smoothing any 1px micro-jaggies.
    Returns (alpha_float[H,W] in [0..1], exact_cx_local, top_y_local, bot_y_local)."""
    x0, y0, x1, y1 = box
    h, w = y1 - y0, x1 - x0
    a = aus_arr[y0:y1, x0:x1]
    b = bav_arr[y0:y1, x0:x1]

    fg = (np.max(np.abs(a - BG_RGB), axis=2) > 14) | (np.max(np.abs(b - BG_RGB), axis=2) > 14)
    if exclude_blue_pennon:
        # Blue pennon starts strictly at global x=1402, y=651; keep Shield 2 clear of it with zero yellow gap
        lx_cut = max(0, 1402 - x0)
        ly_cut = max(0, 651 - y0)
        fg[ly_cut:, lx_cut:] = False

    # Keep ONLY the largest connected component (drops any stray edge specks from neighbor shields)
    vis = np.zeros((h, w), dtype=bool)
    best_pts: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            if fg[y, x] and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and fg[ny, nx] and not vis[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
                if len(pts) > len(best_pts):
                    best_pts = pts

    clean = np.zeros((h, w), dtype=bool)
    for cy, cx in best_pts:
        clean[cy, cx] = True

    # Fill any interior holes (pixels not reachable from outer boundary of box)
    outside = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if not clean[0, x]: outside[0, x] = True; q.append((0, x))
        if not clean[h - 1, x]: outside[h - 1, x] = True; q.append((h - 1, x))
    for y in range(h):
        if not clean[y, 0]: outside[y, 0] = True; q.append((y, 0))
        if not clean[y, w - 1]: outside[y, w - 1] = True; q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not outside[ny, nx] and not clean[ny, nx]:
                outside[ny, nx] = True
                q.append((ny, nx))
    solid = ~outside

    # Morphological closing (dilate 2px then erode 2px) + smooth row-by-row left/right edge envelope
    # so there are ZERO notches, dents, or jagged teeth anywhere along the perimeter!
    m_im = Image.fromarray((solid.astype(np.uint8) * 255), "L")
    m_im = m_im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    solid = np.array(m_im) > 128

    # Smooth left(y) and right(y) boundary curves with a 9-row moving median + 5-row average
    # to eliminate 1px stair-stepping while keeping exact top straight edge & pointed bottom tip!
    ys_any = np.where(solid.any(axis=1))[0]
    ty, by = int(ys_any.min()), int(ys_any.max())
    lefts = np.zeros(by - ty + 1, dtype=np.float32)
    rights = np.zeros(by - ty + 1, dtype=np.float32)
    for idx, y in enumerate(range(ty, by + 1)):
        xs = np.where(solid[y])[0]
        lefts[idx] = xs.min()
        rights[idx] = xs.max()

    # Smooth edges (leaving top 3 rows crisp & bottom 3 rows crisp)
    sm_l = lefts.copy()
    sm_r = rights.copy()
    n_rows = len(lefts)
    for i in range(2, n_rows - 2):
        lo, hi = max(0, i - 3), min(n_rows, i + 4)
        sm_l[i] = float(np.median(lefts[lo:hi]))
        sm_r[i] = float(np.median(rights[lo:hi]))

    smooth_mask = np.zeros((h, w), dtype=np.uint8)
    for idx, y in enumerate(range(ty, by + 1)):
        lx = int(round(sm_l[idx]))
        rx = int(round(sm_r[idx]))
        if rx >= lx:
            smooth_mask[y, lx : rx + 1] = 255

    # Soft 0.7px anti-aliased edge for clean border blending against BG_RGB
    alpha_soft = np.array(Image.fromarray(smooth_mask, "L").filter(ImageFilter.GaussianBlur(0.65)), dtype=np.float32) / 255.0

    # Measure exact shield visual centerline across rows 15%..70% (where heraldry sits!)
    c_list = []
    for f in (0.15, 0.30, 0.45, 0.60, 0.70):
        idx = int((n_rows - 1) * f)
        c_list.append(0.5 * (sm_l[idx] + sm_r[idx]))
    cx_local = float(np.mean(c_list))
    return alpha_soft, cx_local, ty, by


def paint_clean_shield(
    canvas: Image.Image,
    aus_arr: np.ndarray,
    bav_arr: np.ndarray,
    box: tuple[int, int, int, int],
    field_rgb: tuple[int, int, int],
    emblem: Image.Image,
    wear_src: np.ndarray,
    emblem_scale: float = 0.78,
    emblem_y_frac: float = 0.44,
    opt_mode: str = "com",
    exclude_blue_pennon: bool = False,
) -> tuple[float, float]:
    """Clear the shield box cleanly to BG_RGB, then composite a razor-edged weathered medieval
    heater shield with exact optical centering and interior-only battle wear."""
    x0, y0, x1, y1 = box
    h, w = y1 - y0, x1 - x0

    alpha_soft, cx_loc, ty, by = build_clean_shield_mask(aus_arr, bav_arr, box, exclude_blue_pennon=exclude_blue_pennon)
    sh_h = by - ty + 1
    sh_w = int(np.max((alpha_soft > 0.5).sum(axis=1)))

    # Clear shield box to exact BG_RGB first (preserving blue pennon corner if exclude_blue_pennon!)
    cur = np.array(canvas.crop(box), dtype=np.float32)
    clear_zone = np.ones((h, w), dtype=bool)
    if exclude_blue_pennon:
        lx_cut = max(0, 1402 - x0)
        ly_cut = max(0, 651 - y0)
        clear_zone[ly_cut:, lx_cut:] = False
    cur[clear_zone, :3] = BG_RGB

    # Create painted medieval wood/linen field with subtle vignette + grain + crisp darkened rim
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - cx_loc) / (sh_w * 0.5)
    ny = (yy - (ty + sh_h * 0.42)) / (sh_h * 0.55)
    vig = 1.0 - 0.20 * np.clip(nx * nx + ny * ny, 0.0, 1.35)

    rng = np.random.default_rng(x0 * 37 + y0 * 13)
    grain = 1.0 + rng.normal(0.0, 0.032, size=(h, w))
    grain_im = Image.fromarray(np.clip(grain * 128, 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.2))
    grain = np.array(grain_im, dtype=np.float32) / 128.0

    # Smooth inner border bevel (erode mask by 5px and blur)
    in_u8 = (alpha_soft > 0.5).astype(np.uint8) * 255
    eroded = np.array(
        Image.fromarray(in_u8, "L").filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1.8)),
        dtype=np.float32,
    ) / 255.0
    edge_shade = 0.74 + 0.26 * eroded

    field = np.zeros((h, w, 4), dtype=np.float32)
    for c in range(3):
        field[:, :, c] = np.clip(field_rgb[c] * vig * grain * edge_shade, 0, 255)
    field[:, :, 3] = 255.0

    shield_im = Image.fromarray(field.astype(np.uint8), "RGBA")

    # Stamp emblem aligned strictly to (cx_loc, ty + sh_h * emblem_y_frac)
    cy_loc = ty + sh_h * emblem_y_frac
    stamp_with_cloth_shading(
        shield_im,
        emblem,
        cx=cx_loc,
        cy=cy_loc,
        max_w=int(round(sh_w * emblem_scale)),
        max_h=int(round(sh_h * emblem_scale * 0.85)),
        shade_strength=0.32,
        opt_mode=opt_mode,
    )

    # Interior-ONLY battle scratches/chipping (strictly >= 7px inside the smooth rim so borders stay 100% razor-clean!)
    safe_interior = np.array(Image.fromarray(in_u8, "L").filter(ImageFilter.MinFilter(13)), dtype=np.float32) / 255.0
    wear_resized = np.array(Image.fromarray(wear_src, "RGBA").resize((w, h), Image.BILINEAR), dtype=np.float32)
    wear_resized[:, :, 3] = np.clip(wear_resized[:, :, 3] * safe_interior * 0.75, 0, 255)
    shield_im.alpha_composite(Image.fromarray(wear_resized.astype(np.uint8), "RGBA"))

    # Anti-aliased composite onto clean BG_RGB
    new_arr = np.array(shield_im, dtype=np.float32)
    a3 = alpha_soft[:, :, None]
    cur[:, :, :3] = cur[:, :, :3] * (1.0 - a3) + new_arr[:, :, :3] * a3
    canvas.paste(Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8), "RGBA"), (x0, y0))
    return x0 + cx_loc, y0 + cy_loc


def extract_interior_wear(base: Image.Image) -> np.ndarray:
    """Extract subtle tan wood-chipping specks from Shield 1 interior."""
    crop = np.array(base.crop((1014, 488, 1206, 744)), dtype=np.float32)
    r, g, b = crop[:, :, 0], crop[:, :, 1], crop[:, :, 2]
    wear = (r > 95) & (r < 175) & (g > 75) & (g < 150) & (b > 50) & (b < 115) & ((r - g) < 38) & ((g - b) > 10)
    rgba = np.zeros((*r.shape, 4), dtype=np.uint8)
    rgba[wear, :3] = crop[wear, :3].astype(np.uint8)
    rgba[wear, 3] = 165
    return rgba


def update_modeldb() -> None:
    txt = MDB.read_text(encoding="utf-8", errors="ignore")
    old_line = "66 unit_models/_Units/bohemia/textures/bohemian_bodyguard_ug0.texture"
    new_line = "63 unit_models/_Units/poland/textures/polish_bodyguard_ug0.texture"
    hdr = "22 austrian_bodyguard_ug0"
    start = txt.find(hdr)
    end = txt.find("22 austrian_bodyguard_ug1", start)
    assert start != -1 and end != -1
    block = txt[start:end]
    if new_line in block and not re.search(r"6 poland\s*\r?\n\s*" + re.escape(old_line), block):
        print("modeldb already points 6 poland to polish_bodyguard_ug0.texture")
        return
    pat = re.compile(r"(6 poland\s*\r?\n\s*)" + re.escape(old_line))
    new_block, count = pat.subn(r"\g<1>" + new_line, block)
    assert count == 2, f"Expected 2 replacements, got {count}"
    MDB.write_text(txt[:start] + new_block + txt[end:], encoding="utf-8")
    print(f"Updated battle_models.modeldb ({count} entries)")


def main() -> None:
    base = hlib.load_tex(SRC_TEX).convert("RGBA")
    aus_arr = np.array(hlib.load_tex(REF_AUS).convert("RGB"), dtype=np.float32)
    bav_arr = np.array(hlib.load_tex(REF_BAV).convert("RGB"), dtype=np.float32)
    out = base.copy()

    # Load heraldic assets from repository library
    e_piast = load_emblem("01_piast_eagle_royal.png")
    e_gryf = load_emblem("21_gryf_griffin.png", weather=True)
    e_jastrz = load_emblem("13_jastrzebiec.png")
    e_lodzia = load_emblem("14_lodzia_boat.png")
    e_vytis_w = load_emblem("04_vytis_white.png")
    e_vytis_g = load_emblem("12_vytis_gold_knight.png")

    # =========================================================================
    # 1. TABARDS (Front & Back — exact chest centerlines: Front=81, Back=228)
    # Use the solid UNSPLIT back skirt as the clean pleated cloth swatch for both front & back!
    # =========================================================================
    # 1a. Red Tabard -> Piast Royal Eagle
    clean_tabard_chest(out, (20, 495, 142, 567), (168, 612, 286, 710), is_red=True)
    clean_tabard_chest(out, (162, 495, 290, 574), (168, 612, 286, 710), is_red=True)
    # Restore crimson front/back belts strictly in their exact rows
    base_arr = np.array(base, dtype=np.uint8)
    out_arr = np.array(out, dtype=np.uint8)
    for bx0, by0, bx1, by1 in ((18, 565, 144, 584), (163, 572, 290, 590)):
        sub = base_arr[by0:by1, bx0:bx1]
        is_belt = (sub[:, :, 0] > sub[:, :, 2] + 10) & (sub[:, :, 0] < 135) & (sub[:, :, 2] < 70)
        out_arr[by0:by1, bx0:bx1][is_belt] = sub[is_belt]
    out = Image.fromarray(out_arr, "RGBA")
    stamp_with_cloth_shading(out, e_piast, cx=81, cy=531, max_w=72, max_h=68, shade_strength=0.45, opt_mode="com")
    stamp_with_cloth_shading(out, e_piast, cx=227, cy=536, max_w=72, max_h=68, shade_strength=0.45, opt_mode="com")

    # 1b. Blue Tabard -> 12_vytis_gold_knight.png (Lithuanian Golden Knight!)
    # Clean strictly inside each tabard chest using unsplit solid blue back skirt!
    clean_tabard_chest(out, (20, 775, 142, 855), (168, 892, 286, 990), is_red=False)
    clean_tabard_chest(out, (162, 775, 290, 860), (168, 892, 286, 990), is_red=False)
    out_arr = np.array(out, dtype=np.uint8)
    # Restore ONLY the true leather belt rows (front starts at y=853, back at y=858) — never above!
    for bx0, by0, bx1, by1 in ((18, 853, 144, 869), (163, 858, 290, 874)):
        sub = base_arr[by0:by1, bx0:bx1]
        is_belt = (sub[:, :, 0] > sub[:, :, 2] + 12) & (sub[:, :, 0] < 130) & (sub[:, :, 2] < 65)
        out_arr[by0:by1, bx0:bx1][is_belt] = sub[is_belt]
    # Also ensure outer BG_RGB strip right of back tabard (x=289..300, y=775..865) matches base cleanly
    bg_dist_b = np.max(np.abs(base_arr[775:865, 286:302, :3].astype(np.float32) - BG_RGB), axis=2) < 16
    out_arr[775:865, 286:302][bg_dist_b] = base_arr[775:865, 286:302][bg_dist_b]
    out = Image.fromarray(out_arr, "RGBA")
    stamp_with_cloth_shading(out, e_vytis_g, cx=81, cy=814, max_w=76, max_h=66, shade_strength=0.42, opt_mode="vytis")
    stamp_with_cloth_shading(out, e_vytis_g, cx=228, cy=818, max_w=76, max_h=66, shade_strength=0.42, opt_mode="vytis")

    # =========================================================================
    # 2. 5 HEATER SHIELDS (Razor-clean edges from Austria+Bavaria, exact optical centering)
    # =========================================================================
    # First clear any stray Bohemia pixels in the thin seams between shields to exact BG_RGB
    out_arr = np.array(out, dtype=np.uint8)
    seam_bg = BG_RGB.astype(np.uint8)
    out_arr[480:1024, 1006:1624, :3] = seam_bg
    # Restore blue pennon rectangle cleanly before painting shields (starts strictly at x=1402!)
    out_arr[650:752, 1402:1642] = base_arr[650:752, 1402:1642]
    out = Image.fromarray(out_arr, "RGBA")

    wear_src = extract_interior_wear(base)
    CRIMSON = (126, 28, 30)
    DEEP_CRIMSON = (116, 24, 28)
    AZURE_NOBLE = (22, 82, 118)
    LITHUANIAN_BLUE = (16, 67, 98)  # Authentic Lithuanian blue sampled from Vytis & ug2_att

    # Exact non-overlapping boxes matching Austria/Bavaria canonical shield grid
    s1_c = paint_clean_shield(out, aus_arr, bav_arr, (1006, 480, 1212, 755), CRIMSON, e_piast, wear_src, emblem_scale=0.80, emblem_y_frac=0.43, opt_mode="com")
    s2_c = paint_clean_shield(out, aus_arr, bav_arr, (1212, 480, 1417, 755), DEEP_CRIMSON, e_gryf, wear_src, emblem_scale=0.77, emblem_y_frac=0.43, opt_mode="com", exclude_blue_pennon=True)
    s3_c = paint_clean_shield(out, aus_arr, bav_arr, (1006, 754, 1212, 1024), AZURE_NOBLE, e_jastrz, wear_src, emblem_scale=0.72, emblem_y_frac=0.42, opt_mode="com")
    s4_c = paint_clean_shield(out, aus_arr, bav_arr, (1212, 754, 1417, 1024), CRIMSON, e_lodzia, wear_src, emblem_scale=0.74, emblem_y_frac=0.42, opt_mode="lodzia")
    s5_c = paint_clean_shield(out, aus_arr, bav_arr, (1417, 752, 1624, 1024), LITHUANIAN_BLUE, e_vytis_w, wear_src, emblem_scale=0.78, emblem_y_frac=0.43, opt_mode="vytis")
    print(f"Shield centers: S1={s1_c}, S2={s2_c}, S3={s3_c}, S4={s4_c}, S5={s5_c}")

    # =========================================================================
    # 3. PENNONS & FLAGS (100% coverage to the exact last pixel, zero seams!)
    # =========================================================================
    # 3a. Red 3-tail vertical banner (x=1416..1524, y=354..610) -> Piast Eagle centered on x=1470
    rx0, ry0, rx1, ry1 = 1416, 354, 1524, 610
    r_arr = np.array(base.crop((rx0, ry0, rx1, ry1)), dtype=np.float32)
    is_bg_r = np.max(np.abs(r_arr[:, :, :3] - BG_RGB), axis=2) <= 10
    # Smoothly feathered clone of solid crimson cloth (local y=114..144) over lion zone (local y=10..112)
    r_clean = r_arr.copy()
    for ly in range(10, 114):
        src_y = 114 + ((ly - 10) % 30)
        for lx in range(4, 104):
            if not is_bg_r[ly, lx] and not is_bg_r[src_y, lx]:
                r_clean[ly, lx, :3] = r_arr[src_y, lx, :3]
    # Soft 10px vertical blend at bottom seam y=104..114 so transition is 100% invisible
    for ly in range(104, 114):
        t = (ly - 104) / 10.0
        r_clean[ly, :, :3] = r_clean[ly, :, :3] * (1.0 - t) + r_arr[ly, :, :3] * t
    r_im = Image.fromarray(r_clean.astype(np.uint8), "RGBA")
    # In the 3-tail red banner UV, RIGHT edge is UP in 3D (original Bohemian lion had crown on the right),
    # so rotate(-90) places the Piast Eagle's crown upright when flying from the lance!
    stamp_with_cloth_shading(r_im, e_piast.rotate(-90, expand=True), cx=54, cy=58, max_w=76, max_h=72, shade_strength=0.40, opt_mode="com")
    out.paste(r_im, (rx0, ry0))

    # 3b. Triangular lance pennon (x=1520..1634, y=380..644) -> 100% CRIMSON (zero yellow edges, zero horizontal stripes!)
    px0, py0, px1, py1 = 1520, 380, 1634, 644
    p_arr = np.array(base.crop((px0, py0, px1, py1)), dtype=np.float32)
    ph, pw = p_arr.shape[:2]
    is_bg_cand = np.max(np.abs(p_arr[:, :, :3] - BG_RGB), axis=2) <= 9
    bg_p = np.zeros((ph, pw), dtype=bool)
    q = deque()
    for x in range(pw):
        if is_bg_cand[0, x]: bg_p[0, x] = True; q.append((0, x))
        if is_bg_cand[ph - 1, x]: bg_p[ph - 1, x] = True; q.append((ph - 1, x))
    for y in range(ph):
        if is_bg_cand[y, 0]: bg_p[y, 0] = True; q.append((y, 0))
        if is_bg_cand[y, pw - 1]: bg_p[y, pw - 1] = True; q.append((y, pw - 1))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < ph and 0 <= nx < pw and not bg_p[ny, nx] and is_bg_cand[ny, nx]:
                bg_p[ny, nx] = True
                q.append((ny, nx))
    fg_p = ~bg_p

    # Surgically replace ONLY the old black/red imperial eagle pixels inside local (x=18..96, y=194..248)
    # by horizontally stretching clean yellow cloth from y=130..184 to match each target row's width!
    pr, pg, pb = p_arr[:, :, 0], p_arr[:, :, 1], p_arr[:, :, 2]
    is_yellow_cloth = fg_p & (pr > 95) & (pg > 70) & (pb < 68) & ((pr - pb) > 45)
    eagle_roi = np.zeros((ph, pw), dtype=bool)
    eagle_roi[192:250, 16:98] = True
    is_eagle = eagle_roi & fg_p & (~is_yellow_cloth)
    em_soft = np.array(
        Image.fromarray((is_eagle.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.8)),
        dtype=np.float32,
    ) / 255.0

    # Build seamlessly width-matched clean cloth patch for y=192..250 (NO clamped horizontal streaks!)
    cloth_patch = p_arr.copy()
    for ly in range(192, 250):
        src_y = 132 + ((ly - 192) % 52)
        dst_xs = np.where(fg_p[ly])[0]
        src_xs = np.where(fg_p[src_y])[0]
        if dst_xs.size > 4 and src_xs.size > 4:
            # Map src_xs[2:-2] smoothly across dst_xs[2:-2]
            s_strip = p_arr[src_y : src_y + 1, src_xs[2] : src_xs[-2], :3].astype(np.uint8)
            dw = dst_xs[-2] - dst_xs[2]
            if dw > 0 and s_strip.shape[1] > 0:
                res = np.array(Image.fromarray(s_strip, "RGB").resize((dw, 1), Image.BILINEAR), dtype=np.float32)
                cloth_patch[ly, dst_xs[2] : dst_xs[-2], :3] = res[0]

    p_arr[:, :, :3] = p_arr[:, :, :3] * (1.0 - em_soft[:, :, None]) + cloth_patch[:, :, :3] * em_soft[:, :, None]

    # Recolor 100.0% of fg_p to rich crimson preserving natural cloth texture & folds
    lum_p = 0.299 * p_arr[:, :, 0] + 0.587 * p_arr[:, :, 1] + 0.114 * p_arr[:, :, 2]
    med_p = float(np.median(lum_p[fg_p]))
    rel_p = np.clip(lum_p / max(med_p, 20.0), 0.52, 1.24)
    for c, val in enumerate((126.0, 28.0, 30.0)):
        p_arr[fg_p, c] = np.clip(val * rel_p[fg_p], 0, 255)
    # Clean any 1px yellowish anti-alias fringe outside fg_p back to BG_RGB
    p_fg = np.pad(fg_p, 1, mode="constant", constant_values=False)
    adj_fg = p_fg[:-2, 1:-1] | p_fg[2:, 1:-1] | p_fg[1:-1, :-2] | p_fg[1:-1, 2:]
    yel_fringe = bg_p & adj_fg & (p_arr[:, :, 0] > p_arr[:, :, 2] + 18)
    p_arr[yel_fringe, :3] = BG_RGB

    p_im = Image.fromarray(p_arr.astype(np.uint8), "RGBA")
    stamp_with_cloth_shading(p_im, e_piast.rotate(90, expand=True), cx=57, cy=220, max_w=56, max_h=46, shade_strength=0.35, opt_mode="com")
    out.paste(p_im, (px0, py0))

    # 3c. Blue horizontal 3-tail lance pennon (x=1402..1642, y=648..751) -> 100% seamless blue + Lithuanian Knight!
    bx0, by0, bx1, by1 = 1402, 648, 1642, 751
    b_arr = np.array(base.crop((bx0, by0, bx1, by1)), dtype=np.float32)
    bh, bw = b_arr.shape[:2]
    is_bg_b = np.max(np.abs(b_arr[:, :, :3] - BG_RGB), axis=2) <= 10
    # Moravian eagle sits in global x=1432..1480, y=660..740 -> local x=27..78, y=12..92
    br, bg_c, bb = b_arr[:, :, 0], b_arr[:, :, 1], b_arr[:, :, 2]
    is_blue_cloth = (~is_bg_b) & (bb > br + 18) & (bg_c > br + 6)
    e_roi = np.zeros((bh, bw), dtype=bool)
    e_roi[10:94, 27:81] = True
    is_morav = e_roi & (~is_bg_b) & (~is_blue_cloth)
    bm_soft = np.array(
        Image.fromarray((is_morav.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.0)),
        dtype=np.float32,
    ) / 255.0
    bm_soft[is_bg_b] = 0.0

    b_patch = b_arr.copy()
    for ly in range(6, 98):
        for lx in range(25, 83):
            sx = 83 + ((lx - 25) % 44)
            if not is_bg_b[ly, sx]:
                b_patch[ly, lx, :3] = b_arr[ly, sx, :3]
    b_arr[:, :, :3] = b_arr[:, :, :3] * (1.0 - bm_soft[:, :, None]) + b_patch[:, :, :3] * bm_soft[:, :, None]
    b_im = Image.fromarray(b_arr.astype(np.uint8), "RGBA")
    stamp_with_cloth_shading(b_im, e_vytis_w, cx=54, cy=51, max_w=64, max_h=72, shade_strength=0.38, opt_mode="vytis")
    out.paste(b_im, (bx0, by0))

    # 3d. Small two-tone flag (x=648..776, y=384..434) -> crisp ivory-white & crimson
    fx0, fy0, fx1, fy1 = 648, 384, 776, 409
    f_arr = np.array(base.crop((fx0, fy0, fx1, fy1)), dtype=np.float32)
    fr, fg, fb = f_arr[:, :, 0], f_arr[:, :, 1], f_arr[:, :, 2]
    is_blue_flag = (fb > fr + 15) & (fb > 35)
    lum_f = (0.299 * fr + 0.587 * fg + 0.114 * fb) / 70.0
    f_arr[is_blue_flag, 0] = np.clip(226 * lum_f[is_blue_flag], 85, 240)
    f_arr[is_blue_flag, 1] = np.clip(222 * lum_f[is_blue_flag], 82, 236)
    f_arr[is_blue_flag, 2] = np.clip(212 * lum_f[is_blue_flag], 78, 228)
    out.paste(Image.fromarray(f_arr.astype(np.uint8), "RGBA"), (fx0, fy0))

    # Save game texture
    save_mtw2_texture_bgra8(out, OUT_TEX)
    print(f"SAVED {OUT_TEX} ({OUT_TEX.stat().st_size:,} B)")

    # Wire into battle_models.modeldb
    update_modeldb()

    # Save crisp PNG previews (clean + zoomed pennons + alignment-check guide)
    out.convert("RGB").resize((1024, 512), Image.LANCZOS).save(SCRATCH / "ug0_polish_full.png")
    out.crop((0, 460, 310, 1020)).convert("RGB").save(SCRATCH / "ug0_polish_tabards.png")
    out.crop((998, 352, 1644, 1024)).convert("RGB").save(SCRATCH / "ug0_polish_shields_pennons.png")
    # 2x zoomed pennons check so we can inspect EVERY single edge pixel!
    out.crop((1392, 352, 1644, 755)).convert("RGB").resize((504, 806), Image.NEAREST).save(SCRATCH / "ug0_polish_pennons_2x.png")
    print("SAVED PNG previews in scratch/")


if __name__ == "__main__":
    main()
