#!/usr/bin/env python3
"""Synchronize submod overlay files between this repository and mods/Tsardoms-3.0."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
from pathlib import Path

DEFAULT_MOD_ROOT = os.environ.get(
    "TSARDOMS_MOD_ROOT",
    r"D:\Games\Medieval II - Total War\mods\Tsardoms-3.0",
)

REPO_ROOT = Path(__file__).resolve().parent.parent
OVERLAY_ROOT = REPO_ROOT / "overlay"

IGNORED_SUFFIXES = (".strings.bin", ".rwm", ".lnt", ".dmp")
IGNORED_FILENAMES = {
    "eopScriptsenacted_decisions.lua",
    "eopScriptsexpandedDiplomacyList.lua",
    "Thumbs.db",
    ".DS_Store",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def is_ignored(rel: Path) -> bool:
    name = rel.name
    if name in IGNORED_FILENAMES:
        return True
    lower = name.lower()
    if lower.endswith(IGNORED_SUFFIXES) or ".bak" in lower:
        return True
    return False


def iter_overlay_files() -> list[Path]:
    if not OVERLAY_ROOT.exists():
        return []
    files: list[Path] = []
    for p in sorted(OVERLAY_ROOT.rglob("*")):
        if p.is_file():
            rel = p.relative_to(OVERLAY_ROOT)
            if not is_ignored(rel):
                files.append(rel)
    return files


def cmd_status(mod_root: Path) -> int:
    rels = iter_overlay_files()
    same = modified = missing_in_game = 0
    for rel in rels:
        src = OVERLAY_ROOT / rel
        dst = mod_root / rel
        if not dst.exists():
            print(f"[MISSING IN GAME] {rel.as_posix()}")
            missing_in_game += 1
        elif sha256(src) != sha256(dst):
            print(f"[DIFF]            {rel.as_posix()}")
            modified += 1
        else:
            same += 1
    print(f"\nSummary: {same} in sync, {modified} modified, {missing_in_game} missing in game (total: {len(rels)})")
    return 0


def cmd_export(mod_root: Path, additions: list[str], dry_run: bool) -> int:
    rels = set(iter_overlay_files())
    for raw in additions:
        rel = Path(raw.replace("\\", "/"))
        if rel.is_absolute():
            print(f"Error: --add path must be relative to mod root: {raw}", file=sys.stderr)
            return 2
        if is_ignored(rel):
            print(f"Skipping ignored file: {rel.as_posix()}", file=sys.stderr)
            continue
        rels.add(rel)

    copied = missing = skipped = 0
    for rel in sorted(rels):
        src = mod_root / rel
        dst = OVERLAY_ROOT / rel
        if not src.exists():
            print(f"[MISSING IN GAME] {rel.as_posix()}")
            missing += 1
            continue
        if dst.exists() and sha256(src) == sha256(dst):
            skipped += 1
            continue
        action = "WOULD COPY" if dry_run else "EXPORT"
        print(f"[{action}] {rel.as_posix()}")
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        copied += 1

    print(f"\nExport done: {copied} copied, {skipped} unchanged, {missing} missing in game.")
    return 0


def clean_cache(mod_root: Path, dry_run: bool) -> None:
    map_rwm = mod_root / "data" / "world" / "maps" / "base" / "map.rwm"
    if map_rwm.exists():
        print(f"[{'WOULD DELETE' if dry_run else 'DELETE'}] data/world/maps/base/map.rwm")
        if not dry_run:
            map_rwm.unlink()
    text_dir = mod_root / "data" / "text"
    if text_dir.exists():
        for bin_file in sorted(text_dir.glob("*.strings.bin")):
            rel = bin_file.relative_to(mod_root).as_posix()
            print(f"[{'WOULD DELETE' if dry_run else 'DELETE'}] {rel}")
            if not dry_run:
                bin_file.unlink()


def cmd_deploy(mod_root: Path, dry_run: bool, do_clean: bool) -> int:
    rels = iter_overlay_files()
    copied = skipped = 0
    for rel in rels:
        src = OVERLAY_ROOT / rel
        dst = mod_root / rel
        if dst.exists() and sha256(src) == sha256(dst):
            skipped += 1
            continue
        action = "WOULD COPY" if dry_run else "DEPLOY"
        print(f"[{action}] {rel.as_posix()}")
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        copied += 1

    if do_clean:
        clean_cache(mod_root, dry_run)

    print(f"\nDeploy done: {copied} copied, {skipped} unchanged.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("status", "export", "deploy"))
    parser.add_argument("--mod-root", default=DEFAULT_MOD_ROOT, help="Path to mods/Tsardoms-3.0")
    parser.add_argument("--add", action="append", default=[], help="Relative path to add on export")
    parser.add_argument("--dry-run", action="store_true", help="Show actions without copying/deleting")
    parser.add_argument("--clean-cache", action="store_true", help="Delete map.rwm and *.strings.bin on deploy")
    args = parser.parse_args()

    mod_root = Path(args.mod_root)
    if not mod_root.exists():
        print(f"Error: mod root does not exist: {mod_root}", file=sys.stderr)
        return 2

    if args.command == "status":
        return cmd_status(mod_root)
    if args.command == "export":
        return cmd_export(mod_root, args.add, args.dry_run)
    return cmd_deploy(mod_root, args.dry_run, args.clean_cache)


if __name__ == "__main__":
    raise SystemExit(main())
