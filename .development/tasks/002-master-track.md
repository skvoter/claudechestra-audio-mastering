# 002 — `audio_mastering.master_track`: master a bounce to given loudness values

## Context

The first skill of the `audio_mastering` module, and the one Phase 2 is judged by. Phase 2 is done when a task written on the iPhone ("Master beat_042 for Bandcamp"), approved and pushed, produces a mastered WAV on the Mac, with the run logged in the vault.

Specs (`../claudechestra-develop/specs/`):
- `modules/audio-mastering.md`
- `module-contract.md`
- `safety.md`: path jail, commands without a shell, no overwrite and no delete
- `core.md`

Acceptance criteria are in the owner's `claudechestra-vault/docs/Roadmap/Audio mastering roadmap.md`, under "`audio_mastering.master_track`" and "Shared rules for every audio skill".

Owner decisions on 2026-12-10:
- `master_track` ships first.
- Bounces live in `~/Music/Bounces`. That folder doesn't exist yet; the owner creates it.

What core gives a skill (`claudechestra.interfaces`, core 0.1.2):
- `SkillContext` with:
  - `settings`
  - `files`: path-jailed, with `read_bytes`, `exists`, `list_dir`, `write_new` (never overwrites) and `output_path(name)` inside the run's output folder `~/AgentOutput/<run_id>/`
  - `commands.run(tool, args, reads=, writes=)`: no shell, and every path argument must be declared. It returns `CommandResult(exit_code, output_tail, timed_out)`, where the tail is the last 50 lines of stdout and stderr. Each command is written to the run log with its exit code and duration.
  - `kb` and `log`
- `Skill`: `name`, `description`, `risk`, `inputs` (a pydantic model, also the Claude tool schema), `preview(inputs, output_dir) -> StepPreview(outputs, commands)` and `run(ctx, inputs) -> SkillResult(outputs, message)`.
- `ModuleRef(package, settings_model)`.
- Core's read roots (`allowed_inputs` in the core config) default to `~/Music`, `~/Movies` and `~/Downloads`.

Depends on task 001.

## Reasoning

**Mastering means loudness plus a peak ceiling.** The chain is a two-pass `loudnorm` to the target integrated loudness and true peak, followed by a measuring pass that checks the result. EQ, compression and reference matching come later (`make_profile`, `master_by_reference`).
- **Pass 1 (analyse)**: `ffmpeg -hide_banner -nostats -i IN -af loudnorm=I=T:TP=P:LRA=11:print_format=json -f null -`. The skill parses the JSON block at the end of the output tail.
- **Pass 2 (render)**: `loudnorm` with the `measured_*` values and `linear=true`, at the input's sample rate. The sample rate comes from `ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of json IN`, which ships with ffmpeg. Without `-ar`, `loudnorm` would resample to 192 kHz.
  - Whether `loudnorm`'s own true-peak handling meets the ceiling, or an `alimiter` stage is needed after it, is for the plan to decide and prove with the integration test.
- **Pass 3 (verify)**: `ebur128=peak=true` on each output. If the integrated loudness is more than 0.5 LU off, or the true peak is above the ceiling, the step fails. The output files stay; they are new files and core never deletes.

**Where outputs go.** The roadmap says `~/AgentOutput/audio/`. Core writes each run's files under `~/AgentOutput/<run_id>/` and the jail allows only that folder, which keeps runs apart and is a core safety rule. **Chosen:** keep core's per-run folder. Outputs are named `<input stem>_master.wav` and `<input stem>_master.mp3`, with `_2`, `_3`, … if the name is already taken. [Guess] This changes the module spec's `output_dir` setting, which is dropped (open question 1).

**The plan shows the exact numbers.** `preview` cannot see settings, and approval must show what will run. So the target values are **inputs** with fixed defaults (`target_lufs = -14.0`, `true_peak_db = -1.0`), and the plan lists them. The manifest has no `target_lufs`/`true_peak_db` settings. [Guess] This differs from the spec's settings block; the defaults live in one place, the input model.

**Platform names.** "for Bandcamp" is turned into a LUFS number **by the planner**, which reads `KB/audio_mastering/` with `kb_search`/`kb_read` (core task 035) and puts the number into `target_lufs`. The skill never looks anything up, so the approved plan shows the number it will use. The notes it reads arrive with task 003. Until then, the planner uses the defaults or a number given in the request.

**Which inputs are allowed.** Core's jail allows all of `~/Music`. The module narrows that with its own setting, `allowed_inputs = ["~/Music/Bounces"]`, and checks it in `run` before any command runs. It also refuses:
- any path with a `.logicx` component;
- any extension other than `.wav`, `.aif`, `.aiff`, `.flac`, `.mp3`, `.m4a`. [Guess]

The roadmap asks for "refused at planning". [Guess] This task refuses at the start of the run, because input validators cannot see settings. See open question 2.

## Implementation

### Files

```
src/claudechestra_audio_mastering/
  __init__.py            # module = ModuleRef(package=..., settings_model=AudioSettings)
  claudechestra.toml     # [module] id "audio_mastering", core ">=0.1,<0.2"; [requirements] system ["ffmpeg", "ffprobe"]
  settings.py            # AudioSettings: allowed_inputs: list[Path] = [~/Music/Bounces]
  loudness.py            # pure: build argv, parse loudnorm JSON / ebur128 summary / ffprobe JSON, pick output names
  skills/
    __init__.py
    master_track.py      # MasterTrack skill + MasterTrackInputs
tests/
  fakes.py               # FakeContext, FakeFiles, FakeCommands (scripted CommandResults) implementing core Protocols
  test_loudness.py
  test_master_track.py
  test_module.py
  test_master_track_integration.py   # @pytest.mark.integration, skips without ffmpeg
```

