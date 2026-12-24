"""Wire FoC 2.0 imported unit recruitment into Tsardoms-3.0 (idempotent).

Edits:
  - data/world/maps/base/descr_regions.txt (adds buda, cilli, ferrara, core_kiev tags)
  - data/export_descr_buildings.txt (adds recruit_pool rules + GOTHIC_ARMOR swap)
  - data/world/maps/campaign/imperial_campaign/descr_mercenaries.txt
    (adds new northern regions + Hussite & steppe mercenary pools)
"""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
BK = f'{TS}/_backup_pre_unit_recruitment'


def backup_once(rel):
    src = f'{TS}/{rel}'
    dst = f'{BK}/{rel}'
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return dst


def rd(path):
    raw = open(path, 'rb').read()
    if raw[:2] == b'\xff\xfe':
        return raw[2:].decode('utf-16-le'), 'u16'
    if raw[:3] == b'\xef\xbb\xbf':
        return raw[3:].decode('utf-8'), 'u8bom'
    return raw.decode('latin-1'), 'latin1'


def wr(path, text, enc):
    data = {
        'u16': b'\xff\xfe' + text.encode('utf-16-le'),
        'u8bom': b'\xef\xbb\xbf' + text.encode('utf-8'),
        'latin1': text.encode('latin-1'),
    }[enc]
    open(path, 'wb').write(data)


def update_descr_regions():
    rel = 'data/world/maps/base/descr_regions.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    additions = {
        'Buda_Region': 'buda',
        'Cilli_Region': 'cilli',
        'Ferrara_Region': 'ferrara',
        'Kyiv_Region': 'core_kiev',
    }
    changed = 0
    lines = txt.splitlines(keepends=True)
    for i, ln in enumerate(lines):
        key = ln.strip()
        if key in additions and i + 5 < len(lines):
            res_line = lines[i + 5]
            tag = additions[key]
            if tag not in res_line:
                eol = '\r\n' if res_line.endswith('\r\n') else '\n'
                body = res_line.rstrip('\r\n')
                lines[i + 5] = f'{body}, {tag}{eol}'
                changed += 1
    wr(f'{TS}/{rel}', ''.join(lines), enc)
    print(f'descr_regions.txt updated: {changed} tags added')


def insert_into_capability(lines, building_name, level_name, new_entries):
    """Insert lines right after 'capability\\n{' of building_name -> level_name."""
    if not new_entries:
        return 0
    in_b = False
    in_l = False
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if re.match(rf'^building\s+{re.escape(building_name)}\s*$', s):
            in_b = True
            in_l = False
            i += 1
            continue
        if in_b and re.match(r'^building\s+', s):
            break
        if in_b and not in_l:
            if re.match(rf'^{re.escape(level_name)}\s+(?:(?:city|castle)\s+)?requires\b', s):
                in_l = True
                i += 1
                continue
        if in_b and in_l:
            if re.match(r'^capability\s*$', s):
                # find opening '{'
                j = i + 1
                while j < len(lines) and '{' not in lines[j]:
                    j += 1
                if j < len(lines):
                    eol = '\r\n' if lines[j].endswith('\r\n') else '\n'
                    indent = '                '
                    payload = [f'{indent}{e}{eol}' for e in new_entries]
                    lines[j + 1:j + 1] = payload
                    return len(new_entries)
        i += 1
    print(f'WARN: could not find {building_name} -> {level_name}')
    return 0


