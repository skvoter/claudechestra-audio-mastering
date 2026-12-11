# 002: `audio_mastering.master_track`: master a bounce to given loudness values

## Context

The first skill, and the one Phase 2 is judged by: a task written on the iPhone ("Master beat_042 for Bandcamp"), approved and pushed, produces a mastered WAV on the Mac, with the run logged in the vault.

Specs (`../claudechestra-develop/specs/`): `modules/audio-mastering.md`, `module-contract.md`, `safety.md` (path jail, commands without a shell, no overwrite, no delete), `core.md`. Owner's criteria: vault `docs/Roadmap/Audio mastering roadmap.md`, "`audio_mastering.master_track`" and "Shared rules for every audio skill". The use case the owner will try: vault `docs/Use cases/Master a beat from your phone.md`.

Owner decisions:
- 2026-12-10: `master_track` ships first; bounces live in `~/Music/Bounces` (the owner creates the folder).
- 2026-12-11: outputs go to core's per-run folder `~/AgentOutput/<run_id>/`, not `~/AgentOutput/audio/`.
- 2026-12-11: a bad input is refused **at planning**, through core's `CheckedSkill.check` hook (core task 043).

What core gives a skill (`claudechestra.interfaces`, core 0.1.4 once 043 ships):
- `SkillContext`: `settings`; `files` (path-jailed: `read_bytes`, `exists`, `list_dir`, `write_new` that never overwrites, `output_path(name)` inside `~/AgentOutput/<run_id>/`); `commands.run(tool, args, reads=, writes=)` (no shell, every path argument declared; returns `CommandResult(exit_code, output_tail, timed_out)`, the tail being the last 50 lines; each command goes to the run log with exit code and duration); `kb`; `log`.
- `Skill`: `name`, `description`, `risk`, `inputs` (a pydantic model, also the Claude tool schema), `preview(inputs, output_dir) -> StepPreview(outputs, commands)`, `run(ctx, inputs) -> SkillResult(outputs, message)`.
- `CheckedSkill.check(inputs, ctx)` with `ctx.settings`, `ctx.kb` (read-only) and `ctx.exists(path)`, called by the planner and again before the run (043).
- `ModuleRef(package, settings_model)`. Core's read roots (`allowed_inputs` in the core config) default to `~/Music`, `~/Movies`, `~/Downloads`.

Depends on task 001 and core 0.1.4 (task 043) on core `main`.

## Reasoning

**Mastering here means loudness plus a peak ceiling.** EQ and reference matching come with `make_profile` / `master_by_reference` (006, 007).
- **Probe**: `ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels -of json IN`. Without `-ar`, `loudnorm` resamples to 192 kHz, so the rate is needed.
- **Pass 1 (analyse)**: `ffmpeg -hide_banner -nostats -i IN -af loudnorm=I=T:TP=P:LRA=11:print_format=json -f null -`; parse the JSON block at the end of the tail.
- **Pass 2 (render)**: `loudnorm` with the `measured_*` values, `offset` and `linear=true`, `-ar <input rate>`, one render per format. Whether `loudnorm`'s own true-peak handling meets the ceiling or an `alimiter` stage is needed after it is for the plan to decide and the integration test to prove.
- **Verify**: `ebur128=peak=true` on each output. More than 0.5 LU off the target, or a true peak above the ceiling, fails the step. The output files stay (they are new files; core never deletes).

**Outputs.** `~/AgentOutput/<run_id>/<input stem>_master.wav` and `..._master.mp3`, with `_2`, `_3`, … if a name is taken. The module spec's `output_dir` setting is dropped.

**The plan shows the exact numbers.** `preview` can't see settings, and approval must show what will run. So `target_lufs` and `true_peak_db` are **inputs** with defaults in the input model (-14.0, -1.0), and the plan lists them. The spec's `target_lufs`/`true_peak_db` settings are dropped; the defaults live in one place.

**Platform names** ("for Bandcamp") become a number in the planner, which reads `KB/audio_mastering/` with `kb_search`/`kb_read` and puts the number in `target_lufs`. The skill never looks anything up. The notes arrive with task 003; until then the planner uses the defaults or a number from the request.

**Which inputs are allowed**, checked in `check` (so at planning and again before the run, never in `run`):
- the file is inside one of the module's `allowed_inputs` (setting, default `["~/Music/Bounces"]`), which narrows core's read roots;
- no path component ends in `.logicx`;
- extension `.wav`, `.aif`, `.aiff`, `.flac`, `.mp3` or `.m4a` [Guess];
- `ctx.exists(path)` is true.
Each refusal message names the rule and, for the folder rule, the allowed folders, so Claude can fix the step in its retry.

## Implementation

```
src/claudechestra_audio_mastering/
  __init__.py            # module = ModuleRef(package=..., settings_model=AudioSettings)
  claudechestra.toml     # [module] id "audio_mastering", core ">=0.1,<0.2"; [requirements] system ["ffmpeg", "ffprobe"]; one skill
  settings.py            # AudioSettings: allowed_inputs: list[Path] = [~/Music/Bounces] (~ expanded)
  rules.py               # pure: input rules shared by every skill (folder, .logicx, extensions)
  loudness.py            # pure: build argv, parse loudnorm JSON / ebur128 summary / ffprobe JSON
  naming.py              # pure: output names with _2, _3 … given the taken names
  skills/
    __init__.py
    master_track.py      # MasterTrack + MasterTrackInputs
tests/
  fakes.py               # FakeContext, FakeFiles, FakeCommands (scripted CommandResults), FakeCheckContext
  fixtures/              # captured ffmpeg 7 / ffprobe outputs
  test_rules.py
  test_loudness.py
  test_naming.py
  test_master_track.py
  test_module.py
  test_master_track_integration.py   # @pytest.mark.integration, skips without ffmpeg
```

