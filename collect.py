"""Snapshot GeckoTerminal Solana new pools (free, no key) and compute launchpad-survival summary.
Run daily; snapshots accumulate so 7/30-day cohort survival becomes measurable.
Source: https://api.geckoterminal.com/api/v2/networks/solana/new_pools
"""
import json, urllib.request, datetime, pathlib, collections
BASE = pathlib.Path(__file__).parent
today = datetime.datetime.now(datetime.timezone.utc)
out = BASE / "data" / f"{today:%Y-%m-%dT%H%M%S}Z.json"
pools = []
for page in range(1, 11):
    url = f"https://api.geckoterminal.com/api/v2/networks/solana/new_pools?page={page}"
    req = urllib.request.Request(url, headers={"User-Agent": "long-tail-survival/0.1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    pools.extend(data.get("data", []))
    if len(data.get("data", [])) < 20:
        break
rows = []
for p in pools:
    a = p["attributes"]
    rows.append({
        "pool": p["id"], "name": a.get("name"), "address": a.get("address"),
        "created_at": a.get("pool_created_at"),
        "dex": p.get("relationships", {}).get("dex", {}).get("data", {}).get("id"),
        "reserve_usd": float(a.get("reserve_in_usd") or 0),
        "fdv_usd": float(a.get("fdv_usd") or 0),
        "tx_h24": (a.get("transactions") or {}).get("h24", {}),
        "vol_h24_usd": float(((a.get("volume_usd") or {}).get("h24") or 0)),
    })
# dedupe by pool id, keep newest first
seen, uniq = set(), []
for r in rows:
    if r["pool"] not in seen:
        seen.add(r["pool"]); uniq.append(r)
summary = {
    "fetched_at_utc": today.isoformat(), "n_pools": len(uniq),
    "median_reserve_usd": sorted(r["reserve_usd"] for r in uniq)[len(uniq)//2] if uniq else 0,
    "share_reserve_over_1000": round(sum(r["reserve_usd"] > 1000 for r in uniq)/len(uniq), 3) if uniq else 0,
    "share_reserve_over_100": round(sum(r["reserve_usd"] > 100 for r in uniq)/len(uniq), 3) if uniq else 0,
    "share_with_h24_trades": round(sum((r["tx_h24"].get("buys",0)+r["tx_h24"].get("sells",0))>0 for r in uniq)/len(uniq), 3) if uniq else 0,
    "dex_breakdown": dict(collections.Counter(r["dex"] for r in uniq).most_common()),
    "created_range": [min((r["created_at"] for r in uniq), default=None), max((r["created_at"] for r in uniq), default=None)],
}
out.write_text(json.dumps({"summary": summary, "pools": uniq}, indent=2))
# Keep the dashboard's data/latest.json pointing at the newest snapshot.
(BASE / "data" / "latest.json").write_text(json.dumps({"summary": summary, "pools": uniq}, indent=2))
print(json.dumps(summary, indent=2))
print("saved", out, "pools:", len(uniq))
