# 009: `audio_mastering.download_track`: get a track from a YouTube or SoundCloud link

## Context

The owner's idea 4 (vault `KB/notes/Skill idea - download a track by link.md`, `ideas for audio mastering skills.md`): download a track's audio from a YouTube or SoundCloud link, mainly to get reference tracks for `make_profile` (006). Decided on 2026-12-10 (vault Roadmap decisions 15 and 16, `specs/decisions.md`): part of `audio_mastering`; the module gets network access; core needs network rules for modules first; tool `yt-dlp`; Spotify dropped.

**Blocked by core task 044** (`claudechestra-core/.development/tasks/044-skill-network-and-requirements.md`): network hosts and system requirements per skill. It gives:
- `[[skills]] network = [...]`: the hosts a skill reaches (`youtube.com`, `youtu.be`, `soundcloud.com` and their CDN domains), shown in the plan and covered by its hash; enabling the module is enough (owner, 2026-12-11). Declared and approved, not yet enforced (no sandbox);
- `[[skills]] requires = ["yt-dlp"]`: without `yt-dlp` only this skill is unavailable, the module and mastering keep working, and `doctor` says so.

Also depends on 002 (rules, naming, fakes) and core 0.1.4.

## Reasoning

- **Two commands**: first `yt-dlp --no-playlist --skip-download --print "%(title)s" --print "%(duration)s" --print "%(extractor_key)s" URL` to get the title and confirm it is one track; then the download with a fixed output path built from the cleaned title, `--no-playlist --no-overwrites -f bestaudio -x --audio-format wav -o <run dir>/<title>.%(ext)s`. A fixed path is what the command helper can declare as `writes`.
- **WAV output** (owner, 2026-12-11): `make_profile` and `analyze_audio` read any format, but WAV avoids a second decode question and makes the file obviously "a reference to measure". The source is lossy anyway; the plan says so.
- **`yt-dlp -x` deletes its intermediate download**: a delete, even inside the new run folder. Use `-k` (keep) so nothing is deleted [Guess], at the cost of a second file in the run folder.
- **Links**: only `youtube.com`, `www.youtube.com`, `m.youtube.com`, `music.youtube.com`, `youtu.be` and `soundcloud.com` (plus `www.`, `m.`), `https` only. Anything else, playlists (`list=` on YouTube, `/sets/` on SoundCloud) and channel or profile pages are refused at planning (owner, 2026-12-11).
- **The plan shows the link and the exact commands**; the title appears in the run log (the planner can't call yt-dlp).
- **Where the file ends up**: the run folder only, like every skill (owner, 2026-12-11). With 008's decision skills can read `~/AgentOutput/`, so `make_profile` can use a download directly when `reference_inputs` includes it (the plan of this task adds `~/AgentOutput` to that default).
- **Legal note**: one sentence in the skill description and the README, "only download what you have the right to use" (owner, 2026-12-11).

## Implementation

- `links.py` (pure): parse and classify a link (YouTube video, SoundCloud track, refused with reason); normalise it (strip tracking parameters, but keep `v=` and `t=`).
- `skills/download_track.py`: `DownloadTrack` (`risk = "write"`, `CheckedSkill`), inputs `url: str`. `check` refuses per `links.py`. `preview`: the output pattern `~/AgentOutput/<run_id>/<title>.wav` and both commands. `run`: the info command, the clean title (shared `naming.py`), the download, then `ffprobe` to confirm audio; the message gives the title, duration and path, and suggests `make_profile` for a reference.
- Manifest: the skill with `requires = ["yt-dlp"]` and its `network` hosts (core 044). README: which hosts it reaches.

### Tests to write first

- `links.py`: accepted video and track links (all host variants); refused: http, other hosts, Spotify, playlists, sets, channel pages, `-`-prefixed strings.
- The skill with fakes: the commands and their order; a title with `/` or `:` becomes a safe file name; `_2` on a clash; a playlist detected by the info command (several titles) fails before downloading; yt-dlp exit codes and timeouts fail with the tail.
- Integration: marked `network` as well as `integration` and skipped by default (CI never hits YouTube); a manual run against a Creative Commons SoundCloud track.

## Acceptance criteria

- From the owner's skill note: YouTube and SoundCloud links work, everything else is refused at planning; output is a new file in the run folder, never an overwrite; the plan shows the link and the exact commands; without `yt-dlp` only this skill is disabled and `doctor` says so.
- The plan shows the hosts the skill reaches (core 044), including the CDN domains.
- Live check: "Download https://soundcloud.com/… as a reference" plans one step; after approval the WAV is in `~/AgentOutput/<run_id>/`; then "Make a profile 'x' from it" works (reads the download from `~/AgentOutput/`, decided with 008).
- `make check` passes. Companion spec PR: `modules/audio-mastering.md`, `safety.md` cross-reference to the network rules.

## Out of scope

- Spotify (dropped), playlists and sets, other sites, metadata and artwork.
- Core task 044 itself.

## Decisions

- Downloads are saved as WAV (owner, 2026-12-11).
- Downloads stay in the run folder only; no writes to `~/Music/References/` (owner, 2026-12-11).
- Playlists and SoundCloud sets are refused at planning (owner, 2026-12-11).
- A one-sentence legal note in the description and README is enough (owner, 2026-12-11).

## Open questions

None.
