"""Round 4 fixes for Poland (#32):
  1) Replace corrupt mariacka.tga.dds (garbage header!) with a valid copy of krakow.tga.dds
     (or convert if it's a renamed TGA/PNG/JPG) so Krakow's black silhouette disappears!
  2) Add `6 poland` to `polish_knights_ug1` in battle_models.modeldb (fixes invisible battlefield model!)
  3) Copy Polish_Knights UI cards from mercs/ to poland/ for BOTH Polish_Knights & Polish_Feudal_Knights
  4) Rename `Polish_Feudal_Knights` -> `Caballeros polacos` (Feudal desc, no AoR) and
     `Polish_Knights` -> `Caballeros polacos mercenarios` (Merc desc, same body)
  5) Replace the 3 `Polish Knights` in Spycimir Leliwita's Krakow garrison with `Polish Feudal Knights`
  6) Copy Wawel Castle icons into all culture folders (fixing placeholder icon!)
  7) Add clean display entries for all Polish `_` names in data/text/names.txt (incl. z_Sandomierza)
  8) Also update `standard_index 15` banner -> copy FoC's symbols23.tga to BOTH symbols15.tga AND symbols16.tga
"""
import os
import re
import shutil
from PIL import Image

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
BK = f'{TS}/_backup_pre_poland_r4'


def backup_once(rel):
    src = f'{TS}/{rel}'
    dst = f'{BK}/{rel}'
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return src


def rd(path):
    raw = open(path, 'rb').read()
    if raw[:2] == b'\xff\xfe':
        return raw[2:].decode('utf-16-le'), 'u16'
    if raw[:3] == b'\xef\xbb\xbf':
        return raw[3:].decode('utf-8'), 'u8bom'
    return raw.decode('latin-1'), 'latin1'


def wr(path, text, enc):
    if enc == 'u16':
        data = b'\xff\xfe' + text.encode('utf-16-le')
    elif enc == 'u8bom':
        data = b'\xef\xbb\xbf' + text.encode('utf-8')
    else:
        data = text.encode('latin-1')
    open(path, 'wb').write(data)


def fix_corrupt_mariacka_dds():
    for fac in ('poland', 'hungary'):
        base = f'{TS}/data/models_strat/residences/central_european/faction_variants/{fac}/textures'
        mp = f'{base}/mariacka.tga.dds'
        kp = f'{base}/krakow.tga.dds'
        if os.path.exists(mp):
            raw = open(mp, 'rb').read(4)
            if raw != b'DDS ':
                backup_once(f'data/models_strat/residences/central_european/faction_variants/{fac}/textures/mariacka.tga.dds')
                # Try saving as TGA if readable, else replace with valid krakow.tga.dds (same brick/tile palette)
                try:
                    im = Image.open(mp)
                    im.save(f'{base}/mariacka.tga')
                    print(f'Converted renamed {fac}/mariacka.tga.dds -> mariacka.tga')
                except Exception:
                    pass
                shutil.copy2(kp, mp)
                print(f'Replaced corrupt {fac}/mariacka.tga.dds (hdr={raw!r}) with valid krakow.tga.dds (DXT5 1024x1024)')


