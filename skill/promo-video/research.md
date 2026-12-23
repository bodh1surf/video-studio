# Research

```
python tools/studio.py new "Brand" "Working title" --seconds 61
python tools/studio.py research VIDEO "NAME or LINK"
```

A NAME only searches the App Store. If the brand isn't an app, or the list shows other companies, find its official website and pass that LINK instead. Use `--pick N` only when the right app is in the list.

`research` saves `summary.md`, store screenshots, website captures, colours, fonts and an `overview.png` in the video's `research/`. Look at `overview.png` and at the main screens one by one.

If several products match, ask which one: that question is worth stopping for. If a page refuses, use another official page. Never work around logins or blocks, and never use unofficial downloads.

## Full when you have

- [ ] The right product, confirmed by its official site or store page
- [ ] One sentence: what it does, for whom, and what is at stake for them
- [ ] Three to five selling points and every number you may show, each with a link, in `notes.md`
- [ ] Logo, colours, font and tone of voice, in `brand.json`
- [ ] Five or more clear screens or product views
- [ ] What it must not say: prices that go out of date, claims that only hold in one country, "everything is free" when a paid plan exists

Missing something that matters? Ask the user for it at the sample at the latest.

## Rebuilding screens

Store screenshots are often adverts with slogans on top. Draw the key screens again as real layers so they can move, tap and scroll. Compare each with the original side by side. Keep the product's own words, order and button names. If a screen changes state (tapped, saved, reserved), **every** part of it must agree.

If the brand's font is not free to use, pick the closest free one, put it in `kit/fonts/` with its licence, and note it.
