"""Craft polish_bodyguard_ug1.texture & polish_bodyguard_ug1_att.texture (1024x1024)
from bohemian_bodyguard_ug1*.texture with milimetric precision, and wire 6 poland
in BOTH austrian_bodyguard_ug1 (Bodyguard Levels 2 & 3) AND hun_captain (Polish Captain).

Heraldry layout (1345 Kingdom of Poland — Royal Bodyguard UG1 + Polish Captain):
- Body (polish_bodyguard_ug1.texture):
  * Tabard 1 (crimson):       Piast Royal Eagle (01_piast_eagle_royal.png)
  * Tabard 2 (azure blue):    Lithuanian Golden Vytis Knight (12_vytis_gold_knight.png)
  * Shield B1 (top, crimson): Piast Royal Eagle (01_piast_eagle_royal.png)
  * Shield B2 (R1, crimson):  Aged House Gryf Griffin (21_gryf_griffin.png, medieval patina)
  * Shield B3 (R2, Lith blue): Lithuanian Vytis Knight (04_vytis_white.png, optically centered)
  * Shield B4 (R3, crimson):  House Lodzia Boat (14_lodzia_boat.png, optically centered)
- Attachments (polish_bodyguard_ug1_att.texture):
  * Tabard 3 (deep crimson):  Clean pleated tabard from Austria base (recolored deep crimson,
                              intact chainmail gorgets/belt/crenellations) + Aged Gryf Griffin
  * Red top-right pennon:     Crimson + Piast Royal Eagle (rotated -90 deg = upright in 3D!)
  * Bicolor top-right flag:   Ivory-White over Crimson (replaces Habsburg yellow/black!)
  * Shield A1 (crimson):      House Poraj White Rose (20_poraj_rose.png)
  * Shield A2 (crimson):      Piast Gold-Trimmed Eagle (02_piast_eagle_gold_trim.png)
  * Shield A3 (azure blue):   House Jastrzebiec (13_jastrzebiec.png)
  * Shield A4 (crimson):      House Topor Axe (05_topor_axe.png, optically centered)
  * Shield A5 (deep blue):    Podolia Golden Sun (07_podolia_sun.png)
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
SCRATCH = Path(r"C:\Users\nachi\.gemini\antigravity\brain\1f047494-9e68-4d53-a5bc-054033aba1ed\scratch")

SRC_BODY = TS / r"_Units\bohemia\textures\bohemian_bodyguard_ug1.texture"
SRC_ATT  = TS / r"_Units\bohemia\attachments\bohemian_bodyguard_ug1_att.texture"
REF_AUS_A = TS / r"_Units\austria\attachments\austrian_bodyguard_ug1_att.texture"
REF_CRO_A = TS / r"_Units\croatia\attachments\croatian_bodyguard_ug1_att.texture"

OUT_BODY = TS / r"_Units\poland\textures\polish_bodyguard_ug1.texture"
OUT_ATT  = TS / r"_Units\poland\attachments\polish_bodyguard_ug1_att.texture"
MDB = TS / "battle_models.modeldb"

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import extract_poland_heraldry_library as hlib
import craft_poland_bodyguard_ug0 as ug0


def save_mtw2_texture_bgra8(img: Image.Image, src_template: Path, out_path: Path) -> None:
    """Save RGBA image as MTW2 .texture preserving the verbatim 48-byte MTW2 header ('dds\\0' tag!)."""
    im = img.convert("RGBA")
    w, h = im.size
    mips: list[bytes] = []
    cur = im
    cw, ch = w, h
    while True:
        arr = np.array(cur, dtype=np.uint8)
        mips.append(arr[:, :, [2, 1, 0, 3]].tobytes())
        if cw == 1 and ch == 1:
            break
        cw = max(1, cw // 2)
        ch = max(1, ch // 2)
        cur = cur.resize((cw, ch), Image.LANCZOS)

    dds_flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x8
    pf = struct.pack("<8I", 32, 0x41, 0, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    caps1 = 0x1000 | 0x400000 | 0x8
    dds_hdr = (
        b"DDS "
        + struct.pack("<7I", 124, dds_flags, h, w, w * 4, 0, len(mips))
        + b"\x00" * 44
        + pf
        + struct.pack("<5I", caps1, 0, 0, 0, 0)
    )
    src_hdr = src_template.read_bytes()[:48]
    assert src_hdr[12:15] == b"dds", f"Source header missing 'dds' tag: {src_hdr[12:16]!r}"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(src_hdr + dds_hdr + b"".join(mips))


def extract_canonical_pointed_shield_mask() -> Image.Image:
    """Extract the exact, razor-smooth, symmetric pointed heater shield silhouette from A2
    (Bohemia Tirol white/red eagle vs Croatia over identical vertical wood planks) and return
    a tight cropped grayscale 'L' mask (0..255)."""
    b_att = np.array(hlib.load_tex(SRC_ATT).convert("RGB"), dtype=np.float32)
    c_att = np.array(hlib.load_tex(REF_CRO_A).convert("RGB"), dtype=np.float32)
    box = (288, 828, 446, 1024)
    x0, y0, x1, y1 = box
    fg = np.max(np.abs(b_att[y0:y1, x0:x1] - c_att[y0:y1, x0:x1]), axis=2) > 18
    h, w = fg.shape

    # Largest connected component
    vis = np.zeros((h, w), dtype=bool)
    best: list[tuple[int, int]] = []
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
                if len(pts) > len(best):
                    best = pts
    clean = np.zeros((h, w), dtype=bool)
    for cy, cx in best:
        clean[cy, cx] = True

    # Fill interior holes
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

    # Tight crop & mathematically symmetrize left/right so the heater shield is 100% flawless!
    ys, xs = np.where(solid)
    ty, by = int(ys.min()), int(ys.max())
    lx, rx = int(xs.min()), int(xs.max())
    crop = solid[ty : by + 1, lx : rx + 1]
    ch, cw = crop.shape
    half_widths = np.zeros(ch, dtype=np.float32)
    for y in range(ch):
        rxs = np.where(crop[y])[0]
        half_widths[y] = (rxs.max() - rxs.min()) / 2.0 if rxs.size else 0.0
    # Smooth half-width profile (keep top 3 rows straight and bottom tip sharp)
    sm_hw = half_widths.copy()
    for i in range(3, ch - 3):
        sm_hw[i] = float(np.median(half_widths[max(0, i - 3) : min(ch, i + 4)]))
    sym = np.zeros((ch, cw), dtype=np.uint8)
    cx = (cw - 1) / 2.0
    for y in range(ch):
        hw = sm_hw[y]
        if hw >= 0.5:
            x_l = max(0, int(round(cx - hw)))
            x_r = min(cw - 1, int(round(cx + hw)))
            sym[y, x_l : x_r + 1] = 255
    return Image.fromarray(sym, "L")


def tile_wood_swatch(swatch: np.ndarray, h: int, w: int) -> np.ndarray:
    """Tile a clean vertical wood plank swatch seamlessly to (h, w, 3)."""
    sh, sw = swatch.shape[:2]
    ry = (h + sh - 1) // sh
    rx = (w + sw - 1) // sw
    return np.tile(swatch, (ry, rx, 1))[:h, :w, :3].copy()


def paint_pointed_ug1_shield(
    canvas: Image.Image,
    canonical_mask: Image.Image,
    wood_swatch: np.ndarray,
    box: tuple[int, int, int, int],
    field_rgb: tuple[int, int, int],
    emblem: Image.Image,
    emblem_scale: float = 0.78,
    emblem_y_frac: float = 0.42,
    opt_mode: str = "com",
    seed: int = 1,
    clear_pad: tuple[int, int, int, int] = (4, 4, 4, 4),
) -> tuple[float, float]:
    """Backfill old shield area with clean wood planks, then composite a razor-sharp symmetric
    pointed medieval heater shield with subtle bevel, vignette, and interior-only battle wear."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pl, pt, pr, pb = clear_pad
    cx0, cy0 = max(0, x0 - pl), max(0, y0 - pt)
    cx1, cy1 = min(canvas.width, x1 + pr), min(canvas.height, y1 + pb)

    # 1. Backfill clear_pad region cleanly with vertical wood planks (removes 100% of old Bohemian shield!)
    wood_bg = tile_wood_swatch(wood_swatch, cy1 - cy0, cx1 - cx0)
    cur_pad = np.array(canvas.crop((cx0, cy0, cx1, cy1)), dtype=np.uint8)
    cur_pad[:, :, :3] = wood_bg
    canvas.paste(Image.fromarray(cur_pad, "RGBA"), (cx0, cy0))

    # 2. Resize canonical pointed shield mask to exact (w, h) with crisp anti-aliased edge
    m_res = canonical_mask.resize((w, h), Image.LANCZOS)
    in_hard = np.array(m_res) > 128
    alpha_soft = np.array(m_res.filter(ImageFilter.GaussianBlur(0.55)), dtype=np.float32) / 255.0

    # 3. Painted medieval field with vignette + wood grain + soft beveled rim
    cx_loc = (w - 1) / 2.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - cx_loc) / max(w * 0.5, 1.0)
    ny = (yy - h * 0.42) / max(h * 0.55, 1.0)
    vig = 1.0 - 0.22 * np.clip(nx * nx + ny * ny, 0.0, 1.35)

    rng = np.random.default_rng(seed * 97 + x0 * 7 + y0)
    grain = 1.0 + rng.normal(0.0, 0.036, size=(h, w))
    grain = np.array(
        Image.fromarray(np.clip(grain * 128, 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.1)),
        dtype=np.float32,
    ) / 128.0

    in_u8 = (in_hard.astype(np.uint8) * 255)
    eroded = np.array(
        Image.fromarray(in_u8, "L").filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1.6)),
        dtype=np.float32,
    ) / 255.0
    edge_shade = 0.68 + 0.32 * eroded

    field = np.zeros((h, w, 4), dtype=np.float32)
    for c in range(3):
        field[:, :, c] = np.clip(field_rgb[c] * vig * grain * edge_shade, 0, 255)
    field[:, :, 3] = 255.0

    shield_im = Image.fromarray(field.astype(np.uint8), "RGBA")
    cy_loc = h * emblem_y_frac
    ug0.stamp_with_cloth_shading(
        shield_im,
        emblem,
        cx=cx_loc,
        cy=cy_loc,
        max_w=int(round(w * emblem_scale)),
        max_h=int(round(h * emblem_scale * 0.86)),
        shade_strength=0.34,
        opt_mode=opt_mode,
    )

    # Interior-only battle scratches (strictly >= 6px inside smooth rim!)
    sc = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sc)
    for _ in range(10):
        sx = int(rng.integers(int(w * 0.16), int(w * 0.84)))
        sy = int(rng.integers(int(h * 0.12), int(h * 0.84)))
        ln = int(rng.integers(8, 24))
        ang = float(rng.uniform(-0.9, 0.9))
        sd.line((sx, sy, int(sx + ln * np.cos(ang)), int(sy + ln * np.sin(ang))), fill=(138, 122, 98, 95), width=1)
    safe_in = np.array(Image.fromarray(in_u8, "L").filter(ImageFilter.MinFilter(11)), dtype=np.float32) / 255.0
    sc_arr = np.array(sc, dtype=np.float32)
    sc_arr[:, :, 3] *= safe_in
    shield_im.alpha_composite(Image.fromarray(sc_arr.astype(np.uint8), "RGBA"))

    # Composite pointed shield cleanly onto wood planks
    cur = np.array(canvas.crop(box), dtype=np.float32)
    new_arr = np.array(shield_im, dtype=np.float32)
    a3 = alpha_soft[:, :, None]
    cur[:, :, :3] = cur[:, :, :3] * (1.0 - a3) + new_arr[:, :, :3] * a3
    canvas.paste(Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8), "RGBA"), (x0, y0))
    return x0 + cx_loc, y0 + cy_loc


