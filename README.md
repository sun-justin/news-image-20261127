# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/sun-justin/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/sun-justin/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A program that draws a newspaper front page summing up the world news of Friday 27 November 2026 (1024x1024 PNG).

## What it draws

**THE WORLD TODAY — Friday 27 November 2026**: 37 dated stories across 9 regions:

- Lead: a drone strike kills two Italian technicians at a Kuwaiti
  military site; Italy and Kuwait blame Iran, Tehran denies it and
  offers a joint investigation.
- Lead: EU leaders end a 12-hour summit with no budget deal and no
  decision on a EUR 45bn loan for Ukraine until December.
- Lead: the worst Thanksgiving storm in decades leaves 800,000 US
  homes without power; 600,000 are still dark on Friday morning.
- Briefs: Russia fires 155 drones at Ukraine; Houthis hit the Jazan
  refinery; two more tankers are mined off Khasab; Israeli strikes
  kill 10 in Gaza; Congo's Ebola outbreak passes 12,000 cases; New
  Zealand's parliament deadlocks after the final count; Karachi's
  building collapse toll rises to seven; China stocks soar on a
  state pledge; Norse Atlantic files for bankruptcy.
- A stats strip (37 stories, 9 regions, 155 drones, 800,000 homes
  dark, 12,021 Ebola cases), a markets strip (Nikkei +2.1%, KOSPI
  +4.3%, Shanghai +3.7%, Shenzhen +7.2%, Hang Seng +2.1%, Brent
  $97.62, gold $3,644, Dow +501) and a world map marking 14 places.

## How it works

`main.py` is pure Python 3 standard library. It draws every pixel itself —
a hand-built 5x7 bitmap font, gradient skies, shaded illustrations, a world
map, paper grain and a hand-written PNG encoder (`zlib` + `struct`) — with
no network, no clock and no randomness, so two runs write byte-identical output.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The image is written to `out/entry.png` (1024x1024, under 1 MiB).
