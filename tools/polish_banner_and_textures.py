"""Create custom Polish banner (white eagle on crimson) and 1345-style Polish
campaign map textures (recolored from native Tsardoms Bohemian textures so UVs
fit 100% seamlessly like Hohenzollern!).
"""
import os
import re
import shutil
import colorsys
from PIL import Image

TS = r'mods/Tsardoms-3.0'
BK = f'{TS}/_backup_pre_poland_custom_art'


def backup_once(rel):
    src = f'{TS}/{rel}'
    dst = f'{BK}/{rel}'
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return src


def build_poland_banner():
    # Load Polish white eagle logo from ui/faction_symbols/poland.tga (or stratpage_02)
    src_logo = f'{TS}/data/ui/faction_symbols/poland.tga'
    eagle_img = Image.open(src_logo).convert('RGBA')
    # Create a clean 128x128 transparent RGBA canvas with crimson-red Polish shield/banner + centered eagle
    canvas = Image.new('RGBA', (128, 128), (185, 22, 28, 255))
    # Resize eagle neatly centered (96x96)
    ew = 96
    eagle_r = eagle_img.resize((ew, ew), Image.LANCZOS)
    canvas.paste(eagle_r, ((128 - ew) // 2, (128 - ew) // 2), eagle_r)

    # Save standalone custom banner file
    out_custom = f'{TS}/data/banners/poland_banner.tga'
    canvas.save(out_custom)
    print('Saved custom Polish banner:', out_custom)

    # Also build a 128x128 symbols15.tga (standard_index 15 is EXCLUSIVELY used by `poland` in descr_sm_factions.txt!)
    # Place the eagle cleanly on a 2x2 grid (64x64 each) AND keep crimson-transparent background matching MTW2 banner sheet
    sym_path = backup_once('data/banners/symbols15.tga')
    sym = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    e64 = eagle_img.resize((60, 60), Image.LANCZOS)
    for qy in range(2):
        for qx in range(2):
            sym.paste(e64, (qx * 64 + 2, qy * 64 + 2), e64)
    sym.save(sym_path)
    print('Updated data/banners/symbols15.tga (unused slot 15, now exclusive to poland)')

    # Also register via M2TWEOP in Banners.lua (using pcall so it never crashes if method differs on regular faction)
    bl_rel = 'eopData/eopScripts/Rebel_Factions/Banners.lua'
    bl_path = backup_once(bl_rel)
    txt = open(bl_path, 'r', encoding='utf-8', errors='ignore').read()
    if 'Poland_Faction_Banner' not in txt:
        snippet = (
            '\n--Poland regular faction banner (white eagle on crimson)\n'
            'pcall(function()\n'
            '    M2TWEOP.addBanner("Poland_Faction_Banner", "mods/" .. M2TWEOP.getModFolderName() .. "/data/banners/poland_banner.tga", 0, 0, 1, 1);\n'
            '    local pf = M2TWEOP.getCampaign():getFaction("poland");\n'
            '    if pf ~= nil then\n'
            '        if pf.setBannerSymbol ~= nil then pf:setBannerSymbol("Poland_Faction_Banner"); end\n'
            '        pf.primaryColorRed = 190; pf.primaryColorGreen = 25; pf.primaryColorBlue = 30;\n'
            '        pf.secondaryColorRed = 240; pf.secondaryColorGreen = 240; pf.secondaryColorBlue = 240;\n'
            '    end\n'
            'end)\n'
        )
        # Insert before final `end` of ApplyRebelFactionBanners()
        idx = txt.rfind('\nend')
        if idx != -1:
            txt = txt[:idx] + snippet + txt[idx:]
        else:
            txt = txt + snippet
        open(bl_path, 'w', encoding='utf-8').write(txt)
        print('Banners.lua: added Poland_Faction_Banner (pcall-guarded)')


def recolor_bohemia_to_polish_crimson(src_path, dst_path):
    """Recolor native Tsardoms Bohemian heraldic cloth -> Polish crimson red while
    preserving metal armor, skin tones, shadows, leather, folds, and gold trim!
    """
    im = Image.open(src_path).convert('RGBA')
    px = im.load()
    w, h = im.size
    recolored = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
            hv, sv, vv = colorsys.rgb_to_hsv(rf, gf, bf)
            deg = hv * 360.0
            # Target saturated blue/cyan/purple OR dark-navy heraldic cloth (avoid skin 10-45, gold 40-65, steel s<0.22)
            is_blue_cloth = (175 <= deg <= 275 and sv > 0.22 and vv > 0.08)
            is_green_cloth = (85 <= deg <= 165 and sv > 0.25 and vv > 0.08)
            if is_blue_cloth or is_green_cloth:
                # Shift hue to Polish crimson (358 deg), keep luminance & saturation natural
                nr, ng, nb = colorsys.hsv_to_rgb(358.0 / 360.0, min(0.88, max(0.62, sv)), vv * 1.05)
                px[x, y] = (min(255, int(nr * 255)), min(255, int(ng * 255)), min(255, int(nb * 255)), a)
                recolored += 1
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    im.save(dst_path)
    print(f'Created {os.path.basename(dst_path)} ({w}x{h}, recolored {recolored} cloth pixels)')


def generate_and_wire_polish_textures():
    src_base = f'{TS}/data/models_strat/Agents/bohemia/textures'
    dst_base = f'{TS}/data/models_strat/Agents/poland/textures'
    mapping = [
        ('boh_general_5_leader.tga', 'pol_general_5_leader_ts.tga'),
        ('boh_general_4_heir.tga', 'pol_general_4_heir_ts.tga'),
        ('boh_general_3_noble.tga', 'pol_general_3_noble_ts.tga'),
    ]
    for sfn, dfn in mapping:
        recolor_bohemia_to_polish_crimson(f'{src_base}/{sfn}', f'{dst_base}/{dfn}')

    # Wire into descr_model_strat.txt for `poland`
    rel = 'data/descr_model_strat.txt'
    path = backup_once(rel)
    txt = open(path, 'r', encoding='latin-1').read()
    swaps = {
        'models_strat/Agents/bohemia/textures/boh_general_5_leader.tga': 'models_strat/Agents/poland/textures/pol_general_5_leader_ts.tga',
        'models_strat/Agents/bohemia/textures/boh_general_4_heir.tga': 'models_strat/Agents/poland/textures/pol_general_4_heir_ts.tga',
        'models_strat/Agents/bohemia/textures/boh_general_3_noble.tga': 'models_strat/Agents/poland/textures/pol_general_3_noble_ts.tga',
        'models_strat/Agents/bohemia/textures/boh_general_3_noble_2_Rosenberg.tga': 'models_strat/Agents/poland/textures/pol_general_3_noble_ts.tga',
        'models_strat/Agents/bohemia/textures/boh_general_3_noble_3_Kolowrat.tga': 'models_strat/Agents/poland/textures/pol_general_3_noble_ts.tga',
        'models_strat/Agents/bohemia/textures/boh_general_3_noble_5_Podiebrad.tga': 'models_strat/Agents/poland/textures/pol_general_3_noble_ts.tga',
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
    open(path, 'w', encoding='latin-1').write(''.join(lines))
    print(f'descr_model_strat.txt: wired {cnt} poland lines to custom 1345-style Polish textures')


if __name__ == '__main__':
    build_poland_banner()
    generate_and_wire_polish_textures()
    print('DONE: polish_banner_and_textures.py')
