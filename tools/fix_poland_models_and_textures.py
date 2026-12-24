"""Fix Poland battle textures, officers, flag bearers, and modeldb entries.

Idempotent script covering:
  #2  lithuanian_officer.texture       - fix metallic/wrong face UV strip
  #3  mounted_crossbowmen (poland)     - Polish eagle surcoat texture + ug1
  #4/#8/#9 polish_flag_att.texture     - fix metallic face UV strip (german_flag)
  #5  ducal_guard_spearmen (poland)    - soften conical helm specular in normal
  #6  Bohemian Macemen                 - 14th-c german_officer / german_flag
  #7  Polish Feudal Knights            - distinct modeldb block + heraldic tex + officers
  #10 burg_crossbowmen (poland)        - use austria burg_militia_att.texture
  #11 austrian_heavy_crossbowmen (pol) - correct UV base (bohemia) + Polish eagle
  #12 pavise_crossbowmen (poland)      - Polish eagle surcoat + pavise shields
  #13 mounted_sergeants (poland)       - use existing mercs polish_lancers textures

Note: Plaiesi Border Riders (#1) keeps romanian_officer / romanian_flag to match
Tsardoms/FoC convention for regional auxiliary units.
"""
from __future__ import annotations

import io
import os
import re
import shutil
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

GAME = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0")
DATA = GAME / "data"
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\730040da-419f-4617-ba5c-f4ff37db7b9a\scratch\previews"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def load_texture(rel: str) -> tuple[bytes, Image.Image]:
    """Return (48-byte header, RGBA PIL Image) from a MTW2 .texture file."""
    p = DATA / rel
    raw = p.read_bytes()
    idx = raw.find(b"DDS ")
    if idx < 0:
        raise ValueError(f"No DDS payload in {p}")
    hdr = raw[:idx]
    im = Image.open(io.BytesIO(raw[idx:]))
    im.load()
    return hdr, im.convert("RGBA")


def build_dds_bgra8_mipmaps(im_rgba: Image.Image) -> bytes:
    """Build an uncompressed A8R8G8B8 DDS payload with full mipmap chain."""
    im = im_rgba.convert("RGBA")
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

    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000 | 0x20000
    pf = struct.pack(
        "<II4sIIIII",
        32,
        0x41,  # DDPF_RGB | DDPF_ALPHAPIXELS
        b"\x00\x00\x00\x00",
        32,
        0x00FF0000,
        0x0000FF00,
        0x000000FF,
        0xFF000000,
    )
    caps = 0x8 | 0x1000 | 0x400000
    header = struct.pack("<4sIIIIIII", b"DDS ", 124, flags, h, w, w * 4, 0, len(mips))
    header += b"\x00" * 44
    header += pf
    header += struct.pack("<IIIII", caps, 0, 0, 0, 0)
    assert len(header) == 128

    parts = [header]
    for m in mips:
        arr = np.array(m, dtype=np.uint8)
        parts.append(arr[:, :, [2, 1, 0, 3]].tobytes())
    return b"".join(parts)


def save_texture(rel: str, hdr: bytes, im_rgba: Image.Image) -> Path:
    """Write a MTW2 .texture file with clean 48-byte header + A8R8G8B8 DDS."""
    out = DATA / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    # Keep header magic/size fields, matching pol_northern_flag.texture format
    payload = build_dds_bgra8_mipmaps(im_rgba)
    out.write_bytes(hdr + payload)
    print(f"WROTE {rel} ({im_rgba.size[0]}x{im_rgba.size[1]}, {len(hdr)+len(payload)} B)")
    return out


def extract_piast_eagle() -> Image.Image:
    """Load Poland's crisp Piast white eagle RGBA cutout from faction_symbols/poland.tga."""
    p = DATA / "ui" / "faction_symbols" / "poland.tga"
    im = Image.open(p).convert("RGBA")
    arr = np.array(im, dtype=np.uint8)
    # Crop tight to visible eagle pixels
    ys, xs = np.where(arr[:, :, 3] > 40)
    if len(xs):
        im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    # Tone down pure white slightly so it sits naturally on medieval cloth
    a = np.array(im, dtype=np.float32)
    a[:, :, 0] = np.clip(a[:, :, 0] * 0.90, 0, 228)
    a[:, :, 1] = np.clip(a[:, :, 1] * 0.89, 0, 225)
    a[:, :, 2] = np.clip(a[:, :, 2] * 0.86, 0, 218)
    return Image.fromarray(a.astype(np.uint8), mode="RGBA")


