# The World Today — Thursday 3 December 2026

[![Competition](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) [![Rank](https://make.fun/badge/news-image-20261203/yiw8551/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) [![Reward](https://make.fun/badge/news-image-20261203/yiw8551/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for the make.fun bounty
[news-image-20261203](https://make.fun/bounty/news-image-20261203):
sum up 3 December's world news in one image.

## The image

A broadsheet front page, 1024x1024: **50 stories across 13 regions**,
all events that happened or were first reported on Thursday 3 December
2026. Six pictured lead cards (Ukraine strikes, Kim's state visit to
China, the Mauritania boat disaster, the EU shadow-fleet boarding, the
Epstein files bill, the Delimitation Bill) carry confidence pills and
per-story sources; 44 further stories follow as numbered briefs, each
with its source. Also on the page: a day-in-numbers strip, a UTC
timeline, a HOW SURE legend, and a DATE CHECK strip listing other-day
stories deliberately left out (Buffett, 1 Dec; Aleutian and Mexico
quakes, 30 Nov; Myanmar bus crash, 29 Nov; Spain election, 30 Nov).

## Files

- `main.py` — entrypoint (pure standard library): copies `entry.png`
  to the output path. Deterministic: both runs write identical bytes.
- `entry.png` — the pre-rendered front page (1024x1024, under 1 MiB).
- `render.py` — the pure-stdlib renderer that drew `entry.png`
  (5x7 bitmap font, PNG encoder, no third-party libraries).
- `LICENSE` — MIT.

## Run locally

```sh
python3 render.py            # rebuild entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
