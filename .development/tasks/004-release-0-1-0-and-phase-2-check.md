# 004: Release 0.1.0 and the Phase 2 check from the iPhone

## Context

Phase 2 (`../claudechestra-develop/specs/roadmap.md`) is done when a task written on the iPhone ("Master beat_042 for Bandcamp"), approved and pushed, produces a mastered WAV on the Mac, with the run logged in the vault. After tasks 002 and 003 the module can do that, but nothing is released, so `claudechestra-setup` can't install it: the entry repo's catalog (`skvoter/claudechestra`, `src/claudechestra_setup/catalog.toml`) has no add-on modules, and its docs use core's built-in `notes` as the worked example "until audio-mastering releases" (entry repo plan 002).

Release process: the one core and monitoring use (core tasks 029, 037, 042): a prep PR into `develop`, then a PR `develop` → `main` merged with a merge commit, an annotated tag on `main`, a GitHub release, and `develop` bumped to the next `.dev0`. Nothing is committed to `main` directly.

Depends on tasks 002 and 003, and on core 0.1.4 (task 043) being on core `main`.

## Reasoning

- **0.1.0**: the first release, `master_track` plus the starter notes. The later skills (005-009) ship in later minor releases.
- **The release before the live check**, so the owner's Mac runs exactly the tagged code, installed the way users install it.
- `develop` continues as `0.1.1.dev0`, the rule core uses.

## Implementation

### Release prep (branch from `develop`)

1. `version = "0.1.0"` in `pyproject.toml` and the manifest; `uv lock` (core resolved from `main`, so 0.1.4 or later).
2. `CHANGELOG.md` with `## 0.1.0 — <date>`: `master_track`, the starter notes, the input rules, requirements (`ffmpeg`, `ffprobe`), core ≥ 0.1.4.
3. `README.md`: status 0.1.0; install with `claudechestra-setup --module audio_mastering`, or `claudechestra module add github:skvoter/claudechestra-audio-mastering@v0.1.0` for developers; add `audio_mastering` to `enabled_modules`; make sure core's `allowed_inputs` includes `~/Music/Bounces`; restart the daemon (`launchctl kickstart -k …`).
4. `make check`, `make test-integration`; `uv build`: the wheel has the manifest and `kb_seed/`, neither artifact has `.development/`.
5. PR into `develop`, merge after review.

### Release

6. PR `develop` → `main` "Release 0.1.0", the changelog section as body, merge commit.
7. Tag `v0.1.0` on `main` (annotated), GitHub release with the changelog section.
8. Bump `develop` to `0.1.1.dev0` in a small PR.

### Follow-ups in other repos

- Entry repo task: add `audio_mastering` to the catalog (`ref = "v0.1.0"`, `ffmpeg` as requirement) and switch the docs' worked example and getting-started "Add a module" to it.
- `claudechestra-develop` specs: `README.md` repo table, `roadmap.md` Phase 2.

### Phase 2 check (real vault, with the owner)

- The owner installs the tagged module on the Mac, enables it, restarts the daemon; `doctor` shows `audio_mastering` valid with `ffmpeg` ✓; the starter notes are seeded once.
- On the iPhone, a note "Master beat_042 for Bandcamp" in `Agent/Inbox/`, pushed. The plan names the Bandcamp number from `KB/audio_mastering/Loudness targets`, the exact commands, and `~/AgentOutput/<run_id>/beat_042_master.wav`.
- The owner approves on the phone. The Mac writes the file; the task note's `## Result` links it and the run log; the log lists every ffmpeg command with exit code and duration; `beat_042.wav` is unchanged.
- Record the result in the vault `docs/Roadmap/Audio mastering roadmap.md` and `Roadmap.md`: Phase 2 done apart from `claudechestra-testing`.

## Acceptance criteria

- Tag `v0.1.0` on `main` and its GitHub release exist; `uv add "claudechestra-audio-mastering @ git+https://github.com/skvoter/claudechestra-audio-mastering@v0.1.0"` installs into a project with core and `claudechestra module list` shows `audio_mastering` valid.
- `develop` is at `0.1.1.dev0`.
- The Phase 2 check above passed and is recorded in the vault.

## Out of scope

- `claudechestra-testing` (its own repo and task); PyPI.
- The entry repo catalog change itself (its own task, listed above).

## Open questions

None.
