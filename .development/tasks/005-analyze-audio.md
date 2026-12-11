# 005: `audio_mastering.analyze_audio`: report what a track measures

## Context

The module spec lists `audio_mastering.analyze_audio` (read): report LUFS, true peak, BPM and key. The owner chose on 2026-12-11 to plan every skill of the module. Two later skills need the same measurements:
- `make_profile` (006) saves loudness, loudness range, true peak and 10 octave-band levels of a reference;
- `master_by_reference` (007) measures the bounce's bands to know how far it is from a profile.

So the measuring code is built once, here, behind a read skill the owner can use on its own ("How loud is beat_042?", "Compare beat_042 with the dusty profile").

Specs: `modules/audio-mastering.md`, `module-contract.md`, `safety.md`. A `read` skill's message goes to the run log, linked from the task's `## Result` (core task 035).

Depends on task 002 (`loudness.py`, `rules.py`, the fakes) and core 0.1.4.

## Reasoning

- **What it reports** (ffmpeg only): integrated loudness, loudness range and true peak (`ebur128=peak=true`); sample rate, bit depth, channels, codec and duration (`ffprobe`); the level of each of 10 octave bands (31.5 Hz … 16 kHz) relative to the overall level, in dB.
- **BPM and key need `librosa`** (numpy, scipy, numba: a heavy install on every user's Mac). Skipped in this task; to be implemented later (see "Later").
- **Band measurement.** An `asplit` into 10 `bandpass=f=<centre>:width_type=o:width=1` branches, each with `astats` reduced to the overall RMS level, in one ffmpeg run; band level = band RMS − overall RMS. The command helper keeps only the last 50 output lines, so the output must fit: `astats` with `measure_perchannel=none:measure_overall=RMS_level`, or one command per band if that doesn't fit. The plan decides and a test on captured ffmpeg output proves it.
- **Inputs it may read**: the bounce folders and the reference folders (setting `reference_inputs`, added in 006, default `~/Music/References`). The rules from `rules.py` apply, checked at planning.
- **Risk `read`**: it writes no file. The result is the message.

## Implementation

- `analysis.py` (pure): build the probe, `ebur128` and band argv; parse their outputs into an `Analysis` model (`integrated_lufs`, `loudness_range_lu`, `true_peak_db`, `sample_rate`, `bit_depth`, `channels`, `duration_s`, `bands: dict[str, float]` keyed `"31"`, `"63"`, … `"16k"`); format it as a short markdown table.
- `skills/analyze_audio.py`: `AnalyzeAudio` (`risk = "read"`, a `CheckedSkill`), inputs `paths: list[str]` (1-10 files). `check` applies the input rules to every path. `preview`: no outputs; the commands per file. `run`: measure each file, message = one table per file.
- Manifest: the new skill. Module version stays `0.1.x.dev0` until the release task that ships it.

### Tests to write first

- Parsers on captured ffmpeg 7 output: the band run (all 10 bands found, values relative to overall), `ebur128` summary, ffprobe with and without `bits_per_raw_sample`.
- A band output that is cut off (fewer than 10 bands) fails with a clear error.
- The skill with fakes: commands in order, nothing written, `reads` declared, message lists every file; `check` refuses a Logic project and a file outside the folders.
- Integration (gated on ffmpeg): pink noise has bands within a few dB of each other; a 1 kHz sine at -20 dBFS has its 1k band clearly above every other; integrated loudness of a generated -23 LUFS file reads -23 ±0.3; running twice gives identical numbers.

## Acceptance criteria

- "How loud is ~/Music/Bounces/beat_042.wav?" plans one `audio_mastering.analyze_audio` step; the run log shows LUFS, LRA, true peak, format and the band table.
- Nothing is written outside the run log; the input is unchanged.
- `make check` passes; `make test-integration` passes. Companion spec PR: `modules/audio-mastering.md` (skill row, what it reports).

## Out of scope

- BPM and key (see "Later"); spectrograms or images; comparing against a profile inside this skill (the planner can analyse and read the profile).

## Later: BPM and key

To be implemented in a later task, not forgotten:
- Add BPM and musical key to `analyze_audio`'s report, most likely with `librosa` as an optional extra (`claudechestra-audio-mastering[analysis]`), so the default install stays light.
- Without the extra the report says "BPM/key: install the analysis extra"; with it, two more rows in the table.
- Decide then: `librosa` versus a lighter option (e.g. `aubio` for BPM), and how accurate key detection must be to be useful.
- The vault roadmap's "Later" list already has "`analyze_audio`: … BPM, key (`librosa`)".

## Decisions

- BPM and key are skipped for now and implemented later (owner, 2026-12-11).

## Open questions

None.