def paste_eagle(
    im: Image.Image,
    eagle: Image.Image,
    box: tuple[int, int, int, int],
    pad_frac: float = 0.08,
    multiply_cloth: bool = True,
) -> Image.Image:
    """Paste eagle centered inside box (x1, y1, x2, y2), blending subtle cloth grain."""
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    tw = max(1, int(bw * (1 - 2 * pad_frac)))
    th = max(1, int(bh * (1 - 2 * pad_frac)))
    ew, eh = eagle.size
    s = min(tw / ew, th / eh)
    nw, nh = max(1, int(ew * s)), max(1, int(eh * s))
    er = eagle.resize((nw, nh), Image.LANCZOS)
    x0 = x1 + (bw - nw) // 2
    y0 = y1 + (bh - nh) // 2

    out = im.copy()
    if not multiply_cloth:
        out.paste(er, (x0, y0), er)
        return out

    base = np.array(out, dtype=np.float32)
    reg = base[y0 : y0 + nh, x0 : x0 + nw]
    ea = np.array(er, dtype=np.float32)
    alpha = ea[:, :, 3:4] / 255.0
    lum = 0.299 * reg[:, :, 0] + 0.587 * reg[:, :, 1] + 0.114 * reg[:, :, 2]
    mean_l = max(float(lum.mean()), 1.0)
    grain = np.clip(lum / mean_l, 0.72, 1.15)[:, :, None]
    rgb = np.clip(ea[:, :, :3] * grain, 0, 232)
    reg[:, :, :3] = rgb * alpha + reg[:, :, :3] * (1.0 - alpha)
    base[y0 : y0 + nh, x0 : x0 + nw] = reg
    return Image.fromarray(base.astype(np.uint8), mode="RGBA")


