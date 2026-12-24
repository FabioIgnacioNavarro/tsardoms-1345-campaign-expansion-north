"""Round 2 fixes for Poland (#32):
  1) Replace data/banners/symbols15.tga with FoC 2.0's Poland banner (symbols23.tga)
  2) Fix `{Krakow_Region}Lesser Poland` -> `{Krakow_Region}Pequeña Polonia`
  3) Replace hardcoded Poland_Priest / Poland_Spy with Polish names, traits, and moved coords
  4) Enable unit recruitment for poland in EDB + EDU (fixing ownership warnings too)
"""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
BK = f'{TS}/_backup_pre_poland_r2'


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


def fix_banner():
    backup_once('data/banners/symbols15.tga')
    src = f'{FC}/data/banners/symbols23.tga'
    dst = f'{TS}/data/banners/symbols15.tga'
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print('Replaced data/banners/symbols15.tga with FoC Poland banner (symbols23.tga)')


def fix_lesser_poland():
    rel = 'data/text/imperial_campaign_regions_and_settlement_names.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    if '{Krakow_Region}Lesser Poland' in txt:
        txt = txt.replace('{Krakow_Region}Lesser Poland', '{Krakow_Region}Pequeña Polonia')
        wr(path, txt, enc)
        sb = f'{TS}/data/text/imperial_campaign_regions_and_settlement_names.txt.strings.bin'
        if os.path.exists(sb):
            os.remove(sb)
        print('Renamed {Krakow_Region}Lesser Poland -> Pequeña Polonia')


def fix_agents():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    eol = '\r\n' if '\r\n' in txt else '\n'

    # Replace Poland_Spy (away from Krakow, real Polish name + traits)
    old_spy = 'character\tPoland_Spy, spy, male, age 26, x 180, y 321'
    new_spy = (
        f'character\tJan, spy, male, age 26, x 183, y 321{eol}'
        f'traits\t\tEthnic_Polish 1 , GoodSpy 1 , Loyal 1'
    )
    if old_spy in txt:
        txt = txt.replace(old_spy, new_spy, 1)
        print('Updated spy -> Jan (183, 321) with Ethnic_Polish & GoodSpy traits')

    # Replace Poland_Priest (away from Krakow, real Polish name + traits)
    old_priest = 'character\tPoland_Priest, priest, male, age 38, x 178, y 321'
    new_priest = (
        f'character\tMarek, priest, male, age 38, x 175, y 321{eol}'
        f'traits\t\tEthnic_Polish 1 , ReligionStarter 1 , NaturalPriestSkill 1 , GoodDenouncer 1'
    )
    if old_priest in txt:
        txt = txt.replace(old_priest, new_priest, 1)
        print('Updated priest -> Marek (175, 321) with Ethnic_Polish & Priest traits')

    wr(path, txt, enc)


