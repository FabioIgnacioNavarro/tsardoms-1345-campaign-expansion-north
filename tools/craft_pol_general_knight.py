"""Create dedicated 1345 Polish knight general model (`pol_general`):
  1. Texture: unit_models/_Units/poland/textures/pol_general_knight.texture (2048x1024)
     - Cloned from polish_feudal_knights_ug1.texture (1345 Polish knight mesh UV, zero sallet, zero knee bug!)
     - ONLY House Piast (crowned white Piast Eagle) and Grand Duchy of Lithuania
       (Jagiellonian Double Cross & Vytis/Pogonia) heraldry on all 3 tabards, 5 shields & 4 pennons:
         * Tabard 1 (crimson):       Piast Eagle
         * Tabard 2 (royal blue):    Jagiellonian Cross
         * Tabard 3 (deep crimson):  Vytis / Pogonia (replaces Topor)
         * Shield 1 (crimson):       Piast Eagle
         * Shield 2 (royal blue):    Jagiellonian Cross
         * Shield 3 (deep crimson):  Piast Eagle (replaces Topor)
         * Shield 4 (crimson):       Vytis / Pogonia
         * Shield 5 (royal blue):    Jagiellonian Cross (replaces Golden Sun)
         * Pennon 1 (deep crimson):  Piast Eagle (replaces checkered bull)
         * Pennon 2 (royal blue):    Jagiellonian Cross
         * Pennon 3 (crimson):       Piast Eagle
         * Pennon 4 (crimson):       Vytis / Pogonia
  2. battle_models.modeldb:
     - Adds (or updates idempotently) model block `11 pol_general` using
       `unit_models/_Units/mercs/polish_knights_ug1_lod0.mesh` + `pol_general_knight.texture`
     - Increments header model count cleanly (985 -> 986) and re-parses entire file to verify 0 errors.
  3. descr_character.txt:
     - Switches `faction poland` `named_character` `battle_model hun_general` -> `battle_model pol_general`.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import rebuild_poland_heraldry_v5 as v5
import final_poland_polish_v6 as v6

DATA = v5.DATA
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\1f047494-9e68-4d53-a5bc-054033aba1ed\scratch\previews"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

CRIMSON = (144, 26, 28)
DEEP_RED = (128, 22, 24)
ROYAL_BLUE = (28, 56, 114)


def craft_pol_general_knight_texture() -> Image.Image:
    syms = v5.extract_foc_symbols()
    hdr_pk, pk = v5.load_tex_abs(DATA / r"unit_models\_Units\poland\textures\polish_feudal_knights_ug1.texture")
    _, merc = v5.load_tex_abs(DATA / r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture")
    orig_arr = np.array(merc, dtype=np.uint8)
    pk_bg = orig_arr[612, 100, :3].astype(np.float32)

    out = pk.copy()

    # 1) TABARD 3 (deep crimson): replace Topor with Vytis / Pogonia
    for box, seed_pt, sd_ in [
        ((338, 825, 532, 1024), [(440, 940)], 601),
        ((532, 825, 742, 1024), [(635, 940)], 602),
    ]:
        m = v5.seeded_fg_mask(orig_arr, box, seed_pt, pk_bg, tol=11.0)
        out = v5.paint_island(
            out, box, m, DEEP_RED,
            emblem=syms["vytis"], emblem_scale=0.48, emblem_offset=(0, 18), seed=sd_,
        )

    # 2) PENNON 1 (vertical, x=902..1009, y=768..1018): replace checkered bull with deep crimson + Piast Eagle
    b_pb = (902, 768, 1009, 1018)
    sub_pb = orig_arr[b_pb[1]:b_pb[3], b_pb[0]:b_pb[2], :3].astype(np.float32)
    m_pb = np.linalg.norm(sub_pb - pk_bg[None, None, :], axis=2) > 8.0
    ys_p, xs_p = np.where(m_pb)
    m_pb[ys_p.min():ys_p.max() + 1, xs_p.min():xs_p.max() + 1] = True
    # Protect any sallet pixels at very top (y < 771)
    m_pb[:3, :] = False
    out = v5.paint_island(
        out, b_pb, m_pb, DEEP_RED,
        emblem=syms["piast_eagle"], emblem_scale=0.58, rotate_deg=90, seed=603,
    )

    # 3) SHIELD 3 (deep crimson, x=1005..1210, y=754..1024): replace Topor with Piast Eagle + patina
    b_s3 = (1005, 754, 1210, 1024)
    sm3 = v5.seeded_fg_mask(orig_arr, b_s3, [(1108, 870)], pk_bg, tol=11.0)
    out = v5.paint_island(
        out, b_s3, sm3, DEEP_RED,
        emblem=syms["piast_eagle"], emblem_scale=0.64, emblem_center_abs=(1108, 875), seed=604,
    )
    out = v6.apply_shield_patina(out, b_s3, sm3, seed=704)

    # 4) SHIELD 5 (royal blue, x=1412..1622, y=754..1024): replace Golden Sun with Jagiellonian Cross + patina
    b_s5 = (1412, 754, 1622, 1024)
    s5_arr = orig_arr.copy()
    for y in range(874, 1024):
        x_cut = int(1620 - (y - 874) * (28.0 / 150.0))
        s5_arr[y, x_cut:, :3] = pk_bg.astype(np.uint8)
    sm5 = v5.seeded_fg_mask(s5_arr, b_s5, [(1515, 870)], pk_bg, tol=11.0)
    out = v5.paint_island(
        out, b_s5, sm5, ROYAL_BLUE,
        emblem=syms["jagiello_cross"], emblem_scale=0.56, emblem_center_abs=(1516, 870), seed=605,
    )
    out = v6.apply_shield_patina(out, b_s5, sm5, seed=705)

    rel_out = r"unit_models\_Units\poland\textures\pol_general_knight.texture"
    v5.save_tex(rel_out, hdr_pk, out)

    # Save PNG preview of tabards, shields, and pennons
    out.convert("RGB").crop((0, 355, 1660, 1024)).save(PREVIEW_DIR / "pol_general_knight_preview.png")
    print("SAVED preview pol_general_knight_preview.png")
    return out


def add_pol_general_to_modeldb():
    db_path = DATA / "unit_models/battle_models.modeldb"
    raw = db_path.read_text(encoding="latin-1")
    nl = "\r\n" if "\r\n" in raw else "\n"

    # Build exact model block cloned from polish_feudal_knights_ug1
    mesh = "unit_models/_Units/mercs/polish_knights_ug1_lod0.mesh"
    diff = "unit_models/_Units/poland/textures/pol_general_knight.texture"
    norm = "unit_models/_Units/mercs/textures/polish_knights_ug1_normal.texture"
    spr  = "unit_sprites/merc_polish_knights_ug1_sprite.spr"

    for r in (mesh, diff, norm, spr):
        assert (DATA / r).exists(), f"Missing asset: {r}"

    def fmt(s: str) -> str:
        return f"{len(s)} {s}"

    block = nl.join([
        f"{fmt('pol_general')} ",
        "1 1 ",
        f"{fmt(mesh)} 6400 ",
        "2",
        f"{fmt('poland')} ",
        f"{fmt(diff)} ",
        f"{fmt(norm)} ",
        f"{fmt(spr)} ",
        f"{fmt('slave')} ",
        f"{fmt(diff)} ",
        f"{fmt(norm)} ",
        f"{fmt(spr)} ",
        "2",
        f"{fmt('poland')} ",
        f"{fmt(diff)} ",
        f"{fmt(norm)} 0 ",
        f"{fmt('slave')} ",
        f"{fmt(diff)} ",
        f"{fmt(norm)} 0 ",
        "1 ",
        "5 horse ",
        "13 MTWM_HR_Lance 13 MTW2_HR_Sword ",
        "2 ",
        "21 MTW2_HR_Lance_Primary 14 fs_test_shield ",
        "2 ",
        "18 MTW2_Sword_Primary 14 fs_test_shield ",
        "16 -0.090000004 0 0 -0.34999999 0.80000001 0.60000002 ",
    ]) + nl

    if "\n11 pol_general " not in raw and "\r\n11 pol_general " not in raw:
        # Increment header count by 1
        first_nl = raw.find("\n")
        hdr_line = raw[:first_nl]
        parts = hdr_line.split(" ")
        old_cnt = int(parts[7])
        parts[7] = str(old_cnt + 1)
        new_hdr = " ".join(parts)
        raw = new_hdr + raw[first_nl:]

        # Insert right before `18 polish_knights_ug2 `
        anchor = "18 polish_knights_ug2 "
        idx = raw.find(anchor)
        assert idx > 0, "Anchor polish_knights_ug2 not found"
        raw = raw[:idx] + block + raw[idx:]
        db_path.write_text(raw, encoding="latin-1")
        print(f"ADDED `11 pol_general` to battle_models.modeldb (count {old_cnt} -> {old_cnt + 1})")
    else:
        print("SKIP battle_models.modeldb: `11 pol_general` already present")

    # Strict full Boost archive verification
    raw2 = db_path.read_text(encoding="latin-1")
    n = len(raw2); pos = 0
    def ws():
        nonlocal pos
        while pos < n and raw2[pos] in " \t\r\n": pos += 1
    def rt():
        nonlocal pos
        ws(); s = pos
        while pos < n and raw2[pos] not in " \t\r\n": pos += 1
        return raw2[s:pos]
    def ri(): return int(rt())
    def rs():
        nonlocal pos
        l = ri()
        if l == 0: return ""
        assert raw2[pos] == " "
        pos += 1; s = raw2[pos:pos+l]; pos += l; return s

    assert rs() == "serialization::archive"
    for _ in range(5): ri()
    nm = ri(); ri(); ri()
    assert rs() == "blank"
    for _ in range(39): ri()
    found_pg = False
    for _ in range(1, nm):
        mn = rs(); ri(); nlods = ri()
        for _ in range(nlods): rs(); rt()
        nt = ri()
        for _ in range(nt): rs(); rs(); rs(); rs()
        na = ri()
        for _ in range(na): rs(); rs(); rs(); ri()
        ns = ri()
        for _ in range(ns):
            rs(); rs(); rs()
            for _ in range(ri()): rs()
            for _ in range(ri()): rs()
        for _ in range(7): rt()
        if mn == "pol_general":
            found_pg = True
    ws()
    assert pos == n, f"Trailing bytes: {n - pos}"
    assert found_pg, "pol_general not found after parse!"
    print(f"VERIFIED {nm}/{nm} models cleanly (0 trailing bytes)!")


def update_descr_character():
    dc_path = DATA / "descr_character.txt"
    raw = dc_path.read_text(encoding="latin-1")
    # Replace ONLY the first `battle_model\thun_general` inside `faction\t\t\tpoland` (named_character block)
    m = re.search(r"(faction\s+poland\b.*?battle_model\s+)(hun_general)\b", raw, re.S)
    if m:
        new_raw = raw[:m.start(2)] + "pol_general" + raw[m.end(2):]
        dc_path.write_text(new_raw, encoding="latin-1")
        print("UPDATED descr_character.txt: poland named_character battle_model -> pol_general")
    elif re.search(r"faction\s+poland\b.*?battle_model\s+pol_general\b", raw, re.S):
        print("SKIP descr_character.txt: poland already uses pol_general")
    else:
        raise RuntimeError("Could not find poland named_character battle_model in descr_character.txt")


def main():
    craft_pol_general_knight_texture()
    add_pol_general_to_modeldb()
    update_descr_character()
    print("\nALL POL_GENERAL KNIGHT CHANGES COMPLETE!")


if __name__ == "__main__":
    main()
