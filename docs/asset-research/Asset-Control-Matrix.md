# Asset Control Matrix

Project Pong supports local, user-supplied game data and source-only editing tools. "Mapped" means identified by path, structure or static analysis; it does not imply safe replacement. "Verified" means the user reported in-game success for the particular method tested; it is not a guarantee for every asset.

| Area | Status | Evidence / boundary |
|---|---|---|
| Character diffuse, normal, specular textures | Verified | Base and full mip replacements; normal channel converter; 2048 shirts passed selection, distant LOD, replay and match tests. |
| Character low-resolution files | Verified | Separate charlowres archives; sync matching outfit/LOD, don't assume one file controls all cameras. |
| Tables, nets, paddles | Verified | Full mip replacements, including rectangular net logo; previously observed cross-arena line caching is a separate runtime issue. |
| Level textures | Verified for sampled arenas | China court mat and full rectangular mip test passed; level edits can join usual build queue. Further arenas need their own test. |
| Hair/model geometry | Partial | Hair swap passed transitions; external shoes fitted and UV correction worked; topology/rig/material assumptions remain. |
| Cloth-model import | Blocked | Shirt/torso experiment caused invisible subsequent characters and loading freeze; keep stock cloth structures. |
| Paddles / arena meshes | Partial | Geometry edits tested in select models; arbitrary imports not certified. |
| Roster and profile | Verified ≤12 | Stock + Peter; 13-player UI can work but Exhibition first serve hangs. No engine ceiling inferred. |
| Names/localization | Verified on patched archive | Name keys can be added/renamed; outfit labels and customized biography supported at the string layer. |
| Random / selection | Verified for functioning 12-player menu | Active PC Flash and data must agree. Art can still be wrong; 13+ unsupported. |
| Character portraits/loading cards | Partial | 720p loading image passed; 1080p hung. Per-character portrait aliases exist; independent Flash carousel art not yet solved. |
| Audio metadata | Mapped | 99 TD descriptors, 94 dynamic + 5 static registered banks, 99 XSB/XWB pairs in stock map. Peter still inherits Jesper audio. |
| Audio replacement | Experimental | Earlier replacement produced an archive, but in-game playback wasn't confirmed. No arbitrary new banks verified. |
| Arena audio / announcer / HUD | Mapped | Names and TD counts identified; engine cue routing still requires experiments. |
| AI XML | Partial | AI adjustment tested in-match; expanded bias matrices and career logic not verified. |
| Lighting, shader/material definitions | Mapped | SPS/FXC/XML paths located. No general shader compiler/import path certified. |
| Camera, cutscenes and animation | Mapped/partial | XML references identified; animation retargeting and camera formats remain research. |
| Ball physics and effects | Mapped | ball.bnd, ball.phys, tabletop.bnd, material/audio lists and FX identified; no general physics editor proven. |
| Crowd, ambient objects, referee | Mapped | Separate RPFs; new texture/model variants not verified. |
| Tournament, unlocks, stats, training | Mapped | XML paths identified; do not edit progression or saves during visual identity experiments. |
| Bink movies | Mapped | Loose .bik files; replacement and resolution constraints unverified. |
| Executable / runtime allocation | Separate engine project | Native RPF source, renderer, memory and engine roster capacity are not Asset Studio guarantees. |

## Archive architecture

See [Archive Map](Archive-Map.md) for counts and folder breakdown. Use the editor's Archive Explorer to search metadata. The asset library is not copied into the tool or wiki.

## Next research order

1. Preserve the 12-player five-archive set and save profile.
2. Peter: separate display text, menu art, 720p loading artwork, audio lookup and body/hair appearance.
3. Expand texture support to crowd and ambient objects one source at a time.
4. Identify scene/material/lighting references before experimental edits.
5. Map audio bank IDs and cue indices before adding original recordings or new banks.
6. Keep 13+ roster, cloth import and 1080p loading screen experiments out of supported projects.
