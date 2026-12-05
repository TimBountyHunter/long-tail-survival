"""Compute 7/30-day cohort survival from data/cohort_raw.json + live baseline.
Writes data/cohorts.json consumed by index.html.
Cohort = token whose FIRST Solana pool was created inside the launch window.
Survival = largest Solana pool still holds reserve > thresholds, measured today.
"""
import json, datetime, statistics
from collections import Counter, defaultdict

RAW = 'data/cohort_raw.json'
ECO_RAW = 'data/eco_raw.json'
MARKETS = 'data/meme_markets.json'
ECO_MARKETS = 'data/eco_markets.json'
LATEST = 'data/latest.json'
OUT = 'data/cohorts.json'
MEASURED = datetime.datetime.now(datetime.timezone.utc)

# Tokenized TradFi products, stablecoins and index/basket tokens are NOT
# permissionless launchpad listings — excluded from the survival cohorts.
EXCLUDE_IDS = {
    'state-street-spdr-s-p-500-etf-trust-backpack-securities',
    'direxion-daily-semi-bear-3x-etf-ondo-tokenized',
    'invesco-qqq-trust-backpack-securities',
    'blockchain-usd',
    'basket-4',
}

# Listing lag means tokens launched in the last few days are mostly not listed
# yet, so the honest windows are wider than exactly 7/30 days. Exact windows
# and sample sizes are shown on the dashboard.
WINDOWS = {
    '7d': ('2026-11-20', '2026-11-30', '20–30 Nov 2026'),
    '30d': ('2026-11-01', '2026-11-10', '1–10 Nov 2026'),
}

raw = json.load(open(RAW))
try:
    raw += json.load(open(ECO_RAW))
except FileNotFoundError:
    pass
# Funnel count first: all November first-pools before the TradFi exclusion.
nov_listed_total = sum(1 for r in raw if (r.get('earliest_pool_created_at') or '').startswith('2026-11'))
seen = set()
merged = []
for r in raw:
    if r['id'] in seen or r['id'] in EXCLUDE_IDS:
        continue
    seen.add(r['id'])
    merged.append(r)
raw = merged
markets = {c['id']: c for c in json.load(open(MARKETS))}
markets.update({c['id']: c for c in json.load(open(ECO_MARKETS))})

def median(xs):
    return round(statistics.median(xs), 2) if xs else 0

def cohort_stats(members):
    n = len(members)
    if n == 0:
        return {'n': 0, 'share_over_100': 0, 'share_over_1000': 0, 'share_dead': 0,
                'median_reserve_usd': 0, 'median_price_vs_ath': 0, 'by_dex': {}}
    reserves = [m['max_reserve_usd'] for m in members]
    over100 = sum(r > 100 for r in reserves)
    over1000 = sum(r > 1000 for r in reserves)
    dead = sum(r < 1 for r in reserves)
    ratios = []
    for m in members:
        mc = markets.get(m['id'], {})
        ath, price = mc.get('ath'), mc.get('current_price')
        if ath and price:
            ratios.append(price / ath)
    by_dex = {}
    groups = defaultdict(list)
    for m in members:
        dex = m.get('max_pool_dex') or 'unknown'
        groups[dex].append(m)
    for dex, ms in groups.items():
        rs = [x['max_reserve_usd'] for x in ms]
        by_dex[dex] = {
            'n': len(ms),
            'share_over_100': round(sum(r > 100 for r in rs) / len(rs), 3),
            'median_reserve_usd': median(rs),
        }
    return {
        'n': n,
        'share_over_100': round(over100 / n, 3),
        'share_over_1000': round(over1000 / n, 3),
        'share_dead': round(dead / n, 3),
        'median_reserve_usd': median(reserves),
        'median_price_vs_ath': round(median(ratios), 3) if ratios else 0,
        'by_dex': by_dex,
    }

cohorts = {}
for key, (lo, hi, label) in WINDOWS.items():
    members = []
    for r in raw:
        if 'error' in r or not r.get('earliest_pool_created_at'):
            continue
        day = r['earliest_pool_created_at'][:10]
        if lo <= day <= hi:
            pools = r.get('pools') or []
            mx = max(pools, key=lambda p: p['reserve_usd']) if pools else None
            members.append({
                'id': r['id'], 'symbol': r.get('symbol'),
                'created_at': r['earliest_pool_created_at'],
                'max_reserve_usd': r.get('max_reserve_usd', 0),
                'max_pool_dex': mx['dex'] if mx else None,
                'n_pools': r.get('n_pools', 0),
            })
    stats = cohort_stats(members)
    stats['window'] = label
    stats['members'] = members
    cohorts[key] = stats
    print(key, 'n=', stats['n'], 'over100=', stats['share_over_100'],
          'over1000=', stats['share_over_1000'], 'dead=', stats['share_dead'],
          'median_reserve=', stats['median_reserve_usd'])

baseline = json.load(open(LATEST))['summary']
# Funnel: how many November launches reached a CoinGecko listing at all.
nov_all = nov_listed_total
# New-pool rate from the latest snapshot window (pools per minute).
import re
rng = baseline['created_range']
t0 = datetime.datetime.fromisoformat(rng[0].replace('Z', '+00:00'))
t1 = datetime.datetime.fromisoformat(rng[1].replace('Z', '+00:00'))
mins = max((t1 - t0).total_seconds() / 60, 1)
pools_per_min = round(baseline['n_pools'] / mins, 1)
out = {
    'generated_at_utc': MEASURED.isoformat(),
    'measured_at_utc': MEASURED.isoformat(),
    'method': ('Cohorts = CoinGecko-listed Solana tokens whose first Solana pool '
               'was created in the launch window (verified via CoinGecko Pro API '
               'onchain token pools endpoint). Survival = largest Solana pool reserve '
               'now. Tokenized stocks/ETFs, stablecoins and basket tokens excluded. '
               'Listing is a filter, so rates are an upper bound on all launches.'),
    'funnel': {
        'pools_per_min': pools_per_min,
        'nov_launches_per_month_est': int(pools_per_min * 60 * 24 * 30),
        'nov_listed_total': nov_all,
    },
    'cohorts': cohorts,
    'baseline': {
        'n_pools': baseline['n_pools'],
        'median_reserve_usd': baseline['median_reserve_usd'],
        'share_over_1000': baseline['share_reserve_over_1000'],
        'share_over_100': baseline['share_reserve_over_100'],
        'dex_breakdown': baseline['dex_breakdown'],
        'created_range': baseline['created_range'],
    },
}
json.dump(out, open(OUT, 'w'), indent=1)
print('wrote', OUT)
