"""Add playable faction `poland` (Reino de Polonia) as faction #32 to test M2EX >31 factions.

Uses FoC 2.0 Poland assets where compatible, reuses Bohemia logo_index temporarily
(to avoid touching binary UI .sd files on the first >31 test), and leaves placeholder
campaign description and turn-0 welcome event.

Backs up every modified file once into mods/Tsardoms-3.0/_backup_pre_poland/.
"""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
BK = f'{TS}/_backup_pre_poland'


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


def copy_assets():
    copied = 0
    exact = [
        'data/models_strat/symbols/symbol_poland.CAS',
        'data/models_strat/symbols/symbol_poland_rebels.CAS',
        'data/banners/textures/faction_banner_poland.texture',
        'data/banners/textures/faction_banner_poland_trans.texture',
        'data/banners/textures/royal_banner_poland.texture',
        'data/banners/textures/royal_banner_poland_trans.texture',
        'data/menu/symbols/fe_buttons_24/symbol24_poland.tga',
        'data/menu/symbols/fe_buttons_24/symbol24_poland_grey.tga',
        'data/menu/symbols/fe_buttons_24/symbol24_poland_roll.tga',
        'data/menu/symbols/fe_buttons_24/symbol24_poland_select.tga',
        'data/menu/symbols/fe_buttons_48/symbol48_poland.tga',
        'data/menu/symbols/fe_buttons_48/symbol48_poland_grey.tga',
        'data/menu/symbols/fe_buttons_48/symbol48_poland_roll.tga',
        'data/menu/symbols/fe_buttons_48/symbol48_poland_select.tga',
        'data/menu/symbols/fe_symbols_80/poland.tga',
        'data/menu/symbols/fe_faction_units/poland.tga',
        'data/ui/faction_symbols/poland.tga',
        'data/ui/captain banners/captain_card_poland.tga',
        'data/ui/captain banners/captain_card_poland_rebel.tga',
        'data/ui/captain banners/captain_portrait_poland.tga',
        'data/ui/captain banners/captain_portrait_poland_rebel.tga',
    ]
    for rel in exact:
        src = f'{FC}/{rel}'
        dst = f'{TS}/{rel}'
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
        else:
            print('WARN missing FoC asset:', rel)
    print(f'Assets copied from FoC 2.0: {copied}')


def update_descr_sm_factions():
    rel = 'data/descr_sm_factions.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    eol = '\r\n' if '\r\n' in txt else '\n'
    if re.search(r'^faction\s+poland\b', txt, re.M):
        print('descr_sm_factions.txt: poland already present')
        return
    block = (
        f'faction\t\t\t\t\t\tpoland{eol}'
        f'culture\t\t\t\t\t\tnorthern_european{eol}'
        f'religion\t\t\t\t\tcatholic{eol}'
        f'symbol\t\t\t\t\t\tmodels_strat/symbols/symbol_poland.CAS{eol}'
        f'rebel_symbol\t\t\t\tmodels_strat/symbols/symbol_poland_rebels.CAS{eol}'
        f'primary_colour\t\t\t\tred 153, green 153, blue 153{eol}'
        f'secondary_colour\t\t\tred 215, green 0, blue 0{eol}'
        f'loading_logo\t\t\t\tloading_screen/symbols/symbol128_poland.tga{eol}'
        f'standard_index\t\t\t\t15{eol}'
        f'logo_index\t\t\t\t\tFACTION_LOGO_BOHEMIA{eol}'
        f'small_logo_index\t\t\tSMALL_FACTION_LOGO_BOHEMIA{eol}'
        f'triumph_value\t\t\t\t5{eol}'
        f'custom_battle_availability\tyes{eol}'
        f'can_sap\t\t\t\t\t\tno{eol}'
        f'prefers_naval_invasions\t\tno{eol}'
        f'can_have_princess\t\t\tyes{eol}'
        f'has_family_tree\t\t\t\tyes{eol}'
        f'{eol};;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;{eol}{eol}'
    )
    m = re.search(r'^faction\s+slave\b', txt, re.M)
    assert m, 'faction slave not found'
    txt = txt[:m.start()] + block + txt[m.start():]
    wr(f'{TS}/{rel}', txt, enc)
    print('descr_sm_factions.txt: added poland (#32, standard_index=15)')


