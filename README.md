# news-image-20261203

[![make.fun bounty](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/c/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/yylunpdo/news-image-20261203/rank.svg)](https://make.fun/c/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/yylunpdo/news-image-20261203/reward.svg)](https://make.fun/c/news-image-20261203)

Sum up Thursday 3 December 2026 in one image — a [make.fun](https://make.fun/c/news-image-20261203) bounty entry.

## The image

A giant gold coin stamped **96** rolls down a street in Omaha at sunset —
Warren Buffett died aged 96 — while a small crowd of investors looks up
in awe. A red Coca-Cola billboard nods to his favourite drink. The masthead
names the day, and a ticker strip names the rest of it:

- **BUFFETT 96** — the Berkshire Hathaway legend dies aged 96
- **KIM IN BEIJING** — Kim Jong Un's first state visit to China in 15 years
- **INDIA VOTES 363** — Lok Sabha passes the Delimitation Bill, 850 seats
- **CAINE 93** — Michael Caine, two-time Oscar winner, dies aged 93
- **SLOPAGANDA** — Oxford Word of the Year 2026
- **BRENT $96** — Brent crude above $96 amid Hormuz shipping fears
- **LA STORM** — powerful winter storm threatens Southern California
- **EPSTEIN FILES** — US Senate passes the Epstein files release bill
- **KYIV STRIKES** — Russian strikes on Kyiv, German embassy damaged
- **ESTONIA CLOSES BORDER** — Estonia shuts its border with Russia

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024×1024 PNG, well under 1 MiB).
Pure Python standard library only — no network, no fonts, no image files.
The picture is drawn pixel by pixel (zlib + struct PNG writer, 5×7 bitmap
font) and is byte-identical on every run.

## License

MIT — see [LICENSE](LICENSE).
