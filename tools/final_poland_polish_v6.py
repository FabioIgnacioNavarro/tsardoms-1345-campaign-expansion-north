"""v6 Final in-game polish:
  1. polish_feudal_knights_ug1.texture:
       - Recolor Tabard 2's red sleeve patch (bottom-right ~x=1790..1870, y=880..1000) to Royal Blue
       - Apply realistic subtle battle-wear/dirt/grime patina over all 5 shields (field + emblems)
  2. pol_pavise_crossbow_att.texture:
       - Center Golden Sun vertically inside the blue oval (shift up -16px)
       - Apply realistic subtle battle-wear/dirt/grime patina over all 4 pavises & 2 ovals
  3. battle_models.modeldb (lithuanian_officer):
       - Switch broken lithuanian_officer_lod0.mesh + mismatched lithuanian_heavy_spearmen.texture
         to northern_flag_lod0.mesh + pol_northern_flag.texture + hungarian_sergeants_normal.texture
         while keeping lithuanian_officer.texture (Vytis & Gediminas banners + 6 fixed human faces!)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import rebuild_poland_heraldry_v5 as v5

DATA = v5.DATA
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\730040da-419f-4617-ba5c-f4ff37db7b9a\scratch\previews_v6"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def apply_shield_patina(
    im: Image.Image, box: tuple[int, int, int, int], mask: np.ndarray, seed: int = 0, intensity: float = 1.0
) -> Image.Image:
    """Apply a realistic medieval battle-wear patina (aged varnish, bottom mud/dust,
    fine scratches & edge darkening) over BOTH the painted field AND the emblem!"""
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    rng = np.random.default_rng(seed)

    arr = np.array(im, dtype=np.float32)
    sub = arr[y1:y2, x1:x2]
    rgb = sub[:, :, :3].copy()

    # 1) Gently mute saturation so paint looks aged, not freshly digital
    desat = min(0.32, 0.14 * intensity)
    lum = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2])[:, :, None]
    rgb = lum * desat + rgb * (1.0 - desat)

    # 2) Broad mottled grime / aged varnish field
    g_lo = rng.normal(1.0 - 0.07 * intensity, 0.08 * intensity, (max(4, h // 12), max(4, w // 12))).astype(np.float32)
    g_im = Image.fromarray(np.clip(g_lo * 128, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    grime = np.clip(np.array(g_im, dtype=np.float32) / 128.0, 0.58, 1.06)

    # 3) Edge wear / vignette + mud/dust concentrated near the bottom of shield
    xs = np.linspace(-1, 1, w)[None, :]
    ys = np.linspace(0, 1, h)[:, None]
    edge_dark = 1.0 - min(0.24, 0.12 * intensity) * (xs ** 2) - min(0.20, 0.10 * intensity) * ((ys - 0.45) ** 2)
    rgb *= (grime * edge_dark)[:, :, None]

    # Bottom mud/dust veil + subtle mid-shield dirt blotches
    mud_noise = rng.normal(0.52, 0.36, (max(4, h // 7), max(4, w // 7))).astype(np.float32)
    mud_im = Image.fromarray(np.clip(mud_noise * 255, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    mud_pat = np.array(mud_im, dtype=np.float32) / 255.0
    bottom_grad = np.clip((ys - 0.45) / 0.55, 0.0, 1.0) ** 1.3
    base_dust = 0.06 * max(0.0, intensity - 1.0)
    mud_alpha = np.clip((bottom_grad * 0.25 * intensity + base_dust) * mud_pat, 0.0, 0.44)[:, :, None]
    mud_col = np.array([72.0, 60.0, 46.0], dtype=np.float32)[None, None, :]
    rgb = rgb * (1.0 - mud_alpha) + mud_col * mud_alpha

    # 4) Battle scratches & chipped paint streaks
    sc_im = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(sc_im)
    n_sc = int(10 * intensity)
    for _ in range(n_sc):
        sx = int(rng.integers(w // 10, w - w // 10))
        sy = int(rng.integers(h // 10, h - h // 10))
        dx = int(rng.integers(-28, 29))
        dy = int(rng.integers(-18, 19))
        sd.line([(sx, sy), (sx + dx, sy + dy)], fill=int(rng.integers(55, 120)), width=1)
    sc_a = (np.array(sc_im, dtype=np.float32) / 255.0 * min(0.55, 0.34 * intensity))[:, :, None]
    scratch_col = np.array([44.0, 38.0, 32.0], dtype=np.float32)[None, None, :]
    rgb = rgb * (1.0 - sc_a) + scratch_col * sc_a

    sub[mask, :3] = np.clip(rgb[mask], 0, 235)
    arr[y1:y2, x1:x2] = sub
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def update_feudal_knights():
    """Fix Tabard 2 red sleeves -> Royal Blue, and add realistic subtle dirt patina to all 5 shields."""
    hdr_pk, pk = v5.load_tex_abs(DATA / r"unit_models\_Units\poland\textures\polish_feudal_knights_ug1.texture")
    _, pk_orig = v5.load_tex_abs(DATA / r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture")
    orig_arr = np.array(pk_orig, dtype=np.uint8)
    pk_bg = orig_arr[612, 100, :3].astype(np.float32)

    # 1) Recolor Tabard 2's red sleeve patch at bottom-right (~x=1790..1875, y=880..1015) to Royal Blue!
    b_slv = (1785, 880, 1890, 1020)
    m_slv = v5.seeded_fg_mask(orig_arr, b_slv, [(1832, 945)], pk_bg, tol=11.0)
    pk = v5.paint_island(pk, b_slv, m_slv, (28, 56, 114), seed=71)

    # 2) Add subtle battle-wear patina to all 5 heater shields
    shields = [
        ((1010, 482, 1218, 754), [(1115, 600)], 101),
        ((1218, 482, 1416, 754), [(1318, 600)], 102),
        ((1005, 754, 1210, 1024), [(1108, 870)], 103),
        ((1210, 754, 1412, 1024), [(1312, 870)], 104),
    ]
    for box, spts, sd_ in shields:
        sm = v5.seeded_fg_mask(orig_arr, box, spts, pk_bg, tol=11.0)
        pk = apply_shield_patina(pk, box, sm, seed=sd_)

    # Shield 5 (Golden Sun) patina with exact chainmail exclusion
    b_s5 = (1412, 754, 1622, 1024)
    s5_arr = orig_arr.copy()
    for y in range(874, 1024):
        x_cut = int(1620 - (y - 874) * (28.0 / 150.0))
        s5_arr[y, x_cut:, :3] = pk_bg.astype(np.uint8)
    sm5 = v5.seeded_fg_mask(s5_arr, b_s5, [(1515, 870)], pk_bg, tol=11.0)
    pk = apply_shield_patina(pk, b_s5, sm5, seed=105)

    v5.save_tex(r"unit_models\_Units\poland\textures\polish_feudal_knights_ug1.texture", hdr_pk, pk)
    pk.convert("RGB").crop((995, 470, 1900, 1024)).save(PREVIEW_DIR / "feudal_shields_and_sleeve_v6.png")
    print("PREVIEW feudal_shields_and_sleeve_v6.png")


def update_pavise_shields(syms):
    """Center Golden Sun in oval 2 (-16px up!) and add subtle battle-wear patina to all 6 shields."""
    hdr, _ = v5.load_tex_abs(DATA / r"unit_models\_Units\poland\textures\pol_northern_flag.texture")
    _, bpa = v5.load_tex_abs(DATA / r"unit_models\_Units\bohemia\attachments\bohemian_pavise_crossbow_att.texture")
    ppa = bpa.copy()
    CRIMSON = (144, 26, 28)
    DEEP_RED = (128, 22, 24)
    ROYAL_BLUE = (28, 56, 114)

    pavises = [
        ((0, 0, 148, 263), CRIMSON, "piast_eagle", 0.78, 11),
        ((152, 0, 304, 263), ROYAL_BLUE, "jagiello_cross", 0.64, 12),
        ((0, 267, 148, 532), DEEP_RED, "topor", 0.66, 13),
        ((152, 267, 304, 532), CRIMSON, "lis_arrow", 0.64, 14),
    ]
    for box, col, key, sc, sd_ in pavises:
        pm = np.ones((box[3] - box[1], box[2] - box[0]), dtype=bool)
        ppa = v5.paint_island(ppa, box, pm, col, emblem=syms[key], emblem_scale=sc, seed=sd_)
        ppa = apply_shield_patina(ppa, box, pm, seed=sd_ + 200)

    # 2 Ovals: Oval 2 Golden Sun shifted UP to cy=482 so it sits dead-center in-game!
    ovals = [
        ((508, 374, 680, 606), CRIMSON, "vytis", 0.72, (594, 490), 21),
        ((719, 379, 900, 616), ROYAL_BLUE, "golden_sun", 0.68, (810, 482), 22),
    ]
    for (x1, y1, x2, y2), col, key, sc, ctr, sd_ in ovals:
        ow, oh = x2 - x1, y2 - y1
        om_im = Image.new("L", (ow, oh), 0)
        ImageDraw.Draw(om_im).ellipse((0, 0, ow - 1, oh - 1), fill=255)
        om = np.array(om_im) > 128
        ppa = v5.paint_island(ppa, (x1, y1, x2, y2), om, col, emblem=syms[key], emblem_scale=sc, emblem_center_abs=ctr, seed=sd_)
        ppa = apply_shield_patina(ppa, (x1, y1, x2, y2), om, seed=sd_ + 200)

    v5.save_tex(r"unit_models\_Units\poland\attachments\pol_pavise_crossbow_att.texture", hdr, ppa)
    ppa.convert("RGB").crop((0, 0, 930, 640)).save(PREVIEW_DIR / "pavise_shields_patina_v6.png")
    print("PREVIEW pavise_shields_patina_v6.png")


def fix_lithuanian_officer_modeldb():
    """Replace broken lithuanian_officer_lod0.mesh + mismatched diffuse with northern_flag_lod0.mesh
    + pol_northern_flag.texture + hungarian_sergeants_normal.texture (preserving lithuanian_officer.texture
    with Lithuanian Vytis & Gediminas banners + 6 fixed human faces!)."""
    p = DATA / "unit_models" / "battle_models.modeldb"
    raw = p.read_text(encoding="latin-1")
    crlf = "\r\n" in raw
    lines = raw.splitlines()

    idx = next(i for i, l in enumerate(lines) if l.strip() == "18 lithuanian_officer" and ".mesh" in lines[i + 2])
    end = idx + 3
    while end < len(lines):
        if end > idx + 10 and ".mesh" in lines[end]:
            end -= 2
            break
        end += 1

    mesh = "unit_models/_Units/austria/northern_flag_lod0.mesh"
    tex = "unit_models/_Units/poland/textures/pol_northern_flag.texture"
    nrm = "unit_models/_units/hungary/textures/hungarian_sergeants_normal.texture"
    lines[idx + 2] = f"{len(mesh)} {mesh} 6400 "

    # Update all 3 texture entries (merc, slave, poland) inside lithuanian_officer
    cnt = int(lines[idx + 3].strip())
    pos = idx + 4
    for _ in range(cnt):
        # pos is faction line, pos+1 is diffuse, pos+2 is normal (+ optional '0')
        has_zero = lines[pos + 2].strip().endswith(" 0")
        lines[pos + 1] = f"{len(tex)} {tex} "
        lines[pos + 2] = f"{len(nrm)} {nrm} 0 " if has_zero else f"{len(nrm)} {nrm} "
        # Check if sprite line follows (3 lines vs 4 lines per entry)
        if has_zero:
            pos += 3
        else:
            pos += 4

    sep = "\r\n" if crlf else "\n"
    p.write_text(sep.join(lines) + sep, encoding="latin-1")
    print("MODELDB fixed lithuanian_officer -> northern_flag_lod0.mesh + pol_northern_flag.texture (keeps Lithuanian Vytis/Gediminas banners!)")


def main():
    syms = v5.extract_foc_symbols()
    update_feudal_knights()
    update_pavise_shields(syms)
    fix_lithuanian_officer_modeldb()
    print("\nALL V6 FINAL POLISH COMPLETE!")


if __name__ == "__main__":
    main()
