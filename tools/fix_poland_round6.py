"""Round 6 fixes for Poland (#32):
  1) Remove duplicate rebel general `Zdenek_13` standing on Sandomierz (198,316) -> fixes red ZOC ring!
  2) Revert Poland general/heir/leader strat textures in descr_model_strat.txt to clean
     Tsardoms 1345-style Bohemian/Hungarian textures (keeps `pol_captain.tga` which looks great!)
  3) Fix `Rey Rey Spycimir` -> change {EMT_POLAND_FACTION_LEADER_NAME} to `%S` in expanded.txt
  4) Change `Stanislaw z_Sandomierza` -> `Stanislaw Sandomierski` in descr_strat.txt (eliminates `_` in family tree!)
  5) Port `crown_king_of_poland` ancillary from FoC 2.0 (icon + export_descr_ancillaries.txt +
     export_ancillaries.txt ES/EN) and grant it to Poland's leader in descr_strat.txt
"""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
FC_ES = r'mods/Fall_of_Constantinople_2.0_ESPAOL_addon_more_upkeep_in_forts'
BK = f'{TS}/_backup_pre_poland_r6b'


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


def fix_sandomierz_and_name():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    path = backup_once(rel)
    txt, enc = rd(path)

    # 1) Remove leftover rebel general Zdenek_13 at (198, 316) (causes red ZOC ring under Sandomierz!)
    pat = re.compile(
        r'(?:;[^\r\n]*\r?\n)?character\tsub_faction\s+hungary,\s+Zdenek_13,[^\r\n]*x\s+198,\s+y\s+316\r?\n'
        r'(?:traits[^\r\n]*\r?\n)?(?:ancillaries[^\r\n]*\r?\n)?'
        r'army\r?\n(?:unit\t[^\r\n]*\r?\n)+',
        re.S,
    )
    m = pat.search(txt)
    if m:
        txt = txt[:m.start()] + txt[m.end():]
        print('descr_strat.txt: removed leftover rebel Zdenek_13 at Sandomierz (198,316)')
    else:
        print('WARN: Zdenek_13 block not matched by regex')

    # 2) Remove underscore surname from Stanislaw
    if 'Stanislaw z_Sandomierza' in txt:
        txt = txt.replace('Stanislaw z_Sandomierza', 'Stanislaw Sandomierski')
        print('descr_strat.txt: renamed Stanislaw z_Sandomierza -> Stanislaw Sandomierski')

    # 3) Give Spycimir Leliwita `crown_king_of_poland`
    old_anc = 'ancillaries\tvoivode_of_krakow'
    if old_anc in txt and 'crown_king_of_poland' not in txt:
        txt = txt.replace(old_anc, 'ancillaries\tcrown_king_of_poland, voivode_of_krakow', 1)
        print('descr_strat.txt: gave crown_king_of_poland to Spycimir Leliwita')

    wr(path, txt, enc)


def revert_poland_general_textures_to_clean_ts():
    rel = 'data/descr_model_strat.txt'
    path = backup_once(rel)
    txt, enc = rd(path)

    swaps = {
        'models_strat/Agents/poland/textures/pol_general_5_leader.tga': 'models_strat/Agents/bohemia/textures/boh_general_5_leader.tga',
        'models_strat/Agents/poland/textures/pol_general_4_heir.tga': 'models_strat/Agents/bohemia/textures/boh_general_4_heir.tga',
        'models_strat/Agents/poland/textures/pol_general_3_noble_1_Jagiellon.tga': 'models_strat/Agents/bohemia/textures/boh_general_3_noble.tga',
        'models_strat/Agents/poland/textures/pol_general_3_noble_2_Tarnow.tga': 'models_strat/Agents/bohemia/textures/boh_general_3_noble_2_Rosenberg.tga',
        'models_strat/Agents/poland/textures/pol_general_3_noble_3_Teczynski.tga': 'models_strat/Agents/bohemia/textures/boh_general_3_noble_3_Kolowrat.tga',
        'models_strat/Agents/poland/textures/pol_general_3_noble_4_Lanckoronscy.tga': 'models_strat/Agents/bohemia/textures/boh_general_3_noble_5_Podiebrad.tga',
    }
    lines = txt.splitlines(keepends=True)
    cnt = 0
    for i, ln in enumerate(lines):
        if re.match(r'^texture\s+poland,', ln):
            for old, new in swaps.items():
                if old in ln:
                    eol = '\r\n' if ln.endswith('\r\n') else '\n'
                    lines[i] = f'texture\t\t\tpoland, {new}{eol}'
                    cnt += 1
                    break
    wr(path, ''.join(lines), enc)
    print(f'descr_model_strat.txt: reverted {cnt} stretched FoC pol_general_* lines to clean TS Bohemian models (kept pol_captain.tga)')


