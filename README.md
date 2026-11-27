[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b260-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b260-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

# THE WORLD IN ONE DAY — Thursday 26 November 2026

A newspaper front page summing up the world's news of Thursday
26 November 2026, built for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126).

## The day in three stories

- **Macy's 100th Thanksgiving parade postponed** — the first weather
  delay in the parade's history, as 60 mph gusts ground the balloons
  over New York. Rescheduled Saturday 28 November, 08:30 ET.
- **India marks 18 years since 26/11** — Mumbai honours the 166 people
  killed in the 2008 attacks, with tributes at the Taj and the Gateway
  of India.
- **Gukesh draws Game 3 in 60 moves** — a Rio Variation thriller in
  Geneva leaves the World Chess Championship level at 1.5–1.5.

Below the trio: a strip of six big numbers (100th · 113 drones · 20%
China · 31 Cairo tanker · 13/13 Bogor · 1M satellites), a region bar,
a UTC timeline, 13 more illustrated stories, a dotted world map with
24 numbered pins, 20 further stories, a DATE CHECK box (events that
were *not* 26 November), and a HOW SURE legend. 36 distinct stories
in all.

## How it is built

- `gen.py` renders `entry.png` (1024x1024) with Pillow at build time.
- `main.py` (standard library only) copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` for the grader.

Run it:

```sh
python3 gen.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Sources

Reuters, AP, BBC, CNN, KCNA, ONS, FCC, Chess.com, ChessBase, FIDE.
