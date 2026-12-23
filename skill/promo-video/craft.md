# Craft

## The idea

Write three ideas in `research/notes.md`, each as: **main object, story in one sentence, what is at stake, signature moment, look, sound.** Pick the one that passes all of these:

- The main object could belong only to this brand (its product, its shape, its ritual)
- Someone or something wants something, and could fail to get it
- One **signature moment** people would send to a friend, impossible in real life and obvious in half a second
- Look, movement and sound differ from every earlier film (`studio.py list`, then `sheet VIDEO` for each finished one and look at its `source/out/sheet.png`)
- It is entertaining with the brand name removed, and pointless with a rival's name put in

Good: a croissant with five minutes left before the bin (a food-rescue app). Weak: "see all your money in one place" over a tour of features (any budget app).

## The shape of 61 seconds

| Part | Time | Job |
|---|---|---|
| Hook | 0 to 3 | The main object, already in trouble or already strange, plus at most five words. It moves from the first frame |
| Turn | to about 12 | What is at stake, then the brand arrives **by name** |
| Proof | to about 35 | Two or three scenes: the product used by a visible tap or hand on one real screen (at most 10 seconds), then what that action causes in the film's world. One action and its result, not several features |
| Signature | about 35 to 48 | A short build-up, then the signature moment as its own scene of 4 to 6 seconds: the biggest picture and the biggest sound |
| Weight | to about 56 | One true number, made out of the film's own objects. If no sourced number exists, use one true fact in words; never invent a number |
| End card | last 5 | Brand name large, what to do in plain words, unofficial note, and a last frame that flows into the first |

Six to eight scenes, each a **different kind of picture**: close-up, wide view, flat screen, crowd, number, one object alone. If the same object returns, change its size, angle or state.

### The first three seconds

Write five different opening lines and first pictures, then choose. The winner does all of these:

- **Opens a question** the viewer needs answered, about them or about something about to go wrong. "This croissant has 5 minutes left" and "Who read your letter first?" do; "This island makes honey" is a calm statement
- **Shows the real product or the main object** big in the first frame, good enough to want
- **Changes the whole picture three times by second 2** (colour, object, state or view), each on a beat. A slow camera move does not count
- **Pays off a small surprise by second 4** (a word turning into another, a sudden loss), while the big question stays open until the product answers it

An establishing view of a place, a slow glide, or a frame that is mostly empty never opens a film.

### Pace

Something **transforms** every 1 to 1.5 seconds: a new object, a new state, a new view or a join. A blink or slow drift does not count. A scene longer than 3 seconds needs its own list of beats before you build it, like this:

| Beat | What transforms |
|---|---|
| 0 | parcel slams down, table cracks |
| 2 | its label spins to "LATE" |
| 4 | parcel flips: the other side is torn open |
| 6 | it bursts, and a smaller parcel is inside |

Weak: the parcel lands at 0 and only its label changes until 8. Hold still for up to a second after the biggest hit, and nowhere else.

The opening scene has the most beats of all. The first frame already shows the whole object and the start of the words.

### Each scene

At any moment there is **one** thing to look at, **one** short line and **one** movement that matters. Through a scene the same main object goes through its beats: change its state, view or size before adding a new object. A second line replaces the first, never joins it. A named object carries into the next scene. If a scene feels empty, make the main thing bigger before adding another thing. If it feels crowded, delete before shrinking.

### Making people want it

- **A picture of an idea is not enough.** Show the product itself working, large and readable, by about second 5 of the sample and second 20 of the film.
- **Answer the opening question on screen with something specific.** "What did you pay last time?" ends with a price, not a slogan.
- **Every transformation tells something new.** When the main object changes shape, the new shape is the next benefit: a tick becomes the timer it starts, the timer's ring becomes the chart.
- **A phone screen never just sits there.** Something on it changes every second, and the part that matters is enlarged until its words are as big as a headline. Show a second benefit if the scene lasts over three seconds.
- **End on what the viewer gains**, then the logo.
- **Give the signature change time:** at least 1.5 seconds of visible change, then hold the result for a second at most.
- **Keep the main object whole.** A cropped close-up of a plain part (a bar, a strap, an edge) looks like nothing is happening. The object fills at least a third of the space under the words.

### The surprise

The strongest endings change what you thought you were watching: the snowy city was inside a paperweight on someone's desk. Aim for one, hold it at least a second, and frame it so the clue still reads at phone size.

## Joins

No plain cuts or fades. Pick by meaning, and use each kind at most once per film:

| Join | Works when |
|---|---|
| Dive through an opening | going inside the product |
| Fall or fly with the object while the world changes | time or place changes |
| Shape match: a ring becomes a wheel becomes a coin | two ideas are secretly the same |
| Fold, unfold, crumple | paper, cloth, maps, packaging |
| Shatter, then rebuild as something else | an old way is replaced |
| Pour, stack or swarm into a word or number | many small things add up |
| Colour floods out from a hit | the mood flips |
| Pull back: the scene was inside something | a surprise about scale |

The two sides must match in position, size, angle and speed on the join itself. Slow down before a join, not on it. A join takes under a second, and the frame is never nearly empty for longer than half a second.

## Movement

- Things anticipate, move fast, then settle. `E.io` for travel, `E.out` for arrivals, `spring` for landings.
- Big areas of bright and dark detail sweeping past quickly count as flashing. Use fewer, larger shapes or a slower camera. When the background changes colour on beats, step from light to dark or dark to light once, not back and forth.
- A held line needs something alive beside it: a blink, a sway, a slow push in.

## Words

One heavy display font, at most seven words at a time, on screen for at least a second plus a third of a second per word. Keep them inside x 70 to 960 and y 220 to 1500, with a plain colour behind and clear space from every object. Time the whole sentence yourself: the review tool is more lenient and times each line separately. Numbers and brand names stay whole and still while being read. Buttons to tap sit above y 1300.

The end card is the one exception to seven words: brand name first, then one instruction of at most five words, then a short note, smaller but readable on a phone: "Unofficial fan concept", or the confirmed website or address if the brand approved the film. Hold all three together for at least 2 seconds.

## Sound

`audio.py` reads the same `timeline.json`, so use `at('scene.hit')` and never type a time twice.

- Each important movement gets two or three layers: a body (`thud`, `impact`), a character sound that fits the material (paper, wood, glass, cloth) and sometimes a sparkle. Quiet movement gets one soft sound or none.
- `library` downloads 320 free effects once. `s.play(name, t)` lands the effect's own hit point on `t`.
- Build two music styles with different instruments, not the same tune twice. Drop the music out just before the signature moment.
- Repeat a sound only when its picture repeats, and vary its pitch.

## Building

- Each scene is one file in `source/scenes/`, with its times in `timeline.json`. Shared objects and any shape used on both sides of a join go in `film.js` or a file beside it. `template/video/` shows the format; the headers of `kit/*` list the helpers.
- A frame depends only on `t`: no clock, no `Math.random`, no stored state. Use `rnd(i)`.
- Look at `sheet VIDEO 1.2 3.4 …` after every scene, before starting the next.
- Real depth (three.js) suits objects and places. Flat drawing suits screens and type. Do at least the main object in depth. For metal, set `envMap` on the material itself: three.js ignores `envMapIntensity` when the reflections come from `scene.environment`.
- For worked examples: Black Orange (`videos/black-orange/`) has pages in 3D, a tunnel, a shatter and a number made of bricks. The Too Good To Go film, if it is on this computer, has a clay character, a rebuilt app screen, a folding street and a number made of food.
