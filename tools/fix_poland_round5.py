"""Round 5 fixes for Poland (#32):
  1) Fix literal \\n line breaks in Polish_Feudal_Knights_descr & Polish_Knights_descr
     (export_units.txt) using plain replace instead of re.sub
  2) Port real Polish campaign map models & textures from FoC 2.0 (models_strat/Agents/poland/,
     descr_model_strat.txt, descr_character.txt) replacing cloned bohemia entries
"""
import os
import re
import shutil

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
BK = f'{TS}/_backup_pre_poland_r5'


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


def fix_knights_newlines():
    rel = 'data/text/export_units.txt'
    path = backup_once(rel)
    txt, enc = rd(path)

    # Read original clean body from backup before round 4 (if available)
    orig_body = None
    for bk_src in (
        f'{TS}/_backup_pre_poland_r4/{rel}',
        f'{TS}/_backup_pre_poland_r3/{rel}',
        f'{TS}/_backup_pre_poland/{rel}',
    ):
        if os.path.exists(bk_src):
            bt, _ = rd(bk_src)
            m = re.search(r'^\{Polish_Knights_descr\}([^\r\n]*)', bt, re.M)
            if m and '\\n\\n' in m.group(1):
                orig_body = m.group(1).split('\\n\\n', 1)[1]
                break
    assert orig_body, 'Could not find original Polish_Knights_descr body'
    orig_body = re.sub(r'\\n[^\\]*\b[Aa][Oo][Rr]\b[^\\]*', '', orig_body)

    feudal_val = (
        'Calidad: Élite\\n'
        'Tipo: Feudal (baja disponibilidad, mantenimiento gratuito en los asentamientos, habitualmente impetuosos o poco disciplinados).\\n\\n'
        + orig_body
    )
    merc_val = (
        'Calidad: Élite\\n'
        'Tipo: Mercenario (mantenimiento elevado, a menudo moral y disciplina ligeramente reducidas).\\n\\n'
        + orig_body
    )

    lines = txt.splitlines(keepends=True)
    new_lines = []
    skip_cont = False
    replaced = 0
    for ln in lines:
        if ln.startswith('{Polish_Feudal_Knights_descr}'):
            eol = '\r\n' if ln.endswith('\r\n') else '\n'
            new_lines.append('{Polish_Feudal_Knights_descr}' + feudal_val + eol)
            skip_cont = True
            replaced += 1
            continue
        if ln.startswith('{Polish_Knights_descr}'):
            eol = '\r\n' if ln.endswith('\r\n') else '\n'
            new_lines.append('{Polish_Knights_descr}' + merc_val + eol)
            skip_cont = True
            replaced += 1
            continue
        if skip_cont:
            if ln.startswith(('{', '¬', ';')):
                skip_cont = False
            else:
                continue
        new_lines.append(ln)

    wr(path, ''.join(new_lines), enc)
    for sb in (f'{TS}/data/text/export_units.txt.strings.bin', f'{TS}/data/text/export_Units.txt.strings.bin'):
        if os.path.exists(sb):
            os.remove(sb)
    print(f'export_units.txt: fixed literal \\n line breaks on {replaced} Polish Knights entries')


def port_poland_strat_models():
    # 1) Copy FoC models_strat/Agents/poland/ directory
    src_dir = f'{FC}/data/models_strat/Agents/poland'
    dst_dir = f'{TS}/data/models_strat/Agents/poland'
    if os.path.isdir(src_dir):
        shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)
        n_files = sum(len(fs) for _, _, fs in os.walk(dst_dir))
        print(f'Copied FoC models_strat/Agents/poland/ ({n_files} files)')

    # 2) In descr_model_strat.txt, replace cloned `texture poland,` lines with FoC's real poland lines
    rel_dm = 'data/descr_model_strat.txt'
    dm_path = backup_once(rel_dm)
    dm, dm_enc = rd(dm_path)
    fc_dm, _ = rd(f'{FC}/{rel_dm}')

    # Map model type -> FoC texture line for poland
    def parse_model_poland_tex(text):
        res = {}
        cur = None
        for ln in text.splitlines():
            mt = re.match(r'^type\s+(\S+)', ln)
            if mt:
                cur = mt.group(1)
            mp = re.match(r'^texture\s+poland,\s*([^\r\n]+)', ln)
            if mp and cur:
                rel_tex = mp.group(1).strip()
                res[cur] = rel_tex
        return res

    fc_map = parse_model_poland_tex(fc_dm)
    copied_extra = 0
    lines = dm.splitlines(keepends=True)
    cur_model = None
    swapped = 0
    for i, ln in enumerate(lines):
        mt = re.match(r'^type\s+(\S+)', ln)
        if mt:
            cur_model = mt.group(1)
        if re.match(r'^texture\s+poland,', ln) and cur_model in fc_map:
            tex_rel = fc_map[cur_model]
            src_t = f'{FC}/data/{tex_rel}'
            dst_t = f'{TS}/data/{tex_rel}'
            if os.path.exists(src_t) and not os.path.exists(dst_t):
                os.makedirs(os.path.dirname(dst_t), exist_ok=True)
                shutil.copy2(src_t, dst_t)
                copied_extra += 1
            if os.path.exists(dst_t):
                eol = '\r\n' if ln.endswith('\r\n') else '\n'
                lines[i] = f'texture\t\t\tpoland, {tex_rel}{eol}'
                swapped += 1

    wr(dm_path, ''.join(lines), dm_enc)
    print(f'descr_model_strat.txt: swapped {swapped} poland lines to real FoC textures (+{copied_extra} extra textures copied)')


if __name__ == '__main__':
    fix_knights_newlines()
    port_poland_strat_models()
    print('DONE: fix_poland_round5.py')
