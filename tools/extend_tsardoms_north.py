"""Extend Tsardoms-3.0 map 42 rows (21 region-px) north using Fall_of_Constantinople_2.0 data.
- Exact FoC borders for all 11 new regions
- FoC buildings, settlement levels, state/rebel names, and non-gunpowder/non-late garrisons (no generals)
- Prague and Opava assigned to Bohemia; remaining 9 regions start as rebels ('slave')
- Fort-naming witch spawns and fort names added to campaign_script, descr_names, and text/names
Backs up everything it touches to _backup_pre_north_extension first."""
import os, re, shutil, random
import numpy as np
from PIL import Image

R = 'd:/Games/Medieval II - Total War/mods'
TS = f'{R}/Tsardoms-3.0'
FC = f'{R}/Fall_of_Constantinople_2.0'
BASE = 'data/world/maps/base'
CAMP = 'data/world/maps/campaign/imperial_campaign'
STRAT = f'{CAMP}/descr_strat.txt'
CSCRIPT = f'{CAMP}/campaign_script.txt'
BK = f'{TS}/_backup_pre_north_extension'
EXT = f'{TS}/data/world/maps/base_extended'

STRIP = 21  # region-map rows added (full-res rows = 42)

# new region -> (owner_in_1345, ts_faction_creator, rebel_type, fc_coords)
NEW = {
    'Prague':      ('bohemia', 'bohemia', 'Bohemian_Rebels',               (110, 318)),
    'Opava':       ('bohemia', 'bohemia', 'Duchy_of_Silesia_Rebels',       (154, 314)),
    'Nurnberg':    ('slave',   'bavaria', 'Burgraviate_of_Nuremberg_Rebels',(59, 310)),
    'Krakow':      ('slave',   'hungary', 'Polish_Rebels',                 (179, 321)),
    'Pilzno':      ('slave',   'hungary', 'Polish_Rebels',                 (198, 316)),
    'Lwow':        ('slave',   'moldova', 'Ruthenian_Rebels',              (233, 313)),
    'Krzemieniec': ('slave',   'moldova', 'Duchy_of_Lithuania_Rebels',     (262, 317)),
    'Kyiv':        ('slave',   'moldova', 'Ruthenian_Rebels',              (332, 324)),
    'Urach':       ('slave',   'austria', 'Duchy_of_Wurttemberg_Rebels',   (34, 291)),
    'Cherkasy':    ('slave',   'moldova', 'Ruthenian_Rebels',              (352, 303)),
    'Cremnicia':   ('slave',   'hungary', 'Slovak_Rebels',                 (165, 294)),
    'Heidelberg':  ('slave',   'bavaria', 'Electorate_of_the_Palatinate_Rebels', (19, 311)),
    'Frankfurt':   ('slave',   'bavaria', 'Free_Imperial_City_of_Frankfurt_Rebels', (27, 322)),
}

# FoC garrisons adapted to Tsardoms-3.0 (no generals/bodyguards, no gunpowder or very late units)
GARRISONS = {
    'Prague': [
        'Bohemian Swordsmen', 'Bohemian Macemen',
        'Pavise Spearmen', 'Pavise Spearmen',
        'Bohemian Archers', 'Bohemian Archers',
    ],
    'Opava': [
        'Burg Spearmen', 'Burg Spearmen',
        'Burg Crossbowmen', 'Burg Crossbowmen',
        'Bohemian Flailmen', 'Bohemian Flailmen',
    ],
    'Nurnberg': [
        'Ritters', 'German Knights', 'German Knights',
        'Burg Halberdiers', 'Burg Halberdiers',
        'Pavise Spearmen', 'Pavise Spearmen',
        'German Spearmen', 'German Spearmen',
        'Pavise Crossbowmen', 'Pavise Crossbowmen',
        'Burg Crossbowmen', 'Burg Crossbowmen',
    ],
    'Krakow': [
        'Polish Knights', 'Polish Knights', 'Polish Knights', 'Polish Lancers',
        'Burg Halberdiers', 'Burg Halberdiers', 'Burg Halberdiers',
        'Burg Spearmen', 'Burg Spearmen', 'Burg Spearmen',
        'Pavise Crossbowmen', 'Pavise Crossbowmen', 'Pavise Crossbowmen',
        'Burg Crossbowmen', 'Burg Crossbowmen', 'Burg Crossbowmen',
        'Burg Crossbowmen', 'Burg Crossbowmen',
    ],
    'Pilzno': [
        'Polish Lancers', 'Polish Knights', 'Polish Knights',
        'Burg Halberdiers', 'Burg Halberdiers', 'Burg Halberdiers',
        'Burg Spearmen', 'Burg Spearmen', 'Burg Spearmen',
        'Burg Crossbowmen', 'Burg Crossbowmen', 'Burg Crossbowmen',
        'Bohemian Archers', 'Bohemian Archers',
    ],
    'Lwow': [
        'Polish Knights', 'Mounted Sergeants', 'Mounted Sergeants',
        'Burg Halberdiers', 'Burg Halberdiers',
        'Burg Spearmen', 'Burg Spearmen',
        'Ruthenian Spearmen', 'Ruthenian Spearmen', 'Dismounted Druzhina',
        'Ruthenian Peasants',
        'Burg Crossbowmen', 'Burg Crossbowmen', 'Burg Crossbowmen',
        'Bohemian Archers', 'Bohemian Archers',
    ],
    'Krzemieniec': [
        'Lithuanian Boyars', 'Lithuanian Boyars',
        'Lithuanian Heavy Spearmen', 'Lithuanian Heavy Spearmen', 'Lithuanian Heavy Spearmen',
        'Ruthenian Spearmen', 'Ruthenian Spearmen',
        'Ruthenian Peasants', 'Ruthenian Peasants',
        'Hungarian Peasant Archers', 'Hungarian Peasant Archers', 'Hungarian Peasant Archers',
    ],
    'Kyiv': [
        'Russian Vityaz Cavalry', 'Russian Vityaz Cavalry',
        'Lithuanian Heavy Spearmen', 'Lithuanian Heavy Spearmen',
        'Dismounted Druzhina', 'Dismounted Druzhina', 'Dismounted Druzhina',
        'Ruthenian Spearmen', 'Ruthenian Spearmen',
        'Tatar Foot Archers', 'Tatar Foot Archers', 'Tatar Foot Archers',
        'Tatar Horse Archers',
    ],
    'Urach': [
        'Ritters',
        'Bidenhander', 'Bidenhander',
        'Burg Spearmen', 'Burg Spearmen',
        'Pavise Crossbowmen', 'Pavise Crossbowmen',
    ],
    'Cherkasy': [
        'Tatar Horse Archers', 'Tatar Horse Archers',
        'Ruthenian Spearmen',
        'Ruthenian Peasants', 'Ruthenian Peasants',
    ],
    'Cremnicia': [
        'German Knights', 'German Knights', 'Magyar Cavalry',
        'Hungarian Spear Militia', 'Hungarian Spear Militia', 'Hungarian Spear Militia',
        'Burg Halberdiers', 'Burg Halberdiers', 'Burg Halberdiers',
        'Hungarian Crossbow Militia', 'Hungarian Crossbow Militia', 'Hungarian Crossbow Militia',
        'Hungarian Crossbowmen', 'Hungarian Crossbowmen',
        'Magyar Foot Archers', 'Magyar Foot Archers',
    ],
    'Heidelberg': [
        'Ritters', 'Ritters', 'German Knights', 'German Knights',
        'Burg Halberdiers', 'Burg Halberdiers', 'Burg Halberdiers',
        'German Spearmen', 'German Spearmen', 'German Spearmen',
        'Pavise Spearmen', 'Pavise Spearmen',
        'Burg Crossbowmen', 'Burg Crossbowmen', 'Burg Crossbowmen',
        'Pavise Crossbowmen', 'Pavise Crossbowmen',
    ],
    'Frankfurt': [
        'Ritters', 'German Knights',
        'Burg Halberdiers', 'Burg Halberdiers', 'Burg Halberdiers',
        'Pavise Spearmen', 'Pavise Spearmen', 'Pavise Spearmen',
        'German Spearmen', 'German Spearmen',
        'Burg Crossbowmen', 'Burg Crossbowmen', 'Burg Crossbowmen',
        'Pavise Crossbowmen', 'Pavise Crossbowmen', 'Pavise Crossbowmen',
    ],
}

NEW_REBEL_TYPES = """
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;north extension rebel factions (from FoC, adapted to Tsardoms-3.0 units)
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
rebel_type			Duchy_of_Silesia_Rebels
category			peasant_revolt
chance				3
description			Duchy_of_Silesia_Rebels
unit				Bohemian Bodyguard
unit				Burg Halberdiers
unit				Burg Spearmen
unit				Burg Crossbowmen
unit				Bohemian Flailmen

rebel_type			Burgraviate_of_Nuremberg_Rebels
category			peasant_revolt
chance				3
description			Burgraviate_of_Nuremberg_Rebels
unit				Ritters
unit				German Knights
unit				Burg Halberdiers
unit				Pavise Spearmen
unit				Pavise Crossbowmen
unit				Landsturm Archers

rebel_type			Polish_Rebels
category			peasant_revolt
chance				3
description			Polish_Rebels
unit				Polish Knights
unit				Polish Lancers
unit				Burg Spearmen
unit				Pavise Crossbowmen

rebel_type			Duchy_of_Lithuania_Rebels
category			peasant_revolt
chance				3
description			Duchy_of_Lithuania_Rebels
unit				Lithuanian Boyars
unit				Lithuanian Heavy Spearmen
unit				Ruthenian Spearmen
unit				Ruthenian Peasants

rebel_type			Electorate_of_the_Palatinate_Rebels
category			peasant_revolt
chance				3
description			Electorate_of_the_Palatinate_Rebels
unit				Ritters
unit				Burg Halberdiers
unit				German Spearmen
unit				Burg Crossbowmen

rebel_type			Free_Imperial_City_of_Frankfurt_Rebels
category			peasant_revolt
chance				3
description			Free_Imperial_City_of_Frankfurt_Rebels
unit				Ritters
unit				Burg Halberdiers
unit				Pavise Spearmen
unit				Pavise Crossbowmen

rebel_type			County_of_Zollern_Rebels
category			peasant_revolt
chance				3
description			County_of_Zollern_Rebels
unit				Ritters
unit				Burg Halberdiers
unit				German Spearmen
unit				Burg Crossbowmen
"""

NEW_REBEL_TEXTS = {
    'Duchy_of_Silesia_Rebels': 'Ducado de Silesia',
    'Burgraviate_of_Nuremberg_Rebels': 'Burgraviato de Núremberg',
    'Polish_Rebels': 'Reino de Polonia',
    'Duchy_of_Lithuania_Rebels': 'Gran Ducado de Lituania',
    'Electorate_of_the_Palatinate_Rebels': 'Electorado del Palatinado',
    'Free_Imperial_City_of_Frankfurt_Rebels': 'Ciudad Imperial Libre de Frankfurt',
    'County_of_Zollern_Rebels': 'Condado de Zollern',
}

FORTS_NEW = [
    'Karlstejn', 'Hory_Kutne', 'Cieszyn', 'Ratibor', 'Oswiecim', 'Tarnow', 'Przemysl',
    'Ansbach', 'Weiden', 'Wurzburg', 'Goppingen', 'Heidenheim', 'Kaniv', 'Zvenyhorodka',
    'Zhytomyr', 'Bila_Tserkva', 'Lubny', 'Poltava', 'Pereyaslav', 'Baden',
    'Zweibrucken', 'Simmern', 'Zolyom',
    'Waldsee', 'Harburg', 'Reifenstein', 'Ortenburg', 'Winterthur', 'Rapperswil',
    'Ensisheim', 'Hohenzollern', 'Schaffhausen', 'Frankenstein',
]


def rd(p):
    b = open(p, 'rb').read()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return b.decode('utf-16'), 'utf-16'
    if b[:3] == b'\xef\xbb\xbf':
        return b[3:].decode('utf-8'), 'utf-8-sig'
    return b.decode('latin-1'), 'latin-1'


def wr(p, s, enc):
    os.chmod(p, 0o666) if os.path.exists(p) else None
    open(p, 'wb').write(s.encode(enc) if enc != 'utf-16' else b'\xff\xfe' + s.encode('utf-16-le'))


def backup(rel):
    dst = f'{BK}/{rel}'
    if not os.path.exists(dst) and os.path.exists(f'{TS}/{rel}'):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(f'{TS}/{rel}', dst)


def parse_regions(txt):
    L = [l for l in txt.splitlines() if l.strip() and not l.strip().startswith(';')]
    d, i = {}, 0
    while i < len(L):
        if L[i][0] not in '\t ':
            d[L[i].strip()] = dict(col=tuple(map(int, L[i + 4].split())), lines=L[i:i + 9])
            i += 9
        else:
            i += 1
    return d


# ---------------- backups ----------------
for rel in [f'{BASE}/{n}.tga' for n in ('map_heights', 'map_climates', 'map_ground_types', 'map_fog',
            'map_roughness', 'map_features', 'map_regions', 'map_trade_routes')] + [
        f'{BASE}/descr_regions.txt', f'{BASE}/descr_sounds_music_types.txt', f'{BASE}/descr_terrain.txt',
        f'{BASE}/map.rwm', STRAT, CSCRIPT,
        'data/descr_rebel_factions.txt', 'data/text/rebel_faction_descr.txt',
        'data/descr_sm_factions.txt', 'data/text/campaign_descriptions.txt',
        'data/export_descr_buildings.txt', 'data/export_descr_buildings_enums.txt', 'data/text/export_buildings.txt',
        'data/export_descr_ancillaries.txt', 'data/text/export_ancillaries.txt',
        'data/export_descr_character_traits.txt', 'data/text/export_vnvs.txt',
        'data/text/expanded.txt',
        'eopData/eopScripts/Factional_Titles/FactionalTitles.lua',
        'eopData/eopScripts/titlesList.lua',
        'eopData/eopScripts/ancmap2.lua',
        'eopData/eopScripts/Rebel_Factions/Banners.lua',
        'data/descr_names.txt', 'data/text/names.txt',
        'data/text/imperial_campaign_regions_and_settlement_names.txt']:
    backup(rel)

# ---------------- region data ----------------
ts_txt, ts_enc = rd(f'{BK}/{BASE}/descr_regions.txt')
fc_txt, _ = rd(f'{FC}/{BASE}/descr_regions.txt')
TR, FR = parse_regions(ts_txt), parse_regions(fc_txt)
ts_cols = {v['col'] for v in TR.values()}
fc_cols = {v['col'] for v in FR.values()}
fc_name = {v['col']: k for k, v in FR.items()}
KNOWN_TAGS = {t.strip() for v in TR.values() for t in v['lines'][5].split(',')} | {'prague', 'krakow'}

rng = random.Random(1345)
used = set(ts_cols) | set(fc_cols)
newcol = {}
for n in NEW:
    while True:
        c = (rng.randrange(20, 250), rng.randrange(20, 250), rng.randrange(20, 250))
        if c not in used and c not in ((0, 0, 0), (255, 255, 255)):
            used.add(c); newcol[n] = c; break

