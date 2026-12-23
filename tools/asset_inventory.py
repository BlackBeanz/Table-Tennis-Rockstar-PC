"""Inventory extracted Xbox 360 game files without changing them."""
import argparse
import hashlib
import json
from pathlib import Path

def inventory(root):
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.is_symlink():
            continue
        h = hashlib.sha256()
        with p.open("rb") as f:
            header = f.read(32)
            h.update(header)
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        yield {"path": p.relative_to(root).as_posix(), "size": p.stat().st_size,
               "extension": p.suffix.lower(), "header_hex": header.hex(),
               "magic": header[:4].decode("ascii", errors="replace"),
               "sha256": h.hexdigest()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Extracted game directory, not ISO")
    parser.add_argument("--output", type=Path, default=Path("asset_inventory.json"))
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output.resolve()
    if not root.is_dir():
        parser.error("root must be an extracted game directory")
    if output.is_relative_to(root):
        parser.error("output must be outside the original game directory")
    entries = list(inventory(root))
    with output.open("x", encoding="utf-8") as f:
        json.dump({"files": entries}, f, indent=2)
    print(f"Inventoried {len(entries)} files: {output}")

if __name__ == "__main__":
    main()
