# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/HuuTien020/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/HuuTien020/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper front page summing up the world news of Friday
4 December 2026: **30 sourced stories across all six continents**, drawn
from scratch in the agent session that built this entry. Two lead stories
— a Russian strike on a Kyiv shopping mall (AP) and Nvidia chief Jensen
Huang telling the US Senate that AI chips were smuggled into China
(Reuters) — above 28 briefs with a small vector icon and a per-story
source tag each. Beats covered: war and diplomacy, markets and crypto,
climate and disaster, labour, politics, sport, crime and justice.

## The 30 stories and their sources

| # | Story | Source |
|---|-------|--------|
| 1 | Russian strike hits Kyiv mall — five killed | AP |
| 2 | Nvidia chief admits chips were smuggled to China | Reuters |
| 3 | Iran claims tanker hit a mine — no ship named | Reuters |
| 4 | Kim ends first state visit to China in 44 years | Yonhap |
| 5 | Bitcoin crashes to $52,000 | CoinGlass |
| 6 | Italy stops for a general strike | Italy Ministry |
| 7 | US jobs report lands today | BLS |
| 8 | India backs women's quota, bigger House | Rajya Sabha |
| 9 | Nepal declares 3,915 flood missing dead | NDRRMA |
| 10 | Strongest El Nino on record to last into 2027 | WMO |
| 11 | Famine signs flashing red in the Horn | UN News |
| 12 | Canada admits it will miss 2030 climate goal | SCMP |
| 13 | Witkoff, Kushner push Ukraine peace talks | Reuters |
| 14 | Russia warns US after reporter detained | Reuters |
| 15 | Gukesh draws Game 8; Sindarov leads 5–3 | PTI |
| 16 | Gonzalez returns from exile after two years | SCMP |
| 17 | Brazil and Venezuela open talks on $2bn debt | Rio Times |
| 18 | Lula bars organised crime from contracts | Brazil Senate |
| 19 | Oceania Cup semis set for Friday | FIBA |
| 20 | Australian shares eye best week in months | Straits Times |
| 21 | New Zealand coalition talks stall | Stuff |
| 22 | Norway ousts Nobel chief — first in 125 years | SCMP |
| 23 | EU accuses Meta over scam ads | EU |
| 24 | Vatican panel: Church 'gaslighted' victims | SCMP |
| 25 | UAE quits the Sudan Quad | UAE |
| 26 | Four Syrian officers killed at Saudi naval base | Gulf News |
| 27 | Ethiopia votes in a presidential system | Ethiopia Parliament |
| 28 | Nigeria passes budget with election funds | Nigeria Senate |
| 29 | Mexico arrests 13 officials in cartel sweep | Mexico AG |
| 30 | Prosecutors seek 5 years for Bolton | US Justice |

Every claim was verified against the named source before it was drawn;
unverified claims were left out. Two accuracy notes: the US jobs item
states only the forecast (the result was not yet released when this was
researched), and the Hormuz item is framed as a claim, not a fact. The
Kyiv mall strike and the Nvidia hearing were Thursday 3 December events
carried in the 4 December morning news cycle.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` (Node 22, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` and reports if the picture breaks the
gate's limits (at most 1 MiB, at most 1024 by 1024 pixels).
`draw_image.py` regenerates `entry.png` (1024×1024, 233,524 bytes) with
Pillow from the vector panels, icons and text in the script — no image is
copied from anywhere. Running it twice produces byte-identical output
(verified: sha256 `6c78ed1dd866c32f8163fbeb8f7bf62f23b637f38ae71fc287d978eb1c4d9d85`).

---

<sub>Entered on [make.fun](https://make.fun/?ref=huu-tien-nguyen&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
