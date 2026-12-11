# 001: Project initialization

## Context

`claudechestra-audio-mastering` is the `audio_mastering` module of Claudechestra, the first module outside core (Phase 2). The repo has only `README.md`, `LICENSE` (MIT), `.gitignore` and `.development/`; branches `main` (releases) and `develop` (working base).

Specs (`../claudechestra-develop/specs/`): `modules/audio-mastering.md`, `module-contract.md` (repo layout, manifest, entry point, lifecycle), `roadmap.md` (Phase 2). The owner's acceptance criteria: vault `docs/Roadmap/Audio mastering roadmap.md`. Rules: `../claudechestra-develop/CLAUDE.md` (venv, Makefile interface, tests first, no mocks, change pipeline).

Owner decisions so far (2026-12-10 and 2026-12-11):
- Module id `audio_mastering` (ids match `^[a-z][a-z0-9_]*$`). Skills are `audio_mastering.<skill>`, notes go in `KB/audio_mastering/`.
- Bounces live in `~/Music/Bounces`. Only exported audio is touched, never Logic projects.
- Outputs go to core's per-run folder `~/AgentOutput/<run_id>/`, not a shared `~/AgentOutput/audio/`.
- Bad inputs are refused at planning, through a core hook (core task 043).
- Skills, in order: `master_track` (002), starter notes (003), release and Phase 2 check (004), `analyze_audio` (005), `make_profile` (006), `master_by_reference` (007), `convert_audio` (008), `download_track` (009).

Core is at 0.1.3 (tag `v0.1.3`): `module add`/`module list` and `kb_seed` seeding exist (core task 039). Users install modules with the entry repo's `claudechestra-setup --module <id>`, which reads its catalog (`skvoter/claudechestra`, `src/claudechestra_setup/catalog.toml`).

This task is tooling only, like monitoring's task 001. The manifest, settings and module object come in task 002, because a manifest must declare at least one skill.

## Reasoning

- Same tooling as core and monitoring, so every repo is driven the same way: uv, hatchling, ruff, strict mypy with the pydantic plugin, pytest, the common Makefile targets, CI calling `make` targets.
- Core is a runtime dependency from the start: a module is built against core's Protocols (`Skill`, `SkillContext`, `Commands`, `Files`) and `ModuleRef`. Pin it like monitoring: a git dependency on core's `main` (its latest release), locked in `uv.lock`, plus `make upgrade-core`.
- Package name `claudechestra_audio_mastering`, distribution `claudechestra-audio-mastering`, as in the contract's examples.
- CI on `ubuntu-latest` like monitoring (nothing here is macOS-only), with `ffmpeg` from apt so the integration tests from task 002 run in CI.

## Implementation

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

- `pyproject.toml`: `version = "0.1.0.dev0"`, `requires-python = ">=3.12"`, `license = "MIT"`, `license-files = ["LICENSE"]`. Runtime deps: `claudechestra-core @ git+https://github.com/skvoter/claudechestra-core@main` and `pydantic`. No entry point yet. Dev group: `pytest`, `pytest-cov`, `ruff`, `mypy`. Ruff, mypy (`strict`, `plugins = ["pydantic.mypy"]`) and pytest settings as in monitoring, including the `integration` marker, deselected by default.
- `Makefile`: the common targets (`help` default, `install`, `test`, `test-integration`, `lint`, `format`, `typecheck`, `check`, `clean`) plus `upgrade-core`.
- CI: monitoring's workflow (`ubuntu-latest`, setup-uv, `make install`, `make check`) on pushes and PRs to `develop` and `main`, plus `sudo apt-get install -y ffmpeg` and `make test-integration`. [Guess] If ffmpeg makes CI too slow, drop that step and keep integration tests local.
- `README.md`: status "in development", how to run `make check`.

### Tests to write first

- `__version__` equals the installed package metadata.
- `import claudechestra` works and the installed core version is in `>=0.1,<0.2`.

## Acceptance criteria

- `make install && make check` pass from a fresh clone; CI is green on the PR.
- `make clean` leaves `.venv` and `.development/` alone.
- A PR into `develop`.

## Out of scope

- Manifest, settings, `ModuleRef`, entry point, skills (002); `kb_seed/` (003).

## Open questions

None. Core is public, so CI installs it by git URL with no token.
