"""Port `poland_settlement_policy` directly from FoC 2.0 into Tsardoms-3.0.

Also:
  - Copies all 17 #northern_european_poland_*.tga building icons from FoC 2.0
  - Copies text strings from FoC Spanish addon (fallback FoC EN) into export_buildings.txt
  - Declares `core_poland` in EDB hidden_resources header & adds it to Krakow_Region + Pilzno_Region
  - Clones `or building_present_min_level poland_settlement_policy poland_<lvl>` next to
    every `bohemia_settlement_policy bohemia_<lvl>` in EDB building conditions
  - Removes `poland,` from `bohemia_settlement_policy`
  - Switches Krakow_Region & Pilzno_Region in descr_strat.txt to `poland_settlement_policy poland_core_region`
"""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
FC_ES = r'mods/Fall_of_Constantinople_2.0_ESPAOL_addon_more_upkeep_in_forts'
BK = f'{TS}/_backup_pre_poland_policy'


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


def copy_icons():
    src_dir = f'{FC}/data/ui/northern_european/buildings'
    dst_dir = f'{TS}/data/ui/northern_european/buildings'
    os.makedirs(dst_dir, exist_ok=True)
    n = 0
    for fn in os.listdir(src_dir):
        if 'poland' in fn.lower() and fn.lower().endswith('.tga'):
            shutil.copy2(f'{src_dir}/{fn}', f'{dst_dir}/{fn}')
            n += 1
    print(f'Copied Poland policy icons: {n}')


def update_descr_regions():
    rel = 'data/world/maps/base/descr_regions.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    lines = txt.splitlines(keepends=True)
    added = 0
    for i, ln in enumerate(lines):
        if ln.strip() in ('Krakow_Region', 'Pilzno_Region') and i + 5 < len(lines):
            rl = lines[i + 5]
            if 'core_poland' not in rl:
                eol = '\r\n' if rl.endswith('\r\n') else '\n'
                lines[i + 5] = rl.rstrip('\r\n') + ', core_poland' + eol
                added += 1
    wr(path, ''.join(lines), enc)
    print(f'descr_regions.txt: added core_poland to {added} regions')


def update_edb():
    rel = 'data/export_descr_buildings.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    eol = '\r\n' if '\r\n' in txt else '\n'

    # 1) Add core_poland to hidden_resources header
    def add_hr(m):
        words = m.group(0).split()
        if 'core_poland' not in words:
            words.append('core_poland')
        return ' '.join(words)
    txt = re.sub(r'^hidden_resources\s+[^\r\n]+', add_hr, txt, count=1, flags=re.M)

    # 2) Remove `poland,` from bohemia_settlement_policy
    mb = re.search(r'(^building\s+bohemia_settlement_policy\s*\r?\n\{.*?)(?=^building\s+)', txt, re.M | re.S)
    assert mb, 'bohemia_settlement_policy not found'
    clean_b = mb.group(1).replace('bohemia, poland,', 'bohemia,')
    txt = txt[:mb.start(1)] + clean_b + txt[mb.end(1):]

    # 3) Insert FoC's poland_settlement_policy right after bohemia_settlement_policy
    if 'building poland_settlement_policy' not in txt:
        fc_edb, _ = rd(f'{FC}/data/export_descr_buildings.txt')
        mp = re.search(r'(^building\s+poland_settlement_policy\s*\r?\n\{.*?)(?=^building\s+)', fc_edb, re.M | re.S)
        assert mp, 'poland_settlement_policy not found in FoC EDB'
        pblk = mp.group(1).rstrip() + eol + eol
        mb2 = re.search(r'(^building\s+bohemia_settlement_policy\s*\r?\n\{.*?)(?=^building\s+)', txt, re.M | re.S)
        txt = txt[:mb2.end(1)] + pblk + txt[mb2.end(1):]
        print('export_descr_buildings.txt: inserted FoC poland_settlement_policy')

    # 4) Clone every `building_present_min_level bohemia_settlement_policy bohemia_<lvl>`
    #    in `requires` lines as `... or building_present_min_level poland_settlement_policy poland_<lvl>`
    #    (skipping lines inside bohemia_settlement_policy / poland_settlement_policy themselves)
    def add_pol_clause(line):
        if 'poland_settlement_policy' in line:
            return line
        if 'bohemia_settlement_policy' not in line:
            return line
        if not re.search(r'\brequires\b', line):
            return line
        # Avoid modifying unit-specific recruit_pool lines (only building unlock conditions)
        if 'recruit_pool' in line:
            return line
        return re.sub(
            r'building_present_min_level\s+bohemia_settlement_policy\s+bohemia_([a-z0-9_]+)',
            r'building_present_min_level bohemia_settlement_policy bohemia_\1 or building_present_min_level poland_settlement_policy poland_\1',
            line,
        )

    lines = txt.splitlines(keepends=True)
    cloned = 0
    for i, ln in enumerate(lines):
        new_ln = add_pol_clause(ln)
        if new_ln != ln:
            lines[i] = new_ln
            cloned += 1
    txt = ''.join(lines)
    wr(path, txt, enc)
    print(f'export_descr_buildings.txt: enabled poland_settlement_policy on {cloned} building conditions')


