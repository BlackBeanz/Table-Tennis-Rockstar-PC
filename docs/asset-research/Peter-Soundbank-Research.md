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