def craft_body(shield_mask: Image.Image) -> Image.Image:
    base = hlib.load_tex(SRC_BODY).convert("RGBA")
    out = base.copy()

    e_piast   = ug0.load_emblem("01_piast_eagle_royal.png")
    e_gryf    = ug0.load_emblem("21_gryf_griffin.png", weather=True)
    e_vytis_w = ug0.load_emblem("04_vytis_white.png")
    e_vytis_g = ug0.load_emblem("12_vytis_gold_knight.png")
    e_lodzia  = ug0.load_emblem("14_lodzia_boat.png")

    # 1. TABARD 1 (Crimson, front chest y=352..452) -> clean using exact un-emblemed back chest (x+198)!
    arr = np.array(out, dtype=np.float32)
    chest_r = arr[352:451, 44:156]
    back_r  = arr[352:451, 242:354]
    rr, rg, rb = chest_r[:, :, 0], chest_r[:, :, 1], chest_r[:, :, 2]
    is_red_cloth = (rr > rg + 18) & (rr > rb + 18) & (rg < 60) & (rr > 35)
    m_r = np.array(
        Image.fromarray(((~is_red_cloth).astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6)),
        dtype=np.float32,
    ) / 255.0
    arr[352:451, 44:156, :3] = chest_r[:, :, :3] * (1.0 - m_r[:, :, None]) + back_r[:, :, :3] * m_r[:, :, None]

    # 2. TABARD 2 (Azure blue, front chest y=712..816) -> clean using exact un-emblemed back chest (x+198)!
    chest_b = arr[712:816, 44:156]
    back_b  = arr[712:816, 242:354]
    br, bg_c, bb = chest_b[:, :, 0], chest_b[:, :, 1], chest_b[:, :, 2]
    is_blue_cloth = (bb > br + 20) & (bg_c > br + 6) & (bb > 48)
    m_b = np.array(
        Image.fromarray(((~is_blue_cloth).astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6)),
        dtype=np.float32,
    ) / 255.0
    arr[712:816, 44:156, :3] = chest_b[:, :, :3] * (1.0 - m_b[:, :, None]) + back_b[:, :, :3] * m_b[:, :, None]

    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    ug0.stamp_with_cloth_shading(out, e_piast, cx=99, cy=401, max_w=92, max_h=84, shade_strength=0.45, opt_mode="com")
    ug0.stamp_with_cloth_shading(out, e_vytis_g, cx=99, cy=765, max_w=96, max_h=82, shade_strength=0.42, opt_mode="vytis")

    # 3. 4 POINTED HEATER SHIELDS (clean vertical wood swatch from body x=394..480, y=260..438!)
    wood_body = np.array(base.crop((394, 260, 480, 438)).convert("RGB"), dtype=np.uint8)
    CRIMSON = (126, 28, 30)
    DEEP_CRIMSON = (116, 24, 28)
    LITH_BLUE = (16, 67, 98)

    c1 = paint_pointed_ug1_shield(out, shield_mask, wood_body, (242, 96, 386, 286), CRIMSON, e_piast, emblem_scale=0.80, emblem_y_frac=0.42, opt_mode="com", seed=11, clear_pad=(6, 4, 6, 4))
    c2 = paint_pointed_ug1_shield(out, shield_mask, wood_body, (860, 446, 1012, 634), DEEP_CRIMSON, e_gryf, emblem_scale=0.78, emblem_y_frac=0.42, opt_mode="com", seed=12, clear_pad=(8, 4, 8, 2))
    c3 = paint_pointed_ug1_shield(out, shield_mask, wood_body, (864, 638, 1012, 824), LITH_BLUE, e_vytis_w, emblem_scale=0.78, emblem_y_frac=0.42, opt_mode="vytis", seed=13, clear_pad=(8, 2, 8, 2))
    c4 = paint_pointed_ug1_shield(out, shield_mask, wood_body, (858, 830, 1006, 1020), CRIMSON, e_lodzia, emblem_scale=0.74, emblem_y_frac=0.41, opt_mode="lodzia", seed=14, clear_pad=(8, 4, 10, 4))
    print(f"UG1 Body shield centers: B1={c1}, B2={c2}, B3={c3}, B4={c4}")

    save_mtw2_texture_bgra8(out, SRC_BODY, OUT_BODY)
    print(f"SAVED {OUT_BODY} ({OUT_BODY.stat().st_size:,} B)")
    return out


