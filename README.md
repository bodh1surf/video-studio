# Video studio

Every video lives here, grouped by category (usually a client). The animation, sound and rendering tools are shared, so a new video never starts from nothing.

```
videos/
  black-orange/                  one folder per category
    brand.json                   its colours, fonts, website and rules
    2026-12-website-promo/       one folder per video
      video.json                 title, version, size, length and words
      finals/                    finished videos, plus phone copies
      source/                    animation (film.js), sound (audio.py), images (assets/)
      research/                  notes, facts and screenshots
kit/        shared animation and sound building blocks
template/   the starting point copied for each new video
tools/      the commands below
```

## Make a new video

```powershell
python tools/studio.py new "Black Orange" "Quick wins advert" --seconds 15
```

Use a new category name to start a new client. Add `--format square` or `--format wide` for other shapes.

1. For a new client, set the colours and website in `brand.json`.
2. Change the words in `video.json`, and the scenes in `source/film.js`.
3. `preview` it, then `render` it.

## Commands

Each starts with `python tools/studio.py`. VIDEO can be part of a name, such as `quick-wins`.

| Command | What it does |
|---|---|
| `list` | Shows every category, video and finished file |
| `new CATEGORY "TITLE"` | Starts a video from the template |
| `preview VIDEO` | Plays it in your browser with a slider |
| `sheet VIDEO` | Makes one picture showing many moments |
| `audio VIDEO` | Rebuilds the sound |
| `render VIDEO` | Makes the finished video and a phone copy under about 25 MB, and checks both picture and sound |
| `check VIDEO` | Repeats the checks |

Finished videos are never overwritten. To make a new version, raise `version` in `video.json`.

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

Fonts: Geist and Geist Mono, under the SIL Open Font License.
