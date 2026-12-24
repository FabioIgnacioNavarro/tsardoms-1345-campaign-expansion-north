"""Import all 38 combat units (non-agent) from Fall_of_Constantinople_2.0 into Tsardoms-3.0."""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
FC_ES = r'mods/Fall_of_Constantinople_2.0_ESPAOL_addon_more_upkeep_in_forts'
BK = f'{TS}/_backup_pre_unit_import'


def rd(path):
    raw = open(path, 'rb').read()
    if raw[:2] == b'\xff\xfe':
        return raw[2:].decode('utf-16-le'), 'u16'
    if raw[:3] == b'\xef\xbb\xbf':
        return raw[3:].decode('utf-8'), 'u8bom'
    return raw.decode('utf-8', errors='ignore'), 'u8'


def wr(path, text, enc):
    data = {'u16': b'\xff\xfe' + text.encode('utf-16-le'),
            'u8bom': b'\xef\xbb\xbf' + text.encode('utf-8'),
            'u8': text.encode('utf-8')}[enc]
    open(path, 'wb').write(data)


def backup_once(rel):
    src = f'{TS}/{rel}'
    dst = f'{BK}/{rel}'
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return dst


def parse_units(text):
    res = {}
    for m in re.finditer(r'^type\s+([^\r\n]+)\r?\n.*?(?=\r?\ntype\s|\Z)', text, re.M | re.S):
        lines = m.group(0).rstrip().splitlines()
        while lines and (not lines[-1].strip() or lines[-1].lstrip().startswith(';')):
            lines.pop()
        res[m.group(1).strip()] = '\n'.join(lines)
    return res


FACTION_MAP = {
    'poland': 'hungary',
    'kiev': 'moldova',
    'wurttemberg': 'austria',
    'ferrara': 'milan',
    'france': 'slave',
}


def remap_factions_line(line):
    if line.startswith('attributes '):
        line = re.sub(r',\s*(?:vassal_help|hussite_unit)\b', '', line)
        line = re.sub(r'\b(?:vassal_help|hussite_unit)\s*,\s*', '', line)
        return line
    mp = re.match(r'^((?:info_pic_dir|card_pic_dir)\s+)(\S+)(.*)$', line)
    if mp:
        return mp.group(1) + FACTION_MAP.get(mp.group(2), mp.group(2)) + mp.group(3)
    m = re.match(r'^((?:ownership|era\s+\d+)\s+)(.+)$', line)
    if not m:
        return line
    prefix, rest = m.group(1), m.group(2)
    comment = ''
    if ';' in rest:
        rest, comment = rest.split(';', 1)
        comment = ' ;' + comment
    seen = []
    for tok in [x.strip() for x in rest.split(',') if x.strip()]:
        mapped = FACTION_MAP.get(tok, tok)
        if mapped not in seen:
            seen.append(mapped)
    return prefix + ', '.join(seen) + comment