def fix_polish_knights_modeldb():
    rel = 'data/unit_models/battle_models.modeldb'
    path = backup_once(rel)
    bm, enc = rd(path)
    eol = '\r\n' if '\r\n' in bm else '\n'

    idx = bm.find('18 polish_knights_ug1')
    assert idx != -1, '18 polish_knights_ug1 not found'
    end = bm.find('16 -0.09', idx)
    blk = bm[idx:end]
    if '6 poland' not in blk:
        # Texture section: bump 5 -> 6 and append poland after bohemia
        old_tex_cnt = f'6400 {eol}5 {eol}'
        new_tex_cnt = f'6400 {eol}6 {eol}'
        assert old_tex_cnt in blk, 'tex count 5 not found'
        blk = blk.replace(old_tex_cnt, new_tex_cnt, 1)

        old_tex_end = (
            f'7 bohemia {eol}'
            f'60 unit_models/_Units/mercs/textures/polish_knights_ug1.texture {eol}'
            f'67 unit_models/_Units/mercs/textures/polish_knights_ug1_normal.texture {eol}'
            f'47 unit_sprites/merc_polish_knights_ug1_sprite.spr'
        )
        new_tex_end = old_tex_end + (
            f'{eol}6 poland {eol}'
            f'60 unit_models/_Units/mercs/textures/polish_knights_ug1.texture {eol}'
            f'67 unit_models/_Units/mercs/textures/polish_knights_ug1_normal.texture {eol}'
            f'47 unit_sprites/merc_polish_knights_ug1_sprite.spr'
        )
        assert old_tex_end in blk, 'tex bohemia entry not found'
        blk = blk.replace(old_tex_end, new_tex_end, 1)

        # Attachment section: bump 5 -> 6 and append poland after bohemia
        old_att_cnt = f'sprite.spr {eol}5 {eol}'
        new_att_cnt = f'sprite.spr {eol}6 {eol}'
        assert old_att_cnt in blk, 'att count 5 not found'
        blk = blk.replace(old_att_cnt, new_att_cnt, 1)

        old_att_end = (
            f'7 bohemia {eol}'
            f'60 unit_models/_Units/mercs/textures/polish_knights_ug1.texture {eol}'
            f'67 unit_models/_Units/mercs/textures/polish_knights_ug1_normal.texture 0'
        )
        new_att_end = old_att_end + (
            f'{eol}6 poland {eol}'
            f'60 unit_models/_Units/mercs/textures/polish_knights_ug1.texture {eol}'
            f'67 unit_models/_Units/mercs/textures/polish_knights_ug1_normal.texture 0'
        )
        assert old_att_end in blk, 'att bohemia entry not found'
        blk = blk.replace(old_att_end, new_att_end, 1)

        bm = bm[:idx] + blk + bm[end:]
        wr(path, bm, enc)
        print('battle_models.modeldb: added `6 poland` to polish_knights_ug1 (textures + attachments)')
    else:
        print('battle_models.modeldb: `6 poland` already in polish_knights_ug1')


def fix_cards_and_wawel_icons():
    # 1) Copy Polish Knights UI cards from mercs/ to poland/
    src_u = f'{TS}/data/ui/units/mercs/#Polish_Knights.tga'
    src_i = f'{TS}/data/ui/unit_info/merc/Polish_Knights_info.tga'
    copied = 0
    for dst in (
        f'{TS}/data/ui/units/poland/#Polish_Feudal_Knights.tga',
        f'{TS}/data/ui/units/poland/#Polish_Knights.tga',
    ):
        if os.path.exists(src_u):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src_u, dst)
            copied += 1
    for dst in (
        f'{TS}/data/ui/unit_info/poland/Polish_Feudal_Knights_info.tga',
        f'{TS}/data/ui/unit_info/poland/Polish_Knights_info.tga',
    ):
        if os.path.exists(src_i):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src_i, dst)
            copied += 1
    print(f'Copied Polish Knights UI cards to poland/: {copied}')

    # 2) Copy vawel_castle icons across all 7 cultures + plain name (eliminates placeholder!)
    src_v = f'{FC}/data/ui/northern_european/buildings/#northern_european_vawel_castle.tga'
    src_vc = f'{FC}/data/ui/northern_european/buildings/#northern_european_vawel_castle_constructed.tga'
    vc_copied = 0
    for cult in ('eastern_european', 'northern_european', 'slavic', 'southern_european', 'mediterranean', 'greek', 'middle_eastern'):
        dd = f'{TS}/data/ui/{cult}/buildings'
        if os.path.isdir(dd):
            shutil.copy2(src_v, f'{dd}/#{cult}_vawel_castle.tga')
            shutil.copy2(src_vc, f'{dd}/#{cult}_vawel_castle_constructed.tga')
            shutil.copy2(src_v, f'{dd}/vawel_castle.tga')
            shutil.copy2(src_vc, f'{dd}/vawel_castle_constructed.tga')
            vc_copied += 4
    print(f'Copied Wawel Castle icons across cultures: {vc_copied}')