def update_descr_names():
    rel = 'data/descr_names.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    if re.search(r'^faction:\s*poland\b', txt, re.M):
        return
    fc_txt, _ = rd(f'{FC}/{rel}')
    m = re.search(r'(^faction:\s*poland\b.*?)(?=^faction:|\Z)', fc_txt, re.M | re.S)
    assert m, 'faction: poland not found in FoC descr_names.txt'
    eol = '\r\n' if '\r\n' in txt else '\n'
    txt = txt.rstrip() + eol + eol + m.group(1).strip() + eol
    wr(f'{TS}/{rel}', txt, enc)
    print('descr_names.txt: appended FoC poland names')


def update_descr_character():
    rel = 'data/descr_character.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    eol = '\r\n' if '\r\n' in txt else '\n'
    if re.search(r'^\s*faction\s+poland\b', txt, re.M):
        return
    lines = txt.splitlines(keepends=True)
    out = []
    i = 0
    cloned = 0
    while i < len(lines):
        out.append(lines[i])
        if re.match(r'^\s*faction\s+bohemia\s*$', lines[i]):
            block = [lines[i].replace('bohemia', 'poland')]
            j = i + 1
            while j < len(lines) and not re.match(r'^\s*(?:faction\s+|type\s+|;;)', lines[j]):
                block.append(lines[j])
                j += 1
            while j > i + 1 and not lines[j - 1].strip():
                j -= 1
            out.extend(lines[i + 1:j])
            out.append(eol)
            out.extend(block)
            cloned += 1
            i = j
            continue
        i += 1
    wr(f'{TS}/{rel}', ''.join(out), enc)
    print(f'descr_character.txt: cloned {cloned} bohemia blocks -> poland')


def update_descr_model_strat():
    rel = 'data/descr_model_strat.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    eol = '\r\n' if '\r\n' in txt else '\n'
    lines = txt.splitlines(keepends=True)
    out = []
    added = 0
    for ln in lines:
        out.append(ln)
        if re.match(r'^texture\s+bohemia,', ln):
            new_ln = re.sub(r'^texture\s+bohemia,', 'texture\t\t\tpoland,', ln)
            out.append(new_ln)
            added += 1
    wr(f'{TS}/{rel}', ''.join(out), enc)
    print(f'descr_model_strat.txt: cloned {added} bohemia texture lines -> poland')


def update_accents():
    rel = 'data/descr_sounds_accents.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    if 'poland' not in txt:
        txt = txt.replace('bohemia', 'bohemia, poland', 1)
        wr(f'{TS}/{rel}', txt, enc)
        print('descr_sounds_accents.txt: added poland to East_European')


def update_edu():
    rel = 'data/export_descr_unit.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    give_poland = {
        'Bohemian Bodyguard', 'Peasants', 'Town Militia', 'Spearmen',
        'Burg Crossbowmen', 'Polish Horse Archers', 'Krakow Banner',
        'Luchniki Militia', 'Lesser Knights', 'Lithuanian Spearmen',
        'Lithuanian Crossbowmen', 'Lithuanian Archers', 'Rus Javelinmen',
        'Cheremis Arquebusiers',
    }
    def add_fac(m):
        block = m.group(0)
        uname = m.group(1).strip()
        if uname not in give_poland:
            return block
        lines = block.splitlines(keepends=True)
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

    txt = re.sub(r'^type\s+([^\r\n]+)\r?\n.*?(?=\r?\ntype\s|\Z)', add_fac, txt, flags=re.M | re.S)
    wr(f'{TS}/{rel}', txt, enc)
    print(f'export_descr_unit.txt: added poland to {len(give_poland)} units')