def fix_duplicate_rey_title():
    rel = 'data/text/expanded.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    if '{EMT_POLAND_FACTION_LEADER_NAME}Rey %S' in txt:
        txt = txt.replace('{EMT_POLAND_FACTION_LEADER_NAME}Rey %S', '{EMT_POLAND_FACTION_LEADER_NAME}%S')
        wr(path, txt, enc)
        sb = f'{TS}/data/text/expanded.txt.strings.bin'
        if os.path.exists(sb):
            os.remove(sb)
        print('expanded.txt: fixed {EMT_POLAND_FACTION_LEADER_NAME} -> %S (removes double Rey)')


def port_crown_king_of_poland():
    # 1) Copy icon
    src_ic = f'{FC}/data/ui/ancillaries/crown_king_of_poland.tga'
    dst_ic = f'{TS}/data/ui/ancillaries/crown_king_of_poland.tga'
    if os.path.exists(src_ic):
        os.makedirs(os.path.dirname(dst_ic), exist_ok=True)
        shutil.copy2(src_ic, dst_ic)
        print('Copied crown_king_of_poland.tga icon')

    # 2) Copy ancillary definition into export_descr_ancillaries.txt
    rel_eda = 'data/export_descr_ancillaries.txt'
    eda_path = backup_once(rel_eda)
    eda, eda_enc = rd(eda_path)
    eol = '\r\n' if '\r\n' in eda else '\n'
    if 'Ancillary crown_king_of_poland' not in eda:
        fc_eda, _ = rd(f'{FC}/{rel_eda}')
        m = re.search(r'(^Ancillary\s+crown_king_of_poland\b.*?)(?=^Ancillary\s+|;===|\Z)', fc_eda, re.M | re.S)
        if m:
            eda = eda.rstrip() + eol + eol + m.group(1).strip() + eol
            wr(eda_path, eda, eda_enc)
            print('export_descr_ancillaries.txt: added crown_king_of_poland')

    # 3) Copy strings into export_ancillaries.txt (ES addon first, fallback EN)
    rel_ea = 'data/text/export_ancillaries.txt'
    ea_path = backup_once(rel_ea)
    ea, ea_enc = rd(ea_path)
    eol_ea = '\r\n' if '\r\n' in ea else '\n'

    def parse_dict(raw_txt):
        d = {}
        for ln in raw_txt.splitlines():
            mm = re.match(r'^\{([^}]+)\}(.*)$', ln)
            if mm:
                d[mm.group(1)] = mm.group(2).rstrip('\r')
        return d

    es_d = parse_dict(rd(f'{FC_ES}/{rel_ea}')[0]) if os.path.exists(f'{FC_ES}/{rel_ea}') else {}
    en_d = parse_dict(rd(f'{FC}/{rel_ea}')[0])
    fallbacks = {
        'crown_king_of_poland': 'Rey de Polonia',
        'crown_king_of_poland_desc': 'Corona y título de Rey de Polonia.',
        'crown_king_of_poland_effects_desc': 'Autoridad +2\\nCaballerosidad +1',
    }
    add = []
    for k in ('crown_king_of_poland', 'crown_king_of_poland_desc', 'crown_king_of_poland_effects_desc'):
        if f'{{{k}}}' not in ea:
            val = es_d.get(k) or en_d.get(k) or fallbacks[k]
            add.append(f'{{{k}}}{val}')
    if add:
        ea = ea.rstrip() + eol_ea + eol_ea.join(add) + eol_ea
        wr(ea_path, ea, ea_enc)
        sb = f'{TS}/data/text/export_ancillaries.txt.strings.bin'
        if os.path.exists(sb):
            os.remove(sb)
    print(f'export_ancillaries.txt: added {len(add)} crown_king_of_poland strings')


if __name__ == '__main__':
    fix_sandomierz_and_name()
    revert_poland_general_textures_to_clean_ts()
    fix_duplicate_rey_title()
    port_crown_king_of_poland()
    print('DONE: fix_poland_round6.py')
