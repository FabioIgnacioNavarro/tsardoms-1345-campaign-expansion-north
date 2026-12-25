"""Standardize 1345 Polish knight general (`pol_general`):
  1. Texture: unit_models/_Units/poland/textures/pol_general_knight.texture (2048x1024)
     - ALL 3 tabards + trims + Tabard 2 sleeve patch: ALWAYS crimson with crowned Piast Eagle!
     - ALL 5 shields: ONLY Piast Eagle (1, 3, 5) or Lithuanian Knight / Vytis (2, 4)!
     - Pennons: crimson with Piast Eagle / Vytis (unused once sword-only, kept clean anyway).
  2. battle_models.modeldb (`11 pol_general`):
     - Sword-only skeleton (MTW2_HR_Sword + MTW2_Sword_Primary + fs_test_shield, plus None/MTW2_Swordsman),
       matching hun_general / hun_king / eur_heir so the general ALWAYS fights with sword, NEVER lance!
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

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


def craft_pol_general_knight_texture() -> Image.Image:
    syms = v5.extract_foc_symbols()
    hdr_pk, pk = v5.load_tex_abs(DATA / r"unit_models\_Units\poland\textures\polish_feudal_knights_ug1.texture")
    _, merc = v5.load_tex_abs(DATA / r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture")
    orig_arr = np.array(merc, dtype=np.uint8)
    pk_bg = orig_arr[612, 100, :3].astype(np.float32)

    out = pk.copy()

    # 1) TABARD 2 (was royal blue): repaint BOTH halves + sleeve patch to CRIMSON with Piast Eagle!
    b_t2l = (0, 809, 178, 1024)
    b_t2r = (178, 790, 346, 1024)
    m_t2l = v5.seeded_fg_mask(orig_arr, b_t2l, [(90, 920)], pk_bg, tol=11.0)
    m_t2r = v5.seeded_fg_mask(orig_arr, b_t2r, [(260, 920), (200, 798), (302, 798)], pk_bg, tol=11.0)
    m_t2r[:17, 37:113] = False
    m_t2r[:17, 139:] = False
    out = v5.paint_island(
        out, b_t2l, m_t2l, CRIMSON,
        emblem=syms["piast_eagle"], emblem_scale=0.46, emblem_offset=(0, 18), seed=610,
    )
    out = v5.paint_island(
        out, b_t2r, m_t2r, CRIMSON,
        emblem=syms["piast_eagle"], emblem_scale=0.46, emblem_offset=(0, 18), seed=611,
    )
    # Tabard 2 sleeve patch at bottom-right -> CRIMSON
    b_slv = (1785, 880, 1890, 1020)
    m_slv = v5.seeded_fg_mask(orig_arr, b_slv, [(1832, 945)], pk_bg, tol=11.0)
    out = v5.paint_island(out, b_slv, m_slv, CRIMSON, seed=612)

    # 2) TABARD 3 (crimson): Piast Eagle on BOTH halves!
    for box, seed_pt, sd_ in [
        ((338, 825, 532, 1024), [(440, 940)], 613),
        ((532, 825, 742, 1024), [(635, 940)], 614),
    ]:
        m = v5.seeded_fg_mask(orig_arr, box, seed_pt, pk_bg, tol=11.0)
        out = v5.paint_island(
            out, box, m, CRIMSON,
            emblem=syms["piast_eagle"], emblem_scale=0.46, emblem_offset=(0, 20), seed=sd_,
        )
    # Tabard 3 trim -> CRIMSON
    b_t3 = (728, 946, 872, 1022)
    out = v5.paint_island(out, b_t3, v5.seeded_fg_mask(orig_arr, b_t3, [(800, 984)], pk_bg, tol=11.0), CRIMSON, seed=615)

    # 3) ALL 5 SHIELDS: ONLY Piast Eagle (1, 3, 5) or Lithuanian Knight / Vytis (2, 4)!
    shields = [
        ((1010, 482, 1218, 754), [(1115, 600)], CRIMSON, "piast_eagle", 0.64, (1115, 605), 621),
        ((1218, 482, 1416, 754), [(1318, 600)], CRIMSON, "vytis", 0.60, (1318, 605), 622),
        ((1005, 754, 1210, 1024), [(1108, 870)], CRIMSON, "piast_eagle", 0.64, (1108, 875), 623),
        ((1210, 754, 1412, 1024), [(1312, 870)], CRIMSON, "vytis", 0.60, (1312, 875), 624),
    ]
    for box, spts, col, key, sc, ctr, sd_ in shields:
        sm = v5.seeded_fg_mask(orig_arr, box, spts, pk_bg, tol=11.0)
        out = v5.paint_island(out, box, sm, col, emblem=syms[key], emblem_scale=sc, emblem_center_abs=ctr, seed=sd_)
        out = v6.apply_shield_patina(out, box, sm, seed=sd_ + 100)

    # Shield 5: Piast Eagle (crimson) with chainmail exclusion
    b_s5 = (1412, 754, 1622, 1024)
    s5_arr = orig_arr.copy()
    for y in range(874, 1024):
        x_cut = int(1620 - (y - 874) * (28.0 / 150.0))
        s5_arr[y, x_cut:, :3] = pk_bg.astype(np.uint8)
    sm5 = v5.seeded_fg_mask(s5_arr, b_s5, [(1515, 870)], pk_bg, tol=11.0)
    out = v5.paint_island(
        out, b_s5, sm5, CRIMSON,
        emblem=syms["piast_eagle"], emblem_scale=0.64, emblem_center_abs=(1516, 870), seed=625,
    )
    out = v6.apply_shield_patina(out, b_s5, sm5, seed=725)

    # 4) Pennon 1 (vertical) & Pennon 2 (vertical) -> crimson Piast Eagle (clean backup)
    b_pb = (902, 768, 1009, 1018)
    sub_pb = orig_arr[b_pb[1]:b_pb[3], b_pb[0]:b_pb[2], :3].astype(np.float32)
    m_pb = np.linalg.norm(sub_pb - pk_bg[None, None, :], axis=2) > 8.0
    ys_p, xs_p = np.where(m_pb)
    m_pb[ys_p.min():ys_p.max() + 1, xs_p.min():xs_p.max() + 1] = True
    m_pb[:3, :] = False
    out = v5.paint_island(out, b_pb, m_pb, DEEP_RED, emblem=syms["piast_eagle"], emblem_scale=0.58, rotate_deg=90, seed=631)

    b_pv = (1426, 360, 1528, 610)
    m_pv = v5.seeded_fg_mask(orig_arr, b_pv, [(1478, 480)], pk_bg, tol=11.0)
    out = v5.paint_island(out, b_pv, m_pv, CRIMSON, emblem=syms["piast_eagle"], emblem_scale=0.54, rotate_deg=90, seed=632)

    rel_out = r"unit_models\_Units\poland\textures\pol_general_knight.texture"
    v5.save_tex(rel_out, hdr_pk, out)

    out.convert("RGB").crop((0, 355, 1660, 1024)).save(PREVIEW_DIR / "pol_general_knight_std_preview.png")
    print("SAVED preview pol_general_knight_std_preview.png")
    return out


def update_pol_general_to_sword_only():
    db_path = DATA / "unit_models/battle_models.modeldb"
    raw = db_path.read_text(encoding="latin-1")
    nl = "\r\n" if "\r\n" in raw else "\n"

    # Replace the skeleton section of `11 pol_general ` with sword-only (matching hun_general/hun_king/eur_heir)
    mesh = "unit_models/_Units/mercs/polish_knights_ug1_lod0.mesh"
    diff = "unit_models/_Units/poland/textures/pol_general_knight.texture"
    norm = "unit_models/_Units/mercs/textures/polish_knights_ug1_normal.texture"
    spr  = "unit_sprites/merc_polish_knights_ug1_sprite.spr"

    def fmt(s: str) -> str:
        return f"{len(s)} {s}"

    new_block = nl.join([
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
        "2 ",
        "4 None ",
        "14 MTW2_Swordsman 0 ",
        "2 ",
        "18 MTW2_Sword_Primary 14 fs_test_shield ",
        "0 ",
        "5 horse ",
        "13 MTW2_HR_Sword 0 ",
        "2 ",
        "18 MTW2_Sword_Primary 14 fs_test_shield ",
        "0 ",
        "16 -0.090000004 0 0 -0.34999999 0.80000001 0.60000002 ",
    ]) + nl

    start_marker = "11 pol_general "
    end_marker = "18 polish_knights_ug2 "
    s_idx = raw.find(start_marker)
    e_idx = raw.find(end_marker)
    assert 0 < s_idx < e_idx, "Could not locate pol_general block in battle_models.modeldb"

    raw = raw[:s_idx] + new_block + raw[e_idx:]
    db_path.write_text(raw, encoding="latin-1")
    print("UPDATED `11 pol_general` in battle_models.modeldb -> SWORD ONLY (MTW2_HR_Sword + MTW2_Sword_Primary + fs_test_shield)!")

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
    for _ in range(1, nm):
        mn = rs(); ri(); nlods = ri()
        for _ in range(nlods): rs(); rt()
        nt = ri()
        for _ in range(nt): rs(); rs(); rs(); rs()
        na = ri()
        for _ in range(na): rs(); rs(); rs(); ri()
        ns = ri()
        sks = []
        for _ in range(ns):
            mt = rs(); s1 = rs(); s2 = rs()
            w1 = [rs() for _ in range(ri())]
            w2 = [rs() for _ in range(ri())]
            sks.append((mt, s1, s2, w1, w2))
        for _ in range(7): rt()
        if mn == "pol_general":
            print("CHECK pol_general sks:", sks)
    ws()
    assert pos == n, f"Trailing bytes: {n - pos}"
    print(f"VERIFIED {nm}/{nm} models cleanly (0 trailing bytes)!")


def main():
    craft_pol_general_knight_texture()
    update_pol_general_to_sword_only()

    # Check submesh names inside polish_knights_ug1_lod0.mesh
    mb = (DATA / r"unit_models\_Units\mercs\polish_knights_ug1_lod0.mesh").read_bytes()
    names = sorted(set(m.decode("ascii") for m in re.findall(rb"[A-Za-z_][A-Za-z0-9_]{3,35}", mb) if any(k in m.lower() for k in (b"helm", b"head", b"basc", b"visor", b"sallet", b"hat", b"shield", b"body", b"tabard"))))
    print("Submesh/bone tokens in polish_knights_ug1_lod0.mesh:", names[:30])


if __name__ == "__main__":
    main()