# ---------------- region map (exact FoC borders for all 11 new regions) ----------------
ts_img = Image.open(f'{BK}/{BASE}/map_regions.tga')
mode = ts_img.mode
ts_arr = np.asarray(ts_img.convert('RGB'))
H, W = ts_arr.shape[:2]  # 309 x 396
fc_arr = np.asarray(Image.open(f'{FC}/{BASE}/map_regions.tga').convert('RGB'))
fcfull = fc_arr[:, :W]

strip = fc_arr[:STRIP, :W].copy()
out = np.zeros_like(strip)
for y in range(STRIP):
    for x in range(W):
        c = tuple(int(v) for v in strip[y, x])
        nm = fc_name.get(c)
        if c == (0, 0, 0):
            out[y, x] = c
        elif nm and nm[:-7] in NEW:
            out[y, x] = newcol[nm[:-7]]
        elif nm and nm in TR:
            out[y, x] = TR[nm]['col']
        elif c in ts_cols:
            out[y, x] = c
        else:
            out[y, x] = ts_arr[0, x]

full = np.vstack([out, ts_arr])
blk_ts = (ts_arr == 0).all(axis=2)
WATER = (41, 140, 233)

# Take over FoC's exact southern shape for ALL 11 new regions from FoC
for n in NEW:
    if n in ('Heidelberg', 'Frankfurt'):
        continue
    fcol = FR[n + '_Region']['col']
    mask = (fcfull == np.array(fcol)).all(axis=2)
    mask[STRIP:] &= ~blk_ts
    is_water = (full == np.array(WATER)).all(axis=2)
    is_blk = (full == 0).all(axis=2)
    full[mask & ~is_blk & ~is_water] = newcol[n]

# Carve Heidelberg_Region (Palatinate) in the top-left corner from northern Strassburg (west of the Rhine)
stras_col = TR['Strassburg_Region']['col']
for y in range(0, 23):
    for x in range(0, 26):
        if y == 22 and x > 14:
            continue
        if tuple(int(v) for v in full[y, x]) == stras_col:
            full[y, x] = newcol['Heidelberg']

# Carve Frankfurt_Region between Palatinate (x>=20) and Nurnberg/Wurzburg (x<=37, rows 0..17)
stutt_col = TR['Stuttgart_Region']['col']
nurn_col = newcol['Nurnberg']
for y in range(0, 18):
    for x in range(20, 38):
        if y == 17 and x > 32:
            continue
        if y == 16 and x > 35:
            continue
        cur = tuple(int(v) for v in full[y, x])
        if cur in (stutt_col, nurn_col):
            full[y, x] = newcol['Frankfurt']

# Copy the entire eastern Dnieper corridor (rows 0..88, cols 290..396) from FoC so the navigable
# Dnieper river, Kyiv/Cherkasy ports, and Bratzlav/Cherkasy/Oleski borders match FoC 2.0 cleanly.
fc_to_ts_col = {FR[k]['col']: TR[k]['col'] for k in FR if k in TR}
for n in NEW:
    if n + '_Region' in FR:
        fc_to_ts_col[FR[n + '_Region']['col']] = newcol[n]
fc_to_ts_col[(0, 0, 0)] = (0, 0, 0)
fc_to_ts_col[(255, 255, 255)] = (255, 255, 255)
fc_to_ts_col[WATER] = WATER

for y in range(0, 88):
    for x in range(290, W):
        c = tuple(int(v) for v in fcfull[y, x])
        if c in fc_to_ts_col:
            full[y, x] = fc_to_ts_col[c]

# Ensure settlement black pixels for all new regions
for n in NEW:
    cx, cy = NEW[n][3]
    yy, xx = full.shape[0] - 1 - cy, cx
    full[yy, xx] = 0
    if n in ('Heidelberg', 'Frankfurt'):
        for a, b in ((yy - 1, xx), (yy + 1, xx), (yy, xx - 1), (yy, xx + 1)):
            if 0 <= a < full.shape[0] and 0 <= b < W and not (full[a, b] == 0).all() and tuple(full[a, b]) != WATER:
                full[a, b] = newcol[n]
        continue
    fcol = FR[n + '_Region']['col']
    for a, b in ((yy - 1, xx), (yy + 1, xx), (yy, xx - 1), (yy, xx + 1)):
        if 0 <= a < full.shape[0] and 0 <= b < W:
            if not (full[a, b] == 0).all() and tuple(full[a, b]) != WATER and tuple(full[a, b]) != (255, 255, 255):
                if n != 'Cherkasy' or tuple(fcfull[a, b]) == fcol:
                    full[a, b] = newcol[n]

img = Image.fromarray(full, 'RGB').convert(mode)
os.chmod(f'{TS}/{BASE}/map_regions.tga', 0o666)
img.save(f'{TS}/{BASE}/map_regions.tga', orientation=ts_img.info.get('orientation', -1))
print('regions map', img.size, 'pixels per new region:',
      {n: int((full == newcol[n]).all(axis=2).sum()) for n in NEW})

# ---------------- other orography & terrain layers (also copy FoC Dnieper corridor in east) ----------------
for n in ('map_heights', 'map_climates', 'map_ground_types', 'map_fog', 'map_roughness', 'map_features'):
    o = Image.open(f'{BK}/{BASE}/{n}.tga').info.get('orientation', -1)
    p = f'{TS}/{BASE}/{n}.tga'
    im = Image.open(f'{EXT}/{n}.tga').convert(Image.open(f'{BK}/{BASE}/{n}.tga').mode)
    fim = Image.open(f'{FC}/{BASE}/{n}.tga').convert(im.mode)
    scale = 2 if im.height > 400 else 1
    ry, rx = 88 * scale, 290 * scale
    im.paste(fim.crop((rx, 0, im.width, ry)), (rx, 0))
    if n == 'map_ground_types':
        _fx, _fy = 27 * 2, im.height - 1 - 322 * 2
        for _dy in range(-6, 7):
            for _dx in range(-6, 7):
                if _dx * _dx + _dy * _dy <= 36 and 0 <= _fx + _dx < im.width and 0 <= _fy + _dy < im.height:
                    if im.getpixel((_fx + _dx, _fy + _dy))[:3] in ((101, 124, 0), (96, 160, 64)):
                        im.putpixel((_fx + _dx, _fy + _dy), (0, 128, 0))
        _wx, _wy = 39 * 2, im.height - 1 - 323 * 2
        for _dy in range(-4, 5):
            for _dx in range(-4, 5):
                if _dx * _dx + _dy * _dy <= 16 and 0 <= _wx + _dx < im.width and 0 <= _wy + _dy < im.height:
                    if im.getpixel((_wx + _dx, _wy + _dy))[:3] in ((101, 124, 0), (96, 160, 64), (128, 128, 64), (98, 65, 65)):
                        im.putpixel((_wx + _dx, _wy + _dy), (0, 128, 0))
    os.chmod(p, 0o666)
    im.save(p, orientation=o)

# Ensure map_trade_routes & descr_terrain height = 330
tr_bk = Image.open(f'{BK}/{BASE}/map_trade_routes.tga')
tr_fc = Image.open(f'{FC}/{BASE}/map_trade_routes.tga').convert(tr_bk.mode)
tr_new = Image.new(tr_bk.mode, (tr_bk.width, tr_bk.height + STRIP))
tr_new.paste(tr_fc.crop((0, 0, tr_bk.width, STRIP)), (0, 0))
tr_new.paste(tr_bk, (0, STRIP))
tr_new.paste(tr_fc.crop((290, 0, tr_bk.width, 88)), (290, 0))
os.chmod(f'{TS}/{BASE}/map_trade_routes.tga', 0o666)
tr_new.save(f'{TS}/{BASE}/map_trade_routes.tga', orientation=tr_bk.info.get('orientation', -1))

dt_txt, dt_enc = rd(f'{BK}/{BASE}/descr_terrain.txt')
dt_txt = re.sub(r'height\s+\d+', 'height  330', dt_txt, count=1)
wr(f'{TS}/{BASE}/descr_terrain.txt', dt_txt, dt_enc)

if os.path.exists(f'{TS}/{BASE}/map.rwm'):
    os.remove(f'{TS}/{BASE}/map.rwm')

# ---------------- descr_regions.txt ----------------
add = []
for n, (owner, fac, rebel, _) in NEW.items():
    if n == 'Heidelberg':
        add.append('\r\n'.join([
            'Heidelberg_Region',
            '\tHeidelberg',
            f'\t{fac}',
            f'\t{rebel}',
            '\t%d %d %d' % newcol[n],
            '\tmarshes, tolls',
            '\t5',
            '\t2',
            '\treligions { catholic 75 orthodox 0 borthodox 0 sorthodox 0 krstjani 0 islam 0 judaism 23 hussite 0 heretic 2 }',
        ]))
        continue
    if n == 'Frankfurt':
        add.append('\r\n'.join([
            'Frankfurt_Region',
            '\tFrankfurt',
            f'\t{fac}',
            f'\t{rebel}',
            '\t%d %d %d' % newcol[n],
            '\triver_trade, tolls, regional_capital',
            '\t5',
            '\t3',
            '\treligions { catholic 86 orthodox 0 borthodox 0 sorthodox 0 krstjani 0 islam 0 judaism 12 hussite 0 heretic 2 }',
        ]))
        continue
    ls = list(FR[f'{n}_Region']['lines'])
    ls[2] = f'\t{fac}'
    ls[3] = f'\t{rebel}'
    ls[4] = '\t%d %d %d' % newcol[n]
    tags = [t for t in (x.strip() for x in ls[5].split(',')) if t in KNOWN_TAGS]
    ls[5] = '\t' + (', '.join(tags) if tags else 'none')
    if 'borthodox' not in ls[8]:
        ls[8] = re.sub(r'orthodox (\d+)', r'orthodox \1 borthodox 0 sorthodox 0', ls[8])
    add.append('\r\n'.join(ls))
s = ts_txt.rstrip() + '\r\n\r\n;;;;;; NORTH EXTENSION (from FoC) ;;;;;;\r\n' + '\r\n'.join(add) + '\r\n'
wr(f'{TS}/{BASE}/descr_regions.txt', s, ts_enc)

# ---------------- descr_rebel_factions.txt & rebel_faction_descr.txt ----------------
drf_txt, drf_enc = rd(f'{BK}/data/descr_rebel_factions.txt')
drf_txt = drf_txt.rstrip() + '\r\n' + NEW_REBEL_TYPES.replace('\n', '\r\n')
wr(f'{TS}/data/descr_rebel_factions.txt', drf_txt, drf_enc)

rfd_txt, rfd_enc = rd(f'{BK}/data/text/rebel_faction_descr.txt')
rfd_add = '\r\n'.join(f'{{{k}}}{v}' for k, v in NEW_REBEL_TEXTS.items() if f'{{{k}}}' not in rfd_txt)
if rfd_add:
    rfd_txt = rfd_txt.rstrip() + '\r\n' + rfd_add + '\r\n'
wr(f'{TS}/data/text/rebel_faction_descr.txt', rfd_txt, rfd_enc)
if os.path.exists(f'{TS}/data/text/rebel_faction_descr.txt.strings.bin'):
    os.remove(f'{TS}/data/text/rebel_faction_descr.txt.strings.bin')

# ---------------- region & settlement names ----------------
nm_rel = 'data/text/imperial_campaign_regions_and_settlement_names.txt'
ns, nenc = rd(f'{BK}/{nm_rel}')
fns, _ = rd(f'{FC}/{nm_rel}')
extra = []
for n in NEW:
    if n == 'Heidelberg':
        extra.extend(['{Heidelberg_Region}Palatinado', '{Heidelberg}Heidelberg'])
        continue
    if n == 'Frankfurt':
        extra.extend(['{Frankfurt_Region}Frankfurt', '{Frankfurt}Frankfurt'])
        continue
    for key in (f'{n}_Region', n):
        m = re.search(r'^\{%s\}.*$' % re.escape(key), fns, re.M)
        extra.append(m.group(0).rstrip('\r') if m else '{%s}%s' % (key, n))
ns = ns.replace('{Ceske_Budejovice_Region}Bohemia', '{Ceske_Budejovice_Region}Bohemia Meridional', 1)
ns = ns.rstrip() + '\r\n' + '\r\n'.join(extra) + '\r\n'
ns = ns.replace('{Prague_Region}Bohemia', '{Prague_Region}Bohemia Central', 1)
ns = ns.replace('{Pilzno_Region}Greater Poland', '{Pilzno_Region}Sandomierz', 1)
ns = ns.replace('{Pilzno_Region}Lesser Poland', '{Pilzno_Region}Sandomierz', 1)
ns = ns.replace('{Pilzno}Pilzno', '{Pilzno}Sandomierz', 1)
ns = ns.replace('{Krzemieniec_Region}Volhynia', '{Krzemieniec_Region}Volinia', 1)
wr(f'{TS}/{nm_rel}', ns, nenc)
if os.path.exists(f'{TS}/{nm_rel}.strings.bin'):
    os.remove(f'{TS}/{nm_rel}.strings.bin')

# ---------------- music ----------------
ms, menc = rd(f'{BK}/{BASE}/descr_sounds_music_types.txt')
ms = ms.replace('Brunn_Region Ceske_Budejovice_Region',
                'Brunn_Region Ceske_Budejovice_Region Prague_Region Opava_Region Nurnberg_Region Urach_Region Heidelberg_Region Frankfurt_Region', 1)
ms = ms.replace('Varna_Region Nesebar_Region',
                'Varna_Region Nesebar_Region\r\n\tregions Krakow_Region Pilzno_Region Lwow_Region Krzemieniec_Region Kyiv_Region Cherkasy_Region', 1)
ms = ms.replace('Gyulafehervar_Region', 'Gyulafehervar_Region Cremnicia_Region', 1)
wr(f'{TS}/{BASE}/descr_sounds_music_types.txt', ms, menc)

# ---------------- descr_strat.txt (FoC settlements, buildings, garrisons, resources, forts) ----------------
st, senc = rd(f'{BK}/{STRAT}')
fst, _ = rd(f'{FC}/{STRAT}')
edb, _ = rd(f'{TS}/data/export_descr_buildings.txt')