- Entry point: `[project.entry-points."claudechestra.modules"] audio_mastering = "claudechestra_audio_mastering:module"`.
- `MasterTrackInputs`, with descriptions written for the planner:
  - `input: str`: an absolute path, or one starting with `~`, to an exported audio file in the bounces folder.
  - `target_lufs: float = -14.0`, between -30 and -5.
  - `true_peak_db: float = -1.0`, between -6 and 0.
  - `formats: list[Literal["wav24", "mp3_320"]] = ["wav24"]`, 1-2 items, no duplicates.
- `MasterTrack` (`name = "audio_mastering.master_track"`, `risk = "write"`). Its description says:
  - it writes new mastered files to the run's output folder;
  - it never changes the input and never touches Logic projects;
  - a platform target should be looked up in `KB/audio_mastering/` and passed as `target_lufs`.
- `preview` lists:
  - the output paths;
  - the command lines: pass 1 with the real values; pass 2 with `measured_*` shown as `<from pass 1>`; the verify pass.
- `run`:
  1. Check the input rules. On failure, raise `ValueError` before any command runs.
  2. Run ffprobe, then pass 1, and parse the results. Unparseable output fails with the tail in the message.
  3. Render each format with `writes=[out]`:
     - `wav24`: `-c:a pcm_s24le`;
     - `mp3_320`: `-c:a libmp3lame -b:a 320k`.
  4. Verify each output.
  5. Return `outputs` (the paths) and a message with the measured loudness and true peak per file, before and after.
- `loudness.py` is pure, with no I/O. The skill only orchestrates. Commands are always argv lists, never shell strings.

### Tests to write first

- `test_loudness.py`:
  - Parse a real `loudnorm` JSON tail (a fixture captured from ffmpeg 7) and a tail with surrounding log lines.
  - Fail on a tail without JSON.
  - Parse the `ebur128` summary and the ffprobe JSON.
  - The pass 2 argv contains `measured_I/TP/LRA/thresh`, `offset`, `linear=true` and `-ar <rate>`.
  - Output names: `beat_042.wav` gives `beat_042_master.wav`, then `beat_042_master_2.wav` when the first is taken.
- `test_master_track.py`, with fakes:
  - The happy path runs ffprobe, analysis, render and verify in that order, with `reads` and `writes` declared.
  - `outputs` follow `formats`.
  - Refused before any command:
    - an input outside `~/Music/Bounces`;
    - a `.logicx` path;
    - a `.txt` input.
  - A failed verify (fake measures -12.8 LUFS for a -14 target) fails the step.
  - A non-zero ffmpeg exit and a timeout each fail with the output tail in the error.
  - `preview` outputs equal `run` outputs.
  - The input file is only declared in `reads`, never in `writes`.
- `test_module.py`:
  - The manifest parses with core's `parse_manifest`.
  - `load_modules` on this entry point reports `audio_mastering` valid, with one skill `audio_mastering.master_track`.
  - The settings default is `~/Music/Bounces`.
- Integration, gated on `ffmpeg`:
  - Generate a 10 s stereo pink-noise WAV at 48 kHz, at about -24 LUFS, into a temp "bounces" folder (`-f lavfi anoisesrc=color=pink`).
  - Run the skill with core's real `CommandHelper` and `PathJail` (rooted at `tmp_path`).
  - Assert the output's integrated loudness is within ±0.5 LU of -14, its true peak is ≤ -1.0 dBTP, it is 24-bit, it is at 48 kHz, and the input's bytes and mtime are unchanged.
  - The same for a -9 LUFS target and `mp3_320`.

## Acceptance criteria

- The roadmap's `master_track` criteria and shared rules hold, except where this task changes them (marked [Guess] above):
  - ±0.5 LU of the target, and true peak ≤ the ceiling;
  - 24-bit WAV at the input's rate, and 320 kbps MP3;
  - the exact commands appear in the plan;
  - the input is never changed;
  - nothing is overwritten;
  - Logic projects are refused;
  - every command is in the run log.
- Installed into core's venv (by hand with `uv pip install -e`, or with core task 039's `module add path:…`), `claudechestra doctor` shows `audio_mastering` valid with `ffmpeg` ✓.
- A live check on `claudechestra-vault-test` with `audio_mastering` enabled: a task "Master ~/Music/Bounces/test.wav to -14 LUFS" plans one `audio_mastering.master_track` step, and after approval writes `~/AgentOutput/<run_id>/test_master.wav`.
- Specs are updated in a companion PR in `claudechestra-develop` (branch `audio-002-master-track`):
  - `modules/audio-mastering.md`: decisions 7 and 8; per-run output folder; inputs instead of target settings; `ffprobe`.
  - `decisions.md`: open questions 7 and 8 decided.
- `make check` passes, and `make test-integration` passes locally.

## Out of scope

- `make_profile`, `master_by_reference`, `convert_audio`, `analyze_audio`.
- Starter notes and platform targets in `KB/audio_mastering/` (task 003).
- EQ, compression, stereo width.
- Batch mastering (one input per step; the planner can plan several steps).

## Open questions

1. **Output folder.** Is `~/AgentOutput/<run_id>/beat_042_master.wav` fine instead of `~/AgentOutput/audio/beat_042_master.wav`? Recommended: yes. A shared folder needs a core change to the jail's write rules, and per-run folders never collide.
2. **Refusing a bad input at planning.** It needs core to validate inputs against module settings when the plan is made (a core hook such as `Skill.check(inputs, settings)`). Recommended: refuse at run start now, and take the hook to core in Phase 3 with the second module.
