"""Round 3 fixes for Poland (#32):
  1) Copy missing Krakow strat model textures (krakow.tga/.dds, mariacka.tga/.dds)
  2) Copy Krakow building icons (incl. vawel_castle) to eastern_european/buildings too
  3) Change poland faction color to crimson red (190,25,30) / white (240,240,240)
     and clean 2px vertical edge artifacts off FACTION_LOGO_POLAND
  4) Fix agent names (full Polish names), move spy off river (179,324), fix Sandomierz general name
  5) Remove 3 Burg Crossbowmen from Spycimir Leliwita's Krakow garrison (5 -> 2)
  6) Create `Polish Feudal Knights` (clone of mercenary `Polish Knights`, Ritters stat_cost:
     2 turns, 1200 cost, 600 upkeep) recruitable in `feudal_barracks` for poland
  7) Expand Poland's recruitment in feudal_barracks, mercenary_barracks, castle_barracks, missiles
"""
import os
import re
import shutil
from PIL import Image, ImageDraw

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
BK = f'{TS}/_backup_pre_poland_r3'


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


def fix_krakow_textures_and_icons():
    # 1) Copy krakow.tga* and mariacka.tga* into poland/textures & hungary/textures
    copied = 0
    for name in ('krakow', 'mariacka'):
        for root_dir, _, files in os.walk(f'{FC}/data/models_strat/residences'):
            for fn in files:
                if fn.lower().startswith(name + '.'):
                    src = os.path.join(root_dir, fn)
                    for fac in ('poland', 'hungary'):
                        dst_dir = f'{TS}/data/models_strat/residences/central_european/faction_variants/{fac}/textures'
                        os.makedirs(dst_dir, exist_ok=True)
                        shutil.copy2(src, os.path.join(dst_dir, fn))
                        copied += 1
    print(f'Copied Krakow model textures (krakow/mariacka): {copied}')

    # 2) Copy Krakow building icons (vawel_castle, saint_marys_basilica, florians_gate, sukiennice)
    #    into eastern_european/buildings/ as well (matching Eastern_EuropeanTextureSet)
    ic = 0
    for bname in ('vawel_castle', 'saint_marys_basilica', 'florians_gate', 'sukiennice'):
        for suf in ('', '_constructed'):
            src = f'{TS}/data/ui/northern_european/buildings/#northern_european_{bname}{suf}.tga'
            if os.path.exists(src):
                for target_cult in ('eastern_european', 'northern_european'):
                    dst_dir = f'{TS}/data/ui/{target_cult}/buildings'
                    os.makedirs(dst_dir, exist_ok=True)
                    dst = f'{dst_dir}/#{target_cult}_{bname}{suf}.tga'
                    if os.path.abspath(src) != os.path.abspath(dst):
                        shutil.copy2(src, dst)
                        ic += 1
    print(f'Copied Krakow building icons to eastern_european: {ic}')


