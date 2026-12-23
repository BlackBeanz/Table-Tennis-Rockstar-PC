"""Locate candidate guest timing functions without exporting retail code.
Run from any directory; output contains only function IDs, categories and line numbers.
"""
import argparse
import re
import csv
from pathlib import Path

PATTERNS = {
    "swap": re.compile(r"\b(?:__imp__)?(?:Tabletennis_)?VdSwap(?:_Hook)?\b", re.I),
    "clock": re.compile(r"\b(?:__imp__)?(?:KeQueryPerformanceCounter|KeQueryPerformanceFrequency|KeQuerySystemTime|NtQuerySystemTime|GetTickCount|QueryPerformanceCounter|XGetTickCount)\b", re.I),
    "wait": re.compile(r"\b(?:__imp__)?(?:KeDelayExecutionThread|NtDelayExecution|VdWaitForVBlank)\b", re.I),
    "step_constant": re.compile(r"\b(?:0x3c888889|0x3f91111111111111|0x3c888888|0x3d088889)\b|\b0\.016666[0-9]*", re.I),
}
FUNCTION = re.compile(r"\b(?:DEFINE_REX_FUNC|REX_FUNC|REX_FUNC_IMPL)\s*\(\s*((?:__imp__)?sub_[0-9a-fA-F]+)\s*\)|\bvoid\s+((?:__imp__)?sub_[0-9a-fA-F]+)\s*\(")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1] / "generated" / "default")
    p.add_argument("--output", type=Path, default=Path("timing_candidates.csv"))
    args = p.parse_args()
    files = sorted(args.root.rglob("*.cpp"))
    if not files:
        p.error("No generated C++ found; run the normal local build or prepare-only first.")
    count = 0
    with args.output.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["file", "line", "function", "category"])
        for path in files:
            function = "unknown"
            with path.open(encoding="utf-8", errors="replace") as src:
                for line_no, line in enumerate(src, 1):
                    match = FUNCTION.search(line)
                    if match:
                        function = match.group(1) or match.group(2)
                    for category, pattern in PATTERNS.items():
                        if pattern.search(line):
                            writer.writerow([path.relative_to(args.root).as_posix(), line_no, function, category])
                            count += 1
    print(f"Scanned {len(files)} files; {count} candidate hits written to {args.output}.")
    print("Candidates are heuristic, not verified simulation clocks. No game code was modified.")

if __name__ == "__main__":
    main()