def adapt_settlement(n, fac_creator):
    if n == 'Cherkasy':
        return """settlement
{
\tlevel village
\tregion Cherkasy_Region

\tyear_founded 0
\tpopulation 1200
\tplan_set default_set
\tfaction_creator moldova
\tbuilding
\t{
\t\ttype core_building wooden_pallisade
\t}
\tbuilding
\t{
\t\ttype hinterland_farms farms
\t}
}
""".replace('\n', '\r\n')
    if n == 'Heidelberg':
        return """settlement castle
{
\tlevel large_town
\tregion Heidelberg_Region

\tyear_founded 0
\tpopulation 5500
\tplan_set default_set
\tfaction_creator bavaria
\tbuilding
\t{
\t\ttype core_castle_building castle
\t}
\tbuilding
\t{
\t\ttype hinterland_farms farms+1
\t}
\tbuilding
\t{
\t\ttype hinterland_castle_roads c_roads
\t}
\tbuilding
\t{
\t\ttype temple_catholic_castle small_chapel
\t}
\tbuilding
\t{
\t\ttype castle_barracks garrison_quarters
\t}
\tbuilding
\t{
\t\ttype castle_smith c_blacksmith
\t}
\tbuilding
\t{
\t\ttype feudal_economy feudal_estates
\t}
\tbuilding
\t{
\t\ttype feudal_barracks feudal_muster_field
\t}
\tbuilding
\t{
\t\ttype missiles practice_range
\t}
}
""".replace('\n', '\r\n')
    if n == 'Frankfurt':
        return """settlement
{
\tlevel city
\tregion Frankfurt_Region

\tyear_founded 0
\tpopulation 9000
\tplan_set default_set
\tfaction_creator bavaria
\tbuilding
\t{
\t\ttype core_building stone_wall
\t}
\tbuilding
\t{
\t\ttype hinterland_farms farms+1
\t}
\tbuilding
\t{
\t\ttype hinterland_roads roads
\t}
\tbuilding
\t{
\t\ttype temple_catholic small_church
\t}
\tbuilding
\t{
\t\ttype barracks town_guard
\t}
\tbuilding
\t{
\t\ttype market merchants_quarter
\t}
\tbuilding
\t{
\t\ttype city_hall town_hall
\t}
\tbuilding
\t{
\t\ttype jewish_trade jewish_ghetto
\t}
}
""".replace('\n', '\r\n')
    m = re.search(r'(settlement(?:\s+castle)?\s*\{\s*\r?\n\s*level\s+\S+\s*\r?\n\s*region\s+' + n + r'_Region.*?\r?\n\})', fst, re.S)
    blk = m.group(1)
    blk = re.sub(r'(faction_creator\s+)\S+', r'\1' + fac_creator, blk)
    if n == 'Prague':
        blk = blk.replace('type temple_catholic_a church_a', 'type temple_catholic church')
    # Remove buildings whose level doesn't exist in Tsardoms EDB, AND keep universities buildable (not pre-built in 1345)
    def keep_bld(bm):
        b_lvl = bm.group(2)
        if b_lvl in ('charles_university', 'jagiellonian_university'):
            return ''
        return bm.group(0) if re.search(rf'\b{re.escape(b_lvl)}\b', edb) else ''
    blk = re.sub(r'[ \t]*building\s*\r?\n[ \t]*\{\s*\r?\n[ \t]*type\s+(\S+)\s+(\S+)\s*\r?\n[ \t]*\}\s*\r?\n?', keep_bld, blk)
    return blk.replace('\r\n', '\n').replace('\n', '\r\n') + '\r\n'

GARRISON_BG = {
    'Urach': 'Austrian Bodyguard',
    'Pilzno': 'Bohemian Bodyguard',
    'Cremnicia': 'Baronial Banderium Bodyguards',
    'Lwow': 'Boieri Bodyguards',
    'Krzemieniec': 'Boieri Bodyguards',
    'Cherkasy': 'Kul Horse Archers Bodyguards',
}
def make_garrison(n, owner, fac_creator, cx, cy, idx):
    units = GARRISONS.get(n, [])
    if not units:
        return ''
    sub = f'sub_faction {fac_creator}, ' if owner == 'slave' else ''
    bg = GARRISON_BG.get(n)
    lines = [
        f'; Garrison {n}',
        f'character\t{sub}Zdenek_{idx}, general, male, age 30, x {cx}, y {cy}',
        'army',
    ]
    if bg:
        lines.append(f'unit\t\t{bg}\t\t\t\texp 1 armour 0 weapon_lvl 0')
    for u in units:
        lines.append(f'unit\t\t{u}\t\t\t\texp 0 armour 0 weapon_lvl 0')
    return '\r\n'.join(lines) + '\r\n\r\n'

# Bohemia gets Prague (capital: must be first settlement!) & Opava
prague_set = adapt_settlement('Prague', NEW['Prague'][1])
opava_set = adapt_settlement('Opava', NEW['Opava'][1])

# Put Prague first in Bohemia so it becomes capital, and Opava after Ceske_Budejovice
m_boh_hdr = re.search(r'^faction\tbohemia.*?\r\ndenari_kings_purse\s+\d+\r?\n', st, re.M | re.S)
st = st[:m_boh_hdr.end()] + '\r\n' + prague_set + '\r\n' + st[m_boh_hdr.end():]
m_boh = re.search(r'^faction\tbohemia.*?(?=\ncharacter\t)', st, re.M | re.S)
# Brunn (Moravia) gets a garrison captain since Jan_Jindrich moves to Prague
brunn_gar = (
    '; Garrison Brunn (Moravia)\r\n'
    'character\tZdenek_1, general, male, age 30, x 136, y 303\r\n'
    'army\r\n'
    'unit\t\tGerman Knights\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBohemian Flailmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBohemian Flailmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n\r\n'
)
st = st[:m_boh.end()] + '\r\n' + opava_set + '\r\n' + brunn_gar + st[m_boh.end():]

# Move Jan_Jindrich to Prague (110, 318) with Prague's garrison inside his army
st = re.sub(r'(character\tJan_Jindrich Lucembursky,[^\n]*?)x \d+, y \d+', r'\1x 110, y 318', st, count=1)
m_jj = re.search(r'(character\tJan_Jindrich Lucembursky,.*?^army\r?\n)(.*?)(?=\r?\n\r?\n|\r?\ncharacter)', st, re.M | re.S)
if m_jj:
    jj_bg = next((l for l in m_jj.group(2).splitlines() if l.strip().startswith('unit')), 'unit\t\tBohemian Bodyguard\t\t\t\texp 1 armour 0 weapon_lvl 0')
    jj_units = '\r\n'.join([jj_bg] + [f'unit\t\t{u}\t\t\t\texp 0 armour 0 weapon_lvl 0' for u in GARRISONS['Prague']]) + '\r\n'
    st = st[:m_jj.start(2)] + jj_units + st[m_jj.end(2):]

# Move Petr z_Rozmberka to Opava (154, 314) with Opava's garrison inside his army
st = re.sub(r'(character\tPetr z_Rozmberka,[^\n]*?)x \d+, y \d+', r'\1x 154, y 314', st, count=1)
m_pr = re.search(r'(character\tPetr z_Rozmberka,.*?^army\r?\n)(.*?)(?=\r?\n\r?\n|\r?\ncharacter)', st, re.M | re.S)
if m_pr:
    pr_bg = next((l for l in m_pr.group(2).splitlines() if l.strip().startswith('unit')), 'unit\t\tBohemian Bodyguard\t\t\t\texp 1 armour 0 weapon_lvl 0')
    pr_units = '\r\n'.join([pr_bg] + [f'unit\t\t{u}\t\t\t\texp 0 armour 0 weapon_lvl 0' for u in GARRISONS['Opava']]) + '\r\n'
    st = st[:m_pr.start(2)] + pr_units + st[m_pr.end(2):]

# Slave gets the other 10 (with named historical characters for Palatinate, Nuremberg/Ansbach, Kiev)
NAMED_SLAVE = {
    'Nurnberg': (
        'bavaria', 'Johann_II von_Hohenzollern', 36, 'Austrian Bodyguard',
        'Biography_Johann_II_Hohenzollern 1 , Ethnic_German 1 , ReligionStarter 1 , LoyaltyStarter 1 , GovernorInclination 1 , Western_Edu 2 , GoodAdministrator 2 , Loyal 2 , GoodTaxman 1 , NaturalMilitarySkill 1 , House_Wurttemberg_5_von_Hohenzollern_t 1 , EthnoDetermined 1',
        'House_Wurttemberg_5_von_Hohenzollern, burgrave_of_nurnberg',
        'Johann_II_Hohenzollern',
    ),
    'Krakow': (
        'hungary', 'Spycimir Leliwita', 55, 'Bohemian Bodyguard',
        'Biography_Spycimir_Leliwita 1 , Ethnic_Polish 1 , ReligionStarter 1 , LoyaltyStarter 1 , GovernorInclination 1 , Western_Edu 2 , GoodAdministrator 2 , GoodTaxman 2 , Loyal 2 , PoliticsSkill 2 , EthnoDetermined 1',
        'voivode_of_krakow',
    ),
    'Kyiv': (
        'moldova', 'Fyodor Gediminovich', 45, 'Boieri Bodyguards',
        'Biography_Fyodor_Kiev 1 , Ethnic_Ruthenian 1 , Orthodox_Religion 1 , ReligionStarter 1 , LoyaltyStarter 1 , GovernorInclination 1 , GoodAdministrator 1 , NaturalMilitarySkill 1 , Stoic 1 , EthnoDetermined 1',
        'voivode_of_kiev',
    ),
    'Heidelberg': (
        'bavaria', 'Rudolf_II Wittelsbach', 39, 'Austrian Bodyguard',
        'Biography_Rudolf_II_Wittelsbach 1 , Ethnic_German 1 , ReligionStarter 1 , LoyaltyStarter 1 , GovernorInclination 1 , Western_Edu 2 , GoodAdministrator 1 , Just 1 , StrategyChivalry 1 , House_Bavaria_1_Wittselbach_t 1 , EthnoDetermined 1',
        'House_Bavaria_1_Wittselbach, count_palatine_of_rhine',
        'Rudolf_II_Wittelsbach',
    ),
    'Frankfurt': (
        'bavaria', 'Rudolf von_Praunheim', 45, 'Austrian Bodyguard',
        'Biography_Rudolf_Praunheim 1 , Ethnic_German 1 , ReligionStarter 1 , LoyaltyStarter 1 , GovernorInclination 1 , Western_Edu 1 , GoodAdministrator 2 , Just 1 , Loyal 1 , EthnoDetermined 1',
        'reichsschultheiss_of_frankfurt',
    ),
}
def make_slave_army(n, owner, fac_creator, cx, cy, idx):
    if n in NAMED_SLAVE:
        sub, cname, age, bg, tr, anc = NAMED_SLAVE[n][:6]
        port = f', portrait {NAMED_SLAVE[n][6]}' if len(NAMED_SLAVE[n]) > 6 else ''
        lines = [
            f'; Historical ruler {n}',
            f'character\tsub_faction {sub}, {cname}, named character, male, age {age}, x {cx}, y {cy}{port}',
            f'traits\t\t{tr}',
        ]
        if anc:
            lines.append(f'ancillaries\t{anc}')
        lines.extend([
            'army',
            f'unit\t\t{bg}\t\t\t\texp 1 armour 0 weapon_lvl 0',
        ])
        for u in GARRISONS.get(n, []):
            lines.append(f'unit\t\t{u}\t\t\t\texp 0 armour 0 weapon_lvl 0')
        return '\r\n'.join(lines) + '\r\n\r\n'
    return make_garrison(n, owner, fac_creator, cx, cy, idx)

slave_names = [n for n in NEW if NEW[n][0] == 'slave']
slave_set = '\r\n'.join(adapt_settlement(n, NEW[n][1]) for n in slave_names)
slave_gar = ''.join(make_slave_army(n, 'slave', NEW[n][1], NEW[n][3][0], NEW[n][3][1], i + 10)
                    for i, n in enumerate(slave_names, 1))
# Add Ruprecht I in Worms fort (19, 317) and Albrecht von Hohenzollern in Ansbach fort (50, 309)
slave_gar += (
    '; Palatinate fort Worms\r\n'
    'character\tsub_faction bavaria, Ruprecht_I Wittelsbach, named character, male, age 36, x 19, y 317\r\n'
    'traits\t\tBiography_Ruprecht_I_Wittelsbach 1 , Ethnic_German 1 , ReligionStarter 1 , LoyaltyStarter 1 , MilitaryInclination 1 , Western_Edu 2 , NaturalMilitarySkill 2 , GoodCommander 1 , GoodAdministrator 2 , Energetic 2 , Intelligent 2 , House_Bavaria_1_Wittselbach_t 1 , EthnoDetermined 1\r\n'
    'ancillaries\tHouse_Bavaria_1_Wittselbach\r\n'
    'army\r\n'
    'unit\t\tAustrian Bodyguard\t\t\texp 1 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n\r\n'
    '; Hohenzollern fort Ansbach\r\n'
    'character\tsub_faction bavaria, Albrecht von_Hohenzollern, named character, male, age 26, x 50, y 309\r\n'
    'traits\t\tBiography_Albrecht_Hohenzollern 1 , Ethnic_German 1 , ReligionStarter 1 , LoyaltyStarter 1 , MilitaryInclination 1 , Western_Edu 2 , Handsome 2 , Gregarious 1 , NaturalMilitarySkill 1 , Loyal 2 , House_Wurttemberg_5_von_Hohenzollern_t 1 , EthnoDetermined 1\r\n'
    'ancillaries\tHouse_Wurttemberg_5_von_Hohenzollern\r\n'
    'army\r\n'
    'unit\t\tAustrian Bodyguard\t\t\texp 1 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tLandsturm Archers\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tLandsturm Archers\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n\r\n'
    '; Frankfurt fort Frankenstein\r\n'
    'character\tsub_faction bavaria, Zdenek_30, general, male, age 30, x 26, y 315\r\n'
    'army\r\n'
    'unit\t\tAustrian Bodyguard\t\t\t\texp 1 armour 0 weapon_lvl 0\r\n'
    'unit\t\tGerman Knights\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n\r\n'
    '; County of Zollern fort Hohenzollern\r\n'
    'character\tsub_faction bavaria, Friedrich_IX von_Hohenzollern, named character, male, age 28, x 22, y 288\r\n'
    'traits\t\tBiography_Friedrich_IX_Hohenzollern 1 , Ethnic_Swabian 1 , ReligionStarter 1 , LoyaltyStarter 1 , GoodCommander 1 , BadTaxman 1 , GoodDefender 1 , PublicFaith 1 , Fertile 1 , House_Wurttemberg_5_von_Hohenzollern_t 1 , EthnoDetermined 1\r\n'
    'ancillaries\tHouse_Wurttemberg_5_von_Hohenzollern\r\n'
    'army\r\n'
    'unit\t\tAustrian Bodyguard\t\t\texp 1 armour 0 weapon_lvl 0\r\n'
    'unit\t\tRitters\t\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tGerman Knights\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tGerman Knights\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Halberdiers\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Halberdiers\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tGerman Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tGerman Spearmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n'
    'unit\t\tBurg Crossbowmen\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n\r\n'
)
# Garrisons (2-5 units) for unoccupied German, Hungarian, and Polish rebel forts
_FORT_GARS = [
    ('Waldsee', 'bavaria', 38, 283, 31, ['German Knights', 'German Spearmen', 'Burg Crossbowmen']),
    ('Ulm', 'bavaria', 43, 289, 32, ['Burg Halberdiers', 'German Spearmen', 'Burg Crossbowmen', 'Pavise Crossbowmen']),
    ('Feldkirch', 'bavaria', 34, 268, 33, ['German Spearmen', 'German Spearmen', 'Burg Crossbowmen']),
    ('Ravensburg', 'bavaria', 35, 279, 34, ['German Knights', 'Burg Halberdiers', 'German Spearmen', 'Burg Crossbowmen']),
    ('Weiden', 'bavaria', 75, 314, 35, ['Burg Halberdiers', 'German Spearmen', 'Burg Crossbowmen']),
    ('Wurzburg', 'bavaria', 39, 323, 36, ['German Knights', 'Burg Halberdiers', 'German Spearmen', 'Burg Crossbowmen', 'Pavise Crossbowmen']),
    ('Goppingen', 'austria', 38, 297, 37, ['Burg Halberdiers', 'German Spearmen', 'Burg Crossbowmen']),
    ('Heidenheim', 'austria', 46, 295, 38, ['German Spearmen', 'Burg Crossbowmen']),
    ('Baden', 'austria', 16, 299, 39, ['German Knights', 'Burg Halberdiers', 'German Spearmen', 'Burg Crossbowmen']),
    ('Zweibrucken', 'bavaria', 2, 308, 40, ['Burg Halberdiers', 'German Spearmen', 'Burg Crossbowmen']),
    ('Simmern', 'bavaria', 5, 325, 41, ['German Spearmen', 'German Spearmen', 'Burg Crossbowmen']),
    ('Zolyom', 'hungary', 169, 291, 42, ['Magyar Cavalry', 'Hungarian Spear Militia', 'Burg Halberdiers', 'Hungarian Crossbow Militia']),
    ('Oswiecim', 'hungary', 169, 319, 43, ['Polish Lancers', 'Burg Halberdiers', 'Burg Spearmen', 'Burg Crossbowmen']),
    ('Tarnow', 'hungary', 194, 317, 44, ['Polish Lancers', 'Burg Halberdiers', 'Burg Spearmen', 'Pavise Crossbowmen', 'Burg Crossbowmen']),
]
for _fn, _fsub, _fx, _fy, _fidx, _funits in _FORT_GARS:
    slave_gar += (
        f'; Fort {_fn}\r\n'
        f'character\tsub_faction {_fsub}, Zdenek_{_fidx}, general, male, age 30, x {_fx}, y {_fy}\r\n'
        'army\r\n'
        + ''.join(f'unit\t\t{_fu}\t\t\t\texp 0 armour 0 weapon_lvl 0\r\n' for _fu in _funits)
        + '\r\n'
    )