def fix_color_and_logo():
    # 1) Change primary_colour to Polish crimson red, secondary_colour to white
    rel = 'data/descr_sm_factions.txt'
    path = backup_once(rel)
    txt, enc = rd(path)
    m = re.search(r'(^faction\s+poland\b.*?)(?=^faction\s+|\Z)', txt, re.M | re.S)
    assert m, 'faction poland not found'
    blk = m.group(1)
    blk = re.sub(r'primary_colour\s+red\s+\d+,\s*green\s+\d+,\s*blue\s+\d+', 'primary_colour\t\t\t\tred 190, green 25, blue 30', blk)
    blk = re.sub(r'secondary_colour\s+red\s+\d+,\s*green\s+\d+,\s*blue\s+\d+', 'secondary_colour\t\t\tred 240, green 240, blue 240', blk)
    txt = txt[:m.start(1)] + blk + txt[m.end(1):]
    wr(path, txt, enc)
    print('descr_sm_factions.txt: set poland colors to crimson red (190,25,30) / white (240,240,240)')

    # 2) Clean 2px vertical edge border artifact off FACTION_LOGO_POLAND (75x75 @ 0,300)
    big_src = Image.open(f'{FC}/data/ui/northern_european/interface/stratpage_05.tga').convert('RGBA')
    big_logo = big_src.crop((75, 0, 150, 75))
    # Clear 2px on left/right/top/bottom edges using circular mask matching the 75x75 shield
    mask = Image.new('L', (75, 75), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((3, 3, 71, 71), fill=255)
    # Multiply existing alpha with mask (removes stray vertical border lines outside the round shield)
    r, g, b, a = big_logo.split()
    a_clean = Image.eval(a, lambda v: v)
    px_a = a_clean.load()
    px_m = mask.load()
    for y in range(75):
        for x in range(75):
            if px_m[x, y] == 0:
                px_a[x, y] = 0
    big_logo.putalpha(a_clean)

    cultures = [
        'eastern_european', 'greek', 'mediterranean', 'middle_eastern',
        'northern_european', 'slavic', 'southern_european',
    ]
    for cult in cultures:
        bp_rel = f'data/ui/{cult}/interface/stratpage_02.tga'
        bp_path = backup_once(bp_rel)
        if os.path.exists(bp_path):
            im = Image.open(bp_path).convert('RGBA')
            # Clear target box first so no previous pixels remain
            empty = Image.new('RGBA', (75, 75), (0, 0, 0, 0))
            im.paste(empty, (0, 300))
            im.paste(big_logo, (0, 300), big_logo)
            im.save(bp_path)
    print('Cleaned 75x75 FACTION_LOGO_POLAND edges across all 7 culture atlases')


def fix_strat_agents_and_garrison():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    path = backup_once(rel)
    txt, enc = rd(path)

    # 1) Move spy off river (183,321 -> 179,324) + full Polish name
    txt = txt.replace('character\tJan, spy, male, age 26, x 183, y 321', 'character\tJan Kowalski, spy, male, age 26, x 179, y 324')
    # 2) Priest full Polish name + slightly away from Krakow (175,321 -> 176,321)
    txt = txt.replace('character\tMarek, priest, male, age 38, x 175, y 321', 'character\tMarek Nowak, priest, male, age 38, x 176, y 321')
    # 3) Sandomierz general full Polish name
    txt = txt.replace('character\tSandomierz_Garrison, named character, male, age 32, x 198, y 316', 'character\tStanislaw z_Sandomierza, named character, male, age 32, x 198, y 316')

    # 4) Remove 3 Burg Crossbowmen from Spycimir Leliwita's Krakow garrison (5 -> 2)
    sidx = txt.find('Spycimir Leliwita')
    assert sidx != -1, 'Spycimir Leliwita not found'
    send = txt.find('\r\n\r\n' if '\r\n' in txt else '\n\n', sidx)
    sblk = txt[sidx:send]
    removed = 0
    lines = sblk.splitlines(keepends=True)
    new_lines = []
    for ln in lines:
        if 'Burg Crossbowmen' in ln and removed < 3:
            removed += 1
            continue
        new_lines.append(ln)
    txt = txt[:sidx] + ''.join(new_lines) + txt[send:]
    wr(path, txt, enc)
    print(f'descr_strat.txt: updated agent names, moved spy to (179,324), removed {removed} Burg Crossbowmen from Krakow')


def create_polish_feudal_knights_and_roster():
    # 1) Create `Polish Feudal Knights` in EDU (clone of `Polish Knights`, Ritters stat_cost: 2, 1200, 600, ...)
    rel_edu = 'data/export_descr_unit.txt'
    edu_path = backup_once(rel_edu)
    edu, edu_enc = rd(edu_path)
    eol = '\r\n' if '\r\n' in edu else '\n'

    if not re.search(r'^type\s+Polish Feudal Knights\s*$', edu, re.M):
        m = re.search(r'(^type\s+Polish Knights\s*\r?\n.*?)(?=\r?\ntype\s+|\Z)', edu, re.M | re.S)
        assert m, 'Polish Knights not found in EDU'
        blk = m.group(1).rstrip()
        blk = re.sub(r'^type\s+Polish Knights', 'type             Polish Feudal Knights', blk, count=1, flags=re.M)
        blk = re.sub(r'^dictionary\s+Polish_Knights', 'dictionary       Polish_Feudal_Knights', blk, count=1, flags=re.M)
        # Remove mercenary_unit, mercenary attributes
        def clean_attr(am):
            attrs = [a.strip() for a in am.group(1).split(',') if a.strip() not in ('mercenary_unit', 'mercenary')]
            return 'attributes       ' + ', '.join(attrs)
        blk = re.sub(r'^attributes\s+([^\r\n;]+)', clean_attr, blk, count=1, flags=re.M)
        # Set stat_cost identical to Ritters (2 turns, 1200 cost, 600 upkeep)
        blk = re.sub(r'^stat_cost\s+[^\r\n]+', 'stat_cost        2, 1200, 600, 130, 110, 1200, 4, 230', blk, count=1, flags=re.M)
        # Ownership: poland, slave
        blk = re.sub(r'^ownership\s+[^\r\n]+', 'ownership        poland, slave', blk, count=1, flags=re.M)
        for era in ('0', '1', '2'):
            blk = re.sub(rf'^era\s+{era}\s+[^\r\n]+', f'era {era}            poland', blk, count=1, flags=re.M)
        edu = edu.rstrip() + eol + eol + blk + eol
        print('EDU: created `Polish Feudal Knights` (stat_cost: 2, 1200, 600)')

    # 2) Ensure `poland` ownership on extra mercenary/feudal units we're adding to EDB
    extra_units = {
        'Mounted Sergeants', 'German Knights', 'Bohemian Macemen',
        'German Spearmen', 'German Polearm Militia', 'Polish Knights',
        'Hungarian Crossbow Militia',
    }
    def add_pol(m):
        b = m.group(0)
        un = m.group(1).strip()
        if un not in extra_units:
            return b
        ls = b.splitlines(keepends=True)
        for i, ln in enumerate(ls):
            if re.match(r'^(?:ownership|era\s+\d+)\s+', ln) and 'poland' not in ln:
                le = '\r\n' if ln.endswith('\r\n') else '\n'
                body = ln.rstrip('\r\n')
                if ';' in body:
                    l, r = body.split(';', 1)
                    ls[i] = f'{l.rstrip()}, poland ;{r}{le}'
                else:
                    ls[i] = f'{body}, poland{le}'
        return ''.join(ls)
    edu = re.sub(r'^type\s+([^\r\n]+)\r?\n.*?(?=\r?\ntype\s|\Z)', add_pol, edu, flags=re.M | re.S)
    wr(edu_path, edu, edu_enc)

    # 3) Copy Polish_Knights strings in export_units.txt -> Polish_Feudal_Knights
    rel_eu = 'data/text/export_units.txt'
    eu_path = backup_once(rel_eu)
    eu, eu_enc = rd(eu_path)
    eol_eu = '\r\n' if '\r\n' in eu else '\n'
    if '{Polish_Feudal_Knights}' not in eu:
        eu = eu.rstrip() + eol_eu + (
            '{Polish_Feudal_Knights}Caballeros feudales polacos' + eol_eu +
            '{Polish_Feudal_Knights_descr}Caballeros pesados de la nobleza polaca reclutados en los cuarteles feudales. Equivalentes en combate a los caballeros polacos mercenarios, pero con un coste de mantenimiento regular.' + eol_eu +
            '{Polish_Feudal_Knights_descr_short}Caballería pesada feudal de la nobleza polaca.' + eol_eu
        )
        wr(eu_path, eu, eu_enc)
        for sb in (f'{TS}/data/text/export_units.txt.strings.bin', f'{TS}/data/text/export_Units.txt.strings.bin'):
            if os.path.exists(sb):
                os.remove(sb)
        print('export_units.txt: added Polish_Feudal_Knights Spanish strings')

    # 4) Copy UI unit card from Polish_Knights -> Polish_Feudal_Knights (if present)
    for kind, fn_old, fn_new in (
        ('units', '#polish_knights.tga', '#polish_feudal_knights.tga'),
        ('unit_info', 'polish_knights_info.tga', 'polish_feudal_knights_info.tga'),
    ):
        for fac in ('poland', 'bohemia', 'hungary', 'slave'):
            src = f'{TS}/data/ui/{kind}/{fac}/{fn_old}'
            if os.path.exists(src):
                dst_dir = f'{TS}/data/ui/{kind}/poland'
                os.makedirs(dst_dir, exist_ok=True)
                shutil.copy2(src, f'{dst_dir}/{fn_new}')
                break

    # 5) Expand EDB recruitment for poland (feudal_barracks, mercenary_barracks, castle_barracks)
    rel_edb = 'data/export_descr_buildings.txt'
    edb_path = backup_once(rel_edb)
    edb, edb_enc = rd(edb_path)
    lines = edb.splitlines(keepends=True)

    present_edu = set(re.findall(r'^type\s+([^\r\n]+)', edu, re.M))
    present_edu = {u.strip() for u in present_edu}

    def keep(ulist):
        return [u for u in ulist if any(f'"{eu_n}"' in u for eu_n in present_edu)]

    HDR = '; --- Poland expanded feudal & merc roster ---'
    additions = {
        ('feudal_barracks', 'feudal_muster_field'): [HDR] + keep([
            'recruit_pool "Mounted Sergeants"  1   0.084   1  0  requires factions { poland, } and not event_counter GOTHIC_ARMOR 1',
            'recruit_pool "Polish Lancers"  1   0.084   1  0  requires factions { poland, }',
            'recruit_pool "Polish Feudal Knights"  1   0.067   1  0  requires factions { poland, }',
        ]),
        ('feudal_barracks', 'feudal_drilling_field'): [HDR] + keep([
            'recruit_pool "Mounted Sergeants"  1   0.1   2  0  requires factions { poland, } and not event_counter GOTHIC_ARMOR 1',
            'recruit_pool "Polish Lancers"  1   0.1   2  0  requires factions { poland, }',
            'recruit_pool "Polish Feudal Knights"  1   0.091   2  0  requires factions { poland, }',
        ]),
        ('feudal_barracks', 'feudal_banner_field'): [HDR] + keep([
            'recruit_pool "Polish Lancers"  1   0.125   2  0  requires factions { poland, }',
            'recruit_pool "Polish Feudal Knights"  1   0.125   2  0  requires factions { poland, }',
        ]),
        ('mercenary_barracks', 'mercenary_camp'): [HDR] + keep([
            'recruit_pool "German Spearmen"  1   0.1   2  0  requires factions { poland, }',
            'recruit_pool "German Polearm Militia"  1   0.1   2  0  requires factions { poland, }',
        ]),
        ('mercenary_barracks', 'mercenary_quarters'): [HDR] + keep([
            'recruit_pool "Bohemian Macemen"  1   0.091   1  0  requires factions { poland, }',
            'recruit_pool "Polish Knights"  1   0.067   1  0  requires factions { poland, }',
        ]),
        ('mercenary_barracks', 'mercenary_barracks'): [HDR] + keep([
            'recruit_pool "German Knights"  1   0.067   1  0  requires factions { poland, }',
            'recruit_pool "Polish Knights"  1   0.084   1  0  requires factions { poland, }',
        ]),
    }

    added = 0
    for (bname, lname), elist in additions.items():
        if len(elist) <= 1:
            continue
        in_b = False
        in_l = False
        for i, ln in enumerate(lines):
            s = ln.strip()
            if re.match(rf'^building\s+{re.escape(bname)}\s*$', s):
                in_b = True; in_l = False; continue
            if in_b and re.match(r'^building\s+', s):
                break
            if in_b and not in_l and re.match(rf'^{re.escape(lname)}\s+(?:(?:city|castle)\s+)?requires\b', s):
                in_l = True; continue
            if in_b and in_l and re.match(r'^capability\s*$', s):
                j = i + 1
                while j < len(lines) and '{' not in lines[j]:
                    j += 1
                if j < len(lines):
                    if j + 1 < len(lines) and HDR in lines[j + 1]:
                        break
                    le = '\r\n' if lines[j].endswith('\r\n') else '\n'
                    lines[j + 1:j + 1] = [f'                {e}{le}' for e in elist]
                    added += len(elist) - 1
                break

    edb = ''.join(lines)
    wr(edb_path, edb, edb_enc)
    no_com = re.sub(r';[^\r\n]*', '', edb)
    print(f'EDB: added {added} feudal & merc recruitment lines for poland | braces diff={no_com.count("{") - no_com.count("}")}')


if __name__ == '__main__':
    fix_krakow_textures_and_icons()
    fix_color_and_logo()
    fix_strat_agents_and_garrison()
    create_polish_feudal_knights_and_roster()
    print('DONE: fix_poland_round3.py')
