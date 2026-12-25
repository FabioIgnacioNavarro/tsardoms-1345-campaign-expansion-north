"""Craft `poland_royal_barded_horse.texture` (1024x1024, exact UV of `bohemia_royal_barded_horse.texture`)
with 4 distinct, seamless 1345 Polish heraldic horse caparisons:
  - Slot 1 (top-right, crimson pleated):     Crowned Piast Eagle (surgical lion-only inpainting — zero patches!)
  - Slot 2 (bottom-left, crimson & black):   Poraj white rose with painterly shading (zero square box!)
  - Slot 3 (bottom-middle, quilted red/gold): Odrowaz / Kosciesza (0.0px aligned FoC 2.0 UV transplant)
  - Slot 4 (bottom-right, royal blue):       Zadora fire-breathing lion (0.0px aligned FoC 2.0 UV transplant)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import rebuild_poland_heraldry_v5 as v5

DATA = v5.DATA
FOC_MOUNT = Path(
    r"D:\Games\Medieval II - Total War\mods\Fall_of_Constantinople_2.0\data\unit_models\Mounts\Barded_Horse\textures\poland_barded_horse.texture"
)
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\1f047494-9e68-4d53-a5bc-054033aba1ed\scratch\previews"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def inpaint_horizontal_vertical(arr: np.ndarray, mask: np.ndarray, vertical_weight: float = 0.65) -> np.ndarray:
    """Seamlessly inpaint pixels where `mask` is True by blending linear interpolation
    from clean left/right and top/bottom neighbors — zero rectangular seams, preserves cloth pleats!"""
    out = arr.copy().astype(np.float32)
    h, w, _ = out.shape

    # Vertical interpolation (great for vertical cloth pleats!)
    vert = out.copy()
    for c in range(w):
        col_m = mask[:, c]
        if not np.any(col_m):
            continue
        good = np.where(~col_m)[0]
        if len(good) == 0:
            continue
        bad = np.where(col_m)[0]
        for ch in range(3):
            vert[bad, c, ch] = np.interp(bad, good, out[good, c, ch])

    # Horizontal interpolation (great for smooth fabric folds!)
    horiz = out.copy()
    for r in range(h):
        row_m = mask[r, :]
        if not np.any(row_m):
            continue
        good = np.where(~row_m)[0]
        if len(good) == 0:
            continue
        bad = np.where(row_m)[0]
        for ch in range(3):
            horiz[r, bad, ch] = np.interp(bad, good, out[r, good, ch])

    blended = vert * vertical_weight + horiz * (1.0 - vertical_weight)
    out[mask, :3] = blended[mask, :3]
    return np.clip(out, 0, 255).astype(np.uint8)


def make_painterly_poraj_rose(size: int = 256, seed: int = 42) -> Image.Image:
    """Craft a rich, hand-painted medieval heraldic Poraj rose (5 shaded off-white petals,
    painterly radial gradients, soft antique outline, 5 dark-green barbed sepals, aged gold center,
    and subtle cloth/paint weathering so it matches Tsardoms/FoC hand-painted art)."""
    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = size / 2.0

    # 1) 5 subtle dark-green barbed sepals
    for k in range(5):
        ang = -math.pi / 2 + math.pi / 5 + k * (2 * math.pi / 5)
        pts = [
            (cx + size * 0.15 * math.cos(ang - 0.22), cy + size * 0.15 * math.sin(ang - 0.22)),
            (cx + size * 0.42 * math.cos(ang), cy + size * 0.42 * math.sin(ang)),
            (cx + size * 0.15 * math.cos(ang + 0.22), cy + size * 0.15 * math.sin(ang + 0.22)),
        ]
        d.polygon(pts, fill=(46, 86, 40, 255), outline=(26, 38, 22, 255), width=2)

    # 2) 5 layered antique-white scalloped petals with painterly radial shading
    base_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bd = ImageDraw.Draw(base_layer)
    for k in range(5):
        ang = -math.pi / 2 + k * (2 * math.pi / 5)
        pts = []
        for i in range(29):
            t = (i / 28.0) * 2.0 - 1.0
            a = ang + t * 0.56
            dimple = 1.0 - 0.11 * math.exp(-((t * 3.6) ** 2))
            rad = max(size * 0.10, size * 0.42 * math.cos(t * 1.12) * dimple)
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        pts.append((cx, cy))
        bd.polygon(pts, fill=(214, 206, 192, 255), outline=(64, 52, 46, 255), width=3)

    # Apply radial painterly shading + subtle brushstroke grain to the white petals
    p_arr = np.array(base_layer, dtype=np.float32)
    yy, xx = np.mgrid[0:size, 0:size]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size * 0.44)
    # Brighter near mid-petal, gently shaded near center & outer rim
    rad_shade = 1.06 - 0.26 * ((dist - 0.62) ** 2) - 0.12 * np.clip(1.0 - dist * 2.2, 0, 1)
    # Soft painterly brush mottling
    mottle = rng.normal(1.0, 0.06, (size // 8, size // 8)).astype(np.float32)
    mottle_im = Image.fromarray(np.clip(mottle * 128, 0, 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
    mottle_f = np.array(mottle_im, dtype=np.float32) / 128.0
    mask_p = p_arr[:, :, 3] > 128
    # Keep dark outlines dark, shade bright petal interior
    is_petal_in = mask_p & (p_arr[:, :, 0] > 120)
    shade = np.clip(rad_shade * mottle_f, 0.72, 1.12)
    p_arr[is_petal_in, :3] = np.clip(p_arr[is_petal_in, :3] * shade[is_petal_in, None], 0, 232)

    im.alpha_composite(Image.fromarray(p_arr.astype(np.uint8), mode="RGBA"))
    d = ImageDraw.Draw(im)

    # 3) Soft inner petal crease lines (gives depth without harsh cartoon lines)
    for k in range(5):
        ang = -math.pi / 2 + math.pi / 5 + k * (2 * math.pi / 5)
        d.line(
            [(cx + size * 0.12 * math.cos(ang), cy + size * 0.12 * math.sin(ang)),
             (cx + size * 0.28 * math.cos(ang), cy + size * 0.28 * math.sin(ang))],
            fill=(88, 76, 66, 210), width=2,
        )

    # 4) Aged gold seeded center
    r_c = size * 0.125
    d.ellipse((cx - r_c, cy - r_c, cx + r_c, cy + r_c), fill=(198, 152, 46, 255), outline=(84, 58, 18, 255), width=3)
    for k in range(5):
        ang = -math.pi / 2 + k * (2 * math.pi / 5)
        sx = cx + size * 0.065 * math.cos(ang)
        sy = cy + size * 0.065 * math.sin(ang)
        d.ellipse((sx - 3.5, sy - 3.5, sx + 3.5, sy + 3.5), fill=(134, 94, 22, 255))
    d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(224, 184, 72, 255))

    # Slight 0.6px blur for painted-on-cloth softness
    im = im.filter(ImageFilter.GaussianBlur(radius=0.5))
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def stamp_modulated(base: Image.Image, emblem: Image.Image, center: tuple[int, int], max_wh: tuple[int, int], brightness: float = 0.90) -> Image.Image:
    out = base.copy()
    ew, eh = emblem.size
    s = min(max_wh[0] / ew, max_wh[1] / eh)
    nw, nh = max(1, int(ew * s)), max(1, int(eh * s))
    er = emblem.resize((nw, nh), Image.LANCZOS)
    x0, y0 = center[0] - nw // 2, center[1] - nh // 2
    ea = np.array(er, dtype=np.float32)
    ba = np.array(out.crop((x0, y0, x0 + nw, y0 + nh)), dtype=np.float32)
    blum = 0.299 * ba[:, :, 0] + 0.587 * ba[:, :, 1] + 0.114 * ba[:, :, 2]
    med = max(25.0, float(np.median(blum)))
    mod = np.clip((blum / med) * 0.35 + 0.65, 0.68, 1.12)
    ea[:, :, :3] = np.clip(ea[:, :, :3] * brightness * mod[:, :, None], 0, 230)
    out.alpha_composite(Image.fromarray(ea.astype(np.uint8), mode="RGBA"), (x0, y0))
    return out


def dilate_mask(m: np.ndarray, iters: int = 2) -> np.ndarray:
    out = m.copy()
    for _ in range(iters):
        p = np.pad(out, 1, mode="constant", constant_values=False)
        out = (
            p[:-2, :-2] | p[:-2, 1:-1] | p[:-2, 2:]
            | p[1:-1, :-2] | p[1:-1, 1:-1] | p[1:-1, 2:]
            | p[2:, :-2] | p[2:, 1:-1] | p[2:, 2:]
        )
    return out


def craft_royal_barded_horse():
    syms = v5.extract_foc_symbols()
    poraj = make_painterly_poraj_rose(256)
    # Save standalone transparent RGBA PNG asset for reuse & inspection
    poraj_path = PREVIEW_DIR / "poraj_rose_transparent.png"
    poraj.save(poraj_path)
    print(f"SAVED standalone transparent emblem: {poraj_path} ({poraj.size}, mode={poraj.mode})")

    hdr, boh = v5.load_tex_abs(DATA / r"unit_models\Mounts\Barded_Horse\textures\bohemia_royal_barded_horse.texture")
    _, foc = v5.load_tex_abs(FOC_MOUNT)
    out = boh.copy()

    # ------------------------------------------------------------------
    # SLOT 3 & SLOT 4: EXACT 0.0px aligned FoC 2.0 UV transplants
    # ------------------------------------------------------------------
    out.paste(foc.crop((1362, 384, 1698, 768)), (336, 384))
    out.paste(boh.crop((336, 384, 422, 438)), (336, 384))
    out.paste(foc.crop((1698, 384, 2034, 768)), (672, 384))

    # ------------------------------------------------------------------
    # SLOT 1 (top-right, crimson pleated): SURGICAL lion-only inpainting!
    # Preserves 100% of original pleated crimson cloth & shadows — ZERO rectangular patches!
    # ------------------------------------------------------------------
    arr = np.array(out, dtype=np.uint8)
    lion_boxes = [
        (626, 108, 696, 186),  # Top-left flank
        (768, 108, 838, 186),  # Top-right flank
        (574, 292, 646, 370),  # Bot-left flank
        (718, 292, 790, 370),  # Bot-right flank
    ]
    for bx1, by1, bx2, by2 in lion_boxes:
        sub = arr[by1:by2, bx1:bx2].astype(np.float32)
        r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
        # Clean crimson cloth has R >> G and R >> B (G < 38, B < 38).
        # White/grey/gold lion & its dark outline have either G >= 38, B >= 38, or (R - G) < 35!
        is_lion = (g >= 36) | (b >= 36) | ((r - g) < 34)
        # Keep extreme bottom dark hem untouched if needed
        is_lion = dilate_mask(is_lion, iters=2)
        arr[by1:by2, bx1:bx2] = inpaint_horizontal_vertical(arr[by1:by2, bx1:bx2], is_lion, vertical_weight=0.80)

    out = Image.fromarray(arr, mode="RGBA")
    for cx, cy in [(660, 146), (802, 146), (610, 332), (754, 332)]:
        out = stamp_modulated(out, syms["piast_eagle"], (cx, cy), (64, 68), brightness=0.89)

    # ------------------------------------------------------------------
    # SLOT 2 (bottom-left, x=0..336, y=496..880): SEAMLESS Crimson + Painterly Poraj Rose!
    # ZERO rectangular patch! First surgically inpaint the 2 black imperial eagles on the
    # yellow cloth itself, THEN smoothly recolor ALL yellow cloth to rich royal crimson!
    # ------------------------------------------------------------------
    arr = np.array(out, dtype=np.uint8)
    # Surgically erase ONLY the two black/red imperial eagles strictly BELOW the diagonal dentated straps!
    # Eagle 1: x=102..172, y=596..676 | Eagle 2: x=190..260, y=786..868 (zero contact with diagonal straps!)
    for bx1, by1, bx2, by2 in [(102, 596, 172, 676), (190, 786, 260, 868)]:
        sub = arr[by1:by2, bx1:bx2].astype(np.float32)
        r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
        is_eagle = (g < 88) | (r < 115) | ((r - g) > 55)
        is_eagle = dilate_mask(is_eagle, iters=2)
        arr[by1:by2, bx1:bx2] = inpaint_horizontal_vertical(arr[by1:by2, bx1:bx2], is_eagle, vertical_weight=0.55)

    # Protect steel chanfrons, their surrounding leather/padding margins, saddlecloths, and leather reins!
    sub_f = arr[496:880, 0:336].astype(np.float32)
    r, g, b = sub_f[:, :, 0], sub_f[:, :, 1], sub_f[:, :, 2]
    hh, ww = r.shape
    prot = np.zeros((hh, ww), dtype=bool)
    prot[0:76, 0:78] = True                                 # top-left steel chanfron & padding
    prot[186:266, 272:336] = True                           # bottom-right steel chanfron & padding
    prot[48:118, 174:236] = True                            # top saddlecloth
    prot[228:304, 124:186] = True                           # bottom saddlecloth
    prot[74:214, 0:76] = True                               # left red/leather border & reins
    prot[265:384, 272:336] = True                           # bottom-right dark padding outside cloth

    # Only recolor genuine bright yellow caparison cloth (never dark brown/black straps or reins!)
    is_yellow = (~prot) & (r > 105) & (g > 82) & (b < 88) & ((r - b) > 35)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sub_f[is_yellow, 0] = np.clip(lum[is_yellow] * 0.96 + 6, 26, 162)
    sub_f[is_yellow, 1] = np.clip(lum[is_yellow] * 0.18, 8, 34)
    sub_f[is_yellow, 2] = np.clip(lum[is_yellow] * 0.19, 10, 36)
    arr[496:880, 0:336] = sub_f.astype(np.uint8)
    out = Image.fromarray(arr, mode="RGBA")

    # Composite transparent RGBA Poraj white rose cleanly below the diagonal straps!
    out = stamp_modulated(out, poraj, (136, 636), (62, 62), brightness=0.92)
    out = stamp_modulated(out, poraj, (226, 826), (62, 62), brightness=0.92)

    rel_out = r"unit_models\Mounts\Barded_Horse\textures\poland_royal_barded_horse.texture"
    v5.save_tex(rel_out, hdr, out)

    # Save 1:1 Bohemia vs Poraj side-by-side comparison so every rein/strap is visibly preserved!
    b_s2 = boh.convert("RGB").crop((0, 496, 336, 880))
    p_s2 = out.convert("RGB").crop((0, 496, 336, 880))
    comp = Image.new("RGB", (336 * 2 + 24, 384 + 32), (24, 24, 28))
    cd = ImageDraw.Draw(comp)
    comp.paste(b_s2, (8, 24))
    comp.paste(p_s2, (352, 24))
    cd.text((8, 4), "Bohemia original (referencia de riendas/testera)", fill=(230, 210, 140))
    cd.text((352, 4), "Polonia Poraj (riendas/testera intactas)", fill=(160, 240, 160))
    comp.save(PREVIEW_DIR / "slot2_boh_vs_poraj_1to1.png")

    # Save 1:1 zoomed previews of Slot 1 & Slot 2 + 4-slot showcase!
    out.convert("RGB").crop((520, 0, 880, 384)).save(PREVIEW_DIR / "slot1_piast_1to1.png")
    out.convert("RGB").crop((0, 496, 336, 880)).save(PREVIEW_DIR / "slot2_poraj_1to1.png")

    s1 = out.convert("RGB").crop((520, 0, 880, 384))
    s2 = out.convert("RGB").crop((0, 496, 336, 880))
    s3 = out.convert("RGB").crop((336, 384, 672, 768))
    s4 = out.convert("RGB").crop((672, 384, 1008, 768))
    w, h = 360, 384
    grid = Image.new("RGB", (w * 2 + 24, h * 2 + 64), (24, 24, 28))
    d = ImageDraw.Draw(grid)
    for col, row, lbl, im in [
        (0, 0, "1. Casa Piast (Aguila coronada)", s1),
        (1, 0, "2. Casa Poraj (Rosa blanca / carmesi)", s2),
        (0, 1, "3. Odrowaz / Kosciesza (FoC 2.0)", s3),
        (1, 1, "4. Zadora (Leon de fuego, FoC 2.0)", s4),
    ]:
        ox = 8 + col * (w + 8)
        oy = 28 + row * (h + 28)
        grid.paste(im.resize((w, h), Image.LANCZOS), (ox, oy))
        d.text((ox, oy - 20), lbl, fill=(240, 225, 130))
    grid.save(PREVIEW_DIR / "poland_royal_barded_horse_4slots.png")
    print("SAVED slot1_piast_1to1.png, slot2_poraj_1to1.png, poland_royal_barded_horse_4slots.png")


if __name__ == "__main__":
    craft_royal_barded_horse()
