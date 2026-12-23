# Review

Run `draft VIDEO`, then `review VIDEO`. It measures flashing, empty moments, jumps, reading time, TikTok's button areas, overlapping words and late sounds, and writes `source/out/review/report.md` plus pictures. The tool cannot tell when a picture lands late but its sound is on time: check the `hit-` pictures for that. Treat every "nearly empty picture" line as a must-fix unless `notes.md` says why the emptiness is the point: blind judges marked films down for it every time. The tool finds what can be measured. The viewings find the rest.

## Each round

| Viewing | Pictures | Its one job |
|---|---|---|
| Motion | `join-*`, `hit-*`, `jump-*` | Objects passing through each other, snapping, popping in, or covering the thing you should be looking at |
| Reading | `watch-*`, the word list in `report.md` | Every word, number and screen is right, readable, and makes sense with the sound off |
| Fresh critic | see below | What someone who knows nothing sees |

Write each fault in `progress.md` with its time, what is visible, and a label:

- **Must fix:** wrong, unreadable, confusing, jarring, dull or unsafe
- **Could be nicer:** taste. Change it only when it clearly helps

Fix, draft again, look again. The viewings must be of the newest draft: a fix often moves the fault somewhere else.

**Ready to render** when:

- Motion and Reading are done on the newest draft
- a critic has seen a draft, inspectors have seen every scene, and new pictures show each of their must-fix points gone
- no must-fix is left

If those fixes changed the story or a whole scene, send a new critic first (on the last draft, the three critics below count as this). Note in `progress.md` which draft each critic saw. The same applies after the final video's critic: fix, render again, look again.

Dismiss a "Must fix" line in `report.md` only when the pictures show it is harmless, and write the reason in `progress.md`. After five rounds (one round is a draft plus its viewings), stop and tell the user exactly what remains.

## Things the tool can't see

- Text touching an object, or an object crossing a face
- One object poking through another, above all through a face. Enlarge every close-up and look at the edges
- A wrong number or word: read the word list in `report.md` against `research/notes.md`, line by line. The list misses anything painted on another canvas (phone screens, signs, 3D textures) and words of one or two characters. Read those in the `watch-*` pictures
- A picture landing off its own beat: sound is checked against `timeline.json`, so look at the `hit-*` pictures. The hit should be on the middle frames
- An empty or nearly still picture for more than about a second and a half
- The same object, same size, same angle, returning again and again
- The brand not being named until the last seconds
- A promise the product doesn't keep (many shops in one bag, when one bag comes from one shop)
- The object that matters being the same colour as its background

## The fresh critic

Dispatch a new subagent on the first draft that passes your own viewings, and another on the final video. Copy the pictures into an empty folder so it can't see the plan. Include `watch-*`, `join-*`, the word list, and a one-frame-a-second sheet of an earlier finished film as a bar for polish. If you have no subagent tool, say so in the delivery message.

> You are a hard-to-please creative director. You did not make this film and know nothing about its intentions. Judge only what is on the screen. Read only files in FOLDER, change nothing, start no agents. [One line on each picture type. For a draft: ignore softness and grain.] The reference is a bar for polish; the style should not be similar.
>
> Look at every picture before writing. Under 500 words:
> 1. In one sentence, what is it about and what does it want me to do?
> 2. The second at which you would most likely swipe away, and why.
> 3. The three weakest moments, with times.
> 4. MUST FIX: anything wrong, unreadable, confusing, jarring, dull or unsafe, each with its time and visible evidence. Write "none" if there are none. Do not invent faults.
> 5. COULD BE NICER: at most five.
> 6. The single strongest moment.
> 7. Against the reference for polish: better, equal or worse, and why.

For the last draft before rendering, send three critics with different eyes: a creative director, a viewer who has the sound off, and a 3D animator looking for objects passing through each other. If two of them would swipe at the same moment, fix that moment even if nobody calls it a must-fix.

Check its claims against the pictures before acting: it can misread a still. If its answer to question 1 is wrong, the story isn't clear, whatever else it liked.

## Scene inspectors

Whole-film critics miss small things that make a film look cheap. On the first draft the critics are happy with, run `strips VIDEO` and send **one subagent per scene** with only that scene's `strips/` pictures and one sentence on what happens in it:

> You are a senior animation supervisor doing the last frame-by-frame check of one scene. [Files, scene, what to ignore in a draft.] Look closely at every picture. Check: objects cutting through each other or a face; things appearing, vanishing or snapping without cause; floating objects and shadows that don't touch them; words touching or hidden by objects, or gone before they finish; hard straight edges; stalled moments; a screen contradicting itself; two states that disagree across a join. List at most eight faults with exact times, picture and place in the frame, "must fix" or "nicer", and a small specific fix. An empty list is fine.

Send all the lists to one more subagent told to **refute** each claim from the pictures. Fix every "must fix" that survives, and each "nicer" that is safe. One change often causes the next fault (a bigger map rose through the shops standing on it), so look at the whole scene again after fixing it. Inspect again only the scenes you changed.

## The final video

`render` repeats the measured checks. Then run `review VIDEO --final`, look at the pictures again, and send the critic. A fault in one scene means re-rendering that scene only.