def update_edb():
    rel = 'data/export_descr_buildings.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    lines = txt.splitlines(keepends=True)
    uncommented = 0
    for i, ln in enumerate(lines):
        if '; waiting for poland' in ln and ln.lstrip().startswith(';'):
            indent = ln[:len(ln) - len(ln.lstrip())]
            body = ln.lstrip()[1:].lstrip()
            body = body.replace(' ; waiting for poland', '')
            lines[i] = indent + body
            uncommented += 1
    wr(f'{TS}/{rel}', ''.join(lines), enc)
    print(f'export_descr_buildings.txt: uncommented {uncommented} poland recruit_pool lines')


def update_win_conditions():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_win_conditions.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    eol = '\r\n' if '\r\n' in txt else '\n'
    if re.search(r'^poland\s*$', txt, re.M):
        return
    block = (
        f'{eol}{eol}poland{eol}'
        f'hold_regions Krakow_Region Pilzno_Region{eol}'
        f'take_regions 30{eol}'
        f'short_campaign hold_regions Krakow_Region Pilzno_Region{eol}'
        f'take_regions 12{eol}'
        f'outlive hungary{eol}'
    )
    txt = txt.rstrip() + block
    wr(f'{TS}/{rel}', txt, enc)
    print('descr_win_conditions.txt: added poland')


