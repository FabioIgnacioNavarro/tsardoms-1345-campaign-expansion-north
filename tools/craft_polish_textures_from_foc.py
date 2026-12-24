"""Fix Poland's campaign banner (`standard_index 15` = data/banners/symbols4.tga
bottom-right quadrant 64,64,128,128) and craft refined 1345-style Polish strat
textures using native Tsardoms-3.0 Bohemian bases + user-provided Piast eagle.

Saves PNG previews into scratch dir for visual inspection.
"""
import os
import shutil
from collections import deque
import numpy as np
from PIL import Image, ImageDraw

TS = r'mods/Tsardoms-3.0'
FC = r'mods/Fall_of_Constantinople_2.0'
BK_BAN = f'{TS}/_backup_pre_poland_banner_fix'
SC = r'C:\Users\nachi\.gemini\antigravity\brain\bdea6861-2738-4cdd-9073-268ec3819cf8\scratch'
EAGLE_SRC = r'C:\Users\nachi\.gemini\antigravity\brain\bdea6861-2738-4cdd-9073-268ec3819cf8\.user_uploaded\media_1797979513316_136eba90.png'
os.makedirs(SC, exist_ok=True)


def backup_once(rel, bk_root):
    src = f'{TS}/{rel}'
    dst = f'{bk_root}/{rel}'
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return src


def load_user_eagle():
    im = Image.open(EAGLE_SRC).convert('RGBA')
    arr = np.array(im, dtype=np.uint8)
    if (arr[:, :, 3] < 200).sum() < 100:
        h, w = arr.shape[:2]
        vis = np.zeros((h, w), dtype=bool)
        q = deque()
        for x in range(w):
            q.append((0, x)); q.append((h - 1, x))
        for y in range(h):
            q.append((y, 0)); q.append((y, w - 1))
        while q:
            cy, cx = q.popleft()
            if cy < 0 or cy >= h or cx < 0 or cx >= w or vis[cy, cx]:
                continue
            r, g, b, _ = arr[cy, cx]
            if r > 240 and g > 240 and b > 240:
                vis[cy, cx] = True
                q.append((cy - 1, cx)); q.append((cy + 1, cx))
                q.append((cy, cx - 1)); q.append((cy, cx + 1))
        arr[vis, 3] = 0
    eagle = Image.fromarray(arr, mode='RGBA')
    eb = eagle.getbbox()
    return eagle.crop(eb) if eb else eagle


