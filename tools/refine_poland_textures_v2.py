"""Regenerate the 5 custom Polish battle textures with a clean standalone Piast eagle
(NO metallic UI medallion!) and pixel-exact heraldic masks (zero rectangle bleed!).

Updates:
  1. polish_mounted_crossbowmen.texture
  2. pol_austrian_heavy_crossbowmen.texture
  3. pol_pavise_crossbowmen.texture
  4. pol_pavise_crossbow_att.texture
  5. polish_feudal_knights_ug1.texture
"""
from __future__ import annotations

import io
import struct
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

DATA = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0\data")
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\730040da-419f-4617-ba5c-f4ff37db7b9a\scratch\previews"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def load_tex(rel: str) -> tuple[bytes, Image.Image]:
    raw = (DATA / rel).read_bytes()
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


def extract_clean_eagle() -> Image.Image:
    """Extract the crisp standalone crowned white Piast eagle from polish_flag_att.texture
    (the large royal crimson banner at x=535..1005, y=420..715 — NO circular ring!)."""
    _, pf = load_tex(r"unit_models\_Units\poland\attachments\polish_flag_att.texture")
    crop = pf.crop((615, 435, 920, 705)).convert("RGBA")
    arr = np.array(crop, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    # Red banner background has strong R >> G and R >> B; eagle is white/grey/gold/black outline
    is_red_bg = (r > g + 32) & (r > b + 32) & (r > 48)
    # Flood-fill red background from borders so the tiny red tongue/beak inside stays intact
    h, w = r.shape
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
        if not is_red_bg[cy, cx]:
            continue
        bg[cy, cx] = True
        q.append((cy + 1, cx)); q.append((cy - 1, cx))
        q.append((cy, cx + 1)); q.append((cy, cx - 1))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    # Also remove subtle dark red fringe pixels immediately adjacent to bg
    fringe = (~bg) & (r > g + 45) & (r > b + 45)
    alpha[fringe] = 0
    arr[:, :, 3] = alpha
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    bb = out.getbbox()
    out = out.crop(bb) if bb else out
    out.save(PREVIEW_DIR / "clean_piast_eagle.png")
    print(f"EXTRACTED clean Piast eagle: {out.size}")
    return out


def make_weathered_cloth(w: int, h: int, rgb: tuple[int, int, int], seed: int = 0) -> Image.Image:
    """Create a realistic weathered medieval cloth texture of size (w, h) with subtle grain & folds."""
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


def paint_region_from_mask(
    im: Image.Image,
    box: tuple[int, int, int, int],
    mask: np.ndarray,
    rgb: tuple[int, int, int],
    white_half: str | None = None,
    eagle: Image.Image | None = None,
    eagle_pad: float = 0.12,
    seed: int = 0,
    blend_lum: bool = True,
) -> Image.Image:
    """Paint weathered crimson (optionally parted white) strictly inside mask, then stamp eagle."""
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    cloth = np.array(make_weathered_cloth(bw, bh, rgb, seed=seed), dtype=np.float32)
    if white_half == "left":
        w_cloth = np.array(make_weathered_cloth(bw, bh, (206, 202, 194), seed=seed + 7), dtype=np.float32)
        cloth[:, : bw // 2] = w_cloth[:, : bw // 2]
    elif white_half == "right":
        w_cloth = np.array(make_weathered_cloth(bw, bh, (206, 202, 194), seed=seed + 7), dtype=np.float32)
        cloth[:, bw // 2 :] = w_cloth[:, bw // 2 :]
    elif white_half == "top":
        w_cloth = np.array(make_weathered_cloth(bw, bh, (206, 202, 194), seed=seed + 7), dtype=np.float32)
        cloth[: bh // 2, :] = w_cloth[: bh // 2, :]

    arr = np.array(im, dtype=np.float32)
    sub = arr[y1:y2, x1:x2]
    if blend_lum:
        # Keep only gentle vertical fold luminance from base (avoid old emblem contrast!)
        base_lum = 0.299 * sub[:, :, 0] + 0.587 * sub[:, :, 1] + 0.114 * sub[:, :, 2]
        mval = max(float(base_lum[mask].mean()) if mask.any() else 1.0, 1.0)
        soft_shade = np.clip(0.75 + 0.25 * (base_lum / mval), 0.65, 1.18)[:, :, None]
        cloth[:, :, :3] = np.clip(cloth[:, :, :3] * soft_shade, 0, 232)

    sub[mask, :3] = cloth[mask, :3]
    arr[y1:y2, x1:x2] = sub
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    if eagle is not None:
        tw = max(1, int(bw * (1 - 2 * eagle_pad)))
        th = max(1, int(bh * (1 - 2 * eagle_pad)))
        ew, eh = eagle.size
        s = min(tw / ew, th / eh)
        nw, nh = max(1, int(ew * s)), max(1, int(eh * s))
        er = eagle.resize((nw, nh), Image.LANCZOS)
        # Paste eagle clipped strictly to mask
        e_canvas = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        e_canvas.paste(er, ((bw - nw) // 2, (bh - nh) // 2), er)
        ea = np.array(e_canvas, dtype=np.float32)
        ea[~mask, 3] = 0
        e_clipped = Image.fromarray(ea.astype(np.uint8), mode="RGBA")
        out_arr = np.array(out, dtype=np.uint8)
        sub_im = Image.fromarray(out_arr[y1:y2, x1:x2], mode="RGBA")
        sub_im.alpha_composite(e_clipped)
        out_arr[y1:y2, x1:x2] = np.array(sub_im, dtype=np.uint8)
        out = Image.fromarray(out_arr, mode="RGBA")
    return out


def shield_mask_from_bg(im: Image.Image, box: tuple[int, int, int, int], tol: float = 16.0) -> np.ndarray:
    """Flood-fill exterior flat background color from box corners to get exact shield/tabard mask."""
    x1, y1, x2, y2 = box
    arr = np.array(im.crop(box), dtype=np.float32)
    h, w, _ = arr.shape
    # Estimate flat background color from the 4 corners
    corners = np.array([arr[0, 0, :3], arr[0, -1, :3], arr[-1, 0, :3], arr[-1, -1, :3]])
    bg_col = np.median(corners, axis=0)
    dist = np.linalg.norm(arr[:, :, :3] - bg_col[None, None, :], axis=2)
    is_bg_cand = (dist < tol) | (arr[:, :, 3] < 80)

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
        if not is_bg_cand[cy, cx]:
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
    d.text((w + 20, 7), f"DESPUES: {name}", fill=(190, 255, 190))
    p = PREVIEW_DIR / f"{name}_v2_compare.png"
    c.save(p)
    print(f"PREVIEW {p}")


def main():
    eagle = extract_clean_eagle()
    hdr_1024, _ = load_tex(r"unit_models\_Units\poland\textures\pol_northern_flag.texture")

    # --- 1) Polish Mounted Crossbowmen (exact Hungarian shield replacement!) ---
    _, hmc = load_tex(r"unit_models\_units\hungary\textures\hungarian_mounted_crossbowmen.texture")
    pmc = hmc.copy()
    sbox = (610, 338, 706, 460)
    # Clean heater shield shape drawn inside sbox so edge is razor sharp
    sd = Image.new("L", (sbox[2] - sbox[0], sbox[3] - sbox[1]), 0)
    draw = ImageDraw.Draw(sd)
    bw, bh = sd.size
    draw.polygon([(6, 6), (bw - 6, 6), (bw - 6, int(bh * 0.54)), (bw // 2, bh - 4), (6, int(bh * 0.54))], fill=255)
    shield_m = np.array(sd) > 128
    pmc = paint_region_from_mask(pmc, sbox, shield_m, (152, 24, 26), eagle=eagle, eagle_pad=0.14, seed=1, blend_lum=False)
    save_tex(r"unit_models\_Units\poland\textures\polish_mounted_crossbowmen.texture", hdr_1024, pmc)
    save_compare("polish_mounted_crossbowmen", hmc, pmc)

    # --- 2) Polish Austrian Heavy Crossbowmen (clean white surcoat + small crimson Piast badge!) ---
    _, bhx = load_tex(r"unit_models\_Units\bohemia\textures\heavy_crossbowmen.texture")
    phx = bhx.copy()
    # Replace the small Bohemian lion badge at (510, 744, 539, 782)
    bbox = (500, 738, 548, 792)
    bd = Image.new("L", (bbox[2] - bbox[0], bbox[3] - bbox[1]), 0)
    bdraw = ImageDraw.Draw(bd)
    bw2, bh2 = bd.size
    bdraw.polygon([(4, 4), (bw2 - 4, 4), (bw2 - 4, bh2 * 0.58), (bw2 // 2, bh2 - 3), (4, bh2 * 0.58)], fill=255)
    phx = paint_region_from_mask(phx, bbox, np.array(bd) > 128, (156, 24, 26), eagle=eagle, eagle_pad=0.10, seed=2, blend_lum=False)
    save_tex(r"unit_models\_Units\poland\textures\pol_austrian_heavy_crossbowmen.texture", hdr_1024, phx)
    save_compare("pol_austrian_heavy_crossbowmen", bhx, phx)

    # --- 3) Polish Pavise Crossbowmen surcoat (clean flood-filled blue surcoat -> crimson + eagle!) ---
    _, bpx = load_tex(r"unit_models\_Units\bohemia\textures\bohemian_pavise_crossbowmen.texture")
    ppx = bpx.copy()
    # Front + back blue surcoat area inside (0, 695, 405, 955) — exact flood-fill away from grey bg!
    s_front = (0, 695, 200, 955)
    s_back = (200, 695, 405, 955)
    mf = shield_mask_from_bg(ppx, s_front, tol=24.0)
    mb = shield_mask_from_bg(ppx, s_back, tol=24.0)
    # Exclude the horizontal grey leather belt inside surcoat (y ~ 865..888)
    mf[168:192, :] = False
    mb[168:192, :] = False
    ppx = paint_region_from_mask(ppx, s_front, mf, (148, 26, 28), eagle=eagle, eagle_pad=0.18, seed=3, blend_lum=True)
    ppx = paint_region_from_mask(ppx, s_back, mb, (148, 26, 28), seed=4, blend_lum=True)
    save_tex(r"unit_models\_Units\poland\textures\pol_pavise_crossbowmen.texture", hdr_1024, ppx)
    save_compare("pol_pavise_crossbowmen", bpx, ppx)

    # --- 4) Polish Pavise Crossbowmen shields (EXACT coordinates, clean solid repaints!) ---
    _, bpa = load_tex(r"unit_models\_Units\bohemia\attachments\bohemian_pavise_crossbow_att.texture")
    ppa = bpa.copy()
    # 4 rectangular pavises (1024x1024 coordinates verified from pol_pavise_crossbow_att_compare.png)
    # Each pavise is a full painted wood panel:
    #   TL: (0, 0, 152, 290)
    #   TR: (152, 0, 304, 290)
    #   BL: (0, 296, 152, 588)
    #   BR: (152, 296, 304, 588)
    for idx, (px1, py1, px2, py2, wh, rgb, use_e) in enumerate([
        (2, 2, 150, 290, None, (148, 26, 28), True),
        (154, 2, 302, 290, "left", (152, 26, 28), False),
        (2, 298, 150, 552, None, (138, 24, 26), True),
        (154, 298, 302, 552, "right", (148, 26, 28), False),
    ]):
        pm = np.ones((py2 - py1, px2 - px1), dtype=bool)
        ppa = paint_region_from_mask(
            ppa, (px1, py1, px2, py2), pm, rgb, white_half=wh,
            eagle=(eagle if use_e else None), eagle_pad=0.14, seed=10 + idx, blend_lum=False,
        )
    # 2 oval Bohemian shields on the right (keep the bottom Gediminas/Polish oval!)
    for idx, (ox1, oy1, ox2, oy2, wh, rgb, use_e) in enumerate([
        (486, 392, 694, 650, None, (148, 26, 28), True),
        (718, 392, 916, 650, "left", (150, 26, 28), False),
    ]):
        ow, oh = ox2 - ox1, oy2 - oy1
        om_im = Image.new("L", (ow, oh), 0)
        ImageDraw.Draw(om_im).ellipse((14, 14, ow - 14, oh - 14), fill=255)
        om = np.array(om_im) > 128
        ppa = paint_region_from_mask(
            ppa, (ox1, oy1, ox2, oy2), om, rgb, white_half=wh,
            eagle=(eagle if use_e else None), eagle_pad=0.18, seed=20 + idx, blend_lum=False,
        )
    save_tex(r"unit_models\_Units\poland\attachments\pol_pavise_crossbow_att.texture", hdr_1024, ppa)
    save_compare("pol_pavise_crossbow_att", bpa, ppa)

    # --- 5) Polish Feudal Knights (2048x1024, clean royal crimson/white + real Piast eagle!) ---
    rel_pk = r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture"
    hdr_pk, pk_before = load_tex(rel_pk)
    pk = pk_before.copy()

    # Exact tabard masks (flood-filled away from grey/brown canvas background!)
    tabards = [
        # (box, rgb, white_half, use_eagle, seed)
        ((0, 610, 195, 795), (150, 24, 26), None, True, 31),       # Tabard 1 front
        ((195, 610, 390, 795), (150, 24, 26), None, True, 32),     # Tabard 1 back
        ((395, 728, 495, 795), (150, 24, 26), "right", False, 33), # Tabard 1 trim
        ((0, 800, 175, 1024), (146, 24, 26), "left", False, 34),   # Tabard 2 front (crimson/white)
        ((175, 800, 345, 1024), (146, 24, 26), "left", False, 35), # Tabard 2 back
        ((345, 830, 535, 1024), (142, 22, 24), None, True, 36),    # Tabard 3 front (royal eagle)
        ((535, 830, 725, 1024), (142, 22, 24), None, True, 37),    # Tabard 3 back
        ((725, 932, 875, 1024), (142, 22, 24), "left", False, 38), # Tabard 3 trim
    ]
    for tbox, rgb, wh, use_e, sd_ in tabards:
        tm = shield_mask_from_bg(pk, tbox, tol=20.0)
        pk = paint_region_from_mask(
            pk, tbox, tm, rgb, white_half=wh,
            eagle=(eagle if use_e else None), eagle_pad=0.22, seed=sd_, blend_lum=False,
        )

    # Exact lance pennons (flood-filled!)
    pennons = [
        ((1430, 385, 1525, 645), (148, 24, 26), "top", False, 41),
        ((1545, 420, 1650, 665), (148, 24, 26), None, True, 42),
        ((1430, 645, 1685, 745), (148, 24, 26), None, True, 43),
        ((900, 760, 1005, 1024), (148, 24, 26), "left", False, 44),
    ]
    for pbox, rgb, wh, use_e, sd_ in pennons:
        pm = shield_mask_from_bg(pk, pbox, tol=20.0)
        pk = paint_region_from_mask(
            pk, pbox, pm, rgb, white_half=wh,
            eagle=(eagle if use_e else None), eagle_pad=0.20, seed=sd_, blend_lum=False,
        )

    # 5 Heater Shields (exact heater shield polygons so ZERO square bleed onto background!)
    for idx, (sx1, sy1, sx2, sy2, wh, rgb, use_e) in enumerate([
        (1022, 488, 1222, 742, None, (150, 24, 26), True),
        (1232, 488, 1425, 742, "left", (150, 24, 26), False),
        (1014, 750, 1216, 1020, None, (142, 22, 24), True),
        (1224, 750, 1422, 1020, "right", (148, 24, 26), False),
        (1428, 750, 1626, 1020, None, (154, 26, 28), True),
    ]):
        sw, sh = sx2 - sx1, sy2 - sy1
        sm_im = Image.new("L", (sw, sh), 0)
        ImageDraw.Draw(sm_im).polygon(
            [(6, 4), (sw - 6, 4), (sw - 6, int(sh * 0.45)), (sw // 2, sh - 4), (6, int(sh * 0.45))],
            fill=255,
        )
        sm_ = np.array(sm_im) > 128
        pk = paint_region_from_mask(
            pk, (sx1, sy1, sx2, sy2), sm_, rgb, white_half=wh,
            eagle=(eagle if use_e else None), eagle_pad=0.14, seed=50 + idx, blend_lum=False,
        )

    save_tex(r"unit_models\_Units\poland\textures\polish_feudal_knights_ug1.texture", hdr_pk, pk)
    save_compare("polish_feudal_knights_ug1", pk_before, pk, size=(640, 320))
    print("\nALL V2 TEXTURES DONE!")


if __name__ == "__main__":
    main()