# Grant Konstanz, Chur, Trient titles to their current generals
for _cname, _canc in (
    ('Ulrich von_Konstanz', 'vogt_of_constance'),
    ('Ulrich von_Lenzburg', 'schultheiss_of_chur'),
    ('Nikolaus von_Brunn', 'prince_bishop_of_trient'),
):
    st = re.sub(
        rf'(character\t[^\r\n]*{re.escape(_cname)}[^\r\n]*\r?\ntraits\t[^\r\n]*\r?\n)(army)',
        rf'\1ancillaries\t{_canc}\r\n\2', st, count=1,
    )

anchor = re.search(r'^denari_kings_purse\s+1500000\r?\n', st[st.index('faction\tslave'):], re.M)
pos = st.index('faction\tslave') + anchor.end()
st = st[:pos] + '\r\n' + slave_set + '\r\n' + st[pos:]
# Slave characters MUST go BEFORE faction_standings and faction_relationships (otherwise parser stops and skips garrisons + forts!)
m_slave_rel = re.search(r'^(?:faction_standings|faction_relationships)\s', st[st.index('faction\tslave'):], re.M)
rel_pos = st.index('faction\tslave') + m_slave_rel.start()
st = st[:rel_pos] + slave_gar + st[rel_pos:]

# Resources in the north strip (y >= 309) + any in Cherkasy/Urach/Cremnicia not in TS
res = []
for line in fst.splitlines():
    m = re.match(r'^resource\s+\w+,\s*(\d+),\s*(\d+)', line)
    if m and int(m.group(2)) >= H:
        res.append(line)
hdr = re.search(r'^; >>>> start of resources section <<<<\s*\r?\n', st, re.M)
st = st[:hdr.end()] + '\r\n'.join(res) + '\r\n' + st[hdr.end():]

# Forts: all FoC forts in any of the 11 new regions OR y >= 309
name_of = {newcol[n]: f'{n}_Region' for n in NEW}
name_of.update({v['col']: k for k, v in TR.items()})
new_region_set = {f'{n}_Region' for n in NEW}
forts = {}
for line in fst.splitlines():
    m = re.match(r'^fort\s+(\d+)\s+(\d+)\s', line)
    if m:
        x, y = int(m.group(1)), int(m.group(2))
        if (x, y) in ((21, 310), (2, 281)):  # Heidelberg replaced by Worms; Ensisheim duplicates the original Mulhausen fort (2,280)
            continue
        c = tuple(int(v) for v in full[full.shape[0] - 1 - y, x])
        reg = name_of.get(c)
        if y >= H or reg in new_region_set or (x < 100 and y >= 250):
            if line not in st:
                forts.setdefault(reg, []).append(line)
forts.setdefault('Heidelberg_Region', []).append('fort 19 317 stone_fort_a culture mediterranean\t\t; Worms')
forts.setdefault('Frankfurt_Region', []).append('fort 26 315 stone_fort_a culture mediterranean\t\t; Frankenstein')
for reg, fl in forts.items():
    if reg is None:
        continue
    m = re.search(r'^region %s\s*\r?\nfarming_level 0\s*\r?\nfamine_threat 0\s*\r?\n' % reg, st, re.M)
    if m:
        st = st[:m.end()] + '\r\n'.join(fl) + '\r\n' + st[m.end():]
    else:
        st = st.replace('\r\nscript\r\ncampaign_script.txt',
                        f'\r\nregion {reg}\r\nfarming_level 0\r\nfamine_threat 0\r\n' + '\r\n'.join(fl) + '\r\n\r\nscript\r\ncampaign_script.txt', 1)
# Remove duplicate Schaffhausen fort at (22, 278) so only (19, 278) remains
st = re.sub(r'^fort 22 278 [^\r\n]*Schaffhausen[^\r\n]*\r?\n', '', st, flags=re.M)
wr(f'{TS}/{STRAT}', st, senc)
print('resources:', len(res), 'forts added:', {k: len(v) for k, v in forts.items()})

# ---------------- campaign_script.txt (witch fort-naming) ----------------
cs, cs_enc = rd(f'{BK}/{CSCRIPT}')
fcs, _ = rd(f'{FC}/{CSCRIPT}')
m_fw = re.search(r'monitor_event EventCounter EventCounterType rename_forts.*?end_monitor', fcs, re.S)
foc_w = m_fw.group(0)
witch_add = []
for fn in FORTS_NEW:
    if re.search(rf'\b{fn}\b', cs):
        continue
    hits = re.findall(rf'^[^\n]*\b{fn}\b[^\n]*$', foc_w, re.M)
    if hits:
        block = '\r\n'.join(h.rstrip('\r') for h in hits)
        if fn == 'Kaniv':
            block = block.replace('x 34, y 304', 'x 345, y 304')
        witch_add.append(block)
witch_add.append('   spawn_character slave, Worms, witch, age 16, x 18, y 317\r\n   console_command move_character Worms, 19, 317')
witch_add.append('   spawn_character slave, Frankenstein, witch, age 16, x 26, y 316\r\n   console_command move_character Frankenstein, 26, 315')
witch_add.append('   spawn_character slave, Harburg, witch, age 16, x 53, y 296\r\n   console_command move_character Harburg, 52, 296')
cs = cs.replace('   spawn_character slave, Ravensburg, witch',
                '\r\n\r\n'.join(witch_add) + '\r\n\r\n   spawn_character slave, Ravensburg, witch', 1)
# Move Schaffhausen witch from deleted (22,278) to (19,278)
cs = cs.replace('spawn_character slave, Schaffhausen, witch, age 16, x 22, y 279',
                'spawn_character slave, Schaffhausen, witch, age 16, x 19, y 279', 1)
cs = cs.replace('console_command move_character Schaffhausen, 22, 278',
                'console_command move_character Schaffhausen, 19, 278', 1)
# Move Karel's return spawn in front of Prague (111, 317)
cs = cs.replace('character\tKarel Lucembursky, named character, x 136, y 303',
                'character\tKarel Lucembursky, named character, x 111, y 317', 1)
wr(f'{TS}/{CSCRIPT}', cs, cs_enc)
print('witches added:', len(witch_add))

# ---------------- descr_names.txt & text/names.txt ----------------
CHAR_NAMES = {
    'von_Praunheim': 'von Praunheim',
    'Friedrich_IX': 'Friedrich IX',
    'Zdenek_30': 'Zdeněk',
    'Zdenek_31': 'Zdeněk', 'Zdenek_32': 'Zdeněk', 'Zdenek_33': 'Zdeněk', 'Zdenek_34': 'Zdeněk',
    'Zdenek_35': 'Zdeněk', 'Zdenek_36': 'Zdeněk', 'Zdenek_37': 'Zdeněk', 'Zdenek_38': 'Zdeněk',
    'Zdenek_39': 'Zdeněk', 'Zdenek_40': 'Zdeněk', 'Zdenek_41': 'Zdeněk', 'Zdenek_42': 'Zdeněk',
    'Zdenek_43': 'Zdeněk', 'Zdenek_44': 'Zdeněk',
    'Rudolf_II': 'Rudolf II',
    'Ruprecht_I': 'Ruprecht I',
    'Johann_II': 'Johann II',
    'Zdenek_1': 'Zdeněk',
    'Zdenek_12': 'Zdeněk',
    'Zdenek_13': 'Zdeněk',
    'Zdenek_14': 'Zdeněk',
    'Zdenek_15': 'Zdeněk',
    'Zdenek_17': 'Zdeněk',
    'Zdenek_18': 'Zdeněk',
    'Zdenek_19': 'Zdeněk',
    'Zdenek_20': 'Zdeněk',
}
dn_txt, dn_enc = rd(f'{BK}/data/descr_names.txt')
miss_dn = [f for f in FORTS_NEW + ['Worms'] + list(CHAR_NAMES) if f not in dn_txt]
if miss_dn:
    dn_txt = dn_txt.replace('\t\tZnaim\r\n', '\t\tZnaim\r\n' + ''.join(f'\t\t{f}\r\n' for f in miss_dn), 1)
    if 'Karlstejn' not in dn_txt:
        dn_txt = dn_txt.replace('\t\tZnaim\n', '\t\tZnaim\n' + ''.join(f'\t\t{f}\n' for f in miss_dn), 1)
    wr(f'{TS}/data/descr_names.txt', dn_txt, dn_enc)

nt_txt, nt_enc = rd(f'{BK}/data/text/names.txt')
fnt_txt, _ = rd(f'{FC}/data/text/names.txt')
nt_add = []
for f in FORTS_NEW + ['Worms']:
    if f'{{{f}}}' not in nt_txt:
        m = re.search(r'^\{%s\}.*$' % re.escape(f), fnt_txt, re.M)
        nt_add.append(m.group(0).rstrip('\r') if m else f'{{{f}}}{f.replace("_", " ")}')
for k, v in CHAR_NAMES.items():
    if f'{{{k}}}' not in nt_txt:
        nt_add.append(f'{{{k}}}{v}')
if nt_add:
    nt_txt = nt_txt.rstrip() + '\r\n' + '\r\n'.join(nt_add) + '\r\n'
nt_txt = nt_txt.replace('{Hory_Kutne}Hory Kutne', '{Hory_Kutne}Kutná Hora', 1)
nt_txt = nt_txt.replace('{Karlstejn}Karlštejn', '{Karlstejn}Křivoklát', 1)
nt_txt = nt_txt.replace('{Karlstejn}Karlstejn', '{Karlstejn}Křivoklát', 1)
nt_txt = nt_txt.replace('{Simmern}Simmern', '{Simmern}Alzey', 1)
wr(f'{TS}/data/text/names.txt', nt_txt, nt_enc)
if os.path.exists(f'{TS}/data/text/names.txt.strings.bin'):
    os.remove(f'{TS}/data/text/names.txt.strings.bin')
print('fort names added to descr_names:', len(miss_dn), 'text/names:', len(nt_add))

# ---------------- Prague & Krakow map icons (from FoC) ----------------
fv_fc = f'{FC}/data/models_strat/residences/central_european/faction_variants'
fv_ts = f'{TS}/data/models_strat/residences/central_european/faction_variants'
shutil.copytree(f'{fv_fc}/bohemia', f'{fv_ts}/bohemia', dirs_exist_ok=True)
shutil.copytree(f'{fv_fc}/poland', f'{fv_ts}/poland', dirs_exist_ok=True)
shutil.copy2(f'{fv_fc}/poland/CE_city_5_metropolis-(Vienna).cas', f'{fv_ts}/hungary/CE_city_5_metropolis-(Vienna).cas')
for tex in os.listdir(f'{fv_fc}/poland/textures'):
    dst_t = f'{fv_ts}/hungary/textures/{tex}'
    if not os.path.exists(dst_t):
        shutil.copy2(f'{fv_fc}/poland/textures/{tex}', dst_t)

# ---------------- Enable slave as playable (temporary for inspection) ----------------
sm_txt, sm_enc = rd(f'{BK}/data/descr_sm_factions.txt')
sm_txt = sm_txt.replace('special_faction_type\t\t\t\tslave_faction', ';special_faction_type\t\t\t\tslave_faction', 1)
wr(f'{TS}/data/descr_sm_factions.txt', sm_txt, sm_enc)

cd_txt, cd_enc = rd(f'{BK}/data/text/campaign_descriptions.txt')
if '{IMPERIAL_CAMPAIGN_SLAVE_TITLE}' not in cd_txt:
    cd_txt = cd_txt.rstrip() + '\r\n{IMPERIAL_CAMPAIGN_SLAVE_TITLE}Rebeldes\r\n{IMPERIAL_CAMPAIGN_SLAVE_DESCR}Facción rebelde (pruebas).\r\n'
    wr(f'{TS}/data/text/campaign_descriptions.txt', cd_txt, cd_enc)
    if os.path.exists(f'{TS}/data/text/campaign_descriptions.txt.strings.bin'):
        os.remove(f'{TS}/data/text/campaign_descriptions.txt.strings.bin')

# ---------------- EOP titles & ancillaries (Bohemia King + 5 northern regional titles) ----------------
ft_txt, ft_enc = rd(f'{BK}/eopData/eopScripts/Factional_Titles/FactionalTitles.lua')
old_boh_king = (
    '    if(factionStruct.settlementsNum > 1\n'
    '    and M2TW.campaign:getSettlementByName("Ceske_Budejovice").ownerFaction.name == factionStruct.name\n'
    '    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name) then'
)
new_boh_king = (
    '    if(factionStruct.settlementsNum > 1\n'
    '    and M2TW.campaign:getSettlementByName("Prague").ownerFaction.name == factionStruct.name\n'
    '    and M2TW.campaign:getSettlementByName("Opava").ownerFaction.name == factionStruct.name\n'
    '    and M2TW.campaign:getSettlementByName("Ceske_Budejovice").ownerFaction.name == factionStruct.name\n'
    '    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name) then'
)
if old_boh_king.replace('\n', '\r\n') in ft_txt:
    ft_txt = ft_txt.replace(old_boh_king.replace('\n', '\r\n'), new_boh_king.replace('\n', '\r\n'), 1)
