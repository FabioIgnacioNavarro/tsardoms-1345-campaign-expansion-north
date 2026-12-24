"""Finish Poland (#32) logo sprites (shared.sd / strategy.sd) and port Krakow's
4 historical 1345 buildings from FoC 2.0 (vawel_castle, florians_gate,
saint_marys_basilica, sukiennice).
"""
import os
import re
import shutil
import struct
from PIL import Image

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
FC_ES = r'mods/Fall_of_Constantinople_2.0_ESPAOL_addon_more_upkeep_in_forts'
BK = f'{TS}/_backup_pre_poland_final'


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


def add_poland_logos():
    # Crop Poland logos from FoC (northern_european reference)
    small_src = Image.open(f'{FC}/data/ui/northern_european/interface/sharedpage_02.tga').convert('RGBA')
    small_logo = small_src.crop((31, 0, 62, 31))  # 31x31

    big_src = Image.open(f'{FC}/data/ui/northern_european/interface/stratpage_05.tga').convert('RGBA')
    big_logo = big_src.crop((75, 0, 150, 75))  # 75x75

    cultures = [
        'eastern_european', 'greek', 'mediterranean', 'middle_eastern',
        'northern_european', 'slavic', 'southern_european',
    ]
    for cult in cultures:
        # Small logo -> sharedpage_02.tga @ (31, 155)
        sp_rel = f'data/ui/{cult}/interface/sharedpage_02.tga'
        sp_path = backup_once(sp_rel)
        if os.path.exists(sp_path):
            im = Image.open(sp_path).convert('RGBA')
            im.paste(small_logo, (31, 155))
            im.save(sp_path)

        # Big logo -> stratpage_02.tga @ (0, 300)
        bp_rel = f'data/ui/{cult}/interface/stratpage_02.tga'
        bp_path = backup_once(bp_rel)
        if os.path.exists(bp_path):
            im = Image.open(bp_path).convert('RGBA')
            im.paste(big_logo, (0, 300))
            im.save(bp_path)
    print(f'Patched Poland logo onto {len(cultures)} culture atlases (sharedpage_02 + stratpage_02)')

    # Append sprite records to binary .sd files + .sd.xml
    def patch_sd(rel_sd, name, page, left, right, top, bottom):
        path = backup_once(rel_sd)
        b = bytearray(open(path, 'rb').read())
        nb = name.encode('ascii')
        if nb in b:
            print(f'{rel_sd}: {name} already present')
            return
        num_sprites = struct.unpack_from('<I', b, 8)[0]
        struct.pack_into('<I', b, 8, num_sprites + 1)
        rec = struct.pack('<I', len(nb)) + nb + struct.pack('<HHHHHBBhh', page, left, right, top, bottom, 1, 0, 0, 0)
        b.extend(rec)
        open(path, 'wb').write(b)
        print(f'{rel_sd}: appended {name} (index={num_sprites}, page={page}, [{left},{right},{top},{bottom}])')

        xml_path = backup_once(rel_sd + '.xml')
        if os.path.exists(xml_path):
            xtxt, xenc = rd(xml_path)
            if name not in xtxt:
                line = f'\t\t\t<sprite index="{num_sprites}" name="{name}" page="{page}" left="{left}" right="{right}" top="{top}" bottom="{bottom}" x_offset="0" y_offset="0" alpha="1" cursor="0"/>'
                eol = '\r\n' if '\r\n' in xtxt else '\n'
                xtxt = re.sub(r'(\s*</sprites>)', f'{eol}{line}\\1', xtxt, count=1)
                wr(xml_path, xtxt, xenc)

    patch_sd('data/ui/shared.sd', 'SMALL_FACTION_LOGO_POLAND', 2, 31, 62, 155, 186)
    patch_sd('data/ui/strategy.sd', 'FACTION_LOGO_POLAND', 1, 0, 75, 300, 375)

    # Switch descr_sm_factions.txt poland to FACTION_LOGO_POLAND / SMALL_FACTION_LOGO_POLAND
    rel_smf = 'data/descr_sm_factions.txt'
    smf_path = backup_once(rel_smf)
    smf, smf_enc = rd(smf_path)
    m = re.search(r'(^faction\s+poland\b.*?)(?=^faction\s+|\Z)', smf, re.M | re.S)
    assert m, 'faction poland not found'
    blk = m.group(1)
    blk = blk.replace('FACTION_LOGO_BOHEMIA', 'FACTION_LOGO_POLAND')
    blk = blk.replace('SMALL_FACTION_LOGO_BOHEMIA', 'SMALL_FACTION_LOGO_POLAND')
    smf = smf[:m.start(1)] + blk + smf[m.end(1):]
    wr(smf_path, smf, smf_enc)
    print('descr_sm_factions.txt: switched poland to FACTION_LOGO_POLAND / SMALL_FACTION_LOGO_POLAND')


