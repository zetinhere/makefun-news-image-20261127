# makefun-news-image-20261127

[![make.fun](https://make.fun/badge.svg)](https://make.fun/c/news-image-20261127)

Entry for make.fun competition **news-image-20261127** — "Sum up 27 November's
world news in one image".

## What it is

A one-page front-page infographic for **Friday 27 November 2026**, drawn
entirely by program (pure Python 3.13 standard library — no network, no fonts,
no image libraries). A small rasterizer and a hand-defined 5×7 bitmap font
render every word exactly as written, so the output is byte-identical on
every run.

The six stories, all first reported on 27 November 2026 (Reuters, BBC, The
New York Times, AP):

1. **Middle East — Drones over Kuwait.** Two Italian technicians killed in a
   drone strike on an air-defence station; Italy and Kuwait blame Iran,
   Tehran denies any role.
2. **Ukraine — Grid attack feared.** Zelenskyy warns of a major Russian strike
   on the power grid.
3. **United States — Storm stops the parade.** Macy's 100th Thanksgiving
   parade postponed; 800,000 lose power in the storm.
4. **Gaza — 10 killed as truce frays.** Israeli strikes kill 10 in Gaza;
   Hamas weighs its response.
5. **United Kingdom — Migration at 30-year low.** Net migration falls to its
   lowest since 1997.
6. **Health, Congo — Ebola passes 12,000 cases.** The epidemic tops 12,000
   cases; unrest drives medics out.

Plus an "Also today" strip: Black Friday, the Gukesh–Sindarov World Chess
Championship Game 3 draw, Depardieu to stand trial, and the Steelers
releasing Aaron Rodgers.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024×1024 PNG, well under the 1 MiB cap
```

## Files

- `main.py` — the whole entry: font, rasterizer, PNG writer, page layout.
- `LICENSE` — MIT.
