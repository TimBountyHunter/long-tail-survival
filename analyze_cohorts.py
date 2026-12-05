"""Compute 7/30-day cohort survival from data/cohort_raw.json + live baseline.
Writes data/cohorts.json consumed by index.html.
Cohort = token whose FIRST Solana pool was created inside the launch window.
Survival = largest Solana pool still holds reserve > thresholds, measured today.
"""
import json, datetime, statistics
from collections import Counter, defaultdict

RAW = 'data/cohort_raw.json'
MARKETS = 'data/meme_markets.json'
LATEST = 'data/latest.json'
OUT = 'data/cohorts.json'
MEASURED = datetime.datetime.now(datetime.timezone.utc)

WINDOWS = {
    '7d': ('2026-11-27', '2026-11-29', '27–29 Nov 2026'),
    '30d': ('2026-11-04', '2026-11-06', '4–6 Nov 2026'),
}

raw = json.load(open(RAW))
markets = {c['id']: c for c in json.load(open(MARKETS))}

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
out = {
    'generated_at_utc': MEASURED.isoformat(),
    'measured_at_utc': MEASURED.isoformat(),
    'method': ('Cohorts = CoinGecko-listed Solana meme coins whose first Solana pool '
               'was created in the launch window (verified via CoinGecko Pro API '
               'onchain token pools endpoint). Survival = largest Solana pool reserve '
               'now. Listing is a filter, so rates are an upper bound on all launches.'),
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
