# Frame Rate and Timing

Research snapshot: 2026-12-22. Branch: `experimental/unlocked-framerate`, based on `experimental/advanced-graphics`.

## Objective
Deliver genuine 120 FPS initially, without changing gameplay speed. Preserve 60 FPS compatibility. Do not count duplicate frames or UI redraws as new game frames. Native VSync is deferred.

## Confirmed source observations
- `project/src/frame_pacer.cpp` currently sets `g_target_fps = 60` regardless of requested FPS. Its comment describes fixed 1/60 simulation advancement; this is a source assertion, not yet independently validated at runtime.
- `project/src/main.cpp` exposes 60/120/144/240/uncapped options and a VdSwap hook. Guest VSync is disabled in the existing graphics path; host pacing controls submission.
- Host submission and Present timing are not proof of unique game frames or physical display scanout.
- `sub_8235B750` calls `__imp__VdSwap` at guest instruction 0x8235B930 (return address 0x8235B934), generated file `tabletennis_recomp.3.cpp`.

## Function map
| Guest function | Observation / interpretation | Confidence |
|---|---|---|
| sub_8235B750 | Common swap routine | Confirmed |
| sub_8214FC90 | Counter increment and apparent alternating buffer selection; likely primary presentation | Inferred role |
| sub_8235BDC0 | Graphics preparation and presentation | Inferred |
| sub_82367938 | Conditional swap, critical section and event wait; likely background synchronization | Inferred |
| sub_8235B5E0 | Shared operation before presentation | Observed call relationship; semantics unknown |
| sub_8246B7A0 | Clock-related candidate, recomp.6.cpp | Observed candidate; role unknown |
| sub_82568800 | Likely performance-counter frequency helper, recomp.28.cpp | Inferred |
| sub_825681C8 | Clock-related candidate, recomp.81.cpp | Observed candidate; role unknown |
| sub_82568CC0 | Wait-related candidate, recomp.41.cpp | Observed candidate; role unknown |

## Guest memory candidates
| Address | Proposed role |
|---|---|
| 0x825C9010 | Presentation counter |
| 0x825EB9F4 | Active buffer index |
Both require runtime validation. Object offsets 20512 and 20516 may relate to frequency conversion, but are not established simulation timestep fields. Addresses are build-specific; verify against the local generated source before use.

## Audit procedure
Generated source is local to the user's game build, not committed. Run `py -3 project/tools/audit_guest_timing.py` from repository root. Scanner recognizes `DEFINE_REX_FUNC` declarations. Initial corrected scan yielded 13 matches including registration entries, with five named generated functions and no direct timestep constant matches. Absence of literal matches does not rule out constants loaded from guest memory. Scanner commits: `6469c1f3a387655d9bf52ee58a45a7ccbf436d43`, `7626b387c7ec3dec524eb1474eee1190b0467ef1`.

Local evidence: timing_candidates.csv, timing_references.txt, timing_deep_audit.txt, engine_timestep_audit.txt and subsequent function dumps. Keep proprietary generated code and game assets out of public documentation.

## Next steps
1. Trace callers of sub_8214FC90 and clock candidates to identify simulation update ownership.
2. Instrument guest presentation counter, simulation update count, host Present count and wall-clock duration independently.
3. Preserve synchronization and global clocks. Evaluate independent render cadence with fixed 60 Hz simulation; variable timestep only if supported by the engine.
4. Compare 60 and 120 FPS under identical settings: match duration, ball trajectory, input response, animation, AI, audio, frame pacing and VRAM.
5. Enable higher rates only after genuine frame production and unchanged game speed are verified.

## Status
Research only. No validated unlocked-FPS implementation. The simulation update loop and interpolation feasibility remain unresolved. Do not remove the 60 FPS limiter as a standalone fix.


## Runtime instrumentation (2026-12-22)
Static extraction shows sub_822BC590 contains a conditional presentation loop, not necessarily the main match loop. sub_8214FC90 alternates buffer indices after submission. sub_822C08D8 advances counters and invokes indirect callbacks. Do not assume these are physics updates.

The experimental setup installs patch_timing_trace.py after native hash verification. Set PONG_TRACE=1 before launching tabletennis.exe to record pong_timing_trace.csv in the process working directory. Eight function entry probes and indirect calls in sub_822BC590 and sub_822C08D8 record monotonic microseconds, thread hash, event name and target address. Limit: 500000 events. Exit normally to flush output. Remove the environment variable to disable recording. Collect a 60 Hz match baseline before attempting any pacing changes. No timestep or limiter changes are made by this patch. Build and runtime validation remain pending; tracing overhead can affect performance.
