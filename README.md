# Long Tail Survival — Solana launchpad survival dashboard

CoinGecko Long Tail hackathon, **Analytics / Data & Media** track (Superteam Earn).
Topic: share of new Solana listings still liquid after 7 / 30 days (the listing's
own idea #1).

**Live demo:** https://timbountyhunter.github.io/long-tail-survival/
**Submission deadline:** 15 Dec 2026, 23:59 UTC (16 Dec 07:59 Beijing). Results 22 Dec.

## True 7-day survival, no listing filter (measured 12–15 Dec 2026)

Our own daily snapshots let us measure **all** launches, not just listed ones.
Every pool in the 5 Dec snapshot (created 01:07–01:14 UTC, n=139) was
re-checked pool-by-pool exactly 7 days later (12 Dec, GeckoTerminal pool
endpoint, one address per call):

- **63.3% still hold > $100 reserve** (88/139); **53.2% hold > $1,000** (74/139).
- **25.9% are dead by reserve** (< $1; 36/139). No pool returned 404.
- **Median reserve $1,240 now vs $1,297 at birth** (median pool kept ~101%
  of its birth reserve).
- Second exact-7-day cohort, 6 Dec (n=155, measured 13 Dec): **82.6% > $100**
  (128/155), **60.0% > $1,000** (93/155), 6.5% dead, median reserve
  $1,290 → $1,311. No pool returned 404.
- Third exact-7-day cohort, 7 Dec (n=143, measured 14 Dec): **74.8% > $100**
  (107/143), **60.8% > $1,000** (87/143), 14.0% dead, median reserve
  $1,430 → $1,332. No pool returned 404.
- Fourth exact-7-day cohort, 8 Dec (n=155, measured 15 Dec): **76.8% > $100**
  (119/155), **54.2% > $1,000** (84/155), 12.3% dead, median reserve
  $1,360 → $1,275. No pool returned 404.
- Supporting cohort, 4 Dec (n=323, ~7.8 days old when measured): 69.7% > $100,
  59.1% > $1,000, 19.8% dead, median reserve $1,506 → $1,307.
- Across the five cohorts, > $100 survival runs 63–83% and > $1,000 runs
  53–61% — day-to-day launch mix matters more than any single day's rate.

Caveats, stated plainly: reserve survival is not price survival. Most pools
are pump.fun bonding curves (103/139 headline; 80.6% of those still > $100),
where reserve can sit parked after trading stops. This is a same-pool
measurement — if liquidity migrated to a new pool, the original reads as
drained, pushing the rate down. Unfindable pools (404) count as dead; there
were none in any cohort. Raw data:
`data/cohort_7d_true_2026-12-05.json`, `data/cohort_7d_true_2026-12-06.json`,
`data/cohort_7d_true_2026-12-07.json`, `data/cohort_7d_true_2026-12-04.json`;
reproduce with `python3 measure_7d.py --date 2026-12-05`.

## Headline results (listed cohorts, measured 5 Dec 2026)

- **The funnel is brutal:** ~19.4 new Solana pools per minute → ~838,000 launches
  in November → **70 reached a CoinGecko listing (0.008%)**.
- **Listed tokens don't die — they bleed:** 100% of the 50 listed November launches
  we tracked still hold > $1,000 of liquidity, but the median token has lost
  **~95% from its all-time high** (median price vs ATH: 5–6%).
- **Older is thinner:** ~30-day cohort (launched 1–10 Nov, n=33) median reserve
  $13,059; ~7-day cohort (launched 20–30 Nov, n=17) median reserve $17,373.
- **Graduation:** most survivors' largest pool is now on pumpswap / Raydium, not
  the pump.fun bonding curve.
- **Live baseline:** newborn pools (Dec 4 snapshots) have median reserve ~$1,500
  and ~72% hold > $1,000 at birth — the starting line every cohort begins from.

![Dashboard overview](screenshots/dashboard-top.png)
![Cohort comparison](screenshots/dashboard-cohorts.png)

## What was built from 1 Dec 2026 onwards

Everything in this repo is new for the hackathon (started 4 Dec 2026):

- `collect.py` — daily GeckoTerminal Solana `new_pools` snapshots (free, no key),
  refreshes `data/latest.json`, runs on a daily schedule.
- `cohort_scan.py` — scans every CoinGecko-listed Solana token through the
  CoinGecko Pro API onchain endpoint and records each token's first Solana pool
  and current liquidity.
- `analyze_cohorts.py` — builds the 7/30-day cohorts and `data/cohorts.json`.
- `measure_7d.py` — re-measures one daily snapshot cohort pool-by-pool for the
  true (unfiltered) 7-day survival rate; writes `data/cohort_7d_true_<date>.json`.
- `index.html` — the static dashboard (no backend, no build step).
- `data/` — the two Dec 4 snapshots, `latest.json`, and `cohorts.json`.

## Setup

```bash
git clone https://github.com/TimBountyHunter/long-tail-survival.git
cd long-tail-survival
cp .env.example .env   # then fill in your own CoinGecko Pro API key
python3 collect.py     # refresh the live baseline snapshot (free, no key needed)
python3 cohort_scan.py && python3 analyze_cohorts.py  # rebuild cohorts (needs key)
```

Open `index.html` in a browser, or serve the folder with any static server
(e.g. `python3 -m http.server`). The live demo is GitHub Pages, served from
`main`.

## How CoinGecko API is used

CoinGecko API data is the core of the product — every number on the dashboard
comes from it:

- **Pro API, onchain token pools** (`GET /onchain/networks/solana/tokens/{address}/pools`):
  for each of 2,164 CoinGecko-listed Solana meme coins (plus 136 ecosystem
  candidates), we fetch every Solana pool, take the earliest `pool_created_at`
  as the launch date, and the largest pool's current `reserve_in_usd` as the
  liquidity measure. This is what makes the 7/30-day cohorts possible — the
  free new-pools feed only reaches ~2 days back.
- **Pro API, coins markets** (`GET /coins/markets?category=solana-meme-coins` and
  `solana-ecosystem`): market caps, current prices and all-time highs, used for
  the price-vs-ATH drawdown and the cohort sampling frame.
- **Pro API, coins list** (`GET /coins/list?include_platform=true`): maps
  CoinGecko coin IDs to Solana mint addresses.
- **GeckoTerminal, new pools** (`GET /networks/solana/new_pools`, free, no key):
  the live baseline — the newest pools, their reserves and DEX mix, snapped
  daily by `collect.py`.

Analyst plan key (500k calls/month, 500 RPM) was claimed through the hackathon
access form; the key is never committed (see `.gitignore`).

## How Solana is used

- All data is Solana onchain data: pools, reserves, DEXes (pump.fun, pumpswap,
  Raydium, Meteora) and token launches on Solana, fetched through CoinGecko's
  Solana onchain endpoints (`network = solana`).
- Cohorts are defined by first Solana pool creation; survival is measured as
  Solana pool liquidity in USD.
- No wallet connection or transaction is needed — this is an analytics
  dashboard, and the listing's FAQ confirms a static site calling the API is
  fine.

## Methodology & honest bias note

- **Cohort definition:** a token belongs to a cohort when its first Solana pool
  was created inside the launch window (~7-day: 20–30 Nov 2026, n=17; ~30-day:
  1–10 Nov 2026, n=33). Windows are wider than exactly 7/30 days because
  CoinGecko listing lags launch by days, so tokens launched in the last few days
  are mostly not listed yet.
- **Survival:** a token survives if its largest Solana pool still holds
  reserve > $100 (any real liquidity) or > $1,000 (meaningful liquidity);
  reserve < $1 counts as dead.
- **Selection bias (read this first):** the sample is CoinGecko-listed tokens
  only, and listing is a filter — a token needs traction to get listed. So 100%
  survival among the listed is expected; the real filter is the funnel above
  (0.008% get listed at all). The honest signal is what happens *after*
  listing: the typical listed token is down ~95% from its peak. Tokenized
  stocks, ETFs, stablecoins and basket tokens are excluded — this study tracks
  permissionless launchpad listings.
- **Reserve at launch is not observable retroactively**, so "then" is shown as
  price vs all-time high instead of reserve then vs now.
- **True 7-day cohort (landed 12 Dec):** the unfiltered measurement is in the
  section at the top of this README — 5 Dec cohort, exactly 7 days,
  63.3% > $100 / 53.2% > $1,000, median reserve $1,297 → $1,240.

## API key — configured 2026-12-05

Free Analyst API key received by email 2026-12-05 07:34 Beijing, saved in
`.env` as `COINGECKO_API_KEY` (key value not recorded here). Analyst plan access
until 31 December 2026.

## Prizes (Analytics track)

$3,000 / $2,000 / $1,250 USDC for top 3 (each + 1-year Lite API plan);
4th/5th API Analyst plans only, no cash.

## Attribution

Data: [CoinGecko](https://www.coingecko.com/) API (Pro, Analyst plan) and
[GeckoTerminal](https://www.geckoterminal.com/) onchain data. Built for the
CoinGecko Long Tail hackathon on
[Superteam Earn](https://superteam.fun/earn/hackathon/long-tail).

## Run

`python3 collect.py` — writes `data/<timestamp>Z.json` and prints the summary.
Data: CoinGecko / GeckoTerminal. No wallet, no backend, no payment.