- Entry point: `[project.entry-points."claudechestra.modules"] audio_mastering = "claudechestra_audio_mastering:module"`.
- `MasterTrackInputs`, descriptions written for the planner:
  - `path: str`: absolute or `~` path to an exported audio file in the bounces folder (the field name the vault use case shows).
  - `target_lufs: float = -14.0`, -30 to -5. Description: "for a platform name, look it up in KB/audio_mastering/ and pass the number; an explicit number in the request wins".
  - `true_peak_db: float = -1.0`, -6 to 0.
  - `formats: list[Literal["wav24", "mp3_320"]] = ["wav24"]`, 1-2 items, no duplicates.
- `MasterTrack` (`name = "audio_mastering.master_track"`, `risk = "write"`), a `CheckedSkill`. Description: writes new mastered files to the run's output folder; never changes the input; never touches Logic projects.
- `preview`: the output paths, and the command lines in order (probe; pass 1 with the real values; pass 2 per format with `measured_*` shown as `<from pass 1>`; verify per output).
- `run`: probe, pass 1, render each format (`writes=[out]`; `wav24`: `-c:a pcm_s24le`; `mp3_320`: `-c:a libmp3lame -b:a 320k`), verify each output, return `outputs` and a message with loudness and true peak per file before and after. Unparseable output, a non-zero exit or a timeout fail with the tail in the message.
- Pure code (`rules`, `loudness`, `naming`) has no I/O; the skill only orchestrates. Commands are argv lists.

### Tests to write first

- `test_rules.py`: accepted bounce; refused outside the folders (message lists them); `.logicx` anywhere in the path; `.txt`; `~` expansion.
- `test_loudness.py`: parse a real `loudnorm` JSON tail, also with log lines around it; fail on a tail without JSON; parse the `ebur128` summary and ffprobe JSON; pass 2 argv has `measured_I/TP/LRA/thresh`, `offset`, `linear=true`, `-ar <rate>`.
- `test_naming.py`: `beat_042.wav` → `beat_042_master.wav`, then `beat_042_master_2.wav`.
- `test_master_track.py` (fakes):
  - `check` refuses each rule and a missing file, and accepts a good bounce.
  - Happy path runs probe, analyse, render, verify in order, with `reads` and `writes` declared; `outputs` follow `formats`.
  - A failed verify (fake measures -12.8 LUFS for -14) fails the step.
  - Non-zero exit and timeout fail with the tail.
  - `preview` outputs equal `run` outputs.
  - The input is only ever in `reads`.
- `test_module.py`: the manifest parses with core's `parse_manifest`; `load_modules` reports `audio_mastering` valid with one skill; the settings default is `~/Music/Bounces`; the skill is a `CheckedSkill`.
- Integration (gated on `ffmpeg`): a 10 s stereo pink-noise WAV at 48 kHz, about -24 LUFS (`-f lavfi anoisesrc=color=pink`), in a temp bounces folder; the skill run with core's real command helper and path jail rooted at `tmp_path`. Output within ±0.5 LU of -14, true peak ≤ -1.0 dBTP, 24-bit, 48 kHz, input bytes and mtime unchanged. The same for -9 LUFS with `mp3_320` (320 kbps).

## Acceptance criteria

- The roadmap's `master_track` criteria and shared rules hold, with the per-run folder:
  - ±0.5 LU of the target, true peak ≤ the ceiling;
  - 24-bit WAV at the input's rate; 320 kbps MP3;
  - the exact commands are in the plan;
  - the input is never changed; nothing is overwritten;
  - a file outside the bounces folder or a Logic project is refused at planning;
  - every command is in the run log.
- Installed into core's environment (`claudechestra module add path:…`), `claudechestra doctor` shows `audio_mastering` valid with `ffmpeg` ✓.
- Live check on `claudechestra-vault-test`: "Master ~/Music/Bounces/test.wav to -14 LUFS" plans one `audio_mastering.master_track` step; after approval `~/AgentOutput/<run_id>/test_master.wav` exists. "Master ~/Desktop/test.wav" fails planning with the folder message.
- Companion PR in `claudechestra-develop` (branch `audio-002-master-track`): `modules/audio-mastering.md` (per-run outputs, inputs instead of target settings, `ffprobe`, refusal at planning); `decisions.md` (open questions 7 and 8 decided; output folder 2026-12-11).
- Vault docs in the same spirit: the use case and the audio roadmap show `~/AgentOutput/<run_id>/` (a vault commit, after merge).
- `make check` passes; `make test-integration` passes locally and in CI.

## Out of scope

- Other skills (005-009); starter notes (003).
- EQ, compression, stereo width.
- Batch mastering: one input per step; the planner can plan several steps. Listing a folder at planning needs a core planner tool (later).

## Open questions

None left from the earlier draft: output folder and refusal at planning were decided on 2026-12-11.
