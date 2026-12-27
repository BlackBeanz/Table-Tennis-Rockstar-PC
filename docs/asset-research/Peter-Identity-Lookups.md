# Peter Identity Lookups

## Source evidence

- 12-player configuration snapshot: `assets/assets.rpf` SHA-256 `f087dd8c970c33867791b531837be1ca57ecf7404e1640e1a5efc8c4caf67fa7`.
- Retrieved 12-player PC menu: decoded `pongui_001.xeck` SHA-256 `5ce8e038653fbb9ad9683b95ec22b110a9c01d3e87f43b361dcd75158209ac35`; audited as patched 12-player legacy frontend. These are separate historical snapshots, not a verified hash of the current user's installed game.
- The 12-player configuration snapshot predates the localization fix: no Canada keys in its `global.strtbl`. A later 13-player snapshot contains all eight keys. User confirmed renaming in game; verify the actual installed 12-player file rather than installing either historical snapshot.
- Peter is `char_canada`, roster index 11 (human-facing slot 12). Jesper is `char_sweden`, index 0. Random is a menu-only option, index 12, not a playable character.

## Audio routing: static evidence

`assets/assets.rpf → characters/characters.xml → gdCharData → gdAudData`

| Field | Jesper | Peter (snapshot) | What to test |
|---|---|---|---|
| CharacterID | 0 | 0 | Likely engine audio-routing index; do not increment blindly. |
| AudioName | HANS | HANS | Matches VO_HANS and FANS_HANS bank naming. |
| AudioSuffix | SWEDISH | SWEDISH | Matches country-specific announcer and fan cue names. |
| IntroMusic | INTRO_UN_SWEDISH | INTRO_UN_SWEDISH | Exact key exists in music.td. |
| PaddleSound | 0 | 0 | Existing stock selector values 0,1,2. |
| UseNewVO | 1 | 1 | Feature flag; preserve. |
| DoUpperBodyFoley / DoLowerBodyFoley | 1 / 1 | 1 / 1 | Preserve. |
| HasFirstNameChant / HasCountryChant / HasNewFans | 0 / 1 / 1 | 0 / 1 / 1 | Preserve until cue lookup is proven. |

`audio/soundbanks.dynamic` registers 94 banks, including VO_HANS and FANS_HANS. `audio/soundbanks.static` registers 5: HUD, CROWD_RS, SM_CROWD_RS, ANNOUNCER, MUSIC. All 99 have matching TD descriptor files under `audio/tdfiles/`, and stock inventory has 99 XSB/XWB pairs inside `assets/audio/X360Banks/X360Banks.rpf`.

| Descriptor | Declared entries | Relevance |
|---|---:|---|
| vo_hans.td | 42 | Jesper/Peter vocalizations candidate |
| fans_hans.td | 14 | Swedish fan cue names |
| announcer.td | 2,152 | Name/country/score announcement candidates |
| music.td | 32 | Intro/event cue names |
| hud.td | 104 | UI and gameplay feedback |

The TD format starts with version 5.0, streaming flag, buffer size, wave-bank references and NUMSOUNDS. Each sampled record comprises a cue name and three integers. Do not assume the three integer semantics until compared with XSB/XWB metadata. The announcer TD contains 20 HANS and 84 SWEDISH substring matches, and no PETER/CANADA/CANADIAN/JESPER matches. This is name evidence only, not proof of all spoken lines. `tune/audio/global.data`, `controlgroup.mix`, `audio/effects.list`, `audio/ballsounds.list` and `audio/tdfiles/*.xgs` are additional research surfaces.

`tune/cutscene/match_intro.xml` requests LevelIntro music and an intro-announcement event. How the native runtime translates these to individual cues is not confirmed.

## UI routing: three separate layers

1. `strtbl/global.strtbl`: `name_char_canada`, `viewer_char_canada`, `unlock_char_canada`, and five `outfit_char_canada[02–05]` keys. Changing the display name doesn't change audio or the Flash portrait. The HUD name uses localization indirectly; verify in game.
2. `flash/flash.rpf → pongui_001.xeck`: selection movie has a separate Random comparison at 16 known instruction sites. The 12-player polish routes menu portrait/outfit frame numbers: stock indices 0–10 → frames 1–11, Peter index 11 → frame 1 (Jesper), Random index 12 → frame 12 in the audited patch expression. User observed Random still displayed Jesper's icon; actual rendered timeline/selection path may differ. Do not interpret the expression as proof of visual correctness.
3. `portraits/portraits.rpf`: five aliased character XECK resources and level portraits are separate from Flash timeline artwork. The successful 720p loading test and failed 1080p test justify keeping 720p as the current tested loading-screen replacement size. Do not assume that editing these resources will fix the carousel.

