# 008: `audio_mastering.convert_audio`: format, bit depth and sample rate

## Context

The module spec's `audio_mastering.convert_audio` (write): format, bit depth and sample-rate conversion with ffmpeg, marked "later". The owner chose on 2026-12-11 to plan it now. Typical asks: "16-bit 44.1 kHz WAV of beat_042_master for the CD", "a FLAC of the EP masters", "an MP3 of the mix to send".

The files people convert are mostly masters, which live in earlier runs' folders, `~/AgentOutput/<run_id>/`. Core's read roots are the config's `allowed_inputs` (default `~/Music`, `~/Movies`, `~/Downloads`), so those folders aren't readable today. The owner decided on 2026-12-11 to make them readable (see Decisions).

Depends on 002 (rules, naming, fakes) and core 0.1.4.

## Reasoning

- **Formats**: `wav` (16/24-bit PCM, 32-bit float), `aiff` (16/24), `flac` (16/24), `mp3` (128-320 kbps CBR), `m4a` AAC (128-256 kbps). Sample rate 44.1, 48, 88.2 or 96 kHz, or unchanged.
- **Reducing bit depth adds dither** (triangular, `aresample=osf=s16:dither_method=triangular`); the plan shows it. Sample-rate conversion uses `aresample=resampler=soxr` if the ffmpeg build has it, else the default (the plan names which; `ffmpeg -filters` isn't something `check` can run, so this is decided in `run` and logged) [Guess].
- **Lossy to lossless is refused at planning** ("an MP3 can't become a better WAV"), unless `allow_lossy_source` is true, which the planner sets only when the task says so explicitly [Guess].
- **Output names**: `<stem>.<ext>` in the run folder, `<stem>_2.<ext>` if taken; there's no `_master` suffix since this isn't mastering.
- **Which inputs**: bounce folders, reference folders and a new setting `output_inputs = [~/AgentOutput]`. The owner adds `~/AgentOutput` to core's `allowed_inputs`; writes still go only to the new run's folder.
- **Core must accept the output root as a read root.** Its overlap rule (`vault_overlaps`) covers only the vault, but the plan checks the jail and `doctor` with the output root inside a read root (the run folder is then inside a read root too). If anything refuses or warns, that is a small core task first, not a workaround here.

## Implementation

- `convert.py` (pure): validate the target combination (bit depth per format, bitrate only for lossy), build the argv, pick the dither and resampler options.
- `skills/convert_audio.py`: `ConvertAudio` (`risk = "write"`, `CheckedSkill`). Inputs: `paths: list[str]` (1-20), `format`, `bit_depth: int | None`, `sample_rate: int | None`, `bitrate_kbps: int | None`, `allow_lossy_source: bool = False`.
  - `check`: input rules for each path; the lossy-source rule (by extension); the combination is valid.
  - `preview`: one output and one command per file.
  - `run`: probe (for the source rate and depth), convert, verify each output with ffprobe (format, rate, depth or bitrate).

### Tests to write first

- `convert.py`: argv for each format; dither only when the depth goes down; `bitrate_kbps` refused for `flac`; 32-bit only for `wav`.
- The skill with fakes: a lossy source refused at planning, accepted with `allow_lossy_source`; outputs per file with `_2` on a clash; the input only in `reads`; a verify mismatch fails.
- Integration (gated on ffmpeg): 24/48k WAV → 16/44.1k WAV (ffprobe confirms), → FLAC 24, → MP3 320; input unchanged.

## Acceptance criteria

- Each listed conversion produces the format the plan names, checked with ffprobe; the plan shows dither and resampling; inputs are never changed; nothing is overwritten.
- Live check: "Make a 16-bit 44.1 kHz WAV of <a master from an earlier run>" plans one step and produces it.
- `doctor` is clean with `~/AgentOutput` in `allowed_inputs`; a test with the real path jail reads an earlier run's file and writes into the new run's folder.
- `make check` and `make test-integration` pass. Companion spec PR: `modules/audio-mastering.md`.

## Out of scope

- Editing (trim, fades, channel changes), metadata and artwork tagging.

## Decisions

- Skills may read earlier outputs in `~/AgentOutput/`; writes go only to the new run's folder (owner, 2026-12-11).

## Open questions

None.
