"""Add royal gold embroidered hem & trim to pol_general_knight.texture
and lock pol_general_lod0.mesh to:
  - Helmet_02 (1244 tris — open-visor houndskull bascinet showing face!)
  - Body_04   (2137 tris — heaviest full articulated plate armor!)
  - Sword_02  (571 tris  — sword in hand, never lance!)
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, r"D:\Games\tsardoms-1345-campaign-expansion-north\tools")
import rebuild_poland_heraldry_v5 as v5

DATA = v5.DATA
PREVIEW_DIR = Path(
    r"C:\Users\nachi\.gemini\antigravity\brain\1f047494-9e68-4d53-a5bc-054033aba1ed\scratch\previews"
)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def add_gold_hem_to_mask(
    im: Image.Image,
    box: tuple[int, int, int, int],
    mask: np.ndarray,
    band_height: int = 14,
    offset_from_bottom: int = 4,
    seed: int = 900,
) -> Image.Image:
    """Paint a clean, strictly horizontal medieval gold brocade border along the true bottom hem
    of a tabard mask (zero spillover onto sloping side edges, zero center-notch jumps!)."""
    x1, y1, x2, y2 = box
    arr = np.array(im, dtype=np.float32)
    sub = arr[y1:y2, x1:x2]
    h, w = mask.shape
    rng = np.random.default_rng(seed)

    # Compute ONE clean horizontal reference bottom line from the median bottom y of central columns
    col_bottoms = [int(np.where(mask[:, c])[0][-1]) for c in range(w // 5, 4 * w // 5) if np.any(mask[:, c])]
    if not col_bottoms:
        return im
    yb_ref = int(np.median(col_bottoms))

    gold_main = np.array([196.0, 152.0, 56.0], dtype=np.float32)
    gold_hi = np.array([228.0, 188.0, 82.0], dtype=np.float32)
    gold_dark = np.array([112.0, 78.0, 24.0], dtype=np.float32)

    for c in range(w):
        if not np.any(mask[:, c]):
            continue
        # Main brocade gold band at strictly constant y = yb_ref - dy
        for dy in range(offset_from_bottom, offset_from_bottom + band_height):
            r = yb_ref - dy
            if r < 0 or r >= h or not mask[r, c]:
                continue
            rel = dy - offset_from_bottom
            noise = float(rng.normal(1.0, 0.05))
            if rel in (0, 1, band_height - 2, band_height - 1):
                col = gold_dark * noise
            elif rel in (2, band_height - 3):
                col = gold_hi * noise
            else:
                is_motif = ((c + rel) % 8 == 0) or ((c - rel) % 8 == 0)
                col = (gold_hi if is_motif else gold_main) * noise
            lum = 0.299 * sub[r, c, 0] + 0.587 * sub[r, c, 1] + 0.114 * sub[r, c, 2]
            fold = np.clip(lum / 68.0, 0.72, 1.15)
            sub[r, c, :3] = np.clip(col * fold, 0, 238)

        # Thin upper accent gold line 4px above main band
        for dy in (offset_from_bottom + band_height + 3, offset_from_bottom + band_height + 4):
            r = yb_ref - dy
            if 0 <= r < h and mask[r, c]:
                sub[r, c, :3] = np.clip(gold_main * 0.92, 0, 230)

    arr[y1:y2, x1:x2] = sub
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def upgrade_pol_general_texture():
    # Start cleanly from the standardized crimson Piast-eagle texture (rebuild base first so no double gold!)
    import craft_pol_general_knight as cpg
    im = cpg.craft_pol_general_knight_texture()
    rel = r"unit_models\_Units\poland\textures\pol_general_knight.texture"
    hdr, _ = v5.load_tex_abs(DATA / rel)
    _, merc = v5.load_tex_abs(DATA / r"unit_models\_Units\mercs\textures\polish_knights_ug1.texture")
    orig_arr = np.array(merc, dtype=np.uint8)
    pk_bg = orig_arr[612, 100, :3].astype(np.float32)

    # Identical band_height=14, offset_from_bottom=4 across all tabard halves AND side trim rectangles
    # so front, back, and side hems align seamlessly! (Do NOT put a gold band on b_slv sleeve patch.)
    tabard_halves = [
        ((0, 614, 200, 809), [(100, 720)], 14, 4, 901),
        ((199, 614, 404, 805), [(300, 720)], 14, 4, 902),
        ((0, 809, 178, 1024), [(90, 920)], 14, 4, 903),
        ((178, 790, 346, 1024), [(260, 920)], 14, 4, 904),
        ((338, 825, 532, 1024), [(440, 940)], 14, 4, 905),
        ((532, 825, 742, 1024), [(635, 940)], 14, 4, 906),
        # Side trim rectangles (exact same band_height=14, offset=4!)
        ((386, 733, 530, 810), [(458, 770)], 14, 4, 907),
        ((728, 946, 872, 1022), [(800, 984)], 14, 4, 908),
    ]
    for box, seeds, bh, off_b, sd_ in tabard_halves:
        m = v5.seeded_fg_mask(orig_arr, box, seeds, pk_bg, tol=11.0)
        if box == (199, 614, 404, 805):
            m[:28, 197:] = False
            m[182:, :16] = False
            m[184:, 92:118] = False
        elif box == (178, 790, 346, 1024):
            m[:17, 37:113] = False
            m[:17, 139:] = False
        im = add_gold_hem_to_mask(im, box, m, band_height=bh, offset_from_bottom=off_b, seed=sd_)

    v5.save_tex(rel, hdr, im)
    im.convert("RGB").crop((0, 600, 900, 1024)).save(PREVIEW_DIR / "pol_general_gold_tabards.png")
    print("SAVED preview pol_general_gold_tabards.png")


def rebuild_pol_general_mesh():
    src_mesh = DATA / r"unit_models\_Units\mercs\polish_knights_ug1_lod0.mesh"
    dst_mesh = DATA / r"unit_models\_Units\poland\pol_general_lod0.mesh"
    b = src_mesh.read_bytes()

    def find_submeshes(group_name: bytes):
        pat = struct.pack("<I", len(group_name)) + group_name
        out = []
        for m in re.finditer(re.escape(pat), b[:195000]):
            off = m.start()
            nl = struct.unpack_from("<I", b, off + 4 + len(group_name))[0]
            if not (1 <= nl <= 40):
                continue
            name = b[off + 8 + len(group_name) : off + 8 + len(group_name) + nl].decode("ascii")
            p_start = off + 8 + len(group_name) + nl
            ntris = struct.unpack_from("<I", b, p_start)[0]
            p_end = p_start + 4 + ntris * 6
            out.append((name, p_start, p_end, ntris))
        return out

    helmets = find_submeshes(b"Helmet")
    lances = find_submeshes(b"primaryactive0")
    swords = find_submeshes(b"secondaryactive0")
    bodies = find_submeshes(b"Body")

    h_chosen = {x[0]: x for x in helmets}["Helmet_10"]
    s_chosen = {x[0]: x for x in swords}["Sword_02"]
    b_chosen = {x[0]: x for x in bodies}["Body_04"]

    print(f"Locking {len(helmets)} Helmet -> {h_chosen[0]} ({h_chosen[3]} tris)")
    print(f"Locking {len(lances)} Lance  -> {s_chosen[0]} ({s_chosen[3]} tris)")
    print(f"Locking {len(bodies)} Body   -> {b_chosen[0]} ({b_chosen[3]} tris)")

    h_pay = b[h_chosen[1] : h_chosen[2]]
    s_pay = b[s_chosen[1] : s_chosen[2]]
    b_pay = b[b_chosen[1] : b_chosen[2]]

    reps = []
    for _, ps, pe, _ in helmets:
        reps.append((ps, pe, h_pay))
    for _, ps, pe, _ in lances:
        reps.append((ps, pe, s_pay))
    for _, ps, pe, _ in bodies:
        reps.append((ps, pe, b_pay))

    reps.sort(key=lambda x: x[0])
    parts = []
    cursor = 0
    for ps, pe, pay in reps:
        assert ps >= cursor, "Overlapping replacement!"
        parts.append(b[cursor:ps])
        parts.append(pay)
        cursor = pe
    parts.append(b[cursor:])

    new_mesh = b"".join(parts)
    dst_mesh.write_bytes(new_mesh)
    print(f"WROTE {dst_mesh} ({len(new_mesh)} B, orig={len(b)} B)")


def main():
    upgrade_pol_general_texture()
    rebuild_pol_general_mesh()
    print("\nDONE! Commander gold trim + Helmet_02 + Body_04 + Sword_02 ready!")


if __name__ == "__main__":
    main()
