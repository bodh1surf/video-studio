# Working in this repo

Read README.md for layout and commands. A category's `brand.json` notes are rules, not suggestions.

## Starting a video
- Use `studio.py new`; don't copy an old video by hand. New films import `kit`. The Black Orange promo predates the kit and is self-contained: leave it that way, and use it as a reference for advanced scenes (3D pages, tunnel, brick numbers, image layers in `cut.py`).
- Put approvals, sources and feedback in `research/notes.md`.

## House style
- One unbroken shot. Each scene becomes the next through a visible object, never a cut or crossfade.
- 120 BPM: moves land on half seconds. Sound lands one frame after picture. Keep times in `film.js` and `audio.py` in step.
- Vertical text stays inside x 80-1000, y 230-1560, clear of Reels and TikTok controls. Main lines stay readable for at least a second.
- Facts and figures come from the client's own material. Never alter a real person's face or photo.
- Sound is synthesised, so there is nothing to license.

## Rules for film code
- A frame depends only on `t`: no Date, Math.random or stored state. Use `rnd(i)`. Rendering runs in 8 separate parts, so anything else breaks at the joins.
- Guard radii and sizes against going negative; one bad frame stops a whole part.

## Before calling it finished
- `sheet` at the middle of every transition and look at it. Then `render`; all checks must pass. Look at any "fast changes" it lists.
- Raise `version` instead of using `--replace` once a version has been shared.
- Commit source and finals together. Never commit other people's reference videos.
