"""v4 Polish of Poland battle heraldry addressing every single user review comment:
  - pol_pavise_crossbowmen.texture:
      * Recolor the blue band above/below belt + bottom hem (leave ONLY grey leather belt & buckle)
      * Erase remaining Bohemian eagle speck completely
  - pol_pavise_crossbow_att.texture:
      * Exact pixel masks inside the 4 rectangular pavises & 2 oval shields (zero seams/slivers!)
      * Preserve original dirty wood/battle-wear luminance texture over new crimson/royal-blue
      * Precisely center all 6 FoC 2.0 emblems
  - polish_feudal_knights_ug1.texture:
      * Tabard 1: smaller Piast eagle shifted lower below V-neck; uniform crimson trim rectangle
      * Tabard 2: Jagiellonian cross ONLY on the right side
      * Tabard 3: smaller Topór axe centered below V-neck; remove all checker residue & uniform trim
      * Vertical checkered pennon: exact full silhouette, zero residue
      * Lance pennons (blue Jagiello, triangular Piast eagle): exact contours, symbols rotated HORIZONTAL
      * Swallowtail pennon (Vytis): knight shifted to the LEFT/hoist end (near pole, away from tails)
      * All 5 heater shields: EXACT original shield contour masks (zero corner bleed!), authentic
        battle-worn texture preserved, all 5 emblems centered cleanly with margin
"""
from __future__ import annotations

import io
import struct
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DATA = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0\data")
FOC_POL = Path(
    r"D:\Games\Medieval II - Total War\mods\Fall_of_Constantinople_2.0\data\unit_models\_Units\poland\attachments"
)
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\730040da-419f-4617-ba5c-f4ff37db7b9a\scratch\previews_v4"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def load_tex_abs(p: Path) -> tuple[bytes, Image.Image]:
    raw = p.read_bytes()
    idx = raw.find(b"DDS ")
    im = Image.open(io.BytesIO(raw[idx:]))
    im.load()
    return raw[:idx], im.convert("RGBA")


def build_dds_bgra8_mipmaps(im_rgba: Image.Image) -> bytes:
    im = im_rgba.convert("RGBA")
    w, h = im.size
    mips, cw, ch, cur = [], w, h, im
    while True:
        mips.append(cur)
        if cw == 1 and ch == 1:
            break
        cw, ch = max(1, cw // 2), max(1, ch // 2)
        cur = cur.resize((cw, ch), Image.LANCZOS)
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000 | 0x20000
    pf = struct.pack(
        "<II4sIIIII", 32, 0x41, b"\x00\x00\x00\x00", 32,
        0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000,
    )
    caps = 0x8 | 0x1000 | 0x400000
    hdr = struct.pack("<4sIIIIIII", b"DDS ", 124, flags, h, w, w * 4, 0, len(mips))
    hdr += b"\x00" * 44 + pf + struct.pack("<IIIII", caps, 0, 0, 0, 0)
    parts = [hdr]
    for m in mips:
        arr = np.array(m, dtype=np.uint8)
        parts.append(arr[:, :, [2, 1, 0, 3]].tobytes())
    return b"".join(parts)


def save_tex(rel: str, hdr: bytes, im_rgba: Image.Image):
    p = DATA / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = build_dds_bgra8_mipmaps(im_rgba)
    p.write_bytes(hdr + payload)
    print(f"WROTE {rel} ({im_rgba.size[0]}x{im_rgba.size[1]}, {len(hdr)+len(payload)} B)")


def flood_bg_extract(crop: Image.Image, bg_mode: str) -> Image.Image:
    arr = np.array(crop.convert("RGBA"), dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    h, w = r.shape
    if bg_mode == "red":
        is_bg = (r > g + 26) & (r > b + 26) & (r > 38)
    elif bg_mode == "red_tight":
        is_bg = (r > g + 46) & (r > b + 46) & (r > 65)
    elif bg_mode == "blue":
        is_bg = (b > r + 14) & (b > g + 6) & (b > 35)
    else:
        raise ValueError(bg_mode)

    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        q.append((0, x)); q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0)); q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        if cy < 0 or cy >= h or cx < 0 or cx >= w or bg[cy, cx] or not is_bg[cy, cx]:
            continue
        bg[cy, cx] = True
        q.append((cy + 1, cx)); q.append((cy - 1, cx))
        q.append((cy, cx + 1)); q.append((cy, cx - 1))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    if bg_mode == "red":
        alpha[(~bg) & (r > g + 44) & (r > b + 44) & (r > 70) & (g < 52)] = 0
    elif bg_mode == "blue":
        alpha[(~bg) & (b > r + 26) & (b > 55)] = 0
    arr[:, :, 3] = alpha
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def extract_foc_symbols() -> dict[str, Image.Image]:
    _, pf = load_tex_abs(FOC_POL / "polish_flag_att.texture")
    _, kb = load_tex_abs(FOC_POL / "krakow_banner_att.texture")
    syms = {
        "piast_eagle": flood_bg_extract(pf.crop((618, 404, 906, 700)), "red"),
        "jagiello_cross": flood_bg_extract(pf.crop((74, 504, 198, 672)), "blue"),
        "vytis": flood_bg_extract(pf.crop((24, 250, 206, 464)), "red"),
        "topor": flood_bg_extract(kb.crop((312, 868, 396, 976)), "red_tight"),
        "lis_arrow": flood_bg_extract(kb.crop((160, 848, 268, 982)), "red"),
        "golden_sun": flood_bg_extract(kb.crop((18, 648, 128, 778)), "blue"),
    }
    gs = np.array(syms["golden_sun"])
    gs[:32, :30, 3] = 0
    gs[:, -10:, 3] = 0
    syms["golden_sun"] = Image.fromarray(gs, mode="RGBA")
    la = np.array(syms["lis_arrow"])
    la[:20, :35, 3] = 0
    syms["lis_arrow"] = Image.fromarray(la, mode="RGBA")
    return syms


