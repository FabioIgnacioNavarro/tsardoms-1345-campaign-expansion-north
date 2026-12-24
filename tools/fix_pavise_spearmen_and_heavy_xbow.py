"""Fix the last 2 Polish battle unit issues:
  1. Austrian Heavy Crossbowmen (poland) -> polish_heavy_crossbowmen_ts.texture:
       Keep 100% of Poland's gorgeous FoC surcoats (Jagiellonian cross, Piast eagle,
       red/white striped & black brigandines) while copying the top UV region (y=0..295:
       faces, helmets, knees) from bohemia/textures/heavy_crossbowmen.texture so every
       face and knee aligns 100% with austrian_heavy_crossbowmen_lod0.mesh +
       dienstleute_infantry_normal.texture.
  2. Pavise Spearmen (poland) -> pol_pavise_spearmen.texture + pol_pavise_spearmen_att.texture:
       - Seamless cloth clone replacing Bohemian lion on maroon surcoat with Piast Eagle
       - Replace ALL Bohemian shields (2 ovals, 4 rect pavises, 3 curved pavises) with
         our battle-worn Polish shields + authentic FoC 2.0 curved Polish pavises.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import rebuild_poland_heraldry_v5 as v5
import final_poland_polish_v6 as v6

DATA = v5.DATA
FOC_POL = v5.FOC_POL
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\730040da-419f-4617-ba5c-f4ff37db7b9a\scratch\previews_v7"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def build_polish_heavy_xbow_ts():
    """Merge Bohemia's top UV strip (y=0..295: faces, helmets, knees) onto Poland's
    polish_heavy_crossbowmen.texture so faces/knees match austrian_heavy_crossbowmen_lod0.mesh
    while keeping all Polish surcoats (Jagiellonian cross + Piast eagle) intact!"""
    hdr, _ = v5.load_tex_abs(DATA / r"unit_models\_Units\poland\textures\pol_northern_flag.texture")
    _, pol = v5.load_tex_abs(DATA / r"unit_models\_Units\poland\textures\polish_heavy_crossbowmen.texture")
    _, boh = v5.load_tex_abs(DATA / r"unit_models\_Units\bohemia\textures\heavy_crossbowmen.texture")

    out = pol.copy()
    # Top strip y=0..290 has helmets, faces (x=360..480, y=195..320), knees, gloves
    out.paste(boh.crop((0, 0, 1024, 290)), (0, 0))
    # Also copy the lower half of the 2 faces (x=360..505, y=290..325) carefully without touching surcoat
    out.paste(boh.crop((355, 290, 505, 322)), (355, 290))

    v5.save_tex(r"unit_models\_Units\poland\textures\polish_heavy_crossbowmen_ts.texture", hdr, out)
    out.convert("RGB").resize((640, 640)).save(PREVIEW_DIR / "polish_heavy_crossbowmen_ts_v7.png")
    print("PREVIEW polish_heavy_crossbowmen_ts_v7.png")


def build_polish_pavise_spearmen(syms):
    """Build pol_pavise_spearmen.texture (surcoat) & pol_pavise_spearmen_att.texture (shields)."""
    hdr, _ = v5.load_tex_abs(DATA / r"unit_models\_Units\poland\textures\pol_northern_flag.texture")

    # 1) Body surcoat: erase Bohemian lion at (444..530, 194..290) via seamless cloth clone + Piast eagle
    _, bps = v5.load_tex_abs(DATA / r"unit_models\_Units\bohemia\textures\bohemian_pavise_spearmen.texture")
    pps = bps.copy()
    box = (444, 194, 530, 290)
    pw, ph = box[2] - box[0], box[3] - box[1]
    clean_cloth = bps.crop((644, 222, 644 + pw, 222 + ph)).convert("RGBA")
    pm = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(pm).rounded_rectangle((4, 4, pw - 4, ph - 4), radius=12, fill=255)
    pm = pm.filter(ImageFilter.GaussianBlur(radius=4))
    pps.paste(clean_cloth, box[:2], pm)
    e = syms["piast_eagle"]
    s = min(64 / e.width, 72 / e.height)
    er = e.resize((max(1, int(e.width * s)), max(1, int(e.height * s))), Image.LANCZOS)
    pps.alpha_composite(er, (box[0] + (pw - er.width) // 2, box[1] + (ph - er.height) // 2))
    v5.save_tex(r"unit_models\_Units\poland\textures\pol_pavise_spearmen.texture", hdr, pps)
    pps.convert("RGB").crop((380, 160, 820, 520)).save(PREVIEW_DIR / "pol_pavise_spearmen_surcoat_v7.png")

    # 2) Attachments (shields): reuse our battle-worn Polish shields from pol_pavise_crossbow_att.texture
    #    + paint the 3 curved Bohemian pavises with authentic Polish heraldry & patina!
    _, bpa = v5.load_tex_abs(DATA / r"unit_models\_Units\bohemia\attachments\bohemian_pavise_spearmen_att.texture")
    _, pol_xbow_att = v5.load_tex_abs(DATA / r"unit_models\_Units\poland\attachments\pol_pavise_crossbow_att.texture")
    ppa = bpa.copy()

    # Exact coordinates in bohemian_pavise_spearmen_att.texture (1024x1024):
    # - Oval 1 (lion): ~ (125, 8, 328, 294) -> paste our worn Vytis oval interior strictly inside stitches!
    # - Oval 2 (quartered): ~ (334, 8, 538, 294) -> paste our worn Golden Sun oval interior strictly inside stitches!
    #   (Oval 3 on right is already Gediminas/Polish castle on red — keep it!)
    # - 4 Rectangular pavises:
    #     TL: (192, 310, 340, 570) -> Piast Eagle
    #     TR: (342, 310, 490, 570) -> Jagiellonian Cross
    #     BL: (192, 572, 340, 830) -> Topór
    #     BR: (342, 572, 490, 830) -> Lis Arrow
    # Copy our already-perfected worn 4 rectangular pavises from pol_pavise_crossbow_att.texture!
    rect_map = [
        ((0, 0, 148, 263), (192, 282, 343, 546)),
        ((152, 0, 304, 263), (345, 282, 496, 546)),
        ((0, 267, 148, 532), (192, 550, 343, 815)),
        ((152, 267, 304, 532), (345, 550, 496, 815)),
    ]
    for src_b, dst_b in rect_map:
        tile = pol_xbow_att.crop(src_b).resize((dst_b[2] - dst_b[0], dst_b[3] - dst_b[1]), Image.LANCZOS)
        ppa.paste(tile, dst_b[:2])

    # 2 Ovals: paint strictly inside dotted stitch lines with our exact battle-worn patina!
    CRIMSON = (144, 26, 28)
    DEEP_RED = (128, 22, 24)
    ROYAL_BLUE = (28, 56, 114)
    for (x1, y1, x2, y2), col, key, sc, ctr, sd_ in [
        ((134, 26, 312, 264), CRIMSON, "vytis", 0.72, (223, 145), 301),
        ((348, 22, 532, 264), ROYAL_BLUE, "golden_sun", 0.68, (440, 140), 302),
    ]:
        ow, oh = x2 - x1, y2 - y1
        om_im = Image.new("L", (ow, oh), 0)
        ImageDraw.Draw(om_im).ellipse((0, 0, ow - 1, oh - 1), fill=255)
        om = np.array(om_im) > 128
        ppa = v5.paint_island(ppa, (x1, y1, x2, y2), om, col, emblem=syms[key], emblem_scale=sc, emblem_center_abs=ctr, seed=sd_)
        ppa = v6.apply_shield_patina(ppa, (x1, y1, x2, y2), om, seed=sd_ + 50)

    # 3 Curved pavises on the right (Lion on red, Grey HRE/Bohemia, Orange Double-Eagle):
    # Exact rounded-rect aligned to their true tops/bottoms!
    curved = [
        ((508, 276, 666, 542), CRIMSON, "piast_eagle", 0.74, (587, 409), 303),
        ((508, 550, 666, 816), ROYAL_BLUE, "jagiello_cross", 0.62, (587, 683), 304),
        ((678, 386, 836, 654), DEEP_RED, "topor", 0.66, (757, 520), 305),
    ]
    for (x1, y1, x2, y2), col, key, sc, ctr, sd_ in curved:
        cw, ch = x2 - x1, y2 - y1
        cm_im = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(cm_im).rounded_rectangle((4, 4, cw - 4, ch - 4), radius=34, fill=255)
        cm = np.array(cm_im) > 128
        ppa = v5.paint_island(ppa, (x1, y1, x2, y2), cm, col, emblem=syms[key], emblem_scale=sc, emblem_center_abs=ctr, seed=sd_)
        ppa = v6.apply_shield_patina(ppa, (x1, y1, x2, y2), cm, seed=sd_ + 50)

    v5.save_tex(r"unit_models\_Units\poland\attachments\pol_pavise_spearmen_att.texture", hdr, ppa)
    ppa.convert("RGB").crop((100, 0, 860, 850)).save(PREVIEW_DIR / "pol_pavise_spearmen_att_v7.png")
    print("PREVIEW pol_pavise_spearmen_att_v7.png")


def patch_modeldb():
    p = DATA / "unit_models" / "battle_models.modeldb"
    raw = p.read_text(encoding="latin-1")
    crlf = "\r\n" in raw
    lines = raw.splitlines()

    def replace_pol(model_name, new_tex=None, new_att=None):
        idx = next(i for i, l in enumerate(lines) if l.strip() == f"{len(model_name)} {model_name}" and ".mesh" in lines[i + 2])
        end = len(lines)
        for j in range(idx + 3, len(lines)):
            m = re.match(r"^(\d+)\s+(\S+)$", lines[j].strip())
            if m and int(m.group(1)) == len(m.group(2)) and j + 2 < len(lines) and ".mesh" in lines[j + 2]:
                end = j; break
        pols = [j for j in range(idx + 3, end) if lines[j].strip() == "6 poland"]
        assert len(pols) == 2, f"Expected 2 poland entries in {model_name}, got {len(pols)}"
        pt, pa = pols
        if new_tex:
            lines[pt + 1] = f"{len(new_tex[0])} {new_tex[0]} "
            lines[pt + 2] = f"{len(new_tex[1])} {new_tex[1]} "
        if new_att:
            lines[pa + 1] = f"{len(new_att[0])} {new_att[0]} "
            lines[pa + 2] = f"{len(new_att[1])} {new_att[1]} 0 "
        print(f"MODELDB updated {model_name} (poland)")

    # 1) Heavy Crossbowmen -> polish_heavy_crossbowmen_ts.texture + dienstleute_infantry_normal.texture
    replace_pol(
        "austrian_heavy_crossbowmen",
        new_tex=(
            "unit_models/_Units/poland/textures/polish_heavy_crossbowmen_ts.texture",
            "unit_models/_Units/austria/textures/dienstleute_infantry_normal.texture",
        ),
    )
    # 2) Pavise Spearmen -> pol_pavise_spearmen.texture + pol_pavise_spearmen_att.texture
    replace_pol(
        "pavise_spearmen",
        new_tex=(
            "unit_models/_Units/poland/textures/pol_pavise_spearmen.texture",
            "unit_models/_Units/austria/textures/austrian_pavise_spearmen_normal.texture",
        ),
        new_att=(
            "unit_models/_Units/poland/attachments/pol_pavise_spearmen_att.texture",
            "unit_models/_Units/austria/attachments/austrian_pavise_spearmen_att_normal.texture",
        ),
    )

    sep = "\r\n" if crlf else "\n"
    p.write_text(sep.join(lines) + sep, encoding="latin-1")
    print("SAVED battle_models.modeldb")


def main():
    syms = v5.extract_foc_symbols()
    build_polish_heavy_xbow_ts()
    build_polish_pavise_spearmen(syms)
    patch_modeldb()
    print("\nALL V7 FIXES COMPLETE!")


if __name__ == "__main__":
    main()
