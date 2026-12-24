"""Fix Poland (#32) visual and gameplay issues identified in-game.

Idempotent (edits current post-add_poland_faction files with one-time backups in _backup_pre_poland_fix/).
"""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
BK = f'{TS}/_backup_pre_poland_fix'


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


def fix_assets_and_cards():
    # 1) Copy #banner_symbol_poland*.dds (fixes black silhouette above Krakow!)
    copied = 0
    for fn in ('#banner_symbol_poland.dds', '#banner_symbol_poland_rebels.dds'):
        src = f'{FC}/data/models_strat/symbols/textures/{fn}'
        dst = f'{TS}/data/models_strat/symbols/textures/{fn}'
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
    print(f'Copied banner symbol textures: {copied}')

    # 2) Fill missing unit cards for poland from bohemia & hungary
    card_copied = 0
    for kind in ('units', 'unit_info'):
        dst_dir = f'{TS}/data/ui/{kind}/poland'
        os.makedirs(dst_dir, exist_ok=True)
        for src_fac in ('bohemia', 'hungary'):
            src_dir = f'{TS}/data/ui/{kind}/{src_fac}'
            if not os.path.isdir(src_dir):
                continue
            for fn in os.listdir(src_dir):
                if not fn.lower().endswith('.tga'):
                    continue
                dst_f = f'{dst_dir}/{fn}'
                if not os.path.exists(dst_f):
                    shutil.copy2(f'{src_dir}/{fn}', dst_f)
                    card_copied += 1
    print(f'Filled missing Poland UI cards: {card_copied}')


def fix_edb_policy():
    rel = 'data/export_descr_buildings.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    # Allow `poland` to use `bohemia_settlement_policy` so Krakow & Sandomierz can build & recruit immediately
    m = re.search(r'(^building\s+bohemia_settlement_policy\s*\r?\n\{.*?)(?=^building\s+)', txt, re.M | re.S)
    assert m, 'bohemia_settlement_policy not found'
    blk = m.group(1)
    new_blk = re.sub(
        r'(requires\s+factions\s*\{\s*bohemia\s*,)(\s*\})',
        r'\1 poland,\2',
        blk,
    )
    if new_blk != blk:
        txt = txt[:m.start(1)] + new_blk + txt[m.end(1):]
        wr(path, txt, enc)
        print('export_descr_buildings.txt: added poland to bohemia_settlement_policy')
    else:
        print('export_descr_buildings.txt: poland already in bohemia_settlement_policy')


