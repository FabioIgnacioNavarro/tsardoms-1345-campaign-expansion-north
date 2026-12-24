"""Extract authentic 14th-century Polish heraldic symbols from FoC 2.0
(krakow_banner_att.texture & polish_flag_att.texture — read-only!) and apply
varied, historical heraldry to Poland's shields, tabards, pavises, and pennons.

Outputs before/after PNG previews for mandatory visual verification.
"""
from __future__ import annotations

import io
import struct
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

DATA = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0\data")
FOC_POL = Path(r"D:\Games\Medieval II - Total War\mods\Fall_of_Constantinople_2.0\data\unit_models\_Units\poland\attachments")
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\730040da-419f-4617-ba5c-f4ff37db7b9a\scratch\previews"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def load_tex_abs(p: Path) -> tuple[bytes, Image.Image]:
    raw = p.read_bytes()
    idx = raw.find(b"DDS ")
    hdr = raw[:idx]
    im = Image.open(io.BytesIO(raw[idx:]))
    im.load()
    return hdr, im.convert("RGBA")


def build_dds_bgra8_mipmaps(im_rgba: Image.Image) -> bytes:
    im = im_rgba.convert("RGBA")
    w, h = im.size
    mips = []
    cw, ch = w, h
    cur = im
    while True:
        mips.append(cur)
        if cw == 1 and ch == 1:
            break
        cw = max(1, cw // 2)
        ch = max(1, ch // 2)
        cur = cur.resize((cw, ch), Image.LANCZOS)
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000 | 0x20000
    pf = struct.pack("<II4sIIIII", 32, 0x41, b"\x00\x00\x00\x00", 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    caps = 0x8 | 0x1000 | 0x400000
    hdr = struct.pack("<4sIIIIIII", b"DDS ", 124, flags, h, w, w * 4, 0, len(mips))
    hdr += b"\x00" * 44 + pf + struct.pack("<IIIII", caps, 0, 0, 0, 0)
    parts = [hdr]
    for m in mips:
        arr = np.array(m, dtype=np.uint8)
        parts.append(arr[:, :, [2, 1, 0, 3]].tobytes())
    return b"".join(parts)


def save_tex(rel: str, hdr: bytes, im_rgba: Image.Image):
    p = DATA / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = build_dds_bgra8_mipmaps(im_rgba)
    p.write_bytes(hdr + payload)
    print(f"WROTE {rel} ({im_rgba.size[0]}x{im_rgba.size[1]}, {len(hdr)+len(payload)} B)")


def flood_extract(crop: Image.Image, mode: str = "red") -> Image.Image:
    """Extract an emblem cleanly by flood-filling its solid banner/shield background."""
    arr = np.array(crop.convert("RGBA"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    h, w = r.shape
    if mode == "red":
        is_bg = (r > g + 28) & (r > b + 28) & (r > 42)
    elif mode == "blue":
        is_bg = (b > r + 18) & (b > g + 10) & (b > 35)
    elif mode == "gold":
        is_bg = (r > 120) & (g > 90) & (b < 95)
    elif mode == "dark":
        is_bg = (r < 40) & (g < 40) & (b < 40)
    else:
        is_bg = np.zeros((h, w), dtype=bool)

    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        q.append((0, x)); q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0)); q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        if cy < 0 or cy >= h or cx < 0 or cx >= w or bg[cy, cx]:
            continue
        if not is_bg[cy, cx]:
            continue
        bg[cy, cx] = True
        q.append((cy + 1, cx)); q.append((cy - 1, cx))
        q.append((cy, cx + 1)); q.append((cy, cx - 1))

    alpha = np.where(bg, 0, 255).astype(np.uint8)
    # Trim thin anti-aliased bg halo
    if mode == "red":
        alpha[(~bg) & (r > g + 42) & (r > b + 42)] = 0
    elif mode == "blue":
        alpha[(~bg) & (b > r + 28) & (b > 55)] = 0
    arr[:, :, 3] = alpha
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def load_foc_symbols() -> dict[str, Image.Image]:
    """Extract clean Polish/Lithuanian/Kraków heraldic emblems from FoC 2.0."""
    _, pf = load_tex_abs(FOC_POL / "polish_flag_att.texture")
    _, kb = load_tex_abs(FOC_POL / "krakow_banner_att.texture")

    syms: dict[str, Image.Image] = {}
    # 1) Orzeł Biały (crowned white Piast eagle from polish_flag_att big banner)
    syms["piast_eagle"] = flood_extract(pf.crop((615, 435, 920, 705)), "red")
    # 2) Jagiello / Jagellonian Double Cross (gold on blue from polish_flag_att)
    syms["jagiello_cross"] = flood_extract(pf.crop((65, 505, 225, 650)), "blue")
    # 3) Pogonia / Vytis (white knight on red from polish_flag_att top-left banner)
    syms["vytis"] = flood_extract(pf.crop((14, 218, 200, 382)), "red")
    # 4) Topór (white battle-axe on crimson — krakow_banner_att bottom row #3)
    syms["topor"] = flood_extract(kb.crop((322, 872, 396, 982)), "red")
    # 5) Lis / Kościesza (white double-crossed arrow on crimson — bottom row #2)
    syms["lis_arrow"] = flood_extract(kb.crop((160, 872, 248, 982)), "red")
    # 6) Golden Sun (Podolia/Przemyśl — left column middle shield)
    syms["golden_sun"] = flood_extract(kb.crop((18, 636, 132, 756)), "blue")

    # Build a crisp contact sheet of all extracted emblems for visual verification!
    sheet = Image.new("RGBA", (6 * 180, 210), (42, 42, 42, 255))
    d = ImageDraw.Draw(sheet)
    for i, (k, im) in enumerate(syms.items()):
        tw, th = 148, 148
        ew, eh = im.size
        s = min(tw / ew, th / eh)
        r = im.resize((max(1, int(ew * s)), max(1, int(eh * s))), Image.LANCZOS)
        sheet.paste(r, (i * 180 + (180 - r.width) // 2, 32 + (164 - r.height) // 2), r)
        d.text((i * 180 + 10, 8), k, fill=(255, 255, 255, 255))
    sheet.convert("RGB").save(PREVIEW_DIR / "foc_extracted_symbols.png")
    print("SAVED preview: foc_extracted_symbols.png")
    return syms


def make_weathered_cloth(w: int, h: int, rgb: tuple[int, int, int], seed: int = 0) -> Image.Image:
    rng = np.random.default_rng(seed)
    xs = np.linspace(-1, 1, w)[None, :]
    ys = np.linspace(0, 1, h)[:, None]
    folds = 0.88 + 0.12 * np.cos(xs * np.pi * 4.5) * (0.4 + 0.6 * ys)
    vign = 1.0 - 0.14 * (xs ** 2) - 0.08 * ((ys - 0.45) ** 2)
    noise = rng.normal(1.0, 0.045, (h, w)).astype(np.float32)
    shade = np.clip(folds * vign * noise, 0.55, 1.15)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = np.clip(rgb[0] * shade, 0, 232).astype(np.uint8)
    arr[:, :, 1] = np.clip(rgb[1] * shade, 0, 228).astype(np.uint8)
    arr[:, :, 2] = np.clip(rgb[2] * shade, 0, 222).astype(np.uint8)
    arr[:, :, 3] = 255
    return Image.fromarray(arr, mode="RGBA")


def paint_masked(
    im: Image.Image,
    box: tuple[int, int, int, int],
    mask: np.ndarray,
    rgb: tuple[int, int, int],
    emblem: Image.Image | None = None,
    pad: float = 0.14,
    seed: int = 0,
    blend_lum: bool = False,
) -> Image.Image:
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    cloth = np.array(make_weathered_cloth(bw, bh, rgb, seed=seed), dtype=np.float32)
    arr = np.array(im, dtype=np.float32)
    sub = arr[y1:y2, x1:x2]
    if blend_lum:
        bl = 0.299 * sub[:, :, 0] + 0.587 * sub[:, :, 1] + 0.114 * sub[:, :, 2]
        mv = max(float(bl[mask].mean()) if mask.any() else 1.0, 1.0)
        ss = np.clip(0.76 + 0.24 * (bl / mv), 0.66, 1.18)[:, :, None]
        cloth[:, :, :3] = np.clip(cloth[:, :, :3] * ss, 0, 232)
    sub[mask, :3] = cloth[mask, :3]
    arr[y1:y2, x1:x2] = sub
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    if emblem is not None:
        tw = max(1, int(bw * (1 - 2 * pad)))
        th = max(1, int(bh * (1 - 2 * pad)))
        ew, eh = emblem.size
        s = min(tw / ew, th / eh)
        nw, nh = max(1, int(ew * s)), max(1, int(eh * s))
        er = emblem.resize((nw, nh), Image.LANCZOS)
        ec = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ec.paste(er, ((bw - nw) // 2, (bh - nh) // 2), er)
        ea = np.array(ec, dtype=np.float32)
        ea[~mask, 3] = 0
        e_clip = Image.fromarray(ea.astype(np.uint8), mode="RGBA")
        out_arr = np.array(out, dtype=np.uint8)
        sub_im = Image.fromarray(out_arr[y1:y2, x1:x2], mode="RGBA")
        sub_im.alpha_composite(e_clip)
        out_arr[y1:y2, x1:x2] = np.array(sub_im, dtype=np.uint8)
        out = Image.fromarray(out_arr, mode="RGBA")
    return out


def shield_mask_from_bg(im: Image.Image, box: tuple[int, int, int, int], tol: float = 20.0) -> np.ndarray:
    arr = np.array(im.crop(box), dtype=np.float32)
    h, w, _ = arr.shape
    corners = np.array([arr[0, 0, :3], arr[0, -1, :3], arr[-1, 0, :3], arr[-1, -1, :3]])
    bg_col = np.median(corners, axis=0)
    dist = np.linalg.norm(arr[:, :, :3] - bg_col[None, None, :], axis=2)
    cand = (dist < tol) | (arr[:, :, 3] < 80)
    ext = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        q.append((0, x)); q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0)); q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        if cy < 0 or cy >= h or cx < 0 or cx >= w or ext[cy, cx]:
            continue
        if not cand[cy, cx]:
            continue
        ext[cy, cx] = True
        q.append((cy + 1, cx)); q.append((cy - 1, cx))
        q.append((cy, cx + 1)); q.append((cy, cx - 1))
    return ~ext


def save_compare(name: str, before: Image.Image, after: Image.Image, size=(512, 512)):
    w, h = size
    c = Image.new("RGB", (w * 2 + 12, h + 28), (28, 28, 28))
    d = ImageDraw.Draw(c)
    c.paste(before.convert("RGB").resize(size, Image.LANCZOS), (0, 28))
    c.paste(after.convert("RGB").resize(size, Image.LANCZOS), (w + 12, 28))
    d.text((8, 7), f"ANTES: {name}", fill=(255, 190, 190))
    d.text((w + 20, 7), f"DESPUES: {name} (FoC 2.0 heraldry)", fill=(190, 255, 190))
    p = PREVIEW_DIR / f"{name}_foc_compare.png"
    c.save(p)
    print(f"PREVIEW {p}")


def main():
    syms = load_foc_symbols()
    CRIMSON = (148, 26, 28)
    DEEP_RED = (132, 22, 24)
    ROYAL_BLUE = (30, 56, 112)
    hdr_1024, _ = load_tex_abs(DATA / r"unit_models\_Units\poland\textures\pol_northern_flag.texture")

    # 1) Polish Mounted Crossbowmen — exact Hungarian shield replaced with Piast Eagle
    _, hmc = load_tex_abs(DATA / r"unit_models\_units\hungary\textures\hungarian_mounted_crossbowmen.texture")
    pmc = hmc.copy()
    sbox = (608, 338, 720, 464)
    sd = Image.new("L", (sbox[2] - sbox[0], sbox[3] - sbox[1]), 0)
    bw, bh = sd.size
    ImageDraw.Draw(sd).polygon(
        [(6, 6), (bw - 6, 6), (bw - 6, int(bh * 0.54)), (bw // 2, bh - 4), (6, int(bh * 0.54))],
        fill=255,
    )
    pmc = paint_masked(pmc, sbox, np.array(sd) > 128, CRIMSON, emblem=syms["piast_eagle"], pad=0.14, seed=1)
    save_tex(r"unit_models\_Units\poland\textures\polish_mounted_crossbowmen.texture", hdr_1024, pmc)
    save_compare("polish_mounted_crossbowmen", hmc, pmc)

    # 2) Polish Austrian Heavy Crossbowmen — exact Bohemian badge replaced with Piast Eagle
    _, bhx = load_tex_abs(DATA / r"unit_models\_Units\bohemia\textures\heavy_crossbowmen.texture")
    phx = bhx.copy()
    bbox = (500, 738, 548, 792)
    bd = Image.new("L", (bbox[2] - bbox[0], bbox[3] - bbox[1]), 0)
    bw2, bh2 = bd.size
    ImageDraw.Draw(bd).polygon(
        [(3, 3), (bw2 - 3, 3), (bw2 - 3, int(bh2 * 0.58)), (bw2 // 2, bh2 - 2), (3, int(bh2 * 0.58))],
        fill=255,
    )
    phx = paint_masked(phx, bbox, np.array(bd) > 128, CRIMSON, emblem=syms["piast_eagle"], pad=0.10, seed=2)
    save_tex(r"unit_models\_Units\poland\textures\pol_austrian_heavy_crossbowmen.texture", hdr_1024, phx)
    save_compare("pol_austrian_heavy_crossbowmen", bhx, phx)

    # 3) Polish Pavise Crossbowmen surcoat — crimson + Piast Eagle
    _, bpx = load_tex_abs(DATA / r"unit_models\_Units\bohemia\textures\bohemian_pavise_crossbowmen.texture")
    ppx = bpx.copy()
    sf = (0, 695, 200, 955)
    sb = (200, 695, 405, 955)
    mf = shield_mask_from_bg(ppx, sf, tol=24.0)
    mb = shield_mask_from_bg(ppx, sb, tol=24.0)
    mf[168:192, :] = False
    mb[168:192, :] = False
    ppx = paint_masked(ppx, sf, mf, CRIMSON, emblem=syms["piast_eagle"], pad=0.18, seed=3, blend_lum=True)
    ppx = paint_masked(ppx, sb, mb, CRIMSON, seed=4, blend_lum=True)
    save_tex(r"unit_models\_Units\poland\textures\pol_pavise_crossbowmen.texture", hdr_1024, ppx)
    save_compare("pol_pavise_crossbowmen", bpx, ppx)

    # 4) Polish Pavise Crossbowmen shields — 6 DISTINCT FoC 2.0 Polish/Kraków/Jagellonian symbols!
    _, bpa = load_tex_abs(DATA / r"unit_models\_Units\bohemia\attachments\bohemian_pavise_crossbow_att.texture")
    ppa = bpa.copy()
    pavises = [
        ((2, 2, 150, 290), CRIMSON, "piast_eagle", 11),      # Orzeł Biały
        ((154, 2, 302, 290), ROYAL_BLUE, "jagiello_cross", 12),  # Jagiellonian Double Cross
        ((2, 298, 150, 552), DEEP_RED, "topor", 13),         # Topór (battle-axe)
        ((154, 298, 302, 552), CRIMSON, "lis_arrow", 14),    # Lis / Kościesza (arrow)
    ]
    for (x1, y1, x2, y2), col, key, sd_ in pavises:
        pm = np.ones((y2 - y1, x2 - x1), dtype=bool)
        ppa = paint_masked(ppa, (x1, y1, x2, y2), pm, col, emblem=syms[key], pad=0.14, seed=sd_)

    ovals = [
        ((486, 392, 694, 650), CRIMSON, "vytis", 21),        # Pogonia / Vytis
        ((718, 392, 916, 650), ROYAL_BLUE, "golden_sun", 22),  # Podolia / Przemyśl Golden Sun
    ]
    for (x1, y1, x2, y2), col, key, sd_ in ovals:
        ow, oh = x2 - x1, y2 - y1
        om_im = Image.new("L", (ow, oh), 0)
        ImageDraw.Draw(om_im).ellipse((14, 14, ow - 14, oh - 14), fill=255)
        ppa = paint_masked(ppa, (x1, y1, x2, y2), np.array(om_im) > 128, col, emblem=syms[key], pad=0.18, seed=sd_)
    save_tex(r"unit_models\_Units\poland\attachments\pol_pavise_crossbow_att.texture", hdr_1024, ppa)
    save_compare("pol_pavise_crossbow_att", bpa, ppa)

    # 5) Polish Feudal Knights — rich variety of authentic FoC 2.0 Polish symbols!
    hdr_pk, pk_before = load_tex_abs(DATA / r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture")
    pk = pk_before.copy()

    # 3 distinct Tabards (front + back + waist trim):
    tabards = [
        ((0, 610, 195, 795), CRIMSON, "piast_eagle", 31),
        ((195, 610, 390, 795), CRIMSON, "piast_eagle", 32),
        ((395, 728, 495, 795), CRIMSON, None, 33),
        ((0, 800, 175, 1024), ROYAL_BLUE, "jagiello_cross", 34),
        ((175, 800, 345, 1024), ROYAL_BLUE, "jagiello_cross", 35),
        ((345, 830, 535, 1024), DEEP_RED, "topor", 36),
        ((535, 830, 725, 1024), DEEP_RED, "topor", 37),
        ((725, 932, 875, 1024), DEEP_RED, None, 38),
    ]
    for box, col, key, sd_ in tabards:
        tm = shield_mask_from_bg(pk, box, tol=20.0)
        pk = paint_masked(pk, box, tm, col, emblem=(syms[key] if key else None), pad=0.22, seed=sd_)

    # 4 distinct Lance Pennons:
    pennons = [
        ((1430, 385, 1525, 645), ROYAL_BLUE, "jagiello_cross", 41),
        ((1545, 420, 1650, 665), CRIMSON, "piast_eagle", 42),
        ((1430, 645, 1685, 745), CRIMSON, "vytis", 43),
        ((900, 760, 1005, 1024), DEEP_RED, "lis_arrow", 44),
    ]
    for box, col, key, sd_ in pennons:
        pm = shield_mask_from_bg(pk, box, tol=20.0)
        pk = paint_masked(pk, box, pm, col, emblem=syms[key], pad=0.20, seed=sd_)

    # 5 DISTINCT Heater Shields (zero repeated emblem!):
    shields = [
        ((1022, 488, 1222, 742), CRIMSON, "piast_eagle", 51),      # Orzeł Biały
        ((1232, 488, 1425, 742), ROYAL_BLUE, "jagiello_cross", 52),# Jagiellonian Double Cross
        ((1014, 750, 1216, 1020), DEEP_RED, "topor", 53),          # Topór
        ((1224, 750, 1422, 1020), CRIMSON, "vytis", 54),           # Pogonia / Vytis
        ((1428, 750, 1626, 1020), ROYAL_BLUE, "golden_sun", 55),   # Golden Sun (Podolia)
    ]
    for (sx1, sy1, sx2, sy2), col, key, sd_ in shields:
        sw, sh = sx2 - sx1, sy2 - sy1
        sm_im = Image.new("L", (sw, sh), 0)
        ImageDraw.Draw(sm_im).polygon(
            [(6, 4), (sw - 6, 4), (sw - 6, int(sh * 0.45)), (sw // 2, sh - 4), (6, int(sh * 0.45))],
            fill=255,
        )
        pk = paint_masked(pk, (sx1, sy1, sx2, sy2), np.array(sm_im) > 128, col, emblem=syms[key], pad=0.14, seed=sd_)

    save_tex(r"unit_models\_Units\poland\textures\polish_feudal_knights_ug1.texture", hdr_pk, pk)
    save_compare("polish_feudal_knights_ug1", pk_before, pk, size=(640, 320))
    print("\nALL FOC 2.0 HERALDRY TEXTURES COMPLETE!")


if __name__ == "__main__":
    main()
