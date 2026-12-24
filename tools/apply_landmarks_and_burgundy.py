"""Apply historical landmarks (Prague, Krakow, Kyiv, Cilli) and port
MARY_OF_BURGUNDY_RISING / BURGUNDIAN_UNITS 1 event from FoC 2.0 (idempotent).
"""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
BK = f'{TS}/_backup_pre_landmarks_burgundy'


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
    if enc == 'u16':
        data = b'\xff\xfe' + text.encode('utf-16-le')
    elif enc == 'u8bom':
        data = b'\xef\xbb\xbf' + text.encode('utf-8')
    else:
        data = text.encode('latin-1')
    open(path, 'wb').write(data)


def add_landmarks():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    eol = '\r\n' if '\r\n' in txt else '\n'

    targets = {
        'Prague_Region': ('hinterland_landmarks_royal_palace', 'royal_palace'),
        'Krakow_Region': ('hinterland_landmarks_royal_palace', 'royal_palace'),
        'Kyiv_Region': ('hinterland_landmarks_royal_palace', 'royal_palace'),
        'Cilli_Region': ('hinterland_landmarks_royal_palace', 'fortified_castle'),
    }
    added = []
    for reg, (btype, blevel) in targets.items():
        pat = re.compile(rf'(region\s+{re.escape(reg)}\b.*?)(?=\r?\n\}})', re.S)
        m = pat.search(txt)
        if not m:
            print(f'WARN: settlement for {reg} not found in descr_strat.txt')
            continue
        block = m.group(1)
        if btype in block:
            continue
        insert = (
            f'{eol}\tbuilding{eol}'
            f'\t{{{eol}'
            f'\t\ttype {btype} {blevel}{eol}'
            f'\t}}'
        )
        pos = m.end(1)
        txt = txt[:pos] + insert + txt[pos:]
        added.append(f'{reg}:{blevel}')
    wr(f'{TS}/{rel}', txt, enc)
    print(f'descr_strat.txt landmarks added ({len(added)}): {added}')


def add_burgundy_event():
    # 1) campaign_script.txt monitor at turn 140 (~1477)
    rel_cs = 'data/world/maps/campaign/imperial_campaign/campaign_script.txt'
    bk_cs = backup_once(rel_cs)
    cs, cs_enc = rd(bk_cs)
    eol = '\r\n' if '\r\n' in cs else '\n'
    if 'MARY_OF_BURGUNDY_RISING' not in cs:
        monitor = (
            f'; --- Ported from FoC 2.0: Burgundian Inheritance (Charles the Bold, ~1477) ---{eol}'
            f'monitor_event FactionTurnStart FactionType austria{eol}'
            f'\tand I_TurnNumber = 140{eol}'
            f'\tset_event_counter BURGUNDIAN_UNITS 1{eol}'
            f'\thistoric_event MARY_OF_BURGUNDY_RISING factions {{ austria, }}{eol}'
            f'\tterminate_monitor{eol}'
            f'end_monitor{eol}{eol}'
        )
        anchor = 'wait_monitors'
        idx = cs.rfind(anchor)
        if idx != -1:
            cs = cs[:idx] + monitor + cs[idx:]
        else:
            cs = cs.rstrip() + eol + eol + monitor
        wr(f'{TS}/{rel_cs}', cs, cs_enc)
        print('campaign_script.txt: added MARY_OF_BURGUNDY_RISING + BURGUNDIAN_UNITS 1 monitor (turn 140)')
    else:
        print('campaign_script.txt: MARY_OF_BURGUNDY_RISING already present')

    # 2) historic_events.txt (Spanish text)
    rel_he = 'data/text/historic_events.txt'
    bk_he = backup_once(rel_he)
    he, he_enc = rd(bk_he)
    eol_he = '\r\n' if '\r\n' in he else '\n'
    if '{MARY_OF_BURGUNDY_RISING_TITLE}' not in he:
        entry = (
            f'{eol_he}'
            f'{{MARY_OF_BURGUNDY_RISING_TITLE}}Herencia de Borgoña{eol_he}'
            f'{{MARY_OF_BURGUNDY_RISING_BODY}}Mi señor, tras la muerte del duque Carlos el Temerario en la guerra de Borgoña, su hija María de Borgoña ha elegido a la Casa de Habsburgo como aliada y esposa de Maximiliano. Los veteranos de la guardia borgoñona —incluidos los arqueros de la guardia ducal y la Welsche Garde— pasan ahora al servicio de Austria.\\n{eol_he}'
        )
        he = he.rstrip() + entry
        wr(f'{TS}/{rel_he}', he, he_enc)
        for sb in (f'{TS}/data/text/historic_events.txt.strings.bin',):
            if os.path.exists(sb):
                os.remove(sb)
        print('historic_events.txt: added Spanish MARY_OF_BURGUNDY_RISING strings')
    else:
        print('historic_events.txt: MARY_OF_BURGUNDY_RISING already present')


if __name__ == '__main__':
    add_landmarks()
    add_burgundy_event()
