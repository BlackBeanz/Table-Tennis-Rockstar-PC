"""Local-only candidate discovery and bounded entry tracing for the third-actor experiment."""
import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import re
import shutil

FUNC = re.compile(r'^\s*DEFINE_REX_FUNC\((sub_[0-9a-fA-F]{8})\)\s*\{', re.M)
CALL = re.compile(r'\b(?:__imp__)?(sub_[0-9a-fA-F]{8})\s*\(\s*ctx\s*,\s*base\s*\)')
ANCHORS = {"sub_82160698": "match-frame (verified main)", "sub_822FBD50": "frontend-observation (verified main)"}
KEYWORDS = ("plrPlayerMgr", "plrPlayer", "PlayerBufferSize", "crCharacter", "CharacterModel", "ModelNameLod0Var1")
TRACE_MARK = "// PONG_DOUBLES_LAB_ENTRY"
HEADER = "doubles_spawn_trace.h"

def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def functions(folder):
    index = {}
    for path in sorted(folder.glob("*_recomp.*.cpp")):
        text = path.read_text(encoding="utf-8")
        matches = list(FUNC.finditer(text))
        for i, match in enumerate(matches):
            end = matches[i+1].start() if i+1 < len(matches) else len(text)
            body = text[match.end():end]
            name = match[1]
            if name in index:
                raise ValueError(f"Duplicate generated symbol: {name}")
            index[name] = {"file": path.name, "hash": sha(text[match.start():end]),
                           "calls": set(CALL.findall(body)) - {name},
                           "hits": [k for k in KEYWORDS if k.lower() in body.lower()],
                           "size": body.count("\n")}
    if not index:
        raise ValueError("No generated recomp functions found. Run codegen first.")
    return index

def distances(edges, start, depth=3):
    result = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if result[node] == depth:
            continue
        for nxt in sorted(edges.get(node, ())):
            if nxt not in result:
                result[nxt] = result[node] + 1
                queue.append(nxt)
    return result

def make_report(folder, limit=32, extra=()):
    idx = functions(folder)
    if not set(ANCHORS) <= idx.keys():
        raise ValueError("Retail anchor functions absent; do not use this probe on an unverified title update.")
    edges = {n: v["calls"] & idx.keys() for n, v in idx.items()}
    rev = {n: set() for n in idx}
    for n, targets in edges.items():
        for target in targets:
            rev[target].add(n)
    match = next(iter(ANCHORS))
    out = distances(edges, match)
    incoming = distances(rev, match)
    # Entry paths into the confirmed match loop and their immediate siblings;
    # these are leads only, not proof of player creation.
    siblings = Counter(c for p, d in incoming.items() if 0 < d <= 2 for c in edges[p])
    candidates = []
    for n, v in idx.items():
        reasons, score = [], 0
        if n in ANCHORS:
            reasons.append(ANCHORS[n]); score += 10000
        if v["hits"]:
            reasons.append("local text match: " + ", ".join(v["hits"])); score += 200
        if n != match and n in incoming:
            score += 65 // incoming[n]; reasons.append(f"caller distance {incoming[n]}")
        if n != match and n in out:
            score += 30 // out[n]; reasons.append(f"callee distance {out[n]}")
        if siblings[n] and n != match:
            score += min(24, siblings[n] * 8); reasons.append("shares a match-loop caller")
        if n in extra:
            score += 5000; reasons.append("explicit user-selected candidate")
        if score:
            # Prefer less generic targets; do not mistake high fan-in helper calls for constructors.
            score -= min(20, len(rev[n]) // 4)
            candidates.append(dict(function=n, file=v["file"], sha256=v["hash"], score=score,
                                   reasons=reasons, direct_call_count=len(edges[n]),
                                   direct_caller_count=len(rev[n]), lines=v["size"],
                                   calls=sorted(edges[n])[:50], callers=sorted(rev[n])[:50]))
    missing = set(extra) - idx.keys()
    if missing:
        raise ValueError("Unknown explicit symbols: " + ", ".join(sorted(missing)))
    candidates.sort(key=lambda x: (-x["score"], x["function"]))
    return {"schema": 1, "purpose": "third-actor candidate discovery, not an actor spawn",
            "generated_function_count": len(idx), "direct_edges": sum(map(len, edges.values())),
            "anchors": ANCHORS, "trace_limit": limit, "selected": candidates[:limit],
            "other_candidates": candidates[limit:limit+160],
            "notes": ["Scores are heuristics; no constructor/ABI is established.",
                      "Report includes addresses and graph metadata only, no generated code."]}

def install(folder, report):
    if report.get("schema") != 1 or not 2 <= len(report["selected"]) <= 64:
        raise ValueError("Invalid trace manifest or too many functions.")
    wanted = {x["function"]: x for x in report["selected"]}
    if len(wanted) != len(report["selected"]) or not set(ANCHORS) <= wanted.keys():
        raise ValueError("Invalid trace manifest: duplicate/missing anchors.")
    original = functions(folder)
    for n, e in wanted.items():
        v = original.get(n)
        if not v or v["file"] != e["file"] or v["hash"] != e["sha256"]:
            raise ValueError(f"Stale generated code for {n}; regenerate/scan again.")
    pending = {}
    seen = set()
    for filename in sorted({v["file"] for v in wanted.values()}):
        path = folder / filename
        text = path.read_text(encoding="utf-8")
        if TRACE_MARK in text or f'#include "{HEADER}"' in text:
            raise ValueError("Trace already installed; regenerate clean generated sources.")
        def edit(m):
            n = m[1]
            if n not in wanted:
                return m[0]
            seen.add(n)
            # ctx is the guest-register context provided by the ReXGlue function macro.
            return (m[0] + "\n\t" + TRACE_MARK + "\n\t"
                    + f'::pong_doubles_lab::record<0x{n[4:]}u>(ctx.r3.u32, ctx.r4.u32, ctx.r5.u32, ctx.r6.u32);\n')
        updated = FUNC.sub(edit, text)
        first, separator, rest = updated.partition("\n")
        if not separator:
            raise ValueError(f"Unexpected generated source format: {filename}")
        pending[path] = f'{first}\n#include "{HEADER}"\n{rest}'
    if seen != wanted.keys():
        raise ValueError("Trace target disappeared; no files changed.")
    header = Path(__file__).with_name(HEADER)
    if not header.is_file():
        raise ValueError("Probe header missing.")
    shutil.copyfile(header, folder / HEADER)
    for path, source in pending.items():
        path.write_text(source, encoding="utf-8", newline="\n")
    print(f"Installed bounded entry probes in {len(seen)} functions ({len(pending)} local files).")

def prepare(folder, report_path, limit=32, extra=(), trace=True):
    report = make_report(folder, limit, extra)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(f"Scan: {report['generated_function_count']} functions; {len(report['selected'])} selected. {report_path}")
    if trace:
        install(folder, report)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--generated", type=Path, required=True)
    p.add_argument("--report", type=Path, default=Path("Pong-DoublesSpawn-Scan.json"))
    p.add_argument("--limit", type=int, choices=range(4,65), default=32, metavar="4..64")
    p.add_argument("--extra", nargs="*", default=[])
    p.add_argument("--install", action="store_true", help="Modify locally generated sources; never use on a production checkout.")
    a = p.parse_args()
    prepare(a.generated, a.report, a.limit, a.extra, a.install)

if __name__ == "__main__":
    main()
