# Long Tail Survival — Solana launchpad survival dashboard

CoinGecko Long Tail hackathon, Analytics / Data & Media track (Superteam Earn).
Topic: share of new Solana listings still liquid after 7 / 30 days (the listing's own idea #1).

## What is built so far (2026-12-04)
- `collect.py` — snapshots GeckoTerminal Solana `new_pools` (free, no key) and computes a summary.
- `index.html` — static dashboard reading `data/latest.json`.
- `data/2026-12-04T051001Z.json` — first verified snapshot.

## Verified numbers (2026-12-04 13:10 Beijing, snapshot 05:10 UTC)
- 178 unique pools in a 200-pool pull, created 05:01–05:09 UTC (about 8 minutes of launches — roughly 25 new pools/minute).
- Median reserve $1,513; 71.9% with reserve > $1,000; 81.5% > $100.
- DEX mix: pump.fun 135, pumpswap 17, meteora-damm-v2 13, meteora-dbc 10, others 3.
- CoinGecko public API ping OK; GeckoTerminal new-pools endpoint OK.

## Second snapshot (2026-12-04 17:07 Beijing, snapshot 09:07 UTC)
- 145 unique pools, created 08:58–09:06 UTC; median reserve $1,506; 73.1% with reserve
  > $1,000; 85.5% > $100; pump.fun 114 of 145. Consistent with the morning snapshot —
  the "typical new launch" picture is stable across the day, which strengthens the
  dashboard's baseline story even before the API key arrives.
- `collect.py` now also refreshes `data/latest.json` on every run, so `index.html`
  always shows the newest snapshot (previously `latest.json` was a manual copy of
  the first snapshot and would have gone stale).

## API key — configured 2026-12-05
- Free Analyst API key received by email 2026-12-05 07:34 Beijing, saved in `.env` as `COINGECKO_API_KEY` (key value not recorded here). Analyst plan access until 31 December 2026. Next: use the key for 7/30-day historical cohorts via the Pro API (`https://pro-api.coingecko.com/api/v3`, header `x-cg-pro-api-key`).

## Honest design constraint found today
The free `new_pools` feed is a firehose (~25 pools/min). It cannot rebuild 7/30-day
history retroactively — paging back a week would mean ~280k pools. So true 7/30-day
cohort survival needs either (a) the free Analyst API key (form by 13 Dec 07:59 Beijing,
https://tally.so/r/4arjxO — gives onchain megafilter + historical endpoints), or
(b) daily snapshots starting now, which only yield a 7-day cohort by 11 Dec and no
30-day cohort before the 16 Dec 07:59 Beijing submission deadline. The key is therefore
on the critical path, not optional. The API form also asks for a Superteam Earn profile
link — Tim registered on Superteam Earn on 2026-12-05 (https://superteam.fun/earn/t/timbountyhunter) and the form was submitted the same day.

## Still blocked / next steps
1. GitHub push to TimBountyHunter — DONE 2026-12-05: logged in as TimBountyHunter (Tim entered device code 3116-91BC).
2. Superteam Earn registration + API-key form (needs Tim's profile link; form asks country
   of residence — final eligibility confirmation happens on submission).
3. Key received 2026-12-05 — build 7/30-day cohorts from historical pool data, add charts,
   demo video (≤3 min), README sections, screenshots, CoinGecko attribution, public repo,
   live demo link. Submission deadline 16 Dec 07:59 Beijing; results 22 Dec.
4. Prizes (Analytics track): $3,000 / $2,000 / $1,250 USDC for top 3; 4th/5th API plans only.

## Run
`python3 collect.py` — writes `data/<timestamp>Z.json` and prints the summary.
Data: CoinGecko / GeckoTerminal. No wallet, no backend, no payment.
