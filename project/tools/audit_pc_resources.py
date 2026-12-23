"""Read-only inventory and candidate call-site audit; no game data is copied."""
import argparse
import csv
import re
from pathlib import Path
from collections import Counter

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument("--output", type=Path, default=Path("pc_resource_audit"))
    args = p.parse_args()
    root = args.root.resolve()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    assets = root / "dist" / "assets"
    generated = root / "project" / "generated" / "default"
    if not assets.is_dir() or not generated.is_dir():
        p.error("Expected a prepared build with dist/assets and project/generated/default")
    totals = Counter()
    with (out / "assets.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["path", "bytes", "extension", "magic_hex"])
        for path in sorted(assets.rglob("*")):
            if not path.is_file() or path.is_symlink():
                continue
            size = path.stat().st_size
            with path.open("rb") as src:
                magic = src.read(4).hex()
            w.writerow([path.relative_to(assets).as_posix(), size, path.suffix.lower(), magic])
            totals[path.suffix.lower()] += size
    patterns = {
        "allocation": r"__imp__(?:__)?(?:NtAllocateVirtualMemory|NtFreeVirtualMemory|MmAllocatePhysicalMemory(?:Ex)?|MmFreePhysicalMemory|ExAllocatePool(?:WithTag)?|ExFreePool|RtlAllocateHeap|RtlFreeHeap|XMemAlloc|XMemFree)\b",
        "storage": r"__imp__(?:__)?(?:NtOpenFile|NtCreateFile|NtReadFile|NtWriteFile|NtClose|NtQueryInformationFile|NtSetInformationFile|NtQueryDirectoryFile|XContentOpenFile)\b",
        "memory_query": r"__imp__(?:__)?(?:MmQueryStatistics|NtQueryVirtualMemory|MmQueryAddressProtect|MmQueryAllocationSize)\b",
        "async": r"__imp__(?:__)?(?:NtWaitForSingleObject(?:Ex)?|NtWaitForMultipleObjects(?:Ex)?|KeWaitForSingleObject|KeWaitForMultipleObjects)\b",
    }
    patterns = {k: re.compile(v) for k,v in patterns.items()}
    decl = re.compile(r"DEFINE_REX_FUNC\((\w+)\)")
    counts = Counter()
    with (out / "guest_calls.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file","line","function","category","symbol"])
        for path in sorted(generated.glob("tabletennis_recomp.*.cpp")):
            fn = ""
            with path.open(encoding="utf-8") as src:
                for n,line in enumerate(src,1):
                    m = decl.search(line)
                    if m:
                        fn = m[1]
                    for category, pattern in patterns.items():
                        for match in pattern.finditer(line):
                            w.writerow([path.name,n,fn,category,match[0]])
                            counts[category] += 1
    with (out / "summary.txt").open("w",encoding="utf-8") as f:
        for k,v in sorted(totals.items()):
            print(f"asset_bytes {k}: {v}",file=f)
        for k,v in sorted(counts.items()):
            print(f"candidate_calls {k}: {v}",file=f)
        print("Static candidates only; not allocation sizes, runtime activity or proof of limits.",file=f)
    print("Audit written to",out.resolve())

if __name__ == "__main__":
    main()
