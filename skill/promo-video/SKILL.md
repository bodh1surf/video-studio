---
name: promo-video
description: Use when the user names a website, app, product or brand and wants a promo, advert, showcase, TikTok, Reel or short video about it, or wants to change, resume or finish one made in the video-studio repo.
---

# Promo video

Turns a name into a 61-second vertical film that looks made for that one brand. Two things decide whether it is good: **an idea only this brand could have**, and **faults found by looking, not by remembering what you built**.

Everything happens in `~/video-studio`. Run commands there as `python tools/studio.py …` (`--help` lists them). Read `README.md`, `CLAUDE.md` and `taste.md` there first.

**Resuming or changing a video?** Read its `research/progress.md` and carry on from the first unticked line. Change only the scenes involved: untouched scenes are reused automatically.

## The six stages

Create `research/progress.md` when the video starts, with these stages as tick boxes. Update it whenever a stage or review round ends: what is done, what was decided and why, what is next. Another chat must be able to continue from it alone.

1. **Research.** Follow [research.md](research.md) until its checklist is full.
2. **Idea.** Write three different ideas, pick one. See [craft.md](craft.md).
3. **Sample.** Build the opening and the signature moment, then stop. See below.
4. **Build** the rest as separate scenes, drafting often. See [craft.md](craft.md).
5. **Review** in rounds until no must-fix fault is left. Follow [review.md](review.md).
6. **Deliver.** See below.

## The sample: the one stop

The user judges it as a finished film, so make it one:

- **Its own short film, 8 to 10 seconds: opening, `bridge`, signature moment.** While sampling, `timeline.json` holds only those scenes and `duration` in `video.json` is their total, so `draft` and `review` work on it. The two sit far apart in the full film, so `bridge` is a real join under a second long (see Joins in [craft.md](craft.md)): no cut, no blank frame. Remove it after the yes.
- **Dense.** Write the list of beats for both scenes before building (see Pace in craft.md).
- **Reviewed.** Go round `draft`, `review` and your own viewings at least twice, until no must-fix is left. Look hard for held pictures, words cropped or touching things, tiny labels, and smoke or glows that read as blobs.

Send one message containing, in this order:

1. `sample-a.mp4` and `sample-b.mp4`: the same 8 to 10 seconds with two clearly different music styles (`sample VIDEO --scenes opening,bridge,signature`)
2. The three ideas, one line each, with the chosen one marked
3. The scene table: time, picture, words, what carries it into the next scene, sound
4. What they must know: missing material, not enough for 61 seconds, unofficial concept, permission needed
5. The question: which sound, and is it a yes?

Then **end the turn. Build nothing more until the user answers yes in chat.**

| Thought | Reality |
|---|---|
| "They're in a hurry, so I'll carry straight on" | A wrong film wastes far more of their time than one look. Send the sample sooner instead |
| "They said skip the checks" | That shortens your messages. It does not approve a film they haven't seen |
| "I'll start the full build while they look" | Then the choice is already made for them. Stop |
| "They liked the last one" | This is a new idea for a new brand |
| "They can still change it afterwards" | Changes after the build cost the most |

One exception: the user says in chat that you should decide for them on this video. Then choose, record it in `progress.md`, and send the samples with the finished film.

## Rules for every film

- **61 seconds.** If the material can't fill it without padding, say so at the sample and offer the honest length.
- **Facts** come from the brand's own pages, each with its source in `research/notes.md`. Example data in screens is invented.
- **People:** no real person's face, portrait, name or review unless the user says they have permission. Use a drawn character or an object.
- **A brand the user doesn't own** gets a fan concept. The end card says so, and the film never speaks as the company. Rebuild its look; leave its photos and film out.
- **Songs:** never download or bake in a commercial song. The film has its own score; songs get added in TikTok.
- **Private by default.** Git ignores new videos. Ask before publishing, pushing or posting anything.

## Delivery

Set `"music"` and `"cover"` in `video.json`, then run `render VIDEO` in the background (up to about 20 minutes). When its checks pass, run the final review in [review.md](review.md), then send:

- the phone copy, with links to the full video, the no-music version and the cover
- a caption, 3 to 5 hashtags, and three song ideas looked up that day, with: "Pick from TikTok's own library, and keep an added song under a minute if you want Creator Rewards"
- what you could not check. **You cannot hear**, so say what to listen for
- whether TikTok's advert or AI label may apply

Then ask what they would change, and add the answer to `taste.md`.

## Red flags: stop and go back

- You are about to call it finished without having looked at pictures from **this** version
- The idea would still work with a rival's logo on it
- More than eight scenes, or scenes that read as a list of features
- You can't name the one moment people would send to a friend
- Only you have reviewed it
