# Video studio

Every video lives here, grouped by category (usually a client). The animation, sound and rendering tools are shared, so a new video never starts from nothing.

```
videos/
  black-orange/                  one folder per category (usually a client)
    brand.json                   its colours, fonts, website and rules
    2026-12-website-promo/       one folder per video
      video.json                 title, version, size, length and words
      finals/                    finished videos, phone copies, cover
      source/                    timeline.json, scenes/, audio.py, images (assets/)
      research/                  facts with sources, screenshots, progress.md
skill/      the promo-video skill: how a video gets made, start to finish
taste.md    what the owner likes, updated after every video
kit/        shared animation and sound building blocks, and fonts
template/   the starting point copied for each new video
tools/      the commands below
library/    free sound effects (downloaded, not stored in git)
```

## Make a new video

In Claude Code, type `/promo-video` and a name or link:

```
/promo-video hevy
```

You get a short moving sample with two sound choices. Say yes, or what to change, and the full 61-second video follows.

## New videos stay on this computer

Git ignores new video folders, so nothing is uploaded by accident. They are **not backed up** until you say one can be public or copy it somewhere yourself.

## Commands

Each starts with `python tools/studio.py`. VIDEO can be part of a name, such as `quick-wins`.

| Command | What it does |
|---|---|
| `list` | Shows every category, video and finished file |
| `new CATEGORY "TITLE"` | Starts a video from the template. Add `--seconds 61`, or `--format square` or `wide` |
| `research VIDEO "NAME or LINK"` | Gathers facts, screens, colours and fonts from official pages |
| `preview VIDEO` | Plays it in your browser with a slider |
| `sheet VIDEO [seconds]` | Makes one picture showing many moments |
| `audio VIDEO` | Rebuilds the sound |
| `sample VIDEO --scenes a,b` | Makes a short full-quality sample, once with each music style |
| `draft VIDEO` | Makes a quick half-size version of the whole film |
| `review VIDEO` | Checks for flashing, jumps, empty moments, hidden or rushed words and late sounds |
| `strips VIDEO` | Ten frames a second of every scene, for finding small faults |
| `library` | Downloads the free sound effects (once) |
| `render VIDEO` | Makes the finished video, a no-music version, a cover and a phone copy, then checks them |
| `check VIDEO` | Repeats the checks |

Only scenes that changed are rendered again. Finished videos are never overwritten: raise `version` in `video.json` for a new one.

## Setting up on another computer

Install Python, Node.js, Google Chrome, ffmpeg and Git LFS (it stores the large video files), then run in this folder:

```powershell
git config core.longpaths true
```
```powershell
git lfs install --local
```
```powershell
git lfs pull
```
```powershell
npm install
```
```powershell
pip install -r requirements.txt
```

To add the skill to Claude Code, link it once:

```powershell
New-Item -ItemType Junction -Path "$HOME\.claude\skills\promo-video" -Target "$PWD\skill\promo-video"
```

## Licences

Fonts are under the SIL Open Font License; each licence is in `kit/fonts/`. Sound effects come from Wyzowl's sfx-kit (CC0) and from code in this repo.