def update_texts():
    # expanded.txt
    rel_ex = 'data/text/expanded.txt'
    bk_ex = backup_once(rel_ex)
    ex, ex_enc = rd(bk_ex)
    eol = '\r\n' if '\r\n' in ex else '\n'
    if '{POLAND}' not in ex:
        add = [
            '{POLAND}Reino de Polonia',
            '{POLAND_UNIT}Gran Estandarte de Cracovia',
            '{POLAND_STRENGTH}Placeholder: caballería pesada y arqueros a caballo polacos.',
            '{POLAND_WEAKNESS}Placeholder: fronteras abiertas al este y al sur.',
            '{EMT_POLAND_FACTION_LEADER}Rey de Polonia',
            '{EMT_POLAND_FACTION_LEADER_TITLE}Rey',
            '{EMT_POLAND_FACTION_LEADER_NAME}Rey %S',
            '{EMT_POLAND_FORMER_FACTION_LEADER_TITLE}Rey',
            '{EMT_POLAND_FACTION_HEIR}Heredero de Polonia',
            '{EMT_POLAND_FACTION_HEIR_TITLE}Heredero',
            '{EMT_POLAND_FACTION_HEIR_NAME}Príncipe %S',
            '{EMT_POLAND_NAMED_CHARACTER}Noble polaco',
            '{EMT_POLAND_NAMED_GENERAL}General polaco',
            '{EMT_POLAND_GENERAL}Ejército polaco',
            '{EMT_POLAND_PRINCESS}Princesa polaca',
            '{EMT_POLAND_ADMIRAL}Flota polaca',
            '{EMT_POLAND_ASSASSIN}Asesino polaco',
            '{EMT_POLAND_DIPLOMAT}Diplomático polaco',
            '{EMT_POLAND_MERCHANT}Mercader polaco',
            '{EMT_POLAND_SPY}Espía polaco',
            '{EMT_POLAND_PRIEST}Sacerdote polaco',
            '{EMT_POLAND_CAPITAL}Capital real polaca',
            '{EMT_POLAND_VILLAGE}Aldea polaca',
            '{EMT_POLAND_TOWN}Pueblo polaco',
            '{EMT_POLAND_LARGE_TOWN}Pueblo grande polaco',
            '{EMT_POLAND_CITY}Ciudad polaca',
            '{EMT_POLAND_LARGE_CITY}Ciudad grande polaca',
            '{EMT_POLAND_HUGE_CITY}Metrópolis polaca',
            '{EMT_POLAND_WOODEN_CASTLE}Fuerte polaco',
            '{EMT_POLAND_STONE_KEEP}Castillo pequeño polaco',
            '{EMT_POLAND_CASTLE}Castillo polaco',
            '{EMT_POLAND_LARGE_CASTLE}Fortaleza polaca',
            '{EMT_POLAND_FORTRESS}Ciudadela polaca',
            '{EMT_POLAND_WATCHTOWER}Atalaya polaca',
            '{EMT_POLAND_FORT}Asentamiento menor polaco',
            '{EMT_POLAND_STAR_FORT}Fuerte estrellado polaco',
            '{EMT_POLAND_FISHING_VILLAGE}Aldea pesquera polaca',
            '{EMT_POLAND_PORT}Puerto polaco',
            '{EMT_POLAND_DOCK}Muelles polacos',
            '{EMT_YOUR_FORCES_AMBUSHED_ARMY_POLAND}Tus fuerzas son emboscadas por un ejército de Polonia',
            '{EMT_YOUR_FORCES_AMBUSH_ARMY_POLAND}Tus fuerzas emboscan un ejército de Polonia',
            '{EMT_YOUR_FORCES_ATTACKED_ARMY_POLAND}Tus fuerzas son atacadas por un ejército de Polonia',
            '{EMT_YOUR_FORCES_ATTACK_ARMY_POLAND}Tus fuerzas atacan un ejército de Polonia',
            '{EMT_YOUR_FORCES_ATTACKED_NAVY_POLAND}Tus fuerzas son atacadas por una flota polaca',
            '{EMT_YOUR_FORCES_ATTACK_NAVY_POLAND}Tus fuerzas atacan una flota polaca',
            '{EMT_VICTORY_POLAND}Polonia es victoriosa',
        ]
        ex = ex.rstrip() + eol + eol.join(add) + eol
        wr(f'{TS}/{rel_ex}', ex, ex_enc)
        print('expanded.txt: added POLAND + EMT_POLAND_* strings')

    # campaign_descriptions.txt
    rel_cd = 'data/text/campaign_descriptions.txt'
    bk_cd = backup_once(rel_cd)
    cd, cd_enc = rd(bk_cd)
    eol = '\r\n' if '\r\n' in cd else '\n'
    if '{IMPERIAL_CAMPAIGN_POLAND_DESCR}' not in cd:
        cd = cd.rstrip() + eol + (
            '{IMPERIAL_CAMPAIGN_POLAND_TITLE} ' + eol +
            '{IMPERIAL_CAMPAIGN_POLAND_DESCR}[PLACEHOLDER] Królestwo Polskie\\n\\nAsentamientos: 2\\nReligión: Católica\\nAliados: ninguno\\nEn guerra: ninguno\\n\\nDescripción de campaña pendiente de redactar.' + eol
        )
        wr(f'{TS}/{rel_cd}', cd, cd_enc)
        print('campaign_descriptions.txt: added placeholder POLAND description')

    # historic_events.txt (welcome event placeholder)
    rel_he = 'data/text/historic_events.txt'
    bk_he = backup_once(rel_he)
    he, he_enc = rd(bk_he)
    eol = '\r\n' if '\r\n' in he else '\n'
    if '{POLAND_WELCOME_PLACEHOLDER_TITLE}' not in he:
        he = he.rstrip() + eol + (
            '{POLAND_WELCOME_PLACEHOLDER_TITLE}Reino de Polonia (Placeholder)' + eol +
            '{POLAND_WELCOME_PLACEHOLDER_BODY}[PLACEHOLDER] Evento de bienvenida para la facción de prueba Reino de Polonia (facción #32). Luego lo completaremos con el texto histórico definitivo.\\n' + eol
        )
        wr(f'{TS}/{rel_he}', he, he_enc)
        print('historic_events.txt: added POLAND_WELCOME_PLACEHOLDER')

    for sb in (
        f'{TS}/data/text/expanded.txt.strings.bin',
        f'{TS}/data/text/campaign_descriptions.txt.strings.bin',
        f'{TS}/data/text/historic_events.txt.strings.bin',
    ):
        if os.path.exists(sb):
            os.remove(sb)