else:
    ft_txt = ft_txt.replace(old_boh_king, new_boh_king, 1)
wr(f'{TS}/eopData/eopScripts/Factional_Titles/FactionalTitles.lua', ft_txt, ft_enc)

NEW_TITLES = [
    'voivode_of_kiev', 'voivode_of_krakow', 'voivode_of_ruthenia', 'burgrave_of_prague', 'duke_of_silesia',
    'ispan_of_cremnicia', 'starosta_of_cherkasy', 'voivode_of_volhynia', 'voivode_of_sandomierz',
    'burgrave_of_nurnberg', 'count_of_urach',
    'House_Wurttemberg_5_von_Hohenzollern',
    'duke_of_wurttemberg', 'crown_duke_of_swabia',
]
NEW_TITLE_SETTLEMENTS = {
    'Kyiv': 'voivode_of_kiev', 'Krakow': 'voivode_of_krakow', 'Lwow': 'voivode_of_ruthenia',
    'Prague': 'burgrave_of_prague', 'Opava': 'duke_of_silesia',
    'Cremnicia': 'ispan_of_cremnicia', 'Cherkasy': 'starosta_of_cherkasy',
    'Krzemieniec': 'voivode_of_volhynia', 'Pilzno': 'voivode_of_sandomierz',
    'Nurnberg': 'burgrave_of_nurnberg', 'Urach': 'count_of_urach',
}

# 1) export_descr_ancillaries.txt
teda_txt, teda_enc = rd(f'{BK}/data/export_descr_ancillaries.txt')
feda_txt, _ = rd(f'{FC}/data/export_descr_ancillaries.txt')
eda_add = []
for a in NEW_TITLES:
    if not re.search(rf'^Ancillary\s+{a}\b', teda_txt, re.M):
        ma = re.search(rf'^Ancillary\s+{a}\b.*?(?=\r?\nAncillary\s|\r?\nTrigger\s|\Z)', feda_txt, re.M | re.S)
        if ma:
            eda_add.append(ma.group(0).rstrip())
# Custom Palatinate ancillaries + icons + Hohenzollern house trait
CUSTOM_ANC = """Ancillary count_palatine_of_rhine
    Type regional_title
    Transferable 1
    Image count_palatine_of_rhine.tga
    Description count_palatine_of_rhine_desc
    EffectsDescription count_palatine_of_rhine_effects_desc

    Effect TaxCollection 10
    Effect Trading 5
    Effect Farming 1

;------------------------------

Ancillary prince_elector_palatine
    Type regional_title
    Transferable 1
    Image prince_elector_palatine.tga
    Description prince_elector_palatine_desc
    EffectsDescription prince_elector_palatine_effects_desc

    Effect TaxCollection 10
    Effect Trading 10
    Effect Farming 1
    Effect Authority 1

;------------------------------

Ancillary reichsschultheiss_of_frankfurt
    Type regional_title
    Transferable 1
    Image reichsschultheiss_of_frankfurt.tga
    Description reichsschultheiss_of_frankfurt_desc
    EffectsDescription reichsschultheiss_of_frankfurt_effects_desc

    Effect Trading 10
    Effect TaxCollection 10
    Effect Law 1
    Effect Loyalty -1
    Effect Disposition 1 ;for minor title limit per character
""".replace('\n', '\r\n')
eda_add.append(CUSTOM_ANC)

if eda_add:
    m_trig = re.search(r'^Trigger\s', teda_txt, re.M)
    if m_trig:
        teda_txt = teda_txt[:m_trig.start()] + '\r\n\r\n'.join(eda_add) + '\r\n\r\n' + teda_txt[m_trig.start():]
    else:
        teda_txt = teda_txt.rstrip() + '\r\n\r\n' + '\r\n\r\n'.join(eda_add) + '\r\n'

PALATINATE_TRIGGERS = """
Trigger Gain_Count_Palatine_of_Rhine
    WhenToTest CharacterTurnEndInSettlement
    Condition SettlementName Heidelberg
        and FactionReligion catholic
        and SettlementBuildingExists >= feudal_estates
        and not I_WorldwideAncillaryExists count_palatine_of_rhine

    AcquireAncillary count_palatine_of_rhine chance  100

;------------------------------------------
Trigger Gain_Prince_Elector_Palatine
    WhenToTest CharacterTurnEndInSettlement
    Condition IsFactionLeader
        and SettlementName Heidelberg
        and FactionReligion catholic
        and SettlementBuildingExists >= large_feudal_estates
        and FactionwideAncillaryExists count_palatine_of_rhine
        and not I_WorldwideAncillaryExists prince_elector_palatine

    AcquireAncillary prince_elector_palatine chance  100
""".replace('\n', '\r\n')
if 'Gain_Count_Palatine_of_Rhine' not in teda_txt:
    teda_txt = teda_txt.rstrip() + '\r\n\r\n' + PALATINATE_TRIGGERS
wr(f'{TS}/data/export_descr_ancillaries.txt', teda_txt, teda_enc)

# 2) text/export_ancillaries.txt (pull full Spanish descriptions from FoC Spanish addon where available)
tea_txt, tea_enc = rd(f'{BK}/data/text/export_ancillaries.txt')
fea_txt, _ = rd(f'{FC}/data/text/export_ancillaries.txt')
_foc_es_raw, _ = rd('mods/Fall_of_Constantinople_2.0_ESPAOL_addon_more_upkeep_in_forts/data/text/export_ancillaries.txt')
_foc_es_lines = []
for _ln in _foc_es_raw.splitlines():
    if _foc_es_lines and _ln.strip() and not _ln.startswith(('{', '¬', ';')):
        _foc_es_lines[-1] += _ln
    else:
        _foc_es_lines.append(_ln)
_foc_es_txt = '\n'.join(_foc_es_lines)

SPANISH_ANC_TEXTS = {
    'ispan_of_cremnicia': (
        'Ispán de Cremnicia',
        (
            r'Kremnica figuró entre las principales ciudades mineras de Europa durante la Edad Media gracias a los abundantes yacimientos de oro de los montes de Kremnica. '
            r'Tras la devastación mongola del siglo XIII, los reyes húngaros invitaron a colonos alemanes que revitalizaron la minería con nuevas técnicas. En 1328 recibió privilegios de ciudad real de manos de Carlos Roberto de Anjou.\n\n'
            r'En 1331 pasó a ser sede del conde de la cámara (Kammergraf), jefe de la cámara minera y de ceca más importante del Reino de Hungría, con autoridad sobre las minas y casas de moneda de doce condados. '
            r'La producción constante de oro y plata convirtió a Cremnicia en la capital de las ciudades mineras de la Alta Hungría y en una de las urbes más prósperas del reino.'
        ),
        r'Bonificación del +5% a los ingresos por impuestos\nBonificación del +15% a los ingresos mineros',
    ),
    'House_Wurttemberg_5_von_Hohenzollern': (
        'Casa de Hohenzollern',
        (
            r'La Casa de Hohenzollern es una dinastía real alemana y, entre 1871 y 1918, dinastía imperial cuyos miembros fueron príncipes, electores, '
            r'reyes y emperadores de Hohenzollern, Brandeburgo, Prusia, el Imperio alemán (respectivamente) y Rumanía. La familia procedía de los alrededores '
            r'de la ciudad de Hechingen, en Suabia, a finales del siglo XI, y tomó su nombre del castillo de Hohenzollern. Los primeros antepasados de los '
            r'Hohenzollern se mencionan en 1061.\n\nLa familia Hohenzollern se dividió en dos ramas: la rama suaba católica y la rama franconia protestante, '
            r'que gobernó el burgraviato de Núremberg y más tarde se convirtió en la rama de Brandeburgo-Prusia. La rama suaba gobernó los principados de '
            r'Hohenzollern-Hechingen y Hohenzollern-Sigmaringen hasta 1849, y también reinó en Rumanía de 1866 a 1947. Los miembros de la rama franconia se '
            r'convirtieron en margraves de Brandeburgo en 1415 y duques de Prusia en 1525.'
        ),
        r'Autoridad +1\nMando +1\nLealtad +1 (si el líder de la facción actual proviene de esta casa)\nLealtad -2 (si el líder de la facción actual no proviene de esta casa)\nEncanto +1',
    ),
}
for _ak in NEW_TITLES:
    if _ak in SPANISH_ANC_TEXTS:
        continue
    _m1 = re.search(rf'^\{{{re.escape(_ak)}\}}(.*)$', _foc_es_txt, re.M)
    _m2 = re.search(rf'^\{{{re.escape(_ak)}_desc\}}(.*)$', _foc_es_txt, re.M)
    _m3 = re.search(rf'^\{{{re.escape(_ak)}_effects_desc\}}(.*)$', _foc_es_txt, re.M)
    if _m1 and _m2 and _m3:
        _desc = _m2.group(1).rstrip()
        if _desc.endswith(r'\n'):
            _desc = _desc[:-2]
        SPANISH_ANC_TEXTS[_ak] = (_m1.group(1).rstrip(), _desc, _m3.group(1).rstrip())
ea_add = []
for a in NEW_TITLES:
    if a in SPANISH_ANC_TEXTS:
        nm_es, d_es, e_es = SPANISH_ANC_TEXTS[a]
        for key, val in ((a, nm_es), (f'{a}_desc', d_es + r'\n'), (f'{a}_effects_desc', e_es)):
            tea_txt = re.sub(rf'^(\{{{re.escape(key)}\}}).*$', lambda m: m.group(1) + val, tea_txt, flags=re.M)
            if f'{{{key}}}' not in tea_txt:
                ea_add.append(f'{{{key}}}{val}')
        continue
    for key in (a, f'{a}_desc', f'{a}_effects_desc'):
        if f'{{{key}}}' not in tea_txt:
            m = re.search(r'^\{%s\}.*$' % re.escape(key), fea_txt, re.M)
            if m:
                ea_add.append(m.group(0).rstrip('\r'))

pal_texts = {
    'count_palatine_of_rhine': 'Conde palatino del Rin',
    'count_palatine_of_rhine_desc': (
        r'El título de Conde Palatino del Rin nació en el siglo X como el más alto oficio judicial del palacio real franco '
        r'en Lotaringia y el curso medio del Rin. Desde principios del siglo XIII la dignidad pasó a la casa bávara de Wittelsbach, '
        r'que consolidó en Heidelberg su sede principal y obtuvo tras el Tratado de Pavía (1329) el dominio pleno del Palatinado Renano, '
        r'controlando las ricas rutas comerciales y aduanas fluviales entre Alsacia y Franconia.\n'
    ),
    'count_palatine_of_rhine_effects_desc': r'Bonificación del +10% a los ingresos por impuestos\nBonificación del +5% a los ingresos comerciales\nProducción agrícola +1',
    'prince_elector_palatine': 'Príncipe elector del Palatinado',
    'prince_elector_palatine_desc': (
        r'El Conde Palatino del Rin ocupaba un lugar preeminente entre los siete príncipes electores del Sacro Imperio Romano Germánico, '
        r'ostentando el oficio imperial de Archisenescal (Erztruchsess) y el derecho de actuar como vicario imperial en las tierras del derecho franco '
        r'durante los interregnos. Su voto resultaba decisivo en la elección del Rey de Romanos en Fráncfort y situaba al Palatinado entre las casas '
        r'seculares más poderosas de Alemania.\n'
    ),
    'prince_elector_palatine_effects_desc': r'Bonificación del +10% a los ingresos por impuestos\nBonificación del +10% a los ingresos comerciales\nProducción agrícola +1\nAutoridad +1',
    'reichsschultheiss_of_frankfurt': 'Reichsschultheiss de Frankfurt',
    'reichsschultheiss_of_frankfurt_desc': (
        r'Frankfurt am Main, ciudad real a orillas del río Meno, fue uno de los grandes centros comerciales del Imperio. Su feria y su ceca, establecidas en el siglo XII, '
        r'atraían a mercaderes de toda Alemania, y desde 1333 la ciudad creció más allá de sus viejas murallas con un nuevo barrio, la Neustadt, rodeado por una segunda muralla.\n\n'
        r'El Reichsschultheiss era el juez del rey en la ciudad. El cargo se creó en 1220, bajo los emperadores staufen, para reemplazar a los bailíos reales y recaudar con mayor eficacia '
        r'los ingresos del Imperio. Presidía el tribunal imperial y representaba a la corona ante el consejo patricio, que gobernaba los asuntos de la ciudad desde 1266 junto a dos alcaldes elegidos cada año. '
        r'El cargo estuvo durante mucho tiempo en manos de la familia de caballeros de Sachsenhausen-Praunheim, cuyos miembros sirvieron también como guarnición del castillo imperial de Friedberg.\n'
    ),
    'reichsschultheiss_of_frankfurt_effects_desc': r'Bonificación del +10% a los ingresos comerciales\nBonificación del +10% a los ingresos por impuestos\nLey +1\nLealtad -1',
}
for key, val in pal_texts.items():
    tea_txt = re.sub(rf'^(\{{{re.escape(key)}\}}).*$', lambda m: m.group(1) + val, tea_txt, flags=re.M)
    if f'{{{key}}}' not in tea_txt:
        ea_add.append(f'{{{key}}}{val}')
if ea_add:
    tea_txt = tea_txt.rstrip() + '\r\n' + '\r\n'.join(ea_add) + '\r\n'
    wr(f'{TS}/data/text/export_ancillaries.txt', tea_txt, tea_enc)
    if os.path.exists(f'{TS}/data/text/export_ancillaries.txt.strings.bin'):
        os.remove(f'{TS}/data/text/export_ancillaries.txt.strings.bin')

# 3) icons (data/ui/ancillaries + 3x ancillary sizes 41x41, 50x50, 64x64)
for a in NEW_TITLES:
    src_ico = f'{FC}/data/ui/ancillaries/{a}.tga'
    dst_ico = f'{TS}/data/ui/ancillaries/{a}.tga'
    if os.path.exists(src_ico):
        if not os.path.exists(dst_ico):
            shutil.copy2(src_ico, dst_ico)
        for sz in (41, 50, 64):
            d3 = f'{TS}/data/ui/3x ancillary sizes/{sz}x{sz}/{a}.tga'
            if not os.path.exists(d3):
                Image.open(src_ico).convert('RGBA').resize((sz, sz), Image.LANCZOS).save(d3)

