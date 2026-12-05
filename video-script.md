# Demo video script — Long Tail Survival (≤ 3:00)

Target length: ~2:30–2:45. Narration ~360 words at ~150 wpm.
Record after review. Capture the live dashboard at
https://timbountyhunter.github.io/long-tail-survival/ (1280×720 or 1920×1080,
scroll slowly, cursor hidden). Background music: none or very quiet.
End card: demo URL + repo URL + "Data: CoinGecko API".

## Shot list & narration

### 0:00–0:15 — Hook (dashboard hero)
**Shot:** Full dashboard top, slow zoom on the headline funnel.
**Narration:** "Every minute, nineteen new tokens launch on Solana. Almost all of
them vanish. We measured exactly how many survive — and what happens to the
ones that don't."

### 0:15–0:50 — The funnel (funnel strip)
**Shot:** Funnel section; highlight each step as it is named.
**Narration:** "Nineteen new pools a minute means about 838,000 launches in
November alone. Of those, seventy reached a CoinGecko listing. That's
zero-point-zero-zero-eight percent. The funnel is the story: getting listed
is the hard part."

### 0:50–1:35 — The cohorts (KPI cards + bars + table)
**Shot:** KPI cards, then survival bars, then the cohort comparison table.
**Narration:** "So what happens to the seventy that make it? They don't die —
every single one still holds over a thousand dollars of liquidity. But they
bleed. The typical token from a month ago is down ninety-five percent from its
peak, holding about thirteen thousand dollars of reserve. The week-old cohort
looks a little healthier at seventeen thousand — older is thinner."

### 1:35–2:00 — Where survivors live (DEX table + live baseline)
**Shot:** DEX breakdown table, then scroll to the live baseline cards.
**Narration:** "Survivors also move. Most have graduated off the pump.fun
bonding curve onto pumpswap and Raydium. And here is the starting line: a
newborn pool holds about fifteen hundred dollars at birth, and seventy-two
percent clear a thousand dollars — before the clock starts."

### 2:00–2:30 — How it's built (methodology note + repo)
**Shot:** Methodology note, then the GitHub repo (README, scripts).
**Narration:** "Everything is CoinGecko data: the Pro API's onchain pools
endpoint for launch dates and liquidity, markets data for prices, and the free
GeckoTerminal feed for the live baseline. We checked all two thousand
one-hundred-sixty-four listed Solana meme coins. And we say the bias out
loud: listing is itself a filter, so these are the lucky few — the true
survival rate across all launches is far lower. Daily snapshots have run
since December fourth, so a true seven-day cohort lands December eleventh."

### 2:30–2:45 — Close (end card)
**Shot:** End card with demo URL, repo URL, CoinGecko attribution.
**Narration:** "Long Tail Survival — how long the long tail actually lives.
Try the dashboard, read the method, and check the numbers yourself."

## Production notes

- Do not show the API key anywhere (it lives only in `.env`, never on screen).
- All numbers are from `data/cohorts.json` (measured 5 Dec 2026); re-check them
  against the live dashboard before recording — if the Dec 11 true 7-day
  cohort has landed, add one line for it.
- Keep the CoinGecko attribution visible in every shot that shows data.
- Upload to YouTube (unlisted is fine) or Loom — link must be viewable by
  anyone with the link. Uploading needs Tim's account (see README / submission
  notes).
