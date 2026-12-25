"""Craft Polish 1345 heraldic battle textures for:
  - General (hun_general): pol_general.texture + pol_general_att.texture
  - King (hun_king):       pol_king.texture    + pol_king_att.texture
  - Heir (eur_heir):       pol_heir.texture    + pol_heir_att.texture

Shields on attachments (5 top heater shields + 1 bottom-left shield + 4 banner panels):
  - Shield 1: Piast Eagle (crimson)
  - Shield 2: Jagiellonian Cross (royal blue)
  - Shield 3: Topor (deep crimson)
  - Shield 4: Vytis / Pogonia (crimson)
  - Shield 5: Piast Eagle (crimson)  [replaces flecha de Lis per user request]
  - Bottom shield + 4 banner panels: Polish/Lithuanian heraldry (zero Hungarian/Bohemian/Bavarian)

Wires '6 poland' in battle_models.modeldb for hun_general, hun_king, and eur_heir,
verifies 985/985 models cleanly, and exports PNG previews.
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import rebuild_poland_heraldry_v5 as v5
import final_poland_polish_v6 as v6

DATA = v5.DATA
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\1f047494-9e68-4d53-a5bc-054033aba1ed\scratch\previews"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

CRIMSON = (144, 26, 28)
DEEP_RED = (128, 22, 24)
ROYAL_BLUE = (28, 56, 114)


def dark_bg_fg_mask(
    arr: np.ndarray,
    box: tuple[int, int, int, int],
    seeds_abs: list[tuple[int, int]],
    dark_thresh: float = 34.0,
) -> np.ndarray:
    """4-connected foreground mask inside box stopping at dark/black background pixels."""
    x1, y1, x2, y2 = box
    sub = arr[y1:y2, x1:x2, :3].astype(np.float32)
    h, w, _ = sub.shape
    lum = 0.299 * sub[:, :, 0] + 0.587 * sub[:, :, 1] + 0.114 * sub[:, :, 2]
    is_fg = (lum > dark_thresh) | (sub.max(axis=2) > dark_thresh + 10.0)
    vis = np.zeros((h, w), dtype=bool)
    q = deque()
    for sx, sy in seeds_abs:
        lx, ly = sx - x1, sy - y1
        if 0 <= lx < w and 0 <= ly < h and is_fg[ly, lx] and not vis[ly, lx]:
            vis[ly, lx] = True
            q.append((ly, lx))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and is_fg[ny, nx] and not vis[ny, nx]:
                vis[ny, nx] = True
                q.append((ny, nx))
    return vis


def stamp_emblem_modulated(
    base_im: Image.Image,
    emblem: Image.Image,
    center: tuple[int, int],
    max_size: tuple[int, int],
    brightness: float = 0.88,
    fold_strength: float = 0.30,
) -> Image.Image:
    """Stamp an RGBA emblem centered at `center`, subtly modulated by the underlying fabric luminance."""
    out = base_im.copy()
    ew, eh = emblem.size
    s = min(max_size[0] / ew, max_size[1] / eh)
    nw, nh = max(1, int(ew * s)), max(1, int(eh * s))
    er = emblem.resize((nw, nh), Image.LANCZOS)

    x0 = center[0] - nw // 2
    y0 = center[1] - nh // 2
    e_arr = np.array(er, dtype=np.float32)
    b_arr = np.array(out.crop((x0, y0, x0 + nw, y0 + nh)), dtype=np.float32)

    b_lum = 0.299 * b_arr[:, :, 0] + 0.587 * b_arr[:, :, 1] + 0.114 * b_arr[:, :, 2]
    med = max(25.0, float(np.median(b_lum)))
    mod = np.clip((b_lum / med) * fold_strength + (1.0 - fold_strength), 0.68, 1.12)
    e_arr[:, :, :3] = np.clip(e_arr[:, :, :3] * brightness * mod[:, :, None], 0, 232)

    er_mod = Image.fromarray(e_arr.astype(np.uint8), mode="RGBA")
    out.alpha_composite(er_mod, (x0, y0))
    return out


def craft_pol_general(syms: dict[str, Image.Image]):
    """Craft pol_general.texture from hungarian_shadow_general.texture (hun_general UV).
    Replaces Hungarian Árpád stripes + double cross on upper tabard with crimson cloth + Piast Eagle,
    strictly protecting the chainmail collars and studded leather belt."""
    hdr, hg = v5.load_tex_abs(DATA / r"unit_models\_units\hungary\textures\hungarian_shadow_general.texture")
    orig_arr = np.array(hg, dtype=np.uint8)
    out = hg.copy()

    # Paint upper tabard region (x=0..446, y=380..568) with rich weathered crimson
    box = (0, 380, 446, 568)
    yy, xx = np.mgrid[380:568, 0:446]
    # Tight ellipses around the two semicircular chainmail collars
    c1 = ((xx - 114.0) / 100.0) ** 2 + ((yy - 358.0) / 68.0) ** 2 <= 1.0
    c2 = ((xx - 338.0) / 80.0) ** 2 + ((yy - 364.0) / 74.0) ** 2 <= 1.0
    sub_rgb = orig_arr[380:568, 0:446, :3].astype(np.float32)
    # Chainmail is neutral grey/silver (low chroma); protect ONLY neutral pixels inside the collar ellipses
    chroma = sub_rgb.max(axis=2) - sub_rgb.min(axis=2)
    is_chain = (c1 | c2) & (chroma < 24.0)
    # Also protect the solid core of each collar so dark chainmail shadow links stay intact
    c1_core = ((xx - 114.0) / 92.0) ** 2 + ((yy - 356.0) / 60.0) ** 2 <= 1.0
    c2_core = ((xx - 338.0) / 72.0) ** 2 + ((yy - 362.0) / 66.0) ** 2 <= 1.0
    collar_mask = is_chain | c1_core | c2_core
    mask = ~collar_mask

    out = v5.paint_island(out, box, mask, CRIMSON, seed=301)

    # Stamp crowned Piast Eagle on front chest (cx=118, cy=495) and back (cx=338, cy=498)
    out = stamp_emblem_modulated(out, syms["piast_eagle"], (118, 495), (110, 114), brightness=0.88)
    out = stamp_emblem_modulated(out, syms["piast_eagle"], (338, 498), (110, 114), brightness=0.88)

    # Restore exact chainmail collar pixels cleanly on top
    out_arr = np.array(out, dtype=np.uint8)
    out_arr[380:568, 0:446][collar_mask] = orig_arr[380:568, 0:446][collar_mask]
    out = Image.fromarray(out_arr, mode="RGBA")

    v5.save_tex(r"unit_models\_Units\poland\textures\pol_general.texture", hdr, out)
    return out


def craft_pol_king_and_heir(syms: dict[str, Image.Image]):
    """Craft pol_king.texture (from boh_king.texture) and pol_heir.texture (from boh_heir.texture).
    - King: crimson royal cape (from boh_heir) + large crowned Piast Eagle + crimson tabard with Piast Eagle.
    - Heir: plain crimson royal cape + crimson tabard with crowned Piast Eagle (keeping heir's peacock crest)."""
    hdr_k, bk = v5.load_tex_abs(DATA / r"unit_models\_units\eur_king\textures\boh_king.texture")
    hdr_h, bh = v5.load_tex_abs(DATA / r"unit_models\_units\eur_king\textures\boh_heir.texture")

    # 1. Build clean crimson tabard (front panel erased using clean back panel velvet from boh_king)
    king = bk.copy()
    # Copy crimson cape from boh_heir (x=0..340, y=0..582) — exact same UV & gold braided trim!
    king.paste(bh.crop((0, 0, 340, 582)), (0, 0))
    # Fix crown UV bug inherited from boh_king.texture (which had a face/hair pasted over the crown band)
    # by restoring the clean golden crown band & arches from boh_heir.texture (identical to hun_king.texture)
    king.paste(bh.crop((428, 796, 838, 1024)), (428, 796))
    # Stamp large regal Piast Eagle on the King's crimson cape
    king = stamp_emblem_modulated(king, syms["piast_eagle"], (174, 265), (210, 225), brightness=0.90, fold_strength=0.28)

    # Erase Bohemian lion on King's front crimson tabard using clean crimson velvet from back panel
    # Back clean cloth: (218, 670, 362, 810) -> paste over front lion area (24, 670, 168, 810)
    clean_patch = bk.crop((218, 670, 362, 810))
    # Feather mask so patch blends invisibly into surrounding crimson folds
    pm = Image.new("L", clean_patch.size, 0)
    ImageDraw.Draw(pm).rounded_rectangle((6, 4, clean_patch.width - 6, clean_patch.height - 4), radius=14, fill=255)
    # Simple 3x3 box blur for soft edges
    pm_arr = np.array(pm, dtype=np.float32)
    for _ in range(3):
        pm_arr = (
            np.pad(pm_arr, 1, mode="edge")[:-2, :-2]
            + np.pad(pm_arr, 1, mode="edge")[:-2, 1:-1]
            + np.pad(pm_arr, 1, mode="edge")[:-2, 2:]
            + np.pad(pm_arr, 1, mode="edge")[1:-1, :-2]
            + pm_arr
            + np.pad(pm_arr, 1, mode="edge")[1:-1, 2:]
            + np.pad(pm_arr, 1, mode="edge")[2:, :-2]
            + np.pad(pm_arr, 1, mode="edge")[2:, 1:-1]
            + np.pad(pm_arr, 1, mode="edge")[2:, 2:]
        ) / 9.0
    # Exclude black background outside tabard silhouette
    bk_front = np.array(bk.crop((24, 670, 168, 810)), dtype=np.float32)
    is_dark_bg = (bk_front[:, :, 0] < 24) & (bk_front[:, :, 1] < 24) & (bk_front[:, :, 2] < 24)
    pm_arr[is_dark_bg] = 0
    king.paste(clean_patch, (24, 670), Image.fromarray(pm_arr.astype(np.uint8), mode="L"))

    # Stamp crowned Piast Eagle cleanly on King's crimson front tabard
    king = stamp_emblem_modulated(king, syms["piast_eagle"], (96, 730), (108, 114), brightness=0.90)

    # 2. Heir: keep boh_heir's plain crimson cape, peacock feathers, crown, and armor,
    #    and use the clean crimson Piast-eagle tabard from `king` (x=0..392, y=600..865)!
    heir = bh.copy()
    heir.paste(king.crop((0, 600, 392, 865)), (0, 600))

    v5.save_tex(r"unit_models\_Units\poland\textures\pol_king.texture", hdr_k, king)
    v5.save_tex(r"unit_models\_Units\poland\textures\pol_heir.texture", hdr_h, heir)
    return king, heir


def craft_attachment(
    src_rel: str,
    dst_rel: str,
    syms: dict[str, Image.Image],
    seed_offset: int = 0,
) -> Image.Image:
    """Paint Polish heraldic shields (5 top heater shields + 1 bottom-left shield)
    and 4 bottom banner/cloth panels on the shared eur_king/hun_king attachment UV."""
    hdr, base = v5.load_tex_abs(DATA / src_rel)
    orig_arr = np.array(base, dtype=np.uint8)
    out = base.copy()

    # Build one razor-sharp canonical heater-shield silhouette from boh_king_att Shield 1 (solid crimson on black)
    # and apply it cleanly to all 5 top heater shields (immune to black heraldry like Hohenstaufen lions / lozenges!)
    _, bka_ref = v5.load_tex_abs(DATA / r"unit_models\_units\eur_king\attachments\boh_king_att.texture")
    bka_arr = np.array(bka_ref, dtype=np.uint8)
    s1_box = (4, 490, 188, 750)
    m_canon = dark_bg_fg_mask(bka_arr, s1_box, [(94, 600)], dark_thresh=24.0)
    for c in range(m_canon.shape[1]):
        ys = np.where(m_canon[:, c])[0]
        if len(ys) >= 2:
            m_canon[ys[0]:ys[-1] + 1, c] = True
    canon_im = Image.fromarray((m_canon.astype(np.uint8) * 255), mode="L")

    # 5 Top Heater Shields (exact boxes in global 1024x1024 coords):
    # Shield 1: Piast Eagle | Shield 2: Jagiellonian Cross | Shield 3: Topor
    # Shield 4: Vytis       | Shield 5: Piast Eagle (replaces flecha de Lis!)
    top_shields = [
        ((4, 490, 188, 750), CRIMSON, "piast_eagle", 0.72, (96, 608), 401),
        ((186, 494, 362, 748), ROYAL_BLUE, "jagiello_cross", 0.62, (274, 608), 402),
        ((362, 496, 538, 748), DEEP_RED, "topor", 0.60, (450, 610), 403),
        ((538, 496, 714, 748), CRIMSON, "vytis", 0.66, (626, 610), 404),
        ((714, 496, 890, 748), CRIMSON, "piast_eagle", 0.72, (802, 610), 405),
    ]
    # Clear any dark/yellow remnants right behind shields 2..5 before stamping canonical silhouette
    out_arr = np.array(out, dtype=np.uint8)
    out_arr[492:752, 186:892, :3] = 10
    out = Image.fromarray(out_arr, mode="RGBA")

    for box, col, key, sc, ctr, sd_ in top_shields:
        bw, bh = box[2] - box[0], box[3] - box[1]
        m = np.array(canon_im.resize((bw, bh), Image.BILINEAR)) > 110
        out = v5.paint_island(
            out, box, m, col,
            emblem=syms[key], emblem_scale=sc, emblem_center_abs=ctr, seed=sd_ + seed_offset,
        )
        out = v6.apply_shield_patina(out, box, m, seed=sd_ + 50 + seed_offset, intensity=0.85)

    # Bottom-left heater shield #6 (x=4..184, y=750..1018) — protect diagonal wooden piece on right!
    b_s6 = (4, 750, 184, 1018)
    s6_arr = orig_arr.copy()
    for y in range(750, 1018):
        x_cut = int(196 - (y - 750) * (46.0 / 268.0))
        s6_arr[y, min(1024, max(0, x_cut)):, :3] = 0
    m6 = dark_bg_fg_mask(s6_arr, b_s6, [(90, 860)], dark_thresh=26.0)
    for c in range(m6.shape[1]):
        ys = np.where(m6[:, c])[0]
        if len(ys) >= 2:
            m6[ys[0]:ys[-1] + 1, c] = True
    out = v5.paint_island(
        out, b_s6, m6, CRIMSON,
        emblem=syms["piast_eagle"], emblem_scale=0.68, emblem_center_abs=(94, 875), seed=406 + seed_offset,
    )
    out = v6.apply_shield_patina(out, b_s6, m6, seed=456 + seed_offset, intensity=0.85)

    # 4 Bottom rectangular banner/cloth panels (x=256..982, y=756..1024)
    # Keep wooden piece (x < 256) and right sword blade (x >= 982) 100% untouched!
    bottom_panels = [
        ((256, 756, 428, 1024), CRIMSON, "piast_eagle", 0.68, 411),
        ((428, 756, 602, 1024), ROYAL_BLUE, "jagiello_cross", 0.58, 412),
        ((602, 756, 778, 1024), DEEP_RED, "topor", 0.58, 413),
        ((778, 756, 980, 1024), CRIMSON, "vytis", 0.64, 414),
    ]
    for box, col, key, sc, sd_ in bottom_panels:
        pm = np.ones((box[3] - box[1], box[2] - box[0]), dtype=bool)
        out = v5.paint_island(out, box, pm, col, emblem=syms[key], emblem_scale=sc, seed=sd_ + seed_offset)
        out = v6.apply_shield_patina(out, box, pm, seed=sd_ + 50 + seed_offset, intensity=0.75)

    v5.save_tex(dst_rel, hdr, out)
    return out


def update_modeldb():
    """Point '6 poland' in hun_general, hun_king, and eur_heir to the new Polish textures."""
    db_path = DATA / "unit_models/battle_models.modeldb"
    raw = db_path.read_text(encoding="latin-1")
    n = len(raw); pos = 0

    def ws():
        nonlocal pos
        while pos < n and raw[pos] in " \t\r\n": pos += 1
    def rt():
        nonlocal pos
        ws(); s = pos
        while pos < n and raw[pos] not in " \t\r\n": pos += 1
        return raw[s:pos]
    def ri(): return int(rt())
    def rs_span():
        nonlocal pos
        ws(); st = pos; l = ri()
        if l == 0: return "", st, pos
        assert raw[pos] == " "
        pos += 1; s = raw[pos:pos+l]; pos += l
        return s, st, pos
    def rs(): return rs_span()[0]
    def fmt(s: str) -> str: return f"{len(s)} {s}" if s else "0"

    UPDATES = {
        "hun_general": (
            "unit_models/_Units/poland/textures/pol_general.texture",
            "unit_models/_Units/poland/attachments/pol_general_att.texture",
        ),
        "hun_king": (
            "unit_models/_Units/poland/textures/pol_king.texture",
            "unit_models/_Units/poland/attachments/pol_king_att.texture",
        ),
        "eur_heir": (
            "unit_models/_Units/poland/textures/pol_heir.texture",
            "unit_models/_Units/poland/attachments/pol_heir_att.texture",
        ),
    }
    for mn, (d, a) in UPDATES.items():
        assert (DATA / d).exists(), f"Missing {d}"
        assert (DATA / a).exists(), f"Missing {a}"

    assert rs() == "serialization::archive"
    for _ in range(5): ri()
    nm = ri(); ri(); ri()
    assert rs() == "blank"
    for _ in range(39): ri()

    edits = []
    for _ in range(1, nm):
        mn = rs(); ri(); nl = ri()
        for _ in range(nl): rs(); rt()
        nt = ri()
        trows = [(rs_span(), rs_span(), rs_span(), rs_span()) for _ in range(nt)]
        na = ri()
        arows = [(rs_span(), rs_span(), rs_span(), ri()) for _ in range(na)]
        ns = ri()
        for _ in range(ns):
            rs(); rs(); rs()
            for _ in range(ri()): rs()
            for _ in range(ri()): rs()
        for _ in range(7): rt()

        if mn in UPDATES:
            nd, na_ = UPDATES[mn]
            th = [r for r in trows if r[0][0] == "poland"][0]
            ah = [r for r in arows if r[0][0] == "poland"][0]
            edits.append((th[1][1], th[1][2], fmt(nd)))
            edits.append((ah[1][1], ah[1][2], fmt(na_)))

    new_raw = raw
    for s, e, rep in sorted(edits, key=lambda x: x[0], reverse=True):
        new_raw = new_raw[:s] + rep + new_raw[e:]
    db_path.write_text(new_raw, encoding="latin-1")

    # Strict full re-parse verification
    raw2 = db_path.read_text(encoding="latin-1")
    n2 = len(raw2); p2 = 0
    def ws2():
        nonlocal p2
        while p2 < n2 and raw2[p2] in " \t\r\n": p2 += 1
    def rt2():
        nonlocal p2
        ws2(); s = p2
        while p2 < n2 and raw2[p2] not in " \t\r\n": p2 += 1
        return raw2[s:p2]
    def ri2(): return int(rt2())
    def rs2():
        nonlocal p2
        l = ri2()
        if l == 0: return ""
        assert raw2[p2] == " "
        p2 += 1; s = raw2[p2:p2+l]; p2 += l; return s

    assert rs2() == "serialization::archive"
    for _ in range(5): ri2()
    nm2 = ri2(); ri2(); ri2()
    assert rs2() == "blank"
    for _ in range(39): ri2()
    for _ in range(1, nm2):
        mn = rs2(); ri2(); nl = ri2()
        for _ in range(nl): rs2(); rt2()
        nt = ri2(); tf = [(rs2(), rs2(), rs2(), rs2()) for _ in range(nt)]
        na = ri2(); af = [(rs2(), rs2(), rs2(), ri2()) for _ in range(na)]
        ns = ri2()
        for _ in range(ns):
            rs2(); rs2(); rs2()
            for _ in range(ri2()): rs2()
            for _ in range(ri2()): rs2()
        for _ in range(7): rt2()
        if mn in UPDATES:
            pt = [x for x in tf if x[0] == "poland"][0][1]
            pa = [x for x in af if x[0] == "poland"][0][1]
            print(f"MODELDB OK [{mn}]: tex={pt} | att={pa}")
    ws2()
    assert p2 == n2, f"Trailing bytes: {n2 - p2}"
    print(f"VERIFIED {nm2}/{nm2} models cleanly (0 trailing bytes)!")


def save_previews(gen, king, heir, king_att):
    # Sheet 1: 3 bodies side-by-side (General, King, Heir)
    w, h = 440, 440
    s1 = Image.new("RGB", (w * 3 + 32, h + 36), (25, 25, 25))
    d1 = ImageDraw.Draw(s1)
    for i, (lbl, im) in enumerate([
        ("General (pol_general.texture)", gen),
        ("Rey (pol_king.texture)", king),
        ("Heredero (pol_heir.texture)", heir),
    ]):
        s1.paste(im.convert("RGB").resize((w, h), Image.LANCZOS), (8 + i * (w + 8), 28))
        d1.text((8 + i * (w + 8), 8), lbl, fill=(180, 245, 180))
    s1.save(PREVIEW_DIR / "poland_royal_bodies.png")

    # Sheet 2: Zoomed attachment shields & banners (shared across general/king/heir)
    king_att.convert("RGB").crop((0, 480, 1024, 1024)).save(PREVIEW_DIR / "poland_royal_shields_att.png")
    # Sheet 3: Zoomed tabard of General + Cape & Tabard of King
    z = Image.new("RGB", (512 + 512 + 24, 512 + 36), (25, 25, 25))
    dz = ImageDraw.Draw(z)
    z.paste(gen.convert("RGB").crop((0, 350, 460, 760)).resize((512, 456), Image.LANCZOS), (8, 36))
    dz.text((8, 10), "Zoom tabardo General (pol_general)", fill=(180, 245, 180))
    z.paste(king.convert("RGB").crop((0, 0, 420, 860)).resize((250, 512), Image.LANCZOS), (528, 28))
    dz.text((528, 10), "Zoom Rey", fill=(180, 245, 180))
    z.paste(heir.convert("RGB").crop((0, 0, 420, 860)).resize((250, 512), Image.LANCZOS), (786, 28))
    dz.text((786, 10), "Zoom Heredero", fill=(180, 245, 180))
    z.save(PREVIEW_DIR / "poland_royal_zoom.png")
    print("SAVED previews: poland_royal_bodies.png, poland_royal_shields_att.png, poland_royal_zoom.png")


def main():
    syms = v5.extract_foc_symbols()
    gen = craft_pol_general(syms)
    king, heir = craft_pol_king_and_heir(syms)
    gen_att = craft_attachment(
        r"unit_models\_units\eur_king\attachments\hun_king_S_att.texture",
        r"unit_models\_Units\poland\attachments\pol_general_att.texture",
        syms, seed_offset=0,
    )
    king_att = craft_attachment(
        r"unit_models\_units\eur_king\attachments\boh_king_att.texture",
        r"unit_models\_Units\poland\attachments\pol_king_att.texture",
        syms, seed_offset=10,
    )
    heir_att = craft_attachment(
        r"unit_models\_units\eur_king\attachments\boh_heir_att.texture",
        r"unit_models\_Units\poland\attachments\pol_heir_att.texture",
        syms, seed_offset=20,
    )
    update_modeldb()
    save_previews(gen, king, heir, king_att)
    print("\nALL POLAND ROYAL BATTLE TEXTURES COMPLETE!")


if __name__ == "__main__":
    main()