# Clean seamless parchment background sampled from Tsardoms' title parchment edges (no leftover crown)
_tmpl_64 = Image.open(f'{TS}/data/ui/3x ancillary sizes/64x64/duke_of_austria.tga').convert('RGBA')
_t_arr = np.asarray(_tmpl_64).copy()
# Sample clean parchment strip (cols 0..6, rows 6..58) and mirror/tile it across the interior
_strip = _t_arr[8:56, 1:7].mean(axis=(0, 1)).astype(np.uint8)
_parch = _t_arr.copy()
# Fill top/bottom leftover crown pixels and center cleanly with subtle parchment noise
_rng_p = np.random.default_rng(42)
_noise = _rng_p.integers(-10, 11, size=(64, 64, 3))
_base_p = np.clip(_strip[:3].astype(int) + _noise, 0, 255).astype(np.uint8)
_mask_p = ((np.arange(64)[:, None] >= 4) & (np.arange(64)[:, None] < 60) & (np.arange(64)[None, :] >= 4) & (np.arange(64)[None, :] < 60))[..., None]
_parch[:, :, :3] = np.where(_mask_p, _base_p, _t_arr[:, :, :3])
# Also clean top/bottom center where Austria's crown poked out
_parch[:8, 8:56, :3] = _base_p[:8, 8:56]
_parch[56:, 8:56, :3] = _base_p[56:, 8:56]
_parchment_64 = Image.fromarray(_parch, 'RGBA')

