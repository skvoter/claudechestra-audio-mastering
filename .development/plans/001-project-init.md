# 001: Project initialization — plan

## Summary

Set up `claudechestra-audio-mastering` with the same tooling as core and monitoring: uv, hatchling, ruff, strict mypy with the pydantic plugin, pytest with an `integration` marker, the common Makefile targets plus `upgrade-core`, and CI on `ubuntu-latest` calling `make` targets (with `ffmpeg` from apt and `make test-integration`). Core is a runtime git dependency on its `main`, locked in `uv.lock`. The package only exposes `__version__`; manifest, settings, `ModuleRef` and entry point come in task 002.

## Steps

1. **Version and core import tests first.** Write `pyproject.toml`, `.python-version`, `Makefile`, and an empty package (`__init__.py` with a docstring only, `py.typed`). Write `tests/test_version.py` and `tests/test_core_dependency.py`. `make install`, then `make test`: `test_version` fails with `AttributeError: ... has no attribute '__version__'`. `test_core_dependency` passes right away (it checks the lock, not code we write).
2. **`__version__`.** Read from package metadata (`importlib.metadata.version("claudechestra-audio-mastering")`), as monitoring does. `make test` is green.
3. **What ships has no `.development/`.** Write `tests/test_packaging.py` (integration) first: it fails, because the sdist and `git archive` both contain `.development/`. Then add `[tool.hatch.build.targets.sdist] exclude = [".development"]` and `.gitattributes` (`.development export-ignore`). `make test-integration` is green.
4. **CI.** `.github/workflows/ci.yml`: monitoring's workflow plus `sudo apt-get update && sudo apt-get install -y ffmpeg` and `make test-integration`.
5. **README.** Status "in development", module id `audio_mastering` (the README still says `audio`), how to run `make install` / `make check` / `make test-integration`.
6. **Verify.** `make check`, `make test-integration`, coverage, `make clean` leaves `.venv` and `.development/` in place, and `make install && make check` from a fresh clone of the pushed branch.
7. **PR** `001: Project initialization` into `develop`; CI green.

## Files touched

New:

```
.python-version              # 3.12
.gitattributes               # .development export-ignore            [Guess, see below]
pyproject.toml
uv.lock
Makefile
.github/workflows/ci.yml
src/claudechestra_audio_mastering/
  __init__.py                # __version__ only
  py.typed
tests/
  __init__.py
  test_version.py
  test_core_dependency.py
  test_packaging.py          # integration                           [Guess, see below]
```

Changed: `README.md`. Added after approval: this plan file, committed with the work.

`pyproject.toml`:
- `name = "claudechestra-audio-mastering"`, `version = "0.1.0.dev0"`, `requires-python = ">=3.12"`, `license = "MIT"`, `license-files = ["LICENSE"]`, a one-line description.
- Runtime deps: `claudechestra-core @ git+https://github.com/skvoter/claudechestra-core@main`, `pydantic`. `[tool.hatch.metadata] allow-direct-references = true`. No entry point.
- Dev group: `mypy`, `packaging`, `pytest`, `pytest-cov`, `ruff`.
- Ruff (py312, line length 100, the same rule set), mypy (`strict`, `plugins = ["pydantic.mypy"]`, `files = ["src", "tests"]`), pytest (`-ra --strict-markers -m 'not integration'`, marker `integration: needs system tools (ffmpeg, uv, git)`), all copied from monitoring.

`Makefile`: monitoring's file without `run`: `help` (default), `install`, `test`, `test-integration` (exit code 5, no tests collected, counts as success), `lint`, `format`, `typecheck`, `check`, `clean` (keeps `.venv` and `.development`), `upgrade-core`.

No interfaces (Protocols, classes) are added in this task.

## Tests first

| Test | Asserts | Fakes / markers |
|---|---|---|
| `test_version.py::test_version_matches_package_metadata` | `__version__` equals `importlib.metadata.version("claudechestra-audio-mastering")` and is non-empty | none |
| `test_core_dependency.py::test_core_is_a_supported_release` | `import claudechestra` works; `claudechestra.__version__` is not a pre-release (the lock points at a release on `main`) and is in `>=0.1,<0.2` (`packaging.SpecifierSet`) | none |
| `test_packaging.py::test_sdist_and_wheel_have_no_development_dir` | `uv build` into `tmp_path`; neither artifact has `.development/`; the wheel has `claudechestra_audio_mastering/__init__.py` and `py.typed` | `integration`, skips without `uv` |
| `test_packaging.py::test_git_archive_has_no_development_dir` | `git archive --worktree-attributes HEAD` has no `.development/` and has the package | `integration`, skips without `git` |

No mocks; the packaging tests use the real `uv` and `git` on a `tmp_path`.

## Spec updates

None. No decision changes in this task.

## Risks and [Guess]es

- **[Guess] `.gitattributes` + sdist exclude + `test_packaging.py`.** The task's file list doesn't name them, but it asks for "the same tooling as core and monitoring", both have them, and the release task (004) will need artifacts without `.development/` (core's 045 checks it). Cheap to add now; drop on request.
- **[Guess] `packaging` as a dev dependency**, for the version-range check (monitoring does the same). The task's dev group lists only pytest, pytest-cov, ruff, mypy.
- **[Guess] `apt-get update` before `apt-get install -y ffmpeg`** in CI: GitHub runners' package lists can be stale, and the install fails without it.
- **Core is now 0.1.4, not 0.1.3.** The task says core is at 0.1.3; core 0.1.4 was tagged today (2026-12-11). The lock will resolve `main` to 0.1.4, which is what 002 needs. The version test keeps the task's `>=0.1,<0.2`; see the open question.
- **The `ffmpeg` CI step does nothing useful yet**: there are no ffmpeg tests until 002. It is in the task, and `make test-integration` runs the packaging tests now. If apt makes CI slow, the task's own [Guess] applies (drop it, keep integration tests local).
- **Worktree.** The branch is checked out in a dedicated worktree (`/Users/skvoter/code/claudechestra/.worktrees/claudechestra-audio-mastering/001-project-init`) so parallel task sessions can't mix commits; files are staged by path.

## Noted for later (not changed here)

- `specs/modules/audio-mastering.md` still shows `output_dir = "~/AgentOutput/audio"` and "Done when … `~/AgentOutput/audio/`", while the owner's decision (in this task's Context) is the per-run folder `~/AgentOutput/<run_id>/`. That belongs with the settings in task 002.

## Open questions for the reviewer

1. Version range in `test_core_dependency.py`: keep the task's `>=0.1,<0.2` here and raise it to `>=0.1.4,<0.2` in 002, together with the manifest's `core` pin (recommended: one concern per PR)? Or tighten it now, since 0.1.4 is released?
2. Keep the `.gitattributes` / sdist / packaging-test addition, or leave it for task 004?