def fix_descr_strat():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    eol = '\r\n' if '\r\n' in txt else '\n'

    # 1) Add bohemia_settlement_policy to Krakow_Region & Pilzno_Region
    for reg in ('Krakow_Region', 'Pilzno_Region'):
        pat = re.compile(rf'(region\s+{reg}\b.*?)(?=\r?\n\}})', re.S)
        m = pat.search(txt)
        if m and 'settlement_policy' not in m.group(1):
            ins = (
                f'{eol}\tbuilding{eol}'
                f'\t{{{eol}'
                f'\t\ttype bohemia_settlement_policy bohemia_core_region{eol}'
                f'\t}}'
            )
            txt = txt[:m.end(1)] + ins + txt[m.end(1):]
            print(f'descr_strat.txt: added bohemia_settlement_policy to {reg}')

    # 2) Move Fort Oswiecim (Zdenek_43) and Fort Tarnow (Zdenek_44) from slave -> poland
    moved_forts = []
    for label in ('; Fort Oswiecim', '; Fort Tarnow'):
        pat = re.compile(rf'({re.escape(label)}\r?\ncharacter\tsub_faction\s+hungary,\s+Zdenek_\d+,.*?(?=\r?\n\r?\n|\r?\n; Fort ))', re.S)
        m = pat.search(txt)
        if m:
            fblk = m.group(1)
            if 'sub_faction hungary,' in fblk:
                fblk_clean = fblk.replace('sub_faction hungary, ', '')
                txt = txt[:m.start(1)] + txt[m.end(1):]
                moved_forts.append(fblk_clean)

    # 3) Insert moved forts + Sandomierz garrison + spy + priest into `faction poland`
    pol_m = re.search(r'^faction\tpoland,.*?(?=^faction\tslave\b)', txt, re.M | re.S)
    assert pol_m, 'faction poland block not found'
    extras = []
    extras.extend(moved_forts)

    if 'Sandomierz_Garrison' not in pol_m.group(0):
        extras.append(
            f'; Sandomierz Garrison{eol}'
            f'character\tSandomierz_Garrison, named character, male, age 32, x 198, y 316{eol}'
            f'traits\t\tEthnic_Polish 1 , ReligionStarter 1 , LoyaltyStarter 1{eol}'
            f'army{eol}'
            f'unit\t\tBohemian Bodyguard\t\t\t\texp 0 armour 0 weapon_lvl 0{eol}'
            f'unit\t\tBurg Halberdiers\t\t\t\texp 0 armour 0 weapon_lvl 0{eol}'
            f'unit\t\tBurg Spearmen\t\t\t\t\texp 0 armour 0 weapon_lvl 0{eol}'
            f'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0'
        )
    if 'Poland_Spy' not in pol_m.group(0):
        extras.append(f'character\tPoland_Spy, spy, male, age 26, x 180, y 321')
    if 'Poland_Priest' not in pol_m.group(0):
        extras.append(f'character\tPoland_Priest, priest, male, age 38, x 178, y 321')

    if extras:
        ins_pos = pol_m.end(0)
        txt = txt[:ins_pos] + f'{eol}{eol}'.join(extras) + f'{eol}{eol}' + txt[ins_pos:]
        print(f'descr_strat.txt: added {len(moved_forts)} forts + garrison/spy/priest to poland')

    # 4) Make poland at war with slave (both directions)
    if 'faction_relationships\tpoland,' not in txt:
        anchor = f'faction_relationships\tbohemia,\t\t\t\t\tat_war_with\t\tslave{eol}'
        if anchor in txt:
            txt = txt.replace(
                anchor,
                anchor + f'faction_relationships\tpoland,\t\t\t\t\tat_war_with\t\tslave{eol}',
                1,
            )
    if 'at_war_with\t\tpoland' not in txt:
        anchor2 = f'faction_relationships\tslave,\t\t\t\t\t\tat_war_with\t\tbohemia{eol}'
        if anchor2 in txt:
            txt = txt.replace(
                anchor2,
                anchor2 + f'faction_relationships\tslave,\t\t\t\t\t\tat_war_with\t\tpoland{eol}',
                1,
            )
            print('descr_strat.txt: added mutual war poland <-> slave')

    wr(path, txt, enc)


def fix_welcome_event_order():
    rel = 'data/world/maps/campaign/imperial_campaign/campaign_script.txt'
    path = backup_once(rel)
    cs, enc = rd(path)
    eol = '\r\n' if '\r\n' in cs else '\n'
    pat = re.compile(r'; --- Poland test faction \(#32\) welcome event placeholder ---\r?\nmonitor_event.*?end_monitor\r?\n*', re.S)
    m = pat.search(cs)
    if m:
        blk = m.group(0).rstrip() + f'{eol}{eol}'
        cs = cs[:m.start()] + cs[m.end():]
        # Insert right after the opening `script` line
        sm = re.search(r'^script\s*\r?\n', cs, re.M)
        if sm:
            cs = cs[:sm.end()] + eol + blk + cs[sm.end():]
            wr(path, cs, enc)
            print('campaign_script.txt: moved POLAND_WELCOME_PLACEHOLDER to top of script')


if __name__ == '__main__':
    fix_assets_and_cards()
    fix_edb_policy()
    fix_descr_strat()
    fix_welcome_event_order()
    print('DONE: fix_poland_issues.py')
