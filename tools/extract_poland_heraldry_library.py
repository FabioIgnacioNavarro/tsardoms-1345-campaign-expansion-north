"""Extract all Polish & Lithuanian heraldic symbols from Fall_of_Constantinople_2.0 and Tsardoms-3.0
into high-fidelity, clean, transparent RGBA PNG components stored in the repository:
  D:/Games/tsardoms-1345-campaign-expansion-north/assets/heraldry/poland/

Also generates an overview contact sheet (on checkerboard background so transparency is 100% verifiable)
at:
  D:/Games/tsardoms-1345-campaign-expansion-north/assets/heraldry/poland/_OVERVIEW_ALL_SYMBOLS.png
"""
from __future__ import annotations

import io
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import craft_poland_royal_barded_horse as hcraft

TS = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0\data")
FOC = Path(r"D:\Games\Medieval II - Total War\mods\Fall_of_Constantinople_2.0\data")
OUT_DIR = Path(r"D:\Games\tsardoms-1345-campaign-expansion-north\assets\heraldry\poland")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_tex(p: Path) -> Image.Image:
    b = p.read_bytes()
    im = Image.open(io.BytesIO(b[b.find(b"DDS "):]))
    im.load()
    return im.convert("RGBA")


def flood_remove_bg(crop: Image.Image, mode: str, pad: int = 4, remove_holes: bool = True) -> Image.Image:
    """High-fidelity edge flood-fill background remover with soft fringe cleanup and tight padding."""
    arr = np.array(crop.convert("RGBA"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    h, w = r.shape

    if mode == "red":
        # Crimson banner/shield bg: strong R, low G & B (protects gold crowns/beaks where G >= 62!)
        is_bg = (r > g + 26) & (r > b + 26) & (r > 36) & (g < 60) & (b < 60)
    elif mode == "red_tight":
        is_bg = (r > g + 44) & (r > b + 44) & (r > 62) & (g < 58)
    elif mode == "red_dark":
        # Darker crimson (e.g. lithuanian_officer / poland_barded_horse)
        is_bg = (r > g + 16) & (r > b + 18) & (r > 28) & (g < 64) & (b < 58)
    elif mode == "blue":
        is_bg = (b > r + 14) & (b > g + 6) & (b > 34)
    elif mode == "blue_strict":
        is_bg = (b > r + 20) & (b > g + 8) & (b > 42)
    elif mode == "yellow":
        # Rawicz yellow/ochre field (protects red dress where R>>G and black bear where low lum)
        is_bg = (r > 90) & (g > 65) & (b < 75) & ((r - g) < 55) & ((g - b) > 25)
    elif mode == "white_grey":
        # Slepowron weathered off-white/grey shield field (keeps black raven & gold crown!)
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        is_bg = (lum > 95) & ~((r > b + 35) & (g > b + 20))
    elif mode == "red_and_gold":
        # Niesobia bicolor field (red top + yellow/gold bottom, keeps white arrow & black tail!)
        is_red = (r > g + 28) & (r > b + 28) & (r > 40) & (g < 64)
        is_gold = (r > 95) & (g > 70) & (b < 68) & ((r - b) > 35)
        is_bg = is_red | is_gold
    elif mode == "checker":
        # Wieniawa red/white checkered field (keeps dark black bull head & gold crown/ring!)
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        is_red = (r > g + 26) & (r > b + 26) & (r > 45)
        is_white = (lum > 100) & (np.abs(r - b) < 35)
        is_bg = is_red | is_white
    else:
        raise ValueError(mode)

    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        q.append((0, x)); q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0)); q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        if cy < 0 or cy >= h or cx < 0 or cx >= w or bg[cy, cx] or not is_bg[cy, cx]:
            continue
        bg[cy, cx] = True
        q.append((cy + 1, cx)); q.append((cy - 1, cx))
        q.append((cy, cx + 1)); q.append((cy, cx - 1))

    alpha = np.where(bg, 0, 255).astype(np.uint8)
    if remove_holes:
        if mode in ("red", "red_dark"):
            alpha[(~bg) & (r > g + 30) & (r > b + 32) & (r > 52) & (g < 58)] = 0
        elif mode in ("blue", "blue_strict"):
            alpha[(~bg) & (b > r + 24) & (b > 50)] = 0
        elif mode == "red_and_gold":
            alpha[(~bg) & is_bg] = 0
        elif mode == "white_grey":
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            alpha[(~bg) & (lum > 118) & ~((r > b + 35) & (g > b + 20))] = 0

    arr[:, :, 3] = alpha
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    bb = out.getbbox()
    if not bb:
        return out
    cropped = out.crop(bb)
    if pad > 0:
        canvas = Image.new("RGBA", (cropped.width + pad * 2, cropped.height + pad * 2), (0, 0, 0, 0))
        canvas.paste(cropped, (pad, pad))
        return canvas
    return cropped