Other Flash entries: charviewer, unlockable, pong_hud_001, pong_popups_001, pongpause_001, ladderload, trainingload, traininghud, trainingmode, shell, controller, credits, boot, leaderboard, legals, list (all XECK). Their names indicate likely roles; full scripts and artwork links are not mapped. `tune/frontend/settings.xml`, `tune/charviewer/settings.xml` and `tune/unlockables/unlockables.xml` are independent configuration paths. The historical 12-player snapshot has no Canada unlock definition.

## Preserve the working model/animation mapping

Peter has five distinct high and low model resource names and version registration under char_canada. Shared reference values include paddle_sweden, char_sweden_bs, the Sweden head/eye animation resources, frontend idle and ready animations. His own texture archives can be edited without renaming internal texture strings. Hair is an independent proven experiment; dynamic cloth is not.

## First audio experiment (local only)

Use the active 12-player source, backup five archives first (see [Roster baseline](ROSTER-BASELINE.md)), close game. The following PowerShell commands assume the extracted root is on Desktop; substitute the actual active game root if different.

```powershell
$root = "$env:USERPROFILE\Desktop\TableTennis"
python identity_lab.py inspect "$root\assets\assets.rpf" --flash "$root\assets\resource\flash\flash.rpf" --output "$env:USERPROFILE\Desktop\Peter-identity.json"
python identity_lab.py probe "$root\assets\assets.rpf" --field audio-name --donor char_england --output "$env:USERPROFILE\Desktop\Peter-Voice-Probe"
```

The probe changes only Peter's AudioName from HANS to SHANE on the audited donor-derived source, preserving CharacterID, roster order, Random, XML formatting and other stock characters. It rebuilds and validates only `assets.rpf` outside the source. It doesn't edit, copy into the package, or generate audio recordings. Deploy only the output assets.rpf into the active extracted root; keep Native RPF read OFF. Start Peter vs a stock player, hear vocalizations/fans, confirm first serve, then play Jesper and a second match. Restore your working baseline before another test. If any hang, stop and restore.

Additional single-field experiments, each from the restored baseline: `--field suffix --donor char_england` (SWEDISH→ENGLISH); `--field paddle --donor char_austria` (0→1); `--field intro --donor char_england` (existing music cue). They are lookup tests, not Peter's final voice or music. If selecting another bank does nothing while CharacterID stays 0, the native index may be decisive. Do not add ID 11 until the engine-side lookup is understood.

## Runtime test 01 — AudioName only (2026-12-27)

Peter's AudioName changed from HANS to SHANE; CharacterID, AudioSuffix and the remaining fields stayed at the Jesper baseline. User reports:

| Check | Result |
|---|---|
| Character selection | Passed |
| Exhibition starts | Passed |
| Peter vocalizations | Absent |
| Peter-specific fan sounds | Absent |
| Announcer identity | Still Jesper/Sweden |
| Jesper retains his audio | Passed |
| Subsequent matches | Passed |

The name-only edit is gameplay-safe in this test, but does not supply a usable independent voice or crowd profile. Silence is consistent with a mismatched lookup or an unloaded bank; it does not prove which field or native table controls loading. Announcer identity appears independent of AudioName in this test.

Next: restore the known-good assets.rpf and test AudioSuffix alone (SWEDISH → ENGLISH), leaving AudioName=HANS and CharacterID=0. Record vocalizations, crowd reactions, and whether the announcer's player name and country change independently. If the two fields appear coupled, test both together in a separate stage; do not change the numeric audio ID until its use is mapped. Keep the 12-player baseline intact.

## Runtime test 02 — AudioSuffix only (2026-12-27)

Starting from the working donor-derived profile, change AudioSuffix from SWEDISH to ENGLISH while leaving AudioName=HANS and CharacterID=0. User confirmed the test works: the announcer now calls Peter Mark/England, and Peter has changed vocalizations. Crowd-specific behavior was not reported independently.

This establishes that AudioSuffix is sufficient to switch both observed announcer identity and vocalizations despite the unchanged numeric CharacterID and AudioName. It does not yet establish the underlying bank-selection mechanism, or that a novel suffix can be registered. A paired HANS→SHANE change on the known ENGLISH test archive is the next controlled experiment; retain both the original 12-player and suffix-only backups. Do not infer that adding CANADIAN to a string table alone will create working audio.

## Next required files

Upload the current working 12-player `assets.rpf` and active `flash.rpf` if their audit differs. For precise audio-bank analysis, send a metadata-only XSB/XWB inventory (or the locally extracted VO_HANS, FANS_HANS and ANNOUNCER bank headers / sound-bank metadata). Keep wave payloads local. To build independent carousel art, map the actual Flash timeline frames and artwork symbols; preserve the Random checks.

Goal: original Peter voice recordings and art, independent gameplay appearance and localized identity, while retaining Jesper's proven animation rig. No newly invented bank or cue ID is yet supported.
