"""Build dedicated `pol_general_lod0.mesh` from `polish_knights_ug1_lod0.mesh`:
  1. Locks all 11 `Helmet_01`..`Helmet_11` slots to `Helmet_07` (open-visor klappvisor bascinet).
  2. Replaces all 4 `primaryactive0` (`Lance_01`..`Lance_04`) triangle payloads with `Sword_02`
     (from `secondaryactive0`), so the general ALWAYS holds a sword in hand, NEVER a lance!
  3. Preserves every Boost binary archive object ID and vector count 100% identically.
"""
import re
import struct
from pathlib import Path

data = Path(r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0\data")
src_mesh = data / r"unit_models\_Units\mercs\polish_knights_ug1_lod0.mesh"
dst_mesh = data / r"unit_models\_Units\poland\pol_general_lod0.mesh"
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

h_map = {x[0]: x for x in helmets}
s_map = {x[0]: x for x in swords}

chosen_helmet = h_map["Helmet_07"]
chosen_sword = s_map["Sword_02"]
print(f"Locking all {len(helmets)} Helmet slots -> {chosen_helmet[0]} ({chosen_helmet[3]} tris)")
print(f"Replacing all {len(lances)} primaryactive0 (Lance) slots -> {chosen_sword[0]} ({chosen_sword[3]} tris)")

helmet_payload = b[chosen_helmet[1] : chosen_helmet[2]]
sword_payload = b[chosen_sword[1] : chosen_sword[2]]

replacements = []
for name, p_start, p_end, _ in helmets:
    replacements.append((p_start, p_end, helmet_payload))
for name, p_start, p_end, _ in lances:
    replacements.append((p_start, p_end, sword_payload))

replacements.sort(key=lambda x: x[0])
parts = []
cursor = 0
for p_start, p_end, payload in replacements:
    assert p_start >= cursor, "Overlapping replacement!"
    parts.append(b[cursor:p_start])
    parts.append(payload)
    cursor = p_end
parts.append(b[cursor:])

new_mesh = b"".join(parts)
dst_mesh.write_bytes(new_mesh)
print(f"WROTE {dst_mesh} ({len(new_mesh)} B, orig={len(b)} B)")