def update_export_buildings_txt():
    rel = 'data/text/export_buildings.txt'
    path = backup_once(rel)
    ts_txt, ts_enc = rd(path)
    eol = '\r\n' if '\r\n' in ts_txt else '\n'

    def parse_dict(raw_txt):
        d = {}
        for ln in raw_txt.splitlines():
            m = re.match(r'^\{([^}]+)\}(.*)$', ln)
            if m:
                d[m.group(1)] = m.group(2).rstrip('\r')
        return d

    es_path = f'{FC_ES}/{rel}'
    es_d = parse_dict(rd(es_path)[0]) if os.path.exists(es_path) else {}
    en_d = parse_dict(rd(f'{FC}/{rel}')[0])

    # Collect all keys mentioning poland_settlement_policy or any level inside it
    keys = sorted({
        k for k in (set(es_d) | set(en_d))
        if k.startswith(('poland_settlement_policy', 'poland_basic_administration',
                         'poland_autonomy', 'poland_forced_assimilation',
                         'poland_territory_cession', 'poland_core_region',
                         'poland_region_capital', 'poland_regional_capital'))
    })
    add = []
    for k in keys:
        if f'{{{k}}}' not in ts_txt:
            val = es_d.get(k) or en_d.get(k)
            if val is not None:
                add.append(f'{{{k}}}{val}')
    if add:
        ts_txt = ts_txt.rstrip() + eol + eol.join(add) + eol
        wr(path, ts_txt, ts_enc)
        sb = f'{TS}/data/text/export_buildings.txt.strings.bin'
        if os.path.exists(sb):
            os.remove(sb)
    print(f'export_buildings.txt: added {len(add)} Poland policy strings')


def update_descr_strat():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    changed = 0
    for reg in ('Krakow_Region', 'Pilzno_Region'):
        pat = re.compile(rf'(region\s+{reg}\b.*?)(?=\r?\n\}})', re.S)
        m = pat.search(txt)
        if m and 'bohemia_settlement_policy bohemia_core_region' in m.group(1):
            new_blk = m.group(1).replace(
                'bohemia_settlement_policy bohemia_core_region',
                'poland_settlement_policy poland_core_region',
            )
            txt = txt[:m.start(1)] + new_blk + txt[m.end(1):]
            changed += 1
    wr(path, txt, enc)
    print(f'descr_strat.txt: switched {changed} regions to poland_settlement_policy')


if __name__ == '__main__':
    copy_icons()
    update_descr_regions()
    update_edb()
    update_export_buildings_txt()
    update_descr_strat()
    print('DONE: poland_settlement_policy ported from FoC 2.0')
