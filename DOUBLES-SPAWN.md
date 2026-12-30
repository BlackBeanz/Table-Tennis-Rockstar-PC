# Project Pong — Doubles Spawn Lab v0.1

This branch is an isolated development build of the retail recomp. The first milestone is a
third, visible player actor on the local player's half of the court. It is **not achieved yet**.
The probe is a read-only (with respect to guest state) reconnaissance step, not a doubles mode.

## Why we need a trace

The extracted scene graph has one `plrPlayerMgr` element. PlayerBufferSize is a memory
budget, not a count. The character roster is data for available selectable characters,
not the live player list. Duplicating these blind or copying a live player allocation
could corrupt owning pointers or the render, animation and cleanup state.

The retail recomp already has a hash-checked match-frame hook at `sub_82160698` and
a frontend observer at `sub_822FBD50`. Neither is known to be a player constructor.
The lab scans **locally generated** code for calls near that match frame and
player-manager keywords, then adds optional entry counters and sparse argument traces.
Calls through function pointers may be missed. None of the reported candidates are an
established spawn ABI.

## Windows test

Use a fresh checkout of `experimental/doubles-spawn` in a different directory from your
working game. Use the supported base retail ISO, not TU2-generated code.
From the repository root in PowerShell:

```powershell
python project/tools/setup_build.py --iso "C:\path\to\TableTennis.iso" --doubles-trace
cd dist
.\tabletennis.exe
```

Optionally add `--sdk "C:\path\to\sdk"` to reuse the matched v0.10.0 SDK.
The normal installer without `--doubles-trace` does not instrument the game.

1. Wait at the menus for a few seconds.
2. Start a normal singles exhibition with two distinct characters.
3. Play one point, quit to the main menu, and start one more exhibition with different characters.
4. Exit normally. Save or copy the files below before relaunching (the trace is overwritten).
5. Send **only** these small reports, from the isolated build's `dist` folder:
   - `Pong-DoublesSpawn-Scan.json`
   - `Pong-DoublesSpawn-Trace.tsv`

The TSV is written to the working directory (use the direct command above). It contains
monotonic elapsed time, sparse entry counts, guest r3–r6 values and an approximate
match-loop epoch; the latter is only a breadcrumb and not authoritative match state.
The probe does not read guest memory behind register values. No original game source,
models or executables are included in the reports. Capturing a new scan and install
requires fresh local codegen; the existing native patch verification stays intact.

To scan without compiling, add `--prepare-only` to the setup command. To scan and
not install probes after normal preparation, use:

```powershell
python project/tools/doubles_spawn_probe.py --generated project/generated/default --report dist/Pong-DoublesSpawn-Scan.json
```

Extra candidate addresses can be added to a new build with repeatable
`--doubles-probe sub_XXXXXXXX` flags; use real names from the local report, never guessed addresses.

## Third-actor implementation gates

* Confirm the actual player creation/registration path and ownership from the local
  call evidence, observing both ordinary actors; verify version/signature first.
* Attempt exactly one extra actor through that same validated allocation and registration
  pathway, with an independent transform and animation instance, positioned off
  the active player's shoulder. Keep its paddle/ball/collision and controller
  ownership outside of gameplay if the validated render path permits it.
* Confirm visibility, intact singles rally and clean match exit/restart.
  Stop on allocation, animation, render or cleanup failure. Do not proceed to AI,
  doubles rules, hit ownership or teammate movement until this is stable.

No assets.rpf changes are needed for this probe; no pace patch is installed by it.
Only disc-derived resources on the local machine are used. This is a source-level
experiment: the Windows executable must be built locally from the supported retail ISO.
