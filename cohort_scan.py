"""Full scan: for every CoinGecko-listed Solana meme coin, find its earliest
Solana pool (creation proxy) and current liquidity via the CoinGecko Pro API.
Writes data/cohort_raw.json incrementally. Key is read from .env, never printed.
"""
import json, urllib.request, time, sys, threading
from concurrent.futures import ThreadPoolExecutor

KEY = open('.env').read().strip().split('=', 1)[1]
BASE = "https://pro-api.coingecko.com/api/v3"

def get(url):
    req = urllib.request.Request(url, headers={"x-cg-pro-api-key": KEY})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

coins = json.load(open('data/meme_markets.json'))
print("coins:", len(coins), flush=True)

# id -> solana mint, one call
lst = get(f"{BASE}/coins/list?include_platform=true")
mint_by_id = {}
for c in lst:
    p = (c.get('platforms') or {}).get('solana')
    if p:
        mint_by_id[c['id']] = p
print("coins with solana mint:", len(mint_by_id), "of", len(lst), flush=True)

out_path = 'data/cohort_raw.json'
try:
    done = json.load(open(out_path))
    done_ids = {r['id'] for r in done}
    print("resuming, already done:", len(done_ids), flush=True)
except Exception:
    done, done_ids = [], set()

todo = [c for c in coins if c['id'] in mint_by_id and c['id'] not in done_ids]
print("to scan:", len(todo), flush=True)
lock = threading.Lock()
counter = [0]

def scan_one(c):
    mint = mint_by_id[c['id']]
    try:
        d = get(f"{BASE}/onchain/networks/solana/tokens/{mint}/pools")
        pools = d.get('data', []) if isinstance(d, dict) else []
        recs = []
        for p in pools:
            a = p.get('attributes', {})
            recs.append({
                'pool': p.get('id'),
                'dex': (p.get('relationships', {}).get('dex', {}).get('data', {}) or {}).get('id'),
                'created_at': a.get('pool_created_at'),
                'reserve_usd': float(a.get('reserve_in_usd') or 0),
                'fdv_usd': float(a.get('fdv_usd') or 0),
            })
        recs.sort(key=lambda r: r['created_at'] or '9999')
        rec = {
            'id': c['id'], 'symbol': c.get('symbol'), 'mint': mint,
            'ath_date': c.get('ath_date'), 'ath': c.get('ath'),
            'current_price': c.get('current_price'), 'market_cap': c.get('market_cap'),
            'n_pools': len(recs),
            'earliest_pool_created_at': recs[0]['created_at'] if recs else None,
            'max_reserve_usd': max((r['reserve_usd'] for r in recs), default=0),
            'sum_reserve_usd': sum(r['reserve_usd'] for r in recs),
            'pools': recs,
        }
    except Exception as e:
        rec = {'id': c['id'], 'symbol': c.get('symbol'), 'mint': mint, 'error': str(e)[:120]}
    with lock:
        done.append(rec)
        counter[0] += 1
        if counter[0] % 100 == 0:
            json.dump(done, open(out_path, 'w'))
            print(f"{counter[0]}/{len(todo)} scanned", flush=True)
    return rec

with ThreadPoolExecutor(max_workers=5) as ex:
    list(ex.map(scan_one, todo))
json.dump(done, open(out_path, 'w'))
print("DONE. scanned total:", len(done), flush=True)