def tone_down_eagle(eagle_im, brightness=0.84):
    """Slightly tone down bright pure-white/yellow so the eagle sits naturally on medieval cloth."""
    arr = np.array(eagle_im, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    arr[:, :, 0] = np.clip(r * brightness, 0, 222)
    arr[:, :, 1] = np.clip(g * brightness, 0, 218)
    arr[:, :, 2] = np.clip(b * (brightness - 0.02), 0, 214)
    return Image.fromarray(arr.astype(np.uint8), mode='RGBA')


def fix_symbols4_banner(eagle_clean):
    rel = 'data/banners/symbols4.tga'
    path = backup_once(rel, BK_BAN)
    # Always read from backup so re-runs stay clean & idempotent
    src_path = f'{BK_BAN}/{rel}'
    sym = Image.open(src_path).convert('RGBA')

    # Build a crisp 64x64 round shaded crimson shield with the Piast eagle inside (like FoC's symbols6.tga!)
    q = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    # Subtle shaded crimson circle (radius 29, centered at 32,32)
    y_grid, x_grid = np.ogrid[:64, :64]
    dist = np.sqrt((x_grid - 31.5) ** 2 + (y_grid - 31.5) ** 2)
    circle = np.zeros((64, 64, 4), dtype=np.uint8)
    inside = dist <= 29.0
    # Radial cloth shading + slight bottom darkening
    norm_d = np.clip(dist / 29.0, 0.0, 1.0)
    shade = 1.05 - 0.25 * (norm_d ** 2) - 0.10 * (y_grid / 63.0)
    circle[inside, 0] = np.clip(182 * shade[inside], 0, 215).astype(np.uint8)
    circle[inside, 1] = np.clip(22 * shade[inside], 0, 45).astype(np.uint8)
    circle[inside, 2] = np.clip(26 * shade[inside], 0, 50).astype(np.uint8)
    # Soft anti-aliased edge
    edge_a = np.clip((29.5 - dist) * 255.0, 0, 255).astype(np.uint8)
    circle[:, :, 3] = edge_a
    q = Image.fromarray(circle, mode='RGBA')

    # Paste toned Piast eagle centered inside circle with clean padding (~4px margin)
    e_fit = tone_down_eagle(eagle_clean, 0.90)
    ew, eh = e_fit.size
    s = min(46 / ew, 48 / eh)
    nw, nh = max(1, int(ew * s)), max(1, int(eh * s))
    er = e_fit.resize((nw, nh), Image.LANCZOS)
    q.paste(er, (32 - nw // 2, 32 - nh // 2), er)

    # Clear ONLY bottom-right quadrant (64, 64, 128, 128) — leaves Rhodes, Genoa, Wallachia untouched!
    empty = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    sym.paste(empty, (64, 64))
    sym.paste(q, (64, 64), q)
    sym.save(path, compression='tga_rle')
    sym.save(f'{SC}/fixed_symbols4.png')
    print('Updated data/banners/symbols4.tga bottom-right quadrant (standard_index 15 -> Poland!)')


def copy_textured_crimson_cape(king_im, heir_base_im):
    """Copy the authentic textured, fold-shaded crimson cape from boh_general_4_heir.tga
    box (0, 0, 175, 298) onto the King's cape (0, 0)."""
    out = king_im.copy()
    cape_crop = heir_base_im.crop((0, 0, 175, 298))
    out.paste(cape_crop, (0, 0))
    return out


def clean_surcoat_cloth_mask(orig_im, x1, y1, x2, y2):
    """Build a precise cloth-only mask for a full surcoat panel (front or back),
    strictly protecting:
      - transparent / pure-black exterior background (flood-filled from edges)
      - V-shaped chainmail collar at the top edge
      - circular grey metal knee/elbow disc near the top-inner corner (sat < 0.22)
    while painting OVER all old emblems, yellow/gold specks, and dark emblem lines inside!
    """
    arr = np.array(orig_im, dtype=np.float32)[y1:y2, x1:x2]
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    h, w = r.shape
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = np.where(mx > 0, (mx - mn) / mx, 0.0)

    # Flood-fill exterior background from left/right/top/bottom edges so dark emblem lines
    # INSIDE the surcoat are NOT mistaken for background!
    ext_bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        q.append((0, x)); q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0)); q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        if cy < 0 or cy >= h or cx < 0 or cx >= w or ext_bg[cy, cx]:
            continue
        is_black = (a[cy, cx] < 100) or (r[cy, cx] < 14 and g[cy, cx] < 14 and b[cy, cx] < 14)
        if not is_black:
            continue
        ext_bg[cy, cx] = True
        q.append((cy + 1, cx)); q.append((cy - 1, cx))
        q.append((cy, cx + 1)); q.append((cy, cx - 1))

    # Protect V-shaped chainmail collar at the top (flood-fill from top edge through non-cloth pixels)
    neck_protect = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        q.append((0, x))
    while q:
        cy, cx = q.popleft()
        if cy < 0 or cy >= min(48, h) or cx < 0 or cx >= w or neck_protect[cy, cx]:
            continue
        # Stop flood fill once we hit clearly colored surcoat cloth (strong red or blue/teal)
        is_red_cloth = (r[cy, cx] > g[cy, cx] + 20) & (r[cy, cx] > b[cy, cx] + 20)
        is_blue_cloth = (b[cy, cx] > r[cy, cx] + 14) & (b[cy, cx] > 32)
        if is_red_cloth or is_blue_cloth:
            continue
        neck_protect[cy, cx] = True
        q.append((cy + 1, cx))
        q.append((cy, cx - 1))
        q.append((cy, cx + 1))

    # Also protect the grey circular metal knee/elbow disc explicitly (global coords x=81..116, y=312..354)
    ys_g = y1 + np.arange(h)[:, None]
    xs_g = x1 + np.arange(w)[None, :]
    in_disc_zone = (xs_g >= 81) & (xs_g <= 116) & (ys_g >= 312) & (ys_g <= 354)
    is_disc_metal = in_disc_zone & (sat < 0.24) & (mx > 25)

    mask = (~ext_bg) & (~neck_protect) & (~is_disc_metal)
    return mask


def apply_surcoat_crimson(im, x1, y1, x2, y2, parted_white=False, preserve_belt=False):
    """Paint the surcoat cloth using clean_surcoat_cloth_mask.
    If parted_white=True (for generic noble, NO Piast eagle!), paints a crisp
    medieval crimson-and-white parted surcoat (Poland's faction colors!).
    If preserve_belt=True, leaves the ornate gold waist belt at global y=409..415 intact.
    """
    mask = clean_surcoat_cloth_mask(im, x1, y1, x2, y2)
    arr = np.array(im, dtype=np.float32)
    sub = arr[y1:y2, x1:x2]
    h, w = mask.shape

    if preserve_belt:
        ys_g = y1 + np.arange(h)[:, None]
        is_belt = (ys_g >= 409) & (ys_g <= 414)
        mask = mask & (~is_belt)

    xs = np.linspace(-1, 1, w)[None, :]
    ys = np.linspace(0, 1, h)[:, None]
    pleat = 0.85 + 0.15 * np.cos(xs * np.pi * 6.0) * (0.3 + 0.7 * ys)
    shade = pleat * (1.0 - 0.18 * (xs ** 2))

    # Start all masked cloth as deep medieval crimson
    sub[mask, 0] = np.clip(156 * shade[mask], 0, 198)
    sub[mask, 1] = np.clip(22 * shade[mask], 0, 44)
    sub[mask, 2] = np.clip(24 * shade[mask], 0, 48)

    if parted_white:
        # Clean vertical white half-surcoat (left side white, right side crimson — classic Polish colors, no eagle!)
        white_half = mask & (np.arange(w)[None, :] < (w // 2))
        sub[white_half, 0] = np.clip(212 * shade[white_half], 0, 224)
        sub[white_half, 1] = np.clip(208 * shade[white_half], 0, 220)
        sub[white_half, 2] = np.clip(200 * shade[white_half], 0, 214)

    arr[y1:y2, x1:x2] = sub
    return Image.fromarray(arr.astype(np.uint8), mode='RGBA')


def restore_noble_belt(noble_im, base_noble_im):
    """Restore the studded leather waist belt and hanging central strap from
    boh_general_3_noble.tga onto a painted noble surcoat (reusable for future
    Polish house nobles). Copies the solid leather belt bands directly so no
    holes appear inside the strap, plus the central buckle/hanging strap.
    """
    dst = np.array(noble_im, dtype=np.uint8)
    src = np.array(base_noble_im, dtype=np.uint8)

    # Solid horizontal studded leather belt bands (front y=377..384, back y=381..389)
    dst[377:385, 4:91] = src[377:385, 4:91]
    dst[381:390, 100:191] = src[381:390, 100:191]

    # Front central buckle & hanging leather strap (exclude red cloth background)
    sr = src[375:410, 40:57]
    dr = dst[375:410, 40:57]
    r = sr[:, :, 0].astype(np.int16)
    g = sr[:, :, 1].astype(np.int16)
    mask = (r - g) < 35
    dr[mask] = sr[mask]
    dst[375:410, 40:57] = dr

    return Image.fromarray(dst, mode='RGBA')


def clean_heir_teal_near_belt(heir_im):
    """Paint any remaining dark teal-blue cloth pixels around the Heir's curved
    gold waist belt (y=408..424) crimson without touching the gold belt or trim."""
    arr = np.array(heir_im, dtype=np.uint8)
    sub = arr[408:425, 0:196]
    r = sub[:, :, 0].astype(np.int16)
    g = sub[:, :, 1].astype(np.int16)
    b = sub[:, :, 2].astype(np.int16)
    is_teal = (b > r + 15) & (b > 30)
    sub[is_teal, 0] = 152
    sub[is_teal, 1] = 21
    sub[is_teal, 2] = 23
    arr[408:425, 0:196] = sub
    return Image.fromarray(arr, mode='RGBA')


def recolor_heir_plume_white(heir_im):
    """Recolor the green peacock feather plume (x=200..268, y=42..118) to a clean shaded white feather."""
    arr = np.array(heir_im, dtype=np.float32)
    sub = arr[42:118, 200:268]
    r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    # Keep pure white background around feather untouched; shift darker greenish feather pixels to shaded silver-white
    is_not_bg = ~((r > 235) & (g > 235) & (b > 235))
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    # Lift mid/dark green feather barbs to soft off-white while keeping central dark shaft contrast
    new_v = np.clip(lum * 1.45 + 95, 115, 240)
    sub[is_not_bg, 0] = new_v[is_not_bg]
    sub[is_not_bg, 1] = np.clip(new_v[is_not_bg] - 2, 112, 238)
    sub[is_not_bg, 2] = np.clip(new_v[is_not_bg] - 8, 105, 232)
    arr[42:118, 200:268] = sub
    return Image.fromarray(arr.astype(np.uint8), mode='RGBA')


def paste_eagle_shaded(im, eagle, center_xy, max_wh, brightness=0.84, multiply_cloth=False):
    e = tone_down_eagle(eagle, brightness)
    ew, eh = e.size
    s = min(max_wh[0] / ew, max_wh[1] / eh)
    nw, nh = max(1, int(ew * s)), max(1, int(eh * s))
    er = e.resize((nw, nh), Image.LANCZOS)
    cx, cy = center_xy
    x0, y0 = cx - nw // 2, cy - nh // 2
    if not multiply_cloth:
        im.paste(er, (x0, y0), er)
        return im

    # Subtle multiply with underlying fabric luminance so woven cloth grain & folds show through
    base_arr = np.array(im, dtype=np.float32)
    region = base_arr[y0:y0 + nh, x0:x0 + nw]
    e_arr = np.array(er, dtype=np.float32)
    alpha = (e_arr[:, :, 3:4] / 255.0)
    base_lum = (0.299 * region[:, :, 0] + 0.587 * region[:, :, 1] + 0.114 * region[:, :, 2])
    mean_lum = max(float(np.mean(base_lum)), 1.0)
    # Normalized fold/grain modulation centered at 1.0, clamped softly
    grain = np.clip(base_lum / mean_lum, 0.72, 1.18)[:, :, None]
    e_rgb = np.clip(e_arr[:, :, :3] * grain, 0, 235)
    region[:, :, :3] = e_rgb * alpha + region[:, :, :3] * (1.0 - alpha)
    base_arr[y0:y0 + nh, x0:x0 + nw] = region
    return Image.fromarray(base_arr.astype(np.uint8), mode='RGBA')


def clean_faction_logo_stratpage():
    """Re-paste FACTION_LOGO_POLAND (75x75 at (0, 300)) from FoC stratpage_05.tga crop (75, 0, 150, 75)
    with a tighter circular alpha mask (radius 32.5, centered at 37.5,37.5, 1px anti-aliased edge)
    across all 7 cultures to remove the square border artifact."""
    foc_path = f'{FC}/data/ui/northern_european/interface/stratpage_05.tga'
    foc_im = Image.open(foc_path).convert('RGBA')
    logo = foc_im.crop((75, 0, 150, 75))
    logo_arr = np.array(logo, dtype=np.uint8)

    y_grid, x_grid = np.ogrid[:75, :75]
    dist = np.sqrt((x_grid - 37.0) ** 2 + (y_grid - 37.0) ** 2)
    # Radius 32.5 with 1px smooth anti-aliased edge
    circle_alpha = np.clip((33.0 - dist) * 255.0, 0, 255).astype(np.uint8)
    logo_arr[:, :, 3] = np.minimum(logo_arr[:, :, 3], circle_alpha)
    clean_logo = Image.fromarray(logo_arr, mode='RGBA')
    clean_logo.save(f'{SC}/poland_logo_clean.png')

    cultures = [
        'eastern_european', 'greek', 'mediterranean',
        'middle_eastern', 'northern_european', 'slavic', 'southern_european',
    ]
    empty = Image.new('RGBA', (75, 75), (0, 0, 0, 0))
    for c in cultures:
        p = f'{TS}/data/ui/{c}/interface/stratpage_02.tga'
        if not os.path.exists(p):
            print(f'WARN: missing {p}')
            continue
        atlas = Image.open(p).convert('RGBA')
        atlas.paste(empty, (0, 300))
        atlas.paste(clean_logo, (0, 300), clean_logo)
        atlas.save(p, compression='tga_rle')
        print(f'Cleaned FACTION_LOGO_POLAND in {p}')


def main():
    eagle_clean = load_user_eagle()

    # 1) Fix campaign banner (symbols4.tga bottom-right quadrant = standard_index 15!)
    fix_symbols4_banner(eagle_clean)

    # 2) Clean square border off FACTION_LOGO_POLAND in stratpage_02.tga (all 7 cultures)
    clean_faction_logo_stratpage()

    # 3) Build refined 1345 Polish strat textures
    ts_leader = Image.open(f'{TS}/data/models_strat/Agents/bohemia/textures/boh_general_5_leader.tga').convert('RGBA')
    ts_heir = Image.open(f'{TS}/data/models_strat/Agents/bohemia/textures/boh_general_4_heir.tga').convert('RGBA')
    ts_noble = Image.open(f'{TS}/data/models_strat/Agents/bohemia/textures/boh_general_3_noble.tga').convert('RGBA')

    # --- A) KING (authentic textured crimson cape from boh_general_4_heir + cloth-blended Piast eagle) ---
    king = copy_textured_crimson_cape(ts_leader, ts_heir)
    king = paste_eagle_shaded(king, eagle_clean, (88, 148), (78, 92), brightness=0.84, multiply_cloth=True)
    king = apply_surcoat_crimson(king, 0, 310, 96, 423, parted_white=False, preserve_belt=True)
    king = apply_surcoat_crimson(king, 96, 310, 196, 423, parted_white=False, preserve_belt=True)
    king = paste_eagle_shaded(king, eagle_clean, (48, 372), (46, 52), brightness=0.84)
    king = paste_eagle_shaded(king, eagle_clean, (144, 372), (46, 52), brightness=0.84)

    # --- B) HEIR (Piast eagle, smaller & toned down, clean collar/knees, WHITE plume!) ---
    heir = recolor_heir_plume_white(ts_heir)
    heir = apply_surcoat_crimson(heir, 0, 310, 96, 423, parted_white=False, preserve_belt=True)
    heir = apply_surcoat_crimson(heir, 96, 310, 196, 423, parted_white=False, preserve_belt=True)
    heir = clean_heir_teal_near_belt(heir)
    heir = paste_eagle_shaded(heir, eagle_clean, (48, 372), (46, 52), brightness=0.84)
    heir = paste_eagle_shaded(heir, eagle_clean, (144, 372), (46, 52), brightness=0.84)

    # --- C) GENERIC NOBLE (NO Piast eagle — Polish red & white faction colors only, clean collar/knees/specks!) ---
    noble = apply_surcoat_crimson(ts_noble, 0, 310, 96, 425, parted_white=True, preserve_belt=False)
    noble = apply_surcoat_crimson(noble, 96, 310, 196, 425, parted_white=True, preserve_belt=False)
    noble = restore_noble_belt(noble, ts_noble)

    dst = f'{TS}/data/models_strat/Agents/poland/textures'
    os.makedirs(dst, exist_ok=True)
    for name, img in (
        ('pol_general_5_leader_ts', king),
        ('pol_general_4_heir_ts', heir),
        ('pol_general_3_noble_ts', noble),
    ):
        img.save(f'{dst}/{name}.tga')
        img.save(f'{SC}/{name}_v5.png')
        print(f'Saved {name}.tga + v5 preview')


if __name__ == '__main__':
    main()
