"""Create dedicated Polish Late Bodyguard (era 1 & era 2) in Tsardoms-3.0 matching FoC 2.0:
- Mount: poland gothic armoured horse (gothic_armoured_horse_lod0.mesh + poland_armoured_horse.texture)
- Armour levels: 38, 40 -> austrian_bodyguard_ug2, french_knights_ug2
- Name & description: same Spanish 'Escolta real' name & description in export_units.txt (UTF-16 LE)
- UI card & info picture: copied verbatim from FoC 2.0 poland Bohemian_Bodyguard TGA assets
- Cleans poland from era 1/2 of Bohemian Bodyguard and from Austrian Late Bodyguard so Early (era 0)
  and Late (era 1/2) Polish Royal Bodyguards never collide.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

TS = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0\data")
FOC = Path(r"D:\Games\Medieval II - Total War\mods\Fall_of_Constantinople_2.0\data")

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import craft_pol_general_and_captain_swap as swap_mod


def copy_assets() -> None:
    # 1. Copy gothic_armoured_horse_lod0.mesh from FoC 2.0
    src_mesh = FOC / r"unit_models\Mounts\Armoured Horse\gothic_armoured_horse_lod0.mesh"
    dst_mesh = TS / r"unit_models\Mounts\Armoured Horse\gothic_armoured_horse_lod0.mesh"
    assert src_mesh.exists(), f"Missing FoC mesh: {src_mesh}"
    if not dst_mesh.exists():
        shutil.copy2(src_mesh, dst_mesh)
        print(f"COPIED {dst_mesh}")
    else:
        print(f"EXISTS {dst_mesh}")

    # Verify required textures & sprite exist in TS 3.0
    for rel in [
        r"unit_models\Mounts\Armoured Horse\textures\poland_armoured_horse.texture",
        r"unit_models\Mounts\Armoured Horse\textures\gothic_armoured_horse_normal.texture",
        r"unit_sprites\austria_mount_european_armoured_horse_lancer_sprite.spr",
    ]:
        p = TS / rel
        assert p.exists(), f"Missing required TS asset: {p}"

    # 2. Copy exact FoC 2.0 card & info TGA for Polish_Late_Bodyguard
    pairs = [
        (FOC / r"ui\units\poland\#Bohemian_Bodyguard.tga", TS / r"ui\units\poland\#Polish_Late_Bodyguard.tga"),
        (FOC / r"ui\unit_info\poland\Bohemian_Bodyguard_info.tga", TS / r"ui\unit_info\poland\Polish_Late_Bodyguard_info.tga"),
    ]
    for s, d in pairs:
        assert s.exists(), f"Missing FoC UI asset: {s}"
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, d)
        print(f"COPIED UI {d.name} ({d.stat().st_size:,} B)")


def update_descr_mount() -> None:
    p = TS / "descr_mount.txt"
    txt = p.read_text(encoding="utf-8", errors="ignore")
    if "type\t\t\t\tpoland gothic armoured horse" in txt or "type poland gothic armoured horse" in txt:
        print("descr_mount.txt already has poland gothic armoured horse")
        return

    entry = (
        "\ntype\t\t\t\tpoland gothic armoured horse\n"
        "class\t\t\t\thorse\n"
        "model\t\t\t\tmount_poland_gothic_horse\n"
        "radius\t\t\t\t1.2\n"
        "x_radius\t\t\t0.55\n"
        "y_offset\t\t\t0.7\n"
        "height\t\t\t\t2.5\n"
        "mass\t\t\t\t3.75\n"
        "banner_height\t\t0\n"
        "bouyancy_offset\t\t1.8\n"
        "water_trail_effect\thorse_water_trail\n"
        "root_node_height\t1.0\n"
        "rider_offset\t\t0.0, 0.34, 0.74\n"
    )
    if not txt.endswith("\n"):
        txt += "\n"
    txt += entry
    p.write_text(txt, encoding="utf-8")
    print("Added 'poland gothic armoured horse' to descr_mount.txt")


def update_modeldb() -> None:
    p = TS / "unit_models/battle_models.modeldb"
    txt = p.read_text(encoding="utf-8", errors="ignore")

    def s_ent(s: str) -> str:
        return f"{len(s)} {s}"

    # 1. Add 6 poland to 18 french_knights_ug2 (textures & attachments, both 10 -> 11)
    hdr = "18 french_knights_ug2"
    nxt = "14 french_officer"
    s0 = txt.find(hdr)
    s1 = txt.find(nxt, s0)
    assert s0 != -1 and s1 != -1, "Could not locate 18 french_knights_ug2"
    blk = txt[s0:s1]
    if "6 poland" not in blk:
        # Insert 6 poland right after 6 achaia in both texture list and attachment list, and bump both counts!
        tex_add = (
            "\n6 poland \n"
            "61 unit_models/_Units/france/textures/french_knights_ug2.texture \n"
            "68 unit_models/_Units/france/textures/french_knights_ug2_normal.texture \n"
            "47 unit_sprites/serbia_german_guard_ug1_sprite.spr"
        )
        att_add = (
            "\n6 poland \n"
            "61 unit_models/_Units/france/textures/french_knights_ug2.texture \n"
            "68 unit_models/_Units/france/textures/french_knights_ug2_normal.texture 0"
        )
        # Bump both "10 \n4 merc" -> "11 \n4 merc"
        blk_new, c_cnt = re.subn(r"(\r?\n)10(\s*\r?\n4 merc)", r"\g<1>11\g<2>", blk)
        assert c_cnt == 2, f"Expected 2 count bumps in french_knights_ug2, got {c_cnt}"
        # Append after 6 achaia's sprite line (texture section)
        p_tex = r"(6 achaia\s*\r?\n61 [^\r\n]+\r?\n68 [^\r\n]+\r?\n47 [^\r\n]+)"
        blk_new, c1 = re.subn(p_tex, r"\g<1>" + tex_add, blk_new, count=1)
        assert c1 == 1, "Failed to insert poland texture in french_knights_ug2"
        # Append after 6 achaia's attachment line (attachment section)
        p_att = r"(6 achaia\s*\r?\n61 [^\r\n]+\r?\n68 [^\r\n]+ 0)"
        blk_new, c2 = re.subn(p_att, r"\g<1>" + att_add, blk_new, count=1)
        assert c2 == 1, "Failed to insert poland attachment in french_knights_ug2"
        txt = txt[:s0] + blk_new + txt[s1:]
        print("Added 6 poland to 18 french_knights_ug2 (body + attachments)")
    else:
        print("18 french_knights_ug2 already has 6 poland")

    # 2. Append 25 mount_poland_gothic_horse block (poland + slave)
    mount_block = "\n".join([
        f"{s_ent('mount_poland_gothic_horse')} ",
        "1 1 ",
        f"{s_ent('unit_models/Mounts/Armoured Horse/gothic_armoured_horse_lod0.mesh')} 10000 ",
        "2",
        f"{s_ent('poland')} ",
        f"{s_ent('unit_models/Mounts/Armoured Horse/textures/poland_armoured_horse.texture')} ",
        f"{s_ent('unit_models/Mounts/Armoured Horse/textures/gothic_armoured_horse_normal.texture')} ",
        f"{s_ent('unit_sprites/austria_mount_european_armoured_horse_lancer_sprite.spr')} ",
        f"{s_ent('slave')} ",
        f"{s_ent('unit_models/Mounts/Armoured Horse/textures/poland_armoured_horse.texture')} ",
        f"{s_ent('unit_models/Mounts/Armoured Horse/textures/gothic_armoured_horse_normal.texture')} ",
        f"{s_ent('unit_sprites/austria_mount_european_armoured_horse_lancer_sprite.spr')} ",
        "0",
        "1",
        f"{s_ent('horse')} ",
        f"{s_ent('fs_heavy_horse_marka_charger')} 0 ",
        "0",
        "0",
        "-1 0 0 0 0 0 0 ",
    ]) + "\n"

    if "25 mount_poland_gothic_horse" not in txt:
        if not txt.endswith("\n"):
            txt += "\n"
        txt += "\n" + mount_block
        m = re.match(r"^(22 serialization::archive 3 0 0 0 0 )(\d+)( 0 0)", txt)
        assert m
        old_n = int(m.group(2))
        txt = m.group(1) + str(old_n + 1) + m.group(3) + txt[m.end():]
        p.write_text(txt, encoding="utf-8")
        print(f"Added 25 mount_poland_gothic_horse to battle_models.modeldb ({old_n} -> {old_n + 1})")
    else:
        p.write_text(txt, encoding="utf-8")
        print("25 mount_poland_gothic_horse already exists in battle_models.modeldb")

    swap_mod.validate_modeldb_strict(p)


def update_edu() -> None:
    p = TS / "export_descr_unit.txt"
    txt = p.read_text(encoding="utf-8", errors="ignore")

    # 1. Remove poland from era 1 & era 2 of Bohemian Bodyguard (keep poland in ownership & era 0!)
    m_boh = re.search(r"(type\s+Bohemian Bodyguard\b.*?(?=\ntype\s+|\Z))", txt, re.S)
    assert m_boh, "Could not find Bohemian Bodyguard"
    boh = m_boh.group(1)
    boh_new = re.sub(r"(era 1\s+bohemia),\s*poland\b", r"\1", boh)
    boh_new = re.sub(r"(era 2\s+bohemia),\s*poland\b", r"\1", boh_new)
    txt = txt[: m_boh.start()] + boh_new + txt[m_boh.end() :]
    print("Cleaned poland from era 1 & era 2 of Bohemian Bodyguard (poland stays in era 0)")

    # 2. Remove poland from Austrian Late Bodyguard (ownership, era 1, era 2)
    m_aus = re.search(r"(type\s+Austrian Late Bodyguard\b.*?(?=\ntype\s+|\Z))", txt, re.S)
    assert m_aus, "Could not find Austrian Late Bodyguard"
    aus = m_aus.group(1)
    aus_new = re.sub(r"(ownership\s+[^\r\n]*),\s*poland\b", r"\1", aus)
    aus_new = re.sub(r"(era 1\s+[^\r\n]*),\s*poland\b", r"\1", aus_new)
    aus_new = re.sub(r"(era 2\s+[^\r\n]*),\s*poland\b", r"\1", aus_new)
    txt = txt[: m_aus.start()] + aus_new + txt[m_aus.end() :]
    print("Removed poland from Austrian Late Bodyguard")

    # 3. Insert Polish Late Bodyguard right after Bohemian Bodyguard
    if "type             Polish Late Bodyguard" not in txt and "type Polish Late Bodyguard" not in txt:
        pol_late_block = """