def port_krakow_buildings():
    b_defs = [
        ('hinterland_landmarks_economy', 'vawel_castle', 'krakow'),
        ('hinterland_landmarks_economy', 'saint_marys_basilica', 'krakow'),
        ('tower', 'florians_gate', 'krakow'),
        ('market', 'sukiennice', 'krakow'),
    ]

    # 1) Copy 8 icons from FoC
    copied = 0
    for _, bname, _ in b_defs:
        for suf in ('', '_constructed'):
            fn = f'#northern_european_{bname}{suf}.tga'
            src = f'{FC}/data/ui/northern_european/buildings/{fn}'
            dst = f'{TS}/data/ui/northern_european/buildings/{fn}'
            if os.path.exists(src):
                shutil.copy2(src, dst)
                copied += 1
    print(f'Copied Krakow building icons: {copied}')

    # 2) Add level names + blocks into TS export_descr_buildings.txt
    rel_edb = 'data/export_descr_buildings.txt'
    edb_path = backup_once(rel_edb)
    edb, edb_enc = rd(edb_path)
    eol = '\r\n' if '\r\n' in edb else '\n'

    # Clean, historically accurate capability blocks (compatible with Tsardoms-3.0)
    custom_blocks = {
        ('hinterland_landmarks_economy', 'vawel_castle'): (
            f'        vawel_castle requires factions {{ all, }} and hidden_resource non-existent{eol}'
            f'        {{{eol}'
            f'            capability{eol}'
            f'            {{{eol}'
            f'                agent diplomat  0  requires factions {{ all, }}{eol}'
            f'                recruit_pool "Krakow Banner"  0   0.084   1  0  requires factions {{ poland, }} and hidden_resource krakow and event_counter GOTHIC_ARMOR 1{eol}'
            f'                happiness_bonus bonus 2{eol}'
            f'                law_bonus bonus 2{eol}'
            f'                trade_base_income_bonus bonus 2{eol}'
            f'            }}{eol}'
            f'            material wooden{eol}'
            f'            construction  1{eol}'
            f'            cost  0{eol}'
            f'            settlement_min village{eol}'
            f'            upgrades{eol}'
            f'            {{{eol}'
            f'            }}{eol}'
            f'        }}{eol}'
        ),
        ('hinterland_landmarks_economy', 'saint_marys_basilica'): (
            f'        saint_marys_basilica requires factions {{ all, }} and hidden_resource non-existent{eol}'
            f'        {{{eol}'
            f'            capability{eol}'
            f'            {{{eol}'
            f'                religion_level bonus 2{eol}'
            f'                happiness_bonus bonus 2{eol}'
            f'                population_growth_bonus bonus 1{eol}'
            f'            }}{eol}'
            f'            material wooden{eol}'
            f'            construction  1{eol}'
            f'            cost  0{eol}'
            f'            settlement_min village{eol}'
            f'            upgrades{eol}'
            f'            {{{eol}'
            f'            }}{eol}'
            f'        }}{eol}'
        ),
        ('tower', 'florians_gate'): (
            f'        florians_gate city requires factions {{ all, }} and hidden_resource non-existent{eol}'
            f'        {{{eol}'
            f'            capability{eol}'
            f'            {{{eol}'
            f'                tower_level 2{eol}'
            f'                gate_strength 2{eol}'
            f'                law_bonus bonus 1{eol}'
            f'            }}{eol}'
            f'            material wooden{eol}'
            f'            construction  1{eol}'
            f'            cost  0{eol}'
            f'            settlement_min village{eol}'
            f'            upgrades{eol}'
            f'            {{{eol}'
            f'            }}{eol}'
            f'        }}{eol}'
        ),
        ('market', 'sukiennice'): (
            f'        sukiennice city requires factions {{ all, }} and hidden_resource non-existent{eol}'
            f'        {{{eol}'
            f'            capability{eol}'
            f'            {{{eol}'
            f'                trade_base_income_bonus bonus 4{eol}'
            f'                trade_level_bonus bonus 2{eol}'
            f'                population_growth_bonus bonus 1{eol}'
            f'                agent merchant  0  requires factions {{ all, }}{eol}'
            f'            }}{eol}'
            f'            material wooden{eol}'
            f'            construction  1{eol}'
            f'            cost  0{eol}'
            f'            settlement_min village{eol}'
            f'            upgrades{eol}'
            f'            {{{eol}'
            f'            }}{eol}'
            f'        }}{eol}'
        ),
    }

    for (chain, bname), blk in custom_blocks.items():
        if re.search(rf'\b{bname}\b', edb):
            continue
        # Find building chain header
        m = re.search(rf'(^building\s+{re.escape(chain)}\s*\r?\n\{{\s*(?:convert_to\s+\S+\s*\r?\n\s*)?levels\s+)([^\r\n]+)', edb, re.M)
        assert m, f'building chain {chain} not found'
        # 1) Prepend bname to levels list (to match inserting its block at the start of '{')
        edb = edb[:m.end(1)] + f'{bname} ' + edb[m.end(1):]
        # 2) Find opening '{' after levels line and insert block right inside
        lvl_open = edb.find('{', m.end(1))
        assert lvl_open != -1
        edb = edb[:lvl_open + 1] + eol + blk + edb[lvl_open + 1:]
        print(f'EDB: added {chain} -> {bname}')

    wr(edb_path, edb, edb_enc)
    no_com = re.sub(r';[^\r\n]*', '', edb)
    print(f'EDB braces diff: {no_com.count("{") - no_com.count("}")}')

    # 3) Copy Spanish/EN strings into export_buildings.txt
    rel_eb = 'data/text/export_buildings.txt'
    eb_path = backup_once(rel_eb)
    eb, eb_enc = rd(eb_path)
    eol_eb = '\r\n' if '\r\n' in eb else '\n'

    def parse_dict(raw_txt):
        d = {}
        for ln in raw_txt.splitlines():
            mm = re.match(r'^\{([^}]+)\}(.*)$', ln)
            if mm:
                d[mm.group(1)] = mm.group(2).rstrip('\r')
        return d

    es_d = parse_dict(rd(f'{FC_ES}/{rel_eb}')[0]) if os.path.exists(f'{FC_ES}/{rel_eb}') else {}
    en_d = parse_dict(rd(f'{FC}/{rel_eb}')[0])
    fallbacks = {
        'vawel_castle': 'Castillo de Wawel',
        'vawel_castle_desc': 'Residencia real de los reyes de Polonia en Cracovia.',
        'vawel_castle_desc_short': 'Residencia real en Cracovia.',
        'saint_marys_basilica': 'Basílica de Santa María',
        'saint_marys_basilica_desc': 'Gran basílica gótica de la plaza del mercado de Cracovia.',
        'saint_marys_basilica_desc_short': 'Gran basílica gótica de Cracovia.',
        'florians_gate': 'Puerta de San Florián',
        'florians_gate_desc': 'Puerta fortificada medieval de las murallas de Cracovia, documentada desde 1307.',
        'florians_gate_desc_short': 'Puerta fortificada de Cracovia.',
        'sukiennice': 'Lonja de los Paños (Sukiennice)',
        'sukiennice_desc': 'Centro comercial medieval de Cracovia, ampliado en el siglo XIV por Casimiro III.',
        'sukiennice_desc_short': 'Gran mercado de paños de Cracovia.',
    }
    add_str = []
    for _, bname, _ in b_defs:
        for suf in ('', '_desc', '_desc_short'):
            k = f'{bname}{suf}'
            if f'{{{k}}}' not in eb:
                val = es_d.get(k) or en_d.get(k) or fallbacks.get(k)
                if val:
                    add_str.append(f'{{{k}}}{val}')
    if add_str:
        eb = eb.rstrip() + eol_eb + eol_eb.join(add_str) + eol_eb
        wr(eb_path, eb, eb_enc)
        sb = f'{TS}/data/text/export_buildings.txt.strings.bin'
        if os.path.exists(sb):
            os.remove(sb)
    print(f'export_buildings.txt: added {len(add_str)} Krakow building strings')

    # 4) Replace Krakow_Region royal_palace with Wawel + St Mary's + Florian's Gate + Sukiennice in descr_strat.txt
    rel_st = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    st_path = backup_once(rel_st)
    st, st_enc = rd(st_path)
    eol_st = '\r\n' if '\r\n' in st else '\n'
    mk = re.search(r'(region\s+Krakow_Region\b.*?)(?=\r?\n\})', st, re.S)
    assert mk, 'Krakow_Region not found in descr_strat.txt'
    kblk = mk.group(1)
    # Remove old royal_palace block
    kblk = re.sub(r'\r?\n\tbuilding\r?\n\t\{\r?\n\t\ttype hinterland_landmarks_royal_palace royal_palace\r?\n\t\}', '', kblk)
    for chain, bname, _ in b_defs:
        if bname not in kblk:
            kblk += f'{eol_st}\tbuilding{eol_st}\t{{{eol_st}\t\ttype {chain} {bname}{eol_st}\t}}'
    st = st[:mk.start(1)] + kblk + st[mk.end(1):]
    wr(st_path, st, st_enc)
    print('descr_strat.txt: updated Krakow_Region with vawel_castle, saint_marys_basilica, florians_gate, sukiennice')


if __name__ == '__main__':
    add_poland_logos()
    port_krakow_buildings()
    print('DONE: finish_poland_assets.py')
