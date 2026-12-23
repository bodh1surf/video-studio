# Working in this repo

Making, changing or finishing a video? Follow `skill/promo-video/SKILL.md`. README.md has the layout and commands. A category's `brand.json` notes are rules, not suggestions, and `taste.md` records what the owner likes.

## Films
- One folder per video, one file per scene (`source/scenes/`). All times live in `source/timeline.json`: picture and sound both read it. Never type a time into a scene or `audio.py`.
- Black Orange predates this format and is self-contained. Leave its files as they are; use it as a reference for 3D pages, the tunnel, brick numbers and image layers (`cut.py`).
- A frame depends only on `t`: no Date, Math.random or stored state. Use `rnd(i)`. Pieces are rendered separately and saved, so anything else breaks at the joins.
- Guard radii and sizes against going negative: one bad frame stops a whole piece.

## Shared tools
- `kit/` and `tools/` serve every video. After changing them, run a draft and review of the template film, and `studio.py check website-promo`.

## Privacy
- New videos are ignored by git. Only add one (a line in `.gitignore`) when the owner says it can be public.
- Commit working steps locally. Ask before pushing. Never commit other people's videos, photos or `library/`.
- Raise `version` instead of using `--replace` once a version has been shared.
