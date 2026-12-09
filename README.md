# claudechestra-audio-mastering

The `audio` module for [Claudechestra](https://github.com/skvoter/claudechestra-core): masters exported audio files (bounces) with `ffmpeg`, so a task like "Master beat_042 for Bandcamp" written on the phone ends with a mastered WAV on the Mac.

It only reads exported audio files from the allowed folders (by default `~/Music/Bounces`). It never touches Logic projects and never changes or deletes an input file. Results are new files in the run's output folder under `~/AgentOutput/`.

Status: not implemented yet. Development tasks are in `.development/tasks/`.

## Licence

MIT
