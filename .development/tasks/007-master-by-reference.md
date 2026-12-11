# 007: `audio_mastering.master_by_reference`: master a bounce to a saved profile

## Context

The owner's idea 2 (vault `KB/notes/ideas for audio mastering skills.md`): master a track so its loudness and tone sit next to a reference, using a profile made by `make_profile` (006). Use case: vault `docs/Use cases/Master to a reference track.md`, task 2 ("Master beat_043 to the dusty profile", "… but 1 dB quieter"). Acceptance criteria: vault `docs/Roadmap/Audio mastering roadmap.md`, "`audio_mastering.master_by_reference`".

Depends on 002 (loudness passes, naming, rules), 005 (band analysis), 006 (`Profile`, `from_note`) and core 0.1.4 (`check` with KB access).

## Reasoning

- **Chain**: EQ toward the profile's bands, then the same two-pass `loudnorm` as `master_track` to the profile's loudness, under the ceiling.
  1. Analyse the bounce's bands (005).
  2. Gain per band = profile band − bounce band, clamped to ±6 dB so a very different reference can't wreck the mix.
  3. `equalizer=f=<centre>:width_type=o:width=1:g=<gain>` for each band with a gain of 0.25 dB or more, in one `-af` chain.
  4. Loudnorm pass 1 on the EQ'd signal (the same `-af` chain plus `loudnorm … print_format=json`), pass 2 renders, verify measures loudness, true peak and bands.
  Adjacent octave filters overlap, so one pass may miss the ±2 dB band target. The plan decides whether a second correction round (re-measure, adjust gains, render again) is needed; the integration test proves the result.
- **Targets**: loudness = profile `integrated_lufs` + `lufs_offset` (input, default 0; "1 dB quieter" is -1). Ceiling = `true_peak_db` input if given, else the lower of -1 dBTP and the profile's `true_peak_db`. The plan states the numbers it will use, so an explicit value visibly wins over the profile.
- **The plan can't show the EQ gains**: they depend on measuring the bounce, and `check`/`preview` run no commands. `preview` shows the commands with gains as `<from analysis>`, like `measured_*` in `master_track`; the run log records the actual gains and before/after bands.
- **A missing profile fails at planning**: `check` reads `KB/audio_mastering/profiles/` and its message lists the profiles that exist, so Claude can pick one in its retry or the owner sees the list.
- Outputs: the shared rule, `~/AgentOutput/<run_id>/<stem>_master.<ext>`; formats like `master_track` (`wav24`, `mp3_320`).

## Implementation

- `eq.py` (pure): gains from two band sets with the clamp and the threshold; the `equalizer` chain string.
- `skills/master_by_reference.py`: `MasterByReference` (`risk = "write"`, `CheckedSkill`). Inputs: `path`, `profile` (name), `lufs_offset: float = 0` (-6 to 6), `true_peak_db: float | None = None`, `formats` (as in 002).
  - `check`: input rules (bounce folders); `KB/audio_mastering/profiles/<profile>.md` exists and parses (`from_note`), else "no profile named …; profiles: a, b, c" (or "none yet: make one with make_profile").
  - `preview`: outputs and commands with placeholders.
  - `run`: analyse, compute gains, loudness passes, render per format, verify (loudness ±1 LU, true peak ≤ ceiling, each band ±2 dB); message with target, gains, and before/after numbers.
- Manifest: the new skill.

### Tests to write first

- `eq.py`: gains are the differences; clamped at ±6; bands under 0.25 dB are skipped; the chain string for a known gain set.
- The skill with fakes: `check` refuses a missing profile and lists the existing ones; an offset of -1 targets profile − 1; a lower profile true peak wins over -1; commands in order; a failed band verify fails the step; the input only in `reads`; `preview` outputs equal `run` outputs.
- Integration (gated on ffmpeg): a profile made from pink noise tilted with a high shelf; a flat pink-noise bounce mastered to it ends within ±1 LU, true peak ≤ ceiling, each band within ±2 dB of the profile; input unchanged.

## Acceptance criteria

- The roadmap's `master_by_reference` criteria hold (missing profile fails at planning with the list; ±1 LU; true peak rule; bands ±2 dB; an explicit value wins and the plan says so).
- Live check on `claudechestra-vault-test` with the `dusty` profile from 006: "Master ~/Music/Bounces/beat_043.wav to the dusty profile, 1 dB quieter" plans one step whose inputs show `lufs_offset: -1` and the target; after approval the master is in `~/AgentOutput/<run_id>/`.
- `make check` and `make test-integration` pass. Companion spec PR: `modules/audio-mastering.md`. Vault: the use case's "not decided" warning removed.

## Out of scope

- Compression, stereo width; `matchering` (the roadmap's fallback "if the profile approach isn't close enough", a later decision).

## Decisions

- EQ gains are clamped to ±6 dB per band, and each band must end within ±2 dB of the profile (owner, 2026-12-11). If the integration test shows octave EQ can't reach ±2 dB reliably, the plan says so and asks before loosening it.

## Open questions

None.
