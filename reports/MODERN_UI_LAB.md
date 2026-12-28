# Project Pong — Native broadcast UI laboratory (0.1)

Experimental branch of `experimental/pc-resource-system` (base c3c0291316650918bc87ef50d19d6560142018b1).
No game assets, generated retail code, XEX or binaries committed; no changes to flash.rpf.
The classic HUD stays intact in every mode. F8 toggles an opt-in native parallel scoreboard/probe.
This is not yet the replacement HUD.

## Archive evidence

User-supplied retail flash.rpf: 6,092,800 bytes, SHA-256
`2dd3b2e2141caf554a63b0791271ab256b9597238f3685ca9569776fb80e28bc`
(matches the baseline in project/tools/patch_menu.py).
Decoded RPF0 member pong_hud_001.xeck: 3,803,136 bytes, SHA-256
`ca2783908b638b0f99a68721c74991402e56b157ca26f66699002dad76dfcdd0`.
Raw DEFLATE unpack succeeded; resource starts with csrr, not standalone SWF.
Observed NUL-delimited names in the decoded HUD (offsets are relative to decoded resource):

| Offset | Field | Candidate meaning |
| --- | --- | --- |
| 0x1d2c | player1Score | player 1 rally points |
| 0x1d4a | player2Score | player 2 rally points |
| 0x1f02 | iMatchScores | match scores, representation unknown |
| 0x1f20 | gamesPerMatch | match configuration, encoding unknown |
| 0x1e34 | iCurrServer | current server, indexing unknown |
| 0x1c73 | sPlayerNames | names, structure unknown |
| 0x1c80 | HUDToggle | HUD visibility/control |
| 0x10c6 | iMatchPoint | point status |
| 0x10d2 | iGamePoint | point status |
| 0x1da8 | ServeMeterX | serve-meter heartbeat |
| 0x397244 | player1Score | also referenced in later HUD script strings |
| 0x39725e | player2Score | likewise |

Training HUD also contains ServeMeterX; it is not an exclusive match identifier.
Names alone prove neither types nor the correctness of live values.

## Repository evidence and bridge

* sub_823F9318: existing native photo-mode hook observes the Flash variable name
  passed in r4; pc_settings.cpp uses it to obtain a writable slot with movie in r3.
  We add an opt-in observer before the existing call, then always invoke the original.
* sub_823F9280: already used by pc_features.cpp and pc_settings.cpp to read named
  movie variables. Existing PC Settings writes an integer payload at slot+0 and
  tag 3 at slot+4. The experiment uses that same convention and private guest
  stack technique from CheckQuit. It does not write to Flash values or game state.
* sub_823F9CA8: existing generated native patch wraps UI drawing with FixUi/EndUi;
  it provides broad UI scaling, not proven to draw only the scoreboard.
* sub_82160698: generated patch calls SetGameplay(true) on the verified repository
  match-context path. A freshness heartbeat gates the overlay.
* The earlier photo mode global nohuddraw suppresses all gameplay indicators;
  do not use it for selective score suppression.

At most once per 100 ms per movie, on the ServeMeterX hook, the experimental
bridge queries eight candidate variables by name. Candidate integer scores
must both be present, tagged 3 and within 0..999. Unknown, stale or unsupported
data hides the new panel instead of fabricating values. Probe logs report type/value
pairs only (non-integer values are not interpreted); they emit on change.
Games won, player names, flags, match format and service are intentionally not
rendered until their actual representation is verified. Player 1/2 are placeholders.
The capture is not proven against retail gameplay yet. Rely on the original HUD.

## Build and test (Windows x64)

Use a separate checkout/install, never overwrite a working Phase 5/6 game.
In VS 2022 Developer PowerShell, with the verified ISO and the matched SDK:

```powershell
git clone --branch experimental/modern-ui https://github.com/BlackBeanz/Table-Tennis-Rockstar-PC.git Pong-Modern-UI
cd Pong-Modern-UI
py -3 project/tools/setup_build.py --iso 'E:\Games\TableTennis.iso' --sdk 'E:\Tools\matched-rexglue-sdk' --jobs 4
```

Or build the matching community engine first as described in the main README:
`py -3 project/tools/build_community_sdk.py --jobs 4`.
Keep headers/libs/DLLs from the same SDK build. Use the actual ISO and SDK paths.
This is an experimental source branch, not a release or updater package.

Launch from the new dist directory; choose 1920x1080, 1x internal resolution,
60 FPS, the usual output filter and F10 frame statistics. Start an offline
exhibition; F8 toggles the new UI. F8 again returns to classic without changing
the match; restarting also defaults to classic. If nothing appears, the native
probe didn't establish a supported score snapshot. If a crash occurs, restart
without F8 and return the last log. F8 creates an ImGui dialog while enabled,
including between matches; disable it for the baseline performance run.

### Test sequence

1. Start exhibition, record actual original scoreboard at 0:0. Toggle F8.
2. Play alternating points, then a 2+ point streak for each side. Verify score
   row orientation and compare to the original HUD; 10:10 and extended games
   should not clip. Test a game transition, rematch, pause, photo mode, training
   and return to menu. Confirm all legacy indicators remain usable.
3. Repeat in tournament (and with custom character only after stock players pass).
4. Collect lines containing PONG_UI from the log, noting known score and server
   transitions. Test 90 seconds at 1080p with F8 off/on, same venue/players,
   and compare frame_log=true CSV submission/present statistics. Target ~60 FPS,
   no materially worse p99 or pacing. Repeat at 2560x1080 / 3440x1440 at 1x.
5. Compare classic vs modern placement for lower-left interference. It may
   overlap a legacy indicator; report screenshot and adjust anchor if needed.

No Windows/game execution or GTX 1650 measurements were possible in the current
Linux workspace. Portable C++ tests verified scalar validation, missing/unknown
type, freshness and layout bounds for seven resolutions. The full application
build and live getter behavior require the Windows test above.

Next milestone: validate the live score and type mappings, then find separate
score-only sprite visibility control in the HUD script. Never disable the whole
HUD: retain focus, serve, shot, rally and pause information.

## Modified ISO: verified external menu archive (0.1.1)

If setup rejects a rebuilt ISO because `flash.rpf` differs from retail, supply your own original `flash.rpf` using `--flash-archive PATH`. Both the ISO executable and the external archive must still pass their exact existing hash checks. The build then patches the verified external archive into the local `dist` menu override. The ISO and external file are not modified. This does not preserve custom Flash UI changes in that ISO; other assets remain on the selected ISO. The default build path still requires the original archive inside the ISO. Tested with a mocked disc reader and the verified original archive, including negative hash checks; Windows build not yet exercised.

## Startup compatibility (0.1.2)

The Windows trace entered OnPreSetup and emitted the game-language line, then threw a C++ exception. The next operation in the app source was the pre-plugin aspect control check. The exact exception text was not available; that check is now deferred through the existing late-plugin flag setting path. If setting the aspect after initialization fails, pc::ApplyDisplay retains original 16:9 geometry and warns; use a 1920x1080 window. This is a compatibility fallback, not verified ultrawide support for old engines. Synchronous startup C++ exceptions are now logged and displayed with the startup stage instead of escaping into fail-fast termination. No asset, guest score, or SDK ABI changes. This is a source-level fix pending a Windows rebuild and launch test.
