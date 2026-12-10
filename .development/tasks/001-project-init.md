# 001 — Project initialization for `claudechestra-audio-mastering`

## Context

`claudechestra-audio-mastering` is the `audio_mastering` module of Claudechestra and the first module outside core (Phase 2). Specs (`../claudechestra-develop/specs/`):
- `modules/audio-mastering.md`
- `module-contract.md`: repo layout, manifest, entry point, lifecycle
- `roadmap.md`, Phase 2

The owner's vault roadmap (`claudechestra-vault/docs/Roadmap/Audio mastering roadmap.md`) has the acceptance criteria.

Owner decisions on 2026-12-10:
- `audio_mastering.master_track` (mastering to given values) ships first. Profile and reference mastering come later.
- Bounces live in `~/Music/Bounces`.
- The module id is `audio_mastering` (renamed from `audio`). Core ids match `^[a-z][a-z0-9_]*$`, so not `audio-mastering`. Skills are `audio_mastering.<skill>`, KB notes go in `KB/audio_mastering/`.

The repo was created on 2026-12-10 with only `README.md`, `LICENSE` (MIT), `.gitignore` and `.development/`. Branches: `main` (releases) and `develop` (working base). Follow `../claudechestra-develop/CLAUDE.md` for everything: venv, Makefile interface, tests first, no mocks, the change pipeline.

This task is tooling only, like monitoring's task 001 (`../claudechestra-monitoring/.development/tasks/001-project-init.md`). Copy its choices so every repo is driven the same way. The manifest, settings and module object come in task 002, because a manifest must declare at least one skill (`modules/manifest.py`).

## Reasoning

- Same tooling as core and monitoring: uv, hatchling, ruff, strict mypy with the pydantic plugin, pytest, the common Makefile targets, and CI calling `make check`.
- Core is a runtime dependency from the start. A module is built against core's Protocols (`SkillContext`, `Commands`, `Files`, `Skill`) and `ModuleRef`. Pin it the way monitoring does: a git dependency on core's `main` (its latest release), locked in `uv.lock`, plus a `make upgrade-core` target.
- The package name is `claudechestra_audio_mastering`, as in the contract's examples.

## Implementation

### Files

```
.python-version              # 3.12
pyproject.toml
uv.lock
Makefile
.github/workflows/ci.yml
src/claudechestra_audio_mastering/
  __init__.py                # __version__ from package metadata only (no `module` yet)
  py.typed
tests/
  __init__.py
  test_version.py
```

- `pyproject.toml`:
  - `name = "claudechestra-audio-mastering"`, `version = "0.1.0.dev0"`, `requires-python = ">=3.12"`, `license = "MIT"`, `license-files = ["LICENSE"]`.
  - Runtime deps: `claudechestra-core @ git+https://github.com/skvoter/claudechestra-core@main` and `pydantic`. No entry point yet (task 002).
  - Dev group: `pytest`, `pytest-cov`, `ruff`, `mypy`.
  - Ruff, mypy (`strict`, `plugins = ["pydantic.mypy"]`) and pytest settings the same as monitoring's, including the `integration` marker, which is deselected by default.
- `Makefile`: monitoring's common targets (`help` as the default, `install`, `test`, `test-integration`, `lint`, `format`, `typecheck`, `check`, `clean`) plus `upgrade-core`.
- CI: the same as monitoring's `.github/workflows/ci.yml` (`ubuntu-latest`, setup-uv, `make install`, `make check`) on pushes and PRs to `develop` and `main`. Also `sudo apt-get install -y ffmpeg` and `make test-integration`, so the integration tests from task 002 run in CI. [Guess] If installing ffmpeg makes CI too slow, drop that step and keep integration tests local.

### Tests to write first

- `__version__` matches the installed package metadata.
- `import claudechestra` works, and the installed core version is in `>=0.1,<0.2`.

## Acceptance criteria

- `make install && make check` pass from a fresh clone. CI is green on the PR.
- `make clean` leaves `.venv` and `.development/` alone.
- A PR into `develop`.

## Out of scope

- The manifest, settings, `ModuleRef`, the entry point and every skill (task 002).
- `kb_seed/` starter notes (task 003).

## Open questions

None. Core is public, so CI installs it by git URL with no token.
