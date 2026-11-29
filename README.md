# news-image-20261129 — "The World Today"

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/harryypotterzz/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/harryypotterzz/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A newspaper-style front page summing up the world news of
**Sunday, 29 November 2026** in one 1024x1024 image: Spain's snap election
(lead), Taiwan's local elections and nuclear referendum, the Kunar school
blast, the Los Angeles M5.0 quake, Netanyahu's unity offer to Eisenkot,
the United Fidelity bank failure, Spain's Davis Cup final, and the 100th
Macy's parade — a day late. See [NEWS.md](NEWS.md) for every headline and
its sources.

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` is Python 3.13, standard library only, no network, fully
deterministic: two runs write byte-identical PNGs. It writes
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`) and a local
`entry.png` beside it for verification.

## Bounty

https://make.fun/bounty/news-image-20261129 — "Sum up 29 November's world
news in one image", $100, closes 1 Dec 2026 07:00 WIB.