def main():
    bk_edu = backup_once('data/export_descr_unit.txt')
    bk_mnt = backup_once('data/descr_mount.txt')
    bk_prj = backup_once('data/descr_projectile.txt')
    bk_bm = backup_once('data/unit_models/battle_models.modeldb')
    bk_eu = backup_once('data/text/export_units.txt')

    ts_edu, ts_edu_enc = rd(bk_edu)
    fc_edu, _ = rd(f'{FC}/data/export_descr_unit.txt')
    ts_units = parse_units(ts_edu)
    fc_units = parse_units(fc_edu)
    _skip = {'Princess'}
    new_names = [k for k in fc_units if k not in ts_units and k not in _skip]
    print(f'Importing {len(new_names)} units from FoC 2.0...')

    # 1) Mounts
    ts_mnt, ts_mnt_enc = rd(bk_mnt)
    fc_mnt, _ = rd(f'{FC}/data/descr_mount.txt')
    mnt_add = []
    for mn in ('poland armoured horse brawler', 'cillian armoured horse brawler', 'gothic armoured horse brawler'):
        if mn not in ts_mnt:
            m = re.search(rf'^type\s+{re.escape(mn)}\b.*?(?=\r?\ntype\s|\Z)', fc_mnt, re.M | re.S)
            if m:
                mnt_add.append(m.group(0).rstrip())
    if mnt_add:
        ts_mnt = ts_mnt.rstrip() + '\r\n\r\n' + '\r\n\r\n'.join(mnt_add) + '\r\n'
        wr(f'{TS}/data/descr_mount.txt', ts_mnt, ts_mnt_enc)
    print('Mounts added:', len(mnt_add))

    # 2) Projectiles
    ts_prj, ts_prj_enc = rd(bk_prj)
    fc_prj, _ = rd(f'{FC}/data/descr_projectile.txt')
    prj_add = []
    for pr in ('elite_mounted_light_crossbow_bolt',):
        if pr not in ts_prj:
            m = re.search(rf'^projectile\s+{re.escape(pr)}\b.*?(?=\r?\nprojectile\s|\Z)', fc_prj, re.M | re.S)
            if m:
                prj_add.append(m.group(0).rstrip())
    if prj_add:
        ts_prj = ts_prj.rstrip() + '\r\n\r\n' + '\r\n\r\n'.join(prj_add) + '\r\n'
        wr(f'{TS}/data/descr_projectile.txt', ts_prj, ts_prj_enc)
    print('Projectiles added:', len(prj_add))

    # 3) battle_models.modeldb + .mesh / .texture assets
    ts_bm, ts_bm_enc = rd(bk_bm)
    fc_bm, _ = rd(f'{FC}/data/unit_models/battle_models.modeldb')
    soldier_models = {re.search(r'^soldier\s+([^,\s]+)', fc_units[k], re.M).group(1) for k in new_names}
    ug_models = {
        x.strip()
        for k in new_names
        for m in re.finditer(r'^armour_ug_models\s+([^\r\n;]+)', fc_units[k], re.M)
        for x in m.group(1).split(',') if x.strip()
    }
    officer_models = {
        m.group(1).strip()
        for k in new_names
        for m in re.finditer(r'^officer\s+(\S+)', fc_units[k], re.M)
    }
    mount_models = {'mount_gothic_armoured_horse_brawler2', 'mount_cillian_armoured_horse_brawler', 'mount_gothic_armoured_horse_brawler'}
    _ts_top = {
        m.group(2) for m in re.finditer(r'(?m)^(\d+) ([A-Za-z_][A-Za-z0-9_.-]*)\s*\r?\n\d+ \d+', ts_bm)
        if int(m.group(1)) == len(m.group(2))
    }
    needed_models = sorted(m for m in (soldier_models | ug_models | officer_models | mount_models) if m not in _ts_top)

    # Parse FoC battle_models.modeldb into exact top-level blocks (header count == block count)
    _fc_matches = [
        m for m in re.finditer(r'(?m)^(\d+) ([A-Za-z_][A-Za-z0-9_.-]*)\s*\r?\n\d+ \d+', fc_bm)
        if int(m.group(1)) == len(m.group(2))
    ]
    _fc_blocks = {}
    for _idx, _m in enumerate(_fc_matches):
        _end = _fc_matches[_idx + 1].start() if _idx + 1 < len(_fc_matches) else len(fc_bm)
        _fc_blocks[_m.group(2)] = fc_bm[_m.start():_end].rstrip()

    bm_blocks = []
    copied_assets = 0
    for nm in needed_models:
        blk = _fc_blocks.get(nm)
        if not blk:
            print('WARN: model not found in FoC modeldb:', nm)
            continue
        # MTW2_Handgun_Pavise is already present in Tsardoms-3.0 descr_skeleton.txt & skeletons.idx
        # Remap FoC-only faction keys inside this model block if target faction isn't already in it
        for _old_f, _new_f in FACTION_MAP.items():
            _old_tok = f'{len(_old_f)} {_old_f}'
            _new_tok = f'{len(_new_f)} {_new_f}'
            if _old_tok in blk and _new_tok not in blk:
                blk = re.sub(rf'(?m)^{re.escape(_old_tok)}(\s*)$', rf'{_new_tok}\1', blk)
        bm_blocks.append(blk)
        for rel_asset in set(re.findall(r'(?:unit_models|models_unit|unit_sprites)/[^\r\n]+?\.(?:mesh|texture|spr)', blk)):
            src_a = f'{FC}/data/{rel_asset}'
            dst_a = f'{TS}/data/{rel_asset}'
            if os.path.exists(src_a) and not os.path.exists(dst_a):
                os.makedirs(os.path.dirname(dst_a), exist_ok=True)
                shutil.copy2(src_a, dst_a)
                copied_assets += 1
            if rel_asset.endswith('.spr'):
                _spr_base = rel_asset[:-4]
                for _sext in ('.tga', '.tga.dds', '.dds'):
                    _ssrc = f'{FC}/data/{_spr_base}{_sext}'
                    _sdst = f'{TS}/data/{_spr_base}{_sext}'
                    if os.path.exists(_ssrc) and not os.path.exists(_sdst):
                        shutil.copy2(_ssrc, _sdst)
                        copied_assets += 1
            # Also copy companion .dds if .texture exists
            if rel_asset.endswith('.texture'):
                for ext in ('.dds', ''):
                    src_d = src_a + ext
                    dst_d = dst_a + ext
                    if os.path.exists(src_d) and not os.path.exists(dst_d):
                        os.makedirs(os.path.dirname(dst_d), exist_ok=True)
                        shutil.copy2(src_d, dst_d)
                        copied_assets += 1

    if bm_blocks:
        m_hdr = re.match(r'^(\d+\s+serialization::archive\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+)(\d+)(\s+\d+\s+\d+)', ts_bm)
        # bk_bm has 944 total models (5 blank on line 2 + 943 normal models); include +1 for blank
        new_cnt = len(_ts_top) + 1 + len(bm_blocks)
        ts_bm = m_hdr.group(1) + str(new_cnt) + m_hdr.group(3) + ts_bm[m_hdr.end():]
        ts_bm = ts_bm.rstrip() + '\r\n\r\n' + '\r\n\r\n'.join(b.replace('\r\n', '\n').replace('\n', '\r\n') for b in bm_blocks) + '\r\n'
        wr(f'{TS}/data/unit_models/battle_models.modeldb', ts_bm, ts_bm_enc)
    else:
        wr(f'{TS}/data/unit_models/battle_models.modeldb', ts_bm, ts_bm_enc)
    print(f'battle_models added: {len(bm_blocks)}, assets copied: {copied_assets}')

    # 4) export_descr_unit.txt
    edu_blocks = []
    for k in new_names:
        lines = [remap_factions_line(ln.rstrip('\r')) for ln in fc_units[k].splitlines()]
        edu_blocks.append('\r\n'.join(lines))
    ts_edu = ts_edu.rstrip() + '\r\n\r\n; >>>> FoC 2.0 units imported <<<<\r\n\r\n' + '\r\n\r\n'.join(edu_blocks) + '\r\n'
    wr(f'{TS}/data/export_descr_unit.txt', ts_edu, ts_edu_enc)

    # 5) export_units.txt (Spanish addon first, fallback to FoC EN)
    ts_eu, ts_eu_enc = rd(bk_eu)
    fc_es_eu, _ = rd(f'{FC_ES}/data/text/export_units.txt')
    fc_en_eu, _ = rd(f'{FC}/data/text/export_units.txt')

    def build_dict(txt):
        joined = []
        for ln in txt.splitlines():
            if joined and ln.strip() and not ln.startswith(('{', '¬', ';')):
                joined[-1] += ln
            else:
                joined.append(ln)
        d = {}
        for ln in joined:
            m = re.match(r'^\{([^}]+)\}(.*)$', ln)
            if m:
                d[m.group(1)] = m.group(2).rstrip('\r')
        return d

    es_dict = build_dict(fc_es_eu)
    en_dict = build_dict(fc_en_eu)
    eu_add = []
    for k in new_names:
        md = re.search(r'^dictionary\s+(\S+)', fc_units[k], re.M)
        if not md:
            continue
        dn = md.group(1)
        for key in (dn, f'{dn}_descr', f'{dn}_descr_short'):
            if f'{{{key}}}' not in ts_eu:
                val = es_dict.get(key) or en_dict.get(key)
                if val is not None:
                    eu_add.append(f'{{{key}}}{val}')
    if eu_add:
        ts_eu = ts_eu.rstrip() + '\r\n' + '\r\n'.join(eu_add) + '\r\n'
        wr(f'{TS}/data/text/export_units.txt', ts_eu, ts_eu_enc)
    for sb in (f'{TS}/data/text/export_units.txt.strings.bin', f'{TS}/data/text/export_Units.txt.strings.bin'):
        if os.path.exists(sb):
            os.remove(sb)
    print('export_units strings added:', len(eu_add))

    # 6) UI unit cards (unit_info & units)
    ui_copied = 0
    dicts = {re.search(r'^dictionary\s+(\S+)', fc_units[k], re.M).group(1) for k in new_names}
    fc_ui_root = f'{FC}/data/ui'
    ts_ui_root = f'{TS}/data/ui'
    for kind, pat_fn in (('unit_info', lambda d: f'{d}_info.tga'), ('units', lambda d: f'#{d}.tga')):
        kdir = f'{fc_ui_root}/{kind}'
        if not os.path.exists(kdir):
            continue
        for sub in os.listdir(kdir):
            sdir = f'{kdir}/{sub}'
            if not os.path.isdir(sdir):
                continue
            dst_sub = FACTION_MAP.get(sub, sub)
            for dn in dicts:
                fn = pat_fn(dn)
                src_f = f'{sdir}/{fn}'
                if os.path.exists(src_f):
                    for target_sub in {dst_sub, 'slave'}:
                        dst_dir = f'{ts_ui_root}/{kind}/{target_sub}'
                        dst_f = f'{dst_dir}/{fn}'
                        if os.path.exists(dst_dir) and not os.path.exists(dst_f):
                            shutil.copy2(src_f, dst_f)
                            ui_copied += 1
    print('UI cards copied:', ui_copied)


if __name__ == '__main__':
    main()
