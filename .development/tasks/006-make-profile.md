# 006: `audio_mastering.make_profile`: a master profile from reference tracks

## Context

The owner's idea 1 (vault `KB/notes/ideas for audio mastering skills.md`, 2026-12-09): give reference audio, measure its loudness and frequency balance with ffmpeg, and save a profile to master other tracks to later (`master_by_reference`, 007). How it looks in use: vault `docs/Use cases/Master to a reference track.md`. Acceptance criteria: vault `docs/Roadmap/Audio mastering roadmap.md`, "`audio_mastering.make_profile`".

Depends on task 005 (`analysis.py`: loudness, true peak, LRA, octave bands) and core 0.1.4 (`check` at planning).

Core facts that shape it:
- A skill writes to the KB only under `KB/<module id>/` (`ScopedKnowledgeBase`), so profiles go in `KB/audio_mastering/profiles/`, which the owner can read and edit in Obsidian.
- `check` can read the KB, so "a profile with that name exists" fails at planning.

## Reasoning

- **A profile is a markdown note**, not a JSON file: the owner sees and edits it, the planner can `kb_search` it, and it is versioned with the vault. Numbers go in frontmatter so code reads them; the body explains them for people.
- **Contents** (the roadmap's list): `integrated_lufs`, `true_peak_db`, `loudness_range_lu`, `bands` (10 octave bands, dB relative to the overall level), plus `sources` (file names) and `created`. Stereo width and dynamics are left out until the owner decides (open question 1).
- **Several references**: each field is the arithmetic mean over the files [Guess]. A single quiet intro shouldn't skew it much at 1-5 files.
- **Which files**: references live in `~/Music/References` by default, a new module setting `reference_inputs`; the bounce folders are allowed too, so the owner can profile one of their own masters. Same rules as every skill (no `.logicx`, audio extensions, exists).
- **Name**: `name` becomes the file name `profiles/<name>.md`. [Guess] Lowercase letters, digits, spaces, `-` and `_`, 1-40 characters, so it is a safe file name and easy to say in a task ("the dusty profile").

## Implementation

- `settings.py`: `reference_inputs: list[Path] = [~/Music/References]`.
- `profile.py` (pure): `Profile` model; `average(analyses)`; `to_note(profile) -> str` (frontmatter + a readable band table + "Made from …"); `from_note(text) -> Profile` (used by 007); tags `[audio_mastering, audio_mastering/profile]`.
- `skills/make_profile.py`: `MakeProfile` (`risk = "write"`, `CheckedSkill`). Inputs `paths: list[str]` (1-5), `name: str`.
  - `check`: input rules for each path (bounce or reference folders); the name rule; `ctx.kb` has no `audio_mastering/profiles/<name>.md` (message: "a profile named … exists; pick another name").
  - `preview`: output `KB/audio_mastering/profiles/<name>.md`; the analysis commands per file.
  - `run`: analyse each file (005), average, write the note with `ctx.kb.write`. If the note appeared since planning, `write` must not overwrite: check again right before writing and fail.
- Manifest: the new skill.

### Tests to write first

- `profile.py`: averaging two analyses; `to_note` → `from_note` round-trip; frontmatter has exactly the roadmap's fields plus `sources` and `created`; the note text parses with core's `note_tags`.
- The skill with fakes: one file and three files; `check` refuses an existing profile name, a bad name and a file outside the folders; the reference file is only in `reads`; nothing is written when one analysis fails.
- Integration (gated on ffmpeg): a profile from generated pink noise; making it twice from the same file gives the same numbers ±0.1; the reference's bytes and mtime are unchanged; a non-audio file fails and writes nothing.

## Acceptance criteria

- The roadmap's `make_profile` criteria hold (read-only on references, the frontmatter fields, averaging, repeatable ±0.1, existing name fails with the profile unchanged, non-audio fails and writes nothing).
- Live check on `claudechestra-vault-test`: "Make a master profile 'dusty' from ~/Music/References/dusty_reference.wav" plans one `audio_mastering.make_profile` step showing the note path; after approval `KB/audio_mastering/profiles/dusty.md` is committed by the agent.
- `make check` and `make test-integration` pass. Companion spec PR: `modules/audio-mastering.md` (skill, setting, profile format); vault: the use case and roadmap updated (no longer "not decided").

## Out of scope

- Mastering to a profile (007); downloading references (009); editing or deleting profiles (the owner edits the note).

## Open questions

1. **What goes into a profile** (still on the owner's list): loudness and frequency balance only, as here, or also stereo width and dynamics (crest factor)? Recommended: start with the roadmap's fields; adding a field later doesn't break old profiles if it is optional.
2. **Reference folder**: is `~/Music/References` right? It must also be in core's `allowed_inputs`.