def make_parchment_icon(src_png):
    im = Image.open(src_png).convert('RGBA')
    arr = np.asarray(im).copy()
    h, w = arr.shape[:2]
    # Flood-fill from corners to make exterior background transparent
    bg = arr[0, 0, :3].astype(int)
    vis = np.zeros((h, w), dtype=bool)
    stack = [(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)]
    while stack:
        yy, xx = stack.pop()
        if yy < 0 or yy >= h or xx < 0 or xx >= w or vis[yy, xx]:
            continue
        if np.abs(arr[yy, xx, :3].astype(int) - bg).max() <= 35:
            vis[yy, xx] = True
            arr[yy, xx, 3] = 0
            stack.extend(((yy - 1, xx), (yy + 1, xx), (yy, xx - 1), (yy, xx + 1)))
    shield = Image.fromarray(arr, 'RGBA')
    shield.thumbnail((50, 50), Image.LANCZOS)
    out = _parchment_64.copy()
    out.paste(shield, ((64 - shield.width) // 2, (64 - shield.height) // 2), shield)
    return out

for fn, dst_name in [
    ('C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797703225724_82714c79.png', 'count_palatine_of_rhine.tga'),
    ('C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797704084607_b0219f48.png', 'prince_elector_palatine.tga'),
    ('C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797803944946_363a9651.png', 'reichsschultheiss_of_frankfurt.tga'),
    ('C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797819064188_6fafcfcf.png', 'House_Wurttemberg_5_von_Hohenzollern.tga'),
]:
    if os.path.exists(fn):
        im_u = make_parchment_icon(fn)
        im_u.resize((41, 41), Image.LANCZOS).save(f'{TS}/data/ui/ancillaries/{dst_name}')
        for sz in (41, 50, 64):
            im_u.resize((sz, sz), Image.LANCZOS).save(f'{TS}/data/ui/3x ancillary sizes/{sz}x{sz}/{dst_name}')

# 3b) Character biographies & Hohenzollern house trait in export_descr_character_traits.txt + export_vnvs.txt
BIOGRAPHIES = {
    'Biography_Friedrich_IX_Hohenzollern': (
        r'Federico IX de Zollern, llamado "el Conde Negro" (Schwarzgraf) y también "el Viejo", fue el segundo hijo del conde Federico VIII de Zollern, de la línea suaba de los Hohenzollern. '
        r'En 1339 sucedió a su hermano mayor como conde de Zollern y señor del castillo de Hohenzollern, entre el Neckar y el Danubio, cerca de Hechingen. En 1341 se casó con Adelheid, hija del conde Burchard V de Hohenberg-Wildenberg, '
        r'y tuvieron cinco hijos. El 27 de julio de 1342 firmó con la línea de Zollern-Schalksburg un tratado de senioría agnaticia: el mayor de los dos condes decidiría quién heredaría el feudo original de Zollern.\n\n'
        r'En 1344 repartió la herencia con su hermano menor, Federico el Estrasburgués, que había sido canónigo en Estrasburgo y volvió al estado laico, y con ello se dividió también la propiedad del castillo. '
        r'Un tercer hermano, Ostertag, canónigo de Augsburgo y hospitalario, renunció a la herencia. Federico IX fundó la línea de los Condes Negros y, por disponer de más fuerza militar, llegó a ser capitán de la Liga del León, '
        r'una asociación de nobles suabos. Su casa sufrió problemas económicos crecientes. Murió entre 1377 y 1379, y se desconocen las circunstancias. Su hijo Federico X lo sucedió y murió en 1412, y con él se extinguió la línea: '
        r'el condado pasó a los descendientes del Estrasburgués. Dos de sus hijas, Ana y Sofía, murieron como monjas en Königsfeld y en Stetten.'
    ),
    'Biography_Rudolf_Praunheim': (
        r'Rudolf von Praunheim perteneció a una familia de caballeros de Frankfurt, los Sachsenhausen-Praunheim, que durante generaciones estuvo ligada al cargo de juez imperial de la ciudad. '
        r'Ocupó varios puestos de influencia en Frankfurt y en la Wetterau. Entre 1342 y 1345 se casó en segundas nupcias con una mujer llamada Christine, de familia desconocida, '
        r'y tuvo con ella a Rudolf, que más tarde también sería juez de la ciudad.\n\n'
        r'Murió en 1371, y se desconocen las circunstancias. Tras su muerte, los hijos de sus dos matrimonios se enfrentaron por la herencia ante el tribunal de Frankfurt y después ante la corte real de Praga, '
        r'hasta que el pleito pasó a los tribunales de los arzobispos de Tréveris y Maguncia. Sus hijos ocuparon su lugar como guarnición del castillo imperial de Friedberg.'
    ),
    'Biography_Rudolf_II_Wittelsbach': (
        r'Rodolfo nació el 8 de agosto de 1306 en Wolfratshausen, hijo del duque Rodolfo I de Baviera y de Matilde de Nassau, y sobrino del emperador Luis IV. '
        r'Su padre murió cuando él todavía era muy joven, y durante años el Palatinado estuvo en manos de su tío el emperador. Esa disputa dentro de la casa Wittelsbach '
        r'terminó con el Tratado de Pavía, firmado en 1329. Por él, el Palatinado del Rin y el Alto Palatinado pasaron a Rodolfo, a su hermano Ruperto y a su sobrino Ruperto II, '
        r'hijo del difunto Adolfo, el mayor de los hermanos, muerto en 1327. Desde ese año Rodolfo gobernó el Palatinado del Rin como cabeza de la rama palatina de la casa.\n\n'
        r'Se casó en 1328 con Ana de Carintia-Tirol, que murió en 1331 y le dejó una hija. El 13 de febrero de 1338 el Palatinado se repartió entre él y su sobrino Ruperto II. '
        r'En 1348 contrajo segundas nupcias con Margarita de Sicilia, matrimonio que no tuvo hijos. Fue en los últimos años de su vida cuando quedó ciego y recibió el apodo de "el Ciego". '
        r'Murió el 4 de octubre de 1353 en Neustadt, a los cuarenta y siete años; no se conoce la causa. Le sucedió su hermano Ruperto, que quedó como único conde palatino.'
    ),
    'Biography_Ruprecht_I_Wittelsbach': (
        r'Ruperto nació el 9 de junio de 1309 en Wolfratshausen, hijo menor del duque Rodolfo I de Baviera. Se lo recordó como "el Rojo". Creció en una casa dividida por la rivalidad '
        r'entre su padre y su tío Luis IV, y vio cómo el Palatinado pasaba años bajo control del futuro emperador. El Tratado de Pavía de 1329 lo devolvió a los hijos de Rodolfo I, '
        r'y desde entonces Ruperto gobernó junto con su hermano Rodolfo II. En 1338 participó en el reparto del Palatinado con su sobrino Ruperto II.\n\n'
        r'A la muerte de Rodolfo II, en octubre de 1353, heredó sus dominios y quedó como único conde palatino. En enero de 1356 el Palatinado fue reconocido como electorado secular '
        r'del Imperio, y Ruperto pasó a ser elector. Se casó dos veces, primero con Isabel de Namur y después con Beatriz de Jülich-Berg, bisnieta de su hermano mayor Adolfo. '
        r'Hacia el final de su reinado fundó la Universidad de Heidelberg, en 1386. Murió el 16 de febrero de 1390 en Neustadt an der Weinstraße; no se conoce la causa. '
        r'Su sobrino Ruperto II fue proclamado elector ese mismo día, y su descendiente Ruperto III llegaría a ser rey de romanos en 1400.'
    ),
    'Biography_Johann_II_Hohenzollern': (
        r'Juan nació hacia 1309, hijo mayor del burgrave Federico IV de Núremberg y de Margarita de Carintia. Su padre fue un colaborador cercano de Luis de Baviera en las guerras contra '
        r'Federico de Austria, y casi cada año compró tierras con lo que ganaba. En 1331 adquirió la ciudad de Ansbach con la fortaleza de Dornberg, comprada a los condes de Oettingen, '
        r'el núcleo de los futuros dominios de la casa. Federico murió en mayo de 1332, y Juan lo sucedió como burgrave. Se casó con Isabel de Henneberg, con quien tuvo a Federico V en 1333, entre otros hijos.\n\n'
        r'Se lo conoció como "el Adquiridor" por lo mucho que engrandeció el patrimonio franconio de los Hohenzollern. En 1338 el conde Otto VI de Orlamünde le empeñó la señoría de Plassenburg '
        r'con Kulmbach, Trebgast y Berneck, y en 1340, al extinguirse esa familia, la heredó en virtud de un contrato sucesorio. Siguió la tradición de su padre de lealtad al emperador Luis IV. '
        r'Sus hermanos Federico y Berthold hicieron carrera en la Iglesia: Federico fue obispo de Regensburg desde 1340 y Berthold, de Eichstätt desde 1354. Murió el 31 de julio de 1357, '
        r'a los cuarenta y siete años; no se conoce la causa. Su hijo Federico V lo sucedió, y su nieto Federico VI llegaría a ser elector de Brandeburgo como Federico I.'
    ),
    'Biography_Albrecht_Hohenzollern': (
        r'Alberto nació hacia 1319, hijo menor de Federico IV de Núremberg y de Margarita de Carintia, y hermano del burgrave Juan II. Tenía unos trece años cuando murió su padre, '
        r'que había convertido a los Hohenzollern en una de las familias más ricas de Franconia y en aliados fieles de Luis de Baviera. Entre sus hermanos hubo dos obispos: '
        r'Federico, titular de Regensburg desde 1340 hasta su muerte en 1365, y Berthold, que fue obispo de Eichstätt desde 1354 y canciller del emperador Carlos IV.\n\n'
        r'Fue conocido con el apodo de "el Hermoso" y figura como burgrave de Núremberg en las genealogías de la casa, donde actuó junto a su hermano mayor en el gobierno de los dominios franconios. '
        r'Tuvo una hija, Ana, que se casó con Swantibor III, duque de Pomerania. Murió en 1361; se desconocen el lugar y las circunstancias de su muerte. '
        r'Sus dominios quedaron en la familia, y su sobrino Federico V los mantuvo unidos bajo el título de burgrave.'
    ),
    'Biography_Fyodor_Kiev': (
        r'Fiódor fue un príncipe ortodoxo de origen lituano que gobernó Kiev desde 1324. Según la tradición cronística, era hijo de Butvydas y hermano de Gediminas, el gran duque de Lituania; '
        r'su nombre pagano se perdió y solo se conservó el que recibió al bautizarse. Llegó a una ciudad arruinada por la invasión mongola, con sus iglesias destruidas y una población muy reducida. '
        r'El principado de Kiev era vasallo de la Horda de Oro desde 1301, y las fuentes registran la presencia en la ciudad de un recaudador tártaro (basqaq) con unos cincuenta hombres, '
        r'señal de que el tributo se pagaba a pesar de tener un príncipe lituano.\n\n'
        r'Gediminas murió en 1341, y sus hijos, Algirdas y Kęstutis, derrocaron a su hermano Jaunutis en 1345. Si el parentesco que dan las crónicas es cierto, eran sobrinos de Fiódor. '
        r'Kiev pasó a control lituano pleno tras la batalla de Aguas Azules, en 1362, cuando el príncipe fue reemplazado por Volodímir Olgérdovich, hijo de Algirdas, según la Crónica de Hustyn. '
        r'De la vida de Fiódor después de ese año no queda noticia, y se desconocen las circunstancias de su muerte.'
    ),
    'Biography_Spycimir_Leliwita': (
        r'Spycimir, de la casa Leliwa, fue uno de los magnates más poderosos de Pequeña Polonia en tiempos de Władysław Łokietek y de Casimiro III. Fue castellano de Cracovia, '
        r'y también se lo conoce como Spytko de Melsztyn. En 1330 el rey Łokietek le concedió el privilegio de ciudad para Tarnów, la población que él mismo había fundado en sus tierras. '
        r'Allí se levantó la primera iglesia de ladrillo, probablemente por su iniciativa. Con los años Tarnów se convirtió en el centro de sus dominios y en el núcleo de la casa de los Tarnowski.\n\n'
        r'Se casó con Stanisława, de la casa de Bogoria y Skotnik, y tuvieron a Rafał, nacido hacia 1330. En la corte formó parte del grupo de dignatarios de Pequeña Polonia que defendieron '
        r'una alianza estrecha con los Anjou de Hungría, política que se consolidó cuando Casimiro III, sin hijo varón, designó heredero a su sobrino Luis. Spycimir murió en 1352, '
        r'y su esposa Stanisława murió ese mismo año; no se conocen las circunstancias de ninguna de las dos muertes. Su hijo Rafał murió en 1373, y su nieto Jan de Tarnów, nacido hacia 1349, '
        r'llegó a ser voivoda de Sandomierz.'
    ),
}

tect_txt, tect_enc = rd(f'{BK}/data/export_descr_character_traits.txt')
fect_txt, _ = rd(f'{FC}/data/export_descr_character_traits.txt')
traits_add = []
if 'House_Wurttemberg_5_von_Hohenzollern_t' not in tect_txt:
    mt = re.search(r'^Trait House_Wurttemberg_5_von_Hohenzollern_t\b.*?(?=\r?\nTrait\s|\r?\nTrigger\s|\Z)', fect_txt, re.M | re.S)
    if mt:
        _ht = mt.group(0).rstrip().replace('Effect Level  5', 'Effect Level  6')
        traits_add.append(_ht)
for bname in BIOGRAPHIES:
    if f'Trait {bname}' not in tect_txt:
        traits_add.append(
            f'Trait {bname}\r\n'
            f'    Characters family\r\n'
            f'    Level {bname}\r\n'
            f'        Description {bname}_desc\r\n'
            f'        EffectsDescription {bname}_effects_desc\r\n'
            f'        Threshold  1\r\n'
            f'        Effect Chivalry  1\r\n'
            f'        Effect Piety  1\r\n;------------------------------------------'
        )
if traits_add:
    m_ttrig = re.search(r'^Trigger\s', tect_txt, re.M)
    ins = '\r\n\r\n'.join(traits_add) + '\r\n\r\n'
    if m_ttrig:
        tect_txt = tect_txt[:m_ttrig.start()] + ins + tect_txt[m_ttrig.start():]
    else:
        tect_txt = tect_txt.rstrip() + '\r\n\r\n' + ins
    wr(f'{TS}/data/export_descr_character_traits.txt', tect_txt, tect_enc)

vnv_txt, vnv_enc = rd(f'{BK}/data/text/export_vnvs.txt')
vnv_add = []
for bname, btext in BIOGRAPHIES.items():
    if f'{{{bname}}}' not in vnv_txt:
        vnv_add.extend([
            f'{{{bname}}}Biografía',
            f'{{{bname}_desc}}{btext}',
            rf'{{{bname}_effects_desc}}---\n',
        ])
if vnv_add:
    vnv_txt = vnv_txt.rstrip() + '\r\n' + '\r\n'.join(vnv_add) + '\r\n'
    wr(f'{TS}/data/text/export_vnvs.txt', vnv_txt, vnv_enc)
    if os.path.exists(f'{TS}/data/text/export_vnvs.txt.strings.bin'):
        os.remove(f'{TS}/data/text/export_vnvs.txt.strings.bin')
    if os.path.exists(f'{TS}/data/text/export_VnVs.txt.strings.bin'):
        os.remove(f'{TS}/data/text/export_VnVs.txt.strings.bin')

# 4) titlesList.lua
tl_txt, tl_enc = rd(f'{BK}/eopData/eopScripts/titlesList.lua')
ftl_txt, _ = rd(f'{FC}/eopData/eopScripts/titlesList.lua')
tl_add = []
for sname in NEW_TITLE_SETTLEMENTS:
    if f'["{sname}"]' not in tl_txt:
        m = re.search(rf'^\s*\["{sname}"\]\s*=.*$', ftl_txt, re.M)
        if m:
            line = m.group(0).rstrip('\r')
            if sname == 'Nurnberg':
                line = line.replace('"catholic","hussite",', '')
            tl_add.append(line)
if tl_add is not None:
    tl_add.append('\t["Frankfurt"] = {Title:new{anc = "reichsschultheiss_of_frankfurt",reqs = {excludereligion = {"islam","heretic"}}} },')
if tl_add:
    tl_txt = re.sub(r'(\n\s*\["Brunn"\]\s*=)', '\r\n' + '\r\n'.join(tl_add) + r'\1', tl_txt, count=1)
    wr(f'{TS}/eopData/eopScripts/titlesList.lua', tl_txt, tl_enc)
print('EOP titles added:', len(tl_add), 'ancillaries:', len(eda_add))

# 5) EOP dictionary (ancmap2.lua): read/write UTF-8 so Spanish accents render properly!
#    Add Duke of Wurttemberg, Duke of Swabia, and Prince Elector Palatine BEFORE King of the Romans & Emperor
am_txt = open(f'{BK}/eopData/eopScripts/ancmap2.lua', 'r', encoding='utf-8').read()
am_add = """
    Title:new{
        anc = "duke_of_wurttemberg",
        regions = {12,13},
        reqs = {religion = {"catholic", "hussite"}},
        reqsdesc = "Requiere controlar Stuttgart y Urach."
    },

    Title:new{
        anc = "crown_duke_of_swabia",
        regions = {12,13,34,0,29,40,48,28},
        reqs = {religion = {"catholic", "hussite"}},
        reqsdesc = "Requiere ser Duque de Wurtemberg y controlar Augsburgo, Zúrich, Coira y Friburgo."
    },

    Title:new{
        anc = "prince_elector_palatine",
        regions = {0},
        reqs = {religion = {"catholic", "hussite"}},
        reqsdesc = "Requiere ser Conde palatino del Rin y controlar Heidelberg con el líder de facción."
    },

"""
if 'prince_elector_palatine' not in am_txt:
    am_txt = am_txt.replace(
        '    Title:new{\n        anc = "crown_king_of_the_romans",',
        am_add.lstrip('\n') + '    Title:new{\n        anc = "crown_king_of_the_romans",', 1
    )
    open(f'{TS}/eopData/eopScripts/ancmap2.lua', 'w', encoding='utf-8', newline='\n').write(am_txt)

# 6a) Palatine lion (top-left), Frankfurt eagle (top-right), Nuremberg burgrave (bottom-left), Zollern quarters (bottom-right) in symbols27.tga
_lion_src = 'C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797703225724_82714c79.png'
_frank_src = 'C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797803944946_363a9651.png'
_nurn_src = 'C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797816108966_34d18b60.png'
_zoll_src = 'C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797819064188_6fafcfcf.png'
_sheet = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
for _src_p, _qx, _qy in ((_lion_src, 0, 0), (_frank_src, 64, 0), (_nurn_src, 0, 64), (_zoll_src, 64, 64)):
    if os.path.exists(_src_p):
        _sym = Image.open(_src_p).convert('RGBA')
        _sym.thumbnail((64, 64), Image.LANCZOS)
        _sheet.paste(_sym, (_qx + (64 - _sym.width) // 2, _qy + (64 - _sym.height) // 2), _sym)
_sheet.save(f'{TS}/data/banners/symbols27.tga')

# 6) Rebel Banners (Banners.lua): Lithuania + Polish/Silesian/Nuremberg/Palatinate/Frankfurt
bn_txt, bn_enc = rd(f'{BK}/eopData/eopScripts/Rebel_Factions/Banners.lua')
NEW_BANNERS = """
--Duchy_of_Lithuania_Rebels
M2TWEOP.addBanner("Duchy_of_Lithuania_Rebels_Banner", "mods/" .. M2TWEOP.getModFolderName() .. "/data/banners/symbols23.tga", 0.5, 0, 1, 0.5);
rebelFac = M2TWEOP.getRebelFaction("Duchy_of_Lithuania_Rebels");
rebelFac:setBannerSymbol("Duchy_of_Lithuania_Rebels_Banner");
rebelFac.bannerRed = 197;
rebelFac.bannerGreen = 93;
rebelFac.bannerBlue = 46;
rebelFac.bannerSet = true;

--Polish_Rebels
rebelFac = M2TWEOP.getRebelFaction("Polish_Rebels");
rebelFac.bannerRed = 185;
rebelFac.bannerGreen = 35;
rebelFac.bannerBlue = 35;
rebelFac.bannerSet = true;

--Duchy_of_Silesia_Rebels
rebelFac = M2TWEOP.getRebelFaction("Duchy_of_Silesia_Rebels");
rebelFac.bannerRed = 210;
rebelFac.bannerGreen = 175;
rebelFac.bannerBlue = 50;
rebelFac.bannerSet = true;

--Burgraviate_of_Nuremberg_Rebels
M2TWEOP.addBanner("Burgraviate_of_Nuremberg_Rebels_Banner", "mods/" .. M2TWEOP.getModFolderName() .. "/data/banners/symbols27.tga", 0, 0.5, 0.5, 1);
rebelFac = M2TWEOP.getRebelFaction("Burgraviate_of_Nuremberg_Rebels");
rebelFac:setBannerSymbol("Burgraviate_of_Nuremberg_Rebels_Banner");
rebelFac.bannerRed = 40;
rebelFac.bannerGreen = 40;
rebelFac.bannerBlue = 40;
rebelFac.bannerSet = true;

--Electorate_of_the_Palatinate_Rebels
M2TWEOP.addBanner("Electorate_of_the_Palatinate_Rebels_Banner", "mods/" .. M2TWEOP.getModFolderName() .. "/data/banners/symbols27.tga", 0, 0, 0.5, 0.5);
rebelFac = M2TWEOP.getRebelFaction("Electorate_of_the_Palatinate_Rebels");
rebelFac:setBannerSymbol("Electorate_of_the_Palatinate_Rebels_Banner");
rebelFac.bannerRed = 30;
rebelFac.bannerGreen = 30;
rebelFac.bannerBlue = 30;
rebelFac.bannerSet = true;

--Free_Imperial_City_of_Frankfurt_Rebels
M2TWEOP.addBanner("Free_Imperial_City_of_Frankfurt_Rebels_Banner", "mods/" .. M2TWEOP.getModFolderName() .. "/data/banners/symbols27.tga", 0.5, 0, 1, 0.5);
rebelFac = M2TWEOP.getRebelFaction("Free_Imperial_City_of_Frankfurt_Rebels");
rebelFac:setBannerSymbol("Free_Imperial_City_of_Frankfurt_Rebels_Banner");
rebelFac.bannerRed = 175;
rebelFac.bannerGreen = 30;
rebelFac.bannerBlue = 30;
rebelFac.bannerSet = true;

--County_of_Zollern_Rebels
M2TWEOP.addBanner("County_of_Zollern_Rebels_Banner", "mods/" .. M2TWEOP.getModFolderName() .. "/data/banners/symbols27.tga", 0.5, 0.5, 1, 1);
rebelFac = M2TWEOP.getRebelFaction("County_of_Zollern_Rebels");
rebelFac:setBannerSymbol("County_of_Zollern_Rebels_Banner");
rebelFac.bannerRed = 30;
rebelFac.bannerGreen = 30;
rebelFac.bannerBlue = 30;
rebelFac.bannerSet = true;
"""
if 'Duchy_of_Lithuania_Rebels' not in bn_txt:
    bn_txt = bn_txt.replace('\nend\n', '\n' + NEW_BANNERS + '\nend\n', 1)
    if 'Duchy_of_Lithuania_Rebels' not in bn_txt:
        bn_txt = bn_txt.rstrip() + '\n' + NEW_BANNERS
    wr(f'{TS}/eopData/eopScripts/Rebel_Factions/Banners.lua', bn_txt, bn_enc)

# 7) Fix rebel settlement names in data/text/expanded.txt
exp_txt, exp_enc = rd(f'{BK}/data/text/expanded.txt')
exp_txt = exp_txt.replace('{EMT_SLAVE_CITY}Ciudad\r', '{EMT_SLAVE_CITY}Ciudad independiente\r')
exp_txt = exp_txt.replace('{EMT_SLAVE_CITY}Ciudad\n', '{EMT_SLAVE_CITY}Ciudad independiente\n')
exp_txt = exp_txt.replace('{EMT_SLAVE_CASTLE}Castillo\r', '{EMT_SLAVE_CASTLE}Castillo independiente\r')
exp_txt = exp_txt.replace('{EMT_SLAVE_CASTLE}Castillo\n', '{EMT_SLAVE_CASTLE}Castillo independiente\n')
exp_txt = exp_txt.replace('{EMT_SLAVE_STONE_KEEP}Castillo pequeño\r', '{EMT_SLAVE_STONE_KEEP}Castillo pequeño independiente\r')
exp_txt = exp_txt.replace('{EMT_SLAVE_STONE_KEEP}Castillo pequeño\n', '{EMT_SLAVE_STONE_KEEP}Castillo pequeño independiente\n')
wr(f'{TS}/data/text/expanded.txt', exp_txt, exp_enc)
if os.path.exists(f'{TS}/data/text/expanded.txt.strings.bin'):
    os.remove(f'{TS}/data/text/expanded.txt.strings.bin')

# ---------------- Buildable Universities: Charles (Prague) & Jagiellonian (Krakow) ----------------
tedb_txt, tedb_enc = rd(f'{BK}/data/export_descr_buildings.txt')
fedb_txt, _ = rd(f'{FC}/data/export_descr_buildings.txt')
tedb_txt = tedb_txt.replace(
    'levels school university great_university university_of_constantinople',
    'levels school university great_university university_of_constantinople charles_university jagiellonian_university', 1
)
tedb_txt = re.sub(
    r'(university_of_constantinople)(\s*\}\s*\}\s*great_university)',
    r'\1\n\t\tcharles_university\n\t\tjagiellonian_university\2', tedb_txt, count=1
)
univ_blocks = """    charles_university city requires factions { all, } and hidden_resource prague
    {
      capability
      {
        happiness_bonus bonus 3
        trade_base_income_bonus bonus 1
        population_growth_bonus bonus 2
      }
      material stone
      construction  8
      cost  7200
      settlement_min huge_city
      upgrades
      {
      }
    }
    jagiellonian_university city requires factions { all, } and hidden_resource krakow
    {
      capability
      {
        happiness_bonus bonus 3
        trade_base_income_bonus bonus 1
        population_growth_bonus bonus 2
      }
      material stone
      construction  8
      cost  7200
      settlement_min huge_city
      upgrades
      {
      }
    }
"""
tedb_txt = re.sub(
    r'(building education_university.*?)(  \}\s+plugins\s+\{\s+\}\s+\})',
    lambda m: m.group(1) + univ_blocks + m.group(2), tedb_txt, count=1, flags=re.S
)
wr(f'{TS}/data/export_descr_buildings.txt', tedb_txt, tedb_enc)

# Enums & text & UI icons for Charles and Jagiellonian universities
tebe_txt, tebe_enc = rd(f'{BK}/data/export_descr_buildings_enums.txt')
for ukey in ('charles_university', 'charles_university_desc', 'charles_university_desc_short',
             'jagiellonian_university', 'jagiellonian_university_desc', 'jagiellonian_university_desc_short'):
    if ukey not in tebe_txt:
        tebe_txt = tebe_txt.rstrip() + f'\r\n{ukey}'
wr(f'{TS}/data/export_descr_buildings_enums.txt', tebe_txt + '\r\n', tebe_enc)

teb_txt, teb_enc = rd(f'{BK}/data/text/export_buildings.txt')
feb_txt, _ = rd(f'{FC}/data/text/export_buildings.txt')
SPANISH_BLD = {
    'charles_university': 'Universidad Carolina de Praga',
    'charles_university_desc': 'Fundada en Praga en 1348 por Carlos de Luxemburgo, primer estudio general de Europa Central al norte de los Alpes.',
    'charles_university_desc_short': 'Universidad prestigiosa que aumenta el orden público, el comercio y el crecimiento demográfico.',
    'jagiellonian_university': 'Universidad Jaguelónica de Cracovia',
    'jagiellonian_university_desc': 'Erigida en Cracovia en 1364 bajo patrocinio real, centro del saber en Polonia y Europa Centro-Oriental.',
    'jagiellonian_university_desc_short': 'Universidad prestigiosa que aumenta el orden público, el comercio y el crecimiento demográfico.',
}
eb_add = []
for ukey, val in SPANISH_BLD.items():
    teb_txt = re.sub(rf'^(\{{{re.escape(ukey)}\}}).*$', lambda m: m.group(1) + val, teb_txt, flags=re.M)
    if f'{{{ukey}}}' not in teb_txt:
        eb_add.append(f'{{{ukey}}}{val}')
if eb_add:
    teb_txt = teb_txt.rstrip() + '\r\n' + '\r\n'.join(eb_add) + '\r\n'
wr(f'{TS}/data/text/export_buildings.txt', teb_txt, teb_enc)
if os.path.exists(f'{TS}/data/text/export_buildings.txt.strings.bin'):
    os.remove(f'{TS}/data/text/export_buildings.txt.strings.bin')

for fn in ('#northern_european_charles_university.tga', '#northern_european_charles_university_constructed.tga',
           '#northern_european_jagiellonian_university.tga', '#northern_european_jagiellonian_university_constructed.tga'):
    src_u = f'{FC}/data/ui/northern_european/buildings/{fn}'
    dst_u = f'{TS}/data/ui/northern_european/buildings/{fn}'
    if os.path.exists(src_u) and not os.path.exists(dst_u):
        shutil.copy2(src_u, dst_u)
# Construction icons for both universities (use great_university construction icon if missing)
for cname in ('#northern_european_charles_university.tga', '#northern_european_jagiellonian_university.tga'):
    dst_c = f'{TS}/data/ui/northern_european/buildings/construction/{cname}'
    src_c = f'{FC}/data/ui/northern_european/buildings/construction/#northern_european_great_university.tga'
    if os.path.exists(src_c) and not os.path.exists(dst_c):
        os.makedirs(os.path.dirname(dst_c), exist_ok=True)
        shutil.copy2(src_c, dst_c)

# ---------------- Ensure slave unit UI cards/info exist for all new garrison units ----------------
_src_dirs = ('merc', 'bavaria', 'austria', 'bohemia', 'hungary', 'moldova', 'kiev', 'tatars', 'switzerland', 'poland')
_all_slave_units = {u.replace(' ', '_') for ul in GARRISONS.values() for u in ul} | {
    'German_Knights', 'Austrian_Bodyguard', 'Bohemian_Bodyguard', 'Baronial_Banderium_Bodyguards', 'Boieri_Bodyguards', 'Kul_Horse_Archers_Bodyguards',
}
for _u in sorted(_all_slave_units):
    for _kind, _pat in (('unit_info', f'{_u}_info.tga'), ('units', f'#{_u}.tga')):
        _dst = f'{TS}/data/ui/{_kind}/slave/{_pat}'
        if not os.path.exists(_dst):
            for _sd in _src_dirs:
                _src = f'{TS}/data/ui/{_kind}/{_sd}/{_pat}'
                if os.path.exists(_src):
                    shutil.copy2(_src, _dst)
                    break

# ---------------- Reduce Burg Crossbowmen range (160 -> 120) so militia doesn't outrange ----------------
_edu_txt, _edu_enc = rd(f'{TS}/data/export_descr_unit.txt')
_edu_new = re.sub(
    r'(^type\s+Burg Crossbowmen\b.*?^stat_pri\s+9,\s*1,\s*average_light_crossbow_bolt,\s*)160\b',
    r'\g<1>120', _edu_txt, count=1, flags=re.M | re.S,
)
if _edu_new != _edu_txt:
    wr(f'{TS}/data/export_descr_unit.txt', _edu_new, _edu_enc)

# ---------------- Build 1345 Tsardoms-style Hohenzollern strat model (hun_general_2_general.cas + quartered surcoat) ----------------
_wurt_dds = f'{TS}/data/models_strat/Agents/austria/textures/aus_general_3_noble_6_von_Wurttemberg.tga.dds'
_hoh_tex_dst = f'{TS}/data/models_strat/agents/wurttemberg/textures/wur_general_3_noble_5_Hohenzolern_ts.tga'
if os.path.exists(_wurt_dds):
    os.makedirs(os.path.dirname(_hoh_tex_dst), exist_ok=True)
    _arr = np.asarray(Image.open(_wurt_dds).convert('RGBA')).copy()
    _sub = _arr[295:445, 0:205, :3].astype(float)
    _r, _g, _b = _sub[:, :, 0], _sub[:, :, 1], _sub[:, :, 2]
    _yy, _xx = np.mgrid[295:445, 0:205]
    _is_yellow = (_r > _b + 25) & (_g > _b + 15)
    _antler_box = (_xx >= 24) & (_xx <= 80) & (_yy >= 322) & (_yy <= 368) & (_r < 95) & (_g < 95) & (_b < 80)
    _mask = _is_yellow | _antler_box
    _shade = np.clip((0.299 * _r + 0.587 * _g + 0.114 * _b) / 255.0 / 0.45, 0.35, 1.25)
    for _yi in range(_antler_box.shape[0]):
        for _xi in range(_antler_box.shape[1]):
            if _antler_box[_yi, _xi] and _xi + 98 < 205:
                _shade[_yi, _xi] = _shade[_yi, _xi + 98]
    _q_right = np.where(_xx < 98, _xx >= 50, _xx >= 148)
    _is_black = _q_right ^ (_yy >= 373)
    _wval = np.clip(_shade * 225.0, 40, 245)
    _bval = np.clip(_shade * 38.0, 10, 85)
    for _c in range(3):
        _sub[:, :, _c] = np.where(_mask, np.where(_is_black, _bval, _wval), _sub[:, :, _c])
    _arr[295:445, 0:205, :3] = _sub.astype(np.uint8)
    Image.fromarray(_arr, 'RGBA').save(_hoh_tex_dst)

_dc_txt, _dc_enc = rd(f'{TS}/data/descr_character.txt')
# Set slot 6 (index 9 in named character strat_model list) to wur_general_3_noble_5_Hohenzolern
# for German and nearby factions where slot 6 isn't occupied by a unique hero (Bohemia=jan_zizka, Hungary=Hunyadi)
def _set_hohenzollern_slot(dc_text, fac, pad_model=None):
    m_nc = re.search(r'^type\s+named character\b.*?(?=^type\s|\Z)', dc_text, re.M | re.S)
    if not m_nc:
        return dc_text
    nc = m_nc.group(0)
    mf = re.search(rf'^faction\s+{fac}\b.*?(?=^faction\s|\Z)', nc, re.M | re.S)
    if not mf:
        return dc_text
    fblk = mf.group(0)
    if 'wur_general_3_noble_5_Hohenzolern' in fblk:
        return dc_text
    matches = list(re.finditer(r'^strat_model\t+([^\r\n]+)', fblk, re.M))
    if len(matches) >= 10:
        m9 = matches[9]
        fblk2 = fblk[:m9.start(1)] + 'wur_general_3_noble_5_Hohenzolern' + fblk[m9.end(1):]
    elif matches:
        last = matches[-1]
        pads = ''.join(f'\r\nstrat_model\t\t{pad_model or last.group(1).strip()}' for _ in range(9 - len(matches)))
        fblk2 = fblk[:last.end()] + pads + '\r\nstrat_model\t\twur_general_3_noble_5_Hohenzolern' + fblk[last.end():]
    else:
        return dc_text
    nc2 = nc[:mf.start()] + fblk2 + nc[mf.end():]
    return dc_text[:m_nc.start()] + nc2 + dc_text[m_nc.end():]

for _fac, _pad in (
    ('bavaria', None), ('austria', 'hun_general'), ('switzerland', 'swiss_general'),
    ('croatia', 'hun_general'), ('milan', 'ita_general'), ('venice', 'ita_general'),
    ('genoa', 'ita_general'), ('florence', 'ita_general'),
):
    _dc_txt = _set_hohenzollern_slot(_dc_txt, _fac, _pad)
wr(f'{TS}/data/descr_character.txt', _dc_txt, _dc_enc)

_dms_txt, _dms_enc = rd(f'{TS}/data/descr_model_strat.txt')
_hoh_tex_rel = 'models_strat/agents/wurttemberg/textures/wur_general_3_noble_5_Hohenzolern_ts.tga'
_hoh_blk = (
    'type\t\t\t\twur_general_3_noble_5_Hohenzolern\r\n'
    'skeleton\t\t\tstrat_named_with_army\r\n'
    'scale\t\t\t\t0.7\r\n'
    'indiv_range\t\t\t40\r\n'
    + ''.join(
        f'texture\t\t\t\t{_tf}, {_hoh_tex_rel}\r\n'
        for _tf in ('austria', 'bavaria', 'bohemia', 'switzerland', 'hungary', 'croatia', 'milan', 'venice', 'genoa', 'florence', 'papal_states', 'slave')
    )
    + 'model_flexi_m\t\t\tmodels_strat/Agents/hungary/hun_general_2_general.cas, max\r\n'
    'shadow_model_flexi\t\tmodels_strat/shadow_sword.CAS, max\r\n\r\n;;;;;\r\n\r\n'
)
if 'type\t\t\t\twur_general_3_noble_5_Hohenzolern' in _dms_txt:
    _dms_txt = re.sub(
        r'type\t+wur_general_3_noble_5_Hohenzolern\r?\n.*?;;;;;\r?\n\r?\n',
        _hoh_blk, _dms_txt, count=1, flags=re.S,
    )
else:
    _dms_txt = _dms_txt.replace(
        'type\t\t\t\taus_general_3_noble_6_von_Wurttemberg',
        _hoh_blk + 'type\t\t\t\taus_general_3_noble_6_von_Wurttemberg',
        1,
    )
wr(f'{TS}/data/descr_model_strat.txt', _dms_txt, _dms_enc)

# ---------------- Custom portrait for Johann II von Hohenzollern (69x96, dark brown bg) ----------------
_j2_src = 'C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797850464852_ff84c1d4.jpg'
_j2_dir = f'{TS}/data/ui/custom_portraits/Johann_II_Hohenzollern'
if os.path.exists(_j2_src):
    os.makedirs(_j2_dir, exist_ok=True)
    _jim = Image.open(_j2_src).convert('RGBA')
    _ja = np.asarray(_jim).copy()
    _jh, _jw = _ja.shape[:2]
    # Flood-fill light paper background from top corners & edges
    _jvis = np.zeros((_jh, _jw), dtype=bool)
    _jst = [(0, 0), (0, _jw - 1), (_jh // 2, 0), (_jh // 2, _jw - 1)]
    while _jst:
        _yy, _xx = _jst.pop()
        if _yy < 0 or _yy >= _jh or _xx < 0 or _xx >= _jw or _jvis[_yy, _xx]:
            continue
        _px = _ja[_yy, _xx, :3]
        if int(_px.min()) >= 175 and int(_px.max()) - int(_px.min()) <= 35:
            _jvis[_yy, _xx] = True
            _ja[_yy, _xx, 3] = 0
            _jst.extend(((_yy - 1, _xx), (_yy + 1, _xx), (_yy, _xx - 1), (_yy, _xx + 1)))
    # Crop closer to head+shoulders (~70% height, trim side margins) and fill 69x96 height
    _bust = Image.fromarray(_ja[:int(_jh * 0.70), int(_jw * 0.08):int(_jw * 0.92)], 'RGBA')
    _scale = 92.0 / _bust.height
    _bust = _bust.resize((int(_bust.width * _scale), 92), Image.LANCZOS)
    # Dark brown vignette background (69x96)
    _gy, _gx = np.mgrid[0:96, 0:69]
    _dist = np.sqrt(((_gx - 34) / 36.0) ** 2 + ((_gy - 42) / 50.0) ** 2)
    _vig = np.clip(1.0 - 0.45 * _dist, 0.45, 1.0)
    _bg = np.zeros((96, 69, 4), dtype=np.uint8)
    _bg[:, :, 0] = np.clip(58 * _vig, 0, 255).astype(np.uint8)
    _bg[:, :, 1] = np.clip(42 * _vig, 0, 255).astype(np.uint8)
    _bg[:, :, 2] = np.clip(30 * _vig, 0, 255).astype(np.uint8)
    _bg[:, :, 3] = 255
    _p_im = Image.fromarray(_bg, 'RGBA')
    _p_im.paste(_bust, ((69 - _bust.width) // 2, 4), _bust)
    _p_im.save(f'{_j2_dir}/portrait_young.tga')
    _p_im.save(f'{_j2_dir}/portrait_old.tga')
    _dead = _p_im.convert('LA').convert('RGBA')
    _darr = np.asarray(_dead).copy()
    _darr[:, :, :3] = (_darr[:, :, :3].astype(float) * 0.65).astype(np.uint8)
    Image.fromarray(_darr, 'RGBA').save(f'{_j2_dir}/portrait_dead.tga')

# ---------------- Custom portrait for Rudolf II Wittelsbach (69x96, dark brown bg) ----------------
_r2_src = 'C:/Users/nachi/.gemini/antigravity/brain/bdea6861-2738-4cdd-9073-268ec3819cf8/.user_uploaded/media_1797854424083_c8904d4c.jpg'
_r2_dir = f'{TS}/data/ui/custom_portraits/Rudolf_II_Wittelsbach'
if os.path.exists(_r2_src):
    os.makedirs(_r2_dir, exist_ok=True)
    _rim = Image.open(_r2_src).convert('RGBA')
    _ra = np.asarray(_rim).copy()
    _rh, _rw = _ra.shape[:2]
    # Skip thin white scan border and flood-fill studio gray background
    _rvis = np.zeros((_rh, _rw), dtype=bool)
    _rst = [(20, 20), (20, _rw - 20), (_rh // 5, 20), (_rh // 5, _rw - 20)]
    while _rst:
        _yy, _xx = _rst.pop()
        if _yy < 0 or _yy >= _rh or _xx < 0 or _xx >= _rw or _rvis[_yy, _xx]:
            continue
        _px = _ra[_yy, _xx, :3]
        if int(_px.max()) <= 150 and int(_px.max()) - int(_px.min()) <= 25:
            _rvis[_yy, _xx] = True
            _ra[_yy, _xx, 3] = 0
            _rst.extend(((_yy - 1, _xx), (_yy + 1, _xx), (_yy, _xx - 1), (_yy, _xx + 1)))
    _rbust = Image.fromarray(_ra[16:int(_rh * 0.38), int(_rw * 0.08):int(_rw * 0.92)], 'RGBA')
    _rscale = 92.0 / _rbust.height
    _rbust = _rbust.resize((int(_rbust.width * _rscale), 92), Image.LANCZOS)
    _gy, _gx = np.mgrid[0:96, 0:69]
    _dist = np.sqrt(((_gx - 34) / 36.0) ** 2 + ((_gy - 42) / 50.0) ** 2)
    _vig = np.clip(1.0 - 0.45 * _dist, 0.45, 1.0)
    _bg = np.zeros((96, 69, 4), dtype=np.uint8)
    _bg[:, :, 0] = np.clip(58 * _vig, 0, 255).astype(np.uint8)
    _bg[:, :, 1] = np.clip(42 * _vig, 0, 255).astype(np.uint8)
    _bg[:, :, 2] = np.clip(30 * _vig, 0, 255).astype(np.uint8)
    _bg[:, :, 3] = 255
    _rp_im = Image.fromarray(_bg, 'RGBA')
    _rp_im.paste(_rbust, ((69 - _rbust.width) // 2, 4), _rbust)
    _rp_im.save(f'{_r2_dir}/portrait_young.tga')
    _rp_im.save(f'{_r2_dir}/portrait_old.tga')
    _rdead = _rp_im.convert('LA').convert('RGBA')
    _rdarr = np.asarray(_rdead).copy()
    _rdarr[:, :, :3] = (_rdarr[:, :, :3].astype(float) * 0.65).astype(np.uint8)
    Image.fromarray(_rdarr, 'RGBA').save(f'{_r2_dir}/portrait_dead.tga')
