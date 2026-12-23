"""Instrument verified guest kernel call sites without changing guest state."""
from pathlib import Path
import re

HEADER = r'''#pragma once
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <thread>
#include <functional>
namespace pong_resource {
inline bool enabled() {
    static const bool on = std::getenv("PONG_RESOURCE_TRACE") != nullptr;
    return on;
}
inline long long now() {
    return std::chrono::duration_cast<std::chrono::microseconds>(
        std::chrono::steady_clock::now().time_since_epoch()).count();
}
inline void record(const char* api, unsigned site, unsigned a, unsigned b,
                   unsigned flags, unsigned result, unsigned outbase,
                   unsigned outsize, long long start) {
    static std::mutex mutex;
    std::lock_guard<std::mutex> lock(mutex);
    static FILE* file = std::fopen("pong_resource_trace.csv", "w");
    static unsigned count = 0;
    if (!file || count >= 500000) return;
    if (!count++) std::fprintf(file,"us,duration_us,thread,api,site,arg1,arg2,flags,result,outbase,outsize\n");
    std::fprintf(file,"%lld,%lld,%zu,%s,%08x,%u,%u,%08x,%08x,%08x,%u\n",
        start,now()-start,std::hash<std::thread::id>{}(std::this_thread::get_id()),
        api,site,a,b,flags,result,outbase,outsize);
    if (count % 256 == 0 || count == 500000) std::fflush(file);
}
}
'''
TARGETS = {
    "sub_8242DB98", "sub_8242C3C0", "sub_8242D5F0",
    "sub_82566AC8", "sub_82567738", "sub_82567368",
}
EXPECTED = {"NtAllocateVirtualMemory": 8, "NtFreeVirtualMemory": 3,
            "MmAllocatePhysicalMemoryEx": 1, "NtReadFile": 2,
            "NtWaitForSingleObjectEx": 1, "NtCreateFile": 1}

def patch(folder):
    folder = Path(folder)
    seen = set()
    counts = {}
    pending = {}
    for path in folder.glob("tabletennis_recomp.*.cpp"):
        source = path.read_text(encoding="utf-8")
        if '#include "pong_resource_trace.h"' in source:
            raise ValueError("Resource trace already installed")
        def function(m):
            if m[1] not in TARGETS:
                return m[0]
            if m[1] in seen:
                raise ValueError("Duplicate function " + m[1])
            seen.add(m[1])
            def call(c):
                api = c[2]
                if api not in EXPECTED:
                    return c[0]
                counts[api] = counts.get(api, 0) + 1
                virtual = api in ("NtAllocateVirtualMemory", "NtFreeVirtualMemory")
                a = "REX_LOAD_U32(p1)" if virtual else "p1"
                b = "REX_LOAD_U32(p2)" if virtual else ("ctx.r9.u32" if api == "NtReadFile" else "p2")
                after_a = "REX_LOAD_U32(p1)" if virtual else "0"
                after_b = "REX_LOAD_U32(p2)" if virtual else "0"
                return c[1] + "{\n\tif (pong_resource::enabled()) {\n" + (
                    "\tconst unsigned p1=ctx.r3.u32, p2=ctx.r4.u32, flags=ctx.r5.u32;\n"
                    f"\tconst unsigned a={a}, b={b};\n"
                    "\tconst auto start=pong_resource::now();\n"
                    f"\t__imp__{api}(ctx, base);\n"
                    f"\tpong_resource::record(\"{api}\", {c[3]}, a,b,flags,ctx.r3.u32,{after_a},{after_b},start);\n"
                    f"\t}} else {{ __imp__{api}(ctx, base); }}\n\t}}"
                )
            return re.sub(r'(ctx\.lr = (?:0x[0-9A-Fa-f]+);\s*)__imp__(\w+)\(ctx, base\);',
                lambda c: call_with_site(c, call), m[0])
        updated = re.sub(r'DEFINE_REX_FUNC\((\w+)\) \{.*?(?=\nDEFINE_REX_FUNC|\Z)', function, source, flags=re.S)
        if updated != source:
            pending[path] = '#include "pong_resource_trace.h"\n' + updated
    if seen != TARGETS or counts != EXPECTED:
        raise ValueError(f"Unexpected resource call sites: {seen}, {counts}")
    (folder / "pong_resource_trace.h").write_text(HEADER, encoding="utf-8")
    for path, source in pending.items():
        path.write_text(source, encoding="utf-8", newline="\n")
    print("Installed resource probes:", counts, flush=True)

def call_with_site(match, callback):
    return callback((match[0], match[1], match[2], re.search(r'0x[0-9A-Fa-f]+', match[1])[0]))
