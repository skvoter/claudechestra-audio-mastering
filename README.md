# claudechestra-audio-mastering

The `audio_mastering` module for [Claudechestra](https://github.com/skvoter/claudechestra-core): masters exported audio files (bounces) with `ffmpeg`, so a task like "Master beat_042 for Bandcamp" written on the phone ends with a mastered WAV on the Mac.

It only reads exported audio files from the allowed folders (by default `~/Music/Bounces`). It never touches Logic projects and never changes or deletes an input file. Results are new files in the run's output folder under `~/AgentOutput/`.

Status: in development, no skills yet. Development tasks are in `.development/tasks/`.

## Development

Needs [uv](https://docs.astral.sh/uv/) and Python 3.12+. Core is installed from its latest release on GitHub (locked in `uv.lock`).

```sh
make install            # create .venv and install deps
make check              # lint + typecheck + unit tests
make test-integration   # tests that need system tools (ffmpeg, uv, git)
make upgrade-core       # move to core's latest release, then run make check
make help               # all targets
```

## Licence

MIT