def recolor_cloth_box(
    im: Image.Image,
    box: tuple[int, int, int, int],
    target_rgb: tuple[int, int, int],
    white_half: str | None = None,
    protect_dark: int = 18,
    strength: float = 0.92,
) -> Image.Image:
    """Recolor fabric inside box while keeping woven luminance, folds, and dark seams."""
    x1, y1, x2, y2 = box
    arr = np.array(im, dtype=np.float32)
    sub = arr[y1:y2, x1:x2]
    r, g, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mask = lum > protect_dark

    mean_l = max(float(lum[mask].mean()) if mask.any() else 1.0, 1.0)
    shade = np.clip(lum / mean_l, 0.45, 1.35)

    h, w = mask.shape
    tr = np.full((h, w), target_rgb[0], dtype=np.float32)
    tg = np.full((h, w), target_rgb[1], dtype=np.float32)
    tb = np.full((h, w), target_rgb[2], dtype=np.float32)

    if white_half == "left":
        tr[:, : w // 2], tg[:, : w // 2], tb[:, : w // 2] = 208.0, 204.0, 196.0
    elif white_half == "right":
        tr[:, w // 2 :], tg[:, w // 2 :], tb[:, w // 2 :] = 208.0, 204.0, 196.0
    elif white_half == "top":
        tr[: h // 2, :], tg[: h // 2, :], tb[: h // 2, :] = 208.0, 204.0, 196.0

    sub[mask, 0] = np.clip((1 - strength) * r[mask] + strength * tr[mask] * shade[mask], 0, 235)
    sub[mask, 1] = np.clip((1 - strength) * g[mask] + strength * tg[mask] * shade[mask], 0, 235)
    sub[mask, 2] = np.clip((1 - strength) * b[mask] + strength * tb[mask] * shade[mask], 0, 235)
    arr[y1:y2, x1:x2] = sub
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def save_before_after(name: str, before: Image.Image, after: Image.Image, size=(512, 512)):
    w, h = size
    canvas = Image.new("RGB", (w * 2 + 12, h + 28), (28, 28, 28))
    draw = ImageDraw.Draw(canvas)
    canvas.paste(before.convert("RGB").resize(size, Image.LANCZOS), (0, 28))
    canvas.paste(after.convert("RGB").resize(size, Image.LANCZOS), (w + 12, 28))
    draw.text((8, 7), f"ANTES: {name}", fill=(255, 190, 190))
    draw.text((w + 20, 7), f"DESPUES: {name}", fill=(190, 255, 190))
    out = PREVIEW_DIR / f"{name}_compare.png"
    canvas.save(out)
    print(f"PREVIEW {out}")


def fix_all_textures(eagle: Image.Image):
    # Reference Bohemia flag attachment (has the 6 real human faces + mail coif in top strip!)
    _, bohem_flag_att = load_texture(r"unit_models\_Units\bohemia\attachments\bohemian_flag_att.texture")
    # Also use the header from pol_northern_flag (proven working A8R8G8B8 1024x1024 header)
    hdr_1024, _ = load_texture(r"unit_models\_Units\poland\textures\pol_northern_flag.texture")
    face_strip = bohem_flag_att.crop((0, 0, 695, 118))

    # --- 1) Fix #4/#8/#9: polish_flag_att.texture (german_flag metallic face bug) ---
    rel_pf = r"unit_models\_Units\poland\attachments\polish_flag_att.texture"
    _, pf_before = load_texture(rel_pf)
    pf_after = pf_before.copy()
    pf_after.paste(face_strip, (0, 0))
    save_texture(rel_pf, hdr_1024, pf_after)
    save_before_after("polish_flag_att", pf_before, pf_after)

    # --- 2) Fix #2: lithuanian_officer.texture (bugged textures / metallic face) ---
    rel_lo = r"unit_models\_Units\mercs\attachments\lithuanian_officer.texture"
    _, lo_before = load_texture(rel_lo)
    lo_after = lo_before.copy()
    lo_after.paste(face_strip, (0, 0))
    save_texture(rel_lo, hdr_1024, lo_after)
    save_before_after("lithuanian_officer_att", lo_before, lo_after)

    # --- 3) Fix #3: Polish Mounted Crossbowmen texture (from Hungarian base) ---
    rel_hmc = r"unit_models\_units\hungary\textures\hungarian_mounted_crossbowmen.texture"
    _, hmc = load_texture(rel_hmc)
    pmc = hmc.copy()
    # Replace the Hungarian coat of arms shield on the red surcoat (approx x=575..695, y=315..465)
    pmc = recolor_cloth_box(pmc, (575, 315, 695, 465), (146, 26, 28), protect_dark=12, strength=0.95)
    pmc = paste_eagle(pmc, eagle, (580, 320, 690, 455), pad_frac=0.06, multiply_cloth=True)
    save_texture(r"unit_models\_Units\poland\textures\polish_mounted_crossbowmen.texture", hdr_1024, pmc)
    save_before_after("polish_mounted_crossbowmen", hmc, pmc)

    # --- 4) Fix #5: Ducal Guard Spearmen helmet specular clamp ---
    rel_vn = r"unit_models\_Units\tatars\textures\russian_vityaz_cavalry_normal.texture"
    hdr_vn, vn_before = load_texture(rel_vn)
    vn_arr = np.array(vn_before, dtype=np.uint8)
    # Soften over-bright specular alpha on conical helmets (top-left x=0..460, y=0..250 & cone x=570..760, y=145..290)
    # so they render metallic brass/steel instead of reflecting pitch black!
    vn_arr[0:250, 0:460, 3] = np.clip(vn_arr[0:250, 0:460, 3], 0, 58)
    vn_arr[145:290, 570:760, 3] = np.clip(vn_arr[145:290, 570:760, 3], 0, 58)
    vn_after = Image.fromarray(vn_arr, mode="RGBA")
    save_texture(r"unit_models\_Units\poland\textures\pol_vityaz_normal.texture", hdr_vn, vn_after)
    save_before_after("pol_vityaz_normal_alpha", vn_before.getchannel("A"), vn_after.getchannel("A"))

    # --- 5) Fix #11: Polish Austrian Heavy Crossbowmen (correct Bohemia UV!) ---
    rel_bhx = r"unit_models\_Units\bohemia\textures\heavy_crossbowmen.texture"
    _, bhx = load_texture(rel_bhx)
    phx = bhx.copy()
    # Recolor the blue surcoat with checkered eagle (bottom-left-center x=45..455, y=670..1024)
    # and the blue sleeve/trim panels? No, keep sleeves subtle red/crimson for Polish feel!
    phx = recolor_cloth_box(phx, (42, 680, 265, 960), (146, 28, 30), protect_dark=22, strength=0.90)
    phx = recolor_cloth_box(phx, (265, 680, 445, 960), (146, 28, 30), protect_dark=22, strength=0.90)
    phx = paste_eagle(phx, eagle, (65, 725, 190, 860), pad_frac=0.05, multiply_cloth=True)
    save_texture(r"unit_models\_Units\poland\textures\pol_austrian_heavy_crossbowmen.texture", hdr_1024, phx)
    save_before_after("pol_austrian_heavy_crossbowmen", bhx, phx)

    # --- 6) Fix #12: Polish Pavise Crossbowmen (surcoat + pavise shields from Bohemia base) ---
    rel_bpx = r"unit_models\_Units\bohemia\textures\bohemian_pavise_crossbowmen.texture"
    _, bpx = load_texture(rel_bpx)
    ppx = bpx.copy()
    # Surcoat front & back at bottom-left (x=0..410, y=690..1024)
    ppx = recolor_cloth_box(ppx, (0, 690, 205, 1024), (148, 28, 30), protect_dark=22, strength=0.90)
    ppx = recolor_cloth_box(ppx, (205, 690, 410, 1024), (148, 28, 30), protect_dark=22, strength=0.90)
    ppx = paste_eagle(ppx, eagle, (25, 750, 180, 910), pad_frac=0.06, multiply_cloth=True)
    save_texture(r"unit_models\_Units\poland\textures\pol_pavise_crossbowmen.texture", hdr_1024, ppx)
    save_before_after("pol_pavise_crossbowmen", bpx, ppx)

    rel_bpa = r"unit_models\_Units\bohemia\attachments\bohemian_pavise_crossbow_att.texture"
    _, bpa = load_texture(rel_bpa)
    ppa = bpa.copy()
    # 4 Bohemian pavise shields on the left + 3 oval shields on the right
    # Top-left pavise (blue checkered eagle -> crimson + Piast eagle)
    ppa = recolor_cloth_box(ppa, (10, 8, 130, 260), (150, 28, 30), protect_dark=18, strength=0.95)
    ppa = paste_eagle(ppa, eagle, (16, 30, 124, 215), pad_frac=0.05, multiply_cloth=True)
    # Top-second pavise (white red rose -> white/crimson parted)
    ppa = recolor_cloth_box(ppa, (132, 8, 250, 260), (150, 28, 30), white_half="left", protect_dark=18, strength=0.92)
    # Lower-left pavise 1 (yellow black eagle -> crimson + Piast eagle)
    ppa = recolor_cloth_box(ppa, (10, 265, 130, 520), (142, 26, 28), protect_dark=18, strength=0.95)
    ppa = paste_eagle(ppa, eagle, (16, 285, 124, 480), pad_frac=0.05, multiply_cloth=True)
    # Lower-left pavise 2 (red white lion -> crimson + white eagle)
    ppa = recolor_cloth_box(ppa, (132, 265, 250, 520), (148, 26, 28), protect_dark=18, strength=0.95)
    ppa = paste_eagle(ppa, eagle, (138, 285, 244, 480), pad_frac=0.05, multiply_cloth=True)
    # Oval shields (replace Bohemian lions with Polish crimson/white + eagle)
    ppa = recolor_cloth_box(ppa, (430, 255, 580, 515), (148, 26, 28), protect_dark=20, strength=0.95)
    ppa = paste_eagle(ppa, eagle, (445, 290, 565, 480), pad_frac=0.08, multiply_cloth=True)
    ppa = recolor_cloth_box(ppa, (610, 255, 760, 515), (148, 26, 28), white_half="right", protect_dark=20, strength=0.95)
    ppa = recolor_cloth_box(ppa, (640, 525, 815, 700), (148, 26, 28), protect_dark=20, strength=0.95)
    ppa = paste_eagle(ppa, eagle, (665, 545, 790, 680), pad_frac=0.08, multiply_cloth=True)
    save_texture(r"unit_models\_Units\poland\attachments\pol_pavise_crossbow_att.texture", hdr_1024, ppa)
    save_before_after("pol_pavise_crossbow_att", bpa, ppa)

    # --- 7) Fix #7: Polish Feudal Knights distinct texture (2048x1024) ---
    rel_pk = r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture"
    hdr_pk, pk_before = load_texture(rel_pk)
    pk = pk_before.copy()
    # Tabard 1 (red/yellow -> royal crimson + white eagle)
    pk = recolor_cloth_box(pk, (0, 615, 390, 800), (150, 26, 28), protect_dark=18, strength=0.94)
    pk = paste_eagle(pk, eagle, (35, 650, 150, 765), pad_frac=0.06, multiply_cloth=True)
    pk = paste_eagle(pk, eagle, (235, 650, 345, 765), pad_frac=0.06, multiply_cloth=True)
    pk = recolor_cloth_box(pk, (390, 725, 495, 795), (150, 26, 28), white_half="right", protect_dark=18, strength=0.94)
    # Tabard 2 (red serpent -> crimson & white parted royal tabard)
    pk = recolor_cloth_box(pk, (0, 800, 345, 1024), (148, 26, 28), white_half="left", protect_dark=18, strength=0.94)
    # Tabard 3 (checkered bull -> deep crimson + Piast eagle)
    pk = recolor_cloth_box(pk, (345, 830, 725, 1024), (142, 24, 26), protect_dark=16, strength=0.96)
    pk = paste_eagle(pk, eagle, (380, 865, 495, 975), pad_frac=0.06, multiply_cloth=True)
    pk = paste_eagle(pk, eagle, (570, 865, 685, 975), pad_frac=0.06, multiply_cloth=True)
    pk = recolor_cloth_box(pk, (725, 930, 875, 1024), (142, 24, 26), white_half="left", protect_dark=16, strength=0.95)
    # Lance pennons (distinct royal crimson/white + eagle)
    pk = recolor_cloth_box(pk, (1430, 385, 1525, 650), (148, 26, 28), white_half="top", protect_dark=16, strength=0.94)
    pk = recolor_cloth_box(pk, (1545, 420, 1650, 665), (150, 26, 28), protect_dark=16, strength=0.92)
    pk = paste_eagle(pk, eagle, (1560, 480, 1635, 610), pad_frac=0.06, multiply_cloth=True)
    pk = recolor_cloth_box(pk, (1430, 645, 1685, 750), (148, 26, 28), protect_dark=16, strength=0.95)
    pk = paste_eagle(pk, eagle, (1460, 660, 1550, 735), pad_frac=0.05, multiply_cloth=True)
    pk = recolor_cloth_box(pk, (900, 760, 1005, 1024), (148, 26, 28), white_half="left", protect_dark=16, strength=0.95)
    # 5 Heater Shields -> Royal Polish Crown heraldry
    shield_boxes = [
        (1020, 480, 1225, 745, None, (150, 26, 28)),
        (1225, 480, 1430, 745, "left", (150, 26, 28)),
        (1010, 745, 1220, 1024, None, (142, 24, 26)),
        (1220, 745, 1425, 1024, "right", (148, 26, 28)),
        (1425, 745, 1630, 1024, None, (154, 28, 30)),
    ]
    for sx1, sy1, sx2, sy2, wh, rgb in shield_boxes:
        pk = recolor_cloth_box(pk, (sx1, sy1, sx2, sy2), rgb, white_half=wh, protect_dark=18, strength=0.95)
        if wh is None:
            pk = paste_eagle(pk, eagle, (sx1 + 18, sy1 + 25, sx2 - 18, sy2 - 35), pad_frac=0.06, multiply_cloth=True)
    save_texture(r"unit_models\_Units\poland\textures\polish_feudal_knights_ug1.texture", hdr_pk, pk)
    save_before_after("polish_feudal_knights_ug1", pk_before, pk, size=(640, 320))


def len_str(s: str) -> str:
    return f"{len(s)} {s}"


def replace_poland_in_block(lines: list[str], model_name: str, new_tex: tuple[str, str, str] | None, new_att: tuple[str, str] | None):
    """Replace poland's texture/attachment lines inside a modeldb block."""
    idx = None
    for i, l in enumerate(lines):
        if l.strip() == f"{len(model_name)} {model_name}" and i + 2 < len(lines) and ".mesh" in lines[i + 2]:
            idx = i
            break
    if idx is None:
        raise ValueError(f"Model {model_name} not found in modeldb")
    end = len(lines)
    for j in range(idx + 3, len(lines)):
        m = re.match(r"^(\d+)\s+(\S+)$", lines[j].strip())
        if m and int(m.group(1)) == len(m.group(2)) and j + 2 < len(lines) and ".mesh" in lines[j + 2]:
            end = j
            break
    pol_positions = [j for j in range(idx + 3, end) if lines[j].strip() == "6 poland"]
    if len(pol_positions) != 2:
        raise ValueError(f"Expected 2 '6 poland' entries in {model_name}, found {len(pol_positions)}")
    p_tex, p_att = pol_positions
    if new_tex is not None:
        lines[p_tex + 1] = f"{len_str(new_tex[0])} "
        lines[p_tex + 2] = f"{len_str(new_tex[1])} "
        lines[p_tex + 3] = f"{len_str(new_tex[2])} "
    if new_att is not None:
        lines[p_att + 1] = f"{len_str(new_att[0])} "
        lines[p_att + 2] = f"{len_str(new_att[1])} 0 "
    print(f"MODELDB updated {model_name} (poland)")


def add_poland_to_block(lines: list[str], model_name: str, tex: tuple[str, str, str], att: tuple[str, str]):
    """Add a 6 poland entry to BOTH textures and attachments sections if absent."""
    idx = None
    for i, l in enumerate(lines):
        if l.strip() == f"{len(model_name)} {model_name}" and i + 2 < len(lines) and ".mesh" in lines[i + 2]:
            idx = i
            break
    if idx is None:
        raise ValueError(f"Model {model_name} not found in modeldb")
    end = len(lines)
    for j in range(idx + 3, len(lines)):
        m = re.match(r"^(\d+)\s+(\S+)$", lines[j].strip())
        if m and int(m.group(1)) == len(m.group(2)) and j + 2 < len(lines) and ".mesh" in lines[j + 2]:
            end = j
            break
    if any(lines[j].strip() == "6 poland" for j in range(idx + 3, end)):
        replace_poland_in_block(lines, model_name, tex, att)
        return
    # Texture count line is at idx+3
    tex_cnt = int(lines[idx + 3].strip())
    # First entry starts at idx+4, each texture entry is 4 lines
    insert_tex_at = idx + 4 + tex_cnt * 4
    lines[idx + 3] = f"{tex_cnt + 1}"
    tex_entry = [
        "6 poland ",
        f"{len_str(tex[0])} ",
        f"{len_str(tex[1])} ",
        f"{len_str(tex[2])} ",
    ]
    # Attachment count line is right after textures + 1 line ("1" or similar? check!)
    att_cnt_idx = insert_tex_at
    # Find the exact integer line for attachment count
    if lines[att_cnt_idx].strip().isdigit():
        att_cnt = int(lines[att_cnt_idx].strip())
        insert_att_at = att_cnt_idx + 1 + att_cnt * 3
        lines[att_cnt_idx] = f"{att_cnt + 1}"
        att_entry = [
            "6 poland ",
            f"{len_str(att[0])} ",
            f"{len_str(att[1])} 0 ",
        ]
        # Insert bottom-up so indices stay valid
        lines[insert_att_at:insert_att_at] = att_entry
        lines[insert_tex_at:insert_tex_at] = tex_entry
        print(f"MODELDB added 6 poland to {model_name} (tex_cnt={tex_cnt+1}, att_cnt={att_cnt+1})")
    else:
        raise ValueError(f"Could not find attachment count in {model_name} at line {att_cnt_idx}: {lines[att_cnt_idx]!r}")


def add_polish_feudal_knights_block(lines: list[str]):
    """Clone polish_knights_ug1 structure as polish_feudal_knights_ug1 if not present."""
    target = "polish_feudal_knights_ug1"
    if any(l.strip().startswith(f"{len(target)} {target}") for l in lines):
        print(f"MODELDB {target} already present")
        return
    src = "polish_knights_ug1"
    idx = None
    for i, l in enumerate(lines):
        if l.strip() == f"{len(src)} {src}" and i + 2 < len(lines) and ".mesh" in lines[i + 2]:
            idx = i
            break
    if idx is None:
        raise ValueError("polish_knights_ug1 not found")
    end = len(lines)
    for j in range(idx + 3, len(lines)):
        m = re.match(r"^(\d+)\s+(\S+)$", lines[j].strip())
        if m and int(m.group(1)) == len(m.group(2)) and j + 2 < len(lines) and ".mesh" in lines[j + 2]:
            end = j
            break
    # Build minimal clean block for poland + slave using exact tail from polish_knights_ug1
    tail_start = None
    for j in range(idx + 3, end):
        if lines[j].strip() == "1" and j + 1 < end and lines[j + 1].strip().startswith("0"):
            tail_start = j
            break
    tail = lines[tail_start:end] if tail_start else ["1", "0", "0", "0"]
    tex = "unit_models/_Units/poland/textures/polish_feudal_knights_ug1.texture"
    nrm = "unit_models/_Units/mercs/textures/polish_knights_ug1_normal.texture"
    spr = "unit_sprites/merc_polish_knights_ug1_sprite.spr"
    mesh = "unit_models/_Units/mercs/polish_knights_ug1_lod0.mesh"
    block = [
        f"{len_str(target)} ",
        "1 1 ",
        f"{len_str(mesh)} 6400 ",
        "2",
        "6 poland ",
        f"{len_str(tex)} ",
        f"{len_str(nrm)} ",
        f"{len_str(spr)} ",
        "5 slave ",
        f"{len_str(tex)} ",
        f"{len_str(nrm)} ",
        f"{len_str(spr)} ",
        "2",
        "6 poland ",
        f"{len_str(tex)} ",
        f"{len_str(nrm)} 0 ",
        "5 slave ",
        f"{len_str(tex)} ",
        f"{len_str(nrm)} 0 ",
    ] + tail
    lines[end:end] = block
    # Increment archive block count in header line 0 (e.g. '22 serialization::archive 3 0 0 0 0 984 0 0')
    parts = lines[0].split()
    old_cnt = int(parts[7])
    parts[7] = str(old_cnt + 1)
    lines[0] = " ".join(parts)
    print(f"MODELDB added block {target}; header count {old_cnt} -> {old_cnt + 1}")


def patch_modeldb():
    p = DATA / "unit_models" / "battle_models.modeldb"
    raw = p.read_text(encoding="latin-1")
    crlf = "\r\n" in raw
    lines = raw.splitlines()

    # #3 Mounted Crossbowmen (Poland texture + ug1)
    replace_poland_in_block(
        lines,
        "mounted_crossbowmen",
        (
            "unit_models/_Units/poland/textures/polish_mounted_crossbowmen.texture",
            "unit_models/_units/hungary/textures/hungarian_mounted_crossbowmen_normal.texture",
            "unit_sprites/hungary_mounted_crossbowmen_sprite.spr",
        ),
        None,
    )
    add_poland_to_block(
        lines,
        "mounted_crossbowmen_ug1",
        (
            "unit_models/_Units/poland/textures/polish_mounted_crossbowmen.texture",
            "unit_models/_units/hungary/textures/hungarian_mounted_crossbowmen_ug1_normal.texture",
            "unit_sprites/hungary_mounted_crossbowmen_ug1_sprite.spr",
        ),
        (
            "unit_models/_units/hungary/attachments/hungarian_mounted_crossbowmen_att.texture",
            "unit_models/_units/hungary/attachments/hungarian_mounted_crossbowmen_att_normal.texture",
        ),
    )

    # #5 Ducal Guard Spearmen (clamped conical helm specular normal map)
    replace_poland_in_block(
        lines,
        "ducal_guard_spearmen",
        (
            "unit_models/_Units/tatars/textures/russian_vityaz_cavalry.texture",
            "unit_models/_Units/poland/textures/pol_vityaz_normal.texture",
            "unit_sprites/merc_russian_vityaz_cavalry_sprite.spr",
        ),
        None,
    )

    # #10 Burg Crossbowmen (fix black crossbow stocks by using austria burg_militia_att.texture)
    replace_poland_in_block(
        lines,
        "burg_crossbowmen",
        None,
        (
            "unit_models/_Units/austria/attachments/burg_militia_att.texture",
            "unit_models/_Units/austria/attachments/burg_militia_att_normal.texture",
        ),
    )

    # #11 Austrian Heavy Crossbowmen (correct UV base + Polish eagle)
    replace_poland_in_block(
        lines,
        "austrian_heavy_crossbowmen",
        (
            "unit_models/_Units/poland/textures/pol_austrian_heavy_crossbowmen.texture",
            "unit_models/_Units/austria/textures/dienstleute_infantry_normal.texture",
            "unit_sprites/austria_dienstleute_infantry_sprite.spr",
        ),
        None,
    )

    # #12 Pavise Crossbowmen (Polish eagle surcoat + Polish pavise shields)
    replace_poland_in_block(
        lines,
        "pavise_crossbowmen",
        (
            "unit_models/_Units/poland/textures/pol_pavise_crossbowmen.texture",
            "unit_models/_Units/austria/textures/austrian_pavise_crossbowmen_normal.texture",
            "unit_sprites/austria_pavise_crossbowmen_sprite.spr",
        ),
        (
            "unit_models/_Units/poland/attachments/pol_pavise_crossbow_att.texture",
            "unit_models/_Units/austria/attachments/austrian_pavise_crossbow_att_normal.texture",
        ),
    )

    # #13 Mounted Sergeants (use existing mercs polish_lancers Polish eagle textures!)
    replace_poland_in_block(
        lines,
        "mounted_sergeants",
        (
            "unit_models/_units/mercs/textures/polish_lancers.texture",
            "unit_models/_units/hungary/textures/hungarian_sergeants_normal.texture",
            "unit_sprites/hungary_mounted_sergeants_sprite.spr",
        ),
        (
            "unit_models/_units/mercs/attachments/polish_lancers_att.texture",
            "unit_models/_units/hungary/attachments/hungarian_sergeants_att_normal.texture",
        ),
    )

    # #7 Polish Feudal Knights distinct model block
    add_polish_feudal_knights_block(lines)

    sep = "\r\n" if crlf else "\n"
    p.write_text(sep.join(lines) + sep, encoding="latin-1")
    print(f"SAVED {p} ({len(lines)} lines)")


def patch_edu():
    p = DATA / "export_descr_unit.txt"
    raw = p.read_text(encoding="latin-1")
    crlf = "\r\n" in raw
    norm = raw.replace("\r\n", "\n")

    # #6 Bohemian Macemen: switch late 15th-c FoC officers -> 14th-c Tsardoms officers
    m_bm = re.search(r"(type\s+Bohemian Macemen\n.*?)(?=\ntype\s+|\Z)", norm, re.S)
    if not m_bm:
        raise ValueError("Bohemian Macemen block not found")
    bm = m_bm.group(1)
    bm_new = re.sub(r"^(officer\s+)german_officer_fall\b", r"\1german_officer", bm, flags=re.M)
    bm_new = re.sub(r"^(officer\s+)german_flag_fall\b", r"\1german_flag", bm_new, flags=re.M)
    if bm_new != bm:
        norm = norm.replace(bm, bm_new, 1)
        print("EDU updated Bohemian Macemen officers -> german_officer / german_flag")

    # #7 Polish Feudal Knights: distinct model + add Polish officer & flag bearer
    m_pfk = re.search(r"(type\s+Polish Feudal Knights\n.*?)(?=\ntype\s+|\Z)", norm, re.S)
    if not m_pfk:
        raise ValueError("Polish Feudal Knights block not found")
    pfk = m_pfk.group(1)
    pfk_new = re.sub(
        r"^(soldier\s+)polish_knights_ug1,",
        r"\1polish_feudal_knights_ug1,",
        pfk,
        flags=re.M,
    )
    pfk_new = re.sub(
        r"^(armour_ug_models\s+)polish_knights_ug1,",
        r"\1polish_feudal_knights_ug1,",
        pfk_new,
        flags=re.M,
    )
    if "officer" not in pfk_new:
        pfk_new = re.sub(
            r"^(soldier\s+[^\n]+\n)",
            r"\1officer          german_officer\nofficer          german_flag\n",
            pfk_new,
            count=1,
            flags=re.M,
        )
    if pfk_new != pfk:
        norm = norm.replace(pfk, pfk_new, 1)
        print("EDU updated Polish Feudal Knights model + officers")

    out = norm.replace("\n", "\r\n") if crlf else norm
    p.write_text(out, encoding="latin-1")
    print(f"SAVED {p}")


def main():
    eagle = extract_piast_eagle()
    fix_all_textures(eagle)
    patch_modeldb()
    patch_edu()
    print("\nALL DONE!")


if __name__ == "__main__":
    main()
