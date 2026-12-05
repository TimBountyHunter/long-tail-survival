# Submission draft — Long Tail Survival (Superteam Earn, Analytics / Data & Media)

Prepared 2026-12-05. Deadline: 15 Dec 2026, 23:59 UTC (16 Dec 07:59 Beijing).
Results 22 Dec. Only missing piece: the demo video link — the video file itself
is done (`video/long-tail-demo.mp4`, 2:03, narrated from `video-script.md`,
built 2026-12-05 from the live dashboard screenshots). It still needs uploading
to YouTube (unlisted) or Loom from Tim's account, then the link pasted here.
Everything else below is copy-paste ready.

## Links

- Live demo: https://timbountyhunter.github.io/long-tail-survival/
- Public repo: https://github.com/TimBountyHunter/long-tail-survival
- Demo video (≤ 3 min, YouTube / Loom / X, anyone-with-link): _TO ADD after upload — file ready: `video/long-tail-demo.mp4` (2:03, 1280×720, narrated from `video-script.md`, built 2026-12-05; upload to YouTube unlisted or Loom from Tim's account, then paste the link here)_
- Team on X: @taxmafish

## Project description (for the submission form)

Long Tail Survival measures how long Solana's long tail actually lives. Every
minute, ~19 new pools launch on Solana — about 838,000 in November 2026 alone.
Only 70 reached a CoinGecko listing: 0.008%. Getting listed is the filter.

The listed few don't die — they bleed. 100% of the 50 listed November launches
we tracked still hold over $1,000 of liquidity, but the median token is down
~95% from its all-time high. Older is thinner: the ~30-day cohort (launched
1–10 Nov, n=33) holds a median reserve of $13,059; the ~7-day cohort (20–30
Nov, n=17) holds $17,373. Most survivors have graduated off the pump.fun
bonding curve onto pumpswap and Raydium.

The dashboard also shows the starting line: newborn pools hold a median
reserve of ~$1,500 at birth and ~72% clear $1,000. Daily snapshots have run
since 4 Dec, so a true 7-day cohort from real launch data lands 11 Dec — no
listing filter, no lag. We state the selection bias out loud on the dashboard:
listing is itself a filter, so these are the lucky few.

## Role of the CoinGecko API

CoinGecko API data is the core of the product — every number comes from it:
Pro API onchain token pools for each token's first Solana pool (launch date)
and largest pool's current reserve (liquidity); coins markets for prices and
all-time highs (the drawdown measure); coins list to map CoinGecko IDs to
Solana mints. The free GeckoTerminal new-pools feed supplies the live
baseline of newborn pools. Attribution "Data: CoinGecko API" is on the
dashboard wherever data is shown.

## How the project uses Solana

All data is Solana onchain data: pools, reserves, DEXes (pump.fun, pumpswap,
Raydium, Meteora) and token launches on Solana, fetched through CoinGecko's
Solana onchain endpoints. Cohorts are defined by first Solana pool creation;
survival is measured as Solana pool liquidity in USD. No wallet or transaction
is needed — this is an analytics dashboard.

## X post (publish at submission, tag @coingecko_api and @superteam)

> Every minute, ~19 new tokens launch on Solana. In November: ~838,000
> launches — only 70 got a CoinGecko listing (0.008%). The listed ones don't
> die, they bleed: median −95% from ATH. I built Long Tail Survival to
> measure it 📊
>
> Demo: https://timbountyhunter.github.io/long-tail-survival/
> Code: https://github.com/TimBountyHunter/long-tail-survival
> @coingecko_api @superteam

## Pre-submit checklist

- [x] Live demo opens (verified 2026-12-05)
- [x] Public GitHub repo, .env gitignored, key never committed
- [x] README: setup steps, .env.example, what was built from 1 Dec onwards
- [x] CoinGecko attribution on dashboard
- [x] Demo video built (2:03, 1280×720, narrated) — file at `video/long-tail-demo.mp4`; upload to YouTube unlisted / Loom still needs Tim's account
- [ ] Demo video link pasted into this draft after upload
- [ ] X post published from @taxmafish at submission
- [ ] Submit on Superteam Earn before 15 Dec 23:59 UTC
