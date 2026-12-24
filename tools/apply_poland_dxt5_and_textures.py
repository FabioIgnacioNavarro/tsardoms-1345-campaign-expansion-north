"""1) Convert #banner_symbol_poland.dds (and _rebels) to clean 128x128 BGRA8888 DDS with 8 mipmaps
      and lowercase symbol_poland.cas / symbol_poland_rebels.cas in descr_sm_factions.txt
   2) Paint bold Polish crimson + white heraldic Polish textures (uncompressed 512x512 RGBA TGA,
      matching wur_general_3_noble_5_Hohenzolern_ts.tga format!) for leader, heir, and noble.
"""
import os
import re
import shutil
import struct
import numpy as np
from PIL import Image

TS = r'mods/Tsardoms-3.0'
BK = f'{TS}/_backup_pre_poland_dxt5'


def backup_once(rel):
    src = f'{TS}/{rel}'
    dst = f'{BK}/{rel}'
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return src


def save_dds_bgra8_mipmaps(im_rgba, out_path):
    """Write a clean 128x128 (or any power-of-2) uncompressed A8R8G8B8 DDS with full mipmap chain."""
    im = im_rgba.convert('RGBA')
    w, h = im.size
    mips = []
    cw, ch = w, h
    cur = im
    while True:
        mips.append(cur)
        if cw == 1 and ch == 1:
            break
        cw = max(1, cw // 2)
        ch = max(1, ch // 2)
        cur = cur.resize((cw, ch), Image.LANCZOS)

    # DDS header (128 bytes total: 4 magic + 124 DDS_HEADER)
    DDSD_CAPS = 0x1
    DDSD_HEIGHT = 0x2
    DDSD_WIDTH = 0x4
    DDSD_PITCH = 0x8
    DDSD_PIXELFORMAT = 0x1000
    DDSD_MIPMAPCOUNT = 0x20000
    flags = DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PITCH | DDSD_PIXELFORMAT | DDSD_MIPMAPCOUNT

    DDPF_ALPHAPIXELS = 0x1
    DDPF_RGB = 0x40
    pf = struct.pack(
        '<II4sIIIII',
        32,
        DDPF_RGB | DDPF_ALPHAPIXELS,
        b'\x00\x00\x00\x00',
        32,
        0x00FF0000,  # R mask (BGRA in little-endian memory)
        0x0000FF00,  # G mask
        0x000000FF,  # B mask
        0xFF000000,  # A mask
    )

    DDSCAPS_COMPLEX = 0x8
    DDSCAPS_TEXTURE = 0x1000
    DDSCAPS_MIPMAP = 0x400000
    caps = DDSCAPS_COMPLEX | DDSCAPS_TEXTURE | DDSCAPS_MIPMAP

    header = struct.pack('<4sIIIIIII', b'DDS ', 124, flags, h, w, w * 4, 0, len(mips))
    header += b'\x00' * 44  # dwReserved1[11]
    header += pf
    header += struct.pack('<IIIII', caps, 0, 0, 0, 0)
    assert len(header) == 128

    chunks = [header]
    for m in mips:
        arr = np.array(m, dtype=np.uint8)
        # RGBA -> BGRA
        bgra = arr[:, :, [2, 1, 0, 3]]
        chunks.append(bgra.tobytes())
    with open(out_path, 'wb') as f:
        for c in chunks:
            f.write(c)
    return len(mips), sum(len(c) for c in chunks)


def fix_poland_symbol_dds_and_case():
    # 1) Lowercase symbol_poland.CAS -> symbol_poland.cas in descr_sm_factions.txt
    rel_smf = 'data/descr_sm_factions.txt'
    smf_path = backup_once(rel_smf)
    smf = open(smf_path, 'r', encoding='latin-1').read()
    if 'symbol_poland.CAS' in smf:
        smf = smf.replace('symbol_poland.CAS', 'symbol_poland.cas')
        smf = smf.replace('symbol_poland_rebels.CAS', 'symbol_poland_rebels.cas')
        open(smf_path, 'w', encoding='latin-1').write(smf)
        print('descr_sm_factions.txt: lowercased symbol_poland.cas / symbol_poland_rebels.cas')

    # Rename on disk (via temp name for Windows case sensitivity)
    for base_name in ('symbol_poland', 'symbol_poland_rebels'):
        p_cur = f'{TS}/data/models_strat/symbols/{base_name}.CAS'
        p_tmp = f'{TS}/data/models_strat/symbols/{base_name}.tmp_cas'
        p_dst = f'{TS}/data/models_strat/symbols/{base_name}.cas'
        if os.path.exists(p_cur):
            os.rename(p_cur, p_tmp)
            os.rename(p_tmp, p_dst)

    # 2) Build clean 128x128 Polish eagle DDS (A8R8G8B8 + 8 mipmaps)
    eagle_src = f'{TS}/data/ui/faction_symbols/poland.tga'
    eagle = Image.open(eagle_src).convert('RGBA')

    # Regular symbol: crimson red background + crisp white eagle
    sym = Image.new('RGBA', (128, 128), (185, 22, 28, 255))
    e_fit = eagle.resize((112, 112), Image.LANCZOS)
    sym.paste(e_fit, (8, 8), e_fit)

    out_pol = backup_once('data/models_strat/symbols/textures/#banner_symbol_poland.dds')
    n_mips, n_bytes = save_dds_bgra8_mipmaps(sym, out_pol)
    print(f'Wrote #banner_symbol_poland.dds (128x128 A8R8G8B8, mips={n_mips}, bytes={n_bytes})')

    # Rebel symbol: darker crimson
    sym_r = Image.new('RGBA', (128, 128), (120, 18, 22, 255))
    sym_r.paste(e_fit, (8, 8), e_fit)
    out_reb = backup_once('data/models_strat/symbols/textures/#banner_symbol_poland_rebels.dds')
    n_mips_r, n_bytes_r = save_dds_bgra8_mipmaps(sym_r, out_reb)
    print(f'Wrote #banner_symbol_poland_rebels.dds (128x128 A8R8G8B8, mips={n_mips_r}, bytes={n_bytes_r})')


def build_visible_polish_general_textures():
    """Create bold, unmistakable Polish crimson + silver/white textures matching
    Tsardoms' native 512x512 RGBA uncompressed TGA format (like Hohenzollern!).
    """
    src_base = f'{TS}/data/models_strat/Agents/bohemia/textures'
    dst_base = f'{TS}/data/models_strat/Agents/poland/textures'
    os.makedirs(dst_base, exist_ok=True)

    for sfn, dfn in (
        ('boh_general_5_leader.tga', 'pol_general_5_leader_ts.tga'),
        ('boh_general_4_heir.tga', 'pol_general_4_heir_ts.tga'),
        ('boh_general_3_noble.tga', 'pol_general_3_noble_ts.tga'),
    ):
        im = Image.open(f'{src_base}/{sfn}').convert('RGBA')
        arr = np.array(im, dtype=np.float32)
        r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

        # Shift all existing saturated reds/oranges/blues/yellows that are NOT face skin
        # toward rich Polish crimson (preserve luminance for realistic cloth folds & shadows!)
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        mx = np.maximum(np.maximum(r, g), b)
        mn = np.minimum(np.minimum(r, g), b)
        sat = np.where(mx > 0, (mx - mn) / mx, 0.0)

        # Cloth mask: noticeably saturated pixels (skips neutral steel/grey/white armor & deep black)
        # Exclude warm bright skin tones (r>155, g>100, b>75, r>g>b)
        is_skin = (r > 155) & (g > 100) & (b > 75) & (r > g) & (g > b) & (sat < 0.52)
        is_gold = (r > 165) & (g > 130) & (b < 90) & (sat > 0.45)
        cloth = (a > 128) & (sat > 0.22) & (lum > 18) & (~is_skin) & (~is_gold)

        # Rich Polish crimson-scarlet proportional to luminance (keeps all folds & shading!)
        new_r = np.clip(lum * 2.15 + 22, 0, 230)
        new_g = np.clip(lum * 0.28, 0, 65)
        new_b = np.clip(lum * 0.30, 0, 70)

        r[cloth] = new_r[cloth]
        g[cloth] = new_g[cloth]
        b[cloth] = new_b[cloth]

        out = np.stack([r, g, b, a], axis=-1).astype(np.uint8)
        out_im = Image.fromarray(out, mode='RGBA')
        out_path = f'{dst_base}/{dfn}'
        # Save uncompressed RGBA TGA (matching wur_general_3_noble_5_Hohenzolern_ts.tga)
        out_im.save(out_path)
        print(f'Wrote {dfn}: {out_im.size} RGBA uncompressed, recolored {int(cloth.sum())} cloth pixels')


if __name__ == '__main__':
    fix_poland_symbol_dds_and_case()
    build_visible_polish_general_textures()
    print('DONE: apply_poland_dxt5_and_textures.py')