def update_descr_strat():
    rel = 'data/world/maps/campaign/imperial_campaign/descr_strat.txt'
    bk = backup_once(rel)
    txt, enc = rd(bk)
    eol = '\r\n' if '\r\n' in txt else '\n'
    if re.search(r'^faction\s+poland\b', txt, re.M):
        print('descr_strat.txt: poland already present')
        return

    # 1) Add poland to playable list
    txt = txt.replace('\tswitzerland' + eol, '\tswitzerland' + eol + '\tpoland' + eol, 1)

    # 2) Extract Krakow_Region & Pilzno_Region settlements from slave
    extracted_sett = []
    for reg in ('Krakow_Region', 'Pilzno_Region'):
        pat = re.compile(rf'(settlement\s*\r?\n\s*\{{(?:(?!\r?\nsettlement).)*?region\s+{reg}\b.*?\r?\n\}})', re.S)
        m = pat.search(txt)
        assert m, f'settlement {reg} not found'
        sblk = m.group(1)
        sblk = re.sub(r'faction_creator\s+\S+', 'faction_creator poland', sblk)
        extracted_sett.append(sblk)
        txt = txt[:m.start()] + txt[m.end():]

    # 3) Extract Spycimir Leliwita character block from slave
    cp = re.compile(r'(character\tsub_faction\s+hungary,\s+Spycimir Leliwita,[^\r\n]+\r?\n(?:(?!\r?\ncharacter\t|\r?\n\r?\n).)*?)(?=\r?\ncharacter\t|\r?\n\r?\n)', re.S)
    cm = cp.search(txt)
    assert cm, 'Spycimir Leliwita character block not found'
    cblk = cm.group(1)
    cblk = cblk.replace('sub_faction hungary,', 'named character,') if False else re.sub(
        r'character\tsub_faction\s+hungary,\s+Spycimir Leliwita,\s+named character,\s+male,\s+age\s+(\d+),\s+x\s+(\d+),\s+y\s+(\d+)',
        r'character\tSpycimir Leliwita, named character, male, leader, age \1, x \2, y \3',
        cblk,
    )
    txt = txt[:cm.start()] + txt[cm.end():]

    # 4) Insert faction poland right before faction slave
    poland_section = (
        f'faction\tpoland, balanced smith{eol}'
        f'ai_label\tskynet_default{eol}'
        f'denari\t5000{eol}'
        f'denari_kings_purse\t2000{eol}{eol}'
        + f'{eol}{eol}'.join(extracted_sett) + f'{eol}{eol}'
        + cblk.rstrip() + f'{eol}{eol}'
    )
    sm = re.search(r'^faction\s+slave\b', txt, re.M)
    assert sm, 'faction slave not found in descr_strat.txt'
    txt = txt[:sm.start()] + poland_section + txt[sm.start():]

    wr(f'{TS}/{rel}', txt, enc)
    print('descr_strat.txt: added playable poland with Krakow, Pilzno (Sandomierz), and Spycimir Leliwita')


def update_campaign_script():
    rel = 'data/world/maps/campaign/imperial_campaign/campaign_script.txt'
    bk = backup_once(rel)
    cs, enc = rd(bk)
    eol = '\r\n' if '\r\n' in cs else '\n'
    if 'POLAND_WELCOME_PLACEHOLDER' in cs:
        return
    monitor = (
        f'; --- Poland test faction (#32) welcome event placeholder ---{eol}'
        f'monitor_event FactionTurnStart FactionType poland{eol}'
        f'\tand FactionIsLocal{eol}'
        f'\tand I_TurnNumber = 0{eol}'
        f'\thistoric_event POLAND_WELCOME_PLACEHOLDER{eol}'
        f'\tterminate_monitor{eol}'
        f'end_monitor{eol}{eol}'
    )
    anchor = 'wait_monitors'
    idx = cs.rfind(anchor)
    cs = cs[:idx] + monitor + cs[idx:] if idx != -1 else cs.rstrip() + eol + eol + monitor
    wr(f'{TS}/{rel}', cs, enc)
    print('campaign_script.txt: added POLAND_WELCOME_PLACEHOLDER turn-0 monitor')


if __name__ == '__main__':
    copy_assets()
    update_descr_sm_factions()
    update_descr_names()
    update_descr_character()
    update_descr_model_strat()
    update_accents()
    update_edu()
    update_edb()
    update_win_conditions()
    update_texts()
    update_descr_strat()
    update_campaign_script()
    print('DONE: poland (#32) added.')
