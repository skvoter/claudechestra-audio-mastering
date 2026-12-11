# 003: Starter notes in `KB/audio_mastering/`

## Context

After task 002, `audio_mastering.master_track` takes an explicit `target_lufs`. A platform name ("for Bandcamp") is turned into a number by the planner, which reads `KB/audio_mastering/` with `kb_search`/`kb_read` (core task 035) and puts the number in the plan. That needs notes there: the module's `kb_seed/`, which the daemon copies into the vault (core task 039, released in core 0.1.3).

How seeding works (`../claudechestra-develop/specs/module-contract.md`, "Lifecycle", step 5): `kb_seed/` sits inside the package and is read with `importlib.resources`; only `.md` files are seeded, for enabled modules, in the first good poll cycle, into that cycle's agent commit; a file that already exists is never overwritten, and a seeded note the owner deleted is never brought back (`<state_dir>/seeded.json`).

Owner's criteria: vault `docs/Roadmap/Audio mastering roadmap.md` ("Starter notes", "Turn a platform name into a LUFS target", and "an explicit number in the request wins").

Depends on task 002.

## Reasoning

- Platform targets are domain knowledge the owner edits, so they are markdown in the vault, not constants in code (`module-contract.md`, "Rules for module authors").
- One note per topic keeps `kb_search` hits small:
  - `Loudness targets.md`: one table, platform → integrated LUFS and true peak, a short note per row, and the date the numbers were checked.
  - `Export presets.md`: `wav24` and `mp3_320`, when to use each.
- Frontmatter `tags: [audio_mastering, audio_mastering/targets]` (or `audio_mastering/presets`), so `kb_search tags=["audio_mastering"]` finds them. The text tells the planner that an explicit number in the request wins over the table.
- Starting numbers, confirmed by the owner on 2026-12-11: Spotify -14, YouTube -14, Apple Music -16, SoundCloud -14 (doesn't normalize; -9 to -11 is an option for club tracks), Bandcamp -14 (doesn't normalize), streamed DJ mixes -14. True peak -1 dBTP everywhere.
- The table format is a contract with the planner and the owner's edits, so a test parses it.

## Implementation

- `src/claudechestra_audio_mastering/kb_seed/Loudness targets.md` and `kb_seed/Export presets.md`; make sure hatchling ships them in the wheel.
- `MasterTrack.description` and the `target_lufs` description name the note: "look the platform up in KB/audio_mastering/Loudness targets and pass the number".
- `README.md`: what the starter notes are and that editing them in the vault changes every later plan.

### Tests to write first

- The installed package ships both seed notes (`importlib.resources`), and core's `seed_files` for the package returns exactly them.
- Each note has valid frontmatter with the `audio_mastering` tag, and core's `note_tags` returns it.
- The loudness table parses: each row has a platform, a LUFS value from -30 to -5 and a true peak ≤ 0.
- The wheel (`uv build`) contains `claudechestra_audio_mastering/kb_seed/Loudness targets.md`.

## Acceptance criteria

- On `claudechestra-vault-test` with `audio_mastering` enabled, the daemon seeds `KB/audio_mastering/Loudness targets.md` and `Export presets.md` once; a restart commits nothing.
- "Master ~/Music/Bounces/test.wav for Bandcamp" plans `audio_mastering.master_track` with the Bandcamp number from the note; the planner's log shows a `kb_search`/`kb_read` of `KB/audio_mastering/`. "… for Bandcamp at -9 LUFS" plans -9.
- Companion PR in `claudechestra-develop`: `modules/audio-mastering.md` describes the seed notes.
- `make check` passes.

## Out of scope

- Profiles (`KB/audio_mastering/profiles/`, task 006); per-genre targets.
- The release and the Phase 2 check on the real vault (004).

## Decisions

- The starting targets stay as listed, including -14 LUFS for SoundCloud and Bandcamp; the note mentions -9 to -11 as an option for club tracks on platforms that don't normalize (owner, 2026-12-11).

## Open questions

None.
