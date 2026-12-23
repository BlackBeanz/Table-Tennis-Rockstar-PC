# PC resource system

Experimental branch based on unlocked-framerate. Preserve original assets, saves, Asset Studio RC1 archive compatibility and 60 Hz gameplay baseline.

## Confirmed source entry points
- project/sdk-overrides/rex_app.cpp mounts ISO via DiscImageDevice and accepts directory game roots. It conditionally initializes the ReXGlue CRT heap using rexcrt_heap_size_mb. This is not proof that the game's own resource pools use that heap.
- setup_build.py uses ReXGlue v0.10.0 and prepares dist/assets. The guest-generated source is local.
- Xbox 360 has 512 MiB shared memory; the native host's available RAM does not imply the guest address space or resource pools can be expanded safely.

## Phase 1: read-only audit
Run `py -3 project/tools/audit_pc_resources.py` from a prepared project. Output pc_resource_audit contains asset sizes/magic, candidate imported allocation/storage/wait calls and summary. No proprietary asset content or generated source is exported. Static scan misses indirect calls and custom allocators; no limit has been proven.

## Phase 2: storage
Measure ISO versus extracted directory with identical assets. Resolve actual guest resource paths and archive loader. Implement archive-level overrides first, then per-resource overrides only after verifying RPF lookup, compression, alignment and relocation semantics. Preserve original archives. Cache host-side immutable data with bounded budgets, invalidation and asynchronous reads; avoid redundant copies and measure OS cache benefit first.

## Phase 3: memory
Instrument guest allocation sizes, failures, pool high-water marks and lifetime; distinguish guest address reservations, committed host RAM, working set, GPU dedicated/shared memory. Inspect CRT heap configuration and game-specific allocator independently. Do not expand guest address ranges blindly. Test individual pool increases with rollback. Host cache targets 256/512/1024 MiB are provisional experiments, not engine limits. Keep VRAM budget separate, particularly on 4 GiB GPUs.

## Phase 4: performance integration
Compare cold/warm loading, character selection, match transitions, frame time p50/p95/p99, I/O latency, memory high-water marks and gameplay correctness. Test 60 Hz first; then combine with independently validated higher render rates. Avoid moving guest simulation to workers until ownership and synchronization are known.

## Status
Branch and read-only audit implemented; no filesystem behavior, memory limit or frame-rate changes made in this pass. Local audit and Windows build not yet validated. Wiki mirror only, not published to GitHub wiki.
