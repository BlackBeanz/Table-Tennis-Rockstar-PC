# Peter independent audio bank research

## Confirmed runtime observations (user)
- Peter's original clone was identified by Jesper/Sweden.
- Switching AudioName alone caused missing Peter-specific voices.
- Changing AudioSuffix to ENGLISH gave Mark/England announcement and changed
  vocalizations; Jesper retained original audio and subsequent matches worked.
- The 12-player roster is the supported baseline; 13-player match-start experiments
  were reverted. Audio tests do not change roster count, ordering or Random.

## Registration graph

```
assets/assets.rpf
  characters.xml -> char_canada/gdAudData (AudioName, AudioSuffix, CharacterID)
  soundbanks.dynamic -> bank registration names
  audio/tdfiles/vo_peter.td -> VO_PETER + cue descriptors
  audio/tdfiles/fans_peter.td -> FANS_PETER + cue descriptors
assets/audio/X360Banks/X360Banks.rpf
  vo_peter.xsb -> sound bank name, wave bank reference, cue indices/names, CRC
  vo_peter.xwb -> VO_PETER + wave entry metadata + existing local recordings
  fans_peter.xsb -> FANS_PETER sound bank metadata
  fans_peter.xwb -> FANS_PETER wave bank metadata and recordings
```

The observed stock archive lists 99 XSB/XWB pairs, 94 dynamic registrations
and 5 static. The first experiment adds two dynamic banks without altering
existing bank order. The two uploaded source XSBs verify the same-size names
and CRC algorithm. The stock archive map shows 78 wave entries in VO_SHANE
and 123 in FANS_SHANE; cue counts (42 and 14, respectively) differ from wave
counts, so a TD cue index must not be assumed to equal a wave entry index.

## Next phases

1. Establish that unused independent banks can be registered without triggering
   initialization or match-start regressions.
2. Route Peter to PETER while preserving ENGLISH, CharacterID 0 and existing cue
   names. This isolates the AudioName routing question.
3. Prove a unique bank is actually queried, using a runtime trace or a safe
   original audible diagnostic voice replacement in the cloned bank. The present
   experiment copies the donor payload locally, so audible unchanged voices
   alone are not positive proof of independent lookup.
4. Map native voice/crowd lookup and any XSB cue hash/index tables before editing
   individual cue names. Target unique Peter and Canadian tags rather than
   blindly replacing literal words: longer identifiers may require a rebuild.
   Announcer, Crowd_RS and SM_CROWD_RS are separate banks. Determine which
   parts are generated from suffix, name and numeric CharacterID, and whether
   native allowlists exist. Preserve English until the new cue mappings are
   valid and the original roster remains stable.
5. Add original Peter recordings and crowd/announcer lines via a compatible
   encoding pipeline; retain each stock character's audio. Integrate the verified
   pipeline into Asset Studio only after in-game regression checks pass.

## Offline validation

- CRC-16/X-25 check vector 123456789 = 906e.
- Both real uploaded Shane XSB files matched the checksum and both bank name
  fields. Their cue name order matched the real TDs exactly.
- Actual historical English-suffix 12-player assets.rpf was used for offline Stage A
  and Stage B archive rebuilds, alongside synthetic XWB fixture data and the two
  real XSBs. Dynamic registry 94 -> 96; Stage A kept HANS, Stage B changed only
  AudioName to PETER. Existing original assets payloads verified: 2062 / 2061.
- Five synthetic-data automated tests passed; no user game assets or recordings
  included in the distributed package.
- The real XWBs, runtime audio registration capacity, and independent bank use
  remain untested; verify on the user's PC.

## 0.2 routing marker follow-up

The user reports Stage B plays Peter's audio normally. That establishes
registration and basic gameplay stability, but the identical donor payloads
make it impossible to distinguish the cloned bank from fallback use.

The user's exported VO_PETER XWB is 657,408 bytes: XACT version 34, 78 entries,
40-byte descriptors, 2048-byte alignment, no separate segment 2/3 data.
Entry 0 uses format word 0x800ac443; the other 77 use 0x8007d003.
The marker retains entry 0 and all 78 indices. The default reference entry 36
has nominal 1.8054-second duration and 6144 bytes of locally encoded data.
The 77 compatible descriptors and payloads are reconstructed into disjoint
aligned slots without expanding the bank. Auxiliary fields are copied
verbatim; no new encoding is introduced. The original source file's SHA-256
is d8189c16bfa06d77bb194d4f973516dcd137060f1181b70fc832a879c6b65302.
The private candidate itself is not distributed. The CLI only modifies the
local VO_PETER archive entry and verifies all bytes outside it. The archive
TOC and total size remain unchanged. This experiment does not modify assets.rpf
or Peter's cue names, suffix, roster, fan bank, music, other characters,
or announcer.

The historical tag map has 84 ENGLISH and 20 SHANE matches in ANNOUNCER, 18
ENGLISH in CROWD_RS, 16 ENGLISH in SM_CROWD_RS, 14 ENGLISH in FANS_SHANE. All 42
VO_SHANE cues are UK_ prefixed. The same ENGLISH tag occurs in different
positions in matchup and lead/trail cues: future aliases need both directions
without replacing the original. Mark is the display name while SHANE is the
internal bank/name cue token in this evidence. CANADIAN/PETER cue tables
must be added deliberately after the runtime marker passes.

## 0.3 XSB pitch-only follow-up

User observation on the 0.2 test: Peter remained silent while Mark and Jesper
retained their normal vocalizations. The delivered marker report confirms
the only changed RPF entry was vo_peter.xwb with every other byte unchanged.
This is evidence consistent with independent selection, but cannot distinguish
a failed decoder or an inaudible marker. The required control is restoring
unmarked Stage B and confirming Peter's vocals return.

The provided VO_SHANE XSB v34 has 42 simple cue records of 5 bytes at 0x847.
They point to 42 contiguous sound records spanning 0xD2 through 0x846. The
header pitch word is signed big-endian at record+4; all are zero in the
original. The simple cue/name tables and per-record lengths were validated
against the actual sample. 40 records have nonzero volume words; two (indices
0 and 26) have zero volume and are left entirely unchanged. 0.3 sets pitch on
the 40 records to +1200 cents, updates CRC-16/X-25, and verifies only those 82
bytes changed. It stages the same-size vo_peter.xsb RPF entry and verifies
the complete VO_PETER XWB plus every other archive byte unchanged.

General references for the proposed pitch interpretation: Microsoft Learn
IXACTWave::SetPitch (cents, range -1200 to +1200), and the independently
documented XSB v40 sound-record layout at wiki.reblue.dev/bin/view/Format/XSB.
The actual v34 file's structure is validated rather than assuming version
40 compatibility. Runtime pitch might still be ignored or overridden.

15 automated synthetic tests and an end-to-end simulated archive test with
the actual uploaded donor XSB and voice XWB passed. Runtime result not yet
known. The 0.2 XWB replacement should not be retained.