def update_edb():
    rel = 'data/export_descr_buildings.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    lines = txt.splitlines(keepends=True)

    # 0) Declare new hidden resources on the `hidden_resources` header line
    extra_hr = ['buda', 'cilli', 'core_kiev', 'ferrara', 'krakow', 'prague']
    for i, ln in enumerate(lines):
        if ln.startswith('hidden_resources '):
            eol = '\r\n' if ln.endswith('\r\n') else '\n'
            cur = ln.rstrip('\r\n').split()
            existing = set(cur[1:])
            to_add = [r for r in extra_hr if r not in existing]
            if to_add:
                lines[i] = ' '.join(cur + to_add) + eol
            print(f'hidden_resources header updated: +{len(to_add)} tags ({to_add})')
            break

    # 1) Gate Mounted Sergeants by `and not event_counter GOTHIC_ARMOR 1` for German/Hungarian-Croatian factions
    ms_factions = {'hungary', 'croatia', 'austria', 'bavaria', 'bohemia', 'switzerland'}
    ms_gated = 0
    for i, ln in enumerate(lines):
        if 'recruit_pool "Mounted Sergeants"' in ln and 'GOTHIC_ARMOR' not in ln:
            mf = re.search(r'factions\s*\{\s*([^}]+)\}', ln)
            if mf:
                fset = {x.strip() for x in mf.group(1).split(',') if x.strip()}
                if fset and fset.issubset(ms_factions):
                    eol = '\r\n' if ln.endswith('\r\n') else '\n'
                    lines[i] = ln.rstrip('\r\n') + ' and not event_counter GOTHIC_ARMOR 1' + eol
                    ms_gated += 1

    # 2) Insert FoC recruitment entries
    total_added = 0
    HDR = '; --- FoC 2.0 imported units ---'

    entries = {
        ('barracks', 'town_watch'): [
            HDR,
            'recruit_pool "Luchniki Militia"  1   0.1   2  0  requires factions { hungary, moldova, tatars, } and hidden_resource aor_steppe',
            '; recruit_pool "Luchniki Militia"  1   0.1   2  0  requires factions { poland, } and hidden_resource core_tatar ; waiting for poland',
        ],
        ('barracks', 'town_guard'): [
            HDR,
            'recruit_pool "Lithuanian Archers"  1   0.1   2  0  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Luchniki Militia"  1   0.1   2  0  requires factions { hungary, moldova, tatars, } and hidden_resource aor_steppe',
            '; recruit_pool "Rus Axemen"  1   0.125   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('barracks', 'city_watch'): [
            HDR,
            'recruit_pool "Lithuanian Archers"  1   0.1   2  0  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Lithuanian Crossbowmen"  1   0.1   2  0  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Cheremis Arquebusiers"  1   0.084   1  0  requires factions { hungary, moldova, tatars, wallachia, } and hidden_resource aor_steppe and event_counter ARQUEBUS 1',
            'recruit_pool "Szekely Lancers"  1   0.091   1  0  requires factions { hungary, moldova, wallachia, } and hidden_resource aor_transylvania and event_counter HUNGARIAN_HUSSARS 1',
            'recruit_pool "Venetian Halberdiers"  1   0.1   2  0  requires factions { venice, } and hidden_resource core_croatia',
            'recruit_pool "Archontopoula"  1   0.084   1  0  requires factions { venice, genoa, } and hidden_resource core_byzantine',
            '; recruit_pool "Rus Axemen"  1   0.125   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
            '; recruit_pool "Rus Long Spearmen"  1   0.1   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('barracks', 'militia_drill_square'): [
            HDR,
            'recruit_pool "Hussite Halberdiers Bohemia"  1   0.1   2  0  requires factions { bohemia, } and hidden_resource core_bohemia and event_counter HUSSITES 1',
            'recruit_pool "Hussite Pavise Handgunners Bohemia"  1   0.091   1  0  requires factions { bohemia, } and hidden_resource core_bohemia and event_counter HUSSITES 1 and event_counter HANDGUN 1',
            'recruit_pool "Croatian Pavise Hookgunners"  1   0.091   1  0  requires factions { croatia, hungary, bosnia, austria, venice, } and hidden_resource core_croatia and event_counter HANDGUN 1',
            'recruit_pool "Szekely Lancers"  1   0.1   2  0  requires factions { hungary, moldova, wallachia, } and hidden_resource aor_transylvania and event_counter HUNGARIAN_HUSSARS 1',
            'recruit_pool "Venetian Halberdiers"  1   0.1   2  0  requires factions { venice, } and hidden_resource core_croatia',
            'recruit_pool "Archontopoula"  1   0.091   1  0  requires factions { venice, genoa, } and hidden_resource core_byzantine',
            'recruit_pool "Lithuanian Crossbowmen"  1   0.1   2  0  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Cheremis Arquebusiers"  1   0.1   2  0  requires factions { hungary, moldova, tatars, wallachia, } and hidden_resource aor_steppe and event_counter ARQUEBUS 1',
            '; recruit_pool "Rus Pavise Crossbowmen"  1   0.1   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
            '; recruit_pool "Rus Long Spearmen"  1   0.125   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('barracks', 'militia_barracks'): [
            HDR,
            'recruit_pool "Hussite Halberdiers Bohemia"  1   0.125   2  0  requires factions { bohemia, } and hidden_resource core_bohemia and event_counter HUSSITES 1',
            'recruit_pool "Hussite Pavise Handgunners Bohemia"  1   0.1   2  0  requires factions { bohemia, } and hidden_resource core_bohemia and event_counter HUSSITES 1 and event_counter HANDGUN 1',
            'recruit_pool "Croatian Pavise Hookgunners"  1   0.1   2  0  requires factions { croatia, hungary, bosnia, austria, venice, } and hidden_resource core_croatia and event_counter HANDGUN 1',
            'recruit_pool "Eastern Musketeer"  1   0.084   1  0  requires factions { hungary, moldova, wallachia, serbia, bosnia, albania, } and hidden_resource aor_steppe and event_counter MUSKET_INVENTED 1',
            'recruit_pool "Eastern Musketeer"  1   0.084   1  0  requires factions { hungary, moldova, wallachia, serbia, bosnia, albania, } and hidden_resource aor_transylvania and event_counter MUSKET_INVENTED 1',
            'recruit_pool "Eastern Musketeer"  1   0.084   1  0  requires factions { hungary, moldova, wallachia, serbia, bosnia, albania, } and hidden_resource core_romania and event_counter MUSKET_INVENTED 1',
            'recruit_pool "Eastern Musketeer"  1   0.084   1  0  requires factions { hungary, moldova, wallachia, serbia, bosnia, albania, } and hidden_resource core_bosnia and event_counter MUSKET_INVENTED 1',
            'recruit_pool "Szekely Lancers"  1   0.125   2  0  requires factions { hungary, moldova, wallachia, } and hidden_resource aor_transylvania and event_counter HUNGARIAN_HUSSARS 1',
            'recruit_pool "Venetian Halberdiers"  1   0.125   2  0  requires factions { venice, } and hidden_resource core_croatia',
            'recruit_pool "Ducal Guard Spearmen"  0   0.084   1  0  requires factions { all, } and hidden_resource core_kiev',
            'recruit_pool "Balestreri Estensi"  0   0.084   1  0  requires factions { all, } and hidden_resource ferrara and event_counter GOTHIC_ARMOR 1',
            '; recruit_pool "Rus Pavise Crossbowmen"  1   0.125   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('barracks', 'army_barracks'): [
            HDR,
            'recruit_pool "Hussite Halberdiers Bohemia"  1   0.125   2  1  requires factions { bohemia, } and hidden_resource core_bohemia and event_counter HUSSITES 1',
            'recruit_pool "Hussite Pavise Handgunners Bohemia"  1   0.125   2  0  requires factions { bohemia, } and hidden_resource core_bohemia and event_counter HUSSITES 1 and event_counter HANDGUN 1',
            'recruit_pool "Eastern Musketeer"  1   0.1   2  0  requires factions { hungary, moldova, wallachia, serbia, bosnia, albania, } and hidden_resource aor_steppe and event_counter MUSKET_INVENTED 1',
            'recruit_pool "Ducal Guard Spearmen"  0   0.1   1  0  requires factions { all, } and hidden_resource core_kiev',
            'recruit_pool "Balestreri Estensi"  0   0.1   1  0  requires factions { all, } and hidden_resource ferrara and event_counter GOTHIC_ARMOR 1',
            'recruit_pool "Cillian Knights"  0   0.084   1  0  requires factions { all, } and hidden_resource cilli and event_counter GOTHIC_ARMOR 1',
            'recruit_pool "Burgundian Guard Archers"  0   0.084   1  0  requires factions { austria, } and hidden_resource core_austria and event_counter BURGUNDIAN_UNITS 1',
        ],
        ('barracks', 'royal_armoury'): [
            HDR,
            'recruit_pool "Ducal Guard Spearmen"  0   0.1   2  0  requires factions { all, } and hidden_resource core_kiev',
            'recruit_pool "Balestreri Estensi"  0   0.1   2  0  requires factions { all, } and hidden_resource ferrara and event_counter GOTHIC_ARMOR 1',
            'recruit_pool "Cillian Knights"  0   0.1   1  0  requires factions { all, } and hidden_resource cilli and event_counter GOTHIC_ARMOR 1',
            'recruit_pool "Burgundian Guard Archers"  0   0.1   1  0  requires factions { austria, } and hidden_resource core_austria and event_counter BURGUNDIAN_UNITS 1',
        ],
        ('castle_barracks', 'drill_square'): [
            HDR,
            'recruit_pool "Lithuanian Spearmen"  1   0.1   2  0  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Rus Horse Archers"  1   0.1   2  0  requires factions { all, } and hidden_resource aor_steppe',
            '; recruit_pool "Polish Horse Archers"  1   0.091   1  0  requires factions { poland, } and event_counter GOTHIC_ARMOR 1 ; waiting for poland',
        ],
        ('castle_barracks', 'barracks'): [
            HDR,
            'recruit_pool "Lithuanian Spearmen"  1   0.125   2  0  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Rus Horse Archers"  1   0.125   2  0  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Croatian Pavise Spearmen"  1   0.1   2  0  requires factions { croatia, hungary, bosnia, austria, venice, } and hidden_resource core_croatia',
            '; recruit_pool "Polish Horse Archers"  1   0.1   2  0  requires factions { poland, } and event_counter GOTHIC_ARMOR 1 ; waiting for poland',
            '; recruit_pool "Rus Guard Axemen"  1   0.1   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
            '; recruit_pool "Dvor Horse Archers"  1   0.084   1  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('castle_barracks', 'armoury'): [
            HDR,
            'recruit_pool "Lithuanian Spearmen"  1   0.125   2  1  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Rus Horse Archers"  1   0.125   2  1  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Croatian Pavise Spearmen"  1   0.125   2  1  requires factions { croatia, hungary, bosnia, austria, venice, } and hidden_resource core_croatia',
            'recruit_pool "Cillian Knights"  0   0.084   1  0  requires factions { all, } and hidden_resource cilli and event_counter GOTHIC_ARMOR 1',
            'recruit_pool "Welsche Garde"  0   0.084   1  0  requires factions { austria, } and hidden_resource core_austria and event_counter BURGUNDIAN_UNITS 1',
            '; recruit_pool "Rus Guard Axemen"  1   0.125   2  1  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
            '; recruit_pool "Dvor Horse Archers"  1   0.1   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('missiles', 'archery_range'): [
            HDR,
            'recruit_pool "Hussite Pavise Crossbowmen Bohemia"  1   0.1   2  0  requires factions { bohemia, } and hidden_resource core_bohemia and event_counter HUSSITES 1',
            'recruit_pool "Croatian Pavise Crossbowmen"  1   0.1   2  0  requires factions { croatia, hungary, bosnia, austria, venice, } and hidden_resource core_croatia',
        ],
        ('missiles', 'marksmans_range'): [
            HDR,
            'recruit_pool "Hussite Pavise Crossbowmen Bohemia"  1   0.125   2  0  requires factions { bohemia, } and hidden_resource core_bohemia and event_counter HUSSITES 1',
            'recruit_pool "Croatian Pavise Crossbowmen"  1   0.125   2  0  requires factions { croatia, hungary, bosnia, austria, venice, } and hidden_resource core_croatia',
            'recruit_pool "Burgundian Guard Archers"  0   0.084   1  0  requires factions { austria, } and hidden_resource core_austria and event_counter BURGUNDIAN_UNITS 1',
            '; recruit_pool "Dismounted Dvor"  1   0.1   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('feudal_barracks', 'feudal_muster_field'): [
            HDR,
            'recruit_pool "Lesser Knights"  1   0.067   1  0  requires factions { hungary, croatia, austria, bavaria, bohemia, switzerland, } and event_counter GOTHIC_ARMOR 1',
            '; recruit_pool "Lesser Knights"  1   0.067   1  0  requires factions { poland, } and event_counter GOTHIC_ARMOR 1 ; waiting for poland',
            '; recruit_pool "Boyars Sons"  1   0.084   1  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('feudal_barracks', 'feudal_drilling_field'): [
            HDR,
            'recruit_pool "Lesser Knights"  1   0.091   2  0  requires factions { hungary, croatia, austria, bavaria, bohemia, switzerland, } and event_counter GOTHIC_ARMOR 1',
            '; recruit_pool "Lesser Knights"  1   0.091   2  0  requires factions { poland, } and event_counter GOTHIC_ARMOR 1 ; waiting for poland',
            '; recruit_pool "Boyars Sons"  1   0.1   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('feudal_barracks', 'feudal_banner_field'): [
            HDR,
            'recruit_pool "Lesser Knights"  1   0.125   2  0  requires factions { hungary, croatia, austria, bavaria, bohemia, switzerland, } and event_counter GOTHIC_ARMOR 1',
            '; recruit_pool "Lesser Knights"  1   0.125   2  0  requires factions { poland, } and event_counter GOTHIC_ARMOR 1 ; waiting for poland',
            '; recruit_pool "Boyars Sons"  1   0.125   2  0  requires factions { kiev, } and hidden_resource core_kiev ; waiting for kiev',
        ],
        ('mercenary_barracks', 'mercenary_camp'): [
            HDR,
            'recruit_pool "Rus Javelinmen"  1   0.1   2  0  requires factions { all, } and hidden_resource aor_steppe',
        ],
        ('mercenary_barracks', 'mercenary_quarters'): [
            HDR,
            'recruit_pool "Rus Javelinmen"  1   0.125   2  0  requires factions { all, } and hidden_resource aor_steppe',
            'recruit_pool "Serbian Gusars Mercs"  1   0.084   1  0  requires factions { all, } and event_counter SERBIAN_HUSSARS 1',
        ],
        ('mercenary_barracks', 'mercenary_barracks'): [
            HDR,
            'recruit_pool "Serbian Gusars Mercs"  1   0.1   2  0  requires factions { all, } and event_counter SERBIAN_HUSSARS 1',
            'recruit_pool "Black Band Arquebusiers"  1   0.077   1  0  requires factions { florence, milan, genoa, venice, trinacria, austria, switzerland, } and event_counter MUSKET_INVENTED 1',
        ],
        ('saxon_trade', 'saxon_quarter'): [
            HDR,
            'recruit_pool "Saxon Gunners"  1   0.084   1  0  requires factions { all, } and hidden_resource saxon_quarter and event_counter HANDGUN 1',
        ],
        ('hinterland_landmarks_royal_palace', 'royal_palace'): [
            HDR,
            'recruit_pool "Royal Hussars"  0   0.084   1  0  requires factions { all, } and hidden_resource buda and event_counter HUNGARIAN_HUSSARS 1',
            'recruit_pool "Ducal Guard Spearmen"  0   0.1   1  0  requires factions { all, } and hidden_resource core_kiev',
            '; recruit_pool "Krakow Banner"  0   0.084   1  0  requires factions { poland, } and hidden_resource krakow and event_counter GOTHIC_ARMOR 1 ; waiting for poland',
        ],
    }

    for (bname, lname), elist in entries.items():
        total_added += insert_into_capability(lines, bname, lname, elist)

    wr(f'{TS}/{rel}', ''.join(lines), enc)
    print(f'export_descr_buildings.txt updated: {ms_gated} Mounted Sergeants gated, {total_added} lines inserted')