def craft_att(shield_mask: Image.Image) -> Image.Image:
    base = hlib.load_tex(SRC_ATT).convert("RGBA")
    aus_att = hlib.load_tex(REF_AUS_A).convert("RGBA")
    out = base.copy()

    e_piast   = ug0.load_emblem("01_piast_eagle_royal.png")
    e_piast_g = ug0.load_emblem("02_piast_eagle_gold_trim.png")
    e_gryf    = ug0.load_emblem("21_gryf_griffin.png", weather=True)
    e_poraj   = ug0.load_emblem("20_poraj_rose.png")
    e_jastrz  = ug0.load_emblem("13_jastrzebiec.png")
    e_topor   = ug0.load_emblem("05_topor_axe.png")
    e_podolia = ug0.load_emblem("07_podolia_sun.png")

    # 1. TABARD 3 (x=0..392, y=420..796): Build from austrian_bodyguard_ug1_att.texture's ultra-clean
    #    solid dark-green pleated tabard (intact chainmail gorgets, clean studded leather belt, hanging strap,
    #    crenellated hem & mail skirt!), erase small Carinthia shield using its un-emblemed back half,
    #    and recolor green cloth -> rich deep royal crimson!
    t3 = np.array(aus_att.crop((0, 420, 392, 796)), dtype=np.float32)  # height 376, width 392
    # 1a. Erase small Carinthia shield in local x=54..148, y=100..210 using clean green cloth from back (x+196)
    sh_zone = t3[96:212, 50:150]
    bk_zone = t3[96:212, 246:346]
    sr, sg, sb = sh_zone[:, :, 0], sh_zone[:, :, 1], sh_zone[:, :, 2]
    is_green_cloth = (sg > sr + 6) & (sg > sb + 6) & (sr < 65)
    ms = np.array(
        Image.fromarray(((~is_green_cloth).astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5)),
        dtype=np.float32,
    ) / 255.0
    # Protect belt at bottom of sh_zone (local y>=202)
    ms[106:, :] = 0.0
    t3[96:212, 50:150, :3] = sh_zone[:, :, :3] * (1.0 - ms[:, :, None]) + bk_zone[:, :, :3] * ms[:, :, None]

    # 1b. Recolor ALL green tabard cloth (including the deepest dark-green shadow folds!) while
    #     keeping grey chainmail gorgets, studded leather belt + hanging strap, and bottom chainmail 100% intact!
    r, g, b = t3[:, :, 0], t3[:, :, 1], t3[:, :, 2]
    # Pure black background above gorgets has max(r,g,b) < 6; chainmail is neutral grey (|r-b| <= 12 & r > 55 or high local std)
    # Dark green cloth (even in deepest shadows) has g >= r, g > b, r < 68, g < 110, b < 58, and max > 8
    is_green = (g >= r) & (g > b) & (r < 68) & (g < 110) & (b < 58) & (g > 8)
    # Fill tiny 1-2px shadow dots inside the cloth via closing, while strictly protecting gorgets, belt, and bottom mail!
    is_green_cl = np.array(
        Image.fromarray((is_green.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    ) > 128
    # Never recolor the top black strip (y < 36), the studded leather belt (y=204..225), or the brown hanging belt strap (x=88..108, y=220..278)
    is_belt_brown = (r > g + 6) & (r > b + 12) & (r < 140)
    is_mail_bright = (r > 70) & (g > 68) & (b > 60)
    is_cloth = is_green_cl & (~is_belt_brown) & (~is_mail_bright)
    is_cloth[:36, :] = False
    is_cloth[204:226, :] = False
    # Protect hanging leather strap strictly where original is brownish/grey leather
    strap_roi = np.zeros_like(is_cloth)
    strap_roi[220:278, 86:108] = True
    is_cloth[strap_roi & ((r > g - 2) | (b > g - 2))] = False

    gm = np.array(Image.fromarray((is_cloth.astype(np.uint8) * 255), "L").filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0
    g_med = max(float(np.median(g[is_cloth])), 20.0)
    rel = np.clip(g / g_med, 0.28, 1.55)
    crimson_t3 = np.zeros_like(t3[:, :, :3])
    for c, val in enumerate((106.0, 22.0, 25.0)):
        crimson_t3[:, :, c] = np.clip(val * rel, 0, 255)
    t3[:, :, :3] = t3[:, :, :3] * (1.0 - gm[:, :, None]) + crimson_t3 * gm[:, :, None]

    t3_im = Image.fromarray(np.clip(t3, 0, 255).astype(np.uint8), "RGBA")
    # Stamp Aged Gryf Griffin cleanly centered on front chest (local cx=98, cy=156 -> global y=576, right between gorget & belt!)
    ug0.stamp_with_cloth_shading(t3_im, e_gryf, cx=98, cy=156, max_w=92, max_h=88, shade_strength=0.45, opt_mode="com")
    out.paste(t3_im, (0, 420))

    # 2. TOP-RIGHT RED PENNON (x=794..1002, y=0..118) -> erase Bohemian lion & stamp Piast Eagle rotated -90 (upright in 3D!)
    px0, py0, px1, py1 = 794, 0, 1002, 118
    p_arr = np.array(out.crop((px0, py0, px1, py1)), dtype=np.float32)
    pr, pg, pb = p_arr[:, :, 0], p_arr[:, :, 1], p_arr[:, :, 2]
    is_red_p = (pr > pg + 25) & (pr > pb + 25) & (pg < 55)
    l_roi = np.zeros_like(is_red_p)
    l_roi[10:106, 10:94] = True
    is_lion = l_roi & (~is_red_p)
    lm = np.array(
        Image.fromarray((is_lion.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.8)),
        dtype=np.float32,
    ) / 255.0
    clean_p = p_arr.copy()
    for lx in range(10, 94):
        clean_p[10:106, lx, :3] = p_arr[10:106, 108 + ((lx - 10) % 80), :3]
    p_arr[:, :, :3] = p_arr[:, :, :3] * (1.0 - lm[:, :, None]) + clean_p[:, :, :3] * lm[:, :, None]
    p_im = Image.fromarray(np.clip(p_arr, 0, 255).astype(np.uint8), "RGBA")
    ug0.stamp_with_cloth_shading(p_im, e_piast.rotate(-90, expand=True), cx=52, cy=59, max_w=78, max_h=78, shade_strength=0.38, opt_mode="com")
    out.paste(p_im, (px0, py0))

    # 3. TOP-RIGHT BICOLOR FLAG (x=788..926, y=124..216) -> Polish Ivory-White over Crimson!
    fx0, fy0, fx1, fy1 = 788, 124, 926, 216
    f_arr = np.array(out.crop((fx0, fy0, fx1, fy1)), dtype=np.float32)
    top_slice = f_arr[2:46, 2:136]
    lum_t = 0.299 * top_slice[:, :, 0] + 0.587 * top_slice[:, :, 1] + 0.114 * top_slice[:, :, 2]
    med_t = max(float(np.median(lum_t)), 30.0)
    rel_t = np.clip(lum_t / med_t, 0.55, 1.18)
    for c, val in enumerate((214.0, 210.0, 200.0)):
        top_slice[:, :, c] = np.clip(val * rel_t, 0, 255)
    f_arr[2:46, 2:136] = top_slice
    bot_rel = rel_t[::-1, :]
    for c, val in enumerate((126.0, 28.0, 30.0)):
        f_arr[46:90, 2:136, c] = np.clip(val * bot_rel, 0, 255)
    out.paste(Image.fromarray(np.clip(f_arr, 0, 255).astype(np.uint8), "RGBA"), (fx0, fy0))

    # 4. 5 POINTED HEATER SHIELDS (clean vertical wood swatch from att x=942..1020, y=832..1020!)
    wood_att = np.array(base.crop((942, 832, 1020, 1020)).convert("RGB"), dtype=np.uint8)
    CRIMSON = (126, 28, 30)
    DEEP_CRIMSON = (116, 24, 28)
    AZURE_NOBLE = (22, 82, 118)
    LITH_BLUE = (16, 67, 98)

    a1 = paint_pointed_ug1_shield(out, shield_mask, wood_att, (130, 834, 274, 1021), CRIMSON, e_poraj, emblem_scale=0.72, emblem_y_frac=0.41, opt_mode="com", seed=21, clear_pad=(6, 4, 6, 3))
    a2 = paint_pointed_ug1_shield(out, shield_mask, wood_att, (293, 834, 440, 1021), DEEP_CRIMSON, e_piast_g, emblem_scale=0.80, emblem_y_frac=0.42, opt_mode="com", seed=22, clear_pad=(6, 4, 6, 3))
    a3 = paint_pointed_ug1_shield(out, shield_mask, wood_att, (459, 834, 605, 1021), AZURE_NOBLE, e_jastrz, emblem_scale=0.72, emblem_y_frac=0.41, opt_mode="com", seed=23, clear_pad=(6, 4, 6, 3))
    a4 = paint_pointed_ug1_shield(out, shield_mask, wood_att, (626, 831, 773, 1019), CRIMSON, e_topor, emblem_scale=0.68, emblem_y_frac=0.41, opt_mode="com", seed=24, clear_pad=(6, 4, 6, 4))
    a5 = paint_pointed_ug1_shield(out, shield_mask, wood_att, (786, 828, 935, 1020), LITH_BLUE, e_podolia, emblem_scale=0.76, emblem_y_frac=0.41, opt_mode="com", seed=25, clear_pad=(6, 4, 6, 4))
    print(f"UG1 Att shield centers: A1={a1}, A2={a2}, A3={a3}, A4={a4}, A5={a5}")

    save_mtw2_texture_bgra8(out, SRC_ATT, OUT_ATT)
    print(f"SAVED {OUT_ATT} ({OUT_ATT.stat().st_size:,} B)")
    return out


def update_modeldb() -> None:
    txt = MDB.read_text(encoding="utf-8", errors="ignore")
    new_b = "63 unit_models/_Units/poland/textures/polish_bodyguard_ug1.texture"
    new_a = "70 unit_models/_Units/poland/attachments/polish_bodyguard_ug1_att.texture"
    assert int(new_b.split()[0]) == len(new_b.split()[1])
    assert int(new_a.split()[0]) == len(new_a.split()[1])

    total_changes = 0
    for model_hdr, next_hdr in [
        ("22 austrian_bodyguard_ug1", "22 austrian_bodyguard_ug2"),
        ("11 hun_captain", "11 srb_captain"),
    ]:
        start = txt.find(model_hdr)
        end = txt.find(next_hdr, start)
        assert start != -1 and end != -1
        block = txt[start:end]
        pat_b = re.compile(r"(6 poland\s*\r?\n\s*)66 unit_models/_[Uu]nits/bohemia/textures/bohemian_bodyguard_ug1\.texture")
        pat_a = re.compile(r"(6 poland\s*\r?\n\s*)73 unit_models/_[Uu]nits/bohemia/attachments/bohemian_bodyguard_ug1_att\.texture")
        block, cb = pat_b.subn(r"\g<1>" + new_b, block)
        block, ca = pat_a.subn(r"\g<1>" + new_a, block)
        total_changes += cb + ca
        txt = txt[:start] + block + txt[end:]
        print(f"modeldb [{model_hdr}]: body_replaced={cb}, att_replaced={ca}")

    if total_changes > 0:
        MDB.write_text(txt, encoding="utf-8")
        print(f"Saved battle_models.modeldb ({total_changes} entries updated)")
    else:
        print("modeldb already wired for austrian_bodyguard_ug1 & hun_captain")


def main() -> None:
    shield_mask = extract_canonical_pointed_shield_mask()
    body_im = craft_body(shield_mask)
    att_im = craft_att(shield_mask)
    update_modeldb()

    ref_ok = (TS / r"Mounts\Barded_Horse\textures\poland_royal_barded_horse.texture").read_bytes()
    for p in (OUT_BODY, OUT_ATT):
        b = p.read_bytes()
        assert b[12:15] == b"dds", f"Missing dds tag in {p}"
        assert b[48:176] == ref_ok[48:176], f"DDS 128-byte header mismatch in {p}"
        print(f"HEADER VERIFIED OK: {p.name} ({len(b):,} B, dds tag + 128B DDS match)")

    body_im.convert("RGB").save(SCRATCH / "ug1_polish_body_full.png")
    att_im.convert("RGB").save(SCRATCH / "ug1_polish_att_full.png")
    print("SAVED PNG previews in scratch/")


if __name__ == "__main__":
    main()
