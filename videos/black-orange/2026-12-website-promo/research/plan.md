# Black Orange film: design and build plan

**Goal:** a 40 s vertical (1080x1920, 60 fps) film that shows what blackorange.ltd does without feeling like an advert.
**Approved:** the dot storyboard, vertical, ~40 s, no voice. Added request: turn the site's still images into moving transitions, but only where they look good.

## Constraints
- One unbroken shot. No cuts or crossfades: every scene becomes the next through a visible object.
- Colours `#0A0A0A`, `#FAFAFA`, `#FF5500`; Geist and Geist Mono from the site.
- Copy and figures come from the site word for word. No past employer or client names.
- Tim's photo is never altered, only revealed, scaled and cropped.
- 120 BPM (beat = 0.5 s = 30 frames). Moves land on beats; sounds land one frame after picture.
- Important text stays inside x 80-1000, y 230-1560 (clear of Reels/TikTok controls).
- All sound is synthesised, so nothing needs a licence. Target -14 LUFS, peak at or below -1 dBTP.

## Approaches considered
1. Remotion: fine, but adds React and a licence condition. 2. Generative video: cannot keep site text or Tim's face exact.
3. **Chosen:** canvas + three.js page, every frame a pure function of time, captured by Chrome, encoded by ffmpeg.

## Timeline
| s | Scene | Becomes the next by |
|---|---|---|
| 0-4 | What's slowing you down? Dot tangles EMAIL, RETYPING, SPREADSHEET, ERRORS | tangle pulled taut |
| 4-9 | ORDERS, SYSTEM, DESPATCH. Less admin / fewer mistakes / systems that work together | line is a page seen edge-on |
| 9-14 | Real mobile pages turn in 3D, scroll to "Business first" | the card lifts off the page |
| 14-18 | Business first. AI switch on, then off | knob drops out and bursts |
| 18-26 | Three site illustrations, animated | orange pieces carry between them |
| 26-30 | ~30 years, 40,000+ users | cubes fly into a mosaic |
| 30-34 | Tim's portrait, "Hi, I'm Tim." | portrait closes into the dot |
| 34-37 | Four steps: call, review, fix, hand over | dot drops |
| 37-40 | Button, tap, logo, address | end hold |

## Files
- `video/cut.py`: site images to layers. `video/film.js`: `window.renderAt(t)`. `video/render.py`: stills and parallel render.
- `video/audio.py`: score and effects from the same cue times. `video/check.py`: technical checks.

## Checks
- Same time renders the same frame; no blank or frozen stretches; stills reviewed at every transition and its midpoint.
- Text inside safe area; loudness, peak, duration, resolution and frame rate measured on the final file.