def keep_main_components(im: Image.Image, min_ratio: float = 0.02, pad: int = 4) -> Image.Image:
    """Keep only connected opaque components >= min_ratio of the largest component (removes stray specks!)."""
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    fg = arr[:, :, 3] > 128
    h, w = fg.shape
    vis = np.zeros((h, w), dtype=bool)
    comps = []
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
                comps.append(pts)
    if not comps:
        return im
    max_sz = max(len(c) for c in comps)
    keep = np.zeros((h, w), dtype=bool)
    for c in comps:
        if len(c) >= max(12, int(max_sz * min_ratio)):
            for cy, cx in c:
                keep[cy, cx] = True
    arr[~keep, 3] = 0
    out = Image.fromarray(arr, mode="RGBA")
    bb = out.getbbox()
    if not bb:
        return out
    cr = out.crop(bb)
    canvas = Image.new("RGBA", (cr.width + pad * 2, cr.height + pad * 2), (0, 0, 0, 0))
    canvas.paste(cr, (pad, pad))
    return canvas


def main():
    foc_flag = load_tex(FOC / r"unit_models\_Units\poland\attachments\polish_flag_att.texture")
    foc_krak = load_tex(FOC / r"unit_models\_Units\poland\attachments\krakow_banner_att.texture")
    foc_horse = load_tex(FOC / r"unit_models\Mounts\Barded_Horse\textures\poland_barded_horse.texture")
    ts_lit = load_tex(TS / r"unit_models\_Units\poland\attachments\lithuanian_officer_att.texture")
    ts_pk1 = load_tex(TS / r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture")
    ts_pk2 = load_tex(TS / r"unit_models\_Units\mercs\attachments\polish_knights_ug2_att.texture")

    # 1. Extract all 20 high-fidelity Polish & Lithuanian symbols
    extracted: list[tuple[str, str, str, Image.Image]] = []

    def add(fname: str, title: str, src: str, im: Image.Image):
        im.save(OUT_DIR / f"{fname}.png")
        extracted.append((fname, title, src, im))
        print(f"  SAVED {fname}.png ({im.width}x{im.height}) <- {src}")

    # --- From FoC 2.0: polish_flag_att.texture ---
    add("01_piast_eagle_royal", "Aguila Piast Real", "FoC polish_flag_att",
        flood_remove_bg(foc_flag.crop((618, 404, 906, 700)), "red"))
    add("02_piast_eagle_gold_trim", "Aguila Piast (bandas doradas)", "FoC polish_flag_att",
        flood_remove_bg(foc_flag.crop((535, 730, 745, 995)), "red"))
    add("03_jagiellonian_cross", "Cruz Jagellon", "FoC polish_flag_att",
        flood_remove_bg(foc_flag.crop((74, 504, 198, 672)), "blue"))
    add("04_vytis_white", "Vytis / Pogonia (blanco)", "FoC polish_flag_att",
        flood_remove_bg(foc_flag.crop((24, 250, 206, 464)), "red"))

    # --- From FoC 2.0: krakow_banner_att.texture ---
    add("05_topor_axe", "Casa Topor (hacha)", "FoC krakow_banner_att",
        flood_remove_bg(foc_krak.crop((312, 868, 396, 976)), "red_tight"))
    lis = flood_remove_bg(foc_krak.crop((160, 848, 268, 982)), "red")
    la = np.array(lis); la[:22, :38, 3] = 0
    add("06_lis_arrow", "Casa Lis (flecha doble)", "FoC krakow_banner_att", Image.fromarray(la, "RGBA"))
    sun = flood_remove_bg(foc_krak.crop((18, 648, 128, 778)), "blue")
    gs = np.array(sun); gs[:32, :30, 3] = 0; gs[:, -10:, 3] = 0
    add("07_podolia_sun", "Sol de Podolia", "FoC krakow_banner_att", Image.fromarray(gs, "RGBA"))

    # --- From FoC 2.0: poland_barded_horse.texture ---
    add("08_odrowaz_arrow", "Casa Odrowaz", "FoC poland_barded_horse",
        keep_main_components(flood_remove_bg(foc_horse.crop((1656, 114, 1730, 186)), "red_dark"), min_ratio=0.12))
    add("09_niesobia", "Casa Niesobia", "FoC poland_barded_horse",
        keep_main_components(flood_remove_bg(foc_horse.crop((1462, 482, 1532, 560)), "red_and_gold"), min_ratio=0.10))
    add("10_zadora_lion", "Casa Zadora (leon de fuego)", "FoC poland_barded_horse",
        keep_main_components(flood_remove_bg(foc_horse.crop((1774, 486, 1852, 558)), "blue_strict"), min_ratio=0.10))

    # --- From FoC / Tsardoms: lithuanian_officer_att.texture ---
    add("11_gediminas_columns", "Columnas de Gediminas", "FoC/TS lithuanian_officer",
        keep_main_components(flood_remove_bg(ts_lit.crop((600, 420, 920, 668)), "red_dark", remove_holes=True), min_ratio=0.05))
    add("12_vytis_gold_knight", "Vytis (caballero dorado)", "FoC/TS lithuanian_officer",
        keep_main_components(flood_remove_bg(ts_lit.crop((18, 250, 212, 456)), "red_dark", remove_holes=True), min_ratio=0.02))

    # --- From Tsardoms-3.0: polish_knights_ug2_att.texture ---
    add("13_jastrzebiec", "Casa Jastrzebiec (herradura)", "TS polish_knights_ug2_att",
        keep_main_components(flood_remove_bg(ts_pk2.crop((642, 588, 782, 756)), "blue_strict"), min_ratio=0.05))
    lodzia = keep_main_components(flood_remove_bg(ts_pk2.crop((68, 632, 224, 780)), "red"), min_ratio=0.10).rotate(90, expand=True)
    add("14_lodzia_boat", "Casa Lodzia (barco dorado)", "TS polish_knights_ug2_att", lodzia)
    pk2_eagle = keep_main_components(flood_remove_bg(ts_pk2.crop((58, 830, 232, 992)), "red"), min_ratio=0.08).rotate(90, expand=True)
    add("15_piast_eagle_ts", "Aguila Piast (variante TS)", "TS polish_knights_ug2_att", pk2_eagle)

    # --- From Tsardoms-3.0: polish_knights_ug1.texture (Polish Mercenary Knights) ---
    add("16_wieniawa_bull", "Casa Wieniawa (toro coronado)", "TS polish_knights_ug1",
        keep_main_components(flood_remove_bg(ts_pk1.crop((1428, 768, 1600, 982)), "checker", remove_holes=False), min_ratio=0.05))
    add("17_rawicz_bear", "Casa Rawicz (oso y doncella)", "TS polish_knights_ug1",
        keep_main_components(flood_remove_bg(ts_pk1.crop((1242, 496, 1392, 698)), "yellow", remove_holes=False), min_ratio=0.05))
    add("18_waz_serpent", "Casa Waz (serpiente coronada)", "TS polish_knights_ug1",
        keep_main_components(flood_remove_bg(ts_pk1.crop((1060, 498, 1172, 722)), "red", remove_holes=False), min_ratio=0.03))
    add("19_slepowron_raven", "Casa Slepowron (cuervo)", "TS polish_knights_ug1",
        keep_main_components(flood_remove_bg(ts_pk1.crop((1034, 784, 1188, 960)), "white_grey"), min_ratio=0.04))

    # --- Custom painterly Poraj Rose ---
    poraj = hcraft.make_painterly_poraj_rose(256)
    add("20_poraj_rose", "Casa Poraj (rosa blanca)", "Custom Tsardoms 1345", poraj)

    # 2. Build high-resolution visual overview contact sheet on a subtle dark checkerboard!
    cols, rows = 5, 4
    cw, ch = 260, 285
    sheet = Image.new("RGB", (cols * cw, rows * ch + 44), (24, 26, 32))
    sd = ImageDraw.Draw(sheet)
    sd.text((16, 12), "BIBLIOTECA HERALDICA POLACO-LITUANA (20 componentes RGBA transparentes)", fill=(245, 225, 130))

    # Build reusable checkerboard tile (244x224)
    ck = Image.new("RGBA", (244, 224))
    ck_arr = np.zeros((224, 244, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:224, 0:244]
    is_light = ((xx // 14) + (yy // 14)) % 2 == 0
    ck_arr[is_light] = (62, 66, 74, 255)
    ck_arr[~is_light] = (46, 50, 58, 255)
    ck = Image.fromarray(ck_arr, "RGBA")

    for idx, (fname, title, src, im) in enumerate(extracted):
        r, c = divmod(idx, cols)
        ox, oy = c * cw + 8, 44 + r * ch + 4
        tile = ck.copy()
        # Fit emblem cleanly inside 216x196 preserving aspect ratio
        s = min(216 / im.width, 196 / im.height)
        nw, nh = max(1, int(im.width * s)), max(1, int(im.height * s))
        er = im.resize((nw, nh), Image.LANCZOS)
        tile.alpha_composite(er, ((244 - nw) // 2, (224 - nh) // 2))
        sheet.paste(tile.convert("RGB"), (ox, oy))
        sd.rectangle((ox, oy, ox + 244, oy + 224), outline=(85, 92, 105))
        sd.text((ox + 2, oy + 228), f"{idx+1:02d}. {title}", fill=(240, 242, 248))
        sd.text((ox + 2, oy + 244), f"{fname}.png ({im.width}x{im.height})", fill=(150, 175, 200))
        sd.text((ox + 2, oy + 258), f"Origen: {src}", fill=(130, 140, 155))

    ov_path = OUT_DIR / "_OVERVIEW_ALL_SYMBOLS.png"
    sheet.save(ov_path)
    print(f"\nSAVED OVERVIEW: {ov_path} ({sheet.size})")


if __name__ == "__main__":
    main()
