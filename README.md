# makefun-news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/wolf-small/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/wolf-small/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One 1024x1024 broadsheet front page that sums up the world news of Friday 4 December 2026: Russian strikes on Kyiv lead over a dawn skyline photo, with a supersized El Niño, Nvidia's diverted AI chips, Kim Jong Un's China visit and Trump's $1.5 trillion military budget in a 2x2 grid, plus an Also Today strip (Turkey earthquake, France, India chess). The card is rendered at build time by `render_card.py` (PIL, bundled Noto fonts, `assets/hero.jpg`); `main.py` copies the finished `entry.png` to the output directory.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=fgexgqbt&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