def fix_unit_recruitment_and_edu():
    # 1) Add poland to EDU ownership/era for units referenced by `all` or Poland EDB
    rel_edu = 'data/export_descr_unit.txt'
    path_edu = backup_once(rel_edu)
    edu, edu_enc = rd(path_edu)
    give_pol = {
        'Burg Halberdiers', 'Burg Spearmen', 'Burg Crossbowmen',
        'Pavise Crossbowmen', 'Polish Lancers', 'Polish Horse Archers',
        'Royal Hussars', 'Ducal Guard Spearmen', 'Balestreri Estensi',
        'Cillian Knights', 'Rus Horse Archers', 'Peasants',
    }
    def add_pol(m):
        blk = m.group(0)
        uname = m.group(1).strip()
        if uname not in give_pol:
            return blk
        lines = blk.splitlines(keepends=True)
        for i, ln in enumerate(lines):
            if re.match(r'^(?:ownership|era\s+\d+)\s+', ln) and 'poland' not in ln:
                eol = '\r\n' if ln.endswith('\r\n') else '\n'
                body = ln.rstrip('\r\n')
                if ';' in body:
                    left, right = body.split(';', 1)
                    lines[i] = f'{left.rstrip()}, poland ;{right}{eol}'
                else:
                    lines[i] = f'{body}, poland{eol}'
        return ''.join(lines)
    edu = re.sub(r'^type\s+([^\r\n]+)\r?\n.*?(?=\r?\ntype\s|\Z)', add_pol, edu, flags=re.M | re.S)
    wr(path_edu, edu, edu_enc)
    print(f'export_descr_unit.txt: ensured poland ownership on {len(give_pol)} units')

    # 2) Add core Polish recruit_pool lines to city barracks / missiles / castle_barracks
    rel_edb = 'data/export_descr_buildings.txt'
    path_edb = backup_once(rel_edb)
    edb, edb_enc = rd(path_edb)
    lines = edb.splitlines(keepends=True)

    HDR = '; --- Poland core recruitment ---'
    additions = {
        ('barracks', 'town_watch'): [
            HDR,
            'recruit_pool "Peasants"  1   0.15   3  0  requires factions { poland, }',
            'recruit_pool "Burg Spearmen"  1   0.1   2  0  requires factions { poland, }',
        ],
        ('barracks', 'town_guard'): [
            HDR,
            'recruit_pool "Burg Spearmen"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Burg Crossbowmen"  1   0.1   2  0  requires factions { poland, }',
        ],
        ('barracks', 'city_watch'): [
            HDR,
            'recruit_pool "Burg Halberdiers"  1   0.1   2  0  requires factions { poland, }',
            'recruit_pool "Burg Crossbowmen"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Burg Spearmen"  1   0.125   2  0  requires factions { poland, }',
        ],
        ('barracks', 'militia_drill_square'): [
            HDR,
            'recruit_pool "Burg Halberdiers"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Pavise Crossbowmen"  1   0.1   2  0  requires factions { poland, }',
            'recruit_pool "Burg Crossbowmen"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Polish Lancers"  1   0.084   1  0  requires factions { poland, }',
        ],
        ('barracks', 'militia_barracks'): [
            HDR,
            'recruit_pool "Burg Halberdiers"  1   0.15   3  0  requires factions { poland, }',
            'recruit_pool "Pavise Crossbowmen"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Polish Lancers"  1   0.1   2  0  requires factions { poland, }',
        ],
        ('castle_barracks', 'drill_square'): [
            HDR,
            'recruit_pool "Burg Spearmen"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Polish Lancers"  1   0.1   2  0  requires factions { poland, }',
        ],
        ('castle_barracks', 'barracks'): [
            HDR,
            'recruit_pool "Burg Halberdiers"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Polish Lancers"  1   0.125   2  0  requires factions { poland, }',
        ],
        ('missiles', 'archery_range'): [
            HDR,
            'recruit_pool "Burg Crossbowmen"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Pavise Crossbowmen"  1   0.1   2  0  requires factions { poland, }',
        ],
    }

    total = 0
    for (bname, lname), elist in additions.items():
        if f'; --- Poland core recruitment ---' in edb:
            pass
        in_b = False
        in_l = False
        for i, ln in enumerate(lines):
            s = ln.strip()
            if re.match(rf'^building\s+{re.escape(bname)}\s*$', s):
                in_b = True
                in_l = False
                continue
            if in_b and re.match(r'^building\s+', s):
                break
            if in_b and not in_l and re.match(rf'^{re.escape(lname)}\s+(?:(?:city|castle)\s+)?requires\b', s):
                in_l = True
                continue
            if in_b and in_l and re.match(r'^capability\s*$', s):
                j = i + 1
                while j < len(lines) and '{' not in lines[j]:
                    j += 1
                if j < len(lines):
                    eol = '\r\n' if lines[j].endswith('\r\n') else '\n'
                    # Idempotency check
                    if j + 1 < len(lines) and HDR in lines[j + 1]:
                        break
                    payload = [f'                {e}{eol}' for e in elist]
                    lines[j + 1:j + 1] = payload
                    total += len(elist)
                break

    edb = ''.join(lines)
    wr(path_edb, edb, edb_enc)
    no_com = re.sub(r';[^\r\n]*', '', edb)
    print(f'export_descr_buildings.txt: added {total} Poland recruitment lines | braces diff={no_com.count("{") - no_com.count("}")}')


if __name__ == '__main__':
    fix_banner()
    fix_lesser_poland()
    fix_agents()
    fix_unit_recruitment_and_edu()
    print('DONE: fix_poland_round2.py')
