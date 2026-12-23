"""Collect RPF0 metadata candidates without extracting or modifying assets."""
import argparse
import json
import re
import struct
from pathlib import Path

def probe(path):
    with path.open("rb") as f:
        header = f.read(32)
        if len(header) != 32 or header[:4] != b"RPF0":
            raise ValueError(f"Not RPF0: {path}")
        words = struct.unpack("<7I", header[4:])
        f.seek(0)
        data = f.read(4 * 1024 * 1024)
    return {"size": path.stat().st_size, "header_hex": header.hex(),
            "header_words_le": words,
            "prefix_hex": data[:512].hex(),
            "scan_bytes": len(data),
            "strings": [{"offset": m.start(), "text": m.group().decode("ascii")}
                        for m in re.finditer(rb"[ -~]{6,160}", data)][:5000]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--output", type=Path, default=Path("rpf_probe.json"))
    a = p.parse_args()
    root = a.root.resolve()
    out = a.output.resolve()
    if not root.is_dir() or out.is_relative_to(root):
        p.error("Use an extracted directory and output outside it")
    result = {}
    for path in sorted(root.rglob("*.rpf")):
        if path.is_symlink():
            continue
        result[path.relative_to(root).as_posix()] = probe(path)
    with out.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"Probed {len(result)} archives: {out}")

if __name__ == "__main__":
    main()