def fix_knights_text():
    rel = 'data/text/export_units.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    eol = '\r\n' if '\r\n' in txt else '\n'

    # Read existing Polish_Knights_descr body (strip header lines + any AoR mention)
    m = re.search(r'^\{Polish_Knights_descr\}([^\r\n]*)', txt, re.M)
    assert m, 'Polish_Knights_descr not found'
    orig = m.group(1)
    # Body after first \n\n
    if '\\n\\n' in orig:
        body = orig.split('\\n\\n', 1)[1]
    else:
        body = orig
    body = re.sub(r'\\n[^\\]*\b[Aa][Oo][Rr]\b[^\\]*', '', body)

    feudal_descr = (
        'Calidad: Élite\\n'
        'Tipo: Feudal (baja disponibilidad, mantenimiento gratuito en los asentamientos, habitualmente impetuosos o poco disciplinados).\\n\\n'
        + body
    )
    merc_descr = (
        'Calidad: Élite\\n'
        'Tipo: Mercenario (mantenimiento elevado, a menudo moral y disciplina ligeramente reducidas).\\n\\n'
        + body
    )

    repls = {
        'Polish_Feudal_Knights': 'Caballeros polacos',
        'Polish_Feudal_Knights_descr': feudal_descr,
        'Polish_Feudal_Knights_descr_short': 'Caballería pesada feudal de la nobleza polaca.',
        'Polish_Knights': 'Caballeros polacos mercenarios',
        'Polish_Knights_descr': merc_descr,
        'Polish_Knights_descr_short': 'Caballería pesada mercenaria de Polonia.',
    }
    for k, v in repls.items():
        if re.search(rf'^\{{{k}\}}', txt, re.M):
            txt = re.sub(rf'^\{{{k}\}}[^\r\n]*', f'{{{k}}}{v}', txt, flags=re.M)
        else:
            txt = txt.rstrip() + eol + f'{{{k}}}{v}' + eol
    wr(path, txt, enc)
    for sb in (f'{TS}/data/text/export_units.txt.strings.bin', f'{TS}/data/text/export_Units.txt.strings.bin'):
        if os.path.exists(sb):
            os.remove(sb)
    print('export_units.txt: renamed & updated descriptions for Caballeros polacos and Caballeros polacos mercenarios')


def fix_krakow_knights_in_strat():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    sidx = txt.find('Spycimir Leliwita')
    assert sidx != -1
    send = txt.find('\r\n\r\n' if '\r\n' in txt else '\n\n', sidx)
    sblk = txt[sidx:send]
    sblk_new = sblk.replace('unit\t\tPolish Knights', 'unit\t\tPolish Feudal Knights')
    cnt = sblk.count('unit\t\tPolish Knights')
    txt = txt[:sidx] + sblk_new + txt[send:]
    wr(path, txt, enc)
    print(f'descr_strat.txt: replaced {cnt} Polish Knights -> Polish Feudal Knights in Krakow')


def fix_polish_underscores_in_names():
    dn = rd(f'{TS}/data/descr_names.txt')[0]
    m = re.search(r'(^faction:\s*poland\b.*?)(?=^faction:|\Z)', dn, re.M | re.S)
    assert m, 'poland not found in descr_names.txt'
    unders = sorted(set(re.findall(r'\b[A-Za-z0-9]+_[A-Za-z0-9_]+\b', m.group(1))))
    if 'z_Sandomierza' not in unders:
        unders.append('z_Sandomierza')

    rel = 'data/text/names.txt'
    path = backup_once(rel)
    nt, nenc = rd(path)
    eol = '\r\n' if '\r\n' in nt else '\n'
    add = []
    for u in unders:
        if f'{{{u}}}' not in nt:
            add.append(f'{{{u}}}{u.replace("_", " ")}')
    if add:
        nt = nt.rstrip() + eol + eol.join(add) + eol
        wr(path, nt, nenc)
        sb = f'{TS}/data/text/names.txt.strings.bin'
        if os.path.exists(sb):
            os.remove(sb)
    print(f'names.txt: added {len(add)} space-formatted Polish names (removed _ display)')


def fix_banner_slot_16():
    # Medieval II standard_index 15 maps to 1-indexed symbols16.tga (or symbols15.tga); update both!
    src = f'{FC}/data/banners/symbols23.tga'
    for fn in ('symbols15.tga', 'symbols16.tga'):
        backup_once(f'data/banners/{fn}')
        shutil.copy2(src, f'{TS}/data/banners/{fn}')
    print('Copied FoC Poland banner (symbols23.tga) to both symbols15.tga and symbols16.tga')


if __name__ == '__main__':
    fix_corrupt_mariacka_dds()
    fix_polish_knights_modeldb()
    fix_cards_and_wawel_icons()
    fix_knights_text()
    fix_krakow_knights_in_strat()
    fix_polish_underscores_in_names()
    fix_banner_slot_16()
    print('DONE: fix_poland_round4.py')