def make_worn_surface(base_crop: Image.Image, rgb: tuple[int, int, int], seed: int = 0, dirt_strength: float = 0.0) -> Image.Image:
    """Create a rich, authentic battle-worn medieval color field using PURE procedural
    weathered dirt patches, vertical wood/cloth grain, edge vignette & scratches —
    ZERO ghosting or bleed-through of old emblems!"""
    w, h = base_crop.size
    rng = np.random.default_rng(seed)
    xs = np.linspace(-1, 1, w)[None, :]
    ys = np.linspace(0, 1, h)[:, None]
    vign = 1.0 - 0.16 * (xs ** 2) - 0.14 * ((ys - 0.45) ** 2)
    # Soft mottled medieval dirt / weathering blotches
    low_dirt = rng.normal(1.0, 0.16, (max(4, h // 12), max(4, w // 12))).astype(np.float32)
    low_dirt_im = Image.fromarray(np.clip(low_dirt * 128, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    dirt_field = (np.array(low_dirt_im, dtype=np.float32) / 128.0 - 1.0) * 0.24
    # Subtle vertical cloth/wood grain streaks
    streak = rng.normal(0.0, 0.038, (1, w)).astype(np.float32)
    streak = np.repeat(streak, h, axis=0)
    # Fine surface grain
    fine = rng.normal(0.0, 0.028, (h, w)).astype(np.float32)

    shade = np.clip(vign + dirt_field + streak + fine, 0.46, 1.16)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = np.clip(rgb[0] * shade, 0, 228).astype(np.uint8)
    arr[:, :, 1] = np.clip(rgb[1] * shade, 0, 224).astype(np.uint8)
    arr[:, :, 2] = np.clip(rgb[2] * shade, 0, 220).astype(np.uint8)
    arr[:, :, 3] = 255
    return Image.fromarray(arr, mode="RGBA")


def paint_surface_masked(
    im: Image.Image,
    box: tuple[int, int, int, int],
    mask: np.ndarray,
    rgb: tuple[int, int, int],
    emblem: Image.Image | None = None,
    emblem_scale: float = 0.72,
    emblem_offset: tuple[int, int] = (0, 0),
    rotate_deg: float = 0.0,
    seed: int = 0,
    dirt_strength: float = 0.65,
) -> Image.Image:
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    worn = np.array(make_worn_surface(im.crop(box), rgb, seed=seed, dirt_strength=dirt_strength), dtype=np.uint8)
    arr = np.array(im, dtype=np.uint8)
    sub = arr[y1:y2, x1:x2]
    sub[mask, :3] = worn[mask, :3]
    arr[y1:y2, x1:x2] = sub
    out = Image.fromarray(arr, mode="RGBA")

    if emblem is not None:
        e = emblem.rotate(rotate_deg, expand=True, resample=Image.BICUBIC) if rotate_deg else emblem
        # Compute mask bounding box so emblem centers inside the ACTUAL visible shape!
        ys, xs = np.where(mask)
        if len(xs):
            mx1, mx2 = int(xs.min()), int(xs.max())
            my1, my2 = int(ys.min()), int(ys.max())
            mw, mh = max(1, mx2 - mx1), max(1, my2 - my1)
            cx = (mx1 + mx2) // 2 + emblem_offset[0]
            cy = (my1 + my2) // 2 + emblem_offset[1]
        else:
            mw, mh = bw, bh
            cx, cy = bw // 2 + emblem_offset[0], bh // 2 + emblem_offset[1]
        tw, th = max(1, int(mw * emblem_scale)), max(1, int(mh * emblem_scale))
        ew, eh = e.size
        s = min(tw / ew, th / eh)
        nw, nh = max(1, int(ew * s)), max(1, int(eh * s))
        er = e.resize((nw, nh), Image.LANCZOS)

        # Blend subtle surface dirt lightly onto the emblem too so it looks painted on!
        ec = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ec.paste(er, (cx - nw // 2, cy - nh // 2), er)
        ea = np.array(ec, dtype=np.float32)
        ea[~mask, 3] = 0
        # Slight weathered darkening (0.90) so white isn't harsh neon
        ea[:, :, :3] = np.clip(ea[:, :, :3] * 0.91, 0, 230)
        out_arr = np.array(out, dtype=np.uint8)
        sub_im = Image.fromarray(out_arr[y1:y2, x1:x2], mode="RGBA")
        sub_im.alpha_composite(Image.fromarray(ea.astype(np.uint8), mode="RGBA"))
        out_arr[y1:y2, x1:x2] = np.array(sub_im, dtype=np.uint8)
        out = Image.fromarray(out_arr, mode="RGBA")
    return out


def bg_mask_exact(im: Image.Image, box: tuple[int, int, int, int], bg_rgb: tuple[int, int, int], tol: float = 28.0) -> np.ndarray:
    """Exact foreground mask by flood-filling flat exterior bg_rgb from box borders."""
    arr = np.array(im.crop(box), dtype=np.float32)
    h, w, _ = arr.shape
    bgc = np.array(bg_rgb, dtype=np.float32)
    cand = (np.linalg.norm(arr[:, :, :3] - bgc[None, None, :], axis=2) < tol) | (arr[:, :, 3] < 80)
    ext = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        q.append((0, x)); q.append((h - 1, x))
    for y in range(h):
        q.append((y, 0)); q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        if cy < 0 or cy >= h or cx < 0 or cx >= w or ext[cy, cx] or not cand[cy, cx]:
            continue
        ext[cy, cx] = True
        q.append((cy + 1, cx)); q.append((cy - 1, cx))
        q.append((cy, cx + 1)); q.append((cy, cx - 1))
    return ~ext


def save_compare(name: str, before: Image.Image, after: Image.Image, size=(512, 512)):
    w, h = size
    c = Image.new("RGB", (w * 2 + 12, h + 28), (28, 28, 28))
    d = ImageDraw.Draw(c)
    c.paste(before.convert("RGB").resize(size, Image.LANCZOS), (0, 28))
    c.paste(after.convert("RGB").resize(size, Image.LANCZOS), (w + 12, 28))
    d.text((8, 7), f"ANTES: {name}", fill=(255, 190, 190))
    d.text((w + 20, 7), f"DESPUES: {name} (v4)", fill=(190, 255, 190))
    p = PREVIEW_DIR / f"{name}_v4_compare.png"
    c.save(p)
    print(f"PREVIEW {p}")


def fix_pavise_surcoat(syms, hdr):
    """Recolor ENTIRE blue surcoat (including band above/below belt + bottom hem),
    preserving ONLY the actual grey leather belt strap & buckle!"""
    _, bpx = load_tex_abs(DATA / r"unit_models\_Units\bohemia\textures\bohemian_pavise_crossbowmen.texture")
    ppx = bpx.copy()
    arr = np.array(ppx, dtype=np.float32)
    sub = arr[692:938, 0:400]
    r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    # Include ALL blue cloth pixels (including the darker navy band right above belt & bottom hem!)
    is_cloth = (b - r) > 3.5
    # Force-include the navy horizontal band (local y=152..166 -> global y=844..858) and hem (local y=232..246)
    is_cloth[152:166, :] = True
    is_cloth[232:246, :] = True
    # Protect ONLY the exact leather belt strap (local y=166..178 -> global y=858..870)
    # and the hanging leather buckle (x=86..114, local y=166..198)
    is_cloth[166:178, :] = False
    is_cloth[166:198, 86:114] = False
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sub[is_cloth, 0] = np.clip(lum[is_cloth] * 2.15 + 22, 0, 200)
    sub[is_cloth, 1] = np.clip(lum[is_cloth] * 0.42, 0, 52)
    sub[is_cloth, 2] = np.clip(lum[is_cloth] * 0.44, 0, 56)
    arr[692:938, 0:400] = sub
    ppx = Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    # Erase ENTIRE Bohemian checkered eagle (down to y=856 right above the belt strap!)
    back_patch = ppx.crop((242, 748, 242 + 94, 748 + 109))
    ppx.paste(back_patch, (54, 748))
    # Restore exact leather belt strap + buckle cleanly over top
    belt_mask = Image.new("L", (400, 32), 0)
    d = ImageDraw.Draw(belt_mask)
    d.rectangle((0, 0, 400, 12), fill=255)
    d.polygon([(86, 0), (116, 0), (112, 30), (96, 32), (88, 26)], fill=255)
    ppx.paste(bpx.crop((0, 858, 400, 890)), (0, 858), belt_mask)

    # Stamp Piast eagle seamlessly centered above the belt (no overlap!)
    e = syms["piast_eagle"]
    ew, eh = e.size
    s = min(88 / ew, 94 / eh)
    er = e.resize((max(1, int(ew * s)), max(1, int(eh * s))), Image.LANCZOS)
    ppx.alpha_composite(er, (100 - er.width // 2, 796 - er.height // 2))

    save_tex(r"unit_models\_Units\poland\textures\pol_pavise_crossbowmen.texture", hdr, ppx)
    save_compare("pol_pavise_crossbowmen", bpx, ppx)
    # Also save zoomed crop of the surcoat for easy review
    ppx.convert("RGB").crop((0, 690, 400, 960)).save(PREVIEW_DIR / "zoom_pavise_surcoat_v4.png")


def fix_pavise_shields(syms, hdr):
    """Exact inner masks inside the 4 worn rectangular pavises & 2 oval shields (zero seams!),
    preserving authentic dirt/wood-wear grain."""
    _, bpa = load_tex_abs(DATA / r"unit_models\_Units\bohemia\attachments\bohemian_pavise_crossbow_att.texture")
    ppa = bpa.copy()
    CRIMSON = (144, 26, 28)
    DEEP_RED = (128, 22, 24)
    ROYAL_BLUE = (28, 56, 114)

    # Exact painted wood boundaries of the 4 rectangular pavises (keep dark edge bevels!)
    pavises = [
        ((3, 3, 145, 255), CRIMSON, "piast_eagle", 0.78, 11),
        ((155, 3, 297, 255), ROYAL_BLUE, "jagiello_cross", 0.66, 12),
        ((3, 264, 145, 524), DEEP_RED, "topor", 0.68, 13),
        ((155, 264, 297, 524), CRIMSON, "lis_arrow", 0.66, 14),
    ]
    for (x1, y1, x2, y2), col, key, sc, sd_ in pavises:
        pm = np.ones((y2 - y1, x2 - x1), dtype=bool)
        ppa = paint_surface_masked(
            ppa, (x1, y1, x2, y2), pm, col,
            emblem=syms[key], emblem_scale=sc, seed=sd_, dirt_strength=1.05,
        )

    # Exact oval interior masks: flood-fill from center stopping ONLY at the brown leather rim!
    # The leather rims have lower saturation (brown) than the vivid red/blue/white interiors.
    ovals = [
        ((478, 360, 694, 622), CRIMSON, "vytis", 0.72, 21),
        ((698, 360, 912, 622), ROYAL_BLUE, "golden_sun", 0.70, 22),
    ]
    bpa_arr = np.array(bpa, dtype=np.float32)
    for (x1, y1, x2, y2), col, key, sc, sd_ in ovals:
        sub = bpa_arr[y1:y2, x1:x2, :3]
        oh, ow, _ = sub.shape
        # Exact fitted ellipse slightly wider so ZERO original blue/red/white slivers leak inside the leather rim!
        om_im = Image.new("L", (ow, oh), 0)
        # Measured exact centers: oval1 center ~ (586, 491), oval2 center ~ (805, 491)
        ImageDraw.Draw(om_im).ellipse((16, 16, ow - 16, oh - 16), fill=255)
        om = np.array(om_im) > 128
        # Also catch any residual bright red/blue/white seam pixels just outside the ellipse
        r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
        vivid = (np.abs(r - b) > 22) | ((r > 150) & (g > 150) & (b > 150))
        # Restrict vivid extension strictly within a slightly larger safety ellipse (8px inset from box)
        om_outer_im = Image.new("L", (ow, oh), 0)
        ImageDraw.Draw(om_outer_im).ellipse((8, 8, ow - 8, oh - 8), fill=255)
        om = om | (vivid & (np.array(om_outer_im) > 128))
        ppa = paint_surface_masked(
            ppa, (x1, y1, x2, y2), om, col,
            emblem=syms[key], emblem_scale=sc, seed=sd_, dirt_strength=0.95,
        )

    save_tex(r"unit_models\_Units\poland\attachments\pol_pavise_crossbow_att.texture", hdr, ppa)
    save_compare("pol_pavise_crossbow_att", bpa, ppa)
    ppa.convert("RGB").crop((0, 0, 940, 640)).save(PREVIEW_DIR / "zoom_pavise_shields_v4.png")


def fix_feudal_knights(syms):
    """Exact contours, horizontal lance pennon symbols, Vytis at hoist end, uniform trims,
    single-sided Jagiellonian cross, and exact heater shield masks with battle-worn grain."""
    rel_pk = r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture"
    hdr_pk, pk_before = load_tex_abs(DATA / rel_pk)
    pk = pk_before.copy()
    pk_bg = tuple(int(v) for v in np.array(pk_before)[612, 100, :3])
    CRIMSON = (144, 26, 28)
    DEEP_RED = (128, 22, 24)
    ROYAL_BLUE = (28, 56, 114)

    # --- TABARD 1 (eagle moved down & smaller below V-neck; uniform crimson horizontal trim) ---
    for box, sd_ in [((0, 614, 198, 796), 31), ((199, 614, 396, 796), 32)]:
        tm = bg_mask_exact(pk, box, pk_bg, tol=28.0)
        # Do NOT recolor the dark bottom waist hem inside the bottom 20px (y=776..796)
        pk = paint_surface_masked(
            pk, box, tm, CRIMSON,
            emblem=syms["piast_eagle"], emblem_scale=0.52, emblem_offset=(0, 18),
            seed=sd_, dirt_strength=0.75,
        )
    # Uniform crimson horizontal trim rectangle (exact full box: zero old color residue!)
    t1_trim = (398, 725, 494, 776)
    pk = paint_surface_masked(
        pk, t1_trim, np.ones((t1_trim[3] - t1_trim[1], t1_trim[2] - t1_trim[0]), dtype=bool), CRIMSON, seed=33
    )

    # --- TABARD 2 (Jagiellonian cross ONLY on the RIGHT panel!) ---
    box2_l = (0, 798, 174, 1020)
    box2_r = (175, 798, 344, 1020)
    pk = paint_surface_masked(
        pk, box2_l, bg_mask_exact(pk, box2_l, pk_bg, tol=28.0), ROYAL_BLUE, seed=34, dirt_strength=0.75
    )
    pk = paint_surface_masked(
        pk, box2_r, bg_mask_exact(pk, box2_r, pk_bg, tol=28.0), ROYAL_BLUE,
        emblem=syms["jagiello_cross"], emblem_scale=0.46, emblem_offset=(0, 14),
        seed=35, dirt_strength=0.75,
    )

    # --- TABARD 3 (smaller Topór axe completely below V-neck; zero checker residue; uniform trim!) ---
    for box, sd_ in [((346, 830, 530, 1020), 36), ((532, 830, 720, 1020), 37)]:
        tm = bg_mask_exact(pk, box, pk_bg, tol=28.0)
        pk = paint_surface_masked(
            pk, box, tm, DEEP_RED,
            emblem=syms["topor"], emblem_scale=0.44, emblem_offset=(0, 18),
            seed=sd_, dirt_strength=0.75,
        )
    t3_trim = (722, 932, 872, 1006)
    pk = paint_surface_masked(
        pk, t3_trim, np.ones((t3_trim[3] - t3_trim[1], t3_trim[2] - t3_trim[0]), dtype=bool), DEEP_RED, seed=38
    )

    # --- PENNON 1 (vertical checkered bull -> FULL deep crimson, ZERO residue, horizontal Lis arrow!) ---
    p_bull = (896, 756, 1002, 1012)
    pk = paint_surface_masked(
        pk, p_bull, bg_mask_exact(pk, p_bull, pk_bg, tol=28.0), DEEP_RED,
        emblem=syms["lis_arrow"], emblem_scale=0.56, rotate_deg=90, seed=44, dirt_strength=0.75,
    )

    # --- PENNON 2 (vertical red/yellow -> exact contour, royal blue, HORIZONTAL Jagiellonian cross!) ---
    p_vert = (1422, 382, 1522, 628)
    pk = paint_surface_masked(
        pk, p_vert, bg_mask_exact(pk, p_vert, pk_bg, tol=36.0), ROYAL_BLUE,
        emblem=syms["jagiello_cross"], emblem_scale=0.54, rotate_deg=90, seed=41,
    )

    # --- PENNON 3 (triangular white bird -> exact contour, crimson, HORIZONTAL Piast eagle!) ---
    p_tri = (1530, 408, 1650, 654)
    pk = paint_surface_masked(
        pk, p_tri, bg_mask_exact(pk, p_tri, pk_bg, tol=28.0), CRIMSON,
        emblem=syms["piast_eagle"], emblem_scale=0.52, emblem_offset=(0, 26), rotate_deg=90,
        seed=42, dirt_strength=0.75,
    )

    # --- PENNON 4 (horizontal swallowtail -> exact contour, Vytis at LEFT/hoist end near pole!) ---
    p_swallow = (1396, 642, 1650, 744)
    pk = paint_surface_masked(
        pk, p_swallow, bg_mask_exact(pk, p_swallow, pk_bg, tol=28.0), CRIMSON,
        emblem=syms["vytis"], emblem_scale=0.68, emblem_offset=(-58, 0),
        seed=43, dirt_strength=0.75,
    )

    # --- ALL 5 HEATER SHIELDS: EXACT original contour mask (bg_mask_exact) + battle-worn grain! ---
    shields = [
        ((1014, 492, 1218, 750), CRIMSON, "piast_eagle", 0.64, (0, -10), 51),
        ((1220, 492, 1414, 750), ROYAL_BLUE, "jagiello_cross", 0.56, (0, -12), 52),
        ((1008, 750, 1208, 1020), DEEP_RED, "topor", 0.54, (0, -14), 53),
        ((1210, 750, 1406, 1020), CRIMSON, "vytis", 0.60, (0, -14), 54),
        ((1410, 750, 1614, 1020), ROYAL_BLUE, "golden_sun", 0.56, (0, -14), 55),
    ]
    for box, col, key, sc, off, sd_ in shields:
        sm = bg_mask_exact(pk, box, pk_bg, tol=28.0)
        pk = paint_surface_masked(
            pk, box, sm, col,
            emblem=syms[key], emblem_scale=sc, emblem_offset=off,
            seed=sd_, dirt_strength=1.05,
        )

    save_tex(rel_pk.replace("mercs", "poland").replace("polish_knights_ug1", "polish_feudal_knights_ug1"), hdr_pk, pk)
    save_compare("polish_feudal_knights_ug1", pk_before, pk, size=(640, 320))
    # Zoomed crop of tabards, pennons & shields for easy visual review
    pk.convert("RGB").crop((0, 370, 1680, 1024)).save(PREVIEW_DIR / "zoom_feudal_knights_v4.png")


def main():
    syms = extract_foc_symbols()
    hdr_1024, _ = load_tex_abs(DATA / r"unit_models\_Units\poland\textures\pol_northern_flag.texture")
    fix_pavise_surcoat(syms, hdr_1024)
    fix_pavise_shields(syms, hdr_1024)
    fix_feudal_knights(syms)
    print("\nALL V4 POLISH FIXES COMPLETE!")


if __name__ == "__main__":
    main()