def update_mercenaries():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_mercenaries.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    eol = '\r\n' if '\r\n' in txt else '\n'

    # 1) Add new northern regions to existing pools
    region_adds = {
        'Bohemia': ['Prague_Region', 'Opava_Region'],
        'Hungary_1': ['Cremnicia_Region'],
        'Germany': ['Nurnberg_Region'],
        'Germany_1': ['Urach_Region', 'Heidelberg_Region', 'Frankfurt_Region'],
        'Ruthenia': ['Lwow_Region', 'Krzemieniec_Region'],
        'Steppe_1': ['Kyiv_Region', 'Cherkasy_Region'],
    }
    for pool, regs in region_adds.items():
        pat = re.compile(rf'(^pool\s+{re.escape(pool)}\s*\r?\n\s*regions\s+)([^\r\n]+)', re.M)
        m = pat.search(txt)
        if m:
            cur = m.group(2).strip()
            missing = [r for r in regs if r not in cur.split()]
            if missing:
                txt = txt[:m.start(2)] + cur + ' ' + ' '.join(missing) + txt[m.end(2):]

    # 2) Add Hussite mercenaries (from 1419) to Bohemia, Austria, Slovenia, Hungary_1, Hungary_5, Germany
    hussite_lines = [
        '\tunit Hussite Halberdiers\t\texp 0 cost 750 replenish 0.08 - 0.10 max 1 initial 0 start_year 1419 religions { catholic orthodox heretic }',
        '\tunit Hussite Pavise Crossbowmen\texp 0 cost 650 replenish 0.08 - 0.10 max 1 initial 0 start_year 1419 religions { catholic orthodox heretic }',
        '\tunit Hussite Pavise Handgunners\texp 0 cost 600 replenish 0.08 - 0.10 max 1 initial 0 start_year 1419 religions { catholic orthodox heretic }',
    ]
    for pool in ('Bohemia', 'Austria', 'Austria_1', 'Austria_2', 'Slovenia', 'Hungary_1', 'Hungary_5', 'Germany'):
        m = re.search(rf'(^pool\s+{re.escape(pool)}\s*\r?\n\s*regions\s+[^\r\n]+\r?\n)', txt, re.M)
        if m:
            end_pool = txt.find('\npool ', m.end())
            if end_pool == -1:
                end_pool = len(txt)
            chunk = txt[m.end():end_pool]
            if 'Hussite Halberdiers' not in chunk:
                insert = eol.join(hussite_lines) + eol
                txt = txt[:m.end()] + insert + txt[m.end():]

    # 3) Add Rus Javelinmen to Ruthenia & Steppe pools
    steppe_lines = [
        '\tunit Rus Javelinmen\t\t\texp 0 cost 480 replenish 0.08 - 0.12 max 2 initial 0 religions { catholic orthodox heretic }',
    ]
    for pool in ('Ruthenia', 'Lithuania', 'Steppe_1', 'Steppe_2'):
        m = re.search(rf'(^pool\s+{re.escape(pool)}\s*\r?\n\s*regions\s+[^\r\n]+\r?\n)', txt, re.M)
        if m:
            end_pool = txt.find('\npool ', m.end())
            if end_pool == -1:
                end_pool = len(txt)
            chunk = txt[m.end():end_pool]
            if 'Rus Javelinmen' not in chunk:
                txt = txt[:m.end()] + eol.join(steppe_lines) + eol + txt[m.end():]

    # 3b) Add Szekely Lancers (from 1470, matching HUNGARIAN_HUSSARS) to Transylvania, Moldova, and Hungary pools
    szekely_lines = {
        'Transilvania_1': '\tunit Szekely Lancers\t\texp 0 cost 720 replenish 0.08 - 0.10 max 2 initial 0 start_year 1470',
        'Transilvania_2': '\tunit Szekely Lancers\t\texp 0 cost 720 replenish 0.08 - 0.10 max 2 initial 0 start_year 1470',
        'Moldova': '\tunit Szekely Lancers\t\texp 0 cost 720 replenish 0.08 - 0.10 max 1 initial 0 start_year 1470',
        'Hungary_1': '\tunit Szekely Lancers\t\texp 0 cost 720 replenish 0.08 - 0.10 max 1 initial 0 start_year 1470',
        'Hungary_2': '\tunit Szekely Lancers\t\texp 0 cost 720 replenish 0.08 - 0.10 max 1 initial 0 start_year 1470',
        'Hungary_3': '\tunit Szekely Lancers\t\texp 0 cost 720 replenish 0.08 - 0.10 max 1 initial 0 start_year 1470',
        'Hungary_5': '\tunit Szekely Lancers\t\texp 0 cost 720 replenish 0.08 - 0.10 max 1 initial 0 start_year 1470',
    }
    for pool, line in szekely_lines.items():
        m = re.search(rf'(^pool\s+{re.escape(pool)}\s*\r?\n\s*regions\s+[^\r\n]+\r?\n)', txt, re.M)
        if m:
            end_pool = txt.find('\npool ', m.end())
            if end_pool == -1:
                end_pool = len(txt)
            chunk = txt[m.end():end_pool]
            if 'Szekely Lancers' not in chunk:
                txt = txt[:m.end()] + line + eol + txt[m.end():]

    # 4) Append Poland pool (Krakow_Region, Pilzno_Region) with Hussite mercs
    if '\npool Poland' not in txt and not txt.startswith('pool Poland'):
        pol_pool = (
            f'{eol}{eol}pool Poland{eol}'
            f'\tregions Krakow_Region Pilzno_Region{eol}'
            f'{eol.join(hussite_lines)}{eol}'
        )
        txt = txt.rstrip() + pol_pool

    wr(f'{TS}/{rel}', txt, enc)
    print('descr_mercenaries.txt updated successfully')


if __name__ == '__main__':
    update_descr_regions()
    update_edb()
    update_mercenaries()
