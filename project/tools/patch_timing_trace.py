"""Optional local runtime probes; run after native hash-verified patches."""
from pathlib import Path
import re

TARGETS = {"sub_"+x for x in ("822BC590","822C08D8","8214FC90","8235B750","8215D158","8215CFD0","82378448","821C52F0")}
HEADER = r'''#pragma once
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <thread>
#include <functional>
namespace pong_trace {
inline void event(const char* name, unsigned target=0) {
    static const bool enabled = std::getenv("PONG_TRACE") != nullptr;
    if (!enabled) return;
    static std::mutex lock;
    std::lock_guard<std::mutex> guard(lock);
    static std::FILE* out = std::fopen("pong_timing_trace.csv", "w");
    static unsigned count = 0;
    if (!out || count >= 500000) return;
    static const auto start = std::chrono::steady_clock::now();
    if (count++ == 0) std::fprintf(out,"us,thread,event,target\n");
    auto us = std::chrono::duration_cast<std::chrono::microseconds>(
        std::chrono::steady_clock::now()-start).count();
    std::fprintf(out,"%lld,%zu,%s,%08x\n",static_cast<long long>(us),
        std::hash<std::thread::id>{}(std::this_thread::get_id()),name,target);
    if (count % 256 == 0 || count == 500000) std::fflush(out);
}
}
'''
def patch(folder):
    folder = Path(folder)
    seen = set()
    pending = {}
    for path in folder.glob("tabletennis_recomp.*.cpp"):
        source = path.read_text(encoding="utf-8")
        if '#include "pong_trace.h"' in source:
            raise ValueError("Trace already installed; regenerate before patching")
        def edit(m):
            name, body = m.group(1), m.group(0)
            if name not in TARGETS:
                return body
            if name in seen:
                raise ValueError("Duplicate "+name)
            seen.add(name)
            body, n = re.subn(r'REX_FUNC_PROLOGUE\(\);', lambda _: 'REX_FUNC_PROLOGUE();\n\tpong_trace::event("'+name+'");', body, count=1)
            if n != 1:
                raise ValueError("Missing prologue "+name)
            if name in {"sub_822BC590","sub_822C08D8"}:
                body = re.sub(r'(ctx\.lr = 0x([0-9A-Fa-f]+);\s*)(REX_CALL_INDIRECT_FUNC\(ctx\.ctr\.u32\);)', lambda a: a[1]+'pong_trace::event("indirect_'+a[2]+'", ctx.ctr.u32);\n\t'+a[3], body)
            return body
        updated = re.sub(r'DEFINE_REX_FUNC\((\w+)\) \{.*?(?=\nDEFINE_REX_FUNC|\Z)',edit,source,flags=re.S)
        if updated != source:
            first, rest = updated.split("\n",1)
            pending[path] = first+'\n#include "pong_trace.h"\n'+rest
    if seen != TARGETS:
        raise ValueError("Missing probes: "+str(TARGETS-seen))
    (folder/"pong_trace.h").write_text(HEADER,encoding="utf-8")
    for path, source in pending.items():
        path.write_text(source,encoding="utf-8",newline="\n")
    print("Installed runtime probes:",len(seen),flush=True)
