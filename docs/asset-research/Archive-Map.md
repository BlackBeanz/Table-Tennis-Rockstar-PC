# Archive Map

Inventory from the supplied **stock** archive map: 11 top-level RPFs, 2,692 recursive file-entry records (nested RPF containers counted alongside their contents), and 71 loose files. This is not a census of internal XECK textures or runtime-loaded resources. The separate 12-player configuration snapshot adds Peter and is not the same revision.

| Archive | Entry records | Main resource classes |
|---|---:|---|
| `assets/assets.rpf` | 2049 | 609 anim, 433 cm, 432 sps, 234 xml, 119 fxc |
| `assets/audio/X360Banks/X360Banks.rpf` | 198 | 99 xsb, 99 xwb |
| `assets/resource/ambients/ambients.rpf` | 15 | 15 xeck |
| `assets/resource/characters/characters.rpf` | 111 | 55 rpf, 55 xeck, 1 txt |
| `assets/resource/charlowres/charlowres.rpf` | 111 | 55 rpf, 55 xeck, 1 txt |
| `assets/resource/crowd/crowd.rpf` | 8 | 8 xeck |
| `assets/resource/flash/flash.rpf` | 17 | 17 xeck |
| `assets/resource/level/level.rpf` | 43 | 21 rpf, 21 xeck, 1 txt |
| `assets/resource/portraits/portraits.rpf` | 76 | 76 xeck |
| `assets/resource/props/props.rpf` | 23 | 11 rpf, 11 xeck, 1 txt |
| `assets/resource/table/table.rpf` | 41 | 20 rpf, 20 xeck, 1 txt |

## Reconstructed configuration directories

From the separately supplied 12-player assets.rpf using the directory-aware RPF0 parser. Counts are file entries, aggregated by subsystem; folder names indicate scope, not full format knowledge.

| Directory | Files |
|---|---:|
| `(root)` | 3 |
| `anim` | 2 |
| `audio` | 4 |
| `audio/tdfiles` | 100 |
| `bound` | 3 |
| `camera` | 609 |
| `characters` | 1 |
| `fx` | 7 |
| `fx/tex` | 13 |
| `icons` | 2 |
| `level` | 1 |
| `props` | 1 |
| `props/ball` | 8 |
| `props/light_shaft` | 13 |
| `props/light_shaft_single` | 4 |
| `rmptx/levelfx` | 10 |
| `rmptx/rmptxemitter` | 4 |
| `strtbl` | 1 |
| `tune/ai` | 1 |
| `tune/audio` | 2 |
| `tune/camera` | 11 |
| `tune/camera/inline_focus_1` | 26 |
| `tune/camera/inline_lunge_1` | 26 |
| `tune/camera/inline_miniemote` | 50 |
| `tune/camera/inline_miss_far` | 50 |
| `tune/camera/inline_miss_near` | 26 |
| `tune/camera/inline_netglance` | 14 |
| `tune/camera/inline_netstop_center` | 14 |
| `tune/camera/inline_netstop_side` | 14 |
| `tune/camera/inline_out_center` | 26 |
| `tune/camera/inline_out_side` | 26 |
| `tune/camera/inline_serve` | 50 |
| `tune/camera/inline_serveready` | 50 |
| `tune/camera/inline_tableedge_center` | 14 |
| `tune/camera/inline_tableedge_side` | 14 |
| `tune/camera/sidecam` | 12 |
| `tune/camera/swingcam` | 14 |
| `tune/character` | 4 |
| `tune/charviewer` | 1 |
| `tune/credits` | 2 |
| `tune/cutscene` | 176 |
| `tune/dialogs` | 5 |
| `tune/frontend` | 1 |
| `tune/helptips` | 1 |
| `tune/input` | 1 |
| `tune/intensity` | 1 |
| `tune/itz` | 1 |
| `tune/level` | 33 |
| `tune/materials` | 23 |
| `tune/movies` | 1 |
| `tune/net` | 2 |
| `tune/settings` | 1 |
| `tune/shaders/db` | 432 |
| `tune/shaders/lib` | 120 |
| `tune/shadows` | 21 |
| `tune/stats` | 2 |
| `tune/tables` | 1 |
| `tune/tourney` | 5 |
| `tune/training` | 1 |
| `tune/unlockables` | 2 |

## Loose files

Bink (.bik) variants use suffixes _p and _w in many cases; their exact display-selection rules remain unverified.

- `$SystemUpdate`: 1 files
- `default.xex`: 1 files
- `movies`: 69 files

## Local inventory refresh

Run Asset Studio **Research > Map all game files**, or `python archive_map.py <game-root> --output <new-json>`. Then run `python inventory_index.py <map.json> --output <new-csv>`. The CSV lists archive/member paths, extensions, sizes, detected compression and kind; never includes raw payloads. Map the active extracted root, not a stale ISO.
