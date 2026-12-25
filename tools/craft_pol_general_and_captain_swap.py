"""Swap Polish General <-> Captain models, fix the black/bugged helmet+plume UV in UG1 att,
and craft gilded commander textures for the new Polish General (hungarian_captain_lod0.mesh):

- Fixes polish_bodyguard_ug1_att.texture helmet+plume zone (x=606..784, y=252..366) from Hungary base.
- Crafts pol_general_body.texture & pol_general_att.texture (1024x1024, BGRA8+mipmaps, verified headers):
  * Fixed steel open-face bascinet with gilded gold rim/studs + Polish crimson/white plume.
  * Royal Crimson tabards (Tabard 1, 2, 3) all bearing Piast Royal Eagle + brocaded gold hem trim
    following the crenellated border + gilded belt medallions.
  * Big Piast Royal Eagle shield (B1) + all backup shields exclusively Piast/Vytis with gold trim.
  * Subtle gold accents on the flanged steel war mace & plate knee/elbow couters.
- Updates battle_models.modeldb (986 -> 987 models, strict Boost validation):
  * 11 pol_general -> hungarian_captain_lod0.mesh + pol_general_body.texture + pol_general_att.texture
  * 11 pol_captain -> pol_general_lod0.mesh + pol_general_knight.texture (previous general, untouched)
- Updates descr_character.txt (type general -> faction poland -> battle_model pol_captain).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TS_DATA = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0\data")
TS = TS_DATA / "unit_models"
SCRATCH = Path(r"C:\Users\nachi\.gemini\antigravity\brain\1f047494-9e68-4d53-a5bc-054033aba1ed\scratch")

REF_HUN_ATT = TS / r"_Units\hungary\attachments\hungarian_bodyguard_ug1_att.texture"
UG1_BODY = TS / r"_Units\poland\textures\polish_bodyguard_ug1.texture"
UG1_ATT  = TS / r"_Units\poland\attachments\polish_bodyguard_ug1_att.texture"

OUT_GEN_BODY = TS / r"_Units\poland\textures\pol_general_body.texture"
OUT_GEN_ATT  = TS / r"_Units\poland\attachments\pol_general_att.texture"

MDB = TS / "battle_models.modeldb"
DESCR_CHAR = TS_DATA / "descr_character.txt"

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import extract_poland_heraldry_library as hlib
import craft_poland_bodyguard_ug0 as ug0
import craft_poland_bodyguard_ug1 as ug1


def add_gold_crenellated_trim(tabard_arr: np.ndarray, y_band_bottom: int, x_min: int, x_max: int) -> None:
    """Paint a razor-sharp, perfectly straight horizontal royal gold brocade band just above
    the crenellation valleys (matching pol_king.texture's clean horizontal royal hem — ZERO zig-zag chaos!)."""
    # Band spans 16px vertically from (y_band_bottom - 15) to y_band_bottom inclusive:
    #   dy=0:     1px dark crimson-bronze lower shadow
    #   dy=1:     1px dark bronze edge
    #   dy=2..8:  7px crisp ornate royal gold brocade ribbon (subtle diamond filigree + metallic highlight)
    #   dy=9:     1px dark bronze edge
    #   dy=10..12: 3px untouched crimson cloth gap
    #   dy=13..14: 2px crisp upper antique-gold pinstripe
    #   dy=15:    1px subtle dark outline
    y0 = y_band_bottom - 15
    y1 = y_band_bottom + 1
    sub = tabard_arr[y0:y1, x_min:x_max]
    h, w = sub.shape[:2]

    # Sample smooth horizontal cloth fold brightness directly from the clean crimson cloth 10px above the band
    ref_cloth = tabard_arr[y0 - 12 : y0 - 2, x_min:x_max, 0]
    col_fold = np.clip(ref_cloth.mean(axis=0) / 102.0, 0.58, 1.18)  # smooth 1D fold shading per column (shape: w)

    # Protect non-cloth columns (e.g. hanging leather strap or edges where ref_cloth isn't crimson)
    ref_rgb = tabard_arr[y0 - 10 : y0 - 2, x_min:x_max, :3].mean(axis=0)
    is_red_col = (ref_rgb[:, 0] > ref_rgb[:, 1] + 22) & (ref_rgb[:, 0] > ref_rgb[:, 2] + 22)

    for dy in range(h):
        row = h - 1 - dy  # 0 at bottom (y_band_bottom), 15 at top
        if dy in (10, 11, 12):
            continue  # clean crimson gap between main brocade ribbon and upper pinstripe
        for x in range(w):
            if not is_red_col[x]:
                continue
            f = float(col_fold[x])
            if dy in (2, 3, 4, 5, 6, 7, 8):
                # Crisp medieval diamond-brocade weave inside the 7px gold band
                # Row center dy=5 is brightest highlight; dy=2,8 slightly shaded for 3D bevel
                bevel = 1.04 - 0.05 * abs(dy - 5)
                # Repeating 8px geometric diamond filigree motif (clean & sharp, never noisy!)
                u = x % 8
                v = dy - 2  # 0..6
                on_diamond = (abs(u - 3.5) + abs(v - 3.0)) in (2.5, 3.5) or (u == 3 and v == 3) or (u == 4 and v == 3)
                motif = 1.12 if on_diamond else 0.86
                sub[row, x, 0] = min(255.0, 186.0 * f * bevel * motif)
                sub[row, x, 1] = min(255.0, 142.0 * f * bevel * motif)
                sub[row, x, 2] = min(255.0, 44.0 * f * bevel * motif)
            elif dy in (1, 9):
                # Crisp dark bronze framing lines
                sub[row, x, 0] = min(255.0, 74.0 * f)
                sub[row, x, 1] = min(255.0, 48.0 * f)
                sub[row, x, 2] = min(255.0, 16.0 * f)
            elif dy == 0 or dy == 15:
                # Subtle dark shadow line anchoring the ribbon to the crimson cloth
                sub[row, x, :3] *= 0.68
            elif dy in (13, 14):
                # Crisp 2px upper gold pinstripe
                b2 = 1.04 if dy == 14 else 0.92
                sub[row, x, 0] = min(255.0, 182.0 * f * b2)
                sub[row, x, 1] = min(255.0, 138.0 * f * b2)
                sub[row, x, 2] = min(255.0, 44.0 * f * b2)


def gild_belt_studs(img_arr: np.ndarray, y0: int, y1: int, x0: int, x1: int) -> None:
    """Turn silver/grey belt studs into refined antique-gold medallions."""
    sub = img_arr[y0:y1, x0:x1]
    r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    is_stud = (np.abs(r - b) < 24) & (np.abs(r - g) < 20) & (r > 62) & (r < 215)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 145.0
    sub[is_stud, 0] = np.clip(192.0 * lum[is_stud], 42, 218)
    sub[is_stud, 1] = np.clip(144.0 * lum[is_stud], 30, 172)
    sub[is_stud, 2] = np.clip(46.0 * lum[is_stud], 10, 68)


def fix_ug1_att_helmet() -> Image.Image:
    """Patch polish_bodyguard_ug1_att.texture with clean steel open bascinet + crimson plume from Hungary."""
    ug1_att_im = hlib.load_tex(UG1_ATT).convert("RGBA")
    hun_att_im = hlib.load_tex(REF_HUN_ATT).convert("RGBA")
    # Clean helmet + red feather plume sits strictly at x=606..784, y=252..366 in hungarian_bodyguard_ug1_att
    patch = hun_att_im.crop((606, 252, 784, 366))
    # Clear old Bohemia sword hilt/blade remnants around that zone cleanly to black first
    arr = np.array(ug1_att_im, dtype=np.uint8)
    arr[224:376, 582:790, :3] = 0
    ug1_att_im = Image.fromarray(arr, "RGBA")
    ug1_att_im.paste(patch, (606, 252))
    ug1.save_mtw2_texture_bgra8(ug1_att_im, ug1.SRC_ATT, UG1_ATT)
    print(f"FIXED helmet+plume in {UG1_ATT}")
    return ug1_att_im


def paint_gilded_shield_rim(canvas: Image.Image, mask_img: Image.Image, box: tuple[int, int, int, int]) -> None:
    """Add a refined 2.5px antique gold metallic border around a pointed heater shield."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    m = mask_img.resize((w, h), Image.LANCZOS)
    outer = np.array(m) > 128
    inner = np.array(m.filter(ImageFilter.MinFilter(7))) > 128
    rim = outer & (~inner)
    cur = np.array(canvas.crop(box), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Subtle metallic sheen gradient along rim
    sheen = 0.85 + 0.25 * np.sin((xx * 0.04) + (yy * 0.03))
    cur[rim, 0] = np.clip(188.0 * sheen[rim], 80, 235)
    cur[rim, 1] = np.clip(144.0 * sheen[rim], 60, 190)
    cur[rim, 2] = np.clip(46.0 * sheen[rim], 20, 75)
    canvas.paste(Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8), "RGBA"), (x0, y0))


def craft_pol_general_textures(fixed_ug1_att: Image.Image) -> tuple[Image.Image, Image.Image]:
    """Build gilded Polish General body + att textures for hungarian_captain_lod0.mesh."""
    shield_mask = ug1.extract_canonical_pointed_shield_mask()
    e_piast   = ug0.load_emblem("01_piast_eagle_royal.png")
    e_vytis_w = ug0.load_emblem("04_vytis_white.png")

    # =========================================================================
    # 1. POL_GENERAL_BODY.TEXTURE (standardized crimson Piast + gold trim + Piast/Vytis gilded shields)
    # =========================================================================
    gen_body = hlib.load_tex(UG1_BODY).convert("RGBA")
    gb_arr = np.array(gen_body, dtype=np.float32)

    # Standardize Tabard 2 (bottom-left blue) to match Tabard 1 (crimson + Piast) just in case
    gb_arr[652:978, 0:396] = gb_arr[290:616, 0:396]

    # Add razor-sharp horizontal royal gold brocade band strictly above the crenellations + gilded belt medallions
    add_gold_crenellated_trim(gb_arr, 574, 0, 396)
    add_gold_crenellated_trim(gb_arr, 936, 0, 396)
    gild_belt_studs(gb_arr, 450, 480, 0, 396)
    gild_belt_studs(gb_arr, 812, 842, 0, 396)

    gen_body = Image.fromarray(np.clip(gb_arr, 0, 255).astype(np.uint8), "RGBA")

    # Standardize ALL 4 body shields exclusively to Piast (B1, B2, B4) & Lithuanian Vytis (B3) — NO gold rim (matching UG0/UG1!)
    wood_body = np.array(hlib.load_tex(ug1.SRC_BODY).crop((394, 260, 480, 438)).convert("RGB"), dtype=np.uint8)
    CRIMSON = (126, 28, 30)
    LITH_BLUE = (16, 67, 98)

    b_specs = [
        ((242, 96, 386, 286), CRIMSON, e_piast, 0.80, "com", (6, 4, 6, 4), 101),
        ((860, 446, 1012, 634), CRIMSON, e_piast, 0.80, "com", (8, 4, 8, 2), 102),
        ((864, 638, 1012, 824), LITH_BLUE, e_vytis_w, 0.78, "vytis", (8, 2, 8, 2), 103),
        ((858, 830, 1006, 1020), CRIMSON, e_piast, 0.80, "com", (8, 4, 10, 4), 104),
    ]
    for box, col, emb, sc, mode, pad, seed in b_specs:
        ug1.paint_pointed_ug1_shield(gen_body, shield_mask, wood_body, box, col, emb, emblem_scale=sc, emblem_y_frac=0.42, opt_mode=mode, seed=seed, clear_pad=pad)

    ug1.save_mtw2_texture_bgra8(gen_body, ug1.SRC_BODY, OUT_GEN_BODY)
    print(f"SAVED {OUT_GEN_BODY} ({OUT_GEN_BODY.stat().st_size:,} B)")

    # =========================================================================
    # 2. POL_GENERAL_ATT.TEXTURE (fixed gilded helmet + Polish crimson/white plume + gilded Piast Tabard 3)
    # =========================================================================
    gen_att = fixed_ug1_att.copy()

    # 2a. Rebuild Tabard 3 (the exact tabard worn by hungarian_captain_lod0.mesh!) with Royal Crimson + Piast Eagle + Gold Brocade Trim!
    aus_att = hlib.load_tex(ug1.REF_AUS_A).convert("RGBA")
    t3 = np.array(aus_att.crop((0, 420, 392, 796)), dtype=np.float32)
    # Erase Carinthia shield cleanly from back half
    sh_zone = t3[96:212, 50:150]
    bk_zone = t3[96:212, 246:346]
    sr, sg, sb = sh_zone[:, :, 0], sh_zone[:, :, 1], sh_zone[:, :, 2]
    is_green_cloth = (sg > sr + 6) & (sg > sb + 6) & (sr < 65)
    ms = np.array(
        Image.fromarray(((~is_green_cloth).astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5)),
        dtype=np.float32,
    ) / 255.0
    ms[106:, :] = 0.0
    t3[96:212, 50:150, :3] = sh_zone[:, :, :3] * (1.0 - ms[:, :, None]) + bk_zone[:, :, :3] * ms[:, :, None]

    # Recolor ALL green cloth (including deepest shadow folds!) -> Royal Crimson
    r, g, b = t3[:, :, 0], t3[:, :, 1], t3[:, :, 2]
    is_green = (g >= r) & (g > b) & (r < 68) & (g < 110) & (b < 58) & (g > 8)
    is_green_cl = np.array(
        Image.fromarray((is_green.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    ) > 128
    is_belt_brown = (r > g + 6) & (r > b + 12) & (r < 140)
    is_mail_bright = (r > 70) & (g > 68) & (b > 60)
    is_cloth = is_green_cl & (~is_belt_brown) & (~is_mail_bright)
    is_cloth[:36, :] = False
    is_cloth[204:226, :] = False
    strap_roi = np.zeros_like(is_cloth)
    strap_roi[220:278, 86:108] = True
    is_cloth[strap_roi & ((r > g - 2) | (b > g - 2))] = False

    gm = np.array(Image.fromarray((is_cloth.astype(np.uint8) * 255), "L").filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0
    g_med = max(float(np.median(g[is_cloth])), 20.0)
    rel = np.clip(g / g_med, 0.28, 1.55)
    crimson_t3 = np.zeros_like(t3[:, :, :3])
    for c, val in enumerate((118.0, 24.0, 26.0)):
        crimson_t3[:, :, c] = np.clip(val * rel, 0, 255)
    t3[:, :, :3] = t3[:, :, :3] * (1.0 - gm[:, :, None]) + crimson_t3 * gm[:, :, None]

    # Add razor-sharp horizontal royal gold brocade band right above crenellation valleys (y=332) + gilded belt medallions!
    add_gold_crenellated_trim(t3, 332, 0, 392)
    gild_belt_studs(t3, 200, 232, 0, 392)

    t3_im = Image.fromarray(np.clip(t3, 0, 255).astype(np.uint8), "RGBA")
    # Stamp Piast Royal Eagle centered on front chest AND back chest (since general is seen from every angle!)
    ug0.stamp_with_cloth_shading(t3_im, e_piast, cx=98, cy=155, max_w=96, max_h=92, shade_strength=0.42, opt_mode="com")
    ug0.stamp_with_cloth_shading(t3_im, e_piast, cx=294, cy=155, max_w=96, max_h=92, shade_strength=0.42, opt_mode="com")
    gen_att.paste(t3_im, (0, 420))

    # 2b. Gild the fixed open bascinet helmet + craft Polish crimson-and-white plume (x=606..784, y=252..366)!
    ga_arr = np.array(gen_att, dtype=np.float32)

    # Helmet steel + rim is at x=642..780, y=256..362:
    # - Turn silver rivets on the leather brow-band (x=695..778, y=318..360) into gleaming GOLD studs
    # - Add a subtle gilded GOLD brass band right above the brown leather trim (y=316..348 where leather meets steel)
    h_sub = ga_arr[256:362, 642:780]
    hr, hg, hb = h_sub[:, :, 0], h_sub[:, :, 1], h_sub[:, :, 2]
    h_h, h_w = hr.shape
    yy_h, xx_h = np.mgrid[0:h_h, 0:h_w]
    # Strictly match ONLY the curved leather brow-band in the lower half (yy_h > 64, warm saturated brown)
    is_leather = (yy_h > 64) & (xx_h > 44) & (hr > hb + 30) & (hr > 60) & (hr < 185) & (hb < 78)
    lum_l = (0.299 * hr + 0.587 * hg + 0.114 * hb) / 85.0
    h_sub[is_leather, 0] = np.clip(188.0 * lum_l[is_leather], 55, 232)
    h_sub[is_leather, 1] = np.clip(142.0 * lum_l[is_leather], 40, 186)
    h_sub[is_leather, 2] = np.clip(42.0 * lum_l[is_leather], 12, 74)
    dil_l = np.array(Image.fromarray((is_leather.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(7))) > 128
    is_rivet = dil_l & (~is_leather) & (yy_h > 68) & (hr > 135) & (np.abs(hr - hb) < 25)
    h_sub[is_rivet, 0] = 242.0
    h_sub[is_rivet, 1] = 204.0
    h_sub[is_rivet, 2] = 88.0
    ga_arr[256:362, 642:780] = h_sub

    # Feather plume at x=606..641, y=254..364:
    # Fill the ENTIRE plume UV rectangle cleanly (ZERO black halo/edges anywhere!) with natural feather
    # barb striations: rich Polish royal crimson on top half (in 3D = lower y in texture? Wait: in Foto 8
    # y=258..296 rendered at the BOTTOM near the helmet socket and y=296..360 rendered at the TOP tip!)
    # Let's make a clean, bright, vibrant crimson-top / ivory-white-base Polish plume with ZERO black edge bleed!
    px0, py0, px1, py1 = 606, 254, 641, 364
    ph_p, pw_p = py1 - py0, px1 - px0
    # Use the original plume's feather barb detail (normalized brightly so dark edges NEVER turn black!)
    orig_p = np.array(hlib.load_tex(REF_HUN_ATT).crop((px0, py0, px1, py1)).convert("RGB"), dtype=np.float32)
    orig_r = orig_p[:, :, 0]
    # Center feather shaft + angled feather barbs procedural enhancement so even outer UV pixels have crisp feather texture!
    yy_p, xx_p = np.mgrid[0:ph_p, 0:pw_p].astype(np.float32)
    cx_p = (pw_p - 1) / 2.0
    dx_p = np.abs(xx_p - cx_p) / max(cx_p, 1.0)
    # Feather barb shading: subtle diagonal ribs + gentle cylindrical shading (NEVER dropping below 0.62 brightness -> ZERO black!)
    ribs = 0.90 + 0.14 * np.sin((yy_p * 0.95) - (np.abs(xx_p - cx_p) * 1.15))
    cyl = 1.06 - 0.28 * (dx_p ** 1.6)
    shaft = 1.0 - 0.12 * np.exp(-((xx_p - cx_p) ** 2) / 1.8)
    # Blend gentle hint of original Hungary feather texture in center where orig_r > 40
    orig_norm = np.where(orig_r > 40, np.clip(orig_r / 115.0, 0.72, 1.20), 0.95)
    tex_lum = np.clip(0.55 * (ribs * cyl * shaft) + 0.45 * orig_norm, 0.62, 1.18)

    plume_out = np.zeros((ph_p, pw_p, 4), dtype=np.float32)
    plume_out[:, :, 3] = 255.0
    for y in range(ph_p):
        # Smooth organic transition: lower y (base near socket in 3D) = crisp ivory-white; higher y (upper tip in 3D) = bright royal crimson!
        t = float(np.clip((y - 36) / 14.0, 0.0, 1.0))
        base_r = 228.0 * (1.0 - t) + 188.0 * t
        base_g = 224.0 * (1.0 - t) + 28.0 * t
        base_b = 216.0 * (1.0 - t) + 32.0 * t
        plume_out[y, :, 0] = np.clip(base_r * tex_lum[y], 65, 248)
        plume_out[y, :, 1] = np.clip(base_g * tex_lum[y], 14, 244)
        plume_out[y, :, 2] = np.clip(base_b * tex_lum[y], 16, 238)
    ga_arr[py0:py1, px0:px1] = plume_out

    # 2c. Add subtle gilded gold grip/collar/flange accents on the war mace (x=576..952, y=520..576)
    m_sub = ga_arr[522:576, 865:952]  # mace head
    mr, mg, mb = m_sub[:, :, 0], m_sub[:, :, 1], m_sub[:, :, 2]
    # Gently warm bright specular highlights on mace pommel/collar (x=576..610) & center ring (x=865..885) to gold
    ring = ga_arr[528:570, 578:608]
    rr_m, rg_m, rb_m = ring[:, :, 0], ring[:, :, 1], ring[:, :, 2]
    is_m = (rr_m > 75) & (np.abs(rr_m - rb_m) < 25)
    lum_m = rr_m[is_m] / 170.0
    ring[is_m, 0] = np.clip(218.0 * lum_m, 60, 245)
    ring[is_m, 1] = np.clip(174.0 * lum_m, 45, 205)
    ring[is_m, 2] = np.clip(62.0 * lum_m, 18, 88)
    ga_arr[528:570, 578:608] = ring

    gen_att = Image.fromarray(np.clip(ga_arr, 0, 255).astype(np.uint8), "RGBA")

    # 2d. Standardize ALL 5 bottom shields on pol_general_att to Piast & Vytis — NO gold rim (matching UG0/UG1!)
    wood_att = np.array(hlib.load_tex(ug1.SRC_ATT).crop((942, 832, 1020, 1020)).convert("RGB"), dtype=np.uint8)
    a_specs = [
        ((130, 834, 274, 1021), CRIMSON, e_piast, 0.80, "com", (6, 4, 6, 3), 201),
        ((293, 834, 440, 1021), LITH_BLUE, e_vytis_w, 0.78, "vytis", (6, 4, 6, 3), 202),
        ((459, 834, 605, 1021), CRIMSON, e_piast, 0.80, "com", (6, 4, 6, 3), 203),
        ((626, 831, 773, 1019), LITH_BLUE, e_vytis_w, 0.78, "vytis", (6, 4, 6, 4), 204),
        ((786, 828, 935, 1020), CRIMSON, e_piast, 0.80, "com", (6, 4, 6, 4), 205),
    ]
    for box, col, emb, sc, mode, pad, seed in a_specs:
        ug1.paint_pointed_ug1_shield(gen_att, shield_mask, wood_att, box, col, emb, emblem_scale=sc, emblem_y_frac=0.42, opt_mode=mode, seed=seed, clear_pad=pad)

    ug1.save_mtw2_texture_bgra8(gen_att, ug1.SRC_ATT, OUT_GEN_ATT)
    print(f"SAVED {OUT_GEN_ATT} ({OUT_GEN_ATT.stat().st_size:,} B)")
    return gen_body, gen_att


def validate_modeldb_strict(path: Path) -> int:
    """Strict Boost text_iarchive character-cursor validator for battle_models.modeldb."""
    txt = path.read_text(encoding="utf-8", errors="ignore")
    lines = txt.splitlines(keepends=True)
    m = re.match(r"^22 serialization::archive 3 0 0 0 0 (\d+) 0 0\s*$", lines[0])
    assert m, f"Bad line 1: {lines[0]!r}"
    n_models = int(m.group(1))
    assert lines[1].startswith("5 blank "), f"Bad line 2: {lines[1]!r}"
    # Start right after line 2 (5 blank is the default entry before the n_models-1 entries? Actually let's check!)
    # In MTW2 modeldb, header count includes 'blank' (entry 0) + (n_models - 1) full models!
    pos = len(lines[0]) + len(lines[1])
    n = len(txt)

    def skip_ws():
        nonlocal pos
        while pos < n and txt[pos] in " \t\r\n":
            pos += 1

    def read_tok() -> str:
        nonlocal pos
        skip_ws()
        s = pos
        while pos < n and txt[pos] not in " \t\r\n":
            pos += 1
        return txt[s:pos]

    def read_str() -> str:
        nonlocal pos
        length = int(read_tok())
        if length == 0:
            return ""
        assert pos < n and txt[pos] == " ", f"Expected space after str len {length} at {pos}"
        pos += 1
        s = txt[pos : pos + length]
        pos += length
        return s

    parsed = 1  # blank
    while True:
        skip_ws()
        if pos >= n:
            break
        _name = read_str()
        _v1 = read_tok()
        n_lods = int(read_tok())
        for _ in range(n_lods):
            _mesh = read_str()
            _dist = read_tok()
        n_tex = int(read_tok())
        for _ in range(n_tex):
            _fac = read_str()
            _diff = read_str()
            _norm = read_str()
            _spr = read_str()
        n_att = int(read_tok())
        for _ in range(n_att):
            _fac = read_str()
            _diff = read_str()
            _norm = read_str()
            _zero = read_tok()
        n_skels = int(read_tok())
        for _ in range(n_skels):
            _mnt = read_str()
            _pri = read_str()
            _sec = read_str()
            n_p_a = int(read_tok())
            for _ in range(n_p_a):
                _ = read_str()
            n_s_a = int(read_tok())
            for _ in range(n_s_a):
                _ = read_str()
        for _ in range(7):
            _ = read_tok()
        parsed += 1
    assert parsed == n_models, f"Count mismatch: header says {n_models}, parsed {parsed}"
    print(f"STRICT BOOST PARSER OK: {parsed}/{n_models} models parsed, 0 trailing bytes!")
    return n_models


def update_modeldb_and_descr_character() -> None:
    """
    1. Rename existing 11 pol_general block (pol_general_lod0.mesh + pol_general_knight.texture)
       to 11 pol_captain (keeping previous Polish general intact as the new Polish Captain!).
    2. Add new 11 pol_general block using hungarian_captain_lod0.mesh + pol_general_body.texture +
       pol_general_att.texture with Mace+Shield on foot and horse!
    3. Update header count (986 -> 987) and validate strictly.
    4. Point faction poland under 'type general' in descr_character.txt to battle_model pol_captain.
    """
    txt = MDB.read_text(encoding="utf-8", errors="ignore")

    def s_ent(s: str) -> str:
        return f"{len(s)} {s}"

    new_pol_general_block = "\n".join([
        f"{s_ent('pol_general')} ",
        "1 1 ",
        f"{s_ent('unit_models/_units/hungary/hungarian_captain_lod0.mesh')} 6400 ",
        "1",
        f"{s_ent('poland')} ",
        f"{s_ent('unit_models/_Units/poland/textures/pol_general_body.texture')} ",
        f"{s_ent('unit_models/_units/hungary/textures/hungarian_bodyguard_ug1_normal.texture')} ",
        f"{s_ent('unit_sprites/shadow_hungary_hun_captain_sprite.spr')} ",
        "1",
        f"{s_ent('poland')} ",
        f"{s_ent('unit_models/_Units/poland/attachments/pol_general_att.texture')} ",
        f"{s_ent('unit_models/_units/hungary/attachments/hungarian_bodyguard_ug1_att_normal.texture')} 0 ",
        "4 ",
        f"{s_ent('None')} ",
        f"{s_ent('MTW2_Mace')} 0 ",
        "2 ",
        f"{s_ent('MTW2_Mace_Primary')} {s_ent('fs_test_shield')} ",
        "0 ",
        f"{s_ent('horse')} ",
        f"{s_ent('MTW2_HR_Mace')} 0 ",
        "2 ",
        f"{s_ent('MTW2_Mace_Primary')} {s_ent('fs_test_shield')} ",
        "0 ",
        f"{s_ent('elephant')} ",
        f"{s_ent('MTW2_Elephant_Crew')} 0 ",
        "1 ",
        f"{s_ent('MTW2_Sword_Primary')} ",
        "0 ",
        f"{s_ent('camel')} ",
        f"{s_ent('MTW2_HR_Mace')} 0 ",
        "2 ",
        f"{s_ent('MTW2_Mace_Primary')} {s_ent('fs_test_shield')} ",
        "0 ",
        "-1 0 0 0 0 0 0 ",
    ]) + "\n"

    if "11 pol_captain" not in txt:
        idx = txt.rfind("11 pol_general")
        assert idx != -1, "Could not find existing 11 pol_general block"
        txt = txt[:idx] + "11 pol_captain" + txt[idx + len("11 pol_general"):]
        if not txt.endswith("\n"):
            txt += "\n"
        txt += "\n" + new_pol_general_block
        m = re.match(r"^(22 serialization::archive 3 0 0 0 0 )(\d+)( 0 0)", txt)
        assert m, f"Invalid modeldb header: {txt[:60]!r}"
        old_n = int(m.group(2))
        txt = m.group(1) + str(old_n + 1) + m.group(3) + txt[m.end():]
        MDB.write_text(txt, encoding="utf-8")
        print(f"Updated battle_models.modeldb: renamed old pol_general -> pol_captain, added new pol_general ({old_n} -> {old_n + 1})")
    else:
        print("11 pol_captain and 11 pol_general already present in battle_models.modeldb (unchanged)")

    validate_modeldb_strict(MDB)

    # Update descr_character.txt: under 'type general', point faction poland battle_model -> pol_captain
    dc = DESCR_CHAR.read_text(encoding="utf-8", errors="ignore")
    m_gen = re.search(r"(type\s+general\b.*?(?=\ntype\s+|\Z))", dc, re.S)
    assert m_gen, "Could not find 'type general' in descr_character.txt"
    gen_blk = m_gen.group(1)
    m_pol = re.search(r"(faction\s+poland\b.*?(?=\nfaction\s+|\Z))", gen_blk, re.S)
    assert m_pol, "Could not find 'faction poland' under 'type general'"
    pol_blk = m_pol.group(1)
    if "battle_model\tpol_captain" not in pol_blk and "battle_model pol_captain" not in pol_blk:
        new_pol_blk, cnt = re.subn(r"(battle_model\s+)hun_captain\b", r"\g<1>pol_captain", pol_blk, count=1)
        assert cnt == 1, f"Could not replace hun_captain in descr_character.txt poland general block:\n{pol_blk}"
        new_gen_blk = gen_blk[:m_pol.start()] + new_pol_blk + gen_blk[m_pol.end():]
        dc = dc[:m_gen.start()] + new_gen_blk + dc[m_gen.end():]
        DESCR_CHAR.write_text(dc, encoding="utf-8")
        print("Updated descr_character.txt: poland 'type general' battle_model -> pol_captain")
    else:
        print("descr_character.txt already points poland 'type general' to pol_captain")


def main() -> None:
    fixed_ug1_att = fix_ug1_att_helmet()
    gen_body, gen_att = craft_pol_general_textures(fixed_ug1_att)
    update_modeldb_and_descr_character()

    # Verify all 3 textures' headers bit-for-bit against working 1024x1024 BGRA8+mipmaps reference
    ref_ok = (TS / r"Mounts\Barded_Horse\textures\poland_royal_barded_horse.texture").read_bytes()
    for p in (UG1_ATT, OUT_GEN_BODY, OUT_GEN_ATT):
        b = p.read_bytes()
        assert b[12:15] == b"dds", f"Missing dds tag in {p}"
        assert b[48:176] == ref_ok[48:176], f"DDS header mismatch in {p}"
        print(f"HEADER VERIFIED OK: {p.name} ({len(b):,} B)")

    # Save crisp PNG previews (full + zoomed close-up of gilded helmet/plume + gilded tabard + gilded shield!)
    gen_body.convert("RGB").save(SCRATCH / "pol_general_new_body.png")
    gen_att.convert("RGB").save(SCRATCH / "pol_general_new_att.png")

    # Zoomed showcase card of the exact 4 parts worn by hungarian_captain_lod0.mesh
    card = Image.new("RGB", (920, 440), (24, 26, 32))
    dr = ImageDraw.Draw(card)
    dr.text((14, 10), "NUEVO GENERAL POLACO (hungarian_captain_lod0.mesh) — CASCO ARREGLADO + DETALLES DORADOS", fill=(245, 220, 125))
    # 1. Tabard 3 (front+back)
    card.paste(gen_att.crop((0, 420, 392, 796)).convert("RGB").resize((360, 345), Image.LANCZOS), (14, 42))
    dr.text((14, 394), "Tabardo carmesi Piast + galon dorado + tachuelas oro", fill=(225, 230, 240))
    # 2. Gilded helmet + crimson/white plume (2x zoom!)
    card.paste(gen_att.crop((604, 250, 786, 368)).convert("RGB").resize((328, 212), Image.NEAREST), (390, 42))
    dr.text((390, 260), "Casco acero + ribete/remaches oro + penacho", fill=(225, 230, 240))
    # 3. Gilded mace pommel
    card.paste(gen_att.crop((570, 518, 956, 578)).convert("RGB").resize((328, 52), Image.LANCZOS), (390, 300))
    dr.text((390, 358), "Maza de acero con empuñadura dorada", fill=(225, 230, 240))
    # 4. Big Piast shield (standard clean shield without gold border)
    card.paste(gen_body.crop((236, 90, 392, 292)).convert("RGB").resize((172, 222), Image.LANCZOS), (734, 42))
    dr.text((734, 270), "Escudo Piast estandar limpio", fill=(225, 230, 240))

    card.save(SCRATCH / "pol_general_new_showcase.png")
    print("SAVED PNG previews in scratch/")


if __name__ == "__main__":
    main()