type             Polish Late Bodyguard
dictionary       Polish_Late_Bodyguard     ; Royal Bodyguard, exceptional, bodyguard, lancer
category         cavalry
class            heavy
voice_type       General
accent           East_European
banner faction   main_cavalry
banner holy      crusade_cavalry
soldier          austrian_bodyguard_ug2, 9, 0, 1
officer \t\t german_officer
officer \t\t german_flag_fall
mount            poland gothic armoured horse
mount_effect     elephant -4, camel -4
attributes       sea_faring, hide_forest, can_withdraw, can_formed_charge, command, general_unit, general_unit_upgrade, knight
move_speed_mod\t 1.04\t; lancer +0.05
formation        1.7, 4.0, 2.5, 5.0, 2, square
stat_health      1, 3
stat_pri         6, 15, no, 0, 0, melee, melee_blade, piercing, spear, 75, 1 ; braced lance 0 + exceptional mounted 6 - bodyguard 2 ; charge 14 + lancer 4 ; lance 105 - exceptional 45 + plate 15
stat_pri_attr    no
stat_sec         6, 5, no, 0, 0, melee, melee_blade, blunt, mace, 45, 1 ; mace 1 + exceptional mounted 6 + quality 1 - bodyguard 2 - lancer 1 ; charge 4 - armoured horse 1 ; mace 75 - exceptional 45 + plate 15
stat_sec_attr    ap
stat_pri_armour  20, 7, 3, metal ; inner padding 1 + gothic plate 15 + improved metallurgy 2 + quality 2 + armoured horse 8 ; defense 3 + exceptional mounted 2 + bodyguard 2
stat_sec_armour  0, 0, flesh
stat_heat        6 ; inner padding 1 + gothic plate 10 + braced lance 3 + mace 1 + shield 2 - exceptional 3 + northern europe 2 + armoured horse 6 - lancer 1
stat_ground      -1, -2, -3, 0 
stat_mental      17, disciplined, highly_trained
stat_charge_dist 40
stat_fire_delay  0
stat_food        60, 300
stat_cost        1, 900, 120, 130, 120, 1000, 1, 180
armour_ug_levels 38, 40
armour_ug_models austrian_bodyguard_ug2, french_knights_ug2
ownership        poland, slave
era 1            poland
era 2            poland
recruit_priority_offset    55
"""
        m_boh2 = re.search(r"(type\s+Bohemian Bodyguard\b.*?recruit_priority_offset\s+\d+\s*\r?\n)", txt, re.S)
        assert m_boh2, "Could not locate insertion point after Bohemian Bodyguard"
        txt = txt[: m_boh2.end()] + pol_late_block + "\n" + txt[m_boh2.end() :]
        print("Inserted Polish Late Bodyguard into export_descr_unit.txt")
    else:
        print("Polish Late Bodyguard already exists in export_descr_unit.txt")

    p.write_text(txt, encoding="utf-8")


def update_export_units_text() -> None:
    p = TS / "text/export_units.txt"
    raw = p.read_bytes()
    assert raw.startswith(b"\xff\xfe"), "Expected UTF-16 LE BOM on export_units.txt"
    txt = raw.decode("utf-16")

    # Copy exact name & description verbatim from Bohemian_Bodyguard ('Escolta real')
    m_name = re.search(r"\{Bohemian_Bodyguard\}([^\r\n]*)", txt)
    m_desc = re.search(r"\{Bohemian_Bodyguard_descr\}([^\r\n]*)", txt)
    m_shrt = re.search(r"\{Bohemian_Bodyguard_descr_short\}([^\r\n]*)", txt)
    assert m_name and m_desc and m_shrt, "Could not find Bohemian_Bodyguard strings"

    # Remove any previous Polish_Late_Bodyguard lines cleanly before appending
    txt = re.sub(r"(\r?\n)?\{Polish_Late_Bodyguard(?:_descr|_descr_short)?\}[^\r\n]*", "", txt)

    nl = "\r\n" if "\r\n" in txt else "\n"
    block = (
        f"{nl}{{Polish_Late_Bodyguard}}{m_name.group(1)}"
        f"{nl}{{Polish_Late_Bodyguard_descr}}{m_desc.group(1)}"
        f"{nl}{{Polish_Late_Bodyguard_descr_short}}{m_shrt.group(1)}{nl}"
    )
    txt += block
    p.write_bytes(txt.encode("utf-16"))
    print(f"Set Polish_Late_Bodyguard ('{m_name.group(1)}') verbatim from Bohemian_Bodyguard in export_units.txt")


def main() -> None:
    copy_assets()
    update_descr_mount()
    update_modeldb()
    update_edu()
    update_export_units_text()
    print("\nALL DONE — Polish Late Bodyguard ready to test!")


if __name__ == "__main__":
    main()
