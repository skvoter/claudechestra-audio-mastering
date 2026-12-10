# 003 — Starter notes in `KB/audio_mastering/` and the Phase 2 acceptance run

## Context

Phase 2 is done when a task written on the iPhone ("Master beat_042 for Bandcamp"), approved and pushed, produces a mastered WAV on the Mac, with the run logged in the vault (`../claudechestra-develop/specs/roadmap.md`).

After task 002, `audio_mastering.master_track` takes an explicit `target_lufs`. A platform name ("for Bandcamp") has to be turned into a number. Task 002 decided the planner does that by reading `KB/audio_mastering/` with `kb_search`/`kb_read` and putting the number into the plan. That needs notes in `KB/audio_mastering/`: the module's `kb_seed/`, which the daemon copies into the vault once (core task 039).

Depends on:
- task 002;
- core task 039: `kb_seed/` inside the package, seeding by the daemon, `module add`.

## Reasoning

- Platform targets are domain knowledge the owner should be able to edit, so they are markdown in the vault (`module-contract.md`, "Rules for module authors"), not constants in code.
- One note per topic keeps `kb_search` hits small. Notes:
  - `Loudness targets.md`: one table, platform → integrated LUFS and true peak, with a short source line per row.
  - `Export presets.md`: `wav24` / `mp3_320`, and when to use each.
- Each note has frontmatter `tags: [audio_mastering, audio_mastering/targets]` (or `audio_mastering/presets`), so `kb_search tags=["audio_mastering"]` finds them. The text says, for the planner, that an explicit number in the request wins over the table.
- The target numbers are researched and dated in the note. The owner confirms them in the PR. [Guess] Starting values: Spotify -14, YouTube -14, SoundCloud -14 (it doesn't normalize, so -9 to -11 for club tracks is an option), Bandcamp -14 (it doesn't normalize), Apple Music -16, streamed DJ mixes -14. True peak -1 dBTP everywhere.

## Implementation

- `src/claudechestra_audio_mastering/kb_seed/Loudness targets.md` and `kb_seed/Export presets.md`.
- `MasterTrack.description` and the `target_lufs` field description say: "for a platform name, look it up in KB/audio_mastering/ (Loudness targets) and pass the number".
- The README gets an "Install" section:
  - `claudechestra module add github:skvoter/claudechestra-audio-mastering`
  - add `audio_mastering` to `enabled_modules`
  - set the core config `allowed_inputs` to include `~/Music/Bounces`
  - restart the daemon
- The module version becomes `0.1.0`, and the release follows the repo's release flow (`develop` → `main`, tag `v0.1.0`).

### Tests to write first

- The package ships `kb_seed/` (read with `importlib.resources` from the installed package). Each seed note has valid frontmatter with the `audio_mastering` tag, and core's `note_tags` returns it.
- The loudness table parses: each row has a platform, a LUFS value between -30 and -5, and a true peak ≤ 0. This keeps the owner's edits and ours from breaking the format the planner reads.

## Acceptance criteria

- On `claudechestra-vault-test`, with `audio_mastering` enabled, the daemon seeds `KB/audio_mastering/Loudness targets.md` and `KB/audio_mastering/Export presets.md` once.
- A task "Master ~/Music/Bounces/test.wav for Bandcamp" plans `audio_mastering.master_track` with the Bandcamp number from the note. The planner's log shows a `kb_search`/`kb_read` of `KB/audio_mastering/`.
- **Phase 2 acceptance (real vault, with the owner):**
  - The owner writes "Master beat_042 for Bandcamp" on the iPhone in `Agent/Inbox/`, and approves the plan on the phone.
  - The Mac writes the mastered WAV to `~/AgentOutput/<run_id>/beat_042_master.wav`.
  - The task note's `## Result` links the file and the run log.
  - Record the result in the vault Roadmap: Phase 2 done, apart from `claudechestra-testing`.
- Specs: `roadmap.md` marks the audio part of Phase 2 done, and `modules/audio-mastering.md` describes the KB seed notes.
- `make check` passes.

## Out of scope

- `claudechestra-testing`, the cross-repo end-to-end suite: its own repo and task.
- Per-genre targets and profiles (`make_profile`).

## Open questions

1. **The targets.** Confirm the starting numbers above, especially for SoundCloud and Bandcamp, where louder masters are common because neither normalizes.
